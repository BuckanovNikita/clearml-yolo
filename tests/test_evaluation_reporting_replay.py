"""One portable set of detections exercises the CY evaluation and reporting handoff."""

import hashlib
import json
from collections.abc import Callable, Generator
from contextlib import contextmanager
from functools import partial
from pathlib import Path
from shutil import copyfile
from typing import Any

import numpy as np
import pandas as pd
import pytest
from digital_metrics.comparison import compare_paired
from openpyxl import load_workbook  # type: ignore[import-untyped]
from PIL import Image

from clearml_yolo.adapters.evaluation.comparison import DefaultStatistics
from clearml_yolo.adapters.storage.identity import checkpoint_sha256, write_checkpoint_identity
from clearml_yolo.application.contracts import (
    ClearMLConfig,
    InferenceConfig,
    ModelRef,
    ScoredResolution,
    VocabularyReport,
)
from clearml_yolo.application.ports import WorkflowDependencies
from clearml_yolo.application.use_cases.compare import compare
from clearml_yolo.application.use_cases.metrics import compute_metrics
from clearml_yolo.application.use_cases.pipeline import _compare_and_report
from clearml_yolo.application.use_cases.report import report
from clearml_yolo.core.comparison.assemble import build_comparison_rows, build_comparison_rows_with_statistics
from clearml_yolo.core.evaluation.models import EvaluatedSplit, EvaluationConfig
from clearml_yolo.core.identity import IdentityLinks, ModelIdentity
from clearml_yolo.core.publication import FiftyOneConfig
from test_shared_extraction_compatibility import _workbook_observation

FIXTURE = Path(__file__).parent / "fixtures" / "evaluation-reporting"
PROTOCOL = json.loads((FIXTURE / "protocol.json").read_text(encoding="utf-8"))
INFERENCE = InferenceConfig(conf=0.001, iou=0.7, imgsz=640, batch=1, device="cpu")


