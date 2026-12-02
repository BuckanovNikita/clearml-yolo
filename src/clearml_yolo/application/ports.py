"""Typed capabilities required by application workflows, supplied per invocation.

``WorkflowDependencies`` is the only way a workflow reaches storage, models, evaluation,
rendering, tracking, publication and logging. Tests and embedding applications may pass
their own implementations without touching shared state. ``ExecutionResources`` carries
logging, progress and ``trace_operation``; an alternative implementation must provide an
outcome-preserving context manager there, a no-op when tracing is not needed.
``TrackingSession`` and ``RunStorage`` are cohesive per-invocation lifecycles: keep each
port whole rather than splitting it to satisfy method-count rules. ``ground_truth_repository``
retains its original position for positional callers.
"""

from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass, field
from os import stat_result
from pathlib import Path
from typing import Any, Literal, Protocol, runtime_checkable

import pandas as pd
from pydantic import JsonValue

from clearml_yolo.application.contracts import (
    ClearMLConfig,
    ClearMLDatasetRef,
    DatasetFormat,
    GroundTruthRead,
    ImageNameMode,
    ModelRef,
    PairedDashboards,
    PreparedDataset,
    ResolvedGroundTruth,
    ScoredResolution,
    TrainResult,
    VocabularyReport,
)
from clearml_yolo.core.comparison.tables import ComparisonTables
from clearml_yolo.core.evaluation.models import (
    ComputedEvaluation,
    DetectionMetrics,
    EvaluatedSplit,
    EvaluationArtifacts,
    EvaluationConfig,
    EvaluationFrames,
    PreparationExclusions,
    SplitOutcome,
)
from clearml_yolo.core.export_requests import ExportRequest, ExportResult
from clearml_yolo.core.identity import IdentityLinks, ModelIdentity
from clearml_yolo.core.models import CheckpointMetadata
from clearml_yolo.core.pipeline_outcome import PipelineOutcome
from clearml_yolo.core.publication import FiftyOneConfig, PublicationReceipt, PublicationRequest
from clearml_yolo.core.report_counts import TrainingCountIssue
from clearml_yolo.entrypoints.comparison_defaults import default_comparison
from clearml_yolo.entrypoints.report_defaults import stage_report_pair

Stage = Literal["train", "predict"]
ResultProducer = Literal["predict", "metrics", "compare"]
ArtifactReady = Callable[[str, Path], None]


class TaskHandle(Protocol):
    @property
    def id(self) -> str: ...


class Publisher(Protocol):
    @property
    def enabled(self) -> bool: ...

    def preflight(self) -> None: ...

    def publish(self, request: PublicationRequest) -> PublicationReceipt | None: ...


class DatasetStore(Protocol):
    def apply_dataset_policy(
        self, settings: dict[str, Any], data: Path | None = None
    ) -> tuple[dict[str, Any], dict[str, Any]]: ...

    def build_ground_truth(
        self,
        data_yaml: str | Path,
        output: str | Path,
        *,
        test_fraction: float = 0.5,
        seed: int = 0,
    ) -> Path: ...

    def cached_dataset(
        self,
        source: str | Path,
        cache_dir: str | Path | None = None,
        dataset_format: DatasetFormat = "ndjson",
        required_splits: tuple[str, ...] = ("train", "val"),
    ) -> AbstractContextManager[PreparedDataset]: ...

    def dataset_cache_root(self, cache_dir: str | Path | None) -> Path: ...


class GroundTruthRepository(Protocol):
    def resolve(self, reference: ClearMLDatasetRef) -> ResolvedGroundTruth: ...


