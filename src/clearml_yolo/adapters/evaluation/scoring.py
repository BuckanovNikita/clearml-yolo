"""Adapt digital-metrics preparation, validation-only calibration, fixed scoring and row evidence.

The workflow uses one prepared population across splits. Its operating-point and AP
predictions remain distinct. The historical frame-level helpers also accept caller-prepared
inputs and preserve their indices. CY owns the published records and numeric serialization.
"""

import math
from collections import Counter
from collections.abc import Mapping
from copy import deepcopy
from typing import Protocol, cast

import digital_metrics as dm
import numpy as np
import pandas as pd
from digital_metrics.fixed import evaluate_fixed
from digital_metrics.matching import compute_iou_matrix, find_duplicates_bboxes, match_boxes
from digital_metrics.preprocess import PredictionPreprocessor
from digital_metrics.scoring import (
    slice_by_conf,
)
from digital_metrics.validation import REQUIRED_COLS_GT, REQUIRED_COLS_PREDS, validate_dataframes
from loguru import logger
from numpy.typing import NDArray
from pydantic import JsonValue

from clearml_yolo.adapters.evaluation.numeric import numeric_confidence
from clearml_yolo.adapters.observability.tracing import trace_operation
from clearml_yolo.core.evaluation.models import (
    ClassCounts,
    ComputedEvaluation,
    DetectionMetrics,
    EvaluationConfig,
    EvaluationFrames,
    MatchResult,
    PreparationExclusions,
    SplitOutcome,
)
from clearml_yolo.core.evaluation.payload import (
    ClassAveragePrecision,
    EvaluationBox,
    EvaluationBoxStatus,
    EvaluationMatch,
    EvaluationMatchStatus,
    EvaluationPayload,
    EvaluationReport,
)
from clearml_yolo.core.evaluation.policy import (
    validate_prediction_identity,
    validate_split_membership,
    validate_thresholds,
)
from clearml_yolo.core.evaluation.result_rows import assign_source_ids, build_result_rows, serialize_evidence
from clearml_yolo.core.evaluation.schema import ConfusionMatrixPayload, PRCurve
from clearml_yolo.core.identity import ModelIdentity
from clearml_yolo.core.validation import validate_dataframe

