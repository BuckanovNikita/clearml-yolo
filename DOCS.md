# clearml-yolo reference

## Architecture and data flow

- Dependencies point inward. Import contracts classify every package and enumerate cross-adapter exceptions. Every SDK import must have an owner.
- Adapters use application ports and contracts. Keep use-case orchestration outside adapters and SDK imports within their owners.
- Use cases compose inward: `pipeline` above `val` and `report`, above `metrics`, above single-stage commands, above `publication`. Command entrypoints are independent. Evaluation never imports reporting or tracking; FiftyOne publication never imports tracking or model execution.
- Core performs no I/O. Application effects use typed ports in `WorkflowDependencies`.
- `entrypoints.composition` builds one dependency bundle per invocation; use cases never construct or look up adapters. Importing a package has no runtime effect; the `clearml_yolo` root imports nothing. Hydra, hydra-zen, OmegaConf belong to `entrypoints.hydra`.
- Heavy SDK imports are plain function-local imports; computed imports only for DEIM namespace loading (`src/ruff.toml` bans `importlib.import_module` and `builtins.__import__`; bare `__import__` needs review).
- Pinned `digital-metrics` algorithms (matching, AP, confidence ordering) run only in evaluation adapters; results are copied into core records. Only reporting writes workbooks and plots.
- `cy` flow: train, predict, metrics (val calibration + evaluation), compare on `test` vs baseline, report, optional FiftyOne publication. `skip_<stage>=true` disables a stage. With `skip_train=true skip_compare=true` the report reads the `comparison/` already in the run directory; when `comparison_manifest.json` is absent there, the report stage is recorded as skipped with reason `No comparison exists in the run directory; set skip_report=true to disable the report stage`, not failed.

## Static analysis

- Review changed diagnostics and exclusion reasons when upgrading Ruff.
- A package-wide mypy missing-import exemption also masks missing submodules.
- Vulture's 80% gate and 60% advisory audit do not establish reachability for framework members.
- import-linter checks layers including function-local and type-only imports; standalone pytest module names are listed by hand.

## Commands and configuration

- Hydra uses `pipeline` for `cy` and the stage name for standalone commands (including `ground_truth`). Utilities and queue administration run outside the experiment task lifecycle.
- `cy-init-config DIR [--command NAME] [--model PRESET] [--force]` writes an editable tree (an unknown `--model` fails before Hydra and lists every valid preset); run it with `<command> --config-dir DIR --config-name <command>` (Python `dump_config_tree(directory, *, command="cy", model=None, overwrite=False)`).
- Command help lists only selectable groups from the packaged defaults. Internal schema and transform override groups stay hidden.
- Composition: packaged defaults, then `--config-dir`, then CLI overrides; `hydra.job.chdir=false`; logs `CY_HOME/outputs/<date>/<time>-<host>-<pid>`, sweeps `CY_HOME/multirun/...`; all routes are containment-checked before the first job.
- Required `???` inputs: `ground_truth` (cy, train, predict, val, metrics, compare), `predictions` (metrics), `comparison_dir` (report), `data_yaml` (ground-truth). Unknown top-level keys fail `Unsupported wrapper settings: [...]`.
- Rejected everywhere (CLI, saved YAML, defaults lists, replay): `queue.*`, `autogpu.*`, `auto_gpu.*`, `hydra/launcher=cy_queue`, `clearml.enabled`. Sweeps need `-m`/`hydra.mode=MULTIRUN` and run sequentially (BasicLauncher); each MULTIRUN adds tag `multirun-YYYYMMDD-HHMMSS-<six-word-phrase>` (UTC).
- Before task creation and again on Agent replay, validate wrapper keys, write containment and settings that can be decided from the composed job. File contents and native runtime checks run later. Validation includes skipped stages. Bind missing optional arguments to their Python defaults and validate the selected backend's projected settings.
- Direct invocation accepts truthy integer skip flags, Hydra reserved record keys, supported targets resolved by Hydra and omitted inactive groups. Explicit `run_dir` wins even over a numeric `run_id`. Reject missing required arguments, unsupported validated record targets and explicit `fiftyone=null`. Standalone commands let Hydra instantiate `clearml`.
- Direct pipeline routing requires an explicit run directory for native output overrides whose destination depends on the task ID. Fixed stage names and projected prediction-only options follow native routing. Keep the one-argument `validate_pipeline_configuration(config)` contract for queue admission: validate the complete canonical records with strict types and reject reserved Hydra record keys. Direct calls use `direct=True`.
- `splits` default `[train, val, test]`. With `skip_train=true`, `weights` defaults to `detect/train/weights/best.pt` in the run dir; `weights` without `skip_train=true` fails.
- Run routing: pipeline task `clearml.task_name`, standalone `<task_name>/<stage>`; outputs `CY_HOME/runs/<project>/<task>-<task-id>/` (percent-encoded); `run_dir` beats `run_id` (`CY_HOME/runs/<run_id>`); run dirs are reused, never cleared; `runs/latest` symlink (non-symlink moved to `latest-displaced-<host>-<pid>`).
- Each experiment command warns once, never fails, when `git rev-parse --is-inside-work-tree` (no inherited `GIT_*`, 5 s timeout) is not `true`.

