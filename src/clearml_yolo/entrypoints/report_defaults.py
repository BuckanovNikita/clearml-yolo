"""Supply the reporting transaction for manually constructed workflow bundles."""

from collections.abc import Sequence
from contextlib import AbstractContextManager
from pathlib import Path


def stage_report_pair(dev: Path, business: Path, inputs: Sequence[Path]) -> AbstractContextManager[tuple[Path, Path]]:
    from clearml_yolo.adapters.reporting.report_transaction import staged_reports

    return staged_reports(dev, business, inputs)
