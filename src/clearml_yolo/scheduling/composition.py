"""Compose immutable CY command submissions without starting a task or native runtime."""

import argparse
import inspect
import json
from collections.abc import Generator, Sequence
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal
from uuid import uuid4

from hydra import initialize, initialize_config_dir
from hydra.core.hydra_config import HydraConfig
from hydra_zen import store
from omegaconf import DictConfig, OmegaConf, open_dict
from omegaconf.errors import MissingMandatoryValue
from pydantic import TypeAdapter, ValidationError

import clearml_yolo.entrypoints.hydra.configs  # noqa: F401 - register shared ConfigStore once
from clearml_yolo.adapters.storage.filesystem import write_path
from clearml_yolo.application.contracts import ClearMLConfig
from clearml_yolo.application.use_cases.pipeline import run_pipeline
from clearml_yolo.application.use_cases.train import train
from clearml_yolo.entrypoints.hydra.sweeps import (
    compose_jobs,
    new_multirun_tag,
    tag_multirun_job,
    task_overrides,
)
from clearml_yolo.entrypoints.hydra.validation import (
    reject_saved_legacy_controls,
    validate_command_configuration,
    validate_hydra_destinations,
    validate_pipeline_configuration,
    validate_project_destinations,
    validate_recipe_shape,
    validate_wrapper_keys,
)

_DEVICE_PATHS = (
    "ultralytics.device",
    "ultralytics_predict.device",
    "model.train.device",
    "model.predict.device",
    "comparison.device",
    "export.device",
)


Command = Literal["pipeline", "train"]


@dataclass(frozen=True)
class LaunchDescription:
    """Fully resolved command settings and its display label."""

    label: str
    config_json: str


def worker_module(command: str) -> str:
    """Return the native entry point for an allocated job."""
    if command not in {"pipeline", "train"}:
        raise ValueError("Choose pipeline or train for queue execution")
    return f"clearml_yolo.entrypoints.{command}"


def _is_cpu(value: object) -> bool:
    return isinstance(value, str) and value.lower() == "cpu"


def bind_devices(config: DictConfig, count: int) -> DictConfig:
    """Bind every enabled GPU phase while preserving explicit CPU and native settings."""
    if count < 1:
        raise ValueError("A queue allocation must contain at least one GPU")
    validate_recipe_shape(config)
    result = deepcopy(config)
    backend = OmegaConf.select(result, "model.backend", default="ultralytics")
    paths = (
        ("ultralytics.device", "ultralytics_predict.device")
        if backend == "ultralytics"
        else ("model.train.device", "model.predict.device")
    )
    with open_dict(result):
        for path in (*paths, "comparison.device", "export.device"):
            parent = path.rsplit(".", 1)[0]
            if OmegaConf.select(result, parent) is None:
                continue
            if not _is_cpu(OmegaConf.select(result, path)):
                devices = list(range(count)) if path == paths[0] else [0]
                OmegaConf.update(result, path, devices)
    return result


def _arguments(arguments: Sequence[str], command: Command) -> tuple[argparse.Namespace, list[str]]:
    parser = argparse.ArgumentParser(prog="cy-queue submit --", add_help=False)
    parser.add_argument("-m", "--multirun", action="store_true")
    parser.add_argument("--config-dir", "--config-path", dest="config_dir")
    parser.add_argument("--config-name", default=command)
    options, overrides = parser.parse_known_args(arguments)
    if any("=" not in value or value.startswith("--") for value in overrides):
        raise ValueError("After --, use Hydra overrides and optional -m/--config-dir/--config-name")
    for value in overrides:
        key = value.split("=", 1)[0].lstrip("+~")
        if key.split(".", 1)[0] in {"queue", "autogpu", "auto_gpu"} or key == "hydra/launcher":
            raise ValueError("Legacy queue/autogpu controls are removed; use cy-queue allocation options")
    return options, overrides


def _validate_devices(config: DictConfig, overrides: list[str]) -> None:
    explicit = {value.split("=", 1)[0].lstrip("+") for value in overrides}
    for path in _DEVICE_PATHS:
        value = OmegaConf.select(config, path)
        if _is_cpu(value) or value is None:
            continue
        anonymous = value in ("cuda", -1, [-1])
        if path in explicit or not anonymous:
            raise ValueError(
                f"{path} conflicts with the queue allocation; use cy-queue --devices or --gpus, "
                "and remove native GPU device overrides (explicit CPU phases are supported)"
            )


def _validate_train_configuration(config: DictConfig) -> None:
    """Check CY's current train signature without constructing runtimes or dependencies."""
    values = OmegaConf.to_container(config, resolve=True, throw_on_missing=True)
    if not isinstance(values, dict):
        raise TypeError("Train settings must be a mapping")
    detector = OmegaConf.select(config, "model.backend", default="ultralytics") != "ultralytics"
    for name, parameter in inspect.signature(train).parameters.items():
        # Detector settings were validated as model.train/model.predict. Their
        # translation into workflow argument names belongs to the CY worker.
        if name == "deps" or (detector and name in {"ultralytics", "ultralytics_predict"}):
            continue
        if name not in values and parameter.default is inspect.Parameter.empty:
            raise ValueError(f"Missing required train setting {name}")
        if name == "clearml":
            continue
        value = values.get(name, parameter.default)
        try:
            TypeAdapter(parameter.annotation).validate_python(value, strict=True)
        except ValidationError as error:
            raise ValueError(f"Invalid train setting {name}: {error}") from error
    tracking = values["clearml"]
    if not isinstance(tracking, dict):
        raise TypeError("ClearML settings must be a mapping")
    tracking = dict(tracking)
    target = f"{ClearMLConfig.__module__}.{ClearMLConfig.__qualname__}"
    if tracking.pop("_target_", target) != target:
        raise ValueError(f"Submission requires the supported configuration target {target}")
    ClearMLConfig.model_validate(tracking)


