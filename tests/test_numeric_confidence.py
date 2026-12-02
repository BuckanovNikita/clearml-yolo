"""Public prepared-frame interfaces must rank confidence numerically and retain source observations."""

from decimal import Decimal
from fractions import Fraction
from importlib import import_module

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


def _cross_class_integer_evaluation(
    truth: pd.DataFrame, source: pd.DataFrame, classes: list[str], *, operating_threshold: float = 0.5
) -> tuple[pd.DataFrame, dict[str, tuple[float, float, float]]]:
    kept = scoring.prepare_predictions(
        source,
        preprocess_conf_threshold=None,
        preprocess_nms_containment_threshold=None,
        preprocess_nms_iou_threshold=0.8,
    )
    fixed = scoring.compute_evaluation(
        truth,
        source,
        kept,
        split="test",
        classes=classes,
        thresholds=dict.fromkeys(classes, operating_threshold),
        required_classes=classes,
        iou_threshold=0.5,
        matching_strategy="iou_prior",
        ap_method="continuous",
        skip_cohen_kappa=True,
    )
    return kept, {label: (m.tp, m.fp, m.fn) for label, m in fixed.metrics.items()}


def test_unsigned_nms_scores_each_image_independently_of_other_numeric_types() -> None:
    mp = import_module("mpmath").mp
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("a", "cat", 0, 0, 10, 10), ("b", "dog", 0, 0, 10, 10)], columns=columns).assign(split="test")
    source = (
        truth.iloc[[0, 0, 1, 1]][columns]
        .reset_index(drop=True)
        .assign(
            instance_label=["other", "cat", "other", "dog"],
            source_row_id=["az", "ah", "bz", "bh"],
            object_id=["ZA", "CA", "ZB", "DB"],
            auxiliary=pd.array([1, 2, 3, 4], dtype="UInt32"),
            confidence=pd.Series([np.uint64(0), Decimal("0.6"), np.uint64(0), mp.mpf("0.7")], dtype=object),
        )
        .set_axis([11, 2, 33, 7])
    )
    original = source.copy(deep=True)
    kept, counts = _cross_class_integer_evaluation(truth, source, ["cat", "dog", "other"])
    pd.testing.assert_frame_equal(kept, original.iloc[[1, 3]].reset_index(drop=True))
    pd.testing.assert_frame_equal(source, original)
    assert counts == {"cat": (1, 0, 0), "dog": (1, 0, 0), "other": (0, 0, 0)}


@pytest.mark.parametrize("kind", ["rational-float", "sympy-fraction", "mpmath-fraction"])
@pytest.mark.parametrize("reverse", [False, True])
def test_equal_boxed_real_scores_keep_first_class_and_operating_match(kind: str, reverse: bool) -> None:
    sympy = import_module("sympy")
    mp = import_module("mpmath").mp
    equal_scores = {
        "rational-float": (sympy.Rational(1, 2), 0.5),
        "sympy-fraction": (sympy.Float("0.5", 50), Fraction(1, 2)),
        "mpmath-fraction": (mp.mpf("0.5"), Fraction(1, 2)),
    }
    left, right = equal_scores[kind]
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("a", "cat", 0, 0, 10, 10)], columns=columns).assign(split="test")
    source = pd.concat([truth[columns]] * 3, ignore_index=True).assign(
        instance_label=["cat", "other", "dog"],
        source_row_id=["first", "zero", "last"],
        confidence=pd.Series([left, np.uint64(0), right], dtype=object),
    )
    if reverse:
        source = source.iloc[::-1].copy()
    kept, counts = _cross_class_integer_evaluation(truth, source, ["cat", "dog", "other"])
    assert kept["source_row_id"].tolist() == [source.iloc[0]["source_row_id"]]
    expected = {"cat": (0, 0, 1), "dog": (0, 1, 0)} if reverse else {"cat": (1, 0, 0), "dog": (0, 0, 0)}
    assert counts == {**expected, "other": (0, 0, 0)}