## Datasets and ground truth

- Ground truth CSV columns: `image_name`, `image_path`, `instance_label`, `bbox_x_tl`, `bbox_y_tl`, `bbox_x_br`, `bbox_y_br`, `split` (train/val/test); absolute pixel corners; `image_path` relative to the CSV dir; identity columns literal text; background rows have empty label and coordinates. Published input validation rejects the reserved literal `background` before any experiment stage.
- `ground_truth` is a path or a ClearML dataset selector (`{dataset_id}` or `{project_name, name[, version]}`) whose finalized dataset holds root `dataset.csv` alone or together with `dataset.yaml` and `tasks.yaml`, optionally also `sources.tar.gz`. Bundles require the explicit integer `schema_version: 1`; all original CSV inputs pass v1 row validation before command-specific processing; unversioned resolves to latest; recorded under `run.ground_truth_source`; local paths warn.
- Training drops invalid boxes (`Invalid bounding boxes dropped: N`), forces native `task`, `classes`, `data`, `single_cls`, `fraction`, `cls_remap`, `split` (recorded as `training_data_overrides`); YOLO uses `dataset_format=ndjson` (default) or `flat`, DEIMv2, RF-DETR, Faster R-CNN and FCOS accept an omitted format or explicit `coco` and record `coco`; images below 10x10 fail.
- Prepared datasets: `dataset_cache_dir` (default `CY_HOME/.cache/clearml-yolo/datasets`), keyed by CSV bytes, ordered resolved image refs, format and preparation version; locks in `.locks/`; never deletes entries; a hit whose `preparation.json` class names contain `background` fails (no preparation-version bump): with the fresh-read error when the CSV holds the label, otherwise with `Dataset cache entry records the reserved class label 'background': <entry>`; changed image bytes at unchanged paths are not detected. Every prepared `data.yaml` (all formats) writes each `names` value double-quoted, so YAML 1.1 (PyYAML) and YAML 1.2 readers (Ultralytics 8.4.218 parses `data.yaml` with its own reader) both read names such as `1e3` as strings; this layout is preparation version 3, so entries prepared by an earlier version are rebuilt in a new entry.
- `cy-ground-truth data_yaml=...` converts YOLO labels (5 fields, values in `[-0.01, 1.01]`); without `test` images, `test_fraction` (default 0.5, `[0,1)`) of `val` by name with `seed` (default 0) become `test`. CY rejects the exact class name `background` in the vocabulary returned by Ultralytics' `check_det_dataset`, even if no annotation uses it. This check precedes image collection and any write to the output CSV. For all other vocabularies, CY re-reads the file's `names` and `nc` as Ultralytics 8.4.184 `YAML.load` does (PyYAML YAML 1.1 with libyaml `CSafeLoader` when available, one retry without non-printable characters, top-level `'None'` values read as null), derives the class names as 8.4.184 `check_det_dataset` does (`nc` coerced through `float` to an integer; without `names` the classes are `class_0` to `class_<nc-1>`) and applies `check_class_names` and, when they differ (Ultralytics 8.4.218 reads unquoted `yes`, `off` or `1e3` as `'yes'`, `'off'`, `'1000.0'` instead of `'True'`, `'False'`, `'1e3'`), fails after the task is created with `Ultralytics reads class names in <file> unlike YAML 1.1: <index> '<installed>' (YAML 1.1: '<1.1>'), ...; write these names in quotes so every Ultralytics version reads the same text`; the CSV is not written. Without `names`, or with `names` null or `None`, the class count is compared first: when the installed reader reads another number of classes (Ultralytics 8.4.218 reads `nc: 010` as 10, YAML 1.1 as octal 8) it fails with `Ultralytics reads <installed count> classes in <file> where YAML 1.1 reads 'nc' as <1.1 count>; write 'nc' as a decimal integer without leading zeros so every Ultralytics version reads the same class count`. A file this reader cannot parse fails with `<file> is not YAML 1.1, so CY cannot confirm that its class names read the same under every Ultralytics version`; a file it reads as no mapping, with `names` neither a list nor a mapping, with neither `names` nor `nc`, with an `nc` that is not an integer, with a `names` length unequal to `nc`, or with `names` that `check_class_names` rejects fails with `YAML 1.1 reads no usable class names in <file> (<reason>), so CY cannot confirm that its class names read the same under every Ultralytics version`. Ultralytics 8.4.184 itself rejects every file these two refuse, so with it installed the comparison never refuses a file it accepts.

## Training

