"""Selected detector configuration composes without native SDK initialization."""

from pathlib import Path

import pytest
from hydra import compose, initialize_config_dir, initialize_config_module
from hydra_zen import store
from omegaconf import OmegaConf

from clearml_yolo.application.use_cases.predict import predict
from clearml_yolo.application.use_cases.train import train
from clearml_yolo.core.models import PRESETS
from clearml_yolo.entrypoints.hydra.config_tree import dump_config_tree
from clearml_yolo.entrypoints.hydra.sweeps import compose_jobs
from clearml_yolo.entrypoints.hydra.validation import validate_wrapper_keys


@pytest.mark.parametrize(
    "selection",
    [f"{backend}/{preset}" for backend, presets in PRESETS.items() if backend != "ultralytics" for preset in presets],
)
def test_model_group_selects_typed_settings_before_training(selection: str) -> None:
    store.add_to_hydra_store(overwrite_ok=True)
    with initialize_config_module(config_module="hydra_zen.wrapper", version_base="1.3"):
        config = compose(
            config_name="train",
            overrides=[f"model={selection}", "model.train.device=cpu", "ground_truth=truth.csv"],
        )
    validate_wrapper_keys(config, train)
    assert config.model.backend == selection.split("/", maxsplit=1)[0]
    assert config.model.train.device == "cpu"


def test_selected_model_export_contains_only_required_groups(tmp_path: Path) -> None:
    paths = dump_config_tree(tmp_path, command="cy-train", model="rfdetr/small")
    assert {path.relative_to(tmp_path).as_posix() for path in paths} == {
        "cy-train.yaml",
        "train.yaml",
        "model/rfdetr/small.yaml",
        "transforms/default.yaml",
        "transforms/albumentations.yaml",
        "transform_overrides/rfdetr/small_default.yaml",
        "transform_overrides/rfdetr/small_albumentations.yaml",
    }
    with initialize_config_dir(config_dir=str(tmp_path), version_base="1.3"):
        config = compose(config_name="cy-train", overrides=["model.train.epochs=2"])
    assert config.model.backend == "rfdetr"
    assert config.model.train.epochs == 2


def test_unknown_native_setting_rejected_before_training() -> None:
    store.add_to_hydra_store(overwrite_ok=True)
    with initialize_config_module(config_module="hydra_zen.wrapper", version_base="1.3"):
        config = compose(config_name="train", overrides=["model=rfdetr/small", "+model.train.epohs=2"])
    with pytest.raises(ValueError, match="epohs"):
        validate_wrapper_keys(config, train)


@pytest.mark.parametrize(
    "override",
    [
        "ultralytics.epochs=100",
        "ultralytics.device=cpu",
        "ultralytics_predict.conf=0.9",
        "ultralytics_predict.classes=[0]",
    ],
)
def test_native_selection_rejects_changed_inactive_yolo_groups(override: str) -> None:
    store.add_to_hydra_store(overwrite_ok=True)
    with initialize_config_module(config_module="hydra_zen.wrapper", version_base="1.3"):
        config = compose(config_name="train", overrides=["model=rfdetr/small", f"++{override}"])
    with pytest.raises(ValueError, match=r"inactive.*model\.(train|predict)"):
        validate_wrapper_keys(config, train)


@pytest.mark.parametrize("device", ["cpu", "cuda:3"])
def test_initial_mixed_model_multirun_accepts_native_overrides(monkeypatch: pytest.MonkeyPatch, device: str) -> None:
    selections = ("deimv2/s", "rfdetr/nano", "fasterrcnn/resnet50_fpn")
    resolutions = {"deimv2": 128, "rfdetr": 64, "fasterrcnn": 128}
    for backend, resolution in resolutions.items():
        monkeypatch.setenv(f"CY_TEST_IMGSZ_{backend}", str(resolution))
    overrides = [
        "ground_truth=truth.csv",
        'model.train.imgsz="${oc.decode:${oc.env:CY_TEST_IMGSZ_${model.backend}}}"',
        'model.predict.imgsz="${oc.decode:${oc.env:CY_TEST_IMGSZ_${model.backend}}}"',
        f"model.predict.device={device}",
        "model.predict.batch=2",
        "model.predict.conf=0.001",
    ]
    store.add_to_hydra_store(overwrite_ok=True)
    with initialize_config_module(config_module="hydra_zen.wrapper", version_base="1.3"):
        sweep, jobs = compose_jobs("predict", [f"model={','.join(selections)}", *overrides], multirun=True)
        assert sweep is not None
        for selection, expanded in zip(selections, jobs, strict=True):
            job = OmegaConf.masked_copy(expanded, [str(key) for key in expanded if key != "hydra"])
            validate_wrapper_keys(job, predict)
            backend, preset = selection.split("/")
            assert job.model.backend == backend
            assert job.model.preset == preset
            assert job.model.predict.imgsz == resolutions[backend]
            assert job.model.train.imgsz == resolutions[backend]
            assert job.model.predict.device == device
            assert job.model.predict.batch == 2


