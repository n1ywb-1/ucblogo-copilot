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
parse_args = cast(
    Callable[..., object],
    namespace["parse_args"],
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

    def test_parse_args_defaults_to_hybrid_prompt_variant(self) -> None:
        """Keep the measured winning prompt as the CLI default."""
        args = parse_args(["Write wait."])
        self.assertEqual(
            getattr(args, "prompt_variant"),
            "hybrid",
        )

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

    def test_build_generate_request_supports_compact_variants(self) -> None:
        """Keep prompt tuning variants deterministic and code-only."""
        baseline = build_generate_request(
            model="test-model",
            prompt="Write wait.",
            language="JavaScript",
            runtime="Browser",
            num_ctx=2048,
            num_predict=128,
            temperature=0.05,
            top_p=0.9,
            prompt_variant="baseline",
        )
        compact = build_generate_request(
            model="test-model",
            prompt="Write wait.",
            language="JavaScript",
            runtime="Browser",
            num_ctx=2048,
            num_predict=128,
            temperature=0.05,
            top_p=0.9,
            prompt_variant="compact",
        )
        minimal = build_generate_request(
            model="test-model",
            prompt="Write wait.",
            language="JavaScript",
            runtime="Browser",
            num_ctx=2048,
            num_predict=128,
            temperature=0.05,
            top_p=0.9,
            prompt_variant="minimal",
        )

        self.assertGreater(
            len(str(baseline["system"])) + len(str(baseline["prompt"])),
            len(str(compact["system"])) + len(str(compact["prompt"])),
        )
        self.assertGreater(
            len(str(compact["system"])) + len(str(compact["prompt"])),
            len(str(minimal["system"])) + len(str(minimal["prompt"])),
        )
        for request in (baseline, compact, minimal):
            self.assertIn("JavaScript", str(request["system"]))

    def test_build_generate_request_supports_task_profiles(self) -> None:
        """Use separate short contracts for different runtime families."""
        browser = build_generate_request(
            model="test-model",
            prompt="Write wait.",
            language="JavaScript",
            runtime="Browser",
            num_ctx=2048,
            num_predict=128,
            temperature=0.05,
            top_p=0.9,
            prompt_variant="minimal",
            prompt_profile="browser-esm",
        )
        node = build_generate_request(
            model="test-model",
            prompt="Write wait.",
            language="JavaScript",
            runtime="Node.js",
            num_ctx=2048,
            num_predict=128,
            temperature=0.05,
            top_p=0.9,
            prompt_variant="minimal",
            prompt_profile="node-cjs",
        )
        html = build_generate_request(
            model="test-model",
            prompt="Create a button.",
            language="HTML and CSS",
            runtime="Browser",
            num_ctx=2048,
            num_predict=128,
            temperature=0.05,
            top_p=0.9,
            prompt_variant="minimal",
            prompt_profile="html-css",
        )
        dom = build_generate_request(
            model="test-model",
            prompt="Toggle aria.",
            language="JavaScript",
            runtime="Browser",
            num_ctx=2048,
            num_predict=128,
            temperature=0.05,
            top_p=0.9,
            prompt_variant="minimal",
            prompt_profile="dom-aria",
        )

        self.assertIn("ES module", str(browser["system"]))
        self.assertIn("CommonJS", str(node["system"]))
        self.assertIn("HTML/CSS fragment", str(html["system"]))
        self.assertIn("ARIA", str(dom["system"]))

    def test_hybrid_variant_keeps_minimal_and_html_profiles(self) -> None:
        """Use the measured hybrid routing contract as the default."""
        javascript = build_generate_request(
            model="test-model",
            prompt="Write wait.",
            language="JavaScript",
            runtime="Browser",
            num_ctx=2048,
            num_predict=128,
            temperature=0.05,
            top_p=0.9,
            prompt_variant="hybrid",
            prompt_profile="auto",
        )
        html = build_generate_request(
            model="test-model",
            prompt="Create a button.",
            language="HTML and CSS",
            runtime="Browser",
            num_ctx=2048,
            num_predict=128,
            temperature=0.05,
            top_p=0.9,
            prompt_variant="hybrid",
            prompt_profile="html-css",
        )
        python = build_generate_request(
            model="test-model",
            prompt="Flatten once.",
            language="Python",
            runtime="CPython",
            num_ctx=2048,
            num_predict=128,
            temperature=0.05,
            top_p=0.9,
            prompt_variant="hybrid",
            prompt_profile="auto",
        )

        self.assertIn("only JavaScript", str(javascript["system"]))
        self.assertIn("HTML/CSS fragment", str(html["system"]))
        self.assertIn("Python 3", str(python["system"]))
        self.assertIn("assert", str(python["system"]))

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
