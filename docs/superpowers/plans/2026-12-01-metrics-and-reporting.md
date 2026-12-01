# Move reusable CY evaluation and reporting code upstream

## Scope and baseline

CY selects the checkpoints, supplies each model's vocabulary, freezes its validation thresholds, chooses the shared image scope and resolves identity and output paths. Digital-metrics owns source-row lineage, the scientific comparison protocol and its public dashboard and plotting API. Report-generator owns count interpretation, workbook layout, displayed wording and workbook recovery.

A standalone caller can pass digital-metrics' comparison tables and methodology directly to report-generator. The two packages remain independently installable. The same handoff serves CY's installed commands.

| Repository | Baseline inspected on 2026-12-01 | Existing public capabilities to reuse |
| --- | --- | --- |
| clearml-yolo | Fetched `origin/master` at `20c1a22` | Evaluation and writer ports, CLI, persisted formats and historical Python entry points |
| digital-metrics | CY pins `v0.7.0` at `6e801be`. Upstream `origin/main` is `b0659f0` | `evaluate_fixed`, `compare_paired`, PR observations, `summarize_metrics` and `render_evaluation` |
| report-generator | CY pins `v0.3.0` at `4fd5862`. Upstream `origin/main` is `8f50ef9` and declares 0.3.1 | `report_generator.v2` metrics tables and builders, comparison workbook writer, metadata verification and original-byte recovery |

Use the CY pins for characterization and the respective fetched default branches for producer changes. Include intervening report-generator rendering changes in the upgrade comparison. Future implementation issues should reference the plan and their actual producer dependencies.

## Delivery order

### 1. Capture the consumer contracts and use the pinned APIs first

- [ ] In CY, capture one small synthetic evaluation through the actual metrics, compare and report paths. Include an empty image, duplicate source occurrences, tied scores, a model-only class, an unknown training population and a literal class label such as `001`. Record the model-specific thresholds, source-row relationships, AP/PR, comparison values and table schemas. Use both the file-replay path and in-memory pipeline. Capture a candidate-only run separately.
- [ ] In `adapters/evaluation/scoring.py`, use the status frames already returned by `evaluate_fixed` once tests establish CY row order, index types and class-count parity. Use its pre/post-threshold matches and PR observations directly. Locate callers of `score_split` and the PR helper before retiring duplicate paths. Preserve public import paths used by callers.
- [ ] Characterize the current protocol in `adapters/evaluation/comparison.py` and `core/comparison/tables.py` before moving it. Capture the full display union, each exclusion reason, eligible pooled population, adjusted per-class p-values and raw pooled p-values. Include an empty eligible class list. With the pinned `compare_paired`, passing `[]` yields unavailable pooled tests, while passing `None` pools all observations.
- [ ] Record progress and diagnostics through direct, injected and workflow calls with the same seed. The public observer sees each display class before its work, including excluded classes, then receives `None` before pooling. Use these observations to verify the new high-level API and CY compatibility entry points.

Start with `tests/test_comparison_assemble.py`, `test_shared_comparison.py`, `test_comparison_observability.py`, `test_comparison_significance.py`, `test_evaluation_payload.py` and `test_result_export.py`. This step can ship on the current pins.

### 2. Move reusable detection evidence into digital-metrics

Add a public comparison function alongside `compare_paired`. It accepts two scored outcomes, both model vocabularies, their threshold mappings and a shared image scope. Its default protocol matches the characterized `cy-compare` behavior. It selects eligible classes, assigns exclusion reasons, computes per-class and pooled results, applies one Benjamini–Hochberg correction across the split's class-level precision and recall hypotheses, and assigns verdicts. The pooled result uses the same eligible population and its raw p-values. Reuse `compare_paired` for the underlying statistics and preserve its existing public interface.

Return documented per-class and pooled rows, exclusions and methodology. Digital-metrics defines the scientific fields and stable machine-readable verdict and exclusion codes. Report-generator maps those codes to the workbook's wording. Document the column names, types, ordering, pooled marker, unavailable values and methodology fields in the producer contract so the workbook writer can accept these outputs directly.

The high-level function owns display order and emits optional progress events around its work. CY calls it once per split with the existing progress and diagnostic callbacks. Preserve the historical `assemble` and `significance` imports, injected statistics callers and their result shapes through compatibility adapters.

