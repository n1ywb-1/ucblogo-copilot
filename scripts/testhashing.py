#!/usr/bin/env python3
"""Tests for shared SHA-256 fingerprint helpers."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from hashing import sha256_bytes, sha256_file, sha256_text  # noqa: E402


class HashingTests(unittest.TestCase):
    """Exercise consistent hashing for common input forms."""

    def test_hashes_bytes_text_and_file_consistently(self) -> None:
        """Use one SHA-256 digest for bytes, UTF-8 text, and files."""
        expected = (
            "2cf24dba5fb0a30e26e83b2ac5b9e29e"
            "1b161e5c1fa7425e73043362938b9824"
        )
        with tempfile.TemporaryDirectory() as directory_name:
            path = Path(directory_name) / "hello.txt"
            path.write_bytes(b"hello")

            self.assertEqual(sha256_bytes(b"hello"), expected)
            self.assertEqual(sha256_text("hello"), expected)
            self.assertEqual(sha256_file(path), expected)


if __name__ == "__main__":
    unittest.main()
