# clearml-yolo

CY обучает детекторы, оценивает готовые веса и сравнивает модели в ClearML. Поддерживаются Ultralytics YOLO, DEIMv2, RF-DETR, Faster R-CNN и FCOS.

## Установка

Для Git-установки нужны Python `>=3.12.13,<3.14`, доступ по SSH к репозиториям метрик и отчётов и wheel приватного пакета `detection-dataset-contract` в `external/wheelhouse/`. [Подготовка зависимостей](docs/installation.md).

```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install --find-links external/wheelhouse "torch-hungarian==0.1.0rc0" "clearml-yolo @ git+https://github.com/BuckanovNikita/clearml-yolo"
```

## Первый запуск

Настройте доступ к ClearML. Из каталога проекта подготовьте разметку из YOLO-датасета и запустите пайплайн:

```bash
cy-ground-truth data_yaml=data/dataset.yaml output=data/ground_truth.csv clearml.project_name=detectors clearml.task_name=prepare
cy ground_truth=data/ground_truth.csv clearml.project_name=detectors clearml.task_name=baseline-v1
```

Первая команда создаёт CSV разметки. Вторая обучает модель и публикует результаты в своей задаче ClearML.

[Команды, конфигурация и форматы файлов](docs/README.md) · [Очередь GPU](docs/queue/README.md) · [Лицензии весов](docs/configuration/model.md)

**Built with DINOv3.**