| CY source | Producer work and consumer boundary |
| --- | --- |
| `adapters/evaluation/scoring.py`, `core/evaluation/policy.py` | Expose frame-based preparation and native calibration over caller-supplied image scope and vocabulary. Reuse the library preprocessor, duplicate matching and calibration algorithms. Return filtered copies, kept source identifiers and reason counts. CY chooses the validation split, enforces basename/provenance and required-threshold rules, and logs the diagnostics. |
| `core/evaluation/result_rows.py`, `adapters/evaluation/scoring.py`, `core/evaluation/payload.py` | Add a pure evidence projection from the original rows, prepared rows, thresholds and fixed result. Preserve supplied row IDs or assign occurrence IDs before filtering. Keep each false positive, missed object and filtered prediction traceable through preparation and matching, including duplicate boxes with identical coordinates. CY serializes the returned lineage into its existing CSV columns and version-1 JSON envelope and attaches model identity. |
| `adapters/fiftyone/evaluation.py`, `adapters/fiftyone/panel.py`, `adapters/clearml/report.py` | Extract reusable count aggregation, class/micro/macro/weighted rates and scientific summaries where callers currently derive them from matches or comparison rows. CY supplies the selected population, maps results to SDK return types, and owns view selection, plugin classes, plots delivered through SDKs and task lifecycle. Read persisted runs through their original Python class paths. |
| `adapters/reporting/evaluation.py` | Extend the existing digital-metrics renderer to accept optional display labels for plot axes. Draw and save once. CY supplies alias mappings, captions, paths and checkpoint evidence. Preserve the existing standalone dashboard, DTRK, confusion matrix, confidence plots and renderer defaults. |
| `adapters/clearml/report.py` and `adapters/fiftyone/panel.py` | Move reusable confusion-matrix normalization and PR trace construction to digital-metrics. Return counts, denominators, normalized values and ordered curve samples for the supplied population. Test zero denominators and missing AP. CY adds redacted labels, comparison roles, SDK layout and delivery. |

Keep fixed-threshold predictions distinct from geometry-valid pre-NMS AP predictions. Fit once on `val`, then score `val` itself and the requested concrete splits. Test rejection of val/test image overlap and characterize named non-test splits separately. The existing upstream calibrator's disjoint-evaluation-scope check would reject evaluation of the calibration split itself if applied indiscriminately.

Verify all malformed-coordinate reasons, strict failures for invalid labels or confidence, original input bytes, AP50/curve agreement, row lineage after reindexing and background false positives. For a class with zero predictions, capture precision on each surface and reproduce its observed zero or NA in the first migration. A scientific correction requires separate review under issue #201. Characterize the compare backend contract tracked in #165 separately.

Exercise digital-metrics' `tests/test_shared_extraction.py`, `test_shared_legacy_characterization.py` and `test_dashboard.py`. Retain CY checks in `test_evaluation_report_payload.py`, `test_fiftyone_evaluation_results.py`, `test_clearml_report.py` and `test_metrics.py` for serialized records, callbacks and SDK translation.

### 3. Move reusable workbook production into report-generator

This work can proceed alongside step 2 using the fixture from step 1 and the agreed scientific fields. Exercise two reporting paths.

- The statistical comparison writer takes the comparison rows, exclusions and methodology returned by digital-metrics. Report-generator translates codes into existing workbook and sidecar wording, preserves the historical writer inputs and renders the pooled row. A standalone caller passes the tables directly.
- The developer and business report builders take candidate and baseline metrics tables, checkpoint counts and display settings. Report-generator applies the training-count rules and returns both workbooks, including the unknown-count and issue sheets when applicable. CY resolves the counts and supplies identity text, links and destinations.

| CY source | Addition to the structured reporting API |
| --- | --- |
| `core/report_counts.py`, `adapters/reporting/count_issues.py`, `population_counts.py`, `reports.py` in the same adapter | Accept two `MetricsTable` inputs and optional role-labelled population evidence. Parse exact nonnegative integer counts, partition unknowns, apply the configured training minimum, and write the developer/business pair with issue records returned to CY. Provide the same count annotation for individual dashboards. CY resolves checkpoint-owned counts and supplies the role, model name and identity fields. |
| `adapters/reporting/evaluation_workbook.py` | Accept computed summary, per-class and confusion tables, plus an ordered set of sidecar tables and explicit paths. Write the evaluation and candidate-only layouts. Keep match CSVs at 17 significant digits and methodology values JSON-encoded. CY chooses artifact names, validates expected diagnostics and publishes the returned files. |
| `adapters/reporting/workbook_identity.py`, `comparison_workbook.py`, `metrics_reader.py` in the same adapter | Extend the existing v2 metadata and original-workbook functions with literal display-label replacement and layered envelope recovery. Use the existing comparison writer and lexical metrics reader. Report-generator verifies each envelope and recovers the original bytes with a caller-supplied metadata schema. CY validates the meaning of its model and ClearML identity fields and supplies alias mappings, footer text, links and destinations. Retain the CY reader constructor. |

