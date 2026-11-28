"""Pipeline routing rejects conflicting native and stage-owned outputs."""

from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from typing import Any

import pytest

import clearml_yolo.entrypoints.hydra.configs  # noqa: F401 - register Hydra configs
from clearml_yolo.adapters.clearml.session import ClearMLConfig
from clearml_yolo.application.contracts import require_specified_candidate
from clearml_yolo.application.ports import WorkflowDependencies
from clearml_yolo.application.use_cases.pipeline import routed_native
from clearml_yolo.core.publication import FiftyOneConfig, PublicationReceipt
from native_config_helpers import prediction_config, training_settings
from test_clearml_report import warnings_log as warnings_log  # noqa: PLC0414 - fixture export
from workflow_dependencies import background_csv, patch_workflow
from workflow_dependencies import (
    workflow_dependencies as workflow_dependencies,  # noqa: PLC0414 - fixture export
)


@pytest.fixture(autouse=True)
def fake_result_producers(monkeypatch: pytest.MonkeyPatch, workflow_dependencies: WorkflowDependencies) -> None:
    """These routing tests stub nested stages; adapter lifecycle has separate coverage."""
    for method in (
        "declare_result_producers",
        "complete_result_producer",
        "preserve_training_success",
        "record_pipeline_outcome",
    ):
        monkeypatch.setattr(workflow_dependencies.tracking, method, lambda *_a, **_k: None)


def test_routing_fills_only_output_ownership(tmp_path: Path) -> None:
    result = routed_native({"device": [0, 1], "batch": -1}, tmp_path, "train")
    assert result == {"device": [0, 1], "batch": -1, "project": str(tmp_path), "name": "train"}


@pytest.mark.parametrize("settings", [{"project": "/different"}, {"name": "different"}, {"save_dir": "/different"}])
def test_conflicting_native_routing_fails(tmp_path: Path, settings: dict[str, str]) -> None:
    with pytest.raises(ValueError, match="run_dir"):
        routed_native(settings, tmp_path, "train")


def test_hydra_pipeline_passes_real_stage_objects(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, workflow_dependencies: WorkflowDependencies
) -> None:
    from types import SimpleNamespace
    from typing import Any

    from hydra import compose, initialize_config_module
    from hydra_zen import store, zen

    from clearml_yolo.application.use_cases import pipeline

    calls: list[Any] = []
    (tmp_path / "actual.pt").write_bytes(b"checkpoint")
    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "init_task", lambda *a, **k: object())
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        pipeline,
        "record_run_configuration",
        lambda *a, **k: None,
    )
    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "point_latest_at", lambda *a: None)
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        pipeline,
        "run_training",
        lambda params, tracking, **kwargs: SimpleNamespace(
            weights=tmp_path / "actual.pt",
            cleaned_ground_truth=tmp_path / "cleaned.csv",
            dataset_reference=tmp_path / "data.yaml",
        ),
    )
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        pipeline,
        "run_prediction",
        lambda *a, **k: SimpleNamespace(predictions=tmp_path / "run" / "predictions.csv"),
    )

    def evaluate(*args: object, **kwargs: object) -> SimpleNamespace:
        calls.append(kwargs["evaluation"])
        destination = args[2]
        assert isinstance(destination, Path)
        destination.mkdir()
        return SimpleNamespace(best_confidences={"val": {"cat": 0.5}, "test": {"cat": 0.5}}, evaluations={})

    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "compute_metrics", evaluate)
    store.add_to_hydra_store(overwrite_ok=True)
    with initialize_config_module(config_module="hydra_zen.wrapper", version_base="1.3"):
        config = compose(
            config_name="pipeline",
            overrides=[
                f"run_dir={tmp_path / 'run'}",
                f"ground_truth={background_csv(tmp_path / 'explicit.csv')}",
                "skip_compare=true",
                "skip_report=true",
                "fiftyone.enabled=false",
            ],
        )
    result = zen(partial(pipeline.run_pipeline, deps=workflow_dependencies))(config)
    assert result["weights"] == tmp_path / "actual.pt"
    assert calls[0].iou_threshold == 0.5


