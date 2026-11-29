# Обучение YOLO

`cy-train` и `cy` передают группу `ultralytics` в `YOLO.train()`. В `cy`
проверяется полная конфигурация обучения даже при `skip_train=true`.
`cy-predict`, `cy-val` и `cy-compare` используют наследуемые значения этой
группы при инференсе.

## Настройки CY

| Параметр | Значение по умолчанию и ограничения |
| --- | --- |
| `model` | `yolo11n.pt`. Имя весов или путь к checkpoint либо YAML архитектуры детектора. Пустое значение недопустимо. |
| `task`, `mode` | `detect`, `train`. |
| `imgsz`, `batch` | `960`, `16`. Для batch допустимы положительное целое, `-1` (AutoBatch), доля памяти (0, 1) или `null` для таблицы batch size. При `null` CY также подставляет список выбранных GPU. |
| `device`, `workers` | `null`, `8`. Нативный выбор устройства, включая индексы, список GPU, `cpu`, `mps` и `-1` для автоматического выбора свободной GPU. |
| `compile`, `channels_last` | `true`, `null`. Для `compile` допустимы также `false` и строка режима. |
| `iou`, `nms` | `0.7`, `true`. CY фиксирует значение IoU независимо от версии Ultralytics и отклоняет `iou=null`. |
| `resume` | Только `false`. Для дообучения укажите checkpoint в `model`. |
| `amp` | `true`. Допустимы `true`/`fp16`, `bf16`, `false`/`fp32`. |

При обучении по CSV состав выборки и классы определяет разметка. CY
подставляет `data=<рабочая копия датасета>`, `classes=null`, `single_cls=false`,
`fraction=1.0`, `cls_remap=false` и `split=val`. Каждую замену пишет в журнал.

В `cy-train` по умолчанию `project=null` направляет результаты в `detect/`
каталога запуска, `name=null` даёт безопасное имя задачи. Для `cy` допустимы
`project=null` или абсолютный `<run_dir>/detect` при явно заданном каталоге
запуска, `name=null` или `train`. Все пути записи должны быть под `CY_HOME`.
`save_dir` в `cy` запрещён даже при `null`, в `cy-train` игнорируется.
`exist_ok=false` сохраняет нативную нумерацию занятых каталогов.

Запрошенные параметры сохраняются в `<project>/.configs/<name>/ultralytics_requested.yaml`,
действующие — в `ultralytics.yaml` каталога обучения.

## Нативные параметры

Ниже значения собранной группы до подстановки параметров разметки.
Для просмотра конфигурации своей версии используйте `cy-train --cfg job`.

| Область | Параметры и значения по умолчанию |
| --- | --- |
| Длительность и сохранение | `epochs=100`, `time=null` (лимит в часах), `patience=100`, `save=true`, `save_period=-1`, `cache=false` |
| Оптимизация | `pretrained=true`, `optimizer=auto`, `lr0=0.01`, `lrf=0.01` (конечный LR = lr0 × lrf), `cos_lr=false`, `momentum=0.937`, `weight_decay=0.0005`, `nbs=64`, `freeze=null` |
| Разогрев | `warmup_epochs=3.0`, `warmup_momentum=0.8`, `warmup_bias_lr=0.1` |
| Функция потерь | `box=7.5`, `cls=0.5`, `cls_pw=0.0`, `dfl=1.5`, `dis=6.0`, `distill_model=null` |
| Состав данных | `data=null`, `classes=null`, `single_cls=false`, `fraction=1.0`, `cls_remap=true`, `rect=false`, `multi_scale=0.0` |
| Воспроизводимость и журнал | `seed=0`, `deterministic=true`, `verbose=true`, `plots=true`, `profile=false` |
| Валидация и постобработка | `val=true`, `split=val`, `conf=null`, `max_det=300`, `quantize=null`, `save_json=false`, `visualize=false`, `augment=false`, `agnostic_nms=false` |
| Сохранение детекций | `save_txt=false`, `save_conf=false`, `show_labels=true`, `show_conf=true` |
| Цвет | `hsv_h=0.015`, `hsv_s=0.7`, `hsv_v=0.4`, `bgr=0.0` |
| Геометрия | `degrees=0.0`, `translate=0.1`, `scale=0.5`, `shear=0.0`, `perspective=0.0`, `flipud=0.0`, `fliplr=0.5` |
| Смешивание | `mosaic=1.0`, `close_mosaic=10`, `mixup=0.0`, `cutmix=0.0` |

CY классифицирует параметры установленного Ultralytics по этапам. Известный
параметр вне своего этапа отбрасывается, в том числе `tile` и `tile_overlap`
для обоих этапов. Детектор обрабатывает изображение целиком. Через `+` можно
добавить нативный ключ, отсутствующий в собранной группе. Неизвестный ключ
и `cfg`, отличный от `null`, отклоняются. `augmentations` принимает список
Albumentations для нативного загрузчика.

Если установленный Ultralytics добавил ещё не классифицированный ключ,
команды Hydra и `cy-init-config` завершаются с `Unclassified Ultralytics parameters`.
`cy-batch-estimate` с YOLO обнаруживает это после опроса GPU, до измерений
(код 2).
