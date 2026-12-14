#!/usr/bin/env python3
"""Tests for shared Ollama model-request configuration."""

from __future__ import annotations

import json
import tempfile
import unittest
import sys
from pathlib import Path

SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from ollama_config import (
    build_composed_model_config,
    resolve_model_request_settings,
)


class OllamaConfigTests(unittest.TestCase):
    """Exercise model config inheritance and explicit overrides."""

    def test_4b_config_resolves_4k(self) -> None:
        """Use the repository 4B model context default."""
        config_path = (
            Path(__file__).resolve().parent.parent
            / "config"
            / "ollama-model-settings.json"
        )
        settings, overrides = resolve_model_request_settings(
            "hf.co/unsloth/Qwen3.5-4B-GGUF:UD-Q4_K_XL",
            None,
            None,
            None,
            None,
            config_path,
        )
        self.assertEqual(settings.num_ctx, 4096)
        self.assertEqual(settings.temperature, 0.05)
        self.assertEqual(overrides, {})

    def test_teacher_config_limits_source_generation(self) -> None:
        """Use an auditable short-output default for the teacher."""
        config_path = (
            Path(__file__).resolve().parent.parent
            / "config"
            / "ollama-model-settings.json"
        )
        settings, overrides = resolve_model_request_settings(
            "hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL",
            None,
            None,
            None,
            None,
            config_path,
        )
        self.assertEqual(settings.num_ctx, 8192)
        self.assertEqual(settings.num_predict, 128)
        self.assertEqual(settings.temperature, 0.05)
        self.assertEqual(overrides, {})

    def test_explicit_values_override_config(self) -> None:
        """Prefer explicit request values over model config."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            config_path = Path(temporary_directory) / "ollama.json"
            config_path.write_text(
                json.dumps({
                    "default": {
                        "temperature": 0.05,
                        "top_p": 0.9,
                        "num_ctx": 8192,
                        "num_predict": 512,
                    },
                    "models": {
                        "worker": {
                            "num_ctx": 4096,
                        },
                    },
                }),
                encoding="utf-8",
            )
            settings, overrides = resolve_model_request_settings(
                "worker",
                0.2,
                0.8,
                2048,
                256,
                config_path,
            )
            composed = build_composed_model_config(
                "worker",
                config_path,
                settings,
                overrides,
                "http://127.0.0.1:11434",
                "generate",
                False,
                [],
                "terminal",
                False,
            )

        self.assertEqual(settings.num_ctx, 2048)
        self.assertEqual(overrides["num_ctx"], 2048)
        self.assertEqual(composed["explicit_overrides"], overrides)
        effective_request = composed["effective_request"]
        self.assertIsInstance(effective_request, dict)
        if isinstance(effective_request, dict):
            self.assertEqual(effective_request["num_predict"], 256)
        model_config = composed["model_config"]
        self.assertIsInstance(model_config, dict)
        if isinstance(model_config, dict):
            self.assertTrue(model_config["sha256"])


if __name__ == "__main__":
    unittest.main()