def test_default_model_schema_preserves_authoritative_yolo_settings() -> None:
    store.add_to_hydra_store(overwrite_ok=True)
    with initialize_config_module(config_module="hydra_zen.wrapper", version_base="1.3"):
        config = compose(
            config_name="train",
            overrides=["ultralytics.epochs=2", "ultralytics_predict.batch=8"],
        )
    validate_wrapper_keys(config, train)
    assert config.model.backend == "ultralytics"
    assert config.ultralytics.epochs == 2
    assert config.ultralytics_predict.batch == 8
    assert config.ultralytics_predict.imgsz == 960


@pytest.mark.parametrize("declaration", ["ultralytics: {}", "ultralytics_predict: null"])
def test_saved_empty_inactive_group_fails_preflight(tmp_path: Path, declaration: str) -> None:
    dump_config_tree(tmp_path, command="cy-train", model="rfdetr/small")
    wrapper = tmp_path / "cy-train.yaml"
    with wrapper.open("a", encoding="utf-8") as stream:
        stream.write(f"\n{declaration}\n")
    with initialize_config_dir(config_dir=str(tmp_path), version_base="1.3"):
        config = compose(config_name="cy-train")
    with pytest.raises(ValueError, match=rf"{declaration.split(':', maxsplit=1)[0]} is inactive for rfdetr/small"):
        validate_wrapper_keys(config, train)


@pytest.mark.parametrize("override", ["+model.predict.conff=0.5", "model.predict.batch=0"])
def test_active_group_retains_native_setting_validation(override: str) -> None:
    store.add_to_hydra_store(overwrite_ok=True)
    with initialize_config_module(config_module="hydra_zen.wrapper", version_base="1.3"):
        config = compose(config_name="predict", overrides=["model=rfdetr/nano", override])
    with pytest.raises(ValueError, match=r"conff|batch"):
        validate_wrapper_keys(config, predict)


@pytest.mark.parametrize(
    ("selection", "path", "value"),
    [
        ("ultralytics", "model.train.epochs", "100"),
        ("ultralytics", "model.train", "{}"),
        ("ultralytics", "model.predict", "null"),
        ("ultralytics", "model.predict.device", "cpu"),
        ("rfdetr/small", "model.train.backbone_weights", "null"),
        ("rfdetr/nano", "model.source_dir", "null"),
        ("fcos/swin_tiny", "model.source_dir", "null"),
        ("deimv2/s", "model.train.grad_accum_steps", "1"),
        ("deimv2/s", "model.predict.half", "false"),
        ("rfdetr/nano", "model.predict.iou", "0.7"),
    ],
)
def test_explicit_inactive_settings_fail_for_selected_family(selection: str, path: str, value: str) -> None:
    store.add_to_hydra_store(overwrite_ok=True)
    with initialize_config_module(config_module="hydra_zen.wrapper", version_base="1.3"):
        config = compose(config_name="train", overrides=[f"model={selection}", f"++{path}={value}"])
    with pytest.raises(ValueError, match=rf"{path} is inactive for {selection}"):
        validate_wrapper_keys(config, train)


@pytest.mark.parametrize("mapping", ['${oc.decode:"{grad_accum_steps:1}"}', "${oc.create:{grad_accum_steps:1}}"])
def test_interpolated_native_training_group_rejects_an_inactive_field(mapping: str) -> None:
    store.add_to_hydra_store(overwrite_ok=True)
    with initialize_config_module(config_module="hydra_zen.wrapper", version_base="1.3"):
        config = compose(config_name="train", overrides=["model=deimv2/s"])
    # A user file can interpolate a mapping; only its keys need to be read here.
    config.model.train = mapping
    with pytest.raises(ValueError, match=r"model\.train\.grad_accum_steps is inactive for deimv2/s"):
        validate_wrapper_keys(config, train)


@pytest.mark.parametrize("selection", ["fasterrcnn/swin_tiny", "fcos/swin_tiny"])
def test_family_prediction_and_training_defaults_are_reusable(selection: str) -> None:
    store.add_to_hydra_store(overwrite_ok=True)
    with initialize_config_module(config_module="hydra_zen.wrapper", version_base="1.3"):
        config = compose(
            config_name="predict", overrides=[f"model={selection}", "model.predict.iou=0.7", "model.train.epochs=100"]
        )
    validate_wrapper_keys(config, predict)
    assert config.model.predict.iou == 0.7
    assert config.model.train.epochs == 100
