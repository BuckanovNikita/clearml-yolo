# cy-export

Экспортирует обученный Faster R-CNN в ONNX, собирает движок TensorRT и проверяет его качество. Один вызов выполняет одну операцию. Пример для `fasterrcnn/resnet50_fpn`, GPU 0 и FP16:

```bash
common=(model=fasterrcnn/resnet50_fpn clearml.project_name=detectors 'clearml.tags=[export]')
cy-export "${common[@]}" clearml.task_name=onnx weights=weights/best.pth \
  output_dir=runs/export/onnx
cy-export "${common[@]}" clearml.task_name=build export.operation=build \
  export.device=0 export.precision=fp16 export.onnx=runs/export/onnx/model.onnx \
  output_dir=runs/export/build
cy-export "${common[@]}" clearml.task_name=verify export.operation=verify \
  export.device=0 export.precision=fp16 export.engine=runs/export/build/model.engine \
  weights=weights/best.pth ground_truth=data/ground_truth.csv output_dir=runs/export/verify
```

| `export.operation` | Вход и ограничения | Результат |
| --- | --- | --- |
| `onnx` (по умолчанию) | `weights` с описанием модели выбранного preset. Только `export.device=cpu`, `export.precision=fp32`. | `model.onnx`, `model.onnx.json` |
| `build` | `export.onnx` с метаданными, один GPU, TensorRT 10.13.0 и плагин `ROIAlign_TRT:2`. `export.precision=fp32` или `fp16`, `export.workspace_gib=4.0` по умолчанию. | `model.engine`, `model.engine.json` |
| `verify` | `export.engine` с метаданными, исходные `weights`, разметка `ground_truth`, один GPU. Точность должна совпасть с точностью сборки. | `corpus.json`, `verification.json` |

По умолчанию результаты лежат в `export/` каталога запуска. При сборке и проверке `export.metadata` позволяет явно задать файл метаданных вместо соседнего `<артефакт>.json`. CY сверяет preset и SHA-256, для движка также версии TensorRT и CUDA runtime.

**Интерфейс графа.** ONNX opset 17 принимает `images` (нормализованные RGB, float32 NCHW, холст с нулевым дополнением) и `image_sizes` (int64, размер масштабированного изображения без дополнения). Выходы — `detections` с нумерацией классов от 1 и `counts`. Подготовку входа выполняет вызывающая сторона. В граф встроены `model.predict.conf`, `iou`, `max_det` и NMS. Профили TensorRT допускают batch size 1–4, холсты от 608×960 до 736×960 и от 128×1536 до 256×1920, размеры кратны 32.

**Проверка.** `export.split` по умолчанию равен `test`, допустимы также `train` и `val`. Нужны изображения с объектами. Для сочетаний размера и batch size команда сравнивает предобработку и COCO mAP движка с исходной FP32-моделью при выключенном TF32. Для прохождения нужны положительный mAP исходной модели, хотя бы одна её детекция, хотя бы одна ненулевая метрика движка и потеря mAP не более 0.001 в FP32 или 0.005 в FP16. Движок также должен отвергнуть пробные входы вне профилей.

При завершённой проверке CY загружает оба файла в ClearML, включая результат с `passed: false`, и возвращает ошибку при непройденной проверке. Во время перебора сочетаний промежуточный `verification.json` обновляется локально после каждого сочетания.
