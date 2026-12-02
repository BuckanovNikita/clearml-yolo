"""Compatibility entry point for prediction-confidence validation."""

import numpy as np
import numpy.typing as npt
import pandas as pd


def prediction_confidence(scores: pd.Series) -> npt.NDArray[np.float32]:
    """Return the same float32 observations used by the scientific evaluator."""
    from clearml_yolo.adapters.evaluation.numeric import (  # noqa: PLC0415 - load the producer only for scoring.
        prediction_confidence as producer_confidence,
    )

    return producer_confidence(scores)
