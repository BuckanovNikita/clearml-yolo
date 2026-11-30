"""Freeze CY launch descriptions into owner-private queue snapshots."""

import hashlib
import json
import os
import re
import sys
from collections.abc import Sequence
from importlib.metadata import distributions, version
from importlib.util import find_spec
from pathlib import Path

from omegaconf import OmegaConf

from clearml_yolo.scheduling.composition import Command, bind_devices, compose_launches
from clearml_yolo.scheduling.runtime import write_path
from cy_queue.core.queue import JobSnapshot, ResourceRequest

__all__ = [
    "Command",
    "bind_devices",
    "compose_snapshots",
    "package_identity",
    "validate_snapshot",
    "write_execution_config",
]


def package_identity() -> str:
    """Hash actual installed/editable code, so equal versions cannot mask changed code."""
    digest = hashlib.sha256()
    digest.update(sys.version.encode())
    environment = sorted((item.metadata["Name"], item.version) for item in distributions())
    digest.update(json.dumps(environment).encode())
    digest.update(version("clearml-yolo").encode())
    for module in ("clearml_yolo", "cy_queue"):
        digest.update(module.encode())
        spec = find_spec(module)
        if spec is None or spec.origin is None:
            raise RuntimeError(f"Cannot locate installed module {module}")
        root = Path(spec.origin).resolve().parent
        for source in sorted(root.rglob("*")):
            if not source.is_file() or "__pycache__" in source.parts:
                continue
            digest.update(source.relative_to(root).as_posix().encode())
            digest.update(b"\0")
            digest.update(hashlib.sha256(source.read_bytes()).digest())
    return f"cy-merged-v1:{digest.hexdigest()}"


def validate_snapshot(snapshot: JobSnapshot) -> None:
    if re.fullmatch(r"[0-9a-f]{64}", snapshot.package_identity):
        raise ValueError(
            "Queued snapshot belongs to a separate CY and cy-queue installation; "
            "drain it using the original installation or cancel and resubmit"
        )
    if snapshot.package_version != version("clearml-yolo"):
        raise ValueError("Queued package version changed; resubmit with the current installation")
    if snapshot.package_identity != package_identity():
        raise ValueError("Queued package identity changed; resubmit with the current installation")
    if Path(snapshot.interpreter).absolute() != Path(sys.executable).absolute():
        raise ValueError(
            "Queued interpreter changed; the recorded interpreter started a different Python executable "
            "(a launcher or an alias); resubmit by running cy-queue submit with the real Python interpreter, "
            "not through a launcher or an alias"
        )
    if not Path(snapshot.project_root).is_dir() or not Path(snapshot.cwd).is_dir():
        raise ValueError("Queued project or working directory is no longer available")
    if snapshot.command not in {"pipeline", "train"}:
        raise ValueError("This queue protocol executes pipeline or train snapshots only")


def compose_snapshots(
    arguments: Sequence[str],
    request: ResourceRequest,
    *,
    project_root: Path,
    command: Command = "pipeline",
) -> tuple[JobSnapshot, ...]:
    """Expand and validate the entire batch before a storage adapter receives any job."""
    launches = compose_launches(command, arguments, project_root=project_root)
    identity = package_identity()
    return tuple(
        JobSnapshot(
            command=command,
            label=launch.label,
            config_json=launch.config_json,
            project_root=str(project_root.resolve()),
            cwd=str(Path.cwd()),
            interpreter=str(Path(sys.executable).absolute()),
            package_version=version("clearml-yolo"),
            package_identity=identity,
            request=request,
        )
        for launch in launches
    )


def write_execution_config(snapshot: JobSnapshot, count: int, directory: Path) -> Path:
    validate_snapshot(snapshot)
    os.environ["CY_HOME"] = snapshot.project_root
    frozen = OmegaConf.create(json.loads(snapshot.config_json))
    try:
        config = bind_devices(frozen, count)
    except (TypeError, ValueError) as error:
        raise ValueError(f"Incompatible queued configuration: {error}. Resubmit with a clean model recipe.") from error
    target = write_path(directory / "queued.yaml")
    descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
        stream.write(OmegaConf.to_yaml(config, resolve=True))
    return target