@pytest.mark.parametrize("remote", [False, True])
def test_pipeline_routes_cleaned_truth_and_prediction_policy_after_csv_training(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    workflow_dependencies: WorkflowDependencies,
    remote: bool,
) -> None:
    from types import SimpleNamespace

    from clearml_yolo.application.contracts import ResolvedGroundTruth
    from clearml_yolo.application.use_cases import pipeline

    cleaned = tmp_path / "cleaned.csv"
    (tmp_path / "actual.pt").write_bytes(b"checkpoint")
    calls: dict[str, Any] = {"truth": [], "uploads": [], "resolve": [], "warnings": []}
    source = background_csv(tmp_path / "source.csv")
    resolved = ResolvedGroundTruth(path=source, dataset_id="dataset-id" if remote else None)
    monkeypatch.setattr(
        workflow_dependencies.ground_truth_repository,
        "resolve",
        lambda ref: calls["resolve"].append(ref) or resolved,
    )
    monkeypatch.setattr(
        workflow_dependencies.resources,
        "log",
        lambda level, *args: calls["warnings"].append(args) if level == "WARNING" else None,
    )
    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "init_task", lambda *args, **kwargs: object())
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        pipeline,
        "point_latest_at",
        lambda *args, **kwargs: None,
    )
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        pipeline,
        "record_run_configuration",
        lambda _task, values: calls["uploads"].extend(values.items()),
    )

    def training(*args: Any, **kwargs: Any) -> SimpleNamespace:
        assert kwargs["ground_truth"] == resolved
        assert kwargs["dataset_format"] == "flat"
        assert kwargs["required_splits"] == ["train", "val", "test"]
        return SimpleNamespace(
            weights=tmp_path / "actual.pt",
            cleaned_ground_truth=cleaned,
            dataset_reference=tmp_path / "data.yaml",
        )

    def prediction(*args: Any, **kwargs: Any) -> SimpleNamespace:
        calls["truth"].append(args[1].path)
        assert args[1].dataset_id == resolved.dataset_id
        # The training group remains independent; prediction's owned group has
        # already applied CSV class policy and is the only inference input.
        assert args[4]["classes"] == [1]
        assert kwargs["ultralytics_predict"]["classes"] is None
        return SimpleNamespace(predictions=tmp_path / "run" / "predictions.csv")

    def metrics(*args: Any, **kwargs: Any) -> SimpleNamespace:
        calls["truth"].append(args[1].path)
        assert args[1].dataset_id == resolved.dataset_id
        Path(args[2]).mkdir(parents=True)
        return SimpleNamespace(best_confidences={"val": {"cat": 0.5}}, evaluations={})

    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "run_training", training)
    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "run_prediction", prediction)
    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "compute_metrics", metrics)
    pipeline.run_pipeline(
        ultralytics=training_settings() | {"model": "architecture.pt", "classes": [1], "task": "detect"},
        ultralytics_predict=prediction_config() | {"classes": [0]},
        metrics={"evaluation": object(), "calibration_split": "val"},
        report={"report_config_path": None},
        compare={"baseline_model": object(), "q": 0.05, "bootstrap_iterations": 1, "seed": 0},
        clearml=ClearMLConfig(),
        ground_truth={"dataset_id": "dataset-id"} if remote else str(source),
        splits=["test"],
        run_dir=tmp_path / "run",
        dataset_format="flat",
        skip_compare=True,
        skip_report=True,
        fiftyone=FiftyOneConfig(enabled=False),
        deps=workflow_dependencies,
    )
    assert calls["truth"] == [cleaned, cleaned]
    assert len(calls["resolve"]) == int(remote)
    assert len(calls["warnings"]) == int(not remote)
    assert (
        "prediction_data_overrides",
        {"ultralytics_predict": {"classes": {"requested": [0], "effective": None}}},
    ) in calls["uploads"]


