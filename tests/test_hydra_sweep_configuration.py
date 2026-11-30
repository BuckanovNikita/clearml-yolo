"""Saved Hydra mode and sweep parameters have identical direct/queued semantics."""

import os
import subprocess
import sys
from pathlib import Path

import pytest
from omegaconf import OmegaConf


def _configuration(root: Path, *, mode: str | None, epochs: str = "1,2") -> Path:
    root.mkdir(parents=True, exist_ok=True)
    config = {
        "defaults": ["pipeline", "_self_"],
        "ground_truth": "input.csv",
        "hydra": {"mode": mode, "sweeper": {"params": {"ultralytics.epochs": epochs}}},
    }
    OmegaConf.save(OmegaConf.create(config), root / "sweep.yaml")
    return root


@pytest.mark.parametrize("mode_source", ["cli", "saved", "flag_precedence"])
@pytest.mark.parametrize("leaf", ["multirun.yaml", "1/.hydra/config.yaml"])
def test_effective_direct_multirun_checks_every_destination_before_start(
    tmp_path: Path, mode_source: str, leaf: str
) -> None:
    root = tmp_path / "workspace"
    selected = root / "selected"
    target = selected / leaf
    target.parent.mkdir(parents=True)
    outside = tmp_path / "outside"
    outside.write_text("preserved")
    target.symlink_to(outside)
    config = _configuration(root / "config", mode="MULTIRUN" if mode_source == "saved" else "RUN")
    arguments = [
        "--config-dir",
        str(config),
        "--config-name",
        "sweep",
        f"hydra.sweep.dir={selected}",
    ]
    if mode_source == "cli":
        arguments.append("hydra.mode=MULTIRUN")
    elif mode_source == "flag_precedence":
        arguments.append("-m")
    script = """
from clearml_yolo.entrypoints.hydra import common
common.execute_owned = lambda *args: print('WORKFLOW_STARTED', flush=True)
from clearml_yolo.application.use_cases.pipeline import run_pipeline
common.launch('pipeline', run_pipeline)
"""
    result = subprocess.run(  # noqa: S603 - inert real Hydra pipeline
        [sys.executable, "-c", script, *arguments],
        cwd=root,
        env=dict(os.environ, CY_HOME=str(root)),
        text=True,
        capture_output=True,
        timeout=30,
        check=False,
    )
    assert result.returncode != 0, result.stdout + result.stderr
    assert "CY_HOME" in result.stderr
    assert "WORKFLOW_STARTED" not in result.stdout
    assert outside.read_text() == "preserved"


@pytest.mark.parametrize("override", ["model.train.epochs=3", "model.source_dir=null", "++model.source_dir=null"])
def test_direct_model_sweep_preflights_every_family(
    tmp_path: Path, override: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DETECTOR_MODELS", "deimv2/s,fcos/resnet50_fpn")
    monkeypatch.setenv("SWEEP_EPOCHS", "1,2")
    config = tmp_path / "config"
    config.mkdir()
    (config / "family.yaml").write_text(
        "defaults: [train, _self_]\nground_truth: input.csv\n"
        "hydra:\n  mode: MULTIRUN\n  sweeper:\n    params:\n"
        "      model: ${oc.env:DETECTOR_MODELS}\n      model.train.epochs: ${oc.env:SWEEP_EPOCHS}\n"
        """      clearml.task_name: '"${model.backend}-${hydra:job.num}"'\n"""
    )
    script = """
from clearml_yolo.application.use_cases.train import train
from clearml_yolo.entrypoints.hydra import common
def record(name, config, function):
    print(f'WORKFLOW_STARTED {config.clearml.task_name} {config.model.train.epochs}', flush=True)
common.execute_owned = record
common.launch('train', train)
"""
    result = subprocess.run(  # noqa: S603 - real Hydra launch with an inert workflow
        [sys.executable, "-c", script, "--config-dir", str(config), "--config-name", "family", override],
        cwd=tmp_path,
        env=dict(os.environ, CY_HOME=str(tmp_path)),
        text=True,
        capture_output=True,
        timeout=30,
        check=False,
    )
    started = [line for line in result.stdout.splitlines() if line.startswith("WORKFLOW_STARTED")]
    if override == "model.train.epochs=3":
        assert result.returncode == 0, result.stderr
        assert started == ["WORKFLOW_STARTED deimv2-0 3", "WORKFLOW_STARTED fcos-1 3"]
    else:
        assert result.returncode != 0
        assert "fcos/resnet50_fpn" in result.stderr
        assert "model.source_dir" in result.stderr
        assert started == []
        assert not list(tmp_path.rglob("multirun.yaml"))


def test_multirun_checks_the_default_model_manifest_destination(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    outside = tmp_path / "outside"
    config = workspace / "config"
    config.mkdir()
    (config / "family.yaml").write_text(
        "defaults: [train, _self_]\nground_truth: input.csv\n"
        "hydra:\n  sweep:\n    dir: ${oc.env:CY_SWEEP_PARENT_${model.backend}}/sweep\n"
    )
    script = """
from clearml_yolo.application.use_cases.train import train
from clearml_yolo.entrypoints.hydra import common
common.execute_owned = lambda *args: print('WORKFLOW_STARTED', flush=True)
common.launch('train', train)
"""
    result = subprocess.run(  # noqa: S603 - real Hydra launch into test-owned directories
        [
            sys.executable,
            "-c",
            script,
            "-m",
            "--config-dir",
            str(config),
            "--config-name",
            "family",
            "model=deimv2/s,fcos/resnet50_fpn",
        ],
        cwd=workspace,
        env=dict(
            os.environ,
            CY_HOME=str(workspace),
            CY_SWEEP_PARENT_ultralytics=str(outside),
            CY_SWEEP_PARENT_deimv2=str(workspace),
            CY_SWEEP_PARENT_fcos=str(workspace),
        ),
        text=True,
        capture_output=True,
        timeout=30,
        check=False,
    )
    assert result.returncode != 0
    assert "CY_HOME" in result.stderr
    assert "WORKFLOW_STARTED" not in result.stdout
    assert not outside.exists()


def test_direct_train_rejects_later_missing_model_before_first_task(tmp_path: Path) -> None:
    script = """
from clearml_yolo.application.use_cases.train import train
from clearml_yolo.entrypoints.hydra import common
common.execute_owned = lambda *args: print('WORKFLOW_STARTED', flush=True)
common.launch('train', train)
"""
    result = subprocess.run(  # noqa: S603 - fixed CY entrypoint and recording execution boundary
        [sys.executable, "-c", script, "-m", "ground_truth=input.csv", "ultralytics.model=yolo11n.pt,null"],
        cwd=tmp_path,
        env=dict(os.environ, CY_HOME=str(tmp_path)),
        text=True,
        capture_output=True,
        timeout=30,
        check=False,
    )
    assert result.returncode != 0
    assert "Set ultralytics.model explicitly" in result.stderr
    assert "WORKFLOW_STARTED" not in result.stdout
    assert not list(tmp_path.rglob("multirun.yaml"))