class ModelRunner(Protocol):
    def bind_reference(self, weights: Path, reference: ModelRef) -> None: ...

    def execution_settings(self, settings: dict[str, Any], stage: Stage) -> dict[str, Any]: ...

    def predict_on_images(
        self,
        weights: str | Path,
        image_paths: Sequence[str],
        *,
        image_name: ImageNameMode = "name",
        manifest_dir: Path | None = None,
        **model_kwargs: Any,
    ) -> pd.DataFrame: ...

    def prediction_settings(
        self, ultralytics_predict: dict[str, Any], weights: str | Path | None = None
    ) -> dict[str, Any]: ...

    def reinfer_split(
        self,
        weights: str | Path,
        ground_truth: pd.DataFrame,
        split: str,
        output: Path,
        *,
        conf: float | None,
        iou: float,
        imgsz: int | list[int],
        batch: int,
        device: str | int | list[int] | None,
        image_name: str,
        native_project: Path,
        native_name: str,
        native_kwargs: dict[str, object] | None = None,
        reuse_existing: bool = True,
    ) -> tuple[pd.DataFrame, VocabularyReport]: ...

    def requested_settings(self, settings: dict[str, Any], stage: Stage) -> dict[str, Any]: ...

    def resolution_of(self, weights: str | Path, imgsz: int | list[int] | None) -> ScoredResolution: ...

    def stage_settings(self, settings: dict[str, Any], stage: Stage) -> dict[str, Any]: ...

    def trained_imgsz(self, weights: str | Path) -> int | list[int] | None: ...

    def write_native_yaml(self, path: Path, settings: dict[str, Any], stage: Stage) -> Path: ...

    def train(
        self,
        task: TaskHandle | None,
        architecture: str | Path,
        settings: dict[str, Any],
        prepared: PreparedDataset,
    ) -> TrainResult: ...


class ModelRepository(Protocol):
    def fetch_best_confidences(self, task_id: str) -> dict[str, float]: ...

    def latest_completed_task_id(
        self,
        project_name: str,
        task_name: str | None = None,
        tags: Sequence[str] | None = None,
        exclude_task_id: str | None = None,
    ) -> str | None: ...

    def read_checkpoint_identity(self, path: Path) -> ModelIdentity | None: ...

    def resolve_task_model(
        self, task_id: str, *, raw_metadata: CheckpointMetadata | None = None
    ) -> tuple[Path, dict[str, str]]: ...

    def resolve_weights_with_identity(self, weights: str | Path) -> tuple[str | Path, ModelIdentity | None]: ...


class EvaluationEngine(Protocol):
    def calibrate_thresholds(
        self,
        ground_truth: pd.DataFrame,
        predictions: pd.DataFrame,
        *,
        calibration_split: str,
        classes: list[str],
        iou_threshold: float,
        matching_strategy: str,
        confidence_optimization: str,
    ) -> dict[str, float]: ...

    def filter_invalid_prediction_boxes(self, predictions: pd.DataFrame) -> pd.DataFrame: ...

    def prepare_ground_truth(self, ground_truth: pd.DataFrame, *, deduplicate: bool) -> pd.DataFrame: ...

    def prepare_predictions(
        self,
        predictions: pd.DataFrame,
        *,
        preprocess_conf_threshold: float | None,
        preprocess_nms_containment_threshold: float | None,
        preprocess_nms_iou_threshold: float | None,
    ) -> pd.DataFrame: ...

    def compute_evaluation(
        self,
        ground_truth: pd.DataFrame,
        raw_predictions: pd.DataFrame,
        predictions: pd.DataFrame,
        *,
        split: str,
        classes: list[str],
        thresholds: Mapping[str, float | int],
        required_classes: list[str] | None,
        iou_threshold: float,
        matching_strategy: str,
        ap_method: str,
        skip_cohen_kappa: bool,
        methodology: Mapping[str, JsonValue] | None = None,
        source_ground_truth: pd.DataFrame | None = None,
        source_predictions: pd.DataFrame | None = None,
        model_identity: ModelIdentity | None = None,
    ) -> ComputedEvaluation: ...


