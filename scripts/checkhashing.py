#!/usr/bin/env python3
"""Strictly validate one generated hashing helper snippet."""

from __future__ import annotations

import argparse
import ast
import hashlib
import sys
import tempfile
from pathlib import Path
from typing import Callable, Sequence, cast


EXPECTED_DIGEST = (
    "2cf24dba5fb0a30e26e83b2ac5b9e29e"
    "1b161e5c1fa7425e73043362938b9824"
)


class SnippetError(ValueError):
    """One generated snippet failed its structural or behavior gate."""


def expression_shape(kind: str) -> ast.expr:
    """Return the only accepted return expression for one helper."""
    if kind == "bytes":
        inner = ast.Call(
            func=ast.Attribute(
                value=ast.Name(id="hashlib", ctx=ast.Load()),
                attr="sha256",
                ctx=ast.Load(),
            ),
            args=[ast.Name(id="value", ctx=ast.Load())],
            keywords=[],
        )
        return ast.Call(
            func=ast.Attribute(
                value=inner,
                attr="hexdigest",
                ctx=ast.Load(),
            ),
            args=[],
            keywords=[],
        )
    if kind == "text":
        encoded = ast.Call(
            func=ast.Attribute(
                value=ast.Name(id="value", ctx=ast.Load()),
                attr="encode",
                ctx=ast.Load(),
            ),
            args=[ast.Constant(value="utf-8")],
            keywords=[],
        )
        return ast.Call(
            func=ast.Name(id="sha256_bytes", ctx=ast.Load()),
            args=[encoded],
            keywords=[],
        )
    if kind == "file":
        file_bytes = ast.Call(
            func=ast.Attribute(
                value=ast.Name(id="path", ctx=ast.Load()),
                attr="read_bytes",
                ctx=ast.Load(),
            ),
            args=[],
            keywords=[],
        )
        return ast.Call(
            func=ast.Name(id="sha256_bytes", ctx=ast.Load()),
            args=[file_bytes],
            keywords=[],
        )
    raise SnippetError(f"Unknown helper kind: {kind}")


def is_allowed_import(node: ast.stmt, kind: str) -> bool:
    """Return whether one import is required by the selected helper."""
    if kind in {"bytes", "text", "file"} and isinstance(node, ast.Import):
        return (
            len(node.names) == 1
            and node.names[0].name == "hashlib"
            and node.names[0].asname is None
        )
    if kind == "file" and isinstance(node, ast.ImportFrom):
        return (
            node.module == "pathlib"
            and node.level == 0
            and len(node.names) == 1
            and node.names[0].name == "Path"
            and node.names[0].asname is None
        )
    return False


def has_allowed_import_prefix(nodes: list[ast.stmt], kind: str) -> bool:
    """Require the exact non-duplicate import set for one helper."""
    expected = {
        "bytes": {("import", "hashlib")},
        "text": {("import", "hashlib")},
        "file": {("import", "hashlib"), ("from", "pathlib.Path")},
    }.get(kind, set())
    actual: set[tuple[str, str]] = set()
    for node in nodes:
        if not is_allowed_import(node, kind):
            return False
        if isinstance(node, ast.Import):
            actual.add(("import", node.names[0].name))
        elif isinstance(node, ast.ImportFrom):
            actual.add(("from", f"{node.module}.{node.names[0].name}"))
    return len(nodes) == len(expected) and actual == expected


def expression_category(node: ast.expr, kind: str) -> str:
    """Classify a safe expression shape without retaining source text."""
    expected = expression_shape(kind)
    if ast.dump(node, include_attributes=False) == ast.dump(
        expected,
        include_attributes=False,
    ):
        return "delegated"
    if kind in {"text", "file"}:
        if kind == "text":
            hashed_value: ast.expr = ast.Call(
                func=ast.Attribute(
                    value=ast.Name(id="value", ctx=ast.Load()),
                    attr="encode",
                    ctx=ast.Load(),
                ),
                args=[ast.Constant(value="utf-8")],
                keywords=[],
            )
        else:
            hashed_value = ast.Call(
                func=ast.Attribute(
                    value=ast.Name(id="path", ctx=ast.Load()),
                    attr="read_bytes",
                    ctx=ast.Load(),
                ),
                args=[],
                keywords=[],
            )
        digest = ast.Call(
            func=ast.Attribute(
                value=ast.Name(id="hashlib", ctx=ast.Load()),
                attr="sha256",
                ctx=ast.Load(),
            ),
            args=[hashed_value],
            keywords=[],
        )
        direct = ast.Call(
            func=ast.Attribute(
                value=digest,
                attr="hexdigest",
                ctx=ast.Load(),
            ),
            args=[],
            keywords=[],
        )
        if ast.dump(node, include_attributes=False) == ast.dump(
            direct,
            include_attributes=False,
        ):
            return "direct_sha256"
    return "other"


