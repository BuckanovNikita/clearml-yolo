# Инференс YOLO

`cy-predict`, `cy-val`, `cy-compare` и `cy` используют группу
`ultralytics_predict` для `YOLO.predict()`. `cy-train` только проверяет имена
параметров и `cfg=null`. Часть значений наследуется из `ultralytics` через
`${ultralytics.<ключ>}`. Свой параметр в `ultralytics_predict` заменяет эту
интерполяцию.

| Ключ | По умолчанию | Ограничения и действие CY |
| --- | --- | --- |
| `model` | `null` | В `cy-predict` и `cy-val` нужен checkpoint в `weights` или здесь. Если заданы оба, значения должны совпадать. В `cy` используется результат обучения или `weights` при `skip_train=true`. |
| `mode`, `task` | `predict`, из `ultralytics` (`detect`) | Только детекция. При обучении в `cy` допустим также `task=null`, команда подставит `detect`. |
| `source`, `data` | `null`, из `ultralytics` (`null`) | `source` должен оставаться пустым. Изображения задаёт CSV разметки. `data` передаётся в SDK. |
| `batch`, `device` | `1`, `[-1]` | Batch — положительное целое. По умолчанию Ultralytics выбирает свободную GPU. |
| `imgsz` | из `ultralytics` (`960`) | Целое или `[h,w]` с положительными размерами. При расхождении с размером обучения действует заданный размер, в журнале появляется предупреждение. |
| `conf`, `iou` | `0.001`, из `ultralytics` (`0.7`) | Пороги уверенности и NMS от 0 до 1. `iou=null` недопустим. |
| `rect`, `save`, `verbose` | `true`, `false`, `false` | Прямоугольный letterbox, сохранение изображений и подробный журнал. CY всегда отключает вывод Ultralytics и показывает свой прогресс. |
| `project`, `name` | `null`, `null` | В `cy-predict` и `cy-val` нативные файлы по умолчанию идут в `native/predict` рядом с CSV. В `cy` допустимы также абсолютный `<run_dir>/native` при явно заданном каталоге запуска и имя `predict`. |
| `classes` | из `ultralytics` (`null`) | Фильтр по индексам классов. В `cy` с обучением CY использует все классы. |

`cy-compare` сам задаёт `task`, `mode`, `source` и требует `model=null`,
`project=null`, `name=null`. Для выбора моделей и каталога используются
`baseline_model`, `candidate_model` и `output_dir`.

Из `ultralytics` также наследуются `exist_ok=false`, `compile=true`,
`channels_last=null`, `max_det=300`, `quantize=null`, `nms=true`,
`visualize=false`, `augment=false`, `agnostic_nms=false`, `save_txt=false`,
`save_conf=false`, `show_labels=true`, `show_conf=true`. Собственные значения
группы — `dnn=false`, `show=false`, `save_crop=false`, `show_boxes=true`,
`line_width=null`. Извлечение эмбеддингов (`embed`) несовместимо с записью детекций.

Рядом с CSV CY сохраняет `ultralytics_predict_requested.yaml` и
`ultralytics_predict.yaml` с запрошенными и действующими параметрами.
Следующий split получает `ultralytics_predict_1_requested.yaml` и
`ultralytics_predict_1.yaml`. При сравнении в имена входят роль модели и split.
