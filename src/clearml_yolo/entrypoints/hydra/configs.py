"""Shared native Hydra groups for training and prediction overrides."""

import os
import socket
from importlib.resources import files
from typing import Any, override

from hydra.conf import HelpConf, HydraConf, JobConf, RunDir, SweepDir
from hydra.core.config_search_path import ConfigSearchPath
from hydra.core.config_store import ConfigStore
from hydra.core.plugins import Plugins
from hydra.plugins.search_path_plugin import SearchPathPlugin
from hydra_zen import make_config, store
from omegaconf import DictConfig, OmegaConf

from clearml_yolo.adapters.storage.filesystem import cy_home
from clearml_yolo.adapters.yolo.config import native_defaults, prediction_defaults, stage_settings
from clearml_yolo.core.models import PRESETS, model_preset
from clearml_yolo.entrypoints.hydra.declarations import COMMAND_DECLARATIONS, command_values
from clearml_yolo.entrypoints.hydra.transforms import (
    model_selections,
    native_overlay,
    profile_values,
)

RUN_STAMP_RESOLVER = "cy_run_token"
HYDRA_RUN_DIR = "${cy_home:}/outputs/${now:%Y-%m-%d}/${now:%H-%M-%S}-${cy_run_token:}"
PREDICTION_COMMANDS = frozenset({"train", "predict", "val", "pipeline", "compare"})
NATIVE_COMMANDS = PREDICTION_COMMANDS | {"export"}
SCHEMA_GROUP = "_cy_schemas"
CONFIG_MODULE = "clearml_yolo.entrypoints.hydra.defaults"


class ApplicationSearchPath(SearchPathPlugin):
    """Keep packaged public YAML available after the user's configuration directory."""

    @override
    def manipulate_search_path(self, search_path: ConfigSearchPath) -> None:
        search_path.append(provider="clearml-yolo", path=f"pkg://{CONFIG_MODULE}")


def command_schema(name: str) -> DictConfig:
    """Return authoritative fields without inheriting a user's local YAML search path."""
    config = OmegaConf.structured(store[SCHEMA_GROUP, name])
    if not isinstance(config, DictConfig):
        raise TypeError("Built-in command defaults must be a mapping")
    return config


def command_document(name: str, selection: str) -> DictConfig:
    """Materialize an editable command base with its explicit composition defaults."""
    template = files(CONFIG_MODULE).joinpath(f"{name}.yaml").read_text(encoding="utf-8")
    config = OmegaConf.merge(OmegaConf.create(template), command_schema(name))
    if not isinstance(config, DictConfig):
        raise TypeError("Built-in command document must be a mapping")
    for entry in config.defaults:
        if isinstance(entry, DictConfig) and "model" in entry:
            entry.model = selection
    return config


def _schema(node: Any, *, name: str, group: str = "", package: str = "_global_") -> None:
    store(node, name=name, group=f"{SCHEMA_GROUP}/{group}" if group else SCHEMA_GROUP, package=package)


def _token() -> str:
    return f"{socket.gethostname()}-{os.getpid()}"


def _hydra_conf(help_config: HelpConf | None = None) -> HydraConf:
    conf = HydraConf(
        job=JobConf(chdir=False),
        run=RunDir(dir=HYDRA_RUN_DIR),
        sweep=SweepDir(dir="${cy_home:}/multirun/${now:%Y-%m-%d}/${now:%H-%M-%S}-${cy_run_token:}"),
    )
    if help_config is not None:
        conf.help = help_config
    return conf


def _selectable_group_lines(name: str) -> list[str]:
    """List the groups a user can pick for one command, in Hydra's `group: options` style."""
    template = files(CONFIG_MODULE).joinpath(f"{name}.yaml").read_text(encoding="utf-8")
    document = OmegaConf.create(template)
    if not isinstance(document, DictConfig):
        raise TypeError("Built-in command defaults must be a mapping")
    entries = document.get("defaults", [])
    composed = {key for entry in entries if isinstance(entry, DictConfig) for key in entry}
    lines: dict[str, str] = {}
    if "model" in composed:
        for backend, presets in PRESETS.items():
            # cy-export executes Faster R-CNN only; other presets are rejected at validation.
            if name == "export" and backend != "fasterrcnn":
                continue
            group = "model" if backend == "ultralytics" else f"model/{backend}"
            lines[group] = "ultralytics" if backend == "ultralytics" else ", ".join(sorted(presets))
    if "transforms" in composed:
        lines["transforms"] = ", ".join(sorted(("default", "albumentations")))
    return [f"{group}: {options}" for group, options in sorted(lines.items())]


def command_help(name: str, command: str) -> HelpConf:
    """Build `--help` text that names the public command and lists only selectable groups.

    Hydra lists every registered group except `hydra/*`, which would expose the internal
    schema and packaged-default groups. Its template is a `string.Template`, so literal
    text escapes `$`.
    """
    lines = _selectable_group_lines(name)
    groups = "\n".join(lines) if lines else "This command has no selectable groups."
    template = (
        "${hydra.help.header}\n"
        "== Configuration groups ==\n"
        "Compose your configuration from those groups (group=option)\n\n"
        f"{groups.replace('$', '$$')}\n\n"
        "== Config ==\n"
        "Override anything in the config (foo.bar=value)\n\n"
        "$CONFIG\n"
        "${hydra.help.footer}\n"
    )
    return HelpConf(
        app_name=command,
        header="${hydra.help.app_name}\n",
        footer="Use --hydra-help to view Hydra specific help\n",
        template=template,
    )


def register_command_help(name: str, command: str) -> None:
    """Replace the Hydra configuration in Hydra's own store with one whose help belongs to `command`.

    Call it after `store.add_to_hydra_store`, which writes the import-time entry.
    """
    ConfigStore.instance().store(
        name="config",
        group="hydra",
        node=_hydra_conf(command_help(name, command)),
        provider="clearml-yolo",
    )


def register_configs() -> None:
    """Register application commands without importing model runtime dependencies."""
    Plugins.instance().register(ApplicationSearchPath)
    OmegaConf.register_new_resolver(RUN_STAMP_RESOLVER, _token, replace=True)
    OmegaConf.register_new_resolver("cy_home", lambda: str(cy_home()), replace=True)
    store(_hydra_conf())
    OmegaConf.register_new_resolver(
        "cy_dataset_format", lambda backend: "ndjson" if backend == "ultralytics" else "coco", replace=True
    )
    for selection in model_selections():
        group, name = f"model/{selection}".rsplit("/", maxsplit=1)
        _schema(model_preset(selection).public_recipe(), group=group, name=name, package="model")
    _schema(stage_settings(native_defaults(), "train"), group="ultralytics", name="default", package="ultralytics")
    _schema(prediction_defaults(), group="ultralytics_predict", name="default", package="ultralytics_predict")
    for profile in ("default", "albumentations"):
        _schema(profile_values(profile), group="transforms", name=profile, package="transforms")
        for selection in model_selections():
            group, name = f"transform_overrides/{selection}_{profile}".rsplit("/", maxsplit=1)
            _schema(native_overlay(selection, profile), group=group, name=name, package="_global_")
    for name in COMMAND_DECLARATIONS:
        values = OmegaConf.to_container(OmegaConf.structured(make_config(**command_values(name))), resolve=False)
        _schema(values, name=name)


register_configs()