@pytest.mark.parametrize("kind", ["sympy-rational", "sympy-float", "mpmath"])
@pytest.mark.parametrize("reverse", [False, True])
def test_unsigned_nms_distinguishes_multiprecision_peers_with_the_same_float_value(kind: str, reverse: bool) -> None:
    sympy = import_module("sympy")
    mp = import_module("mpmath").mp.clone()
    mp.dps = 50
    spelling = "0.500000000000000000000000000001"
    high = {
        "sympy-rational": sympy.Rational(spelling),
        "sympy-float": sympy.Float(spelling, 50),
        "mpmath": mp.mpf(spelling),
    }[kind]
    source = pd.DataFrame(
        {
            "image_name": "sample",
            "instance_label": ["low", "zero", "high"],
            "bbox_x_tl": 1,
            "bbox_x_br": 2,
            "bbox_y_tl": 1,
            "bbox_y_br": 2,
            "confidence": pd.Series([Fraction(1, 2), np.uint64(0), high], dtype=object),
        }
    )
    if reverse:
        source = source.iloc[::-1].copy()
    kept = scoring.prepare_predictions(
        source,
        preprocess_conf_threshold=None,
        preprocess_nms_containment_threshold=None,
        preprocess_nms_iou_threshold=0.8,
    )
    assert kept["instance_label"].tolist() == ["high"]
    assert kept["confidence"].iloc[0] is high


def test_unsigned_nms_orders_compact_underflow_scores_in_each_overlapping_pair() -> None:
    mp = import_module("mpmath").mp.clone()
    mp.prec = 200
    tiny = mp.ldexp(1, -(10**12))
    high = mp.ldexp(1, -1500)
    # Disjoint pairs in the same image let every suppression decision be observed.
    pairs = [
        (Decimal("1e-301029995665"), tiny),
        (tiny, Decimal("1e-301029995663")),
        (mp.ldexp(1, -(10**12) - 1), tiny),
        (tiny, Fraction(1, 2**2000)),
        (Fraction(1, 2**1500 + 1), high),
        (np.uint64(0), tiny),
        (high, Fraction(1, 2**1500)),
    ]
    rows = [
        ("sample", "target", i * 10, 0, i * 10 + 3, 3, score, f"{i}-{j}")
        for i, pair in enumerate(pairs)
        for j, score in enumerate(pair)
    ]
    columns = [
        "image_name",
        "instance_label",
        "bbox_x_tl",
        "bbox_y_tl",
        "bbox_x_br",
        "bbox_y_br",
        "confidence",
        "source_row_id",
    ]
    source = pd.DataFrame(rows, columns=columns)
    kept = scoring.prepare_predictions(
        source,
        preprocess_conf_threshold=None,
        preprocess_nms_containment_threshold=0.8,
        preprocess_nms_iou_threshold=None,
    )
    assert kept["source_row_id"].tolist() == ["0-1", "1-1", "2-1", "3-1", "4-1", "5-1", "6-0"]


@pytest.mark.parametrize("kind", ["algebraic", "constant", "below-binary64"])
@pytest.mark.parametrize("reverse", [False, True])
def test_unsigned_nms_compares_tiny_score_with_symbolic_expression(kind: str, reverse: bool) -> None:
    sympy = import_module("sympy")
    mp = import_module("mpmath").mp
    tiny = mp.ldexp(1, -1500)
    higher = {
        "algebraic": sympy.sqrt(2) / 2,
        "constant": sympy.Catalan,
        "below-binary64": sympy.sqrt(2) / 2**1500,
    }[kind]
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("sample", "target", 0, 0, 10, 10)], columns=columns).assign(split="test")
    source = pd.concat([truth[columns]] * 3, ignore_index=True).assign(
        instance_label=["target", "tiny", "zero"],
        source_row_id=["winner", "tiny", "zero"],
        confidence=pd.Series([higher, tiny, np.uint64(0)], dtype=object),
    )
    if reverse:
        source = source.iloc[::-1].copy()
    kept, counts = _cross_class_integer_evaluation(truth, source, ["target", "tiny", "zero"])
    assert kept["source_row_id"].tolist() == ["winner"]
    assert kept["confidence"].iloc[0] is higher
    assert counts["target"] == ((0, 0, 1) if kind == "below-binary64" else (1, 0, 0))