BBOX_COLUMNS = ["bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]


class _BackendMetrics(Protocol):
    """Explicit readable interface for the untyped public dependency result."""

    counts_observed: bool
    tp: float
    fp: float
    fn: float
    confidence: float
    ap50: float
    ap75: float
    ap50_95: float
    cohen_kappa: float
    precision: float
    recall: float
    f1_score: float
    perebrak: float
    nedobrak: float
    precision_ci_lower: float
    precision_ci_upper: float
    recall_ci_lower: float
    recall_ci_upper: float
    perebrak_ci_lower: float
    perebrak_ci_upper: float
    nedobrak_ci_lower: float
    nedobrak_ci_upper: float


class MatchRecord(Protocol):
    """Fields used from digital-metrics' runtime match objects."""

    type: str
    gt_index: int
    pred_index: int
    gt_label: str
    pred_label: str
    confidence: float
    iou: float | None


def _match_status(value: str) -> EvaluationMatchStatus:
    if value not in {"TP", "FP", "FN"}:
        raise ValueError(f"Unexpected evaluation match status: {value!r}")
    return cast(EvaluationMatchStatus, value)


def _box_coordinates(row: pd.Series) -> tuple[float, float, float, float]:
    return (
        float(row["bbox_x_tl"]),
        float(row["bbox_y_tl"]),
        float(row["bbox_x_br"]),
        float(row["bbox_y_br"]),
    )


def _integer_index(value: object) -> int:
    if not isinstance(value, (int, np.integer)):
        raise TypeError(f"Evaluation box index must be an integer, got {value!r}")
    return int(value)


def build_evaluation_payload(
    ground_truth: pd.DataFrame,
    predictions: pd.DataFrame,
    *,
    split: str,
    image_names: list[str],
    thresholds: dict[str, float],
    sliced: Mapping[str, list[MatchRecord]],
    methodology: Mapping[str, JsonValue] | None = None,
    model_identity: ModelIdentity | None = None,
) -> EvaluationPayload:
    """Convert the exact sliced match result into a neutral persisted payload."""
    records = [match for class_matches in sliced.values() for match in class_matches]
    tp_gt_indices = {match.gt_index for match in records if match.type == "TP"}
    pred_statuses: dict[int, EvaluationBoxStatus] = {
        match.pred_index: _match_status(match.type) for match in records if match.pred_index != -1
    }

    scoped_gt = ground_truth[ground_truth["image_name"].isin(image_names)]
    scored_gt = scoped_gt.dropna(subset=BBOX_COLUMNS)
    ground_truth_boxes = [
        EvaluationBox(
            index=_integer_index(index),
            image_name=str(row["image_name"]),
            label=str(row["instance_label"]),
            box=_box_coordinates(row),
            status="TP" if _integer_index(index) in tp_gt_indices else "FN",
        )
        for index, row in scored_gt.iterrows()
    ]

    scoped_predictions = predictions[predictions["image_name"].isin(image_names)]
    prediction_boxes = [
        EvaluationBox(
            index=_integer_index(index),
            image_name=str(row["image_name"]),
            label=str(row["instance_label"]),
            box=_box_coordinates(row),
            confidence=float(row["confidence"]),
            status=pred_statuses.get(_integer_index(index), "filtered"),
        )
        for index, row in scoped_predictions.iterrows()
    ]

    payload_matches = [
        EvaluationMatch(
            gt_index=None if match.gt_index == -1 else match.gt_index,
            pred_index=None if match.pred_index == -1 else match.pred_index,
            gt_label=match.gt_label,
            pred_label=match.pred_label,
            confidence=match.confidence,
            iou=match.iou,
            status=_match_status(match.type),
        )
        for match in records
    ]
    return EvaluationPayload(
        split=split,
        image_names=list(image_names),
        thresholds=dict(thresholds),
        ground_truth=ground_truth_boxes,
        predictions=prediction_boxes,
        matches=payload_matches,
        methodology=dict(methodology or {}),
        model_identity=model_identity,
    )


def _split_ground_truth(ground_truth: pd.DataFrame, split: str) -> pd.DataFrame:
    if "split" not in ground_truth.columns:
        raise ValueError("Ground truth is missing the 'split' column")
    selected = ground_truth[ground_truth["split"] == split].copy().reset_index(drop=True)
    if selected.empty:
        available = sorted({str(value) for value in ground_truth["split"].dropna().unique()})
        raise ValueError(f"Split {split!r} has no ground-truth rows; available splits: {available}")
    return selected


@trace_operation("evaluation.ground_truth.prepare")
def prepare_ground_truth(ground_truth: pd.DataFrame, *, deduplicate: bool) -> pd.DataFrame:
    """Apply digital-metrics' optional duplicate-box preprocessing."""
    frame = assign_source_ids(deepcopy(ground_truth), row_type="ground_truth")
    frame = frame.reset_index(drop=True)
    validate_split_membership(frame)
    if not deduplicate:
        return frame.reset_index(drop=True)
    duplicates: list[int] = []
    for image_name in frame["image_name"].unique():
        image = frame[frame["image_name"] == image_name].dropna(subset=BBOX_COLUMNS)
        if image.empty:
            continue
        boxes = image[BBOX_COLUMNS].to_numpy(np.float64)
        duplicate_positions, _ = find_duplicates_bboxes(compute_iou_matrix(boxes, boxes))
        duplicates.extend(image.iloc[duplicate_positions].index.tolist())
    return frame.drop(duplicates).reset_index(drop=True)


def _prediction_coordinates(
    boxes: pd.DataFrame,
) -> tuple[NDArray[np.float64], NDArray[np.bool_]]:
    """Use upstream float conversion, isolating malformed cells only on failure."""
    nonnumeric = np.zeros(len(boxes), dtype=bool)
    try:
        return boxes.to_numpy(dtype=float, na_value=np.nan), nonnumeric
    except (TypeError, ValueError):
        coordinates = np.full(boxes.shape, np.nan)
        for row_index, row in enumerate(boxes.itertuples(index=False, name=None)):
            for column_index, value in enumerate(row):
                try:
                    coordinates[row_index, column_index] = float(value)
                except (TypeError, ValueError):
                    nonnumeric[row_index] = True
        return coordinates, nonnumeric


def filter_invalid_prediction_boxes(predictions: pd.DataFrame) -> pd.DataFrame:
    """Copy valid geometry for evaluation without changing raw prediction artifacts.

    Counts use the first applicable reason per row. Required-column errors remain
    the upstream validator's responsibility; only invalid coordinate cells and
    nonpositive extents are tolerated here.
    """
    predictions = numeric_confidence(predictions)
    if predictions.empty or not {*BBOX_COLUMNS, "image_name"}.issubset(predictions.columns):
        return predictions.copy()
    boxes = predictions[BBOX_COLUMNS]
    coordinates, nonnumeric = _prediction_coordinates(boxes)
    missing = boxes.isna().any(axis=1).to_numpy()
    nonnumeric &= ~missing
    nonfinite = ~np.isfinite(coordinates).all(axis=1) & ~missing & ~nonnumeric
    finite = ~(missing | nonnumeric | nonfinite)
    reversed_corners = (coordinates[:, 2:] < coordinates[:, :2]).any(axis=1) & finite
    zero_area = (coordinates[:, 2:] == coordinates[:, :2]).any(axis=1) & finite & ~reversed_corners
    invalid = missing | nonnumeric | nonfinite | reversed_corners | zero_area
    # Preserve upstream confidence/label/schema diagnostics before Pandera's
    # raw-evidence validation; only geometry is recoverable at this boundary.
    validation_coordinates = coordinates.copy()
    validation_coordinates[invalid] = (0.0, 0.0, 1.0, 1.0)
    validation_predictions = predictions.assign(
        **{column: validation_coordinates[:, i] for i, column in enumerate(BBOX_COLUMNS)}
    )
    validate_dataframes(validation_predictions, pd.DataFrame(columns=sorted(REQUIRED_COLS_GT)))
    validate_dataframe(predictions, "raw_predictions")
    if invalid.any():
        reasons = {
            "missing": int(missing.sum()),
            "nonnumeric": int(nonnumeric.sum()),
            "nonfinite": int(nonfinite.sum()),
            "reversed_corners": int(reversed_corners.sum()),
            "zero_area": int(zero_area.sum()),
        }
        sample = predictions.loc[invalid, "image_name"].drop_duplicates().head(5).tolist()
        logger.warning(
            "Dropped {} of {} prediction boxes with invalid geometry: {}; image sample: {}",
            int(invalid.sum()),
            len(predictions),
            ", ".join(f"{reason}={count}" for reason, count in reasons.items() if count),
            sample,
        )
    return predictions.iloc[np.flatnonzero(~invalid)].copy()


@trace_operation("evaluation.predictions.prepare")
def prepare_predictions(
    predictions: pd.DataFrame,
    *,
    preprocess_conf_threshold: float | None,
    preprocess_nms_containment_threshold: float | None,
    preprocess_nms_iou_threshold: float | None,
) -> pd.DataFrame:
    """Apply the same optional prediction preprocessing as Evaluation."""
    # Give a Python cutoff its explicit dtype so pandas keeps its precision against float32 scores.
    cutoff = (
        np.float64(preprocess_conf_threshold)
        if isinstance(preprocess_conf_threshold, float)
        else preprocess_conf_threshold
    )
    preprocessor = PredictionPreprocessor(
        conf_threshold=cutoff,
        nms_containment_threshold=preprocess_nms_containment_threshold,
        nms_iou_threshold=preprocess_nms_iou_threshold,
    )
    source = assign_source_ids(predictions, row_type="prediction")
    prepared: pd.DataFrame = preprocessor.process(numeric_confidence(source))
    return prepared.reset_index(drop=True)


@trace_operation("evaluation.prepare")
def prepare_frames(ground_truth: pd.DataFrame, predictions: pd.DataFrame, config: EvaluationConfig) -> EvaluationFrames:
    """Prepare once across images so split replays retain the original prepared indices."""
    validate_split_membership(ground_truth)
    if not REQUIRED_COLS_PREDS.issubset(predictions) or not REQUIRED_COLS_GT.issubset(ground_truth):
        validate_dataframes(predictions, ground_truth)
    prepared = dm.prepare_evaluation(
        ground_truth,
        numeric_confidence(predictions),
        images=ground_truth["image_name"].unique().tolist(),
        deduplicate=config.preprocess,
        conf_threshold=(
            np.float64(config.preprocess_preds_conf_threshold)
            if config.preprocess_preds_conf_threshold is not None
            else None
        ),
        nms_containment_threshold=config.preprocess_preds_nms_containment_threshold,
        nms_iou_threshold=config.preprocess_preds_nms_iou_threshold,
    )
    source = validate_dataframe(prepared.source_predictions, "raw_predictions")
    invalid = {
        key: reason.removeprefix("invalid_geometry:")
        for key, reason in prepared.excluded_predictions.items()
        if reason.startswith("invalid_geometry:")
    }
    if invalid:
        reasons = Counter(invalid.values())
        sample = source.loc[source["source_row_id"].isin(invalid), "image_name"].drop_duplicates().head(5).tolist()
        logger.warning(
            "Dropped {} of {} prediction boxes with invalid geometry: {}; image sample: {}",
            len(invalid),
            len(source),
            ", ".join(f"{key}={value}" for key, value in reasons.items()),
            sample,
        )
    return EvaluationFrames(
        prepared.ground_truth,
        prepared.ap_predictions,
        prepared.predictions,
        PreparationExclusions(prepared.excluded_ground_truth, prepared.excluded_predictions),
    )


@trace_operation("evaluation.calibration")
def calibrate_thresholds(
    ground_truth: pd.DataFrame,
    predictions: pd.DataFrame,
    *,
    calibration_split: str,
    classes: list[str],
    iou_threshold: float,
    matching_strategy: str,
    confidence_optimization: str,
) -> dict[str, float]:
    """Calibrate once on one split, preserving empty images in the match scope."""
    EvaluationConfig.model_validate({"iou_threshold": iou_threshold, "matching_strategy": matching_strategy})
    validate_prediction_identity(ground_truth, predictions)
    try:
        calibration_gt = _split_ground_truth(ground_truth, calibration_split)
    except ValueError as error:
        raise ValueError(f"No ground-truth rows for calibration split {calibration_split!r}") from error
    predictions = numeric_confidence(predictions)
    validate_dataframes(predictions, calibration_gt)
    image_names = [str(value) for value in calibration_gt["image_name"].unique()]
    scoped = predictions[predictions["image_name"].isin(image_names)]
    prepared = dm.PreparedEvaluation(image_names, calibration_gt, scoped, calibration_gt, scoped, scoped, {}, {})
    calibrated = dm.calibrate_frames(
        prepared,
        classes=classes,
        iou_threshold=iou_threshold,
        matching_strategy=matching_strategy,
        confidence_optimization=confidence_optimization,
    )
    return validate_thresholds(calibrated, classes)


def _outcome_from_matches(
    gt_df: pd.DataFrame,
    preds_df: pd.DataFrame,
    classes: list[str],
    sliced: dict[str, list[MatchRecord]],
) -> SplitOutcome:
    counts: dict[str, ClassCounts] = {}
    detected_gt_indices: set[int] = set()
    surviving_predictions: list[tuple[int, bool]] = []

    for class_name in classes:
        tally = ClassCounts()
        for match in sliced.get(class_name, []):
            record_type = match.type
            if record_type == "TP":
                tally.tp += 1
                detected_gt_indices.add(match.gt_index)
            elif record_type == "FP":
                tally.fp += 1
            else:
                tally.fn += 1
            if match.pred_index != -1:
                surviving_predictions.append((match.pred_index, record_type == "TP"))
        counts[class_name] = tally

    scored_gt = gt_df.dropna(subset=BBOX_COLUMNS)
    scored_gt = scored_gt[scored_gt["instance_label"].isin(classes)]
    gt_status = pd.DataFrame(
        {
            "gt_index": scored_gt.index.to_numpy(),
            "image_name": scored_gt["image_name"].to_numpy(),
            "instance_label": scored_gt["instance_label"].to_numpy(),
            "detected": scored_gt.index.isin(list(detected_gt_indices)),
        }
    ).astype({"gt_index": int, "detected": bool})

    surviving_predictions.sort()
    pred_indices = [pred_index for pred_index, _ in surviving_predictions]
    joined_preds = preds_df.loc[pred_indices, ["image_name", "instance_label"]]
    pred_status = pd.DataFrame(
        {
            "pred_index": pred_indices,
            "image_name": joined_preds["image_name"].to_numpy(),
            "instance_label": joined_preds["instance_label"].to_numpy(),
            "is_tp": [is_tp for _, is_tp in surviving_predictions],
        }
    ).astype({"pred_index": int, "is_tp": bool})
    return SplitOutcome(counts=counts, gt_status=gt_status, pred_status=pred_status)


def _visualization_frames(
    gt_df: pd.DataFrame, preds_df: pd.DataFrame, outcome: SplitOutcome
) -> tuple[pd.DataFrame, pd.DataFrame]:
    gt_types = outcome.gt_status.set_index("gt_index")["detected"].map({True: "TP", False: "FN"})
    pred_types = outcome.pred_status.set_index("pred_index")["is_tp"].map({True: "TP", False: "FP"})
    gt = gt_df.copy()
    gt["predict_type"] = [gt_types.get(index, "FN") for index in gt.index]
    preds = preds_df.copy()
    preds["predict_type"] = [pred_types.get(index, "filtered") for index in preds.index]
    return gt, preds


def _lineage_frames(
    ground_truth: pd.DataFrame,
    raw_predictions: pd.DataFrame,
    predictions: pd.DataFrame,
    source_ground_truth: pd.DataFrame | None,
    source_predictions: pd.DataFrame | None,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    source_gt = assign_source_ids(
        ground_truth if source_ground_truth is None else source_ground_truth,
        row_type="ground_truth",
    )
    source_preds = assign_source_ids(
        raw_predictions if source_predictions is None else source_predictions,
        row_type="prediction",
    )
    if source_ground_truth is None:
        ground_truth = assign_source_ids(ground_truth, row_type="ground_truth")
    if source_predictions is None:
        predictions = assign_source_ids(predictions, row_type="prediction")
    return ground_truth, predictions, source_gt, source_preds


def _verify_pr_ap50(curves: list[PRCurve], metrics: Mapping[str, _BackendMetrics]) -> None:
    """Keep the dependency's compute_map authoritative if reconstruction drifts."""
    for curve in curves:
        if curve.gt_count == 0:
            continue
        authoritative = float(metrics[curve.class_name].ap50)
        # Both paths use the same float32 counts and public integrator. This
        # tolerance admits a float32 rounding step, not a population mismatch.
        if curve.ap50 is None or not math.isclose(
            curve.ap50,
            authoritative,
            rel_tol=1e-7,
            abs_tol=1e-9,
        ):
            raise ValueError(
                f"Reconstructed AP50 for class {curve.class_name!r} ({curve.ap50!r}) "
                f"disagrees with authoritative compute_map AP50 ({authoritative!r})"
            )


def compute_evaluation(
    ground_truth: pd.DataFrame,
    raw_predictions: pd.DataFrame,
    predictions: pd.DataFrame,
    *,
    split: str,
    classes: list[str],
    thresholds: Mapping[str, float | int],
    required_classes: list[str] | None,
    iou_threshold: float,
    matching_strategy: str,
    ap_method: str,
    skip_cohen_kappa: bool,
    methodology: Mapping[str, JsonValue] | None = None,
    source_ground_truth: pd.DataFrame | None = None,
    source_predictions: pd.DataFrame | None = None,
    model_identity: ModelIdentity | None = None,
) -> ComputedEvaluation:
    """Compute a split at frozen thresholds without rendering or writing outputs."""
    return compute_prepared_evaluation(
        ground_truth,
        raw_predictions,
        predictions,
        split=split,
        classes=classes,
        thresholds=thresholds,
        required_classes=required_classes,
        iou_threshold=iou_threshold,
        matching_strategy=matching_strategy,
        ap_method=ap_method,
        skip_cohen_kappa=skip_cohen_kappa,
        methodology=methodology,
        source_ground_truth=source_ground_truth,
        source_predictions=source_predictions,
        model_identity=model_identity,
    )


@trace_operation("evaluation.compute")
def compute_prepared_evaluation(
    ground_truth: pd.DataFrame,
    raw_predictions: pd.DataFrame,
    predictions: pd.DataFrame,
    *,
    exclusions: PreparationExclusions | None = None,
    split: str,
    classes: list[str],
    thresholds: Mapping[str, float | int],
    required_classes: list[str] | None,
    iou_threshold: float,
    matching_strategy: str,
    ap_method: str,
    skip_cohen_kappa: bool,
    methodology: Mapping[str, JsonValue] | None = None,
    source_ground_truth: pd.DataFrame | None = None,
    source_predictions: pd.DataFrame | None = None,
    model_identity: ModelIdentity | None = None,
) -> ComputedEvaluation:
    """Compute a split at frozen thresholds without rendering or writing outputs."""
    EvaluationConfig.model_validate(
        {
            "iou_threshold": iou_threshold,
            "matching_strategy": matching_strategy,
            "ap_method": ap_method,
        }
    )
    if not skip_cohen_kappa:
        raise ValueError("Fixed evaluation currently requires skip_cohen_kappa=True")
    validate_prediction_identity(ground_truth, raw_predictions)
    validate_prediction_identity(ground_truth, predictions)
    if source_predictions is not None:
        validate_prediction_identity(ground_truth, source_predictions)
    required = classes if required_classes is None else required_classes
    normalized = validate_thresholds(thresholds, required)
    ground_truth, predictions, source_gt, source_preds = _lineage_frames(
        ground_truth,
        raw_predictions,
        predictions,
        source_ground_truth,
        source_predictions,
    )
    gt_df = _split_ground_truth(ground_truth, split)
    predictions = numeric_confidence(predictions)
    raw_predictions = numeric_confidence(raw_predictions)
    validate_dataframes(predictions, gt_df)
    gt_df = validate_dataframe(gt_df, "prepared_ground_truth")
    predictions = validate_dataframe(predictions, "evaluation_predictions")
    raw_predictions = validate_dataframe(raw_predictions, "evaluation_predictions")
    image_names = [str(value) for value in gt_df["image_name"].unique()]
    with trace_operation(
        "evaluation.match",
        context={"split": split, "images": len(image_names), "rows": len(predictions)},
    ):
        fixed = evaluate_fixed(
            gt_df,
            predictions,
            raw_predictions,
            classes=classes,
            thresholds=normalized,
            split_image_names=image_names,
            iou_threshold=iou_threshold,
            matching_strategy=matching_strategy,
            ap_method=ap_method,
            skip_cohen_kappa=skip_cohen_kappa,
        )
    matches = cast(dict[str, list[MatchRecord]], fixed.unfiltered_matches)
    sliced = cast(dict[str, list[MatchRecord]], fixed.matches)
    payload_methodology: dict[str, JsonValue] = {
        "iou_threshold": iou_threshold,
        "matching_strategy": matching_strategy,
        "ap_method": ap_method,
        "skip_cohen_kappa": skip_cohen_kappa,
    }
    if methodology is not None:
        payload_methodology.update(methodology)
    evaluation_payload = build_evaluation_payload(
        gt_df,
        predictions,
        split=split,
        image_names=image_names,
        thresholds=normalized,
        sliced=sliced,
        methodology=payload_methodology,
        model_identity=model_identity,
    )
    with trace_operation("evaluation.metrics", context={"split": split, "classes": len(classes)}):
        metrics = cast(dict[str, _BackendMetrics], fixed.metrics)
    confusion_matrix = ConfusionMatrixPayload(labels=fixed.class_labels, counts=fixed.cm.tolist())
    with trace_operation("evaluation.pr", context={"split": split, "classes": len(classes)}):
        pr_curves = [PRCurve.model_validate(curve, from_attributes=True) for curve in fixed.pr_curves]
    _verify_pr_ap50(pr_curves, metrics)
    evaluation_payload.report = EvaluationReport(
        classes=list(classes),
        confusion_matrix=confusion_matrix,
        pr_curves=pr_curves,
        average_precisions={
            curve.class_name: ClassAveragePrecision(
                ap50=float(metrics[curve.class_name].ap50) if curve.gt_count else None,
                ap75=float(metrics[curve.class_name].ap75) if curve.gt_count else None,
                ap50_95=float(metrics[curve.class_name].ap50_95) if curve.gt_count else None,
            )
            for curve in pr_curves
        },
    )
    with trace_operation("evaluation.result_rows", context={"split": split}):
        if exclusions is None:
            result_rows = build_result_rows(
                source_gt,
                source_preds,
                prepared_ground_truth=gt_df,
                prepared_predictions=predictions,
                split=split,
                thresholds=normalized,
                matches_pre_threshold=_match_values(matches),
                matches_post_threshold=_match_values(sliced),
            )
        else:
            split_source = source_gt[source_gt["split"] == split]
            source_images = split_source["image_name"].unique().tolist()
            split_predictions = source_preds[source_preds["image_name"].isin(source_images)]
            scoped = dm.PreparedEvaluation(
                source_images,
                split_source,
                numeric_confidence(split_predictions),
                gt_df,
                predictions[predictions["image_name"].isin(source_images)],
                raw_predictions[raw_predictions["image_name"].isin(source_images)],
                exclusions.ground_truth,
                exclusions.predictions,
            )
            evidence = dm.project_evidence(scoped, fixed, thresholds=normalized)
            result_rows = serialize_evidence(split_source, split_predictions, evidence.rows, split)
    # The upstream frames preserve input order. CY exposes surviving predictions in source-index order.
    outcome = SplitOutcome(
        counts={name: ClassCounts.model_validate(metric, from_attributes=True) for name, metric in metrics.items()},
        gt_status=fixed.gt_status.astype({"gt_index": int}),
        pred_status=fixed.pred_status.astype({"pred_index": int}).sort_values("pred_index", ignore_index=True),
    )

    gt_matches, pred_matches = _visualization_frames(gt_df, predictions, outcome)
    return ComputedEvaluation(
        split=split,
        image_names=image_names,
        thresholds=normalized,
        metrics={name: _metric_values(metric) for name, metric in metrics.items()},
        outcome=outcome,
        ground_truth=ground_truth,
        gt_matches=gt_matches,
        pred_matches=pred_matches,
        evaluation_payload=evaluation_payload,
        confusion_matrix=confusion_matrix,
        pr_curves=pr_curves,
        result_rows=result_rows,
        model_identity=model_identity,
    )


def _match_values(matches: Mapping[str, list[MatchRecord]]) -> dict[str, list[MatchResult]]:
    """Keep the dependency's objects inside this adapter at the core boundary."""
    return {
        name: [
            MatchResult(
                type=match.type,
                gt_index=match.gt_index,
                pred_index=match.pred_index,
                gt_label=match.gt_label,
                pred_label=match.pred_label,
                confidence=match.confidence,
                iou=match.iou,
            )
            for match in records
        ]
        for name, records in matches.items()
    }


def _metric_values(metric: _BackendMetrics) -> DetectionMetrics:
    """Copy explicit backend fields after all authoritative computations finish."""
    return DetectionMetrics(
        counts_observed=metric.counts_observed,
        tp=metric.tp,
        fp=metric.fp,
        fn=metric.fn,
        confidence=metric.confidence,
        ap50=metric.ap50,
        ap75=metric.ap75,
        ap50_95=metric.ap50_95,
        cohen_kappa=metric.cohen_kappa,
        precision=metric.precision,
        recall=metric.recall,
        f1_score=metric.f1_score,
        perebrak=metric.perebrak,
        nedobrak=metric.nedobrak,
        precision_ci_lower=metric.precision_ci_lower,
        precision_ci_upper=metric.precision_ci_upper,
        recall_ci_lower=metric.recall_ci_lower,
        recall_ci_upper=metric.recall_ci_upper,
        perebrak_ci_lower=metric.perebrak_ci_lower,
        perebrak_ci_upper=metric.perebrak_ci_upper,
        nedobrak_ci_lower=metric.nedobrak_ci_lower,
        nedobrak_ci_upper=metric.nedobrak_ci_upper,
    )


def score_split(
    gt_df: pd.DataFrame,
    preds_df: pd.DataFrame,
    classes: list[str],
    thresholds: dict[str, float],
    *,
    iou_threshold: float,
    matching_strategy: str,
) -> SplitOutcome:
    """Match boxes once, threshold each class at its frozen confidence, then tally.

    A class missing from ``thresholds`` is scored at 0.0, mirroring
    ``slice_by_conf``. Ground-truth rows whose label is outside ``classes`` are
    excluded from ``gt_status``, because ``slice_by_conf`` drops their records and
    their status would otherwise be unknowable rather than merely undetected.

    ``gt_status`` is built from every scored ground-truth row to preserve the
    recall denominator. Upstream assignment is class-aware for every strategy:
    a cross-class prediction leaves the ground-truth box unmatched and records
    its FN, so ``len(gt_status)`` equals ``tp + fn``.

    Only a class's own TP record marks a ground-truth box detected. A cross-class
    false positive also carries a ``gt_index``, but that box's real status is
    recorded by its own TP or FN record.
    """
    EvaluationConfig.model_validate({"iou_threshold": iou_threshold, "matching_strategy": matching_strategy})
    validate_prediction_identity(gt_df, preds_df)
    preds_df = numeric_confidence(preds_df)
    for frame_name, frame in (("Ground-truth", gt_df), ("Prediction", preds_df)):
        if not frame.index.is_unique:
            raise ValueError(f"{frame_name} index has duplicate labels, so match records cannot join back.")
        if (frame.index < 0).any():
            raise ValueError(
                f"{frame_name} index has negative labels, which collide with the -1 that match "
                "records use for 'no associated box'."
            )

    # Placeholder rows for empty images (no label, no bbox) must stay in the image
    # list so predictions on those images are still counted as false positives.
    split_image_names = gt_df["image_name"].unique().tolist()
    matches = match_boxes(
        gt_df,
        preds_df,
        iou_threshold,
        strategy=matching_strategy,
        split_image_names=split_image_names,
    )
    sliced = cast(dict[str, list[MatchRecord]], slice_by_conf(matches, classes, thresholds))

    scored_gt = gt_df.dropna(subset=BBOX_COLUMNS)
    unknown_labels = sorted(set(scored_gt["instance_label"]) - set(classes), key=str)
    if unknown_labels:
        logger.warning(
            "Ground truth carries label(s) {} outside the scored classes {}; "
            "those boxes are excluded from the outcome.",
            unknown_labels,
            classes,
        )
    outcome = _outcome_from_matches(gt_df, preds_df, classes, sliced)
    logger.debug(
        "Scored {} ground-truth boxes and {} surviving predictions over {} classes",
        len(outcome.gt_status),
        len(outcome.pred_status),
        len(classes),
    )
    return outcome