- YOLO defaults `model=yolo11n.pt`, `imgsz=960`, `compile=true`, `nms=true`, `iou=0.7` (pinned: Ultralytics 8.4.218 ships `iou` null and resolves predict/export 0.5, val 0.7). Ultralytics `default.yaml` keys are classified explicitly (`SHARED_KEYS`/`TRAIN_KEYS`/`PREDICT_KEYS`/`INACTIVE_KEYS` in `adapters/yolo/config.py`); an unclassified key fails `cy`, `cy-train`, `cy-predict`, `cy-val`, `cy-metrics`, `cy-compare`, `cy-report`, `cy-ground-truth`, `cy-export` and `cy-init-config` at configuration registration (`cy-init-config` for every `--command` and model, after argument parsing, so `--help` and argument errors still report normally; it ends with a `ValueError: Unclassified Ultralytics parameters: [...]` traceback, exit 1) and `cy-batch-estimate` with an Ultralytics model when it builds the measurement profiles (after GPU discovery, before any trial; `cy-batch-estimate: error: Unclassified Ultralytics parameters: [...]`, exit 2). Inactive keys, including image tiling `tile`/`tile_overlap` (present in 8.4.218; upstream tiles training/validation datasets and prediction; native default `tile=false`, no tiling), are accepted and dropped from both stages. Native `model.train` defaults: `epochs=100`, `batch=4` (global, divisible by GPU count; `null` reads the batch table), `workers=4`, `lr=0.0001`, `weight_decay=0.0001`, `seed=0`, `pretrained=true`, `amp=true`, `use_ema=true`, `grad_accum_steps=1` (DEIMv2 only 1); unknown keys rejected.
- `model.train.device`: `null`, `cpu`, `cuda`, `cuda:N`, index, list or comma string (logical inside `CUDA_VISIBLE_DEVICES`). 2+ devices start one supervised process per GPU (DEIMv2 NCCL DDP, RF-DETR Lightning DDP, Faster R-CNN/FCOS distributed sampling); NCCL init timeout 120 s, supervision deadline 30 days. Prediction is single-device.
- Best checkpoints: YOLO `weights/best.pt`; DEIMv2 `best_stg2.pth` else `best_stg1.pth`; RF-DETR `checkpoint_best_total.pth`; Faster R-CNN/FCOS `best.pth` by `val/map50_95`. Missing best checkpoint fails.
- Never retries with a smaller batch, no automatic precision/compiler fallback, never substitutes non-finite values (`Native scalar must be finite:`, `Torchvision training produced a nonfinite loss: ...`), never resumes (optimizer/scheduler state never restored).
- In `cy`, once a non-empty checkpoint exists, later stage/publication failures go to `pipeline_outcome.json`/`.txt` and the task completes with `completed_with_warnings: ...`. Standalone commands, pre-training failures, interruptions and `skip_train=true` stay strict.

## Detector families

- Presets (group `model`): `ultralytics` (default, imgsz 960); `deimv2/{s,m,l,x}` (640); `rfdetr/{nano,small,medium,large}` (384/512/576/704); `fasterrcnn/` and `fcos/` `{resnet50_fpn,resnet101_fpn,convnext_tiny,swin_tiny,dinov2_small,dinov3_small}` (800).
- A model recipe contains its identity and its family’s training and prediction controls across commands. YOLO uses `ultralytics` and `ultralytics_predict` with prediction interpolations from `ultralytics`. Native detectors use `model.train` and `model.predict`. Validate supplied paths before transforms and stage projection. Inactive groups, misplaced keys and unused upstream keys fail even at their defaults, including empty mappings and nulls. Generated YOLO examples show inactive upstream settings in comments. Only DEIMv2 accepts `model.source_dir`.
- Geometry: RF-DETR square, divisible by 32; DEIMv2 >=128, divisible by 32, square for training; Faster R-CNN/FCOS accept `[height,width]`, round up to multiples of 32 keeping aspect, pad right/bottom. MPS unsupported.
- Faster R-CNN/FCOS train with AdamW, gradient accumulation, EMA. Non-YOLO checkpoints embed a descriptor (backend, preset, classes, preprocessing, versions, source revision). Carry both sidecars with the weights. A reader can recover the embedded descriptor alone, checks a supplied companion and may require an explicit label when training identity is unavailable.
- Init: `pretrained=true` without weights prepares the backbone (RF-DETR: full detector); explicit `weights`/`backbone_weights` win even with `pretrained=false`; both null and `pretrained=false` is random init; RF-DETR rejects `backbone_weights`; Faster R-CNN/FCOS load full weights strictly.
- `model.predict` (non-YOLO): `device null`, `batch 1`, `imgsz null` (checkpoint size), `conf 0.001`, `iou 0.7`, `max_det 300`, `half false`; Only Faster R-CNN and FCOS expose `iou` and `half`. DEIMv2 and RF-DETR reject both keys even at their internal defaults.

## Augmentation

