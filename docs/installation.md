# Установка из исходников и окружение

## Подготовка окружения

Для установки из клона нужен доступ на чтение по SSH к `Wasilkas/digital-metrics` и `Wasilkas/report-generator`. Установщик берёт релизы `v0.7.0` и `v0.3.0` соответственно, а при `--locked` использует зафиксированные коммиты.

Для приватного релиза `BuckanovNikita/detection-dataset-contract` авторизуйте `gh` или положите оригинальный `detection_dataset_contract-1.0.0-py3-none-any.whl` в `external/wheelhouse/`. Из корня клона выполните:

```bash
uvx --from go-task-bin task local-deps
uv sync --locked
uv run --frozen --no-sync cy --help
```

Первая команда при необходимости скачивает приватный wheel, проверяет его SHA-256 и создаёт `uv.toml` с `find-links = ["external/wheelhouse"]`. Если файл уже есть, добавьте путь в него сами. Установка включает все семейства моделей и очередь. Версия `timm` привязана к релизу весов. Для работы на GPU нужен драйвер, для сборки и проверки движка — TensorRT. На Linux запуск дочерних процессов требует поддержки pidfd ядром и Python.

## Доступ к сервисам

| Сервис | Настройки |
| --- | --- |
| ClearML | SDK читает `~/clearml.conf` или файл из `CLEARML_CONFIG_FILE`. Для настройки через окружение задайте `CLEARML_API_HOST`, `CLEARML_API_ACCESS_KEY`, `CLEARML_API_SECRET_KEY`. |
| FiftyOne | Подключение к базе берётся из конфигурации FiftyOne или `FIFTYONE_DATABASE_URI`. |
| Hugging Face | Токен берётся из `HF_TOKEN` или `HUGGING_FACE_HUB_TOKEN`, затем из файла по `HF_TOKEN_PATH` или стандартного каталога токенов Hugging Face. При сбое зеркала `HF_ENDPOINT` CY повторяет запрос к основному сервису без токена. |
| GitHub Releases | `GHR` — корень файлового зеркала. CY сохраняет путь архива относительно хоста и при ошибке пробует исходный адрес. |
| Исходники DEIMv2 | `GH` — корень VCS-репозитория Artifactory. Последний сегмент пути задаёт ключ репозитория для `downloadCommit`. |

Для зеркала задайте учётные данные хоста в `~/.netrc`. Прокси берутся из `HTTP_PROXY` и `HTTPS_PROXY`; сертификаты — из `SSL_CERT_FILE`, затем `REQUESTS_CA_BUNDLE` или `CURL_CA_BUNDLE`. Лимит одной попытки скачивания архива задаёт `CY_WEIGHTS_DOWNLOAD_TIMEOUT` в секундах (по умолчанию 1800, положительное конечное число).

## Диагностика запуска

- `CY_PROGRESS_FILE` — путь внутри `CY_HOME` для JSON с текущим прогрессом.
- `LOGURU_LEVEL` — минимальный уровень сообщений (по умолчанию `DEBUG`). Уровень `TRACE` добавляет начало и исход каждой операции, текущую операцию раз в 30 секунд и изменившийся снимок стеков не чаще раза в минуту.
- `HYDRA_FULL_ERROR=1` выводит полный стек ошибки Hydra.