def test_pipeline_preflights_once_and_publishes_effective_outputs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, workflow_dependencies: WorkflowDependencies
) -> None:
    from types import SimpleNamespace

    from clearml_yolo.application.use_cases import pipeline
    from clearml_yolo.application.use_cases.metrics import EvaluationConfig

    source = tmp_path / "source.csv"
    background_csv(source, ("a.jpg", "val"))
    cleaned = tmp_path / "cleaned.csv"
    predictions = tmp_path / "run" / "predictions.csv"
    evaluation_path = tmp_path / "run/metrics/evaluation_test.json"
    checkpoint = tmp_path / "run/detect/train/weights/best.pt"
    task = SimpleNamespace(id="pipeline-task")
    events: list[str] = []
    requests: list[Any] = []
    nested: list[FiftyOneConfig] = []

    class FakePublisher:
        enabled = True

        def preflight(self) -> None:
            events.append("preflight")

        def publish(self, request: Any) -> PublicationReceipt:
            events.append("publish")
            requests.append(request)
            return PublicationReceipt(
                dataset_complete=True,
                run_complete=True,
                payload_paths={},
                published_at=datetime(2026, 9, 29, tzinfo=UTC),
                dataset_name="clearml-yolo-fixture",
                task_id="pipeline-task",
                run_key="pipeline-task",
                ground_truth_sha256="effective-hash",
                source_ground_truth_sha256="source-hash",
                dataset_reused=False,
                sample_count=1,
                fields={"evaluation_test": "evaluation_test_pipeline-task"},
            )

    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "init_task", lambda *_args, **_kwargs: task)
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        pipeline,
        "create_publisher",
        lambda _config: FakePublisher(),
    )
    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "point_latest_at", lambda *_args: None)
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        pipeline,
        "record_run_configuration",
        lambda *_args, **_kwargs: None,
    )
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        "clearml_yolo.application.use_cases.publication.record_run_configuration",
        lambda *_args: None,
    )

    def train(*_args: Any, **_kwargs: Any) -> SimpleNamespace:
        events.append("train")
        cleaned.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
        checkpoint.parent.mkdir(parents=True)
        checkpoint.write_text("weights", encoding="utf-8")
        return SimpleNamespace(weights=checkpoint, cleaned_ground_truth=cleaned)

    def predict(*_args: Any, **kwargs: Any) -> SimpleNamespace:
        nested.append(kwargs["fiftyone"])
        predictions.write_text("image_name\na\n", encoding="utf-8")
        return SimpleNamespace(predictions=predictions)

    def metrics(*_args: Any, **kwargs: Any) -> SimpleNamespace:
        nested.append(kwargs["fiftyone"])
        evaluation_path.parent.mkdir(parents=True)
        evaluation_path.write_text("{}", encoding="utf-8")
        return SimpleNamespace(best_confidences={"test": {"cat": 0.5}}, evaluations={"test": evaluation_path})

    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "run_training", train)
    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "run_prediction", predict)
    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "compute_metrics", metrics)
    evaluation = EvaluationConfig()
    pipeline.run_pipeline(
        ultralytics=training_settings() | {"model": "architecture.pt"},
        ultralytics_predict=prediction_config(),
        metrics={"evaluation": evaluation, "calibration_split": "val"},
        report={"report_config_path": None},
        compare={"baseline_model": None, "q": 0.05, "bootstrap_iterations": 1, "seed": 0},
        clearml=ClearMLConfig(),
        ground_truth=str(source),
        splits=["test"],
        run_dir=tmp_path / "run",
        skip_compare=True,
        skip_report=True,
        fiftyone=FiftyOneConfig(),
        deps=workflow_dependencies,
    )
    assert events == ["preflight", "train", "publish"]
    assert len(nested) == 2
    assert all(not config.enabled for config in nested)
    request = requests[0]
    assert request.task_id == "pipeline-task"
    assert request.ground_truth == cleaned
    assert request.source_ground_truth == source
    assert request.predictions == predictions
    assert request.prediction_splits == ["val", "test"]
    assert request.evaluations == {"test": evaluation_path}
    assert request.metadata == {
        "model": str(checkpoint),
        "evaluation": evaluation.model_dump(mode="json") | {"calibration_split": "val"},
    }
    assert (tmp_path / "run" / "fiftyone_publication.json").is_file()


