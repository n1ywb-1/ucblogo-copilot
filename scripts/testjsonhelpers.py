#!/usr/bin/env python3
"""Tests for shared JSON object normalization."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from jsonhelpers import as_object  # noqa: E402


class JsonHelpersTests(unittest.TestCase):
    """Exercise safe object normalization and validation."""

    def test_copies_dict_and_normalizes_keys(self) -> None:
        """Return a new string-keyed dictionary."""
        source = {"name": "seed", 7: True}

        result = as_object(source, "Manifest")

        self.assertEqual(result, {"name": "seed", "7": True})
        self.assertIsNot(result, source)

    def test_rejects_non_dict_values(self) -> None:
        """Report the caller-supplied label for invalid object shapes."""
        invalid_values: tuple[object, ...] = (None, [], "object", 3)
        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaisesRegex(
                    ValueError,
                    r"^Manifest must be a JSON object\.$",
                ):
                    as_object(value, "Manifest")


if __name__ == "__main__":
    unittest.main()
