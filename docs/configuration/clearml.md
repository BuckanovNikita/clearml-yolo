# Настройки задачи ClearML

Группа `clearml` общая для всех команд Hydra.

| Ключ | По умолчанию | Назначение |
| --- | --- | --- |
| `project_name` | `clearml-yolo` | Проект ClearML, входит в путь под `CY_HOME/runs/`. |
| `task_name` | `yolo-run` | Базовое имя задачи. |
| `task_type` | `training` | Тип задачи из SDK ClearML, например `training`, `testing`, `inference` или `data_processing`. |
| `tags` | `[]` | Теги задачи, список строк. |
| `output_uri` | `true` | Хранилище артефактов и моделей. `true` выбирает хранилище из настроек SDK. Можно указать непустую строку URI. |
