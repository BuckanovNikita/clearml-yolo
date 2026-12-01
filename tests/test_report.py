"""Developer/business reports consume paired current-test comparison dashboards."""

from collections.abc import Mapping
from pathlib import Path

import pandas as pd
import pytest

from clearml_yolo.adapters.clearml.session import ClearMLConfig
from clearml_yolo.application.ports import WorkflowDependencies
from clearml_yolo.application.use_cases.compare import MANIFEST_NAME, ComparisonManifest
from clearml_yolo.application.use_cases.report import build_reports, report
from clearml_yolo.core.identity import IdentityLinks, ModelIdentity
from workflow_dependencies import patch_workflow
from workflow_dependencies import (
    workflow_dependencies as workflow_dependencies,  # noqa: PLC0414 - fixture export
)


@pytest.fixture
def report_generator(
    monkeypatch: pytest.MonkeyPatch, workflow_dependencies: WorkflowDependencies
) -> list[tuple[Path, Path]]:
    pairs: list[tuple[Path, Path]] = []

    def record_pair(candidate: Path, baseline: Path, dev: Path, business: Path, **_options: object) -> tuple[()]:
        pairs.append((candidate, baseline))
        for path in (dev, business):
            pd.DataFrame({"metric": ["f1"]}).to_excel(path, index=False)
        return ()

    monkeypatch.setattr("clearml_yolo.adapters.reporting.reports.build_report_pair", record_pair)
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        "clearml_yolo.application.use_cases.report.init_task",
        lambda *_args, **_kwargs: None,
    )
    return pairs


def _comparison_dir(tmp_path: Path) -> tuple[Path, Path, Path]:
    directory = tmp_path / "comparison"
    directory.mkdir()
    baseline = directory / "full_dashboard_baseline_test.xlsx"
    candidate = directory / "full_dashboard_candidate_test.xlsx"
    pd.DataFrame({"tp": [1], "ap50": [0.5], "Количество примеров train": [30]}, index=["cat"]).to_excel(baseline)
    pd.DataFrame({"tp": [2], "ap50": [0.6], "Количество примеров train": [30]}, index=["cat"]).to_excel(candidate)
    (directory / MANIFEST_NAME).write_text(
        ComparisonManifest(
            split="test",
            baseline_dashboard=baseline.name,
            candidate_dashboard=candidate.name,
            baseline_predictions="baseline.csv",
            candidate_predictions="candidate.csv",
            statistical_workbook="comparison.xlsx",
        ).model_dump_json(indent=2),
        encoding="utf-8",
    )
    return (directory, candidate, baseline)


def test_report_builds_both_formats_from_manifest_pair(
    tmp_path: Path,
    report_generator: list[tuple[Path, Path]],
    workflow_dependencies: WorkflowDependencies,
) -> None:
    comparison, candidate, baseline = _comparison_dir(tmp_path)
    result = report(
        comparison,
        tmp_path / "reports",
        ClearMLConfig(),
        baseline_label="fixture baseline",
        candidate_label="fixture candidate",
        deps=workflow_dependencies,
    )
    assert result.dev_reports["test"].is_file()
    assert result.business_reports["test"].is_file()
    assert report_generator == [(candidate, baseline)]


def test_missing_comparison_manifest_fails_explicitly(
    tmp_path: Path, workflow_dependencies: WorkflowDependencies
) -> None:
    with pytest.raises(FileNotFoundError, match=MANIFEST_NAME):
        report(
            tmp_path / "comparison",
            tmp_path / "reports",
            ClearMLConfig(),
            baseline_label="fixture baseline",
            candidate_label="fixture candidate",
            deps=workflow_dependencies,
        )


def test_missing_paired_dashboard_fails_explicitly(
    tmp_path: Path,
    report_generator: list[tuple[Path, Path]],
    workflow_dependencies: WorkflowDependencies,
) -> None:
    comparison, _, baseline = _comparison_dir(tmp_path)
    baseline.unlink()
    with pytest.raises(FileNotFoundError, match="baseline dashboard"):
        report(
            comparison,
            tmp_path / "reports",
            ClearMLConfig(),
            baseline_label="fixture baseline",
            candidate_label="fixture candidate",
            deps=workflow_dependencies,
        )


def test_build_reports_preserves_candidate_minus_baseline_order(
    tmp_path: Path,
    report_generator: list[tuple[Path, Path]],
    workflow_dependencies: WorkflowDependencies,
) -> None:
    _, candidate, baseline = _comparison_dir(tmp_path)
    build_reports(
        candidate,
        baseline,
        tmp_path / "reports",
        ClearMLConfig(),
        split="test",
        baseline_label="fixture baseline",
        candidate_label="fixture candidate",
        deps=workflow_dependencies,
    )
    assert report_generator == [(candidate, baseline)]


