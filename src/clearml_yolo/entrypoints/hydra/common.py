"""The shared CLI ownership boundary; stage entrypoints remain independent.

``launch`` records the launch cwd, opens retained scratch and console capture and emits the
Git workspace advisory once before Hydra composes; every sweep member is validated before
the first job, and one multirun tag is created per launch. ``execute_owned`` keeps this
order: initialize the filesystem, read one detached Agent replay snapshot and apply its
canonical ``run`` before mandatory-input validation and backend selection, run the command's
configuration preflight, initialize the
matching native runtime before ClearML starts package detection, then join the same task
through ``invocation``. A replay must not switch the initialized runtime family. Remote
``General`` parameters apply only to YOLO training, never to detector ``model`` settings, and
``project``, ``name`` and ``save_dir`` always come from the current request. Remote YOLO
replay passes ``legacy_native_general``, so a task whose ``run`` lacks an ``ultralytics``
group keeps the ``device``, ``data`` and ``exist_ok`` recorded in ``General``. ``run`` is
published before naming, and implicit ``output``/``output_dir`` routes are derived only
after the task exists.
"""

import inspect
import sys
from collections.abc import Callable, Iterator
from contextlib import contextmanager, nullcontext
from copy import deepcopy
from functools import partial
from pathlib import Path
from typing import Any

import hydra
from hydra.core.hydra_config import HydraConfig
from hydra.types import RunMode
from hydra_zen import instantiate, store, zen
from omegaconf import DictConfig, OmegaConf, open_dict

# Populate the shared ConfigStore in fresh CLI processes before Hydra composes examples.
import clearml_yolo.entrypoints.hydra.configs  # noqa: F401
from clearml_yolo.adapters.assets.execution import prepare_model_assets
from clearml_yolo.adapters.assets.preparation import prepare_catalogue
from clearml_yolo.adapters.clearml.naming import initialize_naming
from clearml_yolo.adapters.clearml.session import (
    RemoteReplay,
    active_task,
    fetch_remote_replay,
    invocation,
    publish_model_assets,
    publish_run_configuration,
    replay_configuration,
    replay_training_parameters,
    task_identity,
)
from clearml_yolo.adapters.integrations.native_runtime import (
    detector_runtime,
    native_runtime,
    release_training_memory,
)
from clearml_yolo.adapters.observability.capture import capture_output
from clearml_yolo.adapters.observability.diagnostics import log_exception_safely
from clearml_yolo.adapters.observability.tracing import trace_command, trace_operation
from clearml_yolo.adapters.runtime.bootstrap import runtime_environment
from clearml_yolo.adapters.runtime.execution_lifecycle import execution_lifecycle
from clearml_yolo.adapters.runtime.git_workspace import warn_if_unversioned_launch
from clearml_yolo.adapters.runtime.process_tree import native_descendant_scope
from clearml_yolo.adapters.storage.filesystem import initialize_filesystem, runs_root, write_path
from clearml_yolo.adapters.storage.run_identity import task_run_dir
from clearml_yolo.adapters.yolo.config import native_defaults, prediction_defaults, requested_devices, stage_settings
from clearml_yolo.application.use_cases.train import require_training_model
from clearml_yolo.core.models import ModelConfig, model_preset
from clearml_yolo.entrypoints.hydra.config_resolution import resolve_config_file
from clearml_yolo.entrypoints.hydra.config_tree import COMMAND_OF_CONFIG
from clearml_yolo.entrypoints.hydra.configs import NATIVE_COMMANDS, command_schema, register_command_help
from clearml_yolo.entrypoints.hydra.sweeps import Sweep, new_multirun_tag, tag_multirun_job
from clearml_yolo.entrypoints.hydra.transforms import prepare_transforms, profile_values
from clearml_yolo.entrypoints.hydra.validation import (
    detector_native_groups,
    reject_legacy_controls,
    validate_command_configuration,
    validate_launch_arguments,
    validate_project_destinations,
    validate_recipe_shape,
    validate_wrapper_keys,
)


