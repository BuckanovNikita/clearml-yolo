"""Executable queue architecture, CY integration and deferred SDK boundaries."""

import ast
from importlib.util import find_spec
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2] / "src/cy_queue"
_LAYERS = {"core": 0, "application": 1, "adapters": 2, "entrypoints": 3}
_CY_ADAPTERS = {"clearml_yolo.scheduling.runtime", "clearml_yolo.scheduling.diagnostics"}
_CY_ENTRYPOINTS = _CY_ADAPTERS | {"clearml_yolo.scheduling.composition"}
_SDK_OWNERS = {
    "torch": {"cy_queue.adapters.runtime.gpu_probe"},
    "pynvml": {"cy_queue.adapters.runtime.gpu_resources"},
    "textual": {"cy_queue.entrypoints.queue_tui"},
    "clearml": set(),
    "ultralytics": set(),
}


def _dynamic_dependency(node: ast.Call) -> str | None:
    if not isinstance(node.func, (ast.Name, ast.Attribute)):
        return None
    function = node.func.id if isinstance(node.func, ast.Name) else node.func.attr
    if function not in {"import_module", "__import__"}:
        return None
    if not node.args or not isinstance(node.args[0], ast.Constant):
        raise ValueError("Dynamic imports need literal, reviewable targets")
    return str(node.args[0].value)


def _dependencies(source: str) -> set[str]:
    dependencies: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            dependencies.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                raise ValueError("Relative imports are not allowed")
            if node.module:
                dependencies.add(node.module)
        elif isinstance(node, ast.Call):
            if dependency := _dynamic_dependency(node):
                dependencies.add(dependency)
        elif (
            isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and node.value.startswith(("cy_queue.", "clearml_yolo.entrypoints."))
            and " " not in node.value
        ):
            # Literal subprocess -m targets remain part of the dependency contract.
            dependencies.add(node.value)
    return dependencies


def _errors(module: str, dependencies: set[str]) -> list[str]:
    layer = module.split(".")[1]
    if layer not in _LAYERS:
        return [f"Unclassified module {module}"]
    errors = []
    for dependency in dependencies:
        root = dependency.split(".")[0]
        if dependency.startswith("cy_queue."):
            target = dependency.split(".")[1]
            worker_target = (
                module == "cy_queue.adapters.queue.runtime" and dependency == "cy_queue.entrypoints.queue_run"
            )
            if target in _LAYERS and _LAYERS[target] > _LAYERS[layer] and not worker_target:
                errors.append(f"Outward dependency: {module} -> {dependency}")
        elif root == "clearml_yolo":
            permitted = _CY_ENTRYPOINTS if layer == "entrypoints" else _CY_ADAPTERS
            if layer in {"core", "application"} or dependency not in permitted:
                errors.append(f"Undocumented CY interface: {module} -> {dependency}")
        elif root in _SDK_OWNERS and module not in _SDK_OWNERS[root]:
            errors.append(f"SDK ownership: {module} -> {dependency}")
        elif layer in {"core", "application"} and root in {
            "os",
            "subprocess",
            "socket",
            "http",
            "requests",
            "hydra",
            "filelock",
        }:
            errors.append(f"Policy effect: {module} -> {dependency}")
    return errors


def test_all_modules_respect_layers_sdk_ownership_and_cy_interfaces() -> None:
    assert _ROOT.is_dir(), f"Missing queue source root: {_ROOT}"
    errors = []
    for path in _ROOT.rglob("*.py"):
        source = path.read_text()
        if path.name == "__init__.py":
            assert all(
                isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) for node in ast.parse(source).body
            ), f"Package initializer must be inert: {path}"
            continue
        module = "cy_queue." + ".".join(path.relative_to(_ROOT).with_suffix("").parts)
        errors.extend(_errors(module, _dependencies(source)))
    assert errors == []


def test_installed_cy_has_no_reverse_queue_dependency() -> None:
    spec = find_spec("clearml_yolo")
    assert spec is not None
    assert spec.origin is not None
    root = Path(spec.origin).parent
    errors = []
    for path in root.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            elif isinstance(node, ast.Call) and isinstance(node.func, (ast.Name, ast.Attribute)):
                function = node.func.id if isinstance(node.func, ast.Name) else node.func.attr
                if function not in {"import_module", "__import__"} or not node.args:
                    continue
                target = node.args[0]
                names = [target.value] if isinstance(target, ast.Constant) and isinstance(target.value, str) else []
            else:
                continue
            if any(name.split(".")[0] == "cy_queue" for name in names):
                errors.append(f"{path.relative_to(root)}:{node.lineno}")
    assert errors == []
