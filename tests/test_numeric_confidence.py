"""Public prepared-frame interfaces must rank confidence numerically and retain source observations."""

from decimal import Decimal
from fractions import Fraction
from functools import partial

import numpy as np
import pandas as pd
import pytest

from clearml_yolo.adapters.evaluation import scoring
from clearml_yolo.adapters.evaluation.pr_curves import build_pr_curves
from clearml_yolo.core.evaluation.models import PreparationExclusions


def test_prepared_frames_rank_confidence_numerically_without_changing_caller_rows() -> None:
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("sample", "target", 0, 0, 10, 10)], columns=columns).assign(split="val")
    source = pd.DataFrame(
        [
            ("sample", "target", 30, 30, 40, 40, "8e-1"),
            ("sample", "target", 0, 0, 10, 10, "0.95"),
        ],
        columns=[*columns, "confidence"],
        index=pd.Index([17, 3]),
    )
    source["confidence"] = source["confidence"].astype(object)
    before = source.copy(deep=True)
    fixed = scoring.compute_evaluation(
        truth,
        source,
        source,
        split="val",
        classes=["target"],
        thresholds={"target": 0.5},
        required_classes=["target"],
        iou_threshold=0.5,
        matching_strategy="iou_prior",
        ap_method="continuous",
        skip_cohen_kappa=True,
    )
    (curve,) = build_pr_curves(
        truth, source, classes=["target"], image_names=["sample"], matching_strategy="iou_prior", ap_method="continuous"
    )
    assert fixed.pr_curves == [curve]
    assert curve.confidence == np.array([0.95, 0.8], dtype=np.float32).tolist()
    assert curve.tp == [1, 1]
    assert curve.fp == [0, 1]
    assert fixed.metrics["target"].ap50 == pytest.approx(1.0)
    assert fixed.pred_matches["confidence"].to_dict() == {17: float(np.float32(0.8)), 3: float(np.float32(0.95))}
    pd.testing.assert_frame_equal(before, source)


def test_filter_and_calibration_use_float32_without_losing_lineage() -> None:
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("sample", "target", 0, 0, 10, 10)], columns=columns).assign(split="val")
    source = pd.concat([truth.drop(columns="split")] * 2, ignore_index=True).assign(
        confidence=["8e-1", "0.9_5"], source_row_id=["low", "high"], auxiliary=["first", "second"]
    )
    fixed = scoring.prepare_predictions(
        source,
        preprocess_conf_threshold=0.85,
        preprocess_nms_containment_threshold=0.9,
        preprocess_nms_iou_threshold=None,
    )
    assert fixed[["source_row_id", "confidence", "auxiliary"]].to_numpy().tolist() == [
        ["high", float(np.float32(0.95)), "second"]
    ]

    def calibrate(frame: pd.DataFrame) -> dict[str, float]:
        return scoring.calibrate_thresholds(
            truth,
            frame,
            calibration_split="val",
            classes=["target"],
            iou_threshold=0.5,
            matching_strategy="iou_prior",
            confidence_optimization="per_class",
        )

    assert calibrate(fixed) == calibrate(fixed.assign(confidence="0.9_5")) == {"target": float(np.float32(0.95))}


