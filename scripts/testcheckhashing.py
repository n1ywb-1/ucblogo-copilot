#!/usr/bin/env python3
"""Tests for the generated hashing-snippet gate."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from checkhashing import (  # noqa: E402
    SnippetError,
    check_behavior,
    validate_snippet,
)


class CheckHashingTests(unittest.TestCase):
    """Exercise safe imports, structure, and helper behavior."""

    def test_accepts_path_import_and_file_helper(self) -> None:
        """Allow only the imports required by the shared hashing module."""
        source = (
            "import hashlib\n"
            "from pathlib import Path\n\n"
            "def sha256_file(path: Path) -> str:\n"
            "    return sha256_bytes(path.read_bytes())\n"
        )

        module = validate_snippet(source, "file")
        check_behavior(module, "file")

    def test_accepts_hashlib_import_and_text_helper(self) -> None:
        """Allow the shared module import around a text helper."""
        source = (
            "import hashlib\n\n"
            "def sha256_text(value: str) -> str:\n"
            '    return sha256_bytes(value.encode("utf-8"))\n'
        )

        module = validate_snippet(source, "text")
        check_behavior(module, "text")

    def test_rejects_unrelated_import(self) -> None:
        """Do not admit imports outside the helper contract."""
        source = (
            "import os\n\n"
            "def sha256_file(path: Path) -> str:\n"
            "    return sha256_bytes(path.read_bytes())\n"
        )

        with self.assertRaises(SnippetError):
            validate_snippet(source, "file")

    def test_accepts_direct_sha256_file_helper(self) -> None:
        """Allow behaviorally correct direct hashing through the safe API."""
        source = (
            "import hashlib\n"
            "from pathlib import Path\n\n"
            "def sha256_file(path: Path) -> str:\n"
            "    return hashlib.sha256(path.read_bytes()).hexdigest()\n"
        )

        module = validate_snippet(source, "file")
        check_behavior(module, "file")

    def test_accepts_direct_sha256_text_helper(self) -> None:
        """Allow behaviorally correct direct UTF-8 hashing."""
        source = (
            "import hashlib\n\n"
            "def sha256_text(value: str) -> str:\n"
            '    return hashlib.sha256(value.encode("utf-8")).hexdigest()\n'
        )

        module = validate_snippet(source, "text")
        check_behavior(module, "text")

    def test_rejects_other_file_expression(self) -> None:
        """Reject behaviorally unproven file expressions."""
        source = (
            "from pathlib import Path\n\n"
            "def sha256_file(path: Path) -> str:\n"
            "    return sha256_bytes(str(path).encode('utf-8'))\n"
        )

        with self.assertRaises(SnippetError):
            validate_snippet(source, "file")


if __name__ == "__main__":
    unittest.main()
