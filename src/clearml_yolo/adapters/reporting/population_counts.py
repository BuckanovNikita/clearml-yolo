"""Supply checkpoint-owned split counts to the shared workbook renderer."""

from collections.abc import Mapping
from pathlib import Path

from report_generator.v2 import PopulationEvidence
from report_generator.v2 import annotate_population_counts as write_populations
from report_generator.v2.counts import DATASET_COUNTS_SHEET

from clearml_yolo.adapters.reporting.workbook_identity import METADATA_LAYERS
from clearml_yolo.adapters.storage.filesystem import write_path
from clearml_yolo.core.identity import ModelIdentity

__all__ = ["DATASET_COUNTS_SHEET", "annotate_population_counts", "population_evidence"]


# The released reporting package has no py.typed marker.
def population_evidence(  # type: ignore[no-any-unimported]
    identity: ModelIdentity | None, counts: dict[str, dict[str, int]] | None
) -> PopulationEvidence:
    return PopulationEvidence(
        model_name=identity.model_name if identity else None,
        training_task_id=identity.training_task_id if identity else None,
        counts=counts,
    )


def annotate_population_counts(
    path: Path,
    populations: Mapping[str, tuple[ModelIdentity | None, dict[str, dict[str, int]] | None]],
) -> None:
    """Replace the original population sheet after authenticating the CY envelopes."""
    write_populations(
        write_path(path),
        {role: population_evidence(identity, counts) for role, (identity, counts) in populations.items()},
        layers=METADATA_LAYERS,
    )