@pytest.mark.parametrize("existing", [False, True])
def test_pipeline_publishes_only_existing_predictions_when_prediction_is_skipped(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    existing: bool,
    workflow_dependencies: WorkflowDependencies,
) -> None:
    from types import SimpleNamespace

    from clearml_yolo.application.use_cases import pipeline
    from clearml_yolo.application.use_cases.metrics import EvaluationConfig

    predictions = tmp_path / "run" / "predictions.csv"
    predictions.parent.mkdir()
    if existing:
        predictions.write_text("image_name\na\n", encoding="utf-8")
    requests: list[Any] = []

    class FakePublisher:
        enabled = True

        def preflight(self) -> None:
            pass

        def publish(self, request: Any) -> PublicationReceipt:
            requests.append(request)
            return PublicationReceipt(
                dataset_complete=True,
                run_complete=True,
                payload_paths={},
                published_at=datetime(2026, 9, 29, tzinfo=UTC),
                dataset_name="fixture",
                task_id="pipeline-task",
                run_key="pipeline-task",
                ground_truth_sha256="hash",
                source_ground_truth_sha256="hash",
                dataset_reused=True,
                sample_count=1,
                fields={},
            )

    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        pipeline,
        "init_task",
        lambda *_args, **_kwargs: SimpleNamespace(id="pipeline-task"),
    )
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        pipeline,
        "create_publisher",
        lambda _config: FakePublisher(),
    )
    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "point_latest_at", lambda *_args: None)
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        "clearml_yolo.application.use_cases.publication.record_run_configuration",
        lambda *_args: None,
    )
    pipeline.run_pipeline(
        ultralytics=training_settings(),
        ultralytics_predict=prediction_config(),
        metrics={"evaluation": EvaluationConfig(), "calibration_split": "val"},
        report={"report_config_path": None},
        compare={"baseline_model": None, "q": 0.05, "bootstrap_iterations": 1, "seed": 0},
        clearml=ClearMLConfig(),
        ground_truth=str(background_csv(tmp_path / "truth.csv")),
        splits=["test"],
        run_dir=tmp_path / "run",
        weights="best.pt",
        skip_train=True,
        skip_predict=True,
        skip_metrics=True,
        skip_compare=True,
        skip_report=True,
        fiftyone=FiftyOneConfig(),
        deps=workflow_dependencies,
    )
    assert requests[0].predictions == (predictions if existing else None)
    assert requests[0].prediction_splits is None


def test_pipeline_publication_failure_warns_and_preserves_predictions(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    warnings_log: list[str],
    workflow_dependencies: WorkflowDependencies,
) -> None:
    from types import SimpleNamespace

    from clearml_yolo.application.use_cases import pipeline
    from clearml_yolo.application.use_cases.metrics import EvaluationConfig

    predictions = tmp_path / "run" / "predictions.csv"

    class FailingPublisher:
        enabled = True

        def preflight(self) -> None:
            pass

        def publish(self, _request: Any) -> PublicationReceipt:
            raise RuntimeError("publication failed")

    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        pipeline,
        "init_task",
        lambda *_args, **_kwargs: SimpleNamespace(id="pipeline-task"),
    )
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        pipeline,
        "create_publisher",
        lambda _config: FailingPublisher(),
    )
    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "point_latest_at", lambda *_args: None)

    def predict(*_args: Any, **kwargs: Any) -> SimpleNamespace:
        assert not kwargs["fiftyone"].enabled
        predictions.write_text("image_name\na\n", encoding="utf-8")
        return SimpleNamespace(predictions=predictions)

    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "run_prediction", predict)
    pipeline.run_pipeline(
        ultralytics=training_settings(),
        ultralytics_predict=prediction_config(),
        metrics={"evaluation": EvaluationConfig(), "calibration_split": "val"},
        report={"report_config_path": None},
        compare={"baseline_model": None, "q": 0.05, "bootstrap_iterations": 1, "seed": 0},
        clearml=ClearMLConfig(),
        ground_truth=str(background_csv(tmp_path / "truth.csv")),
        splits=["test"],
        run_dir=tmp_path / "run",
        weights="best.pt",
        skip_train=True,
        skip_metrics=True,
        skip_compare=True,
        skip_report=True,
        fiftyone=FiftyOneConfig(),
        deps=workflow_dependencies,
    )
    assert predictions.read_text(encoding="utf-8") == "image_name\na\n"
    assert not (tmp_path / "run" / "fiftyone_publication.json").exists()
    assert any("publication failed" in warning for warning in warnings_log)


