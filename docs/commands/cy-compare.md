# cy-compare

Сравнивает модель-кандидата с baseline на одном split разметки `ground_truth`. Каждая модель оценивается со своими порогами уверенности. По умолчанию `split=test`.

```bash
cy-compare ground_truth=data/ground_truth.csv "candidate_model.task_id=${CANDIDATE_TASK_ID:?}" \
  output_dir=runs/inspection/comparison clearml.project_name=detectors \
  clearml.task_name=compare 'clearml.tags=[benchmark]'
```

Локальный checkpoint с порогом для единственного оцениваемого класса `defect`:

```bash
cy-compare ground_truth=data/ground_truth.csv "baseline_model.task_id=${BASELINE_TASK_ID:?}" \
  candidate_model.source=local candidate_model.weights=weights/best.pt \
  candidate_model.label=yolo-candidate 'candidate_model.thresholds={defect:0.35}' \
  clearml.project_name=detectors clearml.task_name=compare-local 'clearml.tags=[benchmark]'
```

## Выбор моделей

Следующие поля доступны в обеих группах, `baseline_model` и `candidate_model`. Кандидата задайте явно. Два селектора, которые привели к одному файлу checkpoint, вызывают ошибку.

| Поля | Правило |
| --- | --- |
| `source=clearml`, `task_id` | Лучший checkpoint указанной задачи. Без ID — последняя завершённая или опубликованная задача в `project_name` (по умолчанию `clearml.project_name`) со всеми `tags` (по умолчанию `[prod]`) и полным совпадением регулярного выражения `task_name`, если оно задано. Текущая задача исключена из поиска. |
| `source=local`, `weights`, `label` | Для локального файла нужны путь и непустые `thresholds`. Если у checkpoint нет подписи, нужна `label`. |
| `thresholds` | Пороги от 0 до 1 по именам всех оцениваемых классов. Для весов из ClearML по умолчанию берутся пороги задачи модели. |
| `backend`, `preset` | Задаются парой. Для стороннего checkpoint без описания модели, кроме YOLO, нужны также `class_names` в порядке выходов и `preprocessing`. Если описание встроено, заданные поля должны с ним совпасть. `source_dir` допустим только для DEIMv2. |

Если автоматический поиск baseline с тегом `prod` не нашёл задачу, CY оценивает только кандидата. При явном селекторе отсутствие модели — ошибка.

## Предсказания и статистика

Обе модели получают изображения текущего split и общие параметры предсказания из `ultralytics_predict` или `model.predict`. Для YOLO оставьте `ultralytics_predict.model`, `project` и `name` равными `null`. Используется `inference.image_name=name`.

`inference.reuse_existing=true` допускает повторное использование CSV из того же `output_dir`. Ключ учитывает веса, параметры предсказания, описание модели, имена и пути изображений. Для повторного использования между запусками укажите один каталог и сохраните метаданные и нативные результаты. При `false` предсказания строятся заново.

Разности считаются как кандидат минус baseline. Для precision применяется bootstrap по изображениям, для recall — точный тест Макнемара по объектам и bootstrap для интервала. Поправка Benjamini–Hochberg охватывает гипотезы обоих показателей по всем сравниваемым классам split. По умолчанию `q=0.05`, `bootstrap_iterations=10000`, `seed=0`. Строка общего итога использует свой p-value. Класс исключается, если хотя бы одна модель его не знает, если в split нет его разметки или обе модели его не предсказали.

В `output_dir` (по умолчанию `compare/` в каталоге запуска) сохраняются `compare_workbook_<split>.xlsx`, таблицы исключений и методики, дашборды обеих моделей, предсказания и `comparison_manifest.json`. При автоматическом пропуске baseline появляется `compare_evaluation_candidate_<split>.xlsx` без манифеста. И этот случай, и обнаруженная статистически значимая деградация допускают код завершения 0.
