#!/usr/bin/env python3
"""Behavior tests for the local code-generation CLI."""

from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path
from typing import Callable, cast
from unittest.mock import MagicMock, patch


SCRIPT = Path(__file__).with_name("code-agent.py")
module_spec = importlib.util.spec_from_file_location(
    "code_agent_test_module",
    str(SCRIPT),
)
if module_spec is None or module_spec.loader is None:
    raise RuntimeError("Could not load code-agent.py for tests.")
code_agent_module = importlib.util.module_from_spec(module_spec)
sys.modules[module_spec.name] = code_agent_module
module_spec.loader.exec_module(code_agent_module)
namespace = code_agent_module.__dict__

normalize_ollama_url = cast(
    Callable[[str], str],
    namespace["normalize_ollama_url"],
)
resolve_ollama_endpoint = cast(
    Callable[[str, str], str],
    namespace["resolve_ollama_endpoint"],
)
extract_code_response = cast(
    Callable[[str], str],
    namespace["extract_code_response"],
)
build_generate_request = cast(
    Callable[..., dict[str, object]],
    namespace["build_generate_request"],
)
generate_with_ollama = cast(
    Callable[..., dict[str, object]],
    namespace["generate_with_ollama"],
)


class CodeAgentTests(unittest.TestCase):
    """Exercise URL handling, response cleaning, and Ollama requests."""

    def test_normalize_ollama_url_accepts_host_and_api_endpoint(self) -> None:
        """Normalize a host or API endpoint without credentials or paths."""
        self.assertEqual(
            normalize_ollama_url("127.0.0.1:11434"),
            "http://127.0.0.1:11434",
        )
        self.assertEqual(
            normalize_ollama_url("http://127.0.0.1:11434/"),
            "http://127.0.0.1:11434",
        )

    def test_normalize_ollama_url_rejects_invalid_targets(self) -> None:
        """Reject credentials, non-HTTP schemes, queries, and bad ports."""
        invalid_urls = (
            "ftp://127.0.0.1:11434",
            "http://user:pass@127.0.0.1:11434",
            "http://127.0.0.1:11434?token=secret",
            "http://127.0.0.1:notaport",
        )
        for url in invalid_urls:
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    normalize_ollama_url(url)

    def test_resolve_generate_endpoint_replaces_api_suffix(self) -> None:
        """Resolve hosts and existing API endpoints consistently."""
        self.assertEqual(
            resolve_ollama_endpoint(
                "http://127.0.0.1:11434",
                "generate",
            ),
            "http://127.0.0.1:11434/api/generate",
        )
        self.assertEqual(
            resolve_ollama_endpoint(
                "http://127.0.0.1:11434/api/chat",
                "generate",
            ),
            "http://127.0.0.1:11434/api/generate",
        )

    def test_extract_code_response_removes_one_markdown_fence(self) -> None:
        """Strip a surrounding Markdown fence and preserve code text."""
        fenced = "```javascript\nexport async function wait(ms) {}\n```"
        self.assertEqual(
            extract_code_response(fenced),
            "export async function wait(ms) {}",
        )
        self.assertEqual(
            extract_code_response("const n = 1;\n"),
            "const n = 1;",
        )

    def test_extract_code_response_rejects_empty_output(self) -> None:
        """Reject empty model output instead of printing success-shaped text."""
        self.assertEqual(extract_code_response(""), "")
        self.assertEqual(extract_code_response("```javascript\n```"), "")

    def test_build_generate_request_contains_source_contract(self) -> None:
        """Send a stateless generate request with a code-only system prompt."""
        request = build_generate_request(
            model="test-model",
            prompt="Write a small wait function.",
            language="javascript",
            runtime="Browser",
            num_ctx=4096,
            num_predict=256,
            temperature=0.05,
            top_p=0.9,
        )
        self.assertEqual(request["model"], "test-model")
        self.assertFalse(request["stream"])
        self.assertIn("source code only", str(request["system"]).lower())
        self.assertIn("javascript", str(request["system"]))
        self.assertIn("Browser", str(request["prompt"]))
        self.assertIn("Write a small wait function.", str(request["prompt"]))

    def test_generate_sends_request_and_extracts_response(self) -> None:
        """Read a complete generate response and return cleaned code."""
        response = MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = json.dumps({
            "response": "```javascript\nexport function wait() {}\n```",
            "done": True,
            "done_reason": "stop",
            "prompt_eval_count": 20,
            "eval_count": 8,
        }).encode("utf-8")

        with patch("urllib.request.Request") as request, patch(
            "urllib.request.urlopen",
            return_value=response,
        ):
            result = generate_with_ollama(
                model="test-model",
                prompt="Write wait.",
                language="javascript",
                runtime="Browser",
                ollama_url="http://127.0.0.1:11434",
                timeout_seconds=30,
                num_ctx=4096,
                num_predict=256,
                temperature=0.05,
                top_p=0.9,
            )

        request_data = json.loads(request.call_args.kwargs["data"])
        self.assertEqual(
            request_data["model"],
            "test-model",
        )
        self.assertFalse(request_data["stream"])
        self.assertEqual(
            result["code"],
            "export function wait() {}",
        )
        self.assertEqual(
            result["raw_response"],
            "```javascript\nexport function wait() {}\n```",
        )
        self.assertEqual(result["done_reason"], "stop")
        self.assertEqual(result["prompt_eval_count"], 20)
        self.assertEqual(result["eval_count"], 8)

    def test_generate_rejects_truncated_or_empty_output(self) -> None:
        """Reject length truncation and empty generate responses."""
        response = MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = json.dumps({
            "response": "partial",
            "done": True,
            "done_reason": "length",
        }).encode("utf-8")

        with patch("urllib.request.urlopen", return_value=response):
            with self.assertRaises(namespace["CodeAgentError"]):
                generate_with_ollama(
                    model="test-model",
                    prompt="Write code.",
                    language="javascript",
                    runtime="Browser",
                    ollama_url="http://127.0.0.1:11434",
                )


if __name__ == "__main__":
    unittest.main()