@contextmanager
def _gpu_cleanup(enabled: bool) -> Iterator[None]:
    """Release unused allocations before task completion, preserving primary failures."""
    try:
        yield
    finally:
        if enabled:
            primary_error = sys.exception()
            try:
                release_training_memory()
            except BaseException as error:
                if primary_error is None:
                    raise
                log_exception_safely("Native GPU memory cleanup failed", error)


def _validate_replay_runtime(uses_detector: bool, replay: dict[str, Any]) -> None:
    if "model" not in replay:
        return
    selected = ModelConfig.model_validate(replay["model"])
    if (selected.backend != "ultralytics") != uses_detector:
        model = "ultralytics" if selected.backend == "ultralytics" else f"{selected.backend}/{selected.preset}"
        # Runtime setup precedes ClearML package discovery; replacing it mid-owner
        # would lose callback and path isolation established for this invocation.
        raise ValueError(
            "ClearML replay cannot change the initialized runtime family. "
            f"Relaunch with model={model} to initialize its matching runtime."
        )


def _replay_native_parameters(
    task: Any,
    native: dict[str, Any],
    requested: dict[str, Any],
) -> dict[str, Any]:
    native = replay_training_parameters(task, native)
    # General and canonical run may contain a previous owner's effective output
    # route. A clone retains only its current explicitly requested route.
    for key in ("project", "name", "save_dir"):
        native.pop(key, None)
        if key in requested:
            native[key] = requested[key]
    return native


def _publication_inputs(config: DictConfig) -> dict[str, Any]:
    """Detach the validated public recipe before any workflow argument translation."""
    resolved = OmegaConf.to_container(config, resolve=True)
    if not isinstance(resolved, dict):
        raise TypeError("Resolved command configuration must be a mapping")
    values = {str(key): value for key, value in resolved.items()}
    values.pop("defaults", None)
    return values


def _builtin_defaults(name: str, config: DictConfig) -> dict[str, Any]:
    """Compose the registered project root and selected preset without user overrides."""
    # The local Zen store retains built-in roots even when a YAML search path
    # shadows their names. Re-entering Hydra would inherit that user's search path.
    defaults = command_schema(name)
    with open_dict(defaults):
        defaults.pop("defaults", None)
        if name in {"train", "pipeline"}:
            defaults.transforms = profile_values("default")
        if name in NATIVE_COMMANDS:
            backend = OmegaConf.select(config, "model.backend", default="ultralytics")
            preset = OmegaConf.select(config, "model.preset", default="default")
            selection = "ultralytics" if backend == "ultralytics" else f"{backend}/{preset}"
            defaults.model = model_preset(selection).public_recipe()
            if backend == "ultralytics":
                defaults.ultralytics = stage_settings(native_defaults(), "train")
                defaults.ultralytics_predict = prediction_defaults()
    return _publication_inputs(defaults)


def _executable_replay(config: DictConfig, function: Callable[..., Any], replay: dict[str, Any]) -> dict[str, Any]:
    reject_legacy_controls(replay)
    # Run also contains result provenance; only command inputs are executable.
    accepted = set(inspect.signature(function).parameters) - {"deps"}
    if "model" in config:
        accepted.add("model")
    if function.__name__ in {"train", "run_pipeline"}:
        accepted.add("transforms")
    return {key: value for key, value in replay.items() if key in accepted}