- `transforms=default` keeps native augmentation. `transforms=albumentations transforms.pipeline_file=FILE` applies an `A.save` JSON (root Compose; `bbox_params` only on root, default `pascal_voc` with `class_labels`) to training only, disables optional native augmentation and keeps final resize/tensor/normalization; overrides in `model.train.augmentation`.
- Rejected: `Normalize`, `ToFloat`, `FromFloat`, `ToTensorV2`, `ToTensor3D`, `Lambda`, `additional_targets`, `keypoint_params`, non-box spatial transforms, non-RGB outputs, unknown classes/args; `A.Mosaic` only once as first root transform (donors from the current training population).
- The validated pipeline is frozen as `transforms.snapshot` with a SHA-256 of canonical JSON; DDP ranks and replay use the snapshot; editing the file does not change it.

## Prediction and validation

- YOLO predict defaults `conf=0.001`, `batch=1`, `rect=true`, `save=false`, `verbose=false`, `device=[-1]`; `batch=-1` rejected. Requested/effective settings in `ultralytics_predict_requested.yaml`/`ultralytics_predict.yaml`.
- `weights`: local file, 32-char ClearML task ID (best model) or a ClearML registry URI containing the model ID (SHA-256 must match). Without provenance a `model_label` is required. A path-like selector (absolute, starting with `~` or `.`, or containing a separator) that is not an existing file fails as `FileNotFoundError: Weights file does not exist: <path>` (`Weights path is a directory, not a file: <path>` for a directory); a bare name such as `yolo11n.pt` goes to Ultralytics. A checkpoint changing mid-prediction fails.
- Prediction CSV columns exactly `image_name, instance_label, confidence, bbox_x_tl, bbox_y_tl, bbox_x_br, bbox_y_br` (original pixels); every requested image must yield a result. `image_name` modes `name` (default; unique basenames required), `stem`, `path`; only `name` can be evaluated.
- `<predictions>.csv.provenance.json` binds bytes SHA-256, checkpoint SHA-256 and naming mode; stale or contradictory sidecars fail; a missing one is accepted only if all names are canonical GT basenames.
- `cy-val` predicts val plus requested splits into `<output_dir>/predictions.csv`, calibrates on val, scores under `<output_dir>/metrics`, one task, never trains, no FiftyOne.

## Evaluation and metrics

- Thresholds calibrate only on `val` (`calibration_split` must be `val`; `evaluation.confidence_optimization` `per_class|global`) and are frozen for every split; val and test must not share an image; `evaluation.backend` stays `null`, `evaluation.skip_cohen_kappa` stays `true`.
- Defaults: `evaluation.iou_threshold 0.5`, `matching_strategy iou_prior` (`greedy|hungarian|iou_prior`), `ap_method interp` (`interp|continuous`), `preprocess false`, `preprocess_preds_*` null.
- Order: read CSVs, assign `source_row_id`/`object_id`; validate splits and names; dedupe GT only with `preprocess=true`; geometry filter in memory (reasons `missing`, `nonnumeric`, `nonfinite`, `reversed_corners`, `zero_area`); optional pred preprocessing. Prediction-only classes count as FP.
- Fixed-threshold TP/FP/FN/confusion use prepared predictions; AP and PR use geometry-valid predictions before preprocessing.
- Reconstructed AP50 per class must equal the library's AP50 or evaluation fails. Unavailable values stay NA, never zero. Thresholds are written to `metrics_best_confidences_val.csv` (17 significant digits).
- Per split: `full_dashboard_<split>.xlsx`, `метрики_дтрк_<split>.xlsx`, `matrix_<split>.xlsx`, four CI plots, `evaluation_<split>.json`, `metrics_evaluation_<split>.xlsx` plus sibling CSVs. Row statuses `TP`, `FP`, `FN`, `background`, `filtered`, `excluded`, `not_evaluated`.
- Computation errors fail standalone commands but become a warning completion inside a pipeline whose training succeeded; invalid geometry alone never fails.

## Comparison

- `cy-compare` takes `baseline_model` and `candidate_model` refs (`source` clearml|local, `task_id`, `project_name`, `task_name` regex, `tags` default `[prod]`, `weights`, `thresholds`, `label`, `backend`/`preset`, `class_names`, `preprocessing`, `source_dir`). Automatic baseline: latest completed `prod` task except the current one; only it may be absent. A `candidate_model` that holds only default values is rejected with a `ValueError` naming the keys to set (`task_id`, `project_name`/`task_name`/`tags`, or `source=local` with `weights` and `thresholds`); the check runs in the command preflight, which also validates the `candidate_model` fields, and in `compare()`, both before the ClearML task is created. A candidate that differs from the defaults only in `thresholds`, `label`, `backend`/`preset`, `source_dir`, `class_names` or `preprocessing` passes and resolves like the automatic baseline; `candidate_model.project_name=<project>` selects the latest `prod` task of a project explicitly. `cy` builds its candidate in code and is not affected.
- Both checkpoints are re-inferred with shared predict settings (cache `<role>_predictions_<split>_<digest>.csv`, `inference.reuse_existing=true`); precision by image-level bootstrap, recall by exact McNemar, Benjamini-Hochberg over split hypotheses (`q=0.05`, `bootstrap_iterations=10000`, `seed=0`); output `compare_workbook_<split>.xlsx`.
- Model recovery prefers a unique Output Model with `clearml_yolo_checkpoint_role=best`, then a unique historical best filename, then the last registered output with a warning. Ambiguous role or filename matches fail. Recover thresholds from current or historical validation artifacts, then supported test artifacts and dashboards. Verify the checkpoint digest when recorded.
- No baseline: candidate-only `compare_evaluation_candidate_<split>.xlsx`, `comparison_status` skipped, and `cy` skips report.

