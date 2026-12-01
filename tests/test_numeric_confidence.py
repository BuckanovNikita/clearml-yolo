"""Public prepared-frame interfaces must rank confidence numerically and retain source observations."""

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