@pytest.mark.parametrize("number", [Decimal, Fraction])
@pytest.mark.parametrize("with_text", [False, True])
def test_float32_ties_in_ranking_filtering_and_nms(number: type[Decimal | Fraction], with_text: bool) -> None:
    low = number("0.499999999999999999")
    high = number("0.500000000000000001")
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("sample", "target", 10, 10, 20, 20)], columns=columns).assign(split="val")
    rows = [
        ("sample", "target", 0, 0, 5, 5, low, "low"),
        ("sample", "target", 10, 10, 20, 20, high, "high"),
    ]
    predictions = pd.DataFrame(rows, columns=[*columns, "confidence", "source_row_id"])
    if with_text:
        text_row = pd.DataFrame([("sample", "target", 30, 30, 40, 40, "1e-1", "text")], columns=predictions.columns)
        predictions = pd.concat([predictions, text_row], ignore_index=True)

    (curve,) = build_pr_curves(
        truth,
        predictions,
        classes=["target"],
        image_names=["sample"],
        matching_strategy="iou_prior",
        ap_method="continuous",
    )
    assert curve.ap50 == pytest.approx(0.5)
    assert curve.confidence[:2] == [0.5, 0.5]
    assert (curve.tp[0], curve.fp[0]) == (0, 1)

    filtered = scoring.prepare_predictions(
        predictions,
        preprocess_conf_threshold=0.5,
        preprocess_nms_containment_threshold=None,
        preprocess_nms_iou_threshold=None,
    )
    assert filtered["source_row_id"].tolist() == ["low", "high"]
    assert filtered["confidence"].dtype == np.float32

    overlapping = predictions.iloc[:2].copy()
    overlapping.loc[:, columns[2:]] = [10, 10, 20, 20]
    kept = scoring.prepare_predictions(
        overlapping,
        preprocess_conf_threshold=None,
        preprocess_nms_containment_threshold=0.9,
        preprocess_nms_iou_threshold=None,
    )
    assert kept["source_row_id"].tolist() == ["low"]
    assert kept["confidence"].iloc[0] == np.float32(0.5)


@pytest.mark.parametrize("dtype", ["uint8", "UInt8", "uint8[pyarrow]", "int8"])
@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize(("scores", "cutoff"), [((0, 1), None), ((0, 1), 0.5), ((1, 1), None), ((0, 0), None)])
def test_nms_keeps_highest_integer_score_and_first_tied_occurrence(
    dtype: str, reverse: bool, scores: tuple[int, int], cutoff: float | None
) -> None:
    source = pd.DataFrame(
        {
            "image_name": "sample",
            "instance_label": "target",
            "bbox_x_tl": 0,
            "bbox_y_tl": 0,
            "bbox_x_br": 10,
            "bbox_y_br": 10,
            "confidence": pd.Series(scores, dtype=dtype).array,
            "source_row_id": ["a", "b"],
            "object_id": ["object-a", "object-b"],
            "auxiliary": [11, 23],
        },
        index=[17, 3],
    )
    if reverse:
        source = source.iloc[::-1].copy()
    before = source.copy(deep=True)
    kept = scoring.prepare_predictions(
        source,
        preprocess_conf_threshold=cutoff,
        preprocess_nms_containment_threshold=0.8,
        preprocess_nms_iou_threshold=None,
    )
    expected = before[before["confidence"] == max(scores)].iloc[:1].reset_index(drop=True)
    pd.testing.assert_frame_equal(kept, expected.astype({"confidence": np.float32}))
    pd.testing.assert_frame_equal(source, before)


@pytest.mark.parametrize("dtype", ["uint8", "UInt8", "uint8[pyarrow]", "int8"])
def test_integer_nms_operating_point_counts_use_the_winner_and_ap_uses_both_rows(dtype: str) -> None:
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("sample", "target", 0, 0, 10, 10)], columns=columns).assign(split="test")
    predictions = pd.concat([truth[columns]] * 2, ignore_index=True).assign(confidence=pd.Series([0, 1], dtype=dtype))
    kept = scoring.prepare_predictions(
        predictions,
        preprocess_conf_threshold=None,
        preprocess_nms_containment_threshold=0.8,
        preprocess_nms_iou_threshold=None,
    )
    fixed = scoring.compute_evaluation(
        truth,
        predictions,
        kept,
        split="test",
        classes=["target"],
        thresholds={"target": 0.5},
        required_classes=["target"],
        iou_threshold=0.5,
        matching_strategy="iou_prior",
        ap_method="continuous",
        skip_cohen_kappa=True,
    )
    metrics = fixed.metrics["target"]
    assert metrics.ap50 == pytest.approx(1.0)
    assert fixed.pr_curves[0].confidence == [1, 0]
    assert (metrics.tp, metrics.fp, metrics.fn) == (1, 0, 0)
    assert fixed.pred_matches["source_row_id"].tolist() == ["pred:1"]