The legacy `core.comparison.assemble` and `core.comparison.significance` Python entry points compose the same numerical adapter used by `cy-compare`. Numerical work belongs to digital-metrics. Table assembly, model vocabulary, split-wide adjustment family selection and pooled-row exclusion belong to CY. The dependency constructor supplies an adapter for evaluation engines without paired comparison.

## Reports

- `cy-report` reads `comparison_manifest.json` from `comparison_dir`, uses per-model full dashboards, writes `report_dev_<split>.xlsx` and `report_business_<split>.xlsx`; deltas are candidate - baseline.
- Eligibility: training count >= `min_train_count` (20; changeable via `report_config_path`); others go to `Удаленные классы`. Training counts come from the evaluated checkpoint's own training population (verified by SHA-256), never from evaluation data.
- Unknown training counts go to `Unknown training count` and `Report issues` sheets, are excluded from aggregates and give a warning outcome, never a failure.
- A pipeline reporting its current comparison passes the role-identified per-model dashboards and their checkpoint-owned counts in memory. Standalone `cy-report` and pipeline replay read the manifest and validated workbooks.
- Business workbook (the single report-generator business layout): the model and comparison sheets show only `Класс`, `tp`, `fp`, `fn`, `Порог`, `precision`, `recall`, `f1_score`, `Перебраковка, %`, `Недобраковка, %`, the four goal columns and `Число примеров test`/`train`/`val`, in that order. A listed column absent from both dashboards is omitted, except `Число примеров train`, which is always present (a dashboard without a training count has only unknown-count rows); no other dashboard column appears, including the unsplit `Количество примеров`; `business.column_translations` renames the remaining headers. Cells are computed values, never formulas.
- Business `Среднее`: `NA` for columns in `excluded_from_mean` (of the shown columns `tp`, `fp`, `fn`, `Порог` by default), the sum over the model's own eligible classes for example counts whatever that list says, the mean for the rest. Business `Сравнение`: candidate - baseline for every column, `NA` when either operand is missing; its `Среднее` aggregates the differences over shared classes (sum for example counts); only `precision`, `recall`, `f1_score` and the two percentage columns are coloured; the legend is `Легенда:` plus four text lines in column A.
- The business population note is five rows in column A on the model, comparison and verdict sheets, one empty row below the content; the identity footer starts one empty row below it. The business workbook has no `... coverage` columns and no `Valid class counts` rows. The developer workbook shows its availability rows below each table.
- Evaluation, candidate-only and statistical comparison workbooks preserve lexical class names in cells and matrix axes, including for data-only readers.
- Visible cells show names and roles, never IDs or digests; identities and the exact original workbook live in hidden metadata; an annotated workbook edited afterwards fails ingestion; historical workbooks are never rewritten.

Structured report callers pass two per-model metrics tables and both model identities to `adapters.reporting.reports.build_reports_from_tables`. The file workflow reads and deannotates historical dashboards. Both paths partition unknown counts before the same renderer and annotate their finished workbooks.

## ClearML publication

- The experiment owner registers one task (`reuse_last_task_id=False`). Ordinary artifacts require SDK acknowledgement, manifest confirmation and flush. Output Models require a downloaded digest match. Preserve uncertain delivery status without automatic retry.
- Defaults `clearml.project_name=clearml-yolo`, `task_name=yolo-run`, `task_type=training`, `tags=[]`, `output_uri=true` (`null`, `false`, `""` rejected); best model tagged `best`. Display names are unique per project with `-<adjective>-<noun>` suffixes (20 attempts), recorded in `run.display_names`.
- Agent replay restores the executable `run` from a remote snapshot. YOLO can apply eligible `General` overrides. Ground-truth conversion and reporting can consume attached configuration files. Training preserves the prepared dataset. Explicit outputs remain in the Agent workspace.
- Local tasks record entry `-m clearml_yolo.entrypoints.<stage>`, working dir `.`, sanitized origin, branch, commit, no diff.
- Artifacts: `gt_csv`, `predicts_csv`, `metrics_best_confidences_val`, `metrics_dashboard_full_<split>`/`_dtrk_<split>`, `comparison_<role>_dashboard_full|dtrk_<split>`, `compare_workbook_<split>[_excluded]`, `report_dev_<split>`, `report_business_<split>`, `pipeline_outcome`, `export_*`; repeated names get `_2`, `_3`.
- Thresholds go only onto the invocation's own verified model as metadata `clearml_yolo_confidence_thresholds`, `clearml_yolo_confidence_threshold/<class>`, `clearml_yolo_calibration_split=val`, `clearml_yolo_calibration_checkpoint_sha256`.
- The normal SDK finalization sequence shares a 600 s main-thread deadline. Recovery and terminal cleanup use separate deadlines. Unconfirmed closure prevents another owner in the same process. For Linux SDKs affected by the `Task.query_tasks` subprocess issue, set `sdk.development.report_use_subprocess = false`.
- Controllers register `ClearmlJob.register_hashing_callback(normalize_task_hash)` from `clearml_yolo.adapters.clearml.cache` before lookup. For recognized entry points the callback drops `run_overrides` and normalizes routing. Other hash inputs, including asset provenance when present, remain significant.
- Configuration and remote failure status are redacted. Captured raw native stdout and stderr preserve the emitting process's output.

