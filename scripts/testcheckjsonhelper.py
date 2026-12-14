#!/usr/bin/env python3
"""Tests for the generated JSON-object helper gate."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from checkjsonhelper import SnippetError, check_behavior, validate_snippet


class CheckJsonHelperTests(unittest.TestCase):
    """Exercise structure, typing, and object-normalization behavior."""

    def test_accepts_exact_object_helper(self) -> None:
        """Accept the guarded string-key normalization contract."""
        source = (
            "def as_object(value: object, label: str) -> dict[str, object]:\n"
            "    if not isinstance(value, dict):\n"
            '        raise ValueError(f"{label} must be a JSON object.")\n'
            "    return {str(key): item for key, item in value.items()}\n"
        )

        module = validate_snippet(source)
        check_behavior(module)

    def test_rejects_extra_top_level_code(self) -> None:
        """Reject prose, aliases, and imports around the helper."""
        source = (
            "import typing\n\n"
            "def as_object(value: object, label: str) -> dict[str, object]:\n"
            "    if not isinstance(value, dict):\n"
            '        raise ValueError(f"{label} must be a JSON object.")\n'
            "    return {str(key): item for key, item in value.items()}\n"
        )

        with self.assertRaises(SnippetError):
            validate_snippet(source)

    def test_rejects_side_effecting_ast_variants_before_exec(self) -> None:
        """Require the exact safe guard, raise, and comprehension contract."""
        unsafe_sources = (
            (
                "def as_object(value: object, label: str) -> "
                "dict[str, object]:\n"
                "    if not isinstance(value, dict) or marker():\n"
                '        raise ValueError(f"{label} must be a JSON object.")\n'
                "    return {str(key): item for key, item in value.items()}\n"
            ),
            (
                "def as_object(value: object, label: str) -> "
                "dict[str, object]:\n"
                "    if not isinstance(value, dict):\n"
                "        raise ValueError(marker())\n"
                "    return {str(key): item for key, item in value.items()}\n"
            ),
            (
                "def as_object(value: object, label: str) -> "
                "dict[str, object]:\n"
                "    if not isinstance(value, dict):\n"
                '        raise ValueError(f"{label} must be a JSON object.")\n'
                "    return {marker(str(key)): item "
                "for key, item in value.items()}\n"
            ),
            (
                "def as_object(value: object, label: str) -> "
                "dict[str, object]:\n"
                "    if not isinstance(value, dict):\n"
                '        raise ValueError(f"{label} must be a JSON object.")\n'
                "    return {str(key): item "
                "for key, item in marker(value).items()}\n"
            ),
        )

        for source in unsafe_sources:
            with self.subTest(source=source):
                with self.assertRaises(SnippetError):
                    validate_snippet(source)

    def test_rejects_pep695_type_parameters(self) -> None:
        """Reject function type parameters before executing generated code."""
        sources = (
            (
                "def as_object[T](value: object, label: str) -> "
                "dict[str, object]:\n"
                "    if not isinstance(value, dict):\n"
                '        raise ValueError(f"{label} must be a JSON object.")\n'
                "    return {str(key): item for key, item in value.items()}\n"
            ),
            (
                "def as_object[T: marker()](value: object, label: str) -> "
                "dict[str, object]:\n"
                "    if not isinstance(value, dict):\n"
                '        raise ValueError(f"{label} must be a JSON object.")\n'
                "    return {str(key): item for key, item in value.items()}\n"
            ),
        )

        for source in sources:
            with self.subTest(source=source):
                with self.assertRaises(SnippetError):
                    validate_snippet(source)


if __name__ == "__main__":
    unittest.main()
