# Аугментации при обучении

В `cy` и `cy-train` профиль `transforms=default` сохраняет аугментации
детектора (`transforms.mode=native`). Чтобы заменить их на Albumentations,
задайте `transforms=albumentations` и путь к JSON, сохранённому через `A.save`.
Относительный путь отсчитывается от текущего каталога.

```bash
cy-train ground_truth=data/ground_truth.csv model=fcos/resnet50_fpn \
  transforms=albumentations transforms.pipeline_file=examples/augmentation/flip.json
```

## Допустимый пайплайн

Корень JSON содержит `__version__` и `transform` с корневым `Compose`.
Только этот `Compose` принимает `bbox_params`. Формат по умолчанию —
`pascal_voc`, также допустимы `coco`, `yolo` и `albumentations`.
В `label_fields` нужно одно поле класса (по умолчанию `class_labels`)
с именем, свободным от служебных имён Albumentations.

Преобразования должны быть встроенными в Albumentations, выдавать RGB и
поддерживать изображение, а пространственные — также рамки. `p` задаётся
в диапазоне [0, 1]. `Mosaic` допустим один раз, первым в корневом списке.
Доноры берутся из текущей обучающей выборки.

Финальное масштабирование, нормализацию и перевод в тензор выполняет детектор.
CY отклоняет `Normalize`, `ToTensorV2`, `ToTensor3D`, `ToFloat`, `FromFloat`,
`Lambda`, `keypoint_params`, `additional_targets`, неизвестные классы и
параметры. Проверка проходит при запуске до создания задачи. `--cfg job`
JSON не читает.

## Замена встроенных настроек

CY автоматически применяет `transform_overrides` к выбранному семейству.
При конфликте с настройкой пользователя он пишет предупреждение.

| Семейство | Что меняет профиль |
| --- | --- |
| YOLO | В `ultralytics` обнуляет `hsv_h`, `hsv_s`, `hsv_v`, `degrees`, `translate`, `scale`, `shear`, `perspective`, `flipud`, `fliplr`, `bgr`, `mosaic`, `mixup`, `cutmix`, `copy_paste`, `erasing`, `multi_scale`, `close_mosaic`. Задаёт `auto_augment: null`, `augmentations: []`. |
| DEIMv2 | Заменяет `model.train.augmentation` на `mosaic_prob: 0`, `mixup_prob: 0`, `copyblend_prob: 0`, `base_size_repeat: null`, `ops: []`. |
| RF-DETR | Задаёт в `model.train.augmentation` значения `aug_config: {}`, `augmentation_backend: torchvision`, `scale_jitter: false`, `multi_scale: off`. |
| Faster R-CNN, FCOS | Задаёт `model.train.augmentation: {}`. |

## Повторный запуск

CY сохраняет в `transforms.snapshot` содержимое пайплайна (`pipeline`),
SHA-256 канонического JSON (`sha256`) и исходный путь (`source`). При повторном
запуске и в DDP используется снимок. Изменение или удаление файла по старому
пути не меняет аугментации. Новый `pipeline_file`, отличный от `source`,
заставляет CY прочитать новый файл. Несовпадение хэша снимка останавливает запуск.
