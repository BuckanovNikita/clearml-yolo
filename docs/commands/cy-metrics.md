# cy-metrics

Оценивает готовый CSV предсказаний по разметке. Обязательны `predictions` и `ground_truth`. Повторный запуск модели не требуется.

```bash
cy-metrics predictions=runs/inspection/predict.csv ground_truth=data/ground_truth.csv \
  'splits=[val,test]' evaluation.iou_threshold=0.5 fiftyone.enabled=false \
  clearml.project_name=detectors clearml.task_name=score 'clearml.tags=[benchmark]'
```

`splits` задаёт split для оценки, по умолчанию `[train,val,test]`. Для калибровки всегда нужен `val`, включая оценку одного `test`. Единственное допустимое значение `calibration_split` — `val`. Имена изображений `val` и `test` не должны пересекаться. Все имена из предсказаний должны совпадать с именами файлов разметки.

Если рядом есть `<predictions>.provenance.json`, CY сверяет хэш CSV и режим имён. Если в нём нет подписи модели или он отсутствует, задайте `model_label`. Редактирование подписанного CSV нарушает проверку хэша.

`evaluation.confidence_optimization` задаёт подбор порогов по классам или одного общего порога. CY сохраняет их в `metrics_best_confidences_val.csv` и применяет без изменений ко всем split. TP, FP и FN учитывают заданные фильтры предсказаний. AP и PR считаются по геометрически корректным рамкам до этих фильтров. Классы только из предсказаний дают FP.

`output_dir` по умолчанию указывает на `metrics/` в каталоге запуска. Для каждого split сохраняются `evaluation_<split>.json`, `metrics_evaluation_<split>.xlsx`, дашборды, матрица и графики. Неизвестное число обучающих объектов отмечается как `NA`. В ClearML публикуются входные CSV, пороги, таблицы и скаляры. `fiftyone.enabled=false` отключает публикацию сопоставленных рамок в FiftyOne.