@runtime_checkable
class FrameEvaluationEngine(Protocol):
    """Optional one-pass preparation and evidence projection for a recording engine."""

    def prepare_frames(
        self, ground_truth: pd.DataFrame, predictions: pd.DataFrame, config: EvaluationConfig
    ) -> EvaluationFrames: ...

    def compute_prepared_evaluation(
        self,
        ground_truth: pd.DataFrame,
        raw_predictions: pd.DataFrame,
        predictions: pd.DataFrame,
        *,
        exclusions: PreparationExclusions,
        split: str,
        classes: list[str],
        thresholds: Mapping[str, float | int],
        required_classes: list[str] | None,
        iou_threshold: float,
        matching_strategy: str,
        ap_method: str,
        skip_cohen_kappa: bool,
        methodology: Mapping[str, JsonValue] | None = None,
        source_ground_truth: pd.DataFrame | None = None,
        source_predictions: pd.DataFrame | None = None,
        model_identity: ModelIdentity | None = None,
    ) -> ComputedEvaluation: ...


@runtime_checkable
class PairedComparisonEngine(Protocol):
    """Optional evaluation capability; existing dependency bundles remain valid."""

    def compare_outcomes(
        self,
        baseline: SplitOutcome,
        candidate: SplitOutcome,
        *,
        thresholds_baseline: dict[str, float],
        thresholds_candidate: dict[str, float],
        images: Sequence[str],
        baseline_classes: set[str] | None = None,
        candidate_classes: set[str] | None = None,
        q: float = 0.05,
        iterations: int = 10_000,
        seed: int = 0,
        observe_class: Callable[[str | None], None] | None = None,
        diagnostic: Callable[[str], None] | None = None,
        summary: Callable[[str], None] | None = None,
    ) -> ComparisonTables: ...


class EvaluationWriter(Protocol):
    def render_evaluation(
        self,
        computed: ComputedEvaluation,
        *,
        output_dir: Path,
        suffix: str,
        dashboard_classes: set[str] | None = None,
        links: IdentityLinks | None = None,
    ) -> EvaluationArtifacts: ...

    def summarize_metrics(self, metrics: dict[str, DetectionMetrics]) -> tuple[pd.DataFrame, dict[str, float]]: ...


@runtime_checkable
class DashboardRenderer(Protocol):
    def render_dashboards(
        self, dashboards: PairedDashboards, dev_path: Path, business_path: Path, config_path: str | Path | None
    ) -> tuple[TrainingCountIssue, ...]: ...


@runtime_checkable
class ReportPairStager(Protocol):
    def stage_reports(
        self, dev: Path, business: Path, inputs: Sequence[Path]
    ) -> AbstractContextManager[tuple[Path, Path]]: ...


class ReportRenderer(Protocol):
    def annotate_population_counts(
        self,
        path: Path,
        populations: Mapping[str, tuple[ModelIdentity | None, dict[str, dict[str, int]] | None]],
    ) -> None: ...

    def write_candidate_workbook(self, path: Path, per_class: pd.DataFrame, summary: dict[str, float]) -> None: ...

    def annotate_workbook(
        self,
        path: str | Path,
        identities: Mapping[str, ModelIdentity],
        *,
        links: Mapping[str, IdentityLinks] | None = None,
    ) -> None: ...

    def read_dashboard(self, path: str | Path, **kwargs: Any) -> pd.DataFrame: ...

    def workbook_identities(self, path: str | Path) -> dict[str, ModelIdentity]: ...

    def write_comparison_workbook(
        self, rows: pd.DataFrame, excluded: pd.DataFrame, methodology: dict[str, object], path: Path
    ) -> dict[str, Path]: ...

    def build_reports(
        self,
        candidate: Path,
        baseline: Path,
        dev_path: Path,
        business_path: Path,
        config_path: str | Path | None,
    ) -> tuple[TrainingCountIssue, ...]: ...

    def write_evaluation_workbook(
        self,
        path: Path,
        evaluated: EvaluatedSplit,
        *,
        methodology: dict[str, Any],
        links: IdentityLinks | None = None,
    ) -> dict[str, Path]: ...


