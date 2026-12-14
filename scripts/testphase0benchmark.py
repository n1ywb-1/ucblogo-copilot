#!/usr/bin/env python3
"""Tests for offline Phase 0 post-training benchmark preparation."""

from __future__ import annotations

import json
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Callable, cast
from unittest.mock import patch


SCRIPT = Path(__file__).with_name("phase0benchmark.py")
module_spec = importlib.util.spec_from_file_location(
    "phase0benchmark_test_module",
    str(SCRIPT),
)
if module_spec is None or module_spec.loader is None:
    raise RuntimeError("Could not load phase0benchmark.py for tests.")
module = importlib.util.module_from_spec(module_spec)
sys.modules[module_spec.name] = module
module_spec.loader.exec_module(module)

ADAPTER_SHA256 = cast(str, getattr(module, "ADAPTER_SHA256"))
role_manifest = cast(
    Callable[[str, str], dict[str, object]],
    getattr(module, "role_manifest"),
)
validate_adapter = cast(
    Callable[[Path], str],
    getattr(module, "validate_adapter"),
)
execute = cast(
    Callable[[Path, bool, bool], int],
    getattr(module, "execute"),
)
benchmark_comparison = cast(
    Callable[
        [dict[str, object], dict[str, dict[str, object]]],
        dict[str, object],
    ],
    getattr(module, "benchmark_comparison"),
)


class Phase0BenchmarkTests(unittest.TestCase):
    """Verify offline preparation and the explicit Ollama gate."""

    def test_role_manifest_uses_frozen_runtime_settings(self) -> None:
        """Keep candidate sampling identical to the baseline."""
        manifest = role_manifest("candidate", "none")

        self.assertEqual(manifest["role"], "student")
        self.assertEqual(manifest["model"], "candidate")
        self.assertEqual(manifest["prompt_profile"], "none")
        self.assertEqual(manifest["temperature"], 0.05)
        self.assertEqual(manifest["top_p"], 0.9)
        self.assertEqual(manifest["num_ctx"], 4096)
        self.assertEqual(manifest["num_predict"], 128)

    def test_adapter_validation_rejects_wrong_tensor_hash(self) -> None:
        """Reject an adapter that is not the successful Job artifact."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            (directory / "adapter_config.json").write_text(
                "{}",
                encoding="utf-8",
            )
            (directory / "adapter_model.safetensors").write_bytes(b"wrong")
            (directory / "tokenizer.json").write_text("{}", encoding="utf-8")
            (directory / "tokenizer_config.json").write_text(
                "{}",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "SHA-256"):
                validate_adapter(directory)

    def test_execute_requires_explicit_ollama_permission(self) -> None:
        """Do not contact Ollama from preparation or an ambiguous call."""
        with tempfile.TemporaryDirectory() as directory_name:
            plan_path = Path(directory_name) / "plan.json"
            plan_path.write_text(json.dumps({}), encoding="utf-8")
            with patch.object(module.subprocess, "run") as run:
                with self.assertRaisesRegex(ValueError, "allow-ollama"):
                    execute(plan_path, False, True)
            run.assert_not_called()

    def test_comparison_uses_frozen_baseline_and_held_out_counts(self) -> None:
        """Compare candidate outcomes with the saved pretraining baseline."""
        plan: dict[str, object] = {
            "historical_baseline": {
                "none": {
                    "matched": 6,
                    "held_out_matched": 2,
                },
            },
        }
        summary: dict[str, object] = {
            "matched": 9,
            "split": {
                "held-out": {
                    "matched": 4,
                },
            },
        }

        comparison = benchmark_comparison(plan, {"none": summary})

        self.assertEqual(
            comparison["none"],
            {
                "baseline_matched": 6,
                "candidate_matched": 9,
                "delta_matched": 3,
                "baseline_held_out_matched": 2,
                "candidate_held_out_matched": 4,
                "delta_held_out_matched": 2,
                "candidate_summary": summary,
            },
        )


if __name__ == "__main__":
    unittest.main()
