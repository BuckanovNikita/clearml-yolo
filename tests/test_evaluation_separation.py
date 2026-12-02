"""Evaluation computation returns neutral values without producing artifacts."""

import math
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from openpyxl import load_workbook  # type: ignore[import-untyped]

from clearml_yolo.adapters.evaluation import scoring


@pytest.mark.parametrize("threshold", [0.5, 1.0])
def test_fixed_outcome_preserves_cy_status_order_and_counts(threshold: float) -> None:
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("a", "cat", 0, 0, 10, 10), ("b", None, None, None, None, None)], columns=columns).assign(
        split="test"
    )
    predictions = pd.DataFrame(
        [("a", "cat", 0, 0, 10, 10, 0.8), ("b", "dog", 1, 1, 10, 10, 0.8)],
        columns=[*columns, "confidence"],
        index=pd.Index([17, 3]),
    )
    classes = ["cat", "dog", "absent"]
    thresholds = dict.fromkeys(classes, threshold)
    expected = scoring.score_split(
        truth, predictions, classes, thresholds, iou_threshold=0.5, matching_strategy="greedy"
    )
    computed = scoring.compute_evaluation(
        truth,
        predictions,
        predictions,
        split="test",
        classes=classes,
        thresholds=thresholds,
        required_classes=classes,
        iou_threshold=0.5,
        matching_strategy="greedy",
        ap_method="interp",
        skip_cohen_kappa=True,
    )
    assert computed.outcome.counts == expected.counts
    pd.testing.assert_frame_equal(computed.outcome.gt_status, expected.gt_status)
    pd.testing.assert_frame_equal(computed.outcome.pred_status, expected.pred_status)


def test_computation_is_available_without_report_output_paths(tmp_path: Path) -> None:
    assert hasattr(scoring, "compute_evaluation"), "Scoring must expose computation separately"
    gt = pd.DataFrame(
        [("a", "cat", 0, 0, 10, 10)],
        columns=[
            "image_name",
            "instance_label",
            "bbox_x_tl",
            "bbox_y_tl",
            "bbox_x_br",
            "bbox_y_br",
        ],
    ).assign(split="test")
    predictions = gt.drop(columns="split").assign(confidence=0.7)
    computed = scoring.compute_evaluation(
        gt,
        predictions,
        predictions,
        split="test",
        classes=["cat"],
        thresholds={"cat": 0.7},
        required_classes=["cat"],
        iou_threshold=0.5,
        matching_strategy="iou_prior",
        ap_method="interp",
        skip_cohen_kappa=True,
    )
    assert computed.metrics["cat"].tp == 0
    assert computed.metrics["cat"].fn == 1
    assert computed.metrics["cat"].confidence == 0.7
    assert computed.metrics["cat"].__class__.__module__ == "clearml_yolo.core.evaluation.models"
    assert computed.confusion_matrix.counts == [[0, 1], [0, 0]]
    assert list(tmp_path.iterdir()) == []