@pytest.mark.parametrize("explicit", ["none", "run_dir", "run_id"])
def test_pipeline_uses_active_task_root_and_preserves_explicit_routing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    explicit: str,
    workflow_dependencies: WorkflowDependencies,
) -> None:
    from types import SimpleNamespace

    from clearml_yolo.application.use_cases import pipeline

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("CY_HOME", str(tmp_path))
    task = SimpleNamespace(name="actual/task", id="unique-id", get_project_name=lambda: "team/project")
    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "init_task", lambda *a, **k: task)
    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "point_latest_at", lambda *a: None)
    captured: dict[str, Any] = {}

    def predict(*args: Any, **kwargs: Any) -> SimpleNamespace:
        captured.update(kwargs)
        return SimpleNamespace(predictions=args[2])

    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "run_prediction", predict)
    run_dir = tmp_path / "explicit" if explicit == "run_dir" else None
    run_id = "custom" if explicit == "run_id" else None
    result = pipeline.run_pipeline(
        training_settings(),
        prediction_config(),
        {},
        {},
        {},
        ClearMLConfig(),
        background_csv(tmp_path / "truth.csv"),
        run_dir=run_dir,
        run_id=run_id,
        weights="weights.pt",
        skip_train=True,
        skip_metrics=True,
        skip_compare=True,
        skip_report=True,
        fiftyone=FiftyOneConfig(enabled=False),
        deps=workflow_dependencies,
    )
    expected = {
        "none": tmp_path / "runs/team%2Fproject/actual%2Ftask-unique-id",
        "run_dir": tmp_path / "explicit",
        "run_id": tmp_path / "runs/custom",
    }[explicit]
    assert result["run_dir"] == expected
    assert result["predictions"] == expected / "predictions.csv"
    assert set(captured["splits"]) == {"train", "val", "test"}
    assert captured["fiftyone"].enabled is False
    assert captured["ultralytics_predict"]["project"] == str(expected / "native")


@pytest.mark.parametrize(
    "reference",
    [
        "s3://bucket/model.pt",
        "https://example.com/model.pt",
        "ul://user/project/model",
        "./explicit-model.pt",
        "bare-model.pt",
    ],
)
def test_pipeline_preserves_model_reference_at_prediction_handoff(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reference: str,
    workflow_dependencies: WorkflowDependencies,
) -> None:
    from types import SimpleNamespace

    from clearml_yolo.application.use_cases import pipeline

    monkeypatch.setenv("CY_HOME", str(tmp_path))
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        pipeline,
        "init_task",
        lambda *_args, **_kwargs: object(),
    )
    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "point_latest_at", lambda *_args: None)
    received: list[str | Path] = []

    def predict(
        weights: str | Path,
        _truth: str | Path,
        output: str | Path,
        *_args: object,
        **_kwargs: object,
    ) -> SimpleNamespace:
        received.append(weights)
        return SimpleNamespace(predictions=Path(output))

    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "run_prediction", predict)
    pipeline.run_pipeline(
        training_settings(),
        prediction_config(),
        {},
        {},
        {},
        ClearMLConfig(),
        background_csv(tmp_path / "truth.csv"),
        run_dir=tmp_path / "run",
        weights=reference,
        skip_train=True,
        skip_metrics=True,
        skip_compare=True,
        skip_report=True,
        fiftyone=FiftyOneConfig(enabled=False),
        deps=workflow_dependencies,
    )
    assert received == [reference]


def test_pipeline_comparison_reuses_an_existing_local_checkpoint_string(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, workflow_dependencies: WorkflowDependencies
) -> None:
    from clearml_yolo.application.use_cases import pipeline
    from clearml_yolo.application.use_cases.compare import InferenceConfig, ModelRef
    from clearml_yolo.application.use_cases.metrics import EvaluationConfig

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("CY_HOME", str(tmp_path))
    checkpoint = tmp_path / "model.pt"
    checkpoint.write_bytes(b"downloaded native checkpoint")
    received: list[ModelRef] = []
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        pipeline,
        "init_task",
        lambda *_args, **_kwargs: object(),
    )
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        pipeline,
        "run_comparison",
        lambda **kwargs: received.append(kwargs["candidate_model"]),
    )
    pipeline._compare_and_report(
        {},
        str(checkpoint),
        {"cat": 0.3},
        tmp_path / "truth.csv",
        tmp_path,
        ClearMLConfig(),
        InferenceConfig(conf=0.001, iou=0.7, imgsz=96, batch=1, device="cpu"),
        EvaluationConfig(),
        {},
        True,
        deps=workflow_dependencies,
    )
    assert received[0].weights == checkpoint
    require_specified_candidate(received[0])