def _restore_agent_inputs(
    config: DictConfig, function: Callable[..., Any]
) -> tuple[RemoteReplay | None, dict[str, Any]]:
    # Agent scripts record a bare entrypoint. Restore inputs before validating
    # required fields or selecting the native runtime; no task is initialized yet.
    snapshot = fetch_remote_replay()
    # Preserve unresolved launch routes until the owning recipe has been checked.
    raw_native = config.items_ex(keys=["ultralytics"], resolve=False)[0][1] if "ultralytics" in config else None
    native = OmegaConf.to_container(raw_native, resolve=False) if isinstance(raw_native, DictConfig) else {}
    requested = {str(key): value for key, value in native.items()} if isinstance(native, dict) else {}
    if snapshot is not None and snapshot.canonical is not None:
        replay = snapshot.canonical
        # Check frozen inputs before projection can discard unsupported groups.
        try:
            validate_recipe_shape(OmegaConf.create(replay))
        except (TypeError, ValueError) as error:
            raise ValueError(f"Incompatible ClearML recipe: {error}. Start a clean run.") from error
        with open_dict(config):
            if isinstance(model := replay.get("model"), dict) and model.get("backend", "ultralytics") != "ultralytics":
                # A bare Agent entrypoint composed the default YOLO root before
                # reading the task. A detector snapshot replaces that recipe.
                config.pop("ultralytics", None)
                config.pop("ultralytics_predict", None)
            for key, value in _executable_replay(config, function, replay).items():
                config[key] = deepcopy(value)
    return snapshot, requested


@trace_operation("invocation.execute")
def execute_owned(name: str, config: DictConfig, function: Callable[..., Any]) -> None:
    """Execute native settings unchanged under one invocation-owned task."""
    with trace_operation("filesystem.initialize"):
        initialize_filesystem()
        if HydraConfig.initialized():
            write_path(HydraConfig.get().runtime.output_dir)
    remote_replay, requested_native = _restore_agent_inputs(config, function)
    with trace_operation("configuration.resolve", context={"stage": name}):
        validate_wrapper_keys(config, function)
        resolved = OmegaConf.to_container(config, resolve=True, throw_on_missing=True)
    if not isinstance(resolved, dict):
        raise TypeError("Resolved command configuration must be a mapping")
    inputs = {str(key): value for key, value in resolved.items()}
    validate_project_destinations(config)
    # Every check the composed configuration decides runs before the task exists.
    validate_command_configuration(config, function)
    # Initialize native imports before ClearML starts background package detection;
    # concurrent torch submodule discovery can observe a partially loaded package.
    model_values = inputs.get("model", {})
    uses_detector = isinstance(model_values, dict) and model_values.get("backend", "ultralytics") != "ultralytics"
    with (
        execution_lifecycle() as supervised,
        detector_runtime() if uses_detector else native_runtime(),
        invocation(
            instantiate(config.clearml),
            name,
            config_resolver=lambda document: resolve_config_file(document, config),
            remote_replay=remote_replay,
        ) as task,
        _gpu_cleanup(True),
    ):
        remote_native = name in {"pipeline", "train"} and not uses_detector and not task.running_locally()
        replay = (
            replay_configuration(task, inputs, legacy_native_general=True, publish=False)
            if remote_native
            else replay_configuration(task, inputs, publish=False)
        )
        replay = _executable_replay(config, function, replay)
        _validate_replay_runtime(uses_detector, replay)
        native = deepcopy(replay.get("ultralytics", requested_native))
        training = name == "train" or (
            name == "pipeline" and not replay.get("skip_train", inputs.get("skip_train", False))
        )
        if remote_native and native and training:
            # Detector General is observed evidence; its executable settings live
            # under run.model and must never overwrite the inactive YOLO group.
            native = _replay_native_parameters(task, native, requested_native)
        with open_dict(config):
            for key, value in replay.items():
                config[key] = value
            if "ultralytics" in config:
                config.ultralytics = native
        validate_wrapper_keys(config, function)
        validate_project_destinations(config)
        validate_command_configuration(config, function)
        publish_run_configuration(task, _publication_inputs(config), _builtin_defaults(name, config))
        initialize_naming(task)
        # Derive paths only after the owner exists; remote task names may differ.
        with open_dict(config):
            if "output_dir" in config and config.output_dir is None:
                config.output_dir = str(task_run_dir(runs_root(), *task_identity(task)) / name)
            if "output" in config and config.output is None:
                config.output = str(task_run_dir(runs_root(), *task_identity(task)) / f"{name}.csv")
        # A supervised job reports computation/publication outcomes. Its parent
        # owns process cleanup and capacity even after this task is finalized.
        with nullcontext() if supervised else native_descendant_scope():
            _execute_direct(name, config, function)


