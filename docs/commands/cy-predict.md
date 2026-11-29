# cy-predict

Строит предсказания для изображений из `ground_truth`. По умолчанию использует все изображения и пишет `predict.csv` в каталог запуска. Для выборки задайте `splits`, для другого пути — `output`.

```bash
cy-predict model=rfdetr/small weights=weights/best.pth model_label=rfdetr-small \
  ground_truth=data/ground_truth.csv 'splits=[val,test]' model.predict.conf=0.01 \
  output=runs/inspection/predict.csv clearml.project_name=detectors \
  clearml.task_name=rfdetr-predict 'clearml.tags=[benchmark]'
```

| Параметр | Правило |
| --- | --- |
| `weights` | Локальный файл, ID задачи обучения (32 шестнадцатеричных символа) или URI модели из реестра ClearML. Существующий файл имеет приоритет над ID задачи. Отсутствующий файл по явно заданному пути вызывает ошибку. |
| `model_label` | Обязателен при неизвестном происхождении модели. Для весов из ClearML или локального checkpoint с подписью в `<checkpoint>.identity.json` используется сохранённая подпись. |
| `model=ultralytics` | Параметры из `ultralytics_predict`. Можно задать веса через `ultralytics_predict.model`, включая именованные веса YOLO. Если заданы оба селектора весов, они должны совпадать. CY формирует `source` из разметки. |
| Другие preset | Параметры из `model.predict`. Выбранные семейство и preset должны совпасть с описанием в checkpoint. `imgsz=null` использует размер из checkpoint. |
| `image_name` | `name` по умолчанию, также `stem` или `path`. Для последующей оценки требуется `name` и уникальные имена файлов. |

CY проверяет, что предсказатель обработал каждое изображение. Рядом с CSV сохраняются `<output>.provenance.json` с привязкой к CSV, весам и режиму имён, списки изображений в `prediction_inputs/`, запрошенные и фактические параметры предсказания. Выходы предсказателя по умолчанию попадают в `native/predict/`.

В ClearML публикуются артефакты `gt_csv`, `predicts_csv` и таблица разрешения модели. `fiftyone.enabled=false` отключает публикацию изображений и рамок в FiftyOne.
