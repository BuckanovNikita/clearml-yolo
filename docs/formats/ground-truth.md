# Разметка (ground truth)

Разметка ([ground truth](../../GLOSSARY.md#ground-truth)) — один CSV-файл со всеми рамками (bounding box) датасета, путями к изображениям и split каждого изображения. Он нужен для обучения, предсказаний, метрик, сравнения и проверки экспорта.

## Кто пишет и кто читает

- Пишет: [`cy-ground-truth`](../commands/cy-ground-truth.md) из YOLO-датасета (см. [Датасеты](datasets.md)), или вы сами.
- Читают: [`cy-train`](../commands/cy-train.md) и [`cy`](../commands/cy.md) (полная проверка, описанная ниже), [`cy-export`](../commands/cy-export.md) при проверке модели (та же проверка, но обязателен только проверяемый split), [`cy-predict`](../commands/cy-predict.md) (берёт `image_path` и `split`), [`cy-metrics`](../commands/cy-metrics.md) и [`cy-compare`](../commands/cy-compare.md) (сопоставляют предсказания по `image_name`), [`cy-val`](../commands/cy-val.md) (предсказания и метрики подряд).

Ключ `ground_truth` принимает путь к CSV или ссылку на ClearML Dataset ([ClearML dataset reference](../../GLOSSARY.md#clearml-dataset-reference)). В финализированном датасете ClearML допустимы три точных набора корневых файлов: один `dataset.csv`; комплект cveta2 из `dataset.csv`, `dataset.yaml` и `tasks.yaml`; тот же комплект с `sources.tar.gz`. В обоих комплектах в `dataset.yaml` обязательно поле верхнего уровня `schema_version: 1` (целое число). CY запрашивает только CSV и метаданные версии. Изображения должны быть доступны на машине запуска. CSV из датасета ClearML скачивается в локальный кэш, и относительный `image_path` отсчитывается от каталога этой копии, поэтому в таком CSV указывайте абсолютные пути к изображениям. Для локального пути команда пишет предупреждение `Using local ground-truth CSV ...; prefer a ClearML dataset reference for versioned annotations.`

В первом примере укажите ID датасета в переменной `DATASET_ID`, во втором датасет выбирается по имени и версии:

```bash
cy-train "ground_truth={dataset_id:${DATASET_ID}}"
cy-train 'ground_truth={project_name:my-project,name:my-dataset,version:"1.0.0"}'
```

`dataset_id` нельзя совмещать с `project_name`, `name` и `version`; без `dataset_id` нужны и `project_name`, и `name`. Без `version` ClearML выбирает версию сам, и следующий запуск может получить другую. Какой датасет был выбран (ID, проект, имя, версия и SHA-256 CSV), команда записывает в задачу ClearML (task) как `ground_truth_source`.

## Колонки

Файл в UTF-8 (BOM допускается), первая строка — заголовок. Порядок колонок в файле не важен, лишние колонки не мешают.

| Колонка | Тип | Правила |
| --- | --- | --- |
| `image_name` | строка | Обязательна, не пустая. Должна совпадать с именем файла из `image_path` (последний компонент пути после раскрытия символических ссылок: для ссылки это имя файла, на который она указывает). По ней сопоставляются разметка и [предсказания](predictions.md) |
| `instance_label` | строка | Имя класса. Пусто только в строке изображения без объектов ([image without objects](../../GLOSSARY.md#image-without-objects), см. ниже). Значение `background` зарезервировано. Совпадение точное, регистр и пробелы важны: `Background` и `background ` допустимы. Где отклоняется такая строка, см. [ниже](#зарезервированное-имя-класса) |
| `bbox_x_tl` | число | Левая граница рамки в пикселях |
| `bbox_y_tl` | число | Верхняя граница рамки в пикселях |
| `bbox_x_br` | число | Правая граница рамки в пикселях, больше `bbox_x_tl` |
| `bbox_y_br` | число | Нижняя граница рамки в пикселях, больше `bbox_y_tl` |
| `image_path` | строка | Обязательна, не пустая. Абсолютный путь или путь относительно каталога, в котором лежит CSV (не текущего каталога). `~` раскрывается |
| `split` | строка | Обязательна: `train`, `val` или `test` |
| `source_row_id` | строка | Необязательна. Если есть, служит идентификатором строки в таблицах результатов метрик; значения должны быть уникальными и не пустыми. Без неё CY нумерует строки сам |

Текстовые колонки читаются буквально: `NA`, `None`, `nan` или `001` остаются строками, а пропуском считается только пустая ячейка.

Координаты — абсолютные пиксели, начало в левом верхнем углу изображения. Рамка должна лежать внутри изображения: `0 <= bbox_x_tl < bbox_x_br <= ширина`, `0 <= bbox_y_tl < bbox_y_br <= высота`.

## Изображение без объектов

Изображение без объектов записывается одной строкой, в которой `instance_label` и все четыре координаты пусты, а `image_name`, `image_path` и `split` заполнены:

```csv
b.jpg,images/train/b.jpg,,,,,,train
```

Такая строка оставляет изображение в датасете: при обучении оно получает пустой файл разметки, при метриках остаётся в числе оцениваемых изображений. `cy-ground-truth` пишет такую строку для каждого изображения, у которого нет файла разметки или он пуст. У одного изображения может быть только одна такая строка, и её нельзя смешивать со строками рамок того же изображения.

## Зарезервированное имя класса

[`cy-ground-truth`](../commands/cy-ground-truth.md) отклоняет класс `background` ещё при чтении имён классов YOLO-датасета, до записи CSV.

При чтении исходного CSV все команды проверяют каждую строку по формату v1, включая split, которые не выбраны для запуска. Значение `background` в `instance_label` останавливает чтение с ошибкой `invalid ground-truth CSV: CSV row 2: reserved label 'background'`. Для изображения без объектов оставьте имя класса и координаты пустыми.

## Правила split

- Каждое изображение принадлежит ровно одному split: все строки одного `image_name` и одного пути должны иметь одинаковый `split`.
- Одно `image_name` не может указывать на два разных файла, и один файл не может иметь два разных `image_name`.
- Обучение требует изображений в `train` и `val` (и в других split из ключа `required_splits`, если он задан) и хотя бы одной корректной рамки в `train`.
- Метрики подбирают пороги уверенности (confidence threshold) на `val`, поэтому `val` нужен и для `cy-metrics`. Каждый split из ключа `splits` должен присутствовать в файле.

## Пример

Файл `data/ground_truth.csv`, изображения лежат в `data/images/`:

```csv
image_name,image_path,instance_label,bbox_x_tl,bbox_y_tl,bbox_x_br,bbox_y_br,split
a.jpg,images/train/a.jpg,car,240,120,400,360,train
a.jpg,images/train/a.jpg,person,0,0,160,120,train
b.jpg,images/train/b.jpg,,,,,,train
d.jpg,images/val/d.jpg,car,240,120,400,360,val
c.jpg,images/test/c.jpg,car,240,120,400,360,test
```

## Как проверяется файл при обучении

`cy-train`, этап ([stage](../../GLOSSARY.md#stage)) обучения `cy` и проверка модели в `cy-export` проверяют файл целиком до начала работы:

1. Заголовок: нет повторяющихся колонок, есть все колонки, кроме `source_row_id`.
2. Каждая строка: `image_name` и `image_path` не пусты, `split` допустим, `image_name` совпадает с именем файла.
3. Принадлежность изображений split и повторяющиеся строки изображений без объектов.
4. Нет строки с `instance_label`, равным `background` (точное совпадение, регистр важен).
5. Нет изображения, у которого строка изображения без объектов смешана с рамками.
6. Каждое изображение открывается. Допустимые расширения: `avif`, `bmp`, `dng`, `heic`, `heif`, `jp2`, `jpeg`, `jpg`, `mpo`, `png`, `tif`, `tiff`, `webp`. Обе стороны не меньше 10 пикселей. Для JPEG с поворотом в EXIF (значения 6 и 8) ширина и высота меняются местами.
7. Каждая рамка проверяется по размерам изображения.

При загрузке исходного CSV команда сначала проверяет формат v1. Неполные, нечисловые, бесконечные, отрицательные координаты и рамки нулевой или отрицательной площади приводят к ошибке входного файла. Последующая проверка размеров открытого изображения применяется к прошедшим входную проверку рамкам. При подготовке рабочей копии рамка за границей изображения не останавливает обучение: она отбрасывается, а в лог пишется `Invalid bounding boxes dropped: N`. Список отброшенных рамок с номерами строк попадает в `preparation.json` (см. [Датасеты](datasets.md)). Если в классе не осталось ни одной рамки в `train`, команда пишет предупреждение `Class 'car' has no valid training examples`.

При обучении рабочая копия датасета ([prepared dataset copy](../../GLOSSARY.md#prepared-dataset-copy)) привязана к содержимому CSV (см. [Датасеты](datasets.md)). После проверки исходного CSV по v1 повторный запуск берёт готовую копию. В ней проверяется наличие изображений в обязательных split и то, что среди классов копии нет `background`. Копию с таким классом могла собрать версия CY, которая ещё не отклоняла это имя. Если исходный CSV прошёл проверку, а копия содержит зарезервированный класс, команда сообщает об ошибке кэша и сохраняет копию для диагностики.

## Ошибки

Сообщения при обучении начинаются с полного пути к CSV; ниже он заменён на `data/ground_truth.csv`. Номер строки считается вместе с заголовком: первая строка данных — `row 2`.

| Сообщение | Причина |
| --- | --- |
| `invalid ground-truth CSV: missing required columns: ['split']` | Отсутствует обязательная колонка |
| `invalid ground-truth CSV: duplicate CSV headers: ['split']` | Заголовок повторяется |
| `invalid ground-truth CSV: CSV contains no data rows` | В файле только заголовок |
| `CSV row 2: missing image name or path` | Пустая ячейка имени или пути |
| `CSV row 2: invalid final split 'dev'` | Недопустимый split |
| `CSV row 2: image name 'x.jpg' differs from basename 'a.jpg'` | Имя не совпадает с именем файла |
| `CSV row 5: conflicting path or split for 'a.jpg'` | Одно имя указывает на разные пути или split |
| `CSV row 2: reserved label 'background'` | Зарезервированное имя класса |
| `CSV row 5: duplicate annotation or background for 'a.jpg'` | Повтор строки изображения без объектов или численно одинаковой рамки того же класса |
| `CSV row 5: mixed annotation and background for 'b.jpg'` | У изображения есть и строка без объектов, и рамки |
| `data/ground_truth.csv: image 'z.jpg' at /workspace/project/data/images/train/z.jpg cannot be read` | Файл изображения отсутствует или повреждён |
| `data/ground_truth.csv: image 'a.gif' has unsupported extension '.gif'; supported extensions: ...` | Расширение не из списка |
| `data/ground_truth.csv: image 'a.png' decodes as unsupported format 'gif'` | Содержимое файла не соответствует ни одному допустимому формату |
| `data/ground_truth.csv: image 'a.jpg' is 8 x 8 pixels; both dimensions must be at least 10 pixels` | Изображение слишком маленькое |
| `data/ground_truth.csv: required split(s) contain no images: val` | Нет изображений в обязательном split |
| `data/ground_truth.csv: at least one valid training box is required` | В `train` не осталось ни одной корректной рамки |
| `Unsupported required split(s): dev; expected train, val, or test` | В `required_splits` указан недопустимый split |
| `Dataset cache entry records the reserved class label 'background': <каталог>` | Среди классов рабочей копии есть `background`, но в CSV строки с этим именем не нашлось. Такая копия повреждена; удалите её подкаталог |
| `Cached dataset required split(s) contain no images: test` | Рабочая копия датасета для этого CSV уже есть, но в ней нет изображений split из `required_splits` |

При загрузке разметки из датасета ClearML:

| Сообщение | Причина |
| --- | --- |
| `Ground-truth ClearML dataset must be finalized` | Датасет не финализирован |
| `Missing or unsupported dataset schema_version` | В метаданных пакета отсутствует целочисленная версия 1 |
| `Unsupported dataset inventory` | Состав датасета отличается от допустимых наборов файлов |

При предсказании, метриках и сравнении:

| Сообщение | Причина |
| --- | --- |
| `No ground-truth rows for splits ['test']` | В файле нет строк запрошенного split |
| `No ground-truth rows for calibration split 'val'` | В файле нет `val` (`cy-metrics`) |
| `source_row_id must be unique and nonmissing` | Повтор или пропуск в `source_row_id` |
| `Ground truth contains no labelled objects to evaluate` | Ни в разметке, ни в предсказаниях нет ни одного класса |

## См. также

- [Предсказания](predictions.md)
- [Датасеты](datasets.md)
- [`cy-ground-truth`](../commands/cy-ground-truth.md)
