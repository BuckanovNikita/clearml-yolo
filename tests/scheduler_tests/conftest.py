"""Isolate process-wide runtime configuration between tests."""

import json
import os
import subprocess
from pathlib import Path
from typing import Any

import pytest

from scheduler_tests.ddp_gpu_harness import Evidence, GPUOptions


@pytest.fixture
def queue_memory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Inject only the NVML boundary into real, otherwise unmodified guardians."""
    memory = tmp_path / "gpu-memory.json"
    memory.write_text(json.dumps(dict.fromkeys(("GPU-a", "GPU-b", "GPU-c", "GPU-test"), 0)))
    monkeypatch.setenv("CY_TEST_QUEUE_MEMORY", str(memory))
    directory = Path(__file__).parent / "queue_nvml"
    inherited = os.environ.get("PYTHONPATH", "")
    monkeypatch.setenv("PYTHONPATH", str(directory) + (os.pathsep + inherited if inherited else ""))
    return memory


@pytest.fixture
def short_guardian_grace(monkeypatch: pytest.MonkeyPatch) -> None:
    original = subprocess.Popen

    def launch(argv: list[str], **options: Any) -> subprocess.Popen[bytes]:
        if argv[1:3] == ["-m", "cy_queue.adapters.queue.guardian"]:
            argv = [
                argv[0],
                "-c",
                (
                    "from cy_queue.adapters.queue import guardian; "
                    "guardian._OWNER_SHUTDOWN_GRACE_SECONDS=0.6; guardian.main()"
                ),
                argv[3],
            ]
        return original(argv, **options)

    monkeypatch.setattr(subprocess, "Popen", launch)


@pytest.fixture(autouse=True)
def isolate_host_coordination(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep in-process locks and namespaces out of the real host-wide directory.

    Subprocesses do not see this patch, and `monkeypatch.undo()` removes it, so their
    scripts and records pass an explicit local root.
    """
    from cy_queue.adapters.queue import coordination

    monkeypatch.setattr(coordination, "_DEFAULT_ROOT", tmp_path / "host-coordination")


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Keep ordinary pytest offline, while an explicit GPU selection fails missing opt-in."""
    explicit_file = any("test_native_ddp_gpu.py" in value for value in config.args)
    if config.getoption("--run-ddp-gpu") or "ddp_gpu" in config.option.markexpr or explicit_file:
        return
    selected = [item for item in items if item.get_closest_marker("ddp_gpu") is None]
    removed = [item for item in items if item.get_closest_marker("ddp_gpu") is not None]
    items[:] = selected
    if removed:
        config.hook.pytest_deselected(items=removed)


@pytest.fixture
def ddp_gpu_options(request: pytest.FixtureRequest) -> GPUOptions:
    """Retain evidence for explicit selections that omit authorization or required options."""
    config = request.config
    options = GPUOptions(
        devices=config.getoption("--ddp-devices"),
        project=config.getoption("--ddp-clearml-project"),
        artifacts=Path(config.getoption("--ddp-artifacts") or ".tmp/ddp-results"),
        timeout=config.getoption("--ddp-timeout"),
        cleanup_timeout=config.getoption("--ddp-cleanup-timeout"),
    )
    missing = [
        name for name in ("--ddp-devices", "--ddp-clearml-project", "--ddp-artifacts") if not config.getoption(name)
    ]
    if not config.getoption("--run-ddp-gpu"):
        missing.insert(0, "--run-ddp-gpu")
    if missing:
        evidence = Evidence(options, "selection-error")
        with evidence.retained():
            raise ValueError(f"Physical DDP selection requires {' '.join(missing)}; evidence: {evidence.root}")
    return options
