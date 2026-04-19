# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""
Code Discovery — Analyze Python source files to find testable entities.

Usage:
    python discover.py <source_path>

Options:
    --include-private   Include private functions/methods (default: skip)
    --help              Show this help message

Output:
    JSON listing of modules, functions, classes, and their signatures.

Examples:
    python discover.py app/
    python discover.py app/models.py
    python discover.py app/ --include-private
"""

import argparse
import ast
import json
import sys
from pathlib import Path
from typing import Optional


def analyze_file(file_path: str, include_private: bool = False) -> dict:
    """Analyze a single Python file and extract testable entities."""
    path = Path(file_path)
    try:
        source = path.read_text()
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as e:
        return {"file": str(path), "error": f"Syntax error: {e}"}
    except Exception as e:
        return {"file": str(path), "error": str(e)}

    module_info = {
        "file": str(path),
        "module": path.stem,
        "docstring": ast.get_docstring(tree),
        "imports": [],
        "functions": [],
        "classes": [],
        "is_fastapi": False,
    }

    # Extract imports
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                module_info["imports"].append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            module_name = node.module or ""
            for alias in node.names:
                module_info["imports"].append(f"{module_name}.{alias.name}")

    # Detect FastAPI
    fastapi_imports = [i for i in module_info["imports"] if "fastapi" in i.lower()]
    module_info["is_fastapi"] = len(fastapi_imports) > 0

    # Extract top-level functions
    for node in ast.iter_child_nodes(tree):
        if isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef):
            if not include_private and node.name.startswith("_"):
                continue
            func_info = _extract_function(node)
            func_info["is_async"] = isinstance(node, ast.AsyncFunctionDef)
            module_info["functions"].append(func_info)

        elif isinstance(node, ast.ClassDef):
            if not include_private and node.name.startswith("_"):
                continue
            class_info = _extract_class(node, include_private)
            module_info["classes"].append(class_info)

    return module_info


def _extract_function(node) -> dict:
    """Extract function info from an AST node."""
    args = []
    for arg in node.args.args:
        arg_info = {"name": arg.arg}
        if arg.annotation:
            try:
                arg_info["type"] = ast.unparse(arg.annotation)
            except Exception:
                arg_info["type"] = "unknown"
        args.append(arg_info)

    # Extract return type
    return_type = None
    if node.returns:
        try:
            return_type = ast.unparse(node.returns)
        except Exception:
            pass

    # Check for decorators (e.g., @router.get, @app.post)
    decorators = []
    for dec in node.decorator_list:
        try:
            decorators.append(ast.unparse(dec))
        except Exception:
            decorators.append("unknown")

    return {
        "name": node.name,
        "args": args,
        "return_type": return_type,
        "docstring": ast.get_docstring(node),
        "decorators": decorators,
        "line": node.lineno,
    }


def _extract_class(node: ast.ClassDef, include_private: bool) -> dict:
    """Extract class info from an AST node."""
    bases = []
    for base in node.bases:
        try:
            bases.append(ast.unparse(base))
        except Exception:
            bases.append("unknown")

    methods = []
    for item in node.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if not include_private and item.name.startswith("_") and item.name != "__init__":
                continue
            method_info = _extract_function(item)
            method_info["is_async"] = isinstance(item, ast.AsyncFunctionDef)
            methods.append(method_info)

    return {
        "name": node.name,
        "bases": bases,
        "docstring": ast.get_docstring(node),
        "methods": methods,
        "line": node.lineno,
    }


def discover(source_path: str, include_private: bool = False) -> dict:
    """Discover all testable entities in a path (file or directory)."""
    path = Path(source_path)

    if not path.exists():
        print(f"Error: Path not found: {source_path}", file=sys.stderr)
        sys.exit(1)

    modules = []
    if path.is_file() and path.suffix == ".py":
        modules.append(analyze_file(str(path), include_private))
    elif path.is_dir():
        for py_file in sorted(path.rglob("*.py")):
            if py_file.name.startswith("test_") or py_file.name == "conftest.py":
                continue
            modules.append(analyze_file(str(py_file), include_private))
    else:
        print(f"Error: '{source_path}' is not a Python file or directory", file=sys.stderr)
        sys.exit(1)

    # Summary
    total_funcs = sum(len(m.get("functions", [])) for m in modules)
    total_classes = sum(len(m.get("classes", [])) for m in modules)
    total_methods = sum(
        len(c.get("methods", []))
        for m in modules
        for c in m.get("classes", [])
    )
    has_fastapi = any(m.get("is_fastapi", False) for m in modules)

    return {
        "source_path": str(path),
        "summary": {
            "modules": len(modules),
            "functions": total_funcs,
            "classes": total_classes,
            "methods": total_methods,
            "has_fastapi": has_fastapi,
        },
        "modules": modules,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Discover testable Python entities (functions, classes, methods)."
    )
    parser.add_argument("source_path", help="Path to Python file or directory")
    parser.add_argument(
        "--include-private", action="store_true",
        help="Include private functions and methods"
    )

    args = parser.parse_args()
    result = discover(args.source_path, args.include_private)
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