## FiftyOne publication

- For `cy`, `cy-predict`, `cy-metrics`; `fiftyone.enabled` (default true), `preflight_timeout_seconds 60`, `publish_timeout_seconds 900`, `lock_timeout_seconds 30`, `dataset_prefix clearml-yolo`. Runs in a bounded worker without GPU, queue or task ownership; failures only warn; cancellation propagates. `fiftyone=null` is rejected by the direct commands before the task is created and by cy-queue admission, with a hint to use `fiftyone.enabled=false`; the Python API default `fiftyone=None` and a removed group (`~fiftyone`) still mean defaults. A saved configuration with `fiftyone: null` (a replayed `run` or a saved YAML) fails with the same message; replace it with `fiftyone.enabled=false`.
- Dataset `<dataset_prefix>-v1-<GT SHA-256>`; run fields `run_<sha256(task id)>`; one native evaluation per split (method `digital_metrics`) from CY's matches. Receipt `fiftyone_publication.json` in the output dir, not uploaded. `FIFTYONE_DATABASE_DIR` holds publication locks.
- App extension `@clearml-yolo/evaluation` installs only via `clearml_yolo.adapters.fiftyone.panel.install_evaluation_plugin()`, into the environment that runs the FiftyOne server; restart the App afterwards.
- Open a published dataset with the same database (bundled MongoDB or `FIFTYONE_DATABASE_URI`, shared `FIFTYONE_DATABASE_DIR`) and SDK config, with media paths readable: `fo.launch_app(fo.load_dataset(<"dataset_name" from fiftyone_publication.json>))`.

## Model assets

- `cy-download-weights` and the automatic pass before `cy` restore assets only from the pinned `weights-*` GitHub Release in `src/clearml_yolo/adapters/assets/weights-manifest.json` (via `GHR`, then public GitHub); DEIMv2 `l`/`x` excluded from bulk; timm-backed entries record `<timm version>:<model>` and match only under that exact timm, so `pyproject.toml` pins timm exactly (`timm==1.0.31`) to the timm the pinned release was packaged with; completion records in `CY_HOME/.cache/clearml-yolo/preparation/`; automatic failures only warn.
- Selected models: local/cached files, then proxies (`GHR` Artifactory Files remote, `GH` VCS remote, `HF_ENDPOINT`), then original URL; two attempts per route. Explicit `model.train.weights`, `backbone_weights`, `model.source_dir` are authoritative. DEIMv2 source revision `1d2ca42171570c713e78fc6a766ec5104b7f4724` with clean `engine/` and `configs/`.
- Limits: `CY_WEIGHTS_DOWNLOAD_TIMEOUT` (default 1800 s per archive attempt), inactivity 10/30 s, selected-model downloads 300 s and 4 GiB. Credentials per host in `~/.netrc` (0600); private CAs via `SSL_CERT_FILE`/`REQUESTS_CA_BUNDLE`. Never disable checksum, size or TLS checks.
- DEIMv2 `l`/`x` without a local Meta backbone convert the pinned HF snapshot (`facebook/dinov3-vits16-pretrain-lvd1689m` / `...vits16plus...`) into `hf-dinov3-to-deim-v1.pth`. Resolved assets are published as `model_assets`; `run` keeps the selectors.
- Only preparation passes and YOLO batch-estimator setup persist Ultralytics `weights_dir` (locked, read back); imports, help and config inspection never touch Ultralytics settings.

## Batch estimation

- `batch=null` reads `CY_HOME/.config/clearml-yolo/batch-sizes.yaml` keyed by GPU `Name [N GiB]`, square imgsz and canonical model (`ultralytics/yolo11n`): exact entry, else largest smaller-or-equal memory GPU; global batch = GPU count x smallest per-GPU batch. Keep the `# clearml-yolo-batch-metadata:` comment. CPU/MPS, non-square and custom YOLO need explicit batch.
- `cy-batch-estimate --imgsz N`: strategy `memory_guided_small_batches_v1`; defaults `--objects-per-image 300`, `--memory-budget 0.9`, `--search-limit 1024`, `--trial-timeout 300`; statuses `validated`, `ceiling_limited`, `numerically_limited`, `no_capacity`, `failed`; exit 1 unusable, 2 invalid args (a range error is an argparse error naming the flag); evidence `batch-estimates.json` (schema 3), never read by training.