def test_cross_class_iou_nms_alone_prioritizes_unsigned_confidence() -> None:
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    predictions = pd.DataFrame([("sample", "a", 0, 0, 10, 10), ("sample", "b", 0, 0, 10, 10)], columns=columns).assign(
        confidence=pd.array([0, 1], dtype="uint64")
    )
    kept = scoring.prepare_predictions(
        predictions,
        preprocess_conf_threshold=None,
        preprocess_nms_containment_threshold=None,
        preprocess_nms_iou_threshold=0.0,
    )
    assert kept["source_row_id"].tolist() == ["pred:1"]


@pytest.mark.parametrize("invalid", ["invalid", object(), None, float("nan"), "1e100", "-inf", 1.5, -0.5, 1 + 2j])
def test_preparation_rejects_invalid_float32_scores_without_optional_preprocessing(invalid: object) -> None:
    source = pd.DataFrame(
        [("sample", "a", 0, 0, 5, 5, invalid)],
        columns=[
            "image_name",
            "instance_label",
            "bbox_x_tl",
            "bbox_y_tl",
            "bbox_x_br",
            "bbox_y_br",
            "confidence",
        ],
    )
    with pytest.raises(ValueError, match="confidence"):
        scoring.prepare_predictions(
            source,
            preprocess_conf_threshold=None,
            preprocess_nms_containment_threshold=None,
            preprocess_nms_iou_threshold=None,
        )


def test_fixed_matching_and_source_threshold_flag_use_the_same_rounded_score() -> None:
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("sample", "target", 0, 0, 5, 5)], columns=columns).assign(split="test")
    source = truth[columns].assign(confidence="0.4999999999")
    thresholds = {"target": 0.5}
    result = scoring.compute_evaluation(
        truth,
        source,
        source,
        split="test",
        classes=["target"],
        thresholds=thresholds,
        required_classes=None,
        iou_threshold=0.5,
        matching_strategy="iou_prior",
        ap_method="continuous",
        skip_cohen_kappa=True,
    )
    assert result.metrics["target"].tp == 1
    assert result.pr_curves[0].confidence == [0.5]
    assert result.evaluation_payload.predictions[0].confidence == 0.5
    row = result.result_rows[result.result_rows["row_type"] == "predict"].iloc[0]
    assert row["confidence"] == "0.4999999999"
    assert row["evaluation_status"] == "TP"
    assert not row["is_below_threshold"]
    direct = scoring.score_split(
        truth, source, ["target"], thresholds, iou_threshold=0.5, matching_strategy="iou_prior"
    )
    assert direct.counts["target"].tp == 1


def test_mixed_scores_are_cast_before_nms_even_when_float32_underflows() -> None:
    scores = pd.Series([Decimal("1e-1000"), np.uint64(0), "0"], dtype=object)
    source = pd.DataFrame(
        {
            "image_name": "sample",
            "instance_label": ["a", "b", "c"],
            "bbox_x_tl": 0,
            "bbox_y_tl": 0,
            "bbox_x_br": 10,
            "bbox_y_br": 10,
            "confidence": scores,
        }
    )
    kept = scoring.prepare_predictions(
        source,
        preprocess_conf_threshold=None,
        preprocess_nms_containment_threshold=None,
        preprocess_nms_iou_threshold=0.8,
    )
    assert kept["source_row_id"].tolist() == ["pred:0"]
    assert kept["confidence"].dtype == np.float32
    assert kept["confidence"].tolist() == [0.0]


@pytest.mark.parametrize(("score", "cutoff"), [(0.7, 0.7), (0.5, np.nextafter(0.5, 1.0)), (0.0, 5e-324), (0.5, 0.5)])
def test_preprocessing_respects_supplied_cutoff_precision(score: float, cutoff: float) -> None:
    source = pd.DataFrame(
        [("sample", "a", 0, 0, 3, 3, score)],
        columns=[
            "image_name",
            "instance_label",
            "bbox_x_tl",
            "bbox_y_tl",
            "bbox_x_br",
            "bbox_y_br",
            "confidence",
        ],
    )
    kept = scoring.prepare_predictions(
        source,
        preprocess_conf_threshold=float(cutoff),
        preprocess_nms_containment_threshold=None,
        preprocess_nms_iou_threshold=None,
    )
    assert len(kept) == int(float(np.float32(score)) >= cutoff)


