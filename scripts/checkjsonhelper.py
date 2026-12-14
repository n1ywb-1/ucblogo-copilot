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


def same_shape(actual: ast.AST, expected: ast.expr) -> bool:
    """Return whether two expression trees have the same safe shape."""
    return ast.dump(actual, include_attributes=False) == ast.dump(
        expected,
        include_attributes=False,
    )


def validate_guard_test(test: ast.expr) -> None:
    """Require the exact non-dictionary predicate."""
    expected = ast.UnaryOp(
        op=ast.Not(),
        operand=ast.Call(
            func=ast.Name(id="isinstance", ctx=ast.Load()),
            args=[
                ast.Name(id="value", ctx=ast.Load()),
                ast.Name(id="dict", ctx=ast.Load()),
            ],
            keywords=[],
        ),
    )
    if not same_shape(test, expected):
        raise SnippetError("Guard predicate is not allowed.")


def validate_raise(raised: ast.expr | None) -> None:
    """Require the exact fixed ValueError construction."""
    if not isinstance(raised, ast.Call):
        raise SnippetError("Guard must raise ValueError.")
    expected_message = ast.JoinedStr(values=[
        ast.FormattedValue(
            value=ast.Name(id="label", ctx=ast.Load()),
            conversion=-1,
            format_spec=None,
        ),
        ast.Constant(value=" must be a JSON object."),
    ])
    expected = ast.Call(
        func=ast.Name(id="ValueError", ctx=ast.Load()),
        args=[expected_message],
        keywords=[],
    )
    if not same_shape(raised, expected):
        raise SnippetError("ValueError construction is not allowed.")


def validate_comprehension(result: ast.DictComp) -> None:
    """Require one side-effect-free dict-items normalization."""
    if len(result.generators) != 1:
        raise SnippetError("Dictionary comprehension must have one loop.")
    generator = result.generators[0]
    if generator.is_async or generator.ifs:
        raise SnippetError("Dictionary comprehension filters are not allowed.")
    if (
        not isinstance(generator.target, ast.Tuple)
        or len(generator.target.elts) != 2
        or not all(
            isinstance(element, ast.Name)
            and isinstance(element.ctx, ast.Store)
            for element in generator.target.elts
        )
    ):
        raise SnippetError("Dictionary comprehension target is invalid.")
    key_target = cast(ast.Name, generator.target.elts[0])
    value_target = cast(ast.Name, generator.target.elts[1])
    if key_target.id == value_target.id:
        raise SnippetError("Dictionary comprehension targets must differ.")
    expected_iter = ast.Call(
        func=ast.Attribute(
            value=ast.Name(id="value", ctx=ast.Load()),
            attr="items",
            ctx=ast.Load(),
        ),
        args=[],
        keywords=[],
    )
    expected_key = ast.Call(
        func=ast.Name(id="str", ctx=ast.Load()),
        args=[ast.Name(id=key_target.id, ctx=ast.Load())],
        keywords=[],
    )
    expected_value = ast.Name(id=value_target.id, ctx=ast.Load())
    if not same_shape(generator.iter, expected_iter):
        raise SnippetError("Dictionary iterable is not allowed.")
    if not same_shape(result.key, expected_key):
        raise SnippetError("Dictionary key expression is not allowed.")
    if not same_shape(result.value, expected_value):
        raise SnippetError("Dictionary value expression is not allowed.")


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
    if function.type_params:
        raise SnippetError("Function type parameters are not allowed.")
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
    validate_guard_test(guard.test)
    raised = guard.body[0].exc
    validate_raise(raised)
    if guard.body[0].cause is not None:
        raise SnippetError("Guard raise cause is not allowed.")
    if guard.orelse:
        raise SnippetError("Guard must not have an else branch.")
    result = function.body[1]
    if not isinstance(result, ast.Return) or result.value is None:
        raise SnippetError("Function must return a normalized dictionary.")
    if not isinstance(result.value, ast.DictComp):
        raise SnippetError("Function must return a dictionary comprehension.")
    validate_comprehension(result.value)
    return module


def check_behavior(module: ast.Module) -> None:
    """Execute the validated helper against deterministic object shapes."""
    safe_builtins = {
        "ValueError": ValueError,
        "dict": dict,
        "isinstance": isinstance,
        "object": object,
        "str": str,
    }
    namespace: dict[str, object] = {"__builtins__": safe_builtins}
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
