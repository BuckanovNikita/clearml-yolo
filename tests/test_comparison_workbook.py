"""The comparison workbook is the audit trail, so its layout is asserted literally."""

from pathlib import Path

import pandas as pd
import pytest
from openpyxl import load_workbook  # type: ignore[import-untyped]

from clearml_yolo.adapters.reporting.comparison_workbook import write_comparison_workbook


def _row(
    class_name: str,
    *,
    is_pooled: bool = False,
    precision_baseline: float = 0.5,
    precision_p_bh: float = 0.02,
    precision_verdict: str = "improved",
) -> dict[str, object]:
    return {
        "class_name": class_name,
        "is_pooled": is_pooled,
        "threshold_baseline": 0.35,
        "threshold_candidate": 0.4,
        "tp_baseline": 10,
        "fp_baseline": 3,
        "fn_baseline": 4,
        "tp_candidate": 12,
        "fp_candidate": 2,
        "fn_candidate": 2,
        "precision_baseline": precision_baseline,
        "precision_candidate": 0.857142857,
        "precision_delta": 0.0952380952,
        "precision_ci_lower": -0.0123456789,
        "precision_ci_upper": 0.2028398748,
        "precision_p_value": 0.0312345678,
        "precision_p_bh": precision_p_bh,
        "precision_verdict": precision_verdict,
        "recall_baseline": 0.714285714,
        "recall_candidate": 0.857142857,
        "recall_delta": 0.142857143,
        "recall_ci_lower": 0.0111111111,
        "recall_ci_upper": 0.2745555555,
        "recall_p_value": 0.0456789012,
        "recall_p_bh": 0.0912345678,
        "recall_verdict": "not_significant",
    }


@pytest.fixture
def rows() -> pd.DataFrame:
    return pd.DataFrame(
        [
            _row("total", is_pooled=True, precision_p_bh=float("nan")),
            _row("cat"),
            _row("dog", precision_baseline=float("nan"), precision_verdict="degraded"),
        ]
    )


@pytest.fixture
def excluded() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"class_name": "ferret", "reason": "нет GT-объектов в сплите"},
            {"class_name": "otter", "reason": "мало примеров в обучении"},
        ]
    )


@pytest.fixture
def methodology() -> dict[str, object]:
    return {
        "Тест для precision": "бутстрэп по изображениям",
        "Тест для recall": "тест Макнемара",
        "Размер семейства гипотез": 2,
        "q (FDR)": 0.1,
        "Зерно ГПСЧ": 12345,
        "Источник порогов": "прод-конфиг",
        "Источник весов": "clearml://task/abc123",
        "Изображений": 500,
        "Боксов GT": 1370,
    }


def test_opaque_class_labels_are_readable_but_original_workbook_and_csv_keys_survive(
    tmp_path: Path,
    methodology: dict[str, object],
) -> None:
    from clearml_yolo.adapters.reporting.workbook_identity import deannotated_workbook

    names = ["0123456789abcdef" * 2, "fedcba9876543210" * 2]
    rows = pd.DataFrame([_row(name) for name in names])
    excluded = pd.DataFrame([{"class_name": names[0], "reason": "No examples"}])
    path = tmp_path / "comparison.xlsx"
    write_comparison_workbook(rows, excluded, methodology, path)
    workbook = load_workbook(path)
    visible = [str(cell.value) for sheet in workbook for row in sheet for cell in row]
    assert all(name not in " ".join(visible) for name in names)
    workbook.close()
    with deannotated_workbook(path) as source:
        original = pd.read_excel(source)
    assert original["Класс"].tolist() == names
    assert rows["class_name"].tolist() == names
    assert pd.read_csv(path.with_name("comparison_excluded.csv"))["Класс"].tolist() == names[:1]
