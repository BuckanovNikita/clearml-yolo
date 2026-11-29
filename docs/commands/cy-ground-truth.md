# cy-ground-truth

Преобразует YOLO-датасет в CSV разметки с координатами углов в пикселях. Обязателен `data_yaml`. Если `output` не задан, результат сохраняется в `ground_truth.csv` в каталоге запуска.

```bash
cy-ground-truth data_yaml=data/dataset.yaml output=data/ground_truth.csv test_fraction=0.3 seed=42 \
  clearml.project_name=detectors clearml.task_name=prepare-data 'clearml.tags=[benchmark]'
```

Команда сохраняет существующий непустой split `test`. Если он пуст или отсутствует, переносит в него часть изображений из `val` по `test_fraction` (по умолчанию 0.5, допустимо 0 ≤ `test_fraction` < 1). Параметр `seed` по умолчанию равен 0.

Имена файлов изображений должны быть уникальны. Строка метки содержит пять полей `class cx cy w h`. Изображение без меток даёт в CSV строку с пустыми классом и координатами. Имя класса `background` зарезервировано даже для класса без объектов. Имена наподобие `yes` или `1e3` заключайте в кавычки, `nc` задавайте десятичным целым без ведущих нулей.

В задачу ClearML записываются объект конфигурации `dataset` с разрешёнными значениями YAML и артефакт `gt_csv`. Его локальная копия — `result_publication/gt_csv.csv` рядом с выходным CSV.