class RunStorage(Protocol):  # noqa: PLR0904 - cohesive filesystem capability boundary
    def model_weights_path(self, value: str | Path) -> str | Path: ...

    def point_latest_at(self, root: Path, run_dir: Path) -> None: ...

    def resolve_run_dir(self, root: Path, run_id: str, explicit: Path | None) -> Path: ...

    def runs_root(self) -> Path: ...

    def safe_path_component(self, value: str) -> str: ...

    def task_run_dir(self, root: Path, project_name: str, task_name: str, task_id: str) -> Path: ...

    def write_path(self, value: str | Path) -> Path: ...

    def mkdir(self, path: Path, *, parents: bool = False, exist_ok: bool = False) -> None: ...

    def is_file(self, path: Path) -> bool: ...

    def is_dir(self, path: Path) -> bool: ...

    def read_text(self, path: Path, *, encoding: str = "utf-8") -> str: ...

    def write_text(self, path: Path, content: str, *, encoding: str = "utf-8") -> None: ...

    def atomic_write_text(self, path: Path, content: str, *, encoding: str = "utf-8") -> None: ...

    def read_csv(
        self,
        path: str | Path,
        *,
        dtype: dict[str, type[str]] | None = None,
        float_precision: Literal["round_trip"] | None = None,
    ) -> pd.DataFrame: ...

    def read_detection_csv(self, path: str | Path) -> pd.DataFrame: ...

    def read_ground_truth(self, path: str | Path) -> GroundTruthRead: ...

    def write_csv(
        self,
        frame: pd.DataFrame,
        path: str | Path,
        *,
        index: bool = False,
        float_format: str | None = None,
    ) -> None: ...

    def archive_native_outputs(self, save_dir: Path, destination: Path, *, role: str, split: str) -> Path: ...

    def stat(self, path: Path) -> stat_result: ...

    def resolve(self, path: Path) -> Path: ...

    def absolute(self, path: Path) -> Path: ...


class ExecutionResources(Protocol):
    def trace_operation(
        self, name: str, *, context: Mapping[str, object] | None = None
    ) -> AbstractContextManager[None]: ...

    def log(self, level: str, message: str, *args: object) -> None: ...

    def progress_callback(
        self, description: str, total: int, unit: str = "it"
    ) -> AbstractContextManager[Callable[[str | None], None]]: ...

    def log_exception(
        self,
        message: str,
        error: BaseException,
        *,
        level: str = "WARNING",
        context: Mapping[str, object] | None = None,
        include_message: bool = True,
    ) -> None: ...

    def track[Item](
        self, items: Iterable[Item], description: str, total: int | None = None, unit: str = "it"
    ) -> Iterator[Item]: ...

    def training_finished(self) -> None: ...


