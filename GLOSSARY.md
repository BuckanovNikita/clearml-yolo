# CY terminology

Use the Russian forms in user-facing prose. Keep checkpoint, batch size, split, baseline, preset, backend, IoU, override, multirun, sweep and seed in English. Preserve CLI keys, field names and environment variables verbatim.

## Runs and storage

| Term | Russian | Meaning in CY |
| --- | --- | --- |
| Workspace | рабочий каталог | Root for project writes, selected by `CY_HOME`. |
| Run directory | каталог запуска | Directory for one experiment's outputs. |
| Training directory | каталог обучения | Directory for native trainer outputs, including the best checkpoint. |
| Hydra output directory | каталог Hydra | Composed configuration and Hydra log for a launch. |
| Runtime scratch directory | временный каталог | Per-invocation temporary files and captured output. |
| Write containment | правило записи внутри `CY_HOME` | A project write must resolve inside the workspace. |
| Multirun tag | тег multirun | Shared ClearML tag identifying the jobs of one sweep. |
| Pipeline / stage | пайплайн / этап | The experiment that `cy` runs in one task / one operation in that experiment. |
| Pipeline outcome | итог пайплайна | Overall and per-stage status of a pipeline. |

## Data and models

| Term | Russian | Meaning in CY |
| --- | --- | --- |
| Ground truth | разметка | Input annotations, including rows for images without objects. |
| ClearML dataset reference | ссылка на ClearML Dataset | Selector for a finalized remote dataset. |
| Prepared dataset copy | рабочая копия датасета | Cached representation for a native trainer. |
| Detector family | семейство моделей | Detectors sharing a backend and configuration schema. |
| Model provenance | происхождение модели | Evidence connecting the checkpoint to its training source. |
| Checkpoint descriptor | описание модели | Detector family, preset, classes and preprocessing bound to a checkpoint. |
| Model identity | подпись модели | Model label and source preserved in workbook metadata and footer. |
| Model reference | ссылка на модель | Selector for one side of a comparison. |
| Output Model | выходная модель | Checkpoint registered with the ClearML task. |
| Weight mirror | зеркало весов | Alternative download source for pinned model assets. |
| Native cache | родной кэш | Cache managed by the model library. |
| Batch size table | таблица batch size | Editable batch recommendations by hardware, model and image size. |
| Transforms profile | профиль | Selection of native or custom training augmentation. |
| Augmentation pipeline file | файл пайплайна | Serialized Albumentations training transform. |
| Pipeline snapshot | снимок пайплайна | Frozen augmentation content with its source path and digest. |

## Evaluation and publication

| Term | Russian | Meaning in CY |
| --- | --- | --- |
| Prediction provenance | файл `.provenance.json` | Digest, image naming mode and available model identity for saved predictions. |
| Candidate model | модель-кандидат | Model evaluated against the baseline. |
| Degraded class | деградация | Class flagged by the comparison for a significant decline. |
| Threshold calibration / selected thresholds | подбор порогов уверенности / подобранные пороги | Fitting operating thresholds on validation data / the frozen result. |
| Comparison manifest | манифест сравнения | Per-model identities and dashboard locations used to render reports. |
| Dashboard | дашборд | Table of model metrics for a split. |
| Training example count | число примеров train | Original training population for the checkpoint and class. |
| ClearML task / configuration object | задача ClearML / объект конфигурации | Experiment record / named configuration attached to it. |
| FiftyOne preflight | предварительная проверка | Bounded probe of the visualization backend. |
| Run key | ключ запуска | Task-derived identifier for the run's fields in FiftyOne. |
| Publication receipt | квитанция | Local record identifying a publication, its dataset and fields. |
| TensorRT engine | движок TensorRT | Serialized inference engine. |
| Export metadata | метаданные экспорта | Sidecar binding an exported artifact to its digest and runtime contract. |
| Optimization profile | профиль размеров | Minimum, optimum and maximum supported input shapes. |
| Reflink clone | reflink-клон | Independent file sharing data blocks through copy-on-write. |
