"""Public prepared-frame interfaces must rank confidence numerically and retain source observations."""

from decimal import Decimal
from fractions import Fraction

import numpy as np
import pandas as pd
import pytest

from clearml_yolo.adapters.evaluation import scoring
from clearml_yolo.adapters.evaluation.pr_curves import build_pr_curves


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
    assert curve.confidence == [0.95, 0.8]
    assert curve.tp == [1, 1]
    assert curve.fp == [0, 1]
    assert fixed.metrics["target"].ap50 == pytest.approx(1.0)
    assert fixed.pred_matches["confidence"].to_dict() == {17: "8e-1", 3: "0.95"}
    pd.testing.assert_frame_equal(before, source)


def test_scientific_filter_compares_scores_and_returns_original_rows() -> None:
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
    assert fixed[["source_row_id", "confidence", "auxiliary"]].to_numpy().tolist() == [["high", "0.9_5", "second"]]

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

    assert calibrate(fixed) == calibrate(fixed.assign(confidence=0.95))


@pytest.mark.parametrize("number", [Decimal, Fraction])
@pytest.mark.parametrize("with_text", [False, True])
def test_exact_scores_survive_ranking_filtering_and_nms(number: type[Decimal | Fraction], with_text: bool) -> None:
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
    assert curve.ap50 == pytest.approx(1.0)
    assert (curve.tp[0], curve.fp[0]) == (1, 0)

    filtered = scoring.prepare_predictions(
        predictions,
        preprocess_conf_threshold=0.5,
        preprocess_nms_containment_threshold=None,
        preprocess_nms_iou_threshold=None,
    )
    assert filtered["source_row_id"].tolist() == ["high"]
    assert filtered["confidence"].iloc[0] == high

    overlapping = predictions.iloc[:2].copy()
    overlapping.loc[:, columns[2:]] = [10, 10, 20, 20]
    kept = scoring.prepare_predictions(
        overlapping,
        preprocess_conf_threshold=None,
        preprocess_nms_containment_threshold=0.9,
        preprocess_nms_iou_threshold=None,
    )
    assert kept["source_row_id"].tolist() == ["high"]
    assert kept["confidence"].iloc[0] == high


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
    pd.testing.assert_frame_equal(kept, expected)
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


@pytest.mark.parametrize(
    "scores",
    [
        pd.Series(pd.Categorical(np.array([0, 1], dtype="uint8"))),
        pd.Series([np.uint8(0), np.uint8(1)], dtype=object),
        pd.Series([np.uint8(0), Decimal("0.999999999999999999"), np.uint64(1)], dtype=object),
        pd.Series([np.uint8(0), Decimal("0.9")], dtype=object),
        pd.Series([np.uint8(0), np.float32(0.5), 0.5000000001], dtype=object),
        pd.Series([np.uint8(0), np.longdouble("0.5"), Decimal("0.51")], dtype=object),
    ],
)
def test_nms_prioritizes_unsigned_values_in_wrapped_scores(scores: pd.Series) -> None:
    source = pd.DataFrame(
        {
            "image_name": "sample",
            "instance_label": "cat",
            "bbox_x_tl": 1,
            "bbox_x_br": 2,
            "bbox_y_tl": 1,
            "bbox_y_br": 2,
            "confidence": scores,
            "auxiliary": range(len(scores)),
        }
    )
    before = source.copy(deep=True)
    kept = scoring.prepare_predictions(
        source,
        preprocess_conf_threshold=None,
        preprocess_nms_containment_threshold=0.8,
        preprocess_nms_iou_threshold=None,
    )
    pd.testing.assert_frame_equal(kept[before.columns], before.iloc[[-1]].reset_index(drop=True))
    assert kept["source_row_id"].tolist() == [f"pred:{len(scores) - 1}"]
    pd.testing.assert_frame_equal(source, before)


def test_ordered_unsigned_category_cutoff_precedes_numeric_nms_ranking() -> None:
    # Category 0 ranks above category 1 for the cutoff. Only score 0 meets threshold 0.
    scores = pd.Categorical([1, 0], categories=np.array([1, 0], dtype="uint8"), ordered=True)
    source = pd.DataFrame(
        {
            "image_name": "sample",
            "instance_label": "cat",
            "bbox_x_tl": 1,
            "bbox_x_br": 2,
            "bbox_y_tl": 1,
            "bbox_y_br": 2,
            "confidence": scores,
        }
    )
    kept = scoring.prepare_predictions(
        source, preprocess_conf_threshold=0, preprocess_nms_containment_threshold=0.8, preprocess_nms_iou_threshold=None
    )
    assert kept["source_row_id"].tolist() == ["pred:1"]
    assert kept["confidence"].dtype == source["confidence"].dtype


@pytest.mark.parametrize("cutoff", [None, 0.5])
@pytest.mark.parametrize("cross_class", [False, True])
@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize("low", [Decimal("0." + "9" * 30), Decimal(1)], ids=["distinct", "tie"])
def test_boxed_unsigned_nms_compares_decimals_before_context_rounding(
    low: Decimal, reverse: bool, cross_class: bool, cutoff: float | None
) -> None:
    scores = pd.Series([low, np.uint64(1)], dtype=object)
    source = pd.DataFrame(
        {
            "image_name": "sample",
            "instance_label": ["cat", "dog" if cross_class else "cat"],
            "bbox_x_tl": 1,
            "bbox_x_br": 2,
            "bbox_y_tl": 1,
            "bbox_y_br": 2,
            "confidence": scores,
            "source_row_id": ["decimal", "unsigned"],
        }
    )
    if reverse:
        source = source.iloc[::-1].copy()
    kept = scoring.prepare_predictions(
        source,
        preprocess_conf_threshold=cutoff,
        preprocess_nms_containment_threshold=None if cross_class else 0.8,
        preprocess_nms_iou_threshold=0.6 if cross_class else None,
    )
    winner = source.iloc[0] if low == 1 else source.loc[1]
    assert kept["source_row_id"].tolist() == [winner["source_row_id"]]
    assert type(kept["confidence"].iloc[0]) is type(winner["confidence"])
    assert kept["confidence"].iloc[0] == winner["confidence"]


def test_nms_rejects_out_of_range_boxed_unsigned_before_deriving_ranks() -> None:
    scores = pd.Series([Decimal("0.5"), np.uint64(2)], dtype=object)
    source = pd.DataFrame(
        {
            "image_name": "sample",
            "instance_label": "cat",
            "bbox_x_tl": 1,
            "bbox_x_br": 2,
            "bbox_y_tl": 1,
            "bbox_y_br": 2,
            "confidence": scores,
        }
    )
    with pytest.raises(ValueError, match="Predictions confidence must be numeric and finite"):
        scoring.prepare_predictions(
            source,
            preprocess_conf_threshold=None,
            preprocess_nms_containment_threshold=0.8,
            preprocess_nms_iou_threshold=None,
        )