# One invocation owns this tracking lifecycle; preserve the published port as a whole.
class TrackingSession(Protocol):  # noqa: PLR0904
    def population_counts(self, identity: ModelIdentity | None) -> dict[str, dict[str, int]] | None: ...

    def training_counts(self, identity: ModelIdentity | None) -> dict[str, int] | None: ...

    def preserve_training_success(self, task: TaskHandle | None, checkpoint: Path, outcome_path: Path) -> None: ...

    def record_pipeline_outcome(self, task: TaskHandle | None, outcome: PipelineOutcome) -> None: ...

    def publish_training_parameters(self, task: TaskHandle | None, values: Mapping[str, Any]) -> None: ...

    def declare_result_producers(
        self, task: TaskHandle | None, producers: Sequence[ResultProducer], *, output_dir: Path
    ) -> None: ...

    def complete_result_producer(self, task: TaskHandle | None, producer: ResultProducer) -> None: ...

    def associate_calibration_thresholds(
        self,
        task: TaskHandle | None,
        thresholds: Mapping[str, float],
        *,
        prediction_checkpoint_sha256: str | None,
        split: str = "val",
    ) -> None: ...

    def connect_config_file(
        self, task: TaskHandle | None, name: str, path: Path, *, allow_remote_override: bool = True
    ) -> Path: ...

    def expect_artifacts(self, task: TaskHandle | None, names: list[str]) -> None: ...

    def file_digest(self, path: Path) -> str: ...

    def init_task(self, config: ClearMLConfig, stage: str) -> TaskHandle | None: ...

    def prediction_checkpoint_hash(self, predictions: Path) -> str | None: ...

    def prediction_image_name(self, predictions: Path) -> ImageNameMode | None: ...

    def prediction_model_identity(self, predictions: Path) -> ModelIdentity | None: ...

    def publish_evaluation(
        self,
        task: TaskHandle | None,
        evaluated: EvaluatedSplit,
        ground_truth: Path,
        predictions: Path,
        *,
        output_dir: Path,
        model_id: str | None = None,
        role: str = "prediction",
    ) -> None: ...

    def publish_table(self, task: TaskHandle | None, name: str, path: Path) -> None: ...

    def record_run_configuration(self, task: TaskHandle | None, values: dict[str, Any]) -> dict[str, Any]: ...

    def register_ground_truth(self, task: TaskHandle | None, ground_truth: Path, *, output_dir: Path) -> None: ...

    def register_predictions(
        self,
        task: TaskHandle | None,
        ground_truth: Path,
        predictions: Path,
        *,
        output_dir: Path,
        model_id: str | None = None,
        role: str = "prediction",
        splits: list[str] | None = None,
        prediction_image_name: ImageNameMode = "name",
        model_identity: ModelIdentity | None = None,
    ) -> None: ...

    def report_comparison(
        self,
        task: TaskHandle | None,
        split: str,
        rows: pd.DataFrame,
        methodology: Mapping[str, object],
    ) -> None: ...

    def report_scalars(self, task: TaskHandle | None, title: str, values: Mapping[str, float]) -> None: ...

    def report_table(
        self,
        task: TaskHandle | None,
        title: str,
        series: str,
        frame: pd.DataFrame,
        *,
        identities: Mapping[str, ModelIdentity] | None = None,
    ) -> None: ...

    def task_identity(self, task: TaskHandle | None) -> tuple[str, str, str]: ...

    def identity_links(self, task: TaskHandle | None, identity: ModelIdentity) -> IdentityLinks:
        """Build exact web links for a source identity; empty without a live task, never raising."""
        ...

    def upload_artifact(self, task: TaskHandle | None, name: str, artifact_object: Path) -> None: ...

    def write_prediction_provenance(
        self,
        predictions: Path,
        checkpoint: Path,
        model_identity: ModelIdentity | None = None,
        *,
        prediction_image_name: ImageNameMode = "name",
    ) -> str | None: ...

    def has_owned_native_model(self, task: TaskHandle | None) -> bool: ...


class DetectorExporter(Protocol):
    def execute(
        self,
        request: ExportRequest,
        destination: Path,
        *,
        artifact_ready: ArtifactReady | None = None,
    ) -> ExportResult: ...


@dataclass(frozen=True)
class WorkflowDependencies:
    dataset: DatasetStore
    model: ModelRunner
    repository: ModelRepository
    evaluation: EvaluationEngine
    evaluation_writer: EvaluationWriter
    renderer: ReportRenderer
    storage: RunStorage
    resources: ExecutionResources
    tracking: TrackingSession
    publisher_factory: Callable[[FiftyOneConfig | None], Publisher]
    disabled_publisher: Publisher
    exporter: DetectorExporter | None = None
    ground_truth_repository: GroundTruthRepository | None = None
    validate_published_csv: Callable[[Path], None] | None = None
    capture_dashboards: Callable[[PairedDashboards], None] | None = field(default=None, kw_only=True)
    default_comparison: PairedComparisonEngine = field(default_factory=default_comparison, kw_only=True)

    def stage_reports(
        self, dev: Path, business: Path, inputs: Sequence[Path]
    ) -> AbstractContextManager[tuple[Path, Path]]:
        """Use an injected renderer transaction or the default for historical renderers."""
        if isinstance(self.renderer, ReportPairStager):
            return self.renderer.stage_reports(dev, business, inputs)
        return stage_report_pair(dev, business, inputs)