@pytest.mark.parametrize("precision", [53, 200])
@pytest.mark.parametrize("reverse", [False, True])
def test_unsigned_nms_uses_stored_mantissa_across_context_precisions(precision: int, reverse: bool) -> None:
    sympy = import_module("sympy")
    mp = import_module("mpmath").mp
    with mp.workprec(256):
        binary = mp.ldexp(1 + mp.ldexp(1, -100), -1500)
    # sqrt(2) < 2, so the exact binary score is larger even when both display as zero.
    irrational = (1 + sympy.sqrt(2) / 2**101) / 2**1500
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("sample", "target", 0, 0, 10, 10)], columns=columns).assign(split="test")
    source = pd.concat([truth[columns]] * 3, ignore_index=True).assign(
        instance_label=["target", "other", "zero"],
        source_row_id=["binary", "irrational", "zero"],
        confidence=pd.Series([binary, irrational, np.uint64(0)], dtype=object),
    )
    if reverse:
        source = source.iloc[::-1].copy()
    with mp.workprec(precision):
        kept, counts = _cross_class_integer_evaluation(
            truth, source, ["target", "other", "zero"], operating_threshold=0
        )
    assert kept["source_row_id"].tolist() == ["binary"]
    assert kept["confidence"].iloc[0] is binary
    assert counts == {"target": (1, 0, 0), "other": (0, 0, 0), "zero": (0, 0, 0)}


@pytest.mark.parametrize(("peer", "winner"), [("equal", 0), ("larger", 1), ("smaller", 0)])
@pytest.mark.parametrize("reverse", [False, True])
def test_unsigned_nms_compares_compact_symbolic_confidences(peer: str, winner: int, reverse: bool) -> None:
    sympy = import_module("sympy")
    mp = import_module("mpmath").mp
    k = 10**12
    binary = mp.ldexp(1, -k)
    symbolic = {
        "equal": sympy.Pow(2, -k, evaluate=False),
        "larger": sympy.Pow(2, 1 - k, evaluate=False),
        "smaller": sympy.exp(-k),
    }[peer]
    scores = [binary, symbolic, np.uint64(0)]
    source = pd.DataFrame(
        {
            "image_name": "sample",
            "instance_label": ["binary", "symbolic", "zero"],
            "bbox_x_tl": 1,
            "bbox_x_br": 2,
            "bbox_y_tl": 1,
            "bbox_y_br": 2,
            "confidence": pd.Series(scores, dtype=object),
        }
    )
    if reverse:
        source = source.iloc[::-1].copy()
    kept = scoring.prepare_predictions(
        source,
        preprocess_conf_threshold=None,
        preprocess_nms_containment_threshold=None,
        preprocess_nms_iou_threshold=0.8,
    )
    assert kept["confidence"].iloc[0] is scores[1 if reverse and peer == "equal" else winner]


@pytest.mark.parametrize(
    ("k", "shape"),
    [
        (1100, "flat"),
        (16385, "flat"),
        (16385, "nested"),
        (1100, "partial"),
        (16385, "negated"),
        (16385, "constant"),
        (1100, "identity-power"),
        (16385, "square"),
    ],
)
@pytest.mark.parametrize("offset", [-1, 0, 1])
@pytest.mark.parametrize("reverse", [False, True])
def test_unsigned_nms_cancels_opposite_terms_in_symbolic_score(k: int, shape: str, offset: int, reverse: bool) -> None:
    sympy = import_module("sympy")
    mp = import_module("mpmath").mp
    binary = mp.ldexp(1, -k)
    power = sympy.Pow(2, offset - k, evaluate=False)
    if shape == "flat":
        symbolic = sympy.Add(1, power, -1, evaluate=False)
    elif shape == "nested":
        symbolic = sympy.Add(1, sympy.Add(power, -1, evaluate=False), evaluate=False)
    elif shape == "negated":
        inner = sympy.Add(1, -power, evaluate=False)
        symbolic = sympy.Add(1, sympy.Mul(-1, inner, evaluate=False), evaluate=False)
    elif shape in {"identity-power", "square"}:
        # Construct the exact same score under a power. A square with an odd
        # binary exponent needs a factor of sqrt(2) in its base.
        degree = 1 if shape == "identity-power" else 2
        exponent, remainder = divmod(offset - k, degree)
        root = sympy.Rational(1, 2**-exponent) * (sympy.sqrt(2) if remainder else 1)
        inner = sympy.Add(1, sympy.Mul(-1, sympy.Add(1, -root, evaluate=False), evaluate=False), evaluate=False)
        symbolic = sympy.Pow(inner, degree, evaluate=False)
    elif shape == "constant":
        minus_one = sympy.Mul(sympy.Rational(-1, 2), sympy.Pow(4, sympy.Rational(1, 2), evaluate=False), evaluate=False)
        symbolic = sympy.Add(1, power, minus_one, evaluate=False)
    else:
        half = sympy.Rational(1, 2 ** (k - offset + 1))
        symbolic = sympy.Add(1 + half, sympy.Pow(2, offset - k - 1, evaluate=False), -1, evaluate=False)
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("sample", "binary", 0, 0, 10, 10)], columns=columns).assign(split="test")
    source = pd.concat([truth[columns]] * 3, ignore_index=True).assign(
        instance_label=["binary", "symbolic", "zero"],
        source_row_id=["b", "s", "z"],
        confidence=pd.Series([binary, symbolic, np.uint64(0)], dtype=object),
    )
    if reverse:
        source = source.iloc[::-1].copy()
    kept, counts = _cross_class_integer_evaluation(truth, source, ["binary", "symbolic", "zero"], operating_threshold=0)
    binary_wins = offset < 0 or (offset == 0 and not reverse)
    assert kept["source_row_id"].tolist() == ["b" if binary_wins else "s"]
    assert kept["confidence"].iloc[0] is (binary if binary_wins else symbolic)
    expected = (
        {"binary": (1, 0, 0), "symbolic": (0, 0, 0)} if binary_wins else {"binary": (0, 0, 1), "symbolic": (0, 1, 0)}
    )
    assert counts == {**expected, "zero": (0, 0, 0)}