def _resolved(
    config: DictConfig,
    index: int,
    project_root: Path,
    *,
    multirun: bool,
    multirun_tag: str | None,
    command: Command,
) -> dict[str, Any]:
    previous = HydraConfig.instance().cfg
    try:
        with open_dict(config):
            config.hydra.job.num = index
            config.hydra.job.id = str(index)
            # Every queued job has its own Hydra output even when submitted in one sweep.
            raw_run = OmegaConf.to_container(config.hydra.sweep if multirun else config.hydra.run, resolve=False)
            if "cy_run_token" in str(raw_run):
                config.hydra.run.dir = str(project_root / "outputs" / f"queue-{uuid4().hex}")
            elif multirun:
                config.hydra.run.dir = str(Path(config.hydra.sweep.dir) / config.hydra.sweep.subdir)
            config.hydra.runtime.output_dir = config.hydra.run.dir
        HydraConfig.instance().set_config(config)
        validate_recipe_shape(config)
        _validate_devices(config, task_overrides(config))
        if multirun_tag is not None:
            # Explicit tags may reference hydra:job.num or another job-local value.
            tag_multirun_job(config, multirun_tag)
        validate_hydra_destinations(config)
        protected = {
            "CUDA_VISIBLE_DEVICES",
            "CY_HOME",
            "CY_MODEL_PROCESS_OWNER",
            "CY_DIRECT_MODEL_PROCESS_OWNER",
            "CY_PROGRESS_FILE",
            "PYTHONUNBUFFERED",
        }
        if protected.intersection(config.hydra.job.env_set):
            raise ValueError("Hydra environment overrides conflict with queue allocation ownership")
        hydra_settings = {
            "run": {"dir": str(config.hydra.run.dir)},
            "job": {
                "chdir": config.hydra.job.chdir,
                "env_set": OmegaConf.to_container(config.hydra.job.env_set, resolve=True),
            },
            "output_subdir": config.hydra.output_subdir,
            "job_logging": OmegaConf.to_container(config.hydra.job_logging, resolve=True),
            "hydra_logging": OmegaConf.to_container(config.hydra.hydra_logging, resolve=True),
        }
        write_path(hydra_settings["run"]["dir"])
        application = deepcopy(config)
        with open_dict(application):
            del application["hydra"]
        validate_wrapper_keys(application, run_pipeline if command == "pipeline" else train)
        validate_project_destinations(application)
        if command == "pipeline":
            validate_pipeline_configuration(application)
        else:
            _validate_train_configuration(application)
        validate_command_configuration(application, run_pipeline if command == "pipeline" else train)
        values = OmegaConf.to_container(application, resolve=True, throw_on_missing=True)
        if not isinstance(values, dict):
            raise TypeError("Command configuration must be a mapping")
        return {str(key): value for key, value in values.items()} | {"hydra": hydra_settings}
    finally:
        HydraConfig.instance().cfg = previous


@contextmanager
def _mandatory_settings() -> Generator[None, None, None]:
    """Name a missing mandatory CY setting in one user-facing line instead of a traceback."""
    try:
        yield
    except MissingMandatoryValue as error:
        key = error.full_key or "<unknown key>"
        raise ValueError(f"Missing mandatory setting {key}; add the override {key}=<value>") from error


def compose_launches(
    command: Command,
    arguments: Sequence[str],
    *,
    project_root: Path,
) -> tuple[LaunchDescription, ...]:
    """Compose and validate every job before returning immutable descriptions."""
    if command not in {"pipeline", "train"}:
        raise ValueError("Choose pipeline or train for queue submission")
    options, overrides = _arguments(arguments, command)
    if options.config_dir:
        reject_saved_legacy_controls(Path(options.config_dir).resolve(), options.config_name)
    store.add_to_hydra_store(overwrite_ok=True)
    context = (
        initialize_config_dir(config_dir=str(Path(options.config_dir).resolve()), version_base="1.3")
        if options.config_dir
        else initialize(config_path=None, version_base="1.3")
    )
    launches: list[LaunchDescription] = []
    with context, _mandatory_settings():
        sweep, jobs = compose_jobs(options.config_name, overrides, multirun=options.multirun)
        multirun = sweep is not None
        multirun_tag = new_multirun_tag() if multirun else None
        for index, config in enumerate(jobs):
            values = _resolved(
                config,
                index,
                project_root,
                multirun=multirun,
                multirun_tag=multirun_tag,
                command=command,
            )
            clearml_values = values.get("clearml")
            task_name = clearml_values.get("task_name") if isinstance(clearml_values, dict) else None
            launches.append(
                LaunchDescription(
                    label=task_name if isinstance(task_name, str) and task_name else command.title(),
                    config_json=json.dumps(values, allow_nan=False),
                )
            )
    return tuple(launches)
