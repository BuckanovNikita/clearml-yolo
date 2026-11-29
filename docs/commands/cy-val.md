# cy-val

В одной задаче ClearML строит предсказания по готовому checkpoint и оценивает их. Обязательна `ground_truth`. В `weights` передают локальный файл, ID задачи обучения или URI модели из реестра ClearML. Для YOLO также допустим `ultralytics_predict.model`. Если происхождение модели неизвестно, нужен `model_label`.

```bash
cy-val model=deimv2/s weights=weights/best_stg2.pth model_label=deim-small \
  ground_truth=data/ground_truth.csv 'splits=[test]' model.predict.batch=8 \
  evaluation.iou_threshold=0.5 clearml.project_name=detectors \
  clearml.task_name=deim-validation 'clearml.tags=[benchmark]'
```

Предсказатель получает изображения из `val` и всех запрошенных `splits`, по одному разу. Пороги уверенности подбираются на `val`. Метрики считаются только для перечисленных `splits` (по умолчанию `[train,val,test]`). При `splits=[test]` в разметке нужны `val` и `test`, а книги метрик будут только для `test`.

`output_dir` по умолчанию указывает на `val/` в каталоге запуска. В нём появляются `predictions.csv` с `image_name=name` и происхождением предсказаний, а в `metrics/` — подобранные пороги, книги и графики. Результаты публикуются в ClearML. Публикации в FiftyOne у команды нет.