def validate_snippet(source: str, kind: str) -> ast.Module:
    """Validate source structure and return its parsed module."""
    try:
        module = ast.parse(source, filename="<generated-hashing-snippet>")
    except SyntaxError as exc:
        raise SnippetError(f"Syntax error: {exc}") from exc
    names = {
        "bytes": ("sha256_bytes", "value", "bytes"),
        "text": ("sha256_text", "value", "str"),
        "file": ("sha256_file", "path", "Path"),
    }
    if kind not in names:
        raise SnippetError(f"Unknown helper kind: {kind}")
    function_name, argument_name, argument_type = names[kind]
    function_node: ast.stmt | None = None
    if module.body and isinstance(module.body[-1], ast.FunctionDef):
        imports = module.body[:-1]
        if not imports or has_allowed_import_prefix(imports, kind):
            function_node = module.body[-1]
    if not isinstance(function_node, ast.FunctionDef):
        node_types = "+".join(
            type(node).__name__
            for node in module.body
        ) or "empty"
        raise SnippetError(f"Snippet top-level AST: {node_types}.")
    function = function_node
    if function.name != function_name:
        raise SnippetError(f"Function must be named {function_name}.")
    if function.decorator_list or function.returns is None:
        raise SnippetError("Function must be undecorated and return str.")
    if not isinstance(function.returns, ast.Name):
        raise SnippetError("Return annotation must be str.")
    if function.returns.id != "str":
        raise SnippetError("Return annotation must be str.")
    arguments = function.args
    if (
        len(arguments.args) != 1
        or arguments.vararg is not None
        or arguments.kwonlyargs
        or arguments.kwarg is not None
        or arguments.posonlyargs
        or arguments.defaults
        or arguments.kw_defaults
    ):
        raise SnippetError("Function must have one simple argument.")
    argument = arguments.args[0]
    if argument.arg != argument_name or not isinstance(
        argument.annotation,
        ast.Name,
    ):
        raise SnippetError("Function argument annotation is incorrect.")
    if argument.annotation.id != argument_type:
        raise SnippetError("Function argument annotation is incorrect.")
    if len(function.body) != 1 or not isinstance(
        function.body[0],
        ast.Return,
    ):
        raise SnippetError("Function body must contain one return.")
    returned = function.body[0]
    if returned.value is None:
        raise SnippetError("Function must return a value.")
    category = expression_category(returned.value, kind)
    if category not in {
        "delegated",
        *(["direct_sha256"] if kind in {"text", "file"} else []),
    }:
        raise SnippetError(f"Return expression category: {category}.")
    return module


def sha256_bytes(value: bytes) -> str:
    """Return the reference bytes digest for generated helpers."""
    return hashlib.sha256(value).hexdigest()


def check_behavior(module: ast.Module, kind: str) -> None:
    """Execute the validated helper against one deterministic fixture."""
    namespace: dict[str, object] = {
        "hashlib": hashlib,
        "Path": Path,
        "sha256_bytes": sha256_bytes,
    }
    exec(compile(module, "<generated-hashing-snippet>", "exec"), namespace)
    function_name = {
        "bytes": "sha256_bytes",
        "text": "sha256_text",
        "file": "sha256_file",
    }[kind]
    function = cast(
        Callable[[object], str],
        namespace[function_name],
    )
    if kind == "bytes":
        actual = function(b"hello")
    elif kind == "text":
        actual = function("hello")
    else:
        with tempfile.TemporaryDirectory() as directory_name:
            path = Path(directory_name) / "hello.txt"
            path.write_bytes(b"hello")
            actual = function(path)
    if actual != EXPECTED_DIGEST:
        raise SnippetError(
            f"Behavior returned {actual!r}, expected {EXPECTED_DIGEST!r}."
        )


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse generated-snippet gate arguments."""
    parser = argparse.ArgumentParser(
        description="Validate one generated hashing helper.",
    )
    parser.add_argument(
        "kind",
        choices=("bytes", "text", "file"),
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Validate one stdin snippet and report a process status."""
    args = parse_args(argv)
    try:
        module = validate_snippet(sys.stdin.read(), args.kind)
        check_behavior(module, args.kind)
    except SnippetError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(f"PASS: generated sha256_{args.kind} snippet")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
