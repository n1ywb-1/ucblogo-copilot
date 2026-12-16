#!/usr/bin/env python3
"""Tests for shared Ollama URL normalization."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from ollamaurl import normalize_ollama_url  # noqa: E402


class OllamaUrlTests(unittest.TestCase):
    """Exercise accepted hosts, proxy paths, and unsafe URL forms."""

    def test_normalizes_host_and_api_endpoint(self) -> None:
        """Preserve HTTP(S) proxy paths while removing trailing slashes."""
        cases = {
            "127.0.0.1:11434": "http://127.0.0.1:11434",
            " http://127.0.0.1:11434/ ":
                "http://127.0.0.1:11434",
            "https://proxy.example.test/ollama/api/chat/":
                "https://proxy.example.test/ollama/api/chat",
        }
        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(normalize_ollama_url(value), expected)

    def test_rejects_unsafe_or_invalid_targets(self) -> None:
        """Reject credentials, non-HTTP schemes, queries, and bad ports."""
        invalid_urls = (
            "",
            "ftp://127.0.0.1:11434",
            "http://user:pass@127.0.0.1:11434",
            "http://127.0.0.1:11434?token=secret",
            "http://127.0.0.1:11434#fragment",
            "http://127.0.0.1:notaport",
            "http://127.0.0.1:0",
            "http://127.0.0.1:65536",
        )
        for value in invalid_urls:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    normalize_ollama_url(value)


if __name__ == "__main__":
    unittest.main()