def test_standalone_report_publishes_only_final_workbooks_and_report_configuration(
    tmp_path: Path,
    report_generator: list[tuple[Path, Path]],
    monkeypatch: pytest.MonkeyPatch,
    workflow_dependencies: WorkflowDependencies,
) -> None:
    from openpyxl import load_workbook  # type: ignore[import-untyped]

    comparison, candidate, baseline = _comparison_dir(tmp_path)
    identities = {
        role: ModelIdentity(model_name=f"fixture {role}", model_id=role) for role in ("baseline", "candidate")
    }
    for role, dashboard in (("baseline", baseline), ("candidate", candidate)):
        workflow_dependencies.renderer.annotate_workbook(dashboard, {"model": identities[role]})
    urls = {role: f"https://example.test/models/{role}" for role in identities}

    def links_for_task(_task: object, identity: ModelIdentity) -> IdentityLinks:
        assert identity.model_id is not None
        return IdentityLinks(model_url=urls[identity.model_id])

    monkeypatch.setattr(workflow_dependencies.tracking, "identity_links", links_for_task)
    config = tmp_path / "report.yaml"
    config.write_text("title: audit\n", encoding="utf-8")
    expected: list[str] = []
    uploads: dict[str, object] = {}
    connected: list[tuple[str, Path]] = []
    annotate = workflow_dependencies.renderer.annotate_workbook

    def annotate_before_publication(
        path: Path, identities: Mapping[str, ModelIdentity], *, links: Mapping[str, IdentityLinks] | None = None
    ) -> None:
        assert not uploads
        assert not list((tmp_path / "reports").glob("*.xlsx"))
        annotate(path, identities, links=links)

    monkeypatch.setattr(workflow_dependencies.renderer, "annotate_workbook", annotate_before_publication)

    class FakeTask:
        pass

    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        "clearml_yolo.application.use_cases.report.init_task",
        lambda *_args, **_kwargs: FakeTask(),
    )
    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        "clearml_yolo.application.use_cases.report.expect_artifacts",
        lambda _task, names: expected.extend(names),
    )

    def upload(_task: object, name: str, path: Path) -> None:
        for report_name in expected:
            final = path.with_name(report_name + ".xlsx")
            assert workflow_dependencies.renderer.workbook_identities(final) == identities
            workbook = load_workbook(final)
            try:
                targets = {cell.hyperlink.target for row in workbook.worksheets[0] for cell in row if cell.hyperlink}
                assert set(urls.values()) <= targets
            finally:
                workbook.close()
        uploads[name] = path

    patch_workflow(
        monkeypatch, workflow_dependencies, "clearml_yolo.application.use_cases.report.upload_artifact", upload
    )

    def connect(_task: object, name: str, path: Path) -> Path:
        connected.append((name, path))
        return path

    patch_workflow(
        monkeypatch,
        workflow_dependencies,
        "clearml_yolo.application.use_cases.report.connect_config_file",
        connect,
    )
    report(
        comparison,
        tmp_path / "reports",
        ClearMLConfig(),
        config,
        baseline_label="fixture baseline",
        candidate_label="fixture candidate",
        deps=workflow_dependencies,
    )
    assert connected == [("report", config)]
    assert set(expected) == {"report_dev_test", "report_business_test"}
    assert set(uploads) == set(expected)


def test_failed_second_report_annotation_can_retry_the_same_destination(
    tmp_path: Path,
    report_generator: list[tuple[Path, Path]],
    monkeypatch: pytest.MonkeyPatch,
    workflow_dependencies: WorkflowDependencies,
) -> None:
    comparison, _, _ = _comparison_dir(tmp_path)
    output = tmp_path / "reports"
    annotate = workflow_dependencies.renderer.annotate_workbook

    def fail_business(
        path: Path, identities: Mapping[str, ModelIdentity], *, links: Mapping[str, IdentityLinks] | None = None
    ) -> None:
        # A Windows producer leaves its shared lock file beside each rendered workbook.
        (path.parent / ".report-generator.lock").touch()
        if path.name == "report_business_test.xlsx":
            raise ValueError("invalid business footer")
        annotate(path, identities, links=links)

    def render() -> None:
        report(
            comparison, output, ClearMLConfig(), baseline_label="old", candidate_label="new", deps=workflow_dependencies
        )

    with monkeypatch.context() as patch:
        patch.setattr(workflow_dependencies.renderer, "annotate_workbook", fail_business)
        with pytest.raises(ValueError, match="invalid business footer"):
            render()
    assert not list(output.glob("*.xlsx"))
    render()
    files = sorted(output.glob("*.xlsx"))
    assert [path.name for path in files] == ["report_business_test.xlsx", "report_dev_test.xlsx"]
    before = [path.read_bytes() for path in files]
    with pytest.raises(FileExistsError):
        render()
    assert [path.read_bytes() for path in files] == before


