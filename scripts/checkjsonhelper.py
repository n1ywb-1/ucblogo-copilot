#!/usr/bin/env python3
"""Strictly validate one generated JSON-object helper snippet."""

from __future__ import annotations

import argparse
import ast
import sys
from typing import Callable, Sequence, cast


class SnippetError(ValueError):
    """One generated snippet failed its structural or behavior gate."""


def annotation_text(annotation: ast.expr) -> str:
    """Return normalized annotation source without evaluating it."""
    return ast.unparse(annotation)


def validate_snippet(source: str) -> ast.Module:
    """Validate source structure and return its parsed module."""
    try:
        module = ast.parse(source, filename="<generated-json-helper>")
    except SyntaxError as exc:
        raise SnippetError(f"Syntax error: {exc}") from exc
    node_types = "+".join(type(node).__name__ for node in module.body) or (
        "empty"
    )
    if len(module.body) != 1 or not isinstance(
        module.body[0],
        ast.FunctionDef,
    ):
        raise SnippetError(f"Snippet top-level AST: {node_types}.")
    function = module.body[0]
    if function.name != "as_object":
        raise SnippetError("Function must be named as_object.")
    if function.decorator_list:
        raise SnippetError("Function must not have decorators.")
    arguments = function.args
    if (
        len(arguments.args) != 2
        or arguments.vararg is not None
        or arguments.kwonlyargs
        or arguments.kwarg is not None
        or arguments.posonlyargs
        or arguments.defaults
        or arguments.kw_defaults
    ):
        raise SnippetError("Function must have two simple arguments.")
    expected_arguments = (("value", "object"), ("label", "str"))
    for argument, (name, annotation) in zip(
        arguments.args,
        expected_arguments,
    ):
        if argument.arg != name or argument.annotation is None:
            raise SnippetError("Function arguments are incorrect.")
        if annotation_text(argument.annotation) != annotation:
            raise SnippetError("Function argument annotations are incorrect.")
    if function.returns is None:
        raise SnippetError("Function must return dict[str, object].")
    if annotation_text(function.returns) != "dict[str, object]":
        raise SnippetError("Return annotation must be dict[str, object].")
    if len(function.body) != 2:
        raise SnippetError("Function body must contain a guard and return.")
    guard = function.body[0]
    if not isinstance(guard, ast.If):
        raise SnippetError("Function must begin with a dict guard.")
    if len(guard.body) != 1 or not isinstance(
        guard.body[0],
        ast.Raise,
    ):
        raise SnippetError("Guard must raise one ValueError.")
    raised = guard.body[0].exc
    if (
        not isinstance(raised, ast.Call)
        or not isinstance(raised.func, ast.Name)
        or raised.func.id != "ValueError"
    ):
        raise SnippetError("Guard must raise ValueError.")
    if guard.orelse:
        raise SnippetError("Guard must not have an else branch.")
    result = function.body[1]
    if not isinstance(result, ast.Return) or result.value is None:
        raise SnippetError("Function must return a normalized dictionary.")
    if not isinstance(result.value, ast.DictComp):
        raise SnippetError("Function must return a dictionary comprehension.")
    return module


def check_behavior(module: ast.Module) -> None:
    """Execute the validated helper against deterministic object shapes."""
    namespace: dict[str, object] = {}
    exec(compile(module, "<generated-json-helper>", "exec"), namespace)
    function = cast(
        Callable[[object, str], dict[str, object]],
        namespace["as_object"],
    )
    source = {"name": "seed", 7: True}
    result = function(source, "Manifest")
    if result != {"name": "seed", "7": True} or result is source:
        raise SnippetError("Valid dictionary behavior is incorrect.")
    invalid_values: tuple[object, ...] = (None, [], "object", 3)
    for invalid in invalid_values:
        try:
            function(invalid, "Manifest")
        except ValueError as exc:
            if str(exc) != "Manifest must be a JSON object.":
                raise SnippetError("ValueError message is incorrect.") from exc
        else:
            raise SnippetError("Non-dict input was accepted.")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse generated-helper gate arguments."""
    parser = argparse.ArgumentParser(
        description="Validate one generated JSON object helper.",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Validate one stdin snippet and report a process status."""
    parse_args(argv)
    try:
        module = validate_snippet(sys.stdin.read())
        check_behavior(module)
    except SnippetError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print("PASS: generated as_object snippet")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
