"""Application-owned model identity schema over generic reversible OOXML mechanics.

report-generator owns the package mechanics: bottom placement, hyperlinks, the page footer,
fingerprints and byte-exact recovery of the original workbook. This module owns the identity
envelope (namespace ``https://clearml-yolo/model-identity/v1``, part
``customXml/clearml-yolo-identity.xml``) and the presentation envelope for readable class
aliases; both schemas are stored formats read back from published artifacts.

Envelope order is fixed: the identity envelope wraps the presentation envelope, and readers
unwrap identity first. When identities exist, the identity envelope owns the one visible
footer block and the page footer; the alias notice is appended to it and the presentation
envelope carries metadata only. Annotation always restores the authenticated original first,
so re-annotation is idempotent and replaces any earlier visible layout. Footer lines are
literal strings; visible text never contains task IDs, model IDs or digests.
"""

import json
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from pathlib import Path
from shutil import copymode
from tempfile import TemporaryDirectory
from typing import Any, cast
from xml.etree import ElementTree as ET

import pandas as pd
from report_generator.v2 import (
    MetadataFormat,
    original_workbook_layers,
    read_metadata,
    workbook_display_labels,
)
from report_generator.v2 import annotate_workbook as annotate_package

from clearml_yolo.adapters.observability.tracing import trace_operation
from clearml_yolo.adapters.storage.filesystem import temporary_root, write_path
from clearml_yolo.core.identity import IdentityLinks, ModelIdentity
from clearml_yolo.core.presentation import human_labels, human_text

_META = "customXml/clearml-yolo-identity.xml"
_ALIAS_NOTICE = "Class labels use readable aliases; original values are retained."
_IDENTITY_NS = "https://clearml-yolo/model-identity/v1"
_FORMAT = MetadataFormat(_META, _IDENTITY_NS, "identity", "1", "clearmlYoloIdentity")
_DISPLAY_NS = "https://clearml-yolo/readable-workbook/v1"
_DISPLAY_FORMAT = MetadataFormat(
    "customXml/clearml-yolo-presentation.xml",
    _DISPLAY_NS,
    "presentation",
    "1",
    "clearmlYoloPresentation",
)


def _metadata(content: bytes) -> ET.Element | None:
    return cast(ET.Element | None, read_metadata(content, _FORMAT, _model_metadata))


def _model_metadata(root: ET.Element) -> dict[str, ModelIdentity]:
    text = root.findtext(f"{{{_IDENTITY_NS}}}models")
    if text is None:
        raise ValueError("Workbook identity metadata has no models")
    try:
        return _validate_models(json.loads(text))
    except (ValueError, TypeError) as error:
        raise ValueError("Invalid workbook model identity metadata") from error


def _validate_models(raw: Any) -> dict[str, ModelIdentity]:
    if not isinstance(raw, dict) or not raw or any(not isinstance(role, str) or not role.strip() for role in raw):
        raise ValueError("Workbook identities must be a nonempty role mapping")
    return {role: ModelIdentity.model_validate(value) for role, value in raw.items()}


def workbook_identities(path: str | Path) -> dict[str, ModelIdentity]:
    """Recover model identities, or return empty for historical workbooks."""
    identities: dict[str, ModelIdentity] = {}

    def record_models(root: ET.Element) -> None:
        identities.update(_model_metadata(root))

    # Identity readers must also authenticate the presentation layer inside the original.
    layers = ((_FORMAT, record_models), (_DISPLAY_FORMAT, _presentation_labels))
    original_workbook_layers(Path(path).read_bytes(), layers)
    return identities


def _original(content: bytes) -> bytes:
    return cast(bytes, original_workbook_layers(content, METADATA_LAYERS))


@contextmanager
def deannotated_workbook(path: str | Path) -> Iterator[Path]:
    """Yield the original layout; reject edits that would make original metrics stale."""
    source = Path(path)
    content = source.read_bytes()
    restored = _original(content)
    if restored == content:
        yield source
        return
    with TemporaryDirectory(prefix="clearml-yolo-dashboard-", dir=temporary_root()) as directory:
        original = Path(directory) / source.name
        write_path(original).write_bytes(restored)
        yield original


@trace_operation("report.dashboard.read")
def read_dashboard(path: str | Path, **kwargs: Any) -> pd.DataFrame:
    """Read historical or annotated digital-metrics dashboards with pandas."""
    with deannotated_workbook(path) as source:
        frame = pd.read_excel(source, **kwargs)
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("Dashboard reader requires one worksheet")
    return frame


