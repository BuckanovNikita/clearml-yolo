# cy-train

Обучает детектор и публикует лучший checkpoint в задаче ClearML. Нужна разметка `ground_truth` с изображениями в `train` и `val`. Через `required_splits` можно потребовать дополнительные split.

```bash
cy-train ground_truth=data/ground_truth.csv ultralytics.model=yolo11s.pt \
  ultralytics.epochs=50 ultralytics.device=0 \
  clearml.project_name=detectors clearml.task_name=yolo11s 'clearml.tags=[benchmark]'
```

```bash
cy-train model=fasterrcnn/resnet50_fpn ground_truth=data/ground_truth.csv \
  model.train.epochs=50 'model.train.device=[0,1]' model.train.batch=8 \
  'required_splits=[train,val,test]' clearml.project_name=detectors \
  clearml.task_name=fasterrcnn 'clearml.tags=[benchmark]'
```

Для YOLO параметры обучения задаёт группа `ultralytics`, формат рабочей копии датасета — `dataset_format=ndjson` или `flat`. Для остальных семейств — `model.train` и COCO. На нескольких GPU глобальный `model.train.batch` делится поровну между процессами. `batch=null` выбирает размер из таблицы batch size. Штатные аугментации сохраняются при `transforms=default`. Для пользовательских задайте `transforms=albumentations transforms.pipeline_file=FILE`.

Каталог обучения по умолчанию — `detect/` в каталоге запуска. Веса лежат в подкаталоге с именем задачи. Для YOLO их размещение задают `ultralytics.project` и `ultralytics.name`. Кэш рабочих копий `dataset_cache_dir` должен лежать вне каталога обучения.

| Семейство | Лучший checkpoint относительно подкаталога обучения |
| --- | --- |
| Ultralytics YOLO | `weights/best.pt` |
| DEIMv2 | `best_stg2.pth`, при отсутствии — `best_stg1.pth` |
| RF-DETR | `checkpoint_best_total.pth` |
| Faster R-CNN, FCOS | `best.pth` |

Отсутствие лучшего checkpoint завершает запуск ошибкой. DEIMv2, RF-DETR, Faster R-CNN и FCOS сохраняют в checkpoint описание модели. Соседний файл `<checkpoint>.model.json` содержит это описание и SHA-256. Сохраняйте его и `<checkpoint>.identity.json` вместе с весами.
