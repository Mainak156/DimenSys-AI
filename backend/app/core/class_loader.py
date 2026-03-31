from __future__ import annotations

import importlib
from typing import Any, Type


def load_class(class_path: str) -> Type[Any]:
    """
    Load a class from a fully-qualified Python path:
      "some.module.ClassName"
    """
    if not class_path or "." not in class_path:
        raise ValueError(f"Invalid class_path: {class_path!r}")

    module_path, _, class_name = class_path.rpartition(".")
    if not module_path or not class_name:
        raise ValueError(f"Invalid class_path: {class_path!r}")

    module = importlib.import_module(module_path)
    cls = getattr(module, class_name)
    return cls

