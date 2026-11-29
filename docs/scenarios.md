# Сценарии

## Проверить готовые веса

Для локального checkpoint задайте подпись модели. Команда подберёт пороги на `val` и применит их к предсказаниям на выбранных split:

```bash
cy-val weights=weights/best.pt model_label=line-v2 ground_truth=data/ground_truth.csv \
  'splits=[val,test]' clearml.project_name=defects clearml.task_name=line-v2
```

Чтобы пересчитывать метрики без повторного инференса, сохраните предсказания отдельным запуском. Файл происхождения модели должен остаться рядом с CSV:

```bash
cy-predict weights=weights/best.pt model_label=line-v2 ground_truth=data/ground_truth.csv \
  output=runs/line-v2/predict.csv clearml.project_name=defects clearml.task_name=line-v2
cy-metrics predictions=runs/line-v2/predict.csv ground_truth=data/ground_truth.csv \
  clearml.project_name=defects clearml.task_name=line-v2
```

## Сравнить две модели и построить отчёты

Задайте в `BASELINE_TASK_ID` и `CANDIDATE_TASK_ID` идентификаторы задач ClearML с весами и подобранными порогами. Возьмите новый каталог, чтобы отчёт использовал результаты текущего сравнения:

```bash
cy-compare ground_truth=data/ground_truth.csv baseline_model.task_id="$BASELINE_TASK_ID" \
  candidate_model.task_id="$CANDIDATE_TASK_ID" output_dir=runs/line-v2/compare \
  clearml.project_name=defects clearml.task_name=line-v2
cy-report comparison_dir=runs/line-v2/compare clearml.project_name=defects clearml.task_name=line-v2
```

`cy-report` читает `comparison_manifest.json` и дашборды обеих моделей. Ухудшение метрики класса фиксируется в сравнении и само по себе не прерывает запуск.

## Подготовить GPU к обучению

На хосте заранее скачайте веса и исходники. Для двух свободных GPU измерьте batch size на одном и двух устройствах при нужном размере изображения:

```bash
cy-download-weights
cy-batch-estimate --list
cy-batch-estimate --imgsz 640 --devices 0,1 --gpu-counts 1,2
```

При обучении с автоматическим batch size CY использует полученную таблицу. Для другой геометрии входа или конфигурации GPU проверьте, есть ли подходящее измерение.