def test_rendered_metrics_preserve_every_backend_value(tmp_path: Path) -> None:
    from digital_metrics.engines import compute_metrics_from_matches
    from digital_metrics.matching import match_boxes
    from digital_metrics.scoring import compute_map, slice_by_conf

    from clearml_yolo.adapters.reporting.evaluation import render_evaluation, summarize_evaluation
    from clearml_yolo.adapters.reporting.evaluation_workbook import write_evaluation_workbook
    from clearml_yolo.adapters.reporting.workbook_identity import deannotated_workbook
    from clearml_yolo.core.evaluation.models import EvaluatedSplit

    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    gt = pd.DataFrame([("a", "cat", 0, 0, 10, 10)], columns=columns).assign(split="test")
    predictions = gt.drop(columns="split").assign(confidence=0.700000000000003)
    threshold = 0.700000000000003
    computed = scoring.compute_evaluation(
        gt,
        predictions,
        predictions,
        split="test",
        classes=["cat"],
        thresholds={"cat": threshold},
        required_classes=["cat"],
        iou_threshold=0.5,
        matching_strategy="iou_prior",
        ap_method="interp",
        skip_cohen_kappa=True,
    )
    scored = predictions.astype({"confidence": "float32"})
    upstream_matches = match_boxes(gt, scored, 0.5, strategy="iou_prior", split_image_names=["a"])
    upstream_metrics = compute_metrics_from_matches(
        slice_by_conf(upstream_matches, ["cat"], {"cat": threshold}),
        ["cat"],
        {"cat": threshold},
    )
    compute_map(gt, scored, upstream_metrics, ["a"], method="interp", strategy="iou_prior")
    assert computed.metrics["cat"].model_dump() == upstream_metrics["cat"].model_dump()
    computed = replace(
        computed,
        training_counts={"cat": 12},
        population_counts={"train": {"cat": 12}, "val": {"cat": 4}, "test": {"cat": 2}},
    )
    artifacts = render_evaluation(computed, output_dir=tmp_path, suffix="test")
    for path in (artifacts.dashboard_path, artifacts.dtrk_dashboard_path):
        with deannotated_workbook(path) as source:
            workbook = load_workbook(source)
        rows = list(workbook["Dataset counts"].values)
        assert ("model", "NA", "NA", "train", "cat", 12) in rows
        assert ("model", "NA", "NA", "test", "cat", 2) in rows
        workbook.close()
    assert artifacts.dashboard.loc["cat", "Количество примеров train"] == 12
    evaluated = EvaluatedSplit.from_parts(computed, artifacts)
    publication = tmp_path / "metrics_evaluation_test.xlsx"
    write_evaluation_workbook(publication, evaluated, methodology={})
    with deannotated_workbook(publication) as source:
        workbook = load_workbook(source)
    assert ("model", "NA", "NA", "train", "cat", 12) in list(workbook["Dataset counts"].values)
    assert ("model", "NA", "NA", "test", "cat", 2) in list(workbook["Dataset counts"].values)
    workbook.close()
    assert evaluated.metrics is computed.metrics
    assert evaluated.result_rows is computed.result_rows
    assert evaluated.dashboard_path.is_file()
    assert evaluated.dtrk_dashboard_path.is_file()
    assert evaluated.confusion_matrix_path.is_file()
    assert all(path.is_file() for path in evaluated.plot_paths.values())
    per_class, summary = summarize_evaluation(evaluated.metrics)
    assert per_class.loc["cat", "confidence"] == threshold
    assert summary["mean_precision"] == summary["mean_recall"] == 0.0


def test_summary_matrix_keeps_na_like_labels_and_integer_counts(tmp_path: Path) -> None:
    from zipfile import ZipFile

    from clearml_yolo.adapters.reporting.evaluation import render_evaluation
    from clearml_yolo.adapters.reporting.evaluation_workbook import write_evaluation_workbook
    from clearml_yolo.adapters.reporting.workbook_identity import annotate_workbook
    from clearml_yolo.core.evaluation.models import EvaluatedSplit
    from clearml_yolo.core.identity import ModelIdentity

    labels = ["001", "NA", "NULL", "absent"]
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([(f"{label}.png", label, 0, 0, 10, 10) for label in labels[:3]], columns=columns).assign(
        split="test"
    )
    predictions = truth.iloc[:1].drop(columns="split").assign(confidence=0.9)
    computed = scoring.compute_evaluation(
        truth,
        predictions,
        predictions,
        split="test",
        classes=labels,
        thresholds=dict.fromkeys(labels, 0.5),
        required_classes=labels,
        iou_threshold=0.5,
        matching_strategy="iou_prior",
        ap_method="interp",
        skip_cohen_kappa=True,
    )
    artifacts = render_evaluation(computed, output_dir=tmp_path, suffix="test")
    # Exercise authenticated diagnostic recovery in the summary writer.
    annotate_workbook(artifacts.confusion_matrix_path, {"model": ModelIdentity(model_name="test")})
    evaluated = EvaluatedSplit.from_parts(computed, artifacts)
    output = tmp_path / "evaluation.xlsx"
    write_evaluation_workbook(output, evaluated, methodology={})
    expected = evaluated.confusion_matrix
    assert set(labels[:3]) <= set(expected.labels)
    assert math.isnan(computed.metrics["absent"].ap50)
    for data_only in (False, True):
        workbook = load_workbook(output, data_only=data_only)
        try:
            sheet = workbook["confusion_matrix"]
            axes = [(name, "s") for name in expected.labels]
            assert [(cell.value, cell.data_type) for cell in sheet[1][1:]] == axes
            assert [(cell.value, cell.data_type) for cell in sheet["A"][1:]] == axes
            values = list(sheet.iter_rows(min_row=2, min_col=2))
            assert [[cell.value for cell in row] for row in values] == expected.counts
            assert all(cell.data_type == "n" and type(cell.value) is int for row in values for cell in row)
            per_class = workbook["per_class"].iter_rows(values_only=True)
            header = next(per_class)
            absent = next(row for row in per_class if row[header.index("class_name")] == "absent")
            assert absent[header.index("ap50")] is None
        finally:
            workbook.close()
    with ZipFile(artifacts.confusion_matrix_path, "a") as archive:
        archive.writestr("review-note.txt", "Changed after annotation")
    second = tmp_path / "second.xlsx"
    with pytest.raises(ValueError, match="changed after model identity annotation"):
        write_evaluation_workbook(second, evaluated, methodology={})
    assert not list(tmp_path.glob("second*"))