def _presentation_labels(root: ET.Element) -> dict[str, str]:
    text = root.findtext(f"{{{_DISPLAY_NS}}}labels")
    if text is None:
        raise ValueError("Readable workbook metadata has no label mapping")
    labels = json.loads(text)
    if not isinstance(labels, dict) or not all(
        isinstance(key, str) and isinstance(value, str) for key, value in labels.items()
    ):
        raise ValueError("Invalid readable workbook label mapping")
    return labels


# Verify the outer identity envelope before the embedded readable-label envelope.
METADATA_LAYERS = ((_FORMAT, _model_metadata), (_DISPLAY_FORMAT, _presentation_labels))


def humanize_workbook(path: str | Path) -> None:
    """Make displayed strings readable with integrity-checked original recovery."""
    path = write_path(path)
    content = path.read_bytes()
    identity = _metadata(content)
    if identity is not None:
        annotate_workbook(path, _model_metadata(identity))
        return
    if read_metadata(content, _DISPLAY_FORMAT, _presentation_labels) is not None:
        return
    _humanize_labels(path, visible_notice=True)


def _humanize_labels(path: Path, *, visible_notice: bool) -> bool:
    """Apply readable class aliases; return whether any visible label changed.

    The identity footer owns visible lines when identities exist, so its caller asks
    for a metadata-only envelope and appends the alias notice to one footer block.
    """
    labels = human_labels(workbook_display_labels(path.read_bytes()))
    if all(original == display for original, display in labels.items()):
        return False
    # Generic annotation owns relationships, footer placement and the original bytes.
    # The second envelope is separate from the established model-identity schema.
    annotate_package(
        path,
        banner_lines=[_ALIAS_NOTICE] if visible_notice else [],
        metadata_texts={"labels": json.dumps(labels, ensure_ascii=False)},
        format=_DISPLAY_FORMAT,
        validate=_presentation_labels,
        placement="bottom",
        display_labels=labels,
    )
    return True


def _source_status(identity: ModelIdentity) -> str:
    return f"Training source: {'recorded' if identity.training_task_id else 'unavailable'}"


def _footer_lines(
    identities: Mapping[str, ModelIdentity], links: Mapping[str, IdentityLinks]
) -> tuple[list[str], list[str | None]]:
    """Readable identity lines and their exact link targets; identifiers stay hidden.

    Lines are literal inline strings, so formula-like names are never evaluated.
    """
    lines: list[str] = []
    targets: list[str | None] = []
    for role, identity in identities.items():
        link = links.get(role, IdentityLinks())
        lines.append(f"{human_text(role)}: {identity.label}")
        targets.append(link.model_url if identity.model_id else None)
        if identity.training_task_id and link.task_url:
            lines.append("Training task: open in ClearML")
            targets.append(link.task_url)
        else:
            lines.append(_source_status(identity))
            targets.append(None)
    return lines, targets


def _page_footer(identities: Mapping[str, ModelIdentity]) -> str:
    return " | ".join(
        f"{human_text(role)}: {identity.label} · {_source_status(identity)}" for role, identity in identities.items()
    )


@trace_operation("report.workbook.annotate")
def annotate_workbook(
    path: str | Path,
    identities: Mapping[str, ModelIdentity],
    *,
    links: Mapping[str, IdentityLinks] | None = None,
) -> None:
    """Append the identity footer, preserving metadata v1 and byte-exact recovery.

    Original table coordinates never move. Roles without links render plain text.
    """
    path = write_path(path).resolve()
    if not identities:
        raise ValueError("Workbook annotation requires at least one model identity")
    original = _original(path.read_bytes())
    # Publish both envelopes together so a failed outer annotation leaves the prior workbook readable.
    with TemporaryDirectory(prefix=".cy-identity-", dir=path.parent) as directory:
        staged = Path(directory) / path.name
        staged.write_bytes(original)
        lines, targets = _footer_lines(identities, links or {})
        if _humanize_labels(staged, visible_notice=False):
            lines.append(_ALIAS_NOTICE)
            targets.append(None)
        annotate_package(
            staged,
            banner_lines=lines,
            banner_links=targets,
            page_footer=_page_footer(identities),
            placement="bottom",
            metadata_texts={
                "models": json.dumps(
                    {role: identity.model_dump() for role, identity in identities.items()},
                    ensure_ascii=False,
                )
            },
            format=_FORMAT,
            validate=_model_metadata,
        )
        copymode(path, staged)
        staged.replace(path)
