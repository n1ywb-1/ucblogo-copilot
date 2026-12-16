#!/usr/bin/env python3
"""Tests for the generated Ollama URL gate."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from checkollamaurl import SnippetError, check_behavior, validate_snippet


SAFE_FUNCTION = """\
def normalize_ollama_url(ollama_url: str) -> str:
    candidate = ollama_url.strip().rstrip("/")
    if "://" not in candidate:
        candidate = "http://" + candidate
    parsed = urllib.parse.urlsplit(candidate)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Ollama URL must use HTTP or HTTPS")
    if not parsed.hostname:
        raise ValueError("Ollama URL must include a valid host")
    if parsed.username or parsed.password:
        raise ValueError("Ollama URL must not include credentials")
    if parsed.query or parsed.fragment:
        raise ValueError("Ollama URL must not include query or fragment")
    try:
        port = parsed.port
    except ValueError as exc:
        raise ValueError("invalid port") from exc
    if port is not None and not 1 <= port <= 65535:
        raise ValueError("invalid port range")
    path = parsed.path.rstrip("/")
    return urllib.parse.urlunsplit(
        (parsed.scheme, parsed.netloc, path, "", "")
    )
"""


class CheckOllamaUrlTests(unittest.TestCase):
    """Exercise URL AST safety and behavior."""

    def test_accepts_exact_safe_function(self) -> None:
        """Accept the constrained URL-normalization implementation."""
        module = validate_snippet(SAFE_FUNCTION)
        check_behavior(module)

    def test_rejects_unknown_call(self) -> None:
        """Reject dynamic side effects before execution."""
        unsafe = SAFE_FUNCTION.replace(
            'candidate = ollama_url.strip().rstrip("/")',
            "candidate = marker(ollama_url)",
        )
        with self.assertRaises(SnippetError):
            validate_snippet(unsafe)


if __name__ == "__main__":
    unittest.main()