@pytest.mark.parametrize("failed_name", ["report_dev_test", "report_business_test"])
def test_upload_error_preserves_both_local_reports_and_delivery_uncertainty(
    tmp_path: Path,
    failed_name: str,
    report_generator: list[tuple[Path, Path]],
    monkeypatch: pytest.MonkeyPatch,
    workflow_dependencies: WorkflowDependencies,
) -> None:
    comparison, _, _ = _comparison_dir(tmp_path)
    output = tmp_path / "reports"
    tracking = workflow_dependencies.tracking
    monkeypatch.setattr(tracking, "init_task", lambda *_args, **_kwargs: object())
    monkeypatch.setattr(tracking, "expect_artifacts", lambda *_args: None)
    monkeypatch.setattr(
        tracking, "connect_config_file", lambda *_args: pytest.fail("Empty config selects the bundled defaults")
    )
    attempted: list[str] = []
    uncertain = TimeoutError("upload confirmation unavailable")

    def upload(_task: object, name: str, path: Path) -> None:
        attempted.append(name)
        assert path.is_file()
        if name == failed_name:
            raise uncertain

    monkeypatch.setattr(tracking, "upload_artifact", upload)
    with pytest.raises(TimeoutError) as raised:
        report(
            comparison,
            output,
            ClearMLConfig(),
            "",
            baseline_label="old",
            candidate_label="new",
            deps=workflow_dependencies,
        )
    assert raised.value is uncertain
    assert attempted == (["report_dev_test"] if failed_name == "report_dev_test" else ["report_dev_test", failed_name])
    for name in ("report_dev_test.xlsx", "report_business_test.xlsx"):
        assert workflow_dependencies.renderer.workbook_identities(output / name) == {
            "baseline": ModelIdentity(model_name="old"),
            "candidate": ModelIdentity(model_name="new"),
        }


def test_concurrent_reports_retain_one_complete_pair(
    tmp_path: Path,
    report_generator: list[tuple[Path, Path]],
    workflow_dependencies: WorkflowDependencies,
) -> None:
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    comparison, _, _ = _comparison_dir(tmp_path)
    output = tmp_path / "reports"
    ready = Barrier(2)

    def publish(name: str) -> str | None:
        ready.wait(timeout=10)
        try:
            report(
                comparison,
                output,
                ClearMLConfig(),
                baseline_label=name,
                candidate_label=name,
                deps=workflow_dependencies,
            )
        except FileExistsError:
            return None
        return name

    with ThreadPoolExecutor(max_workers=2) as pool:
        winners = [name for name in pool.map(publish, ("first", "second")) if name is not None]
    assert len(winners) == 1
    expected = dict.fromkeys(("baseline", "candidate"), ModelIdentity(model_name=winners[0]))
    for name in ("report_dev_test.xlsx", "report_business_test.xlsx"):
        assert workflow_dependencies.renderer.workbook_identities(output / name) == expected


def test_report_encodes_split_without_changing_logical_identity(
    tmp_path: Path,
    report_generator: list[tuple[Path, Path]],
    workflow_dependencies: WorkflowDependencies,
) -> None:
    comparison, candidate, baseline = _comparison_dir(tmp_path)
    manifest_path = comparison / MANIFEST_NAME
    manifest = ComparisonManifest.model_validate_json(manifest_path.read_text())
    split = "../../../escape/actual"
    manifest.split = split
    manifest_path.write_text(manifest.model_dump_json())
    destination = tmp_path / "reports"
    result = report(
        comparison,
        destination,
        ClearMLConfig(),
        baseline_label="fixture baseline",
        candidate_label="fixture candidate",
        deps=workflow_dependencies,
    )
    assert result.dev_reports[split].parent == destination
    assert result.business_reports[split].parent == destination
    assert result.dev_reports[split].is_file()
    assert report_generator == [(candidate, baseline)]


@pytest.mark.parametrize("custom_staging", [False, True])
def test_embedded_renderer_can_supply_staging_or_use_the_historical_default(
    tmp_path: Path,
    report_generator: list[tuple[Path, Path]],
    workflow_dependencies: WorkflowDependencies,
    custom_staging: bool,
) -> None:
    from collections.abc import Sequence
    from contextlib import AbstractContextManager
    from dataclasses import replace
    from types import SimpleNamespace

    comparison, candidate, baseline = _comparison_dir(tmp_path)
    real = workflow_dependencies.renderer
    embedded = SimpleNamespace(
        build_reports=real.build_reports,
        workbook_identities=real.workbook_identities,
        annotate_workbook=real.annotate_workbook,
    )
    protected: list[Path] = []

    def stage(dev: Path, business: Path, inputs: Sequence[Path]) -> AbstractContextManager[tuple[Path, Path]]:
        protected.extend(inputs)
        return workflow_dependencies.stage_reports(dev, business, inputs)

    if custom_staging:
        embedded.stage_reports = stage
    result = report(
        comparison,
        tmp_path / "embedded-reports",
        ClearMLConfig(),
        baseline_label="old",
        candidate_label="new",
        deps=replace(workflow_dependencies, renderer=embedded),
    )
    assert protected == ([candidate, baseline, comparison / MANIFEST_NAME] if custom_staging else [])
    for path in (result.dev_reports["test"], result.business_reports["test"]):
        assert real.workbook_identities(path) == {
            "baseline": ModelIdentity(model_name="old"),
            "candidate": ModelIdentity(model_name="new"),
        }
