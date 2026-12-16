#!/usr/bin/env python3
"""Strictly validate generated Ollama URL normalization."""

from __future__ import annotations

import ast
import sys
import urllib.parse
from typing import Callable, Sequence, cast


class SnippetError(ValueError):
    """One generated URL normalizer failed its gate."""


ALLOWED_NAMES = {
    "ValueError",
    "candidate",
    "exc",
    "ollama_url",
    "parsed",
    "path",
    "port",
    "str",
    "urllib",
}
ALLOWED_ATTRIBUTES = {
    "fragment",
    "hostname",
    "netloc",
    "parse",
    "password",
    "path",
    "port",
    "query",
    "rstrip",
    "scheme",
    "strip",
    "urlsplit",
    "urlunsplit",
    "username",
}


class SafeAstValidator(ast.NodeVisitor):
    """Reject generated syntax outside the URL-normalization contract."""

    def visit_Name(self, node: ast.Name) -> None:
        """Allow only fixed local names and globals."""
        if node.id not in ALLOWED_NAMES:
            raise SnippetError(f"Name {node.id!r} is not allowed.")

    def visit_Attribute(self, node: ast.Attribute) -> None:
        """Allow only URL-parser and string attributes."""
        if node.attr not in ALLOWED_ATTRIBUTES:
            raise SnippetError(f"Attribute {node.attr!r} is not allowed.")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        """Reject dynamic calls and restrict function names."""
        if isinstance(node.func, ast.Name):
            if node.func.id != "ValueError":
                raise SnippetError(f"Call {node.func.id!r} is not allowed.")
        elif not isinstance(node.func, ast.Attribute):
            raise SnippetError("Dynamic calls are not allowed.")
        self.generic_visit(node)

    def visit_Import(self, node: ast.Import) -> None:
        """Reject imports in the function snippet."""
        raise SnippetError("Imports are not allowed.")


def validate_snippet(source: str) -> ast.Module:
    """Validate one generated normalizer before executing it."""
    try:
        module = ast.parse(source, filename="<generated-ollama-url>")
    except SyntaxError as exc:
        raise SnippetError(f"Syntax error: {exc}") from exc
    if len(module.body) != 1 or not isinstance(
        module.body[0],
        ast.FunctionDef,
    ):
        raise SnippetError("Snippet must contain exactly one function.")
    function = module.body[0]
    if function.name != "normalize_ollama_url":
        raise SnippetError("Function must be named normalize_ollama_url.")
    if function.decorator_list or function.type_params:
        raise SnippetError("Function decorators and type parameters are invalid.")
    if (
        len(function.args.args) != 1
        or function.args.args[0].arg != "ollama_url"
        or function.args.args[0].annotation is None
        or ast.unparse(function.args.args[0].annotation) != "str"
        or function.returns is None
        or ast.unparse(function.returns) != "str"
    ):
        raise SnippetError("Function signature is invalid.")
    SafeAstValidator().visit(function)
    return module


def check_behavior(module: ast.Module) -> None:
    """Execute the constrained normalizer against the compatibility matrix."""
    namespace: dict[str, object] = {
        "__builtins__": {
            "ValueError": ValueError,
            "dict": dict,
        },
        "urllib": urllib,
    }
    exec(compile(module, "<generated-ollama-url>", "exec"), namespace)
    normalize = cast(
        Callable[[str], str],
        namespace["normalize_ollama_url"],
    )
    valid = {
        "127.0.0.1:11434": "http://127.0.0.1:11434",
        " http://127.0.0.1:11434/ ":
            "http://127.0.0.1:11434",
        "https://proxy.example.test/ollama/api/chat/":
            "https://proxy.example.test/ollama/api/chat",
    }
    for value, expected in valid.items():
        if normalize(value) != expected:
            raise SnippetError("Valid URL normalization is incorrect.")
    invalid = (
        "",
        "ftp://127.0.0.1:11434",
        "http://user:pass@127.0.0.1:11434",
        "http://127.0.0.1:11434?token=secret",
        "http://127.0.0.1:11434#fragment",
        "http://127.0.0.1:notaport",
        "http://127.0.0.1:0",
        "http://127.0.0.1:65536",
    )
    for value in invalid:
        try:
            normalize(value)
        except ValueError:
            continue
        raise SnippetError("Invalid URL was accepted.")


def main(argv: Sequence[str] | None = None) -> int:
    """Validate one stdin snippet and report a status."""
    if argv:
        print("ERROR: This command accepts no arguments.", file=sys.stderr)
        return 2
    try:
        module = validate_snippet(sys.stdin.read())
        check_behavior(module)
    except SnippetError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print("PASS: generated normalize_ollama_url snippet")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
