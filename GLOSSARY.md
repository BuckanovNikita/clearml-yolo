# CY terminology

Use the Russian forms in user-facing prose. Keep checkpoint, batch size, split, baseline, preset, backend, IoU, override, multirun, sweep and seed in English. Preserve CLI keys, field names and environment variables verbatim.

## Runs and storage

| Term | Russian | Meaning in CY |
| --- | --- | --- |
| <a id="workspace"></a>Workspace | рабочий каталог | Root for project writes, selected by `CY_HOME`. |
| <a id="run-directory"></a>Run directory | каталог запуска | Directory for one experiment's outputs. |
| <a id="training-directory"></a>Training directory | каталог обучения | Directory for native trainer outputs, including the best checkpoint. |
| <a id="hydra-output-directory"></a>Hydra output directory | каталог Hydra | Composed configuration and Hydra log for a launch. |
| <a id="runtime-scratch-directory"></a>Runtime scratch directory | временный каталог | Per-invocation temporary files and captured output. |
| <a id="write-containment-rule"></a>Write containment | правило записи внутри `CY_HOME` | A project write must resolve inside the workspace. |
| <a id="multirun-tag"></a>Multirun tag | тег multirun | Shared ClearML tag identifying the jobs of one sweep. |
| <a id="pipeline"></a>Pipeline / <a id="stage"></a>stage | пайплайн / этап | The experiment that `cy` runs in one task / one operation in that experiment. |
| <a id="pipeline-outcome"></a>Pipeline outcome | итог пайплайна | Overall and per-stage status of a pipeline. |

## Data and models

| Term | Russian | Meaning in CY |
| --- | --- | --- |
| <a id="ground-truth"></a>Ground truth | разметка | Input annotations, including rows for images without objects. |
| <a id="image-without-objects"></a>Image without objects | изображение без объектов | Image represented by a ground truth row with empty class and box coordinates. |
| <a id="clearml-dataset-reference"></a>ClearML dataset reference | ссылка на ClearML Dataset | Selector for a finalized remote dataset. |
| <a id="prepared-dataset-copy"></a>Prepared dataset copy | рабочая копия датасета | Cached representation for a native trainer. |
| <a id="detector-family"></a>Detector family | семейство моделей | Detectors sharing a backend and configuration schema. |
| <a id="model-recipe"></a>Model recipe | конфигурация модели | The detector family, preset and configurable settings that can be reused across commands for that model. |
| <a id="model-provenance"></a>Model provenance | происхождение модели | Evidence connecting the checkpoint to its training source. |
| <a id="checkpoint-descriptor"></a>Checkpoint descriptor | описание модели | Detector family, preset, classes and preprocessing bound to a checkpoint. |
| <a id="model-identity"></a>Model identity | подпись модели | Model label and source preserved in workbook metadata and footer. |
| <a id="model-reference"></a>Model reference | ссылка на модель | Selector for one side of a comparison. |
| <a id="output-model"></a>Output Model | выходная модель | Checkpoint registered with the ClearML task. |
| <a id="weight-mirror"></a>Weight mirror | зеркало весов | Alternative download source for pinned model assets. |
| <a id="native-cache"></a>Native cache | родной кэш | Cache managed by the model library. |
| <a id="batch-size-table"></a>Batch size table | таблица batch size | Editable batch recommendations by hardware, model and image size. |
| <a id="transforms-profile"></a>Transforms profile | профиль | Selection of native or custom training augmentation. |
| <a id="augmentation-pipeline-file"></a>Augmentation pipeline file | файл пайплайна | Serialized Albumentations training transform. |
| <a id="pipeline-snapshot"></a>Pipeline snapshot | снимок пайплайна | Frozen augmentation content with its source path and digest. |

## Evaluation and publication

| Term | Russian | Meaning in CY |
| --- | --- | --- |
| <a id="prediction-provenance"></a>Prediction provenance | файл `.provenance.json` | Digest, image naming mode and available model identity for saved predictions. |
| <a id="candidate-model"></a>Candidate model | модель-кандидат | Model evaluated against the baseline. |
| <a id="baseline"></a>Baseline | baseline | Reference model against which CY evaluates the candidate. |
| <a id="degraded-class"></a>Degraded class | деградация | Class flagged by the comparison for a significant decline. |
| <a id="threshold-calibration"></a>Threshold calibration / <a id="selected-confidence-thresholds"></a>selected thresholds | подбор порогов уверенности / подобранные пороги | Fitting operating thresholds on validation data / the frozen result. |
| <a id="comparison-manifest"></a>Comparison manifest | манифест сравнения | Per-model identities and dashboard locations used to render reports. |
| <a id="dashboard"></a>Dashboard | дашборд | Table of model metrics for a split. |
| <a id="training-example-count"></a>Training example count | число примеров train | Original training population for the checkpoint and class. |
| <a id="clearml-task"></a>ClearML task / <a id="configuration-object"></a>configuration object | задача ClearML / объект конфигурации | Experiment record / named configuration attached to it. |
| <a id="fiftyone-preflight"></a>FiftyOne preflight | предварительная проверка | Bounded probe of the visualization backend. |
| <a id="run-key"></a>Run key | ключ запуска | Task-derived identifier for the run's fields in FiftyOne. |
| <a id="publication-receipt"></a>Publication receipt | квитанция | Local record identifying a publication, its dataset and fields. |
| <a id="tensorrt-engine"></a>TensorRT engine | движок TensorRT | Serialized inference engine. |
| <a id="export-metadata"></a>Export metadata | метаданные экспорта | Sidecar binding an exported artifact to its digest and runtime contract. |
| <a id="optimization-profile"></a>Optimization profile | профиль размеров | Minimum, optimum and maximum supported input shapes. |
| <a id="reflink-clone"></a>Reflink clone | reflink-клон | Independent file sharing data blocks through copy-on-write. |