def _execution_model(name: str, config: DictConfig) -> ModelConfig:
    selected = (
        ModelConfig.model_validate(OmegaConf.to_container(config.model, resolve=True))
        if "model" in config
        else ModelConfig()
    )
    training = name == "train" or (name == "pipeline" and not config.skip_train)
    prepared, assets = prepare_model_assets(selected, training=training)
    publish_model_assets(active_task(), assets)
    return prepared


def _execute_direct(name: str, config: DictConfig, function: Callable[..., Any]) -> None:
    if name == "pipeline":
        prepare_catalogue(automatic=True)
    effective = deepcopy(config)
    requests: dict[str, Any] = {}
    for group in ("ultralytics", "ultralytics_predict"):
        if group in config:
            value = config[group].get("device")
            requests[group] = OmegaConf.to_container(value, resolve=True) if OmegaConf.is_config(value) else value
    with requested_devices(requests):
        if "deps" in inspect.signature(function).parameters:
            with trace_operation("configuration.dependencies"):
                from clearml_yolo.entrypoints.composition import build_dependencies

                selected = _execution_model(name, effective)
                transforms = prepare_transforms(effective)
                if transforms.mode == "native":
                    dependencies = (
                        build_dependencies() if selected.backend == "ultralytics" else build_dependencies(selected)
                    )
                else:
                    dependencies = build_dependencies(selected, transforms=transforms)

            with open_dict(effective):
                effective.pop("model", None)
                effective.pop("transforms", None)
                if selected.backend != "ultralytics" and name != "export":
                    for group, native in detector_native_groups(selected).items():
                        effective[group] = native
                    if "dataset_format" in effective:
                        effective.dataset_format = "coco"

            # Supply concrete capabilities outside the public Hydra configuration.
            if name == "train" or (name == "pipeline" and not effective.skip_train):
                parameters = dependencies.model.execution_settings(dict(effective.ultralytics), "train")
                require_training_model(parameters)
                dependencies.tracking.publish_training_parameters(
                    dependencies.tracking.init_task(instantiate(effective.clearml), stage=name),
                    parameters | {"mode": "train"},
                )
            bound = partial(function, deps=dependencies)
            zen(bound, exclude="deps")(effective)
        else:
            zen(function)(effective)


def launch(name: str, function: Callable[..., Any]) -> None:
    """Compose and execute within one owned runtime lifetime."""
    launch_directory = Path.cwd()
    with runtime_environment() as arena, capture_output(arena / "logs"):
        warn_if_unversioned_launch(launch_directory)
        # Watchdogs inherit the captured descriptors, including native diagnostics.
        trace_command(name)(_launch)(name, function)


def _launch(name: str, function: Callable[..., Any]) -> None:
    with trace_operation("configuration.startup", context={"stage": name}):
        initialize_filesystem()
        store.add_to_hydra_store(overwrite_ok=True)
        register_command_help(name, COMMAND_OF_CONFIG[name])

    multirun_tag: str | None = None
    # Hydra appends --config-dir after search-path plugins. Make that directory
    # the main source too, keeping edited local groups ahead of packaged fallbacks.

    def execute(config: DictConfig) -> None:
        nonlocal multirun_tag
        if HydraConfig.initialized() and HydraConfig.get().mode == RunMode.MULTIRUN:
            if multirun_tag is None:
                multirun_tag = new_multirun_tag()
            tag_multirun_job(config, multirun_tag)
        execute_owned(name, config, function)

    with validate_launch_arguments(name, function) as launch_config:
        if isinstance(launch_config, Sweep):
            launch_config.launch(execute)
            return
    hydra.main(config_name=name, config_path=launch_config, version_base="1.3")(execute)()
