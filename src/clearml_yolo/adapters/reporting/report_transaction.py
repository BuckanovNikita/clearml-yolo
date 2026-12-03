"""Publish fully annotated workbook pairs through the reporting producer."""

from collections.abc import Generator, Sequence
from contextlib import contextmanager
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory


@contextmanager
def staged_reports(dev: Path, business: Path, inputs: Sequence[Path]) -> Generator[tuple[Path, Path], None, None]:
    """Publish two reports at destinations already validated by the caller's storage port."""
    from report_generator.v2 import staged_outputs

    # Nested writers own locks and temporary files. Keep those outside the producer's recovery journal.
    with (
        staged_outputs([dev, business], inputs=inputs, overwrite=False) as staged,
        TemporaryDirectory(prefix="cy-report-", dir=dev.parent) as scratch,
    ):
        dev_dir, business_dir = Path(scratch) / "developer", Path(scratch) / "business"
        dev_dir.mkdir()
        business_dir.mkdir()
        workbooks = (dev_dir / dev.name, business_dir / business.name)
        yield workbooks  # noqa: RUF075 - publish only on success. Both contexts clean up on failure.
        for source, target in zip(workbooks, staged, strict=True):
            copyfile(source, target)
