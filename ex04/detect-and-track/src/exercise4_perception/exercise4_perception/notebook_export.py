"""Export functions written in notebook cells as a regular Python module."""

import ast
import importlib.util
from pathlib import Path


def export_notebook_functions(output_path, function_names, history=None):
    """Export the explicitly requested notebook functions to a Python module."""
    if not function_names:
        raise ValueError("function_names must contain at least one function name")
    if history is None:
        shell = get_ipython()  # noqa: F821 - available inside Jupyter
        history = shell.history_manager.input_hist_raw

    found = {}
    for source in reversed(list(history)):
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in function_names:
                found.setdefault(node.name, ast.get_source_segment(source, node))

    missing = [name for name in function_names if name not in found]
    if missing:
        raise RuntimeError(f"Run the function cells before exporting; missing: {', '.join(missing)}")

    destination = Path(output_path).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    module_text = "import cv2\nimport numpy as np\n\nIMPLEMENTED = True\n\n"
    module_text += "\n\n".join(found[name] for name in function_names) + "\n"
    destination.write_text(module_text, encoding="utf-8")
    return destination


def load_module_file(path):
    path = Path(path).resolve()
    spec = importlib.util.spec_from_file_location("exported_scan_algorithms", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