def test_pipeline_local_comparison_rejects_unresolved_remote_references(
    tmp_path: Path, workflow_dependencies: WorkflowDependencies
) -> None:
    from clearml_yolo.application.use_cases import pipeline
    from clearml_yolo.application.use_cases.compare import InferenceConfig
    from clearml_yolo.application.use_cases.metrics import EvaluationConfig

    with pytest.raises(ValueError, match="resolve remote weights before comparison"):
        pipeline._compare_and_report(
            {},
            "s3://bucket/model.pt",
            {"cat": 0.3},
            tmp_path / "truth.csv",
            tmp_path,
            ClearMLConfig(),
            InferenceConfig(conf=0.001, iou=0.7, imgsz=96, batch=1, device="cpu"),
            EvaluationConfig(),
            {},
            True,
            deps=workflow_dependencies,
        )


def test_pipeline_comparison_uses_its_native_candidate_source_task(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, workflow_dependencies: WorkflowDependencies
) -> None:
    from types import SimpleNamespace

    from clearml_yolo.application.use_cases import pipeline
    from clearml_yolo.application.use_cases.compare import InferenceConfig, ModelRef
    from clearml_yolo.application.use_cases.metrics import EvaluationConfig

    received: list[ModelRef] = []
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        pipeline,
        "init_task",
        lambda *_args, **_kwargs: SimpleNamespace(id="owner"),
    )
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        pipeline,
        "run_comparison",
        lambda **kwargs: received.append(kwargs["candidate_model"]),
    )
    pipeline._compare_and_report(
        {},
        tmp_path / "best.pt",
        {"cat": 0.3},
        tmp_path / "truth.csv",
        tmp_path,
        ClearMLConfig(),
        InferenceConfig(conf=0.001, iou=0.7, imgsz=96, batch=1, device="cpu"),
        EvaluationConfig(),
        {},
        True,
        candidate_task_id="owner",
        deps=workflow_dependencies,
    )
    assert received[0].source == "clearml"
    require_specified_candidate(received[0])
    assert received[0].task_id == "owner"
    assert received[0].thresholds is None


@pytest.mark.parametrize("explicit", [False, True])
def test_cache_cannot_live_inside_pipeline_run(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    explicit: bool,
    workflow_dependencies: WorkflowDependencies,
) -> None:
    from clearml_yolo.application.use_cases import pipeline

    monkeypatch.setenv("CY_HOME", str(tmp_path))
    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "init_task", lambda *a, **k: object())
    with pytest.raises(ValueError, match="outside run_dir"):
        pipeline.run_pipeline(
            ground_truth=background_csv(tmp_path / "source.csv"),
            ultralytics=training_settings(),
            ultralytics_predict={},
            clearml=ClearMLConfig(),
            run_dir=tmp_path,
            metrics={},
            report={},
            compare={},
            dataset_cache_dir=tmp_path / "cache" if explicit else None,
            fiftyone=FiftyOneConfig(enabled=False),
            deps=workflow_dependencies,
        )


def test_explicit_cache_inside_the_run_dir_is_rejected_whatever_the_default_cache(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    workflow_dependencies: WorkflowDependencies,
) -> None:
    from clearml_yolo.application.use_cases import pipeline

    # The default cache lies under CY_HOME, outside the run directory; only the given one is inside.
    monkeypatch.setenv("CY_HOME", str(tmp_path))
    patch_workflow(monkeypatch, workflow_dependencies, pipeline, "init_task", lambda *a, **k: object())
    run_dir = tmp_path / "run"
    with pytest.raises(ValueError, match="dataset_cache_dir must be outside run_dir"):
        pipeline.run_pipeline(
            ground_truth=background_csv(tmp_path / "source.csv"),
            ultralytics=training_settings(),
            ultralytics_predict={},
            clearml=ClearMLConfig(),
            run_dir=run_dir,
            metrics={},
            report={},
            compare={},
            dataset_cache_dir=run_dir / "cache",
            fiftyone=FiftyOneConfig(enabled=False),
            deps=workflow_dependencies,
        )
