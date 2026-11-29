# Документация clearml-yolo

## Команды

| Команда | Что делает |
| --- | --- |
| [`cy`](commands/cy.md) | Обучает детектор, оценивает его, сравнивает с baseline и строит отчёт |
| [`cy-ground-truth`](commands/cy-ground-truth.md) | Преобразует YOLO-датасет в CSV разметки |
| [`cy-train`](commands/cy-train.md) | Обучает модель |
| [`cy-predict`](commands/cy-predict.md) | Получает предсказания по готовым весам |
| [`cy-val`](commands/cy-val.md) | Оценивает готовый checkpoint |
| [`cy-metrics`](commands/cy-metrics.md) | Считает метрики по CSV предсказаний |
| [`cy-compare`](commands/cy-compare.md) | Сравнивает модель-кандидат с baseline |
| [`cy-report`](commands/cy-report.md) | Строит технический и бизнес-отчёт по результатам сравнения |
| [`cy-export`](commands/cy-export.md) | Экспортирует Faster R-CNN в ONNX, собирает и проверяет движок TensorRT |
| [`cy-queue`](queue/README.md) | Ставит запуски в очередь и распределяет GPU |
| [`cy-init-config`](commands/cy-init-config.md) | Создаёт редактируемые YAML-файлы |
| [`cy-download-weights`](commands/cy-download-weights.md) | Подготавливает веса и исходники моделей |
| [`cy-batch-estimate`](commands/cy-batch-estimate.md) | Измеряет доступный batch size на GPU |
| [`cy-dedup`](commands/cy-dedup.md) | Заменяет дубликаты изображений в кэше на reflink-клоны |

Для выбора весов из реестра ClearML передайте URI модели: `weights=clearml://<model-id>`.

## Настройка и работа

- [Установка из исходников, зависимости и доступ к сервисам](installation.md)
- [Конфигурация Hydra и параметры моделей](configuration/README.md)
- [Сценарии обучения, оценки и сравнения](scenarios.md)
- [Рабочий каталог, кэш и очистка](workspace.md)
- [Результаты в ClearML и FiftyOne](publication.md)

## Форматы файлов

- [CSV разметки](formats/ground-truth.md)
- [CSV предсказаний и происхождение модели](formats/predictions.md)
- [YOLO-датасет и рабочая копия для обучения](formats/datasets.md)
- [Книги Excel](formats/workbooks.md)
- [Таблица batch size](formats/batch-table.md)

## Для разработчиков

[Термины CY](../GLOSSARY.md) · [Контракты](../DOCS.md) · [Архитектурные решения](../DECISIONS.md) · [Правила работы над проектом](../AGENTS.md)