@pytest.fixture
def truth_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, workflow_dependencies: WorkflowDependencies) -> Path:
    """Replace checkpoint inference and external service access with recorded inputs."""
    truth_path = tmp_path / "ground_truth.csv"
    copyfile(FIXTURE / "truth.csv", truth_path)
    for name in pd.read_csv(truth_path)["image_name"].unique():
        Image.new("RGB", (110, 30)).save(tmp_path / name)
    for role, model in PROTOCOL["models"].items():
        weights = tmp_path / f"{role}.pt"
        weights.write_bytes(model["checkpoint_text"].encode())
        identity = ModelIdentity(
            model_name=model["label"], checkpoint_sha256=checkpoint_sha256(weights), model_id=model["model_id"]
        )
        write_checkpoint_identity(weights, identity)
    deps = workflow_dependencies
    monkeypatch.setattr(deps.tracking, "init_task", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(deps.repository, "latest_completed_task_id", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(deps.model, "resolution_of", lambda *_args: ScoredResolution(trained_at=640, scored_at=640))
    monkeypatch.setattr(deps.model, "trained_imgsz", lambda *_args: 640)

    def infer(
        weights: Path, truth: pd.DataFrame, split: str, output: Path, **_kwargs: Any
    ) -> tuple[pd.DataFrame, VocabularyReport]:
        supplied = deps.storage.read_detection_csv(FIXTURE / f"{weights.stem}.csv")
        scope = truth[truth["split"] == split]
        predictions = supplied[supplied["image_name"].isin(scope["image_name"])].reset_index(drop=True)
        predictions.to_csv(output, index=False)
        classes = set(PROTOCOL["models"][weights.stem]["thresholds"])
        annotated = set(scope["instance_label"].dropna())
        return predictions, VocabularyReport(
            model_classes=sorted(classes),
            unknown_to_model=sorted(annotated - classes),
            unknown_to_ground_truth=sorted(classes - annotated),
        )

    def counts(identity: ModelIdentity) -> dict[str, dict[str, int]] | None:
        for model in PROTOCOL["models"].values():
            if model["label"] == identity.model_name:
                populations: dict[str, dict[str, int]] | None = model["population_counts"]
                return populations
        raise AssertionError(f"Unexpected checkpoint identity {identity}")

    monkeypatch.setattr(deps.model, "reinfer_split", infer)

    def links(_task: object, identity: ModelIdentity) -> IdentityLinks:
        return (
            IdentityLinks(model_url=PROTOCOL["models"][identity.model_id]["model_url"])
            if identity.model_id
            else IdentityLinks()
        )

    monkeypatch.setattr(deps.tracking, "identity_links", links)
    monkeypatch.setattr(deps.tracking, "population_counts", counts)
    return truth_path


def _model(directory: Path, role: str) -> ModelRef:
    model = PROTOCOL["models"][role]
    return ModelRef(
        source="local", weights=directory / f"{role}.pt", label=model["label"], thresholds=model["thresholds"]
    )


def test_metrics_csv_scores_that_round_to_float32_endpoints(
    tmp_path: Path, truth_path: Path, workflow_dependencies: WorkflowDependencies
) -> None:
    predictions = tmp_path / "predictions.csv"
    predictions.write_text(
        "image_name,instance_label,bbox_x_tl,bbox_y_tl,bbox_x_br,bbox_y_br,confidence\n"
        "val.png,001,0,0,10,10,1.00000001\n"
        "val.png,=part,20,0,30,10,-1e-50\n",
        encoding="utf-8",
    )
    result = compute_metrics(
        predictions,
        truth_path,
        tmp_path / "metrics",
        ClearMLConfig(),
        EvaluationConfig(),
        splits=["val"],
        model_label=PROTOCOL["models"]["candidate"]["label"],
        deps=workflow_dependencies,
    )
    payload = json.loads(result.evaluations["val"].read_text())
    assert [(row["label"], row["confidence"], row["status"]) for row in payload["predictions"]] == [
        ("001", 1.0, "TP"),
        ("=part", 0.0, "TP"),
    ]


def test_metrics_calibration_lineage_and_pr(
    tmp_path: Path, truth_path: Path, workflow_dependencies: WorkflowDependencies
) -> None:
    result = compute_metrics(
        FIXTURE / "candidate.csv",
        truth_path,
        tmp_path / "metrics",
        ClearMLConfig(),
        EvaluationConfig(**PROTOCOL["evaluation"]),
        splits=["test"],
        calibration_split=PROTOCOL["calibration_split"],
        fiftyone=FiftyOneConfig(enabled=False),
        model_label=PROTOCOL["models"]["candidate"]["label"],
        deps=workflow_dependencies,
    )
    _assert_evaluation_workbook(result.output_dir / "metrics_evaluation_test.xlsx")
    payload = json.loads(result.evaluations["test"].read_text())
    assert payload["schema_version"] == 1
    assert payload["image_names"] == ["a.png", "b.png", "c.png", "d.png", "empty.png"]
    assert payload["thresholds"] == {
        "001": float(np.float32(0.65)),
        "=part": float(np.float32(0.6)),
        "neither": 0,
        "new": 0,
        "old": 0,
        "silent": 0,
        "unused": 0,
    }
    assert payload["report"]["average_precisions"]["unused"]["ap50"] is None
    curve = next(curve for curve in payload["report"]["pr_curves"] if curve["class_name"] == "001")
    assert curve["confidence"] == np.array([0.875, 0.875, 0.85, 0.79, 0.55, 0.4], dtype=np.float32).tolist()
    assert curve["tp"] == [1, 1, 2, 3, 4, 4]
    assert curve["fp"] == [0, 1, 1, 1, 1, 2]
    assert curve["ap50"] == payload["report"]["average_precisions"]["001"]["ap50"] == pytest.approx(0.8483333423733713)
    assert {(row["gt_index"], row["pred_index"], row["status"]) for row in payload["matches"]} == {
        (0, 2, "TP"),
        (1, 3, "TP"),
        (2, 4, "TP"),
        (3, None, "FN"),
        (4, 6, "TP"),
        (5, None, "FN"),
        (6, None, "FN"),
        (7, 7, "TP"),
        (8, None, "FN"),
        (None, 8, "FP"),
    }
    rows = pd.read_csv(result.output_dir / "metrics_evaluation_test_prediction_matches.csv")
    assert rows.columns.tolist() == [
        "image_name",
        "instance_label",
        "bbox_x_tl",
        "bbox_y_tl",
        "bbox_x_br",
        "bbox_y_br",
        "confidence",
        "source_row_id",
        "object_id",
        "predict_type",
    ]
    assert rows["source_row_id"].tolist() == [f"pred:{n}" for n in (0, 1, 2, 4, 5, 6, 7, 8, 9, 10)]
    assert rows["predict_type"].tolist() == [
        "filtered",
        "filtered",
        "TP",
        "TP",
        "TP",
        "filtered",
        "TP",
        "TP",
        "FP",
        "filtered",
    ]


def _workbook_digest(path: Path) -> str:
    """Fingerprint resolved styles, values, types, drawings and print layout, omitting ZIP timestamps."""
    observed = _workbook_observation(path)
    workbook = load_workbook(path)
    try:
        for sheet, stored in zip(workbook, observed["sheets"], strict=True):
            stored["links"] = [
                (cell.coordinate, cell.hyperlink.target) for row in sheet for cell in row if cell.hyperlink
            ]
            stored["footer"] = sheet.oddFooter.left.text
    finally:
        workbook.close()
    return hashlib.sha256(json.dumps(observed, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def _assert_evaluation_workbook(path: Path) -> None:
    """Check the literal labels and the applicable semantic workbook digest."""
    expected = json.loads((FIXTURE / "workbooks-literal-labels.json").read_text(encoding="utf-8"))[path.name]
    for data_only in (False, True):
        workbook = load_workbook(path, data_only=data_only)
        try:
            for sheet, coordinates in expected["literal_cells"].items():
                for coordinate in coordinates:
                    cell = workbook[sheet][coordinate]
                    assert (cell.value, cell.data_type) == ("=part", "s"), (path.name, sheet, coordinate, data_only)
        finally:
            workbook.close()
    # Independently derived from the verified CY 0.53.3 metrics workbook by round-tripping
    # only per_class!F2:F3 (0.65 and 0.6) through float32 and Excel serialization.
    digests = json.loads((FIXTURE / "workbooks-float32-confidence.json").read_text(encoding="utf-8"))
    assert _workbook_digest(path) == digests.get(path.name, expected["sha256"])


def _assert_reports(memory: Path, replay: Path) -> None:
    expected = json.loads((FIXTURE / "workbooks.json").read_text(encoding="utf-8"))
    for route, path in [("memory", memory), ("replay", replay)]:
        assert _workbook_digest(path) == expected[route][path.name]
        workbook = load_workbook(path)
        try:
            assert {"Report issues", "Unknown training count"} <= set(workbook.sheetnames)
            unknown = list(workbook["Unknown training count"].values)
            assert any("candidate" in row and "001" in row for row in unknown)
            assert not any("baseline" in row and "=part" in row for row in unknown)
        finally:
            workbook.close()


def test_pipeline_and_manifest_report_share_the_scientific_evidence(
    tmp_path: Path,
    truth_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    workflow_dependencies: WorkflowDependencies,
) -> None:
    deps = workflow_dependencies
    evaluations: list[EvaluatedSplit] = []
    events: list[tuple[str, str | None]] = []

    @contextmanager
    def progress(_label: str, **_options: Any) -> Generator[Callable[[str | None], None], None, None]:
        yield lambda label: events.append(("class", label))

    def observe(level: str, message: str, *_args: Any) -> None:
        if message.startswith(("The precision bootstrap", "Comparison assembled")):
            events.append((level, message))

    monkeypatch.setattr(deps.resources, "progress_callback", progress)
    monkeypatch.setattr(deps.resources, "log", observe)
    monkeypatch.setattr(deps.tracking, "publish_evaluation", lambda _t, value, *_a, **_kw: evaluations.append(value))
    published: list[pd.DataFrame] = []
    monkeypatch.setattr(
        deps.tracking, "report_comparison", lambda _task, _split, rows, _methodology: published.append(rows)
    )
    config = {name: PROTOCOL[name] for name in ("bootstrap_iterations", "seed", "q")}
    candidate = PROTOCOL["models"]["candidate"]
    result = _compare_and_report(
        {"baseline_model": _model(tmp_path, "baseline"), **config},
        tmp_path / "candidate.pt",
        candidate["thresholds"],
        truth_path,
        tmp_path,
        ClearMLConfig(),
        INFERENCE,
        EvaluationConfig(**PROTOCOL["evaluation"]),
        {},
        False,
        model_label=candidate["label"],
        deps=deps,
    )
    paired = result["comparison"]
    _assert_evaluation_workbook(paired.workbook)
    replay = report(paired.manifest.parent, tmp_path / "replay", ClearMLConfig(), deps=deps)
    for reports in ("dev_reports", "business_reports"):
        _assert_reports(getattr(result["reports"], reports)["test"], getattr(replay, reports)["test"])
    assert len(evaluations) == 2
    assert paired.classes_compared == 2
    assert paired.classes_excluded == 5
    (workflow_rows,) = published
    pd.testing.assert_frame_equal(workflow_rows, _expected_comparison())
    expected_science = json.loads((FIXTURE / "science.json").read_text())
    for role, evaluated in zip(("baseline", "candidate"), evaluations, strict=True):
        expected = expected_science[role]
        for curve in expected["pr_curves"]:
            curve["confidence"] = np.asarray(curve["confidence"], dtype=np.float32).tolist()
        assert _scientific_evidence(evaluated) == expected
    _assert_statistics(evaluations, events)
    _assert_candidate_lineage(evaluations[1])


def _scientific_evidence(evaluated: EvaluatedSplit) -> dict[str, Any]:
    report_data = evaluated.evaluation_payload.report
    assert report_data is not None
    return {
        "thresholds": evaluated.thresholds,
        "pr_curves": [curve.model_dump() for curve in report_data.pr_curves],
        "average_precisions": {name: ap.model_dump() for name, ap in report_data.average_precisions.items()},
        "source_row_columns": evaluated.result_rows.columns.tolist(),
        "status_columns": [
            evaluated.outcome.gt_status.columns.tolist(),
            evaluated.outcome.pred_status.columns.tolist(),
        ],
    }


def _assert_candidate_lineage(candidate: EvaluatedSplit) -> None:
    rows = candidate.result_rows.set_index("source_row_id")
    assert rows.index.is_unique
    published = rows.loc[["gt:2", "pred:0", "pred:1", "pred:4"], ["prepared_index", "is_below_threshold"]]
    assert published.to_csv() == (
        "source_row_id,prepared_index,is_below_threshold\ngt:2,0.0,\npred:0,0.0,0.0\npred:1,,0.0\npred:4,3.0,1.0\n"
    )
    first, duplicate = rows.loc["pred:0"], rows.loc["pred:1"]
    assert (first["evaluation_status"], duplicate["evaluation_status"], duplicate["exclusion_reason"]) == (
        "TP",
        "excluded",
        "prediction_preprocessing",
    )
    for phase in ("pre_threshold", "post_threshold"):
        (kept,) = json.loads(str(first[f"matches_{phase}"]))
        assert (kept["gt_source_row_id"], kept["pred_source_row_id"]) == ("gt:2", "pred:0")
        assert json.loads(str(duplicate[f"matches_{phase}"])) == []
    filtered = rows.loc["pred:4"]
    assert filtered["exclusion_reason"] == "confidence_threshold"
    assert json.loads(str(filtered["matches_pre_threshold"]))[0]["gt_source_row_id"] == "gt:5"
    assert json.loads(str(filtered["matches_post_threshold"])) == []
    assert rows.loc["gt:11", "evaluation_status"] == "background"


def _expected_comparison() -> pd.DataFrame:
    return pd.read_csv(FIXTURE / "comparison.csv", dtype={"class_name": str}, float_precision="round_trip")


def _assert_statistics(evaluations: list[EvaluatedSplit], workflow_events: list[tuple[str, str | None]]) -> None:
    baseline, candidate = evaluations
    models = PROTOCOL["models"]
    names = ["001", "=part", "neither", "new", "old", "silent", "unused"]
    expected_events: list[tuple[str, str | None]] = [("class", label) for label in names]
    expected_events.insert(2, ("WARNING", "The precision bootstrap needs rows from both models, got 0 and 1"))
    expected_events.extend(
        [("class", None), ("INFO", "Comparison assembled: 2 classes compared, 5 excluded, BH family of 3")]
    )
    assert workflow_events == expected_events
    events: list[tuple[str, str | None]] = []
    for func in (build_comparison_rows, partial(build_comparison_rows_with_statistics, statistics=DefaultStatistics())):
        events.clear()
        tables = func(
            baseline.outcome,
            candidate.outcome,
            thresholds_baseline=baseline.thresholds,
            thresholds_candidate=candidate.thresholds,
            images=baseline.image_names,
            baseline_classes=set(models["baseline"]["thresholds"]),
            candidate_classes=set(models["candidate"]["thresholds"]),
            iterations=PROTOCOL["bootstrap_iterations"],
            seed=PROTOCOL["seed"],
            q=PROTOCOL["q"],
            observe_class=lambda name: events.append(("class", name)),
            diagnostic=lambda message: events.append(("WARNING", message)),
            summary=lambda message: events.append(("INFO", message)),
        )
        assert events == expected_events
        assert tables.rows["class_name"].tolist() == [*names, "pooled"]
        assert tables.methodology["pooled_classes"] == ["001", "=part"]
        assert tables.excluded.set_index("class_name")["reason"].to_dict() == {
            "neither": "Нет ни в одной модели",
            "new": "Только в новой модели",
            "old": "Только в прод модели",
            "silent": "Ни одна модель не предсказала класс",
            "unused": "Нет разметки в сплите",
        }
        pd.testing.assert_frame_equal(tables.rows, _expected_comparison())

    empty_comparison = build_comparison_rows(
        baseline.outcome,
        candidate.outcome,
        thresholds_baseline=baseline.thresholds,
        thresholds_candidate=candidate.thresholds,
        images=baseline.image_names,
        baseline_classes=set(),
        candidate_classes=set(candidate.thresholds),
        iterations=PROTOCOL["bootstrap_iterations"],
        seed=PROTOCOL["seed"],
        q=PROTOCOL["q"],
    )
    assert empty_comparison.methodology["pooled_classes"] == []
    pooled = empty_comparison.rows.loc[empty_comparison.rows["is_pooled"]].iloc[0]
    assert pd.isna(pooled["precision_p_value"])
    assert pd.isna(pooled["recall_p_value"])
    assert pooled["precision_verdict"] == pooled["recall_verdict"] == "unavailable"
    outcomes = (baseline.outcome, candidate.outcome)
    args = [table for outcome in outcomes for table in (outcome.gt_status, outcome.pred_status)]
    sampling = {"iterations": PROTOCOL["bootstrap_iterations"], "seed": PROTOCOL["seed"]}
    empty = compare_paired(*args, baseline.image_names, classes=[], **sampling).pooled
    unrestricted = compare_paired(*args, baseline.image_names, classes=None, **sampling).pooled
    assert pd.isna(empty.recall.p_value)
    assert pd.notna(unrestricted.recall.p_value)


def test_missing_baseline_preserves_candidate_evidence(
    tmp_path: Path, truth_path: Path, workflow_dependencies: WorkflowDependencies
) -> None:
    destination = tmp_path / "candidate-only"
    result = compare(
        ModelRef(source="clearml", tags=["prod"]),
        _model(tmp_path, "candidate"),
        truth_path,
        destination,
        ClearMLConfig(),
        INFERENCE,
        evaluation=EvaluationConfig(**PROTOCOL["evaluation"]),
        deps=workflow_dependencies,
    )
    assert result is None
    path = destination / "compare_evaluation_candidate_test.xlsx"
    _assert_evaluation_workbook(path)
    workbook = load_workbook(path)
    try:
        assert workbook.sheetnames == ["Classes", "Summary", "Dataset counts"]
    finally:
        workbook.close()
    thresholds = pd.read_csv(
        path.with_name(f"{path.stem}_thresholds.csv"), dtype={"class_name": str}, float_precision="round_trip"
    )
    assert thresholds.set_index("class_name")["confidence"].to_dict() == PROTOCOL["models"]["candidate"]["thresholds"]
    methodology = pd.read_csv(path.with_name(f"{path.stem}_methodology.csv"))
    assert methodology["status"].tolist() == ["skipped"]
    assert "prod" in methodology["reason"].item()