def test_source_row_assembly_receives_project_owned_match_values(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from clearml_yolo.core.evaluation.result_rows import build_result_rows

    original = build_result_rows
    observed_modules: list[str] = []

    def observed(*args: Any, **kwargs: Any) -> pd.DataFrame:
        for name in ("matches_pre_threshold", "matches_post_threshold"):
            observed_modules.extend(
                match.__class__.__module__ for matches in kwargs[name].values() for match in matches
            )
        return original(*args, **kwargs)

    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    gt = pd.DataFrame([("a", "cat", 0, 0, 10, 10)], columns=columns).assign(split="test")
    predictions = gt.drop(columns="split").assign(confidence=0.7)
    monkeypatch.setattr(scoring, "build_result_rows", observed)
    scoring.compute_evaluation(
        gt,
        predictions,
        predictions,
        split="test",
        classes=["cat"],
        thresholds={"cat": 0.7},
        required_classes=["cat"],
        iou_threshold=0.5,
        matching_strategy="iou_prior",
        ap_method="interp",
        skip_cohen_kappa=True,
    )
    assert observed_modules == ["clearml_yolo.core.evaluation.models"] * 2


def test_opaque_evaluation_classes_are_readable_without_changing_machine_values(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from zipfile import ZipFile

    from digital_metrics.reporting import render_evaluation as shared
    from matplotlib.figure import Figure

    from clearml_yolo.adapters.reporting import evaluation
    from clearml_yolo.adapters.reporting.evaluation_workbook import write_candidate_workbook
    from clearml_yolo.adapters.reporting.workbook_identity import read_dashboard

    names = ["0123456789abcdef" * 2, "fedcba9876543210" * 2]
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame(
        [(name, name, 0, 0, 10, 10) for name in names],
        columns=columns,
    ).assign(split="test")
    predictions = truth.drop(columns="split").assign(confidence=0.75)
    computed = scoring.compute_evaluation(
        truth,
        predictions,
        predictions,
        split="test",
        classes=names,
        thresholds=dict.fromkeys(names, 0.75),
        required_classes=names,
        iou_threshold=0.5,
        matching_strategy="iou_prior",
        ap_method="interp",
        skip_cohen_kappa=True,
    )
    original_truth = computed.ground_truth.copy(deep=True)
    plots: list[Any] = []

    def render(*args: Any, **kwargs: Any) -> Any:
        result = shared(*args, **kwargs)
        plots.extend(result.plots.values())
        return result

    saved = []
    savefig = Figure.savefig

    def save(figure: Figure, path: Path, **kwargs: Any) -> None:
        saved.append(path)
        savefig(figure, path, **kwargs)

    monkeypatch.setattr(Figure, "savefig", save)
    monkeypatch.setattr(evaluation, "render_shared_evaluation", render)
    artifacts = evaluation.render_evaluation(computed, output_dir=tmp_path, suffix="test")
    assert sorted(saved) == sorted(artifacts.plot_paths.values())
    for plot in plots:
        labels = [label.get_text() for label in plot.axes.get_xticklabels()]
        assert len(set(labels)) == 2
        assert all(name not in labels for name in names)
    for path in (
        artifacts.dashboard_path,
        artifacts.dtrk_dashboard_path,
        artifacts.confusion_matrix_path,
    ):
        with ZipFile(path) as archive:
            assert not any(name.startswith("xl/media/") for name in archive.namelist())
        workbook = load_workbook(path)
        visible = " ".join(str(cell.value) for sheet in workbook for row in sheet for cell in row)
        assert all(name not in visible for name in names)
        workbook.close()
        assert set(names) <= set(read_dashboard(path, index_col=0).index)
    assert list(computed.metrics) == names
    assert list(artifacts.dashboard.index) == names
    assert artifacts.dashboard.loc[names[0], "confidence"] == 0.75
    pd.testing.assert_frame_equal(computed.ground_truth, original_truth)
    candidate = tmp_path / "candidate.xlsx"
    write_candidate_workbook(candidate, artifacts.dashboard, {"mean_precision": 1.0})
    assert read_dashboard(candidate, index_col=0).index.tolist() == names
    workbook = load_workbook(candidate)
    assert all(name not in str(cell.value) for sheet in workbook for row in sheet for cell in row for name in names)
    workbook.close()


def test_geometry_filter_validates_raw_evidence_before_dropping_rows(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from clearml_yolo.core.validation import validate_dataframe

    observed: list[tuple[str, int]] = []

    def validate(frame: pd.DataFrame, stage: str) -> pd.DataFrame:
        observed.append((stage, len(frame)))
        return validate_dataframe(frame, stage)

    monkeypatch.setattr(scoring, "validate_dataframe", validate)
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    raw = pd.DataFrame(
        [
            ("a", "cat", 0, 0, 10, 10),
            ("a", "cat", 0, 0, 0, 10),
        ],
        columns=columns,
    ).assign(confidence=0.7)
    filtered = scoring.filter_invalid_prediction_boxes(raw)
    assert observed == [("raw_predictions", 2)]
    assert len(raw) == 2
    assert len(filtered) == 1


@pytest.mark.parametrize("from_csv", [False, True], ids=["object-frame", "csv"])
def test_science_ranks_numeric_confidence_and_publishes_original_occurrences(tmp_path: Path, from_csv: bool) -> None:
    import csv

    from clearml_yolo.adapters.storage.file_io import read_detection_csv
    from clearml_yolo.core.evaluation.models import EvaluationConfig

    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("a", "cat", 0, 0, 10, 10)], columns=columns).assign(split="val")
    high = "0.9_5" if from_csv else "0.95"
    source = pd.DataFrame(
        [
            ("a", "cat", 0, 0, 10, 10, high, "tp"),
            ("a", "cat", 30, 30, 40, 40, "8e-1", "fp"),
            ("a", "cat", 0, 0, 10, 10, "0.70", "duplicate"),
        ],
        columns=[*columns, "confidence", "source_row_id"],
    )
    source["confidence"] = source["confidence"].astype(object)
    source["aux"] = ["source TP", "source FP", "suppressed"]
    if from_csv:
        path = tmp_path / "predictions.csv"
        source.to_csv(path, index=False)
        source = read_detection_csv(path)
    assert source["confidence"].tolist() == [high, "8e-1", "0.70"]
    config = EvaluationConfig(preprocess=True, preprocess_preds_nms_containment_threshold=0.9)
    prepared = scoring.prepare_frames(truth, source, config)
    assert prepared.ap_predictions["confidence"].tolist() == np.array([0.95, 0.8, 0.7], dtype=np.float32).tolist()
    assert set(prepared.predictions["source_row_id"]) == {"tp", "fp"}
    computed = scoring.compute_prepared_evaluation(
        prepared.ground_truth,
        prepared.ap_predictions,
        prepared.predictions,
        exclusions=prepared.exclusions,
        split="val",
        classes=["cat"],
        thresholds={"cat": 0.5},
        required_classes=["cat"],
        iou_threshold=0.5,
        matching_strategy="iou_prior",
        ap_method="continuous",
        skip_cohen_kappa=True,
        source_ground_truth=truth,
        source_predictions=source,
    )
    (curve,) = computed.pr_curves
    assert curve.confidence == np.array([0.95, 0.8, 0.7], dtype=np.float32).tolist()
    assert curve.tp == [1, 1, 1]
    assert curve.fp == [0, 1, 2]
    assert computed.metrics["cat"].ap50 == pytest.approx(1.0)
    match = next(match for match in computed.evaluation_payload.matches if match.status == "TP")
    assert match.confidence == pytest.approx(0.95)
    assert computed.pred_matches.set_index("source_row_id")["confidence"].to_dict() == {
        "tp": float(np.float32(0.95)),
        "fp": float(np.float32(0.8)),
    }
    assert computed.pred_matches.set_index("source_row_id")["aux"].to_dict() == {"tp": "source TP", "fp": "source FP"}
    rows_path = tmp_path / "result_rows.csv"
    computed.result_rows.to_csv(rows_path, index=False)
    with rows_path.open(newline="") as stream:
        rows = {row["source_row_id"]: row for row in csv.DictReader(stream) if row["row_type"] == "predict"}
    assert [(row["confidence"], row["aux"], row["evaluation_status"]) for row in rows.values()] == [
        (high, "source TP", "TP"),
        ("8e-1", "source FP", "FP"),
        ("0.70", "suppressed", "excluded"),
    ]
    assert rows["duplicate"]["exclusion_reason"] == "prediction_preprocessing"
    assert rows["duplicate"]["prepared_index"] == ""


@pytest.mark.parametrize("kind", ["decimal", "fraction"])
def test_prepared_score_ties_keep_source_values_in_result_rows(kind: str) -> None:
    from decimal import Decimal
    from fractions import Fraction

    from clearml_yolo.core.evaluation.models import EvaluationConfig

    number = Decimal if kind == "decimal" else Fraction
    low, high = number("0.499999999999999999"), number("0.500000000000000001")
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("sample", "target", 10, 10, 20, 20)], columns=columns).assign(split="val")
    source = pd.DataFrame(
        [
            ("sample", "target", 0, 0, 5, 5, low, "low"),
            ("sample", "target", 10, 10, 20, 20, high, "high"),
            ("sample", "target", 30, 30, 35, 35, "1e-1", "text"),
        ],
        columns=[*columns, "confidence", "source_row_id"],
    )
    config = EvaluationConfig(preprocess=True, preprocess_preds_conf_threshold=0.5)
    frames = scoring.prepare_frames(truth, source, config)
    assert frames.predictions["source_row_id"].tolist() == ["low", "high"]
    assert frames.ap_predictions["confidence"].tolist() == [0.5, 0.5, float(np.float32(0.1))]
    result = scoring.compute_prepared_evaluation(
        frames.ground_truth,
        frames.ap_predictions,
        frames.predictions,
        exclusions=frames.exclusions,
        split="val",
        classes=["target"],
        thresholds={"target": 0.5},
        required_classes=["target"],
        iou_threshold=0.5,
        matching_strategy="iou_prior",
        ap_method="continuous",
        skip_cohen_kappa=True,
        source_ground_truth=truth,
        source_predictions=source,
    )
    assert result.metrics["target"].ap50 == 0.5
    assert result.pr_curves[0].tp == [0, 1, 1]
    assert result.pred_matches["confidence"].tolist() == [0.5, 0.5]
    rows = result.result_rows.loc[result.result_rows["row_type"] == "predict"].set_index("source_row_id")
    assert rows.loc[["low", "high"], "confidence"].tolist() == [low, high]
    assert rows.loc[["low", "high", "text"], "is_below_threshold"].tolist() == [False, False, True]
    overlapping = source.iloc[:2].copy()
    overlapping.loc[:, columns[2:]] = [10, 10, 20, 20]
    nms = scoring.prepare_frames(
        truth,
        overlapping,
        EvaluationConfig(preprocess=True, preprocess_preds_nms_containment_threshold=0.9),
    )
    assert nms.predictions["source_row_id"].tolist() == ["low"]
    assert nms.exclusions is not None
    assert nms.exclusions.predictions == {"high": "prediction_preprocessing"}