## Export

- `cy-export` (Faster R-CNN only) runs one `export.operation`: `onnx` (CPU fp32, opset 17, bakes `conf`/`iou`/`max_det`), `build` (one GPU, fp32/fp16, `ROIAlign_TRT` v2, `export.workspace_gib=4`), `verify` (mAP50-95 loss <= 0.001 FP32 / 0.005 FP16 on `export.split=test`). Validate input sidecars `<artifact>.json`. Repeating export or build at the same output path may replace the output sidecar; no Output Model.
- TensorRT profiles: full frames min `(1,3,608,960)` opt `(2,3,608,960)` max `(4,3,736,960)`; strips min `(1,3,128,1536)` opt `(2,3,256,1920)` max `(4,3,256,1920)`; H, W divisible by 32. `TensorRTRunner` needs TensorRT 10.13.0 and `ROIAlign_TRT:2`, no Torch/ClearML.

## Process ownership

- Linux only: child subreaper, PID+start-time identity and pidfds. Every command terminates what it launched (SIGTERM, SIGKILL after 2 s, two clean scans, 10 s bound); never signals unproven processes; cleanup failure is raised together with the workflow error. SIGTERM exits 143.
- Multi-GPU ranks and batch trials run in their own sessions; any rank failure or deadline terminates peers. Probe: `python -c 'from clearml_yolo.adapters.runtime.process_tree import require_process_supervision; require_process_supervision()'`.

## Queue

- In `clearml_yolo.scheduling.composition`, `compose_launches(command, arguments, project_root=...)` freezes one description (`label`, `config_json`) for each train or pipeline job. `bind_devices` projects an allocation onto a copy and preserves explicit CPU phases. `worker_module` selects the command entry point. Public scheduling runtime and diagnostics interfaces expose process ownership, completion, filesystem and progress operations.
- `clearml-yolo` owns both module roots and the `cy-queue` command; CY never imports it, Textual or NVML. `cy-queue submit` needs exactly one of `--gpus N`/`--devices LIST`, validates every concrete model and preset before admission and freezes one snapshot per sweep combination; GPUs admissible below `queue.max_used_memory_gib` (2.0); after training a pipeline shrinks to the first GPU.
- Config TOML `$XDG_CONFIG_HOME/clearml-yolo/queue.toml` (override `CY_QUEUE_CONFIG`) with `[queue] name`, `root`, `coordination_root`. Logs `<project>/.cy/queue-logs/JOB_ID.log`, progress `<project>/.cy/queue-status/JOB_ID.json`.
- Administrator rules: `name`, `root` (job metadata) and `coordination_root` (locks, reservations, workers) are shared queue settings. Both roots are absolute paths external to project workspaces; `max_used_memory_gib` positive finite, applied on worker restart. `cy-queue config [--json]` validates without creating anything.
- One coordination root is bound per host (under `/tmp/clearml-yolo-queue`); moving it is an offline procedure. `root` may be on NFS with consistent UIDs; `coordination_root` must be host-local with `flock` or NFS mounted `hard`, `local_lock=flock|all`, shared cache. Each host needs a distinct machine identity; participants on a host share its mount, PID namespace and bootstrap.

## Diagnostics

- Every Hydra command redirects fds 1/2 to append-only `<arena>/logs/stdout.log`, `stderr.log`, `scalars.jsonl`; a mirror renders readable identifiers; a publisher sends console/scalars about every 2 s (8 s barrier).
- `LOGURU_LEVEL=TRACE` adds `START`/`DONE`/`FAILED`/`INTERRUPTED` records and a watchdog (`TRACE ACTIVE` 30 s, `TRACE STACK snapshot` 60 s) on stderr. `CY_PROGRESS_FILE` (inside `CY_HOME`) holds `progress`, `iteration`, `task_url`.

## Filesystem and cache deduplication

- `CY_HOME` (default launch dir) is frozen absolute before composition; every project write must resolve beneath it (`Project write destination <path> must be contained beneath CY_HOME=<root>`). CY never changes HOME, XDG, TMP or library cache selectors.
- Layout: `runs/`, `outputs/`, `multirun/`, `.cache/clearml-yolo/{datasets,models,sources,preparation}/`, `.config/clearml-yolo/{batch-sizes.yaml,batch-estimates.json}`, `.tmp/cy-runtime-*` (arenas under `CY_RUNTIME_TEMP_ROOT`, never cleaned automatically), `.cy/queue-*`.
- `cy-dedup [DIRECTORY] [--dry-run]` (default `CY_HOME/.cache`) reflinks (FICLONE) identical image files with equal name, size, SHA-256 and bytes; no fallback; exit 0 ok, 1 failure, 2 usage; outside `CY_HOME` only with `--dry-run`.