@pytest.mark.parametrize("offset", [-1, 0, 1])
@pytest.mark.parametrize("reverse", [False, True])
def test_unsigned_nms_retains_exact_perturbation_inside_float_sum(offset: int, reverse: bool) -> None:
    sympy = import_module("sympy")
    base = sympy.Add(sympy.Float("0.25", 15), sympy.Rational(offset, 2**64), evaluate=False)
    score = sympy.Pow(base, 2, evaluate=False)
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("sample", "binary", 0, 0, 10, 10)], columns=columns).assign(split="test")
    source = pd.concat([truth[columns]] * 3, ignore_index=True).assign(
        instance_label=["binary", "symbolic", "zero"],
        source_row_id=["b", "s", "z"],
        confidence=pd.Series([Fraction(1, 16), score, np.uint64(0)], dtype=object),
    )
    if reverse:
        source = source.iloc[::-1].copy()
    kept, counts = _cross_class_integer_evaluation(truth, source, ["binary", "symbolic", "zero"], operating_threshold=0)
    binary_wins = offset < 0 or (offset == 0 and not reverse)
    assert kept["source_row_id"].tolist() == ["b" if binary_wins else "s"]
    expected = (
        {"binary": (1, 0, 0), "symbolic": (0, 0, 0)} if binary_wins else {"binary": (0, 0, 1), "symbolic": (0, 1, 0)}
    )
    assert counts == {**expected, "zero": (0, 0, 0)}


@pytest.mark.parametrize("floating_exponent", [False, True])
def test_unsigned_nms_keeps_factored_large_power_compact(
    monkeypatch: pytest.MonkeyPatch, floating_exponent: bool
) -> None:
    sympy = import_module("sympy")
    quarter = sympy.Rational(1, 4)
    exponent = 10**12
    score = sympy.Pow(
        sympy.Add(quarter, quarter, evaluate=False),
        sympy.Float(exponent) if floating_exponent else exponent,
        evaluate=False,
    )
    original_power = sympy.Rational._eval_power

    def guard_allocation(base: object, power: object) -> object:
        # Fail before an allocation of 125 GB if comparison expands the denominator.
        if base == sympy.S.Half and power == exponent:
            pytest.fail("NMS expanded the factored confidence")
        return original_power(base, power)

    monkeypatch.setattr(sympy.Rational, "_eval_power", guard_allocation)
    frame = pd.DataFrame(
        {
            "image_name": "sample",
            "instance_label": ["winner", "compact", "zero"],
            "bbox_x_tl": 1,
            "bbox_x_br": 2,
            "bbox_y_tl": 1,
            "bbox_y_br": 2,
            "confidence": pd.Series([0.5, score, np.uint64(0)], dtype=object),
        }
    )
    for source in (frame, frame.iloc[::-1]):
        kept = scoring.prepare_predictions(
            source,
            preprocess_conf_threshold=None,
            preprocess_nms_containment_threshold=None,
            preprocess_nms_iou_threshold=0.8,
        )
        assert kept["instance_label"].tolist() == ["winner"]