@pytest.mark.parametrize("score", [pd.Timestamp(0), pd.Timedelta(1, unit="ns")])
def test_temporal_columns_are_rejected_at_scoring_entry_points(score: pd.Timestamp | pd.Timedelta) -> None:
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("sample", "target", 0, 0, 5, 5)], columns=columns).assign(split="test")
    source = truth[columns].assign(confidence=[score])
    with pytest.raises(ValueError, match="confidence"):
        scoring.score_split(
            truth, source, ["target"], {"target": 0.0}, iou_threshold=0.5, matching_strategy="iou_prior"
        )


def test_preparation_casts_only_observed_categorical_scores() -> None:
    scores = pd.Categorical([".7"], categories=["unknown", ".7"])
    source = pd.DataFrame(
        {
            "image_name": "sample",
            "instance_label": "cat",
            "bbox_x_tl": 0,
            "bbox_y_tl": 0,
            "bbox_x_br": 3,
            "bbox_y_br": 3,
            "confidence": scores,
        }
    )
    kept = scoring.prepare_predictions(
        source,
        preprocess_conf_threshold=0.6,
        preprocess_nms_containment_threshold=None,
        preprocess_nms_iou_threshold=None,
    )
    assert kept["confidence"].dtype == np.float32
    assert kept["confidence"].tolist() == [float(np.float32(0.7))]


def test_arrow_timestamp_confidence_is_rejected() -> None:
    pa = pytest.importorskip("pyarrow")

    scores = pd.Series([1], dtype=pd.ArrowDtype(pa.timestamp("ns", tz="UTC")))
    source = pd.DataFrame(
        {
            "image_name": "sample",
            "instance_label": "cat",
            "bbox_x_tl": 0,
            "bbox_y_tl": 0,
            "bbox_x_br": 3,
            "bbox_y_br": 3,
            "confidence": scores,
        }
    )
    with pytest.raises(ValueError, match="confidence"):
        scoring.prepare_predictions(
            source,
            preprocess_conf_threshold=0.6,
            preprocess_nms_containment_threshold=None,
            preprocess_nms_iou_threshold=None,
        )


@pytest.mark.parametrize(
    "invalid",
    [
        np.ma.array(0.8, mask=True),
        np.array(np.complex64(0.75 + 0.5j), dtype=object),
        np.array(np.datetime64(1, "ns"), dtype=object),
        np.array((0.75 + 0.5j,), dtype=[("score", "c8")])[()],
        np.array((1,), dtype=[("score", "M8[ns]")]),
    ],
)
@pytest.mark.parametrize("prepared_evidence", [False, True])
def test_excluded_source_score_uses_same_validation_as_scoring(invalid: object, prepared_evidence: bool) -> None:
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("sample", "target", 0, 0, 5, 5)], columns=columns).assign(split="test")
    valid = truth[columns].assign(source_row_id="valid", confidence=0.75)
    excluded = valid.assign(source_row_id="excluded", bbox_x_br=0, confidence=pd.Series([invalid], dtype=object))
    compute = (
        partial(
            scoring.compute_prepared_evaluation,
            exclusions=PreparationExclusions({}, {"excluded": "invalid_geometry:zero_area"}),
        )
        if prepared_evidence
        else scoring.compute_evaluation
    )
    with pytest.raises(ValueError, match="confidence"):
        compute(
            truth,
            valid,
            valid,
            source_predictions=pd.concat([valid, excluded], ignore_index=True),
            split="test",
            classes=["target"],
            thresholds={"target": 0.6},
            required_classes=["target"],
            iou_threshold=0.5,
            matching_strategy="iou_prior",
            ap_method="continuous",
            skip_cohen_kappa=True,
        )
