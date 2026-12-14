#!/usr/bin/env python3
"""Tests for the hardened Phase 0 local GGUF exporter."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Callable, cast


SCRIPT = Path(__file__).with_name("phase0export.py")
module_spec = importlib.util.spec_from_file_location(
    "phase0export_test_module",
    str(SCRIPT),
)
if module_spec is None or module_spec.loader is None:
    raise RuntimeError("Could not load phase0export.py for tests.")
module = importlib.util.module_from_spec(module_spec)
sys.modules[module_spec.name] = module
module_spec.loader.exec_module(module)

ExportPaths = getattr(module, "ExportPaths")
build_commands = cast(
    Callable[
        [object, Path, Path, str, str],
        tuple[tuple[str, list[str]], ...],
    ],
    getattr(module, "build_commands"),
)


class Phase0ExportTests(unittest.TestCase):
    """Verify the proven conversion uses one worker and exact tools."""

    def test_build_commands_use_single_worker_and_requantize(self) -> None:
        """Keep the measured local-memory-safe pipeline exact."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            llama_root = directory / "llama.cpp"
            build = llama_root / "build" / "bin"
            build.mkdir(parents=True)
            converter = llama_root / "convert_lora_to_gguf.py"
            converter.write_text("", encoding="utf-8")
            export_lora = build / "llama-export-lora"
            export_lora.write_text("", encoding="utf-8")
            quantize = build / "llama-quantize"
            quantize.write_text("", encoding="utf-8")
            python = directory / "python"
            python.write_text("", encoding="utf-8")
            adapter = directory / "adapter"
            adapter.mkdir()
            base = directory / "base.gguf"
            base.write_bytes(b"base")
            output = directory / "output"
            paths = ExportPaths(
                adapter=adapter,
                base_gguf=base,
                adapter_gguf=output / "adapter.gguf",
                merged_gguf=output / "merged.gguf",
                quantized_gguf=output / "quantized.gguf",
                manifest=output / "manifest.json",
            )

            commands = build_commands(
                paths,
                llama_root,
                python,
                "unsloth/Qwen3.5-4B",
                "Q4_K_M",
            )

            self.assertEqual(len(commands), 3)
            self.assertIn("--base-model-id", commands[0][1])
            self.assertEqual(commands[1][1][-2:], ["-t", "1"])
            self.assertIn("--allow-requantize", commands[2][1])
            self.assertEqual(commands[2][1][-2:], ["Q4_K_M", "1"])


if __name__ == "__main__":
    unittest.main()
