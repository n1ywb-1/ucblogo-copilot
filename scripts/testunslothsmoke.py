#!/usr/bin/env python3
"""Tests for the Phase 0 Unsloth smoke-job manifest and launcher."""

from __future__ import annotations

import json
import unittest
from pathlib import Path


class UnslothSmokeTests(unittest.TestCase):
    """Exercise the fixed smoke-job configuration."""

    def test_manifest_uses_single_smoke_epoch(self) -> None:
        """Pin provider, model, dataset, precision, and LoRA settings."""
        repository_root = Path(__file__).resolve().parent.parent
        manifest_path = (
            repository_root
            / "config"
            / "phase0-unsloth-smoke-job.json"
        )
        manifest = json.loads(
            manifest_path.read_text(encoding="utf-8"),
        )

        self.assertEqual(manifest["run_type"], "smoke-only")
        self.assertEqual(manifest["hardware_flavor"], "a10g-small")
        self.assertEqual(
            manifest["base_model"],
            "unsloth/Qwen3.5-4B",
        )
        self.assertEqual(
            manifest["dataset"],
            "n1ywb-1/ucblogo-4b-phase0-smoke-v1",
        )
        self.assertEqual(manifest["num_epochs"], 1)
        self.assertEqual(manifest["lora_r"], 16)
        self.assertEqual(manifest["lora_alpha"], 16)
        self.assertFalse(manifest["qLoRA"])
        self.assertEqual(manifest["precision"], "bf16")
        self.assertTrue(manifest["held_out_excluded"])

    def test_launcher_rejects_wrong_dataset_shape(self) -> None:
        """Keep dataset and output invariants visible in source."""
        repository_root = Path(__file__).resolve().parent.parent
        launcher = (
            repository_root
            / "scripts"
            / "unsloth_phase0_smoke.py"
        ).read_text(encoding="utf-8")

        self.assertIn("len(dataset) != 28", launcher)
        self.assertIn("prompt_profile", launcher)
        self.assertIn("Held-out", launcher)
        self.assertIn("load_in_4bit=False", launcher)
        self.assertIn("load_in_16bit=True", launcher)
        self.assertIn('"torchao==0.16.0"', launcher)
        self.assertIn("processing_class=tokenizer", launcher)


if __name__ == "__main__":
    unittest.main()
