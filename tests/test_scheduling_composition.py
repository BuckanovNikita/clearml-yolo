"""Exercise the submission API without creating tasks or launching models."""

import json
from pathlib import Path

import pytest
from omegaconf import OmegaConf

from clearml_yolo.scheduling.composition import Command, bind_devices, compose_launches, worker_module


@pytest.mark.parametrize("command", ["train", "pipeline"])
def test_sweep_launches_freeze_job_local_values(tmp_path: Path, command: Command) -> None:
    launches = compose_launches(
        command,
        ["-m", "ground_truth=input.csv", "ultralytics.epochs=1,2", "clearml.task_name=job-${hydra:job.num}"],
        project_root=tmp_path,
    )
    assert [job.label for job in launches] == ["job-0", "job-1"]
    assert [json.loads(job.config_json)["ultralytics"]["epochs"] for job in launches] == [1, 2]
    assert worker_module(command) == f"clearml_yolo.entrypoints.{command}"


def test_unsupported_snapshot_command_names_the_supported_workers() -> None:
    with pytest.raises(ValueError, match=r"^Choose pipeline or train for queue execution$"):
        worker_module("unavailable")


def test_device_binding_preserves_cpu_and_submission_values() -> None:
    config = OmegaConf.create({"ultralytics": {"device": "cuda"}, "ultralytics_predict": {"device": "cpu"}})
    bound = bind_devices(config, 2)
    assert bound.ultralytics.device == [0, 1]
    assert bound.ultralytics_predict.device == "cpu"
    assert config.ultralytics.device == "cuda"


@pytest.mark.parametrize("command", ["train", "pipeline"])
@pytest.mark.parametrize("selection", ["rfdetr/nano", "fcos/swin_tiny", "deimv2/s", "fasterrcnn/resnet50_fpn"])
def test_queue_admission_preserves_the_effective_native_dataset_format(
    tmp_path: Path, command: Command, selection: str
) -> None:
    overrides = [f"model={selection}", "ground_truth=truth.csv"]
    for option in ([], ["dataset_format=coco"]):
        (launch,) = compose_launches(command, [*overrides, *option], project_root=tmp_path)
        assert json.loads(launch.config_json)["dataset_format"] == "coco"
    for invalid in ("flat", "ndjson", "unknown", "null"):
        with pytest.raises(ValueError, match=f"dataset_format must be coco for {selection}"):
            compose_launches(command, [*overrides, f"dataset_format={invalid}"], project_root=tmp_path)
