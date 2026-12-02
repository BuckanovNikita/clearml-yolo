"""Rank every source confidence representation using the merged CY float32 baseline."""

from functools import partial

import pandas as pd
import pytest

from clearml_yolo.adapters.evaluation import scoring
from clearml_yolo.core.evaluation.models import EvaluationConfig


@pytest.mark.parametrize(
    ("dtype", "text"),
    [
        ("object", True),
        ("object", False),
        ("string", True),
        ("string[pyarrow]", True),
        ("float64[pyarrow]", False),
        ("float32[pyarrow]", False),
        ("int64[pyarrow]", False),
        ("Float64", False),
        ("Float32", False),
        ("Int64", False),
        ("float16", False),
        ("float64", False),
    ],
)
def test_equal_confidence_order_survives_preparation(dtype: str, text: bool) -> None:
    columns = ["image_name", "instance_label", "bbox_x_tl", "bbox_y_tl", "bbox_x_br", "bbox_y_br"]
    truth = pd.DataFrame([("sample", "cat", 0, 0, 10, 10)], columns=columns).assign(split="test", source_row_id="g")
    source = pd.DataFrame([("sample", "cat", 20, 20, 30, 30)] * 40, columns=columns)
    source.loc[2, columns[2:]] = [0, 0, 10, 10]
    scores: list[str] | list[float] | list[int]
    if text:
        scores = ["0.5", "0.75", "1", "1.0", "0.5"]
    elif dtype in {"Int64", "int64[pyarrow]"}:
        scores = [0, 0, 1, 1, 0]
    else:
        scores = [0.5, 0.75, 1.0, 1.0, 0.5]
    source["confidence"] = pd.Series(scores * 8, dtype=dtype)
    source["source_row_id"] = [f"p{i}" for i in source.index]
    source["aux"] = [f"source-{i}" for i in source.index]
    original = source.copy()

    frames = scoring.prepare_frames(truth, source, EvaluationConfig(preprocess=True))
    expected_tp = [0] + [1] * (len(source) - 1)
    for compute, gt, ap, fixed in (
        (scoring.compute_evaluation, truth, source, source),
        (
            partial(scoring.compute_prepared_evaluation, exclusions=frames.exclusions),
            frames.ground_truth,
            frames.ap_predictions,
            frames.predictions,
        ),
    ):
        result = compute(
            gt,
            ap,
            fixed,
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
        (curve,) = result.pr_curves
        assert curve.tp == expected_tp
        assert curve.fp == [count - tp for count, tp in enumerate(expected_tp, start=1)]
        assert curve.ap50 == result.metrics["cat"].ap50 == 0.5
        published = result.pred_matches.set_index("source_row_id").loc[source["source_row_id"]]
        assert published["confidence"].tolist() == original["confidence"].astype("float32").tolist()
        assert published["aux"].tolist() == original["aux"].tolist()
    pd.testing.assert_frame_equal(source, original)
