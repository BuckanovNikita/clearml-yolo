"""Resolve native Hydra launch semantics before direct or queued effects."""

from collections.abc import Callable, Generator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from secrets import choice

from hydra._internal.callbacks import Callbacks
from hydra._internal.core_plugins.basic_sweeper import BasicSweeper
from hydra.core.global_hydra import GlobalHydra
from hydra.core.override_parser.overrides_parser import OverridesParser
from hydra.core.plugins import Plugins
from hydra.errors import ConfigCompositionException
from hydra.types import HydraContext, RunMode
from omegaconf import DictConfig, OmegaConf, open_dict
from omegaconf.errors import ConfigAttributeError, ConfigKeyError, InterpolationResolutionError

from clearml_yolo.adapters.storage.filesystem import write_path


def task_overrides(config: DictConfig) -> list[str]:
    """Keep job-local interpolations unresolved until the job context exists."""
    values = OmegaConf.to_container(config.hydra.overrides.task, resolve=False)
    if not isinstance(values, list) or any(not isinstance(value, str) for value in values):
        raise TypeError("Hydra task overrides must be a list of strings")
    return [str(value) for value in values]


def new_multirun_tag() -> str:
    """Create an independent group for one launch or queued submission."""
    words = (
        "amber",
        "birch",
        "bloom",
        "brook",
        "cedar",
        "cloud",
        "coral",
        "dawn",
        "delta",
        "dune",
        "elm",
        "fern",
        "field",
        "flint",
        "forest",
        "frost",
        "grove",
        "harbor",
        "hazel",
        "hill",
        "iris",
        "lake",
        "maple",
        "meadow",
        "moon",
        "oak",
        "pine",
        "river",
        "stone",
        "sun",
        "valley",
        "willow",
    )
    phrase = "-".join(choice(words) for _ in range(6))
    return f"multirun-{datetime.now(UTC):%Y%m%d-%H%M%S}-{phrase}"


def tag_multirun_job(config: DictConfig, tag: str) -> None:
    """Append the launch-owned group to a job, preserving its explicit tags."""
    tags = list(config.clearml.tags)
    if tag not in tags:
        with open_dict(config.clearml):
            config.clearml.tags = [*tags, tag]


@dataclass(frozen=True)
class Sweep:
    """Hydra's launch configuration, without applying job fields to its default model."""

    configuration: DictConfig
    batches: list[list[list[str]]]

    def launch(self, execute: Callable[[DictConfig], None]) -> None:
        directory = write_path(self.configuration.hydra.sweep.dir)
        manifest = write_path(directory / "multirun.yaml")
        callbacks = Callbacks(self.configuration)
        context = HydraContext(config_loader=GlobalHydra.instance().config_loader(), callbacks=callbacks)
        name = self.configuration.hydra.job.config_name
        callbacks.on_multirun_start(config=self.configuration, config_name=name)
        launcher = Plugins.instance().instantiate_launcher(
            hydra_context=context, task_function=execute, config=self.configuration
        )
        # Launch the exact expansion checked by preflight, including the order of
        # shuffled choices and job-local interpolations keyed by hydra:job.num.
        directory.mkdir(parents=True, exist_ok=True)
        OmegaConf.save(self.configuration, manifest)
        first = 0
        for batch in self.batches:
            for result in launcher.launch(batch, initial_job_idx=first):
                _ = result.return_value  # Hydra raises the original job failure on access.
            first += len(batch)
        callbacks.on_multirun_end(config=self.configuration, config_name=name)


@contextmanager
def _model_composition_errors() -> Generator[None, None, None]:
    """Show the selected family and full CLI path when Hydra rejects an absent field."""
    try:
        yield
    except ConfigCompositionException as error:
        cause = error.__cause__
        if not isinstance(cause, (ConfigAttributeError, ConfigKeyError)) or cause.parent_node is None:
            raise
        root = cause.parent_node._get_root()  # noqa: SLF001 - OmegaConf exposes no public root accessor.
        path = str(cause.full_key).split(".", 1)[0]
        if path not in {"model", "ultralytics", "ultralytics_predict", "dataset_format"}:
            raise
        selection = OmegaConf.select(root, "model.backend")
        if selection is None:
            raise
        if selection != "ultralytics":
            selection = f"{selection}/{OmegaConf.select(root, 'model.preset')}"
        # Hydra includes the complete supplied key on the first line even when its
        # underlying OmegaConf error names only the first missing parent.
        raise ValueError(f"model={selection}: {str(error).splitlines()[0]}") from error