## Installation and dependencies

- `digital-metrics` and `report-generator` are direct Git SSH dependencies on the upstream release tags. The lock binds those tags to commits. Wheels carry the same Git requirements.
- `detection-dataset-contract==1.0.0` comes from the private release. `task local-deps` stages the original wheel in `external/wheelhouse`, verifies its SHA-256 and configures local find-links. An existing wheel permits offline staging. An existing `uv.toml` must include the wheelhouse and is never overwritten.
- Linux process supervision requires pidfds. Experiment publication requires ClearML remote storage. CY installs no dependencies at runtime.
- timm is pinned exactly (`timm==1.0.31`) and changes only together with a new weight release.
- Changing a dependency floor: test an isolated `lowest-direct` resolution on each supported minor, separate from `uv.lock`.

## Release

- `.github/workflows/release.yml` runs on `pull_request_target` `closed` for PRs merged into `master` and runs `python -m scripts.release`: `semantic-release version --no-push --no-vcs-release`, build command `python -m scripts.release_metadata` (lock version, project version and generated changelog), validation of one `chore(release): <version>` commit (`scripts/release_lock_guard.py`) and annotated `v<version>` tag, then `git push --atomic --no-follow-tags` over SSH with the deploy key `RELEASE_DEPLOY_KEY`, which the `master` ruleset (pull request required, no force push or deletion) lists as a bypass actor.
- Recovery: inspect `git ls-remote origin refs/heads/master 'refs/tags/v*'`, then `gh run rerun <run-id>` (published releases rerun as no-op). Never overwrite, move or delete tags; investigate conflicting tags.
- Weight releases (only on explicit request): `uv run --frozen --no-sync python scripts/package_weights.py --output ./weight-release --tag weights-YYYY-MM-DD --notices ./weight-notices` (empty output dir; `--max-archive-bytes` default 1,900,000,000) writes `weights-NNN.tar`, `deim-noncommercial-NNN.tar`, `manifest.json`, `SHA256SUMS`. Package under the exact timm that `pyproject.toml` pins; a timm upgrade needs a new weight release and moves both pins in one PR. Publish under a new tag marked Latest, never replace bytes, then update `weights-manifest.json` in a code PR. Notices: every upstream licence, AGPL source directions, DEIMv2 non-commercial restriction, DINOv3 agreements and model card, "Built with DINOv3" in notes.
- The installed-wheel CI job uses the contract-only deploy key `DATASET_CONTRACT_READ_KEY` for a strict SSH checkout of the pinned contract tag. It verifies the source commit and reproduced wheel digest. The ephemeral Linux runner reads the two public Git dependencies over HTTPS and exercises the installed worker modules.
- `task paired-check` builds a wheel, installs it into a fresh locked environment, checks dependency and console-script ownership and starts both worker modules outside the checkout.

## Live test environment

- `tests/integration/lifecycle.py` creates a namespace `cy-it-<6 hex>` on the `docker-desktop` Kubernetes context with ClearML and FiftyOne via loopback port-forwards (no web UI, no Agent). `infra-check` exits 0 available, 3 unavailable, 1 error. Ownership record: `tests/integration/.run-tag`; `INTEGRATION_KEEP_DATA=1` keeps it (48-hour lifetime).
- Severstal suite: `--run-severstal-gpu`, `--severstal-dataset` (from `scripts/severstal.py`, seed-0 160/40/40 subset), `--severstal-artifacts`, `--severstal-clearml-project`, `--severstal-tags`, `--severstal-device`, `--severstal-free-vram-mib`, `--severstal-timeout` (1800 s). Each scenario trains two FP32 epochs with the largest valid batch (cap 160) and checks execution, reload, predictions and ClearML records, not accuracy.
- Not automated, check by hand when affected: native CPU/GPU and queued runs, publication readback with forced downloads, `cy-batch-estimate --imgsz 640 --models <model> --devices <index> --search-limit 3` with an isolated `CY_HOME`, chart HTML, FiftyOne App views, detector-family and export matrices.

## Glossary

- Canonical run: complete frozen executable inputs for the selected family. ClearML Agent and queue workers check the frozen recipe before execution. A historical mixed record requires a clean run or resubmission. Provenance: origin evidence and hashes supplementing it. Scientific result: prediction, metric, comparison or report tied to its sources.
- Invocation owner: the execution owning one task, its publications and descendant cleanup. Identity footer: readable model identity after a report's data.
- Change acceptance = `task acceptance`; release acceptance = `task release-acceptance`. Paired release check: CY and cy-queue proposed versions pass together (avoid "release check").
- Architecture Decision Record (ADR): a living account of a capability's governing decision, observable consequences
  and known contract discrepancies.