@pytest.mark.parametrize(("dtype", "threshold"), [("float16", 0.9), ("float32", 0.7), ("Float32", 0.7)])
def test_preprocessing_threshold_preserves_narrow_float_boundary(dtype: str, threshold: float) -> None:
    from clearml_yolo.core.evaluation.models import EvaluationConfig

    images = ["below", "boundary", "above"]
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([(image, "cat", 0, 0, 10, 10) for image in images], columns=columns).assign(split="test")
    scalar = np.dtype(dtype.lower()).type
    boundary = scalar(threshold)
    confidence = pd.Series(
        [np.nextafter(boundary, scalar(0)), boundary, np.nextafter(boundary, scalar(1))], dtype=dtype
    )
    source = truth.drop(columns="split").assign(confidence=confidence, source_row_id=images)
    config = EvaluationConfig(preprocess=True, preprocess_preds_conf_threshold=threshold)
    frames = scoring.prepare_frames(truth, source, config)
    assert frames.predictions["source_row_id"].tolist() == ["above"]
    evaluated = scoring.compute_prepared_evaluation(
        frames.ground_truth,
        frames.ap_predictions,
        frames.predictions,
        exclusions=frames.exclusions,
        split="test",
        classes=["cat"],
        thresholds={"cat": 0.0},
        required_classes=["cat"],
        iou_threshold=0.5,
        matching_strategy="iou_prior",
        ap_method="continuous",
        skip_cohen_kappa=True,
        source_ground_truth=truth,
        source_predictions=source,
    )
    assert (evaluated.metrics["cat"].tp, evaluated.metrics["cat"].fn) == (1, 2)
    rows = evaluated.result_rows
    predictions = rows.loc[rows["row_type"] == "predict"].set_index("source_row_id")
    assert predictions["evaluation_status"].to_dict() == {"below": "excluded", "boundary": "excluded", "above": "TP"}
    assert predictions.loc["below", "exclusion_reason"] == "prediction_preprocessing"