def _saved_sweep_arguments(config: DictConfig, task: list[str]) -> list[str]:
    parameters = config.hydra.sweeper.get("params")
    if not parameters:
        return []
    # Resolve static domains (including environment-provided lists) in the root.
    # A parameter that reads a changing job field must keep its interpolation
    # until Hydra composes an individual member and supplies hydra:job.num.
    job_fields = {"model", "ultralytics", "ultralytics_predict", "dataset_format", "transforms"}
    job_fields.update(str(key).split("=", 1)[0].lstrip("+~").split(".", 1)[0] for key in [*parameters, *task])
    static = OmegaConf.masked_copy(config, [str(key) for key in config if key == "hydra" or key not in job_fields])
    arguments = []
    for key, raw in parameters.items_ex(resolve=False):
        try:
            value = static.hydra.sweeper.params[key]
        except InterpolationResolutionError:
            value = raw
        arguments.append(f"{key}={value}")
    return arguments


def compose_jobs(name: str, overrides: list[str], *, multirun: bool) -> tuple[Sweep | None, tuple[DictConfig, ...]]:
    """Expand CLI and saved sweep parameters against each concrete selection."""
    hydra = GlobalHydra.instance().hydra
    if hydra is None:
        raise RuntimeError("Hydra initialization did not provide a composer")
    parser = OverridesParser.create(config_loader=hydra.config_loader)
    parsed = parser.parse_overrides(overrides)
    # A model sweep has no concrete family at the root. Compose shared controls
    # there; apply model settings only when composing each concrete job.
    root_overrides = [
        raw
        for raw, item in zip(overrides, parsed, strict=True)
        if item.key_or_group.split(".", 1)[0] not in {"model", "ultralytics", "ultralytics_predict", "dataset_format"}
        or item.key_or_group == "model"
    ]
    probe = hydra.compose_config(
        config_name=name,
        overrides=root_overrides,
        run_mode=RunMode.MULTIRUN,
        validate_sweep_overrides=False,
    )
    if not multirun and probe.hydra.mode != RunMode.MULTIRUN:
        if any(item.is_sweep_override() for item in parsed):
            raise ValueError("Use -m or hydra.mode=MULTIRUN to expand a Hydra sweep")
        with _model_composition_errors():
            single = hydra.compose_config(
                config_name=name, overrides=[*overrides, "hydra.mode=RUN"], run_mode=RunMode.RUN
            )
        return None, (single,)
    configuration = hydra.compose_config(
        config_name=name, overrides=[*root_overrides, "hydra.mode=MULTIRUN"], run_mode=RunMode.MULTIRUN
    )
    for plugin in ("sweeper", "launcher"):
        expected = (
            "hydra._internal.core_plugins.basic_sweeper.BasicSweeper"
            if plugin == "sweeper"
            else "hydra._internal.core_plugins.basic_launcher.BasicLauncher"
        )
        if configuration.hydra[plugin]._target_ != expected:
            raise ValueError(
                "cy supports sequential BasicSweeper/BasicLauncher sweeps; use cy-queue for concurrent execution"
            )
    task = [raw for raw, item in zip(overrides, parsed, strict=True) if not item.is_hydra_override()]
    configuration.hydra.overrides.task = task
    arguments = _saved_sweep_arguments(configuration, task)
    batches = BasicSweeper.split_arguments(
        parser.parse_overrides([*arguments, *task]), configuration.hydra.sweeper.max_batch_size
    )
    with _model_composition_errors():
        jobs = tuple(
            hydra.config_loader.load_sweep_config(configuration, values) for batch in batches for values in batch
        )
    if not jobs:
        raise ValueError("Hydra sweep must produce at least one job")
    return Sweep(configuration, batches), jobs