Complete all worksheet edits before fingerprinting. Accept both structured tables and historical files. Compare sheets, values, styles, cell types, links and print layout. Verify exact original bytes on deannotation and rejection after edits. Include missing counts versus observed zero, malformed counts, a model-only class, labels resembling numbers or formulas, collision-safe aliases, configuration overrides, and both annotated and older unannotated dashboards. Preserve input and output alias protections and make failures safe to retry.

Use report-generator's `tests/test_v2.py`, `test_v2_comparison.py`, `test_v2_workbook.py` and `test_business_golden.py`. Exercise CY's `tests/test_population_count_workbooks.py`, `test_report_count_issues.py`, `test_report_business_layout.py`, `test_workbook_identity.py` and `test_report.py` against the proposed release.

### 4. Release the libraries and verify the first CY migration

1. Implement additive APIs in separate producer PRs. Verify legacy callers and the standalone library on its supported Python floor. Rehearse CY against the built candidates in an isolated installation, including installed entry points and worker imports. Record fixture, candidate wheel and source revisions.
2. After human merge and an upstream release tag, open a CY adoption PR for that producer. Update only its direct Git requirement and resolved lock commit together on explicit upgrade authorization. Keep CY core records and `WorkflowDependencies` ports independent of library classes. Route every real entry point through the new adapter before removing duplicate code.
3. Exercise `cy-metrics`, `cy-val`, `cy-compare`, `cy-report` and both fresh and replayed `cy` paths. Include missing automatic baseline, historical manifests and workbooks, and publication failures. Update `DOCS.md`, `DECISIONS.md` and the affected Russian manual in the adoption PR that changes ownership or user-visible behavior.
4. Run CY's focused product tests, `check`, `architecture`, `coverage`, `paired-check`, branch-wide mutation from the merge base and `verify` on the committed tip as applicable under AGENTS.md. Record independent review, SHAs, environment and actual live/native coverage per PR. A mismatch in scientific values, replay, or workbook integrity blocks that adoption. An independently merged producer addition can remain available while CY continues on its previously verified pin.

**Acceptance requires a shared-fixture replay.** Record the fixture revision and run two clean installations against the same released library tags. In the first, install the two standalone libraries and pass the scientific tables directly to the workbook writer. In the second, run installed CY on the same inputs, including the file-replay and in-memory reporting paths. Give both runs identical thresholds or calibration inputs, counts, identities, display settings and seed.

Compare both runs with the characterized baseline from step 1. Check row IDs and match relationships, thresholds, AP/PR, per-class and pooled statistics, exclusions and verdicts. Compare workbook sheets, cells, types, styles, links and layout, including the developer and business count sheets. For an annotated historical input, require recovery of the exact original bytes and rejection of an edited workbook. Record library tags, CY wheel revision, fixture digest and results in the adoption PR. Acceptance of the first migration requires both runs to pass.

### 5. Follow-up release for training and export

The training and export adapters are additional scientific consumers. In `adapters/export/quality.py`, `core/export_quality.py` and `adapters/torchvision/evaluation.py`, isolate the reusable COCO bbox evaluation and class-aware one-to-one detection agreement. Give digital-metrics an optional pycocotools entry point for neutral images, annotations, categories and detections, and a pure array entry point for agreement. Keep the base library usable without Torch or pycocotools.

Preserve each caller's category offsets, image population, missing-category behavior and maximum detections. Return raw COCO statistics or explicit availability. Exercise a negative COCO sentinel through both callers. Export maps it to zero and rejects an aliased evaluator. Torchvision rejects undefined aggregate metrics for checkpoint selection. Check empty predictions, tied same-class boxes in different orders, unmatched detections and exact evaluator identity against the previous path. CY owns model inference, rank gathering, best-checkpoint selection, export precision/tolerances, approval of the artifact and recording evaluator provenance. Verify export and training parity independently before switching either caller. Cover `tests/test_export_quality.py`, `test_export_workflow.py` and the applicable CPU distributed validation tests. Deliver this work in a separate release after acceptance of the metrics, comparison and report migration. Record its own export and training parity results.
