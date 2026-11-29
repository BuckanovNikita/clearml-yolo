# cy

Запускает обучение, предсказания, оценку, сравнение на `test` и отчёт в одной задаче ClearML. Обязательна `ground_truth`. По умолчанию обучается Ultralytics YOLO. Для других семейств выберите `model` и задайте параметры через `model.train` и `model.predict`.

```bash
cy ground_truth=data/ground_truth.csv model=deimv2/s model.train.epochs=50 \
  run_id=deim-inspection clearml.project_name=detectors \
  clearml.task_name=deim-small 'clearml.tags=[benchmark]'
```

Оценка готового checkpoint без обучения, сравнения и отчёта:

```bash
cy ground_truth=data/ground_truth.csv weights=weights/best.pt model_label=yolo-candidate \
  skip_train=true skip_compare=true skip_report=true 'splits=[test]' \
  clearml.project_name=detectors clearml.task_name=yolo-score 'clearml.tags=[benchmark]'
```

## Каталог запуска и данные

`run_dir` задаёт путь внутри `CY_HOME` и имеет приоритет над `run_id`, который выбирает `runs/<run_id>/`. Без них CY создаёт каталог по имени проекта, имени и ID задачи. При повторном запуске содержимое выбранного каталога сохраняется. Кэш рабочих копий `dataset_cache_dir` должен лежать вне него.

Для обучения нужны `train` и `val`, для предсказаний и метрик — также запрошенные `splits` (по умолчанию `[train,val,test]`), для сравнения — `test`. Предсказания охватывают `val` и все запрошенные split. `metrics.calibration_split` допускает только `val`, правила оценки задаёт `metrics.evaluation`. `weights` допустим только при `skip_train=true`. Если у весов нет известного происхождения, задайте `model_label`.

| Этап | Результат в каталоге запуска |
| --- | --- |
| Обучение | `detect/train/` с лучшим checkpoint. Перед обучением CY пытается подготовить все именованные веса из каталога. Ошибка массовой подготовки даёт предупреждение, ошибка подготовки выбранной модели останавливает обучение. |
| Предсказания | `predictions.csv`, происхождение предсказаний и нативные файлы в `native/predict/` для YOLO. |
| Метрики | Книги и `metrics/frozen_thresholds.json` с подобранными порогами. |
| Сравнение | `comparison/` с результатами для модели-кандидата и baseline из `compare.baseline_model`. Параметры статистики — `compare.q`, `compare.bootstrap_iterations`, `compare.seed`. |
| Отчёт | Две книги в `reports/`. `report.report_config_path` задаёт настройки генератора. |

Автоматический baseline — последняя завершённая задача проекта с тегом `prod`, кроме текущей. Если её нет, оценивается только кандидат и отчёт пропускается. Поиск явно заданного baseline должен завершиться успешно. Доступные предсказания и оценки публикуются в FiftyOne, если включена публикация.

## Пропуск этапов

После нового обучения при `skip_predict=true` прежний CSV не используется, зависимые этапы пропускаются. При `skip_metrics=true` пропускаются сравнение и отчёт, при `skip_compare=true` — отчёт. `skip_report=true` отключает только отчёт.

При `skip_train=true` можно использовать результаты из ранее выбранного каталога запуска:

| Выключенные этапы помимо обучения | Что требуется |
| --- | --- |
| Нет | Явные `weights` или сохранённый `detect/train/weights/best.pt`. Для другого имени checkpoint укажите путь явно. |
| `skip_predict=true` | Сохранённый `predictions.csv` для метрик. Если предстоит сравнение, нужен и checkpoint. |
| Также `skip_metrics=true` | Для сравнения нужны checkpoint и `metrics/frozen_thresholds.json`. |
| `skip_compare=true` | Отчёт может прочитать `comparison/comparison_manifest.json` предыдущего запуска. Если его нет, этап отчёта пропускается с указанием причины. |

Итог пайплайна записывается в `pipeline_outcome.json` и `pipeline_outcome.txt` после успешного или пропущенного обучения и обновляется по этапам. После успешного обучения ошибка последующего этапа даёт `completed_with_warnings` и код 0. Ошибка обучения, прерывание или ошибка этапа при `skip_train=true` завершают запуск ошибкой.
