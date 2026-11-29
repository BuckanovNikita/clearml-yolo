# Файлы метрик, сравнения и отчёта

В именах файлов `<split>` обозначает выборку. Символы вне латиницы, цифр,
`-`, `_` и `~` кодируются по байтам UTF-8 как `%XX`.

## Метрики

| Файл | Содержимое |
| --- | --- |
| `metrics_best_confidences_val.csv` | Пороги, подобранные на `val`. Колонки `class_name`, `confidence`. Один файл на запуск. |
| `full_dashboard_<split>.xlsx`, `метрики_дтрк_<split>.xlsx`, `matrix_<split>.xlsx` | Полная таблица метрик по классам, таблица ДТРК и матрица ошибок. |
| `<метрика>_confidence_intervals_<split>.png` | Доверительные интервалы для `recall`, `precision`, `perebrak`, `nedobrak`. |
| `metrics_evaluation_<split>.xlsx` | Листы `summary`, `per_class`, `confusion_matrix` и `Dataset counts`. |
| `metrics_evaluation_<split>_ground_truth_matches.csv`, `metrics_evaluation_<split>_prediction_matches.csv` | Результат сопоставления для каждой строки разметки или предсказаний. |
| `metrics_evaluation_<split>_thresholds.csv`, `metrics_evaluation_<split>_methodology.csv` | Пороги (`class_name`, `confidence`) и параметры расчёта (`parameter`, `value`, значение в JSON). |
| `evaluation_<split>.json` | Машиночитаемая оценка по split, схема версии 1. |

Числа в CSV метрик сохраняются с 17 значащими цифрами.
В `evaluation_<split>.json` поля `split`, `image_names`, `thresholds`,
`methodology` и `model_identity` фиксируют выборку, пороги, настройки и модель.

- `ground_truth` и `predictions` содержат `index`, `image_name`, `label`, `box`, `confidence`, `status` (`TP`, `FP`, `FN` или `filtered`).
- `matches` связывает `gt_index` и `pred_index` с `gt_label`, `pred_label`, `confidence`, `iou` и статусом `TP`, `FP` или `FN`.
- `report` содержит классы, матрицу ошибок, PR-кривые и AP по классам (`ap50`, `ap75`, `ap50_95`).

## Сравнение

Для каждой роли (`baseline`, `candidate`) CY пишет
`<роль>_predictions_<split>_<хэш>.csv`, `full_dashboard_<роль>_<split>.xlsx`,
таблицу ДТРК, матрицу ошибок и графики с тем же суффиксом роли и split.

| Файл | Содержимое |
| --- | --- |
| `compare_workbook_<split>.xlsx` | Листы `Dataset counts` и `Сравнение`. В последнем — строка на класс и строка `Итого`. Вердикты: `улучшение`, `деградация`, `не значимо`. Пропуски обозначены `NA`. |
| `compare_workbook_<split>_excluded.csv` | Исключённые классы и причины. |
| `compare_workbook_<split>_methodology.csv` | Колонки `Параметр`, `Значение`. |
| `comparison_manifest.json` | `split`, `baseline_dashboard`, `candidate_dashboard`, `baseline_predictions`, `candidate_predictions`, `statistical_workbook`, `baseline_identity`, `candidate_identity`. Имена файлов заданы относительно каталога сравнения. |

Если при автоматическом поиске baseline отсутствует, дополнительно к файлам
кандидата CY пишет `compare_evaluation_candidate_<split>.xlsx` с листами
`Classes`, `Summary`, `Dataset counts`. Соседние CSV с суффиксами
`_thresholds.csv` и `_methodology.csv` содержат пороги, `status=skipped`,
`reason` и описание кандидата. В этом случае манифест для отчёта не создаётся.

## Отчёты

`cy-report` читает два дашборда моделей из `comparison_manifest.json`
в `comparison_dir`. В книгах `report_dev_<split>.xlsx` и
`report_business_<split>.xlsx` есть листы `Новая модель`, `Прод модель`,
`Сравнение`, `Удаленные классы`. В бизнес-отчёте добавляется `Вердикт`.
Имена листов задаёт `sheet_names` в YAML из `report_config_path`.

Для каждой модели классы отбираются по числу объектов в **её собственной**
обучающей выборке. Классы ниже `min_train_count` (по умолчанию 20) попадают
на лист исключений. Если число неизвестно, обе книги получают листы
`Unknown training count` и `Report issues`. Такие классы исключаются из
агрегатов по числу обучающих объектов, команда выдаёт предупреждение.

### Бизнес-отчёт

На листах моделей и сравнения колонки расположены в следующем порядке.
В ячейки записаны готовые значения.

| Колонки | Формат | `Среднее` по умолчанию |
| --- | --- | --- |
| `Класс` | Текст | Подпись строки |
| `tp`, `fp`, `fn` | `0` | `NA` |
| `Порог` | `0.0000` | `NA` |
| `precision`, `recall`, `f1_score` | `0.0000` | Среднее |
| `Перебраковка, %`, `Недобраковка, %` | `0.00` | Среднее |
| `Перебраковка в целях`, `Недобраковка в целях`, `Перебраковка грубо не в целях`, `Недобраковка грубо не в целях` | `0.00` | Среднее |
| `Число примеров test`, `Число примеров train`, `Число примеров val` | `0` | Сумма |

Колонка появляется, если она есть хотя бы в одном дашборде. Исключение —
`Число примеров train`, которое выводится всегда. Заголовки настраиваются
в `business.column_translations`. В `excluded_from_mean` перечислены колонки
со значением `NA` в итоговой строке. Числа примеров всегда суммируются.

Лист модели усредняет её допустимые классы. На листе `Сравнение` все разницы
считаются как кандидат минус baseline. При отсутствии любого операнда стоит
`NA`. Итог считается по общим классам (сумма разниц для числа примеров).
Цвет выделяет разницы precision, recall, F1, перебраковки и недобраковки.
Легенда и примечание под таблицами поясняют цвета и состав выборок. Строки
`Valid class counts` выводятся только в техническом отчёте.

## Число объектов и подпись модели

В книгах метрик и сравнения лист `Dataset counts` содержит `Role`, `Model`,
`Training task ID`, `Original split`, `Class`, `Annotation count` для
обучающего датасета каждой модели. Строки для `train`, `val` и `test`
присутствуют всегда. Неизвестные значения обозначены `NA`.

Под таблицами указаны роль (`model`, `baseline` или `candidate`), имя
модели и задача обучения в ClearML. Если адрес неизвестен, подпись показывает
`Training source: recorded` при известном ID или `Training source: unavailable`.
Для печати подпись повторяется в нижнем колонтитуле.

Метаданные книги хранят полную идентификацию и контрольную сумму.
Для `cy-report` сохраняйте оригиналы дашбордов: после правки или
пересохранения подпись может стать недействительной либо исчезнуть.
