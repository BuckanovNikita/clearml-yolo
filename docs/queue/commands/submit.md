# Постановка обучения и пайплайна в очередь

`cy-queue submit` сохраняет готовую конфигурацию в разделе текущего хоста. Выберите `--command train` для обучения или `--command pipeline` для полного пайплайна (по умолчанию). Укажите один запрос GPU:

| Запрос | Какие устройства получит задание |
| --- | --- |
| `--gpus N` | Первые N свободных устройств в порядке CUDA у worker. N — целое положительное число. При постановке очередь проверяет его по общему числу физических GPU хоста независимо от `CUDA_VISIBLE_DEVICES`. Если NVML недоступна, очередь принимает запрос и выдаёт предупреждение. |
| `--devices 0,2` | Точные устройства в указанном порядке. Уникальные неотрицательные индексы относятся к видимости CUDA в окружении **постановки**. Команда сразу сохраняет UUID. Все эти GPU должны быть видны и worker. |

Из каталога проекта с подготовленной разметкой:

```bash
cy-queue submit --gpus 1 -- ground_truth=data/ground_truth.csv
cy-queue submit --command train --devices 0,2 --label baseline -- ground_truth=data/ground_truth.csv
cy-queue submit --command train --gpus 1 --json -- -m ground_truth=data/ground_truth.csv ultralytics.epochs=10,20
```

Параметры очереди (`--json`, `--label`, `--command` и выбор GPU) указывайте перед `--` или первым переопределением Hydra. После разделителя принимаются `ключ=значение`, `-m`/`--multirun`, `--config-dir`/`--config-path` и `--config-name`. Имя основной конфигурации по умолчанию совпадает с командой.

Для sweep укажите `-m` после `--` либо `hydra.mode=MULTIRUN` в параметрах или файле конфигурации. На каждую комбинацию значений очередь создаёт отдельное задание с тем же запросом GPU и своим каталогом Hydra. Все комбинации получают один новый общий тег ClearML в дополнение к `clearml.tags`. Если хотя бы одна конфигурация не прошла проверку, ни одно задание sweep не попадёт в очередь.

Устройства фаз задаёт очередь. Удалите явные GPU из `ultralytics.device`, `ultralytics_predict.device`, `model.train.device`, `model.predict.device`, `comparison.device`, `export.device`. Фаза с явным `cpu` останется на CPU. Очередь отклоняет устаревшие `queue.*`, `autogpu.*`, `auto_gpu.*` и переопределения launcher. Не задавайте в `hydra.job.env_set` переменные `CUDA_VISIBLE_DEVICES`, `CY_HOME`, `CY_MODEL_PROCESS_OWNER`, `CY_DIRECT_MODEL_PROCESS_OWNER`, `CY_PROGRESS_FILE` и `PYTHONUNBUFFERED`. Выходные пути CY должны лежать внутри `CY_HOME` (по умолчанию текущий каталог).

`Submitted Job 17 · baseline` означает, что задание записано в конец очереди в состоянии `pending`. Имя задаёт непустой `--label`, затем учитывается `clearml.task_name`, иначе используется `Pipeline` или `Train`. Для последующих команд используйте `job-17` или полный ID из JSON. Номер сохраняется после перестановки и архивирования. Конфигурация, текущий каталог, `CY_HOME` и интерпретатор фиксируются при постановке. Изменение исходного YAML на уже поставленное задание не влияет.
