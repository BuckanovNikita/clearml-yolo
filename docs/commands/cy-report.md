# cy-report

Строит технический и бизнес-отчёт по завершённому сравнению. В обязательном `comparison_dir` должны находиться `comparison_manifest.json` и обе указанные в нём книги моделей. Split и роли моделей задаёт манифест. Метрики повторно не вычисляются.

```bash
cy-report comparison_dir=runs/inspection/comparison output_dir=runs/inspection/reports \
  clearml.project_name=detectors clearml.task_name=report 'clearml.tags=[benchmark]'
```

Подписи моделей берутся из книг, затем из манифеста. При расхождении команда завершается ошибкой. `baseline_label` и `candidate_label` нужны, если для соответствующей модели подписи нет в обоих источниках.

`report_config_path` принимает YAML настроек генератора, включая `min_train_count` (по умолчанию 20). Классы фильтруются по числу объектов из обучающей выборки каждой модели. Неизвестное число помечается в листах `Unknown training count` и `Report issues`. Такие классы исключаются из агрегатов с фильтром по числу объектов, отчёты сохраняются.

Команда пишет `report_dev_<split>.xlsx` и `report_business_<split>.xlsx` в `output_dir` (по умолчанию `report/` в каталоге запуска) и публикует обе книги как артефакты ClearML. В сравнении разность считается как кандидат минус baseline.

Для готовых таблиц `report_generator.v2.MetricsTable` функция `clearml_yolo.adapters.reporting.reports.build_reports_from_tables` принимает таблицы кандидата и baseline, пути обеих книг и именованные аргументы `candidate_identity`, `baseline_identity`. Она возвращает проблемы, обнаруженные в исходных счётчиках обучающих объектов.
