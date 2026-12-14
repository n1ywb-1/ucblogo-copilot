#!/usr/bin/env python3
"""Tests for the Phase 0 Unsloth smoke-job manifest and launcher."""

from __future__ import annotations

import json
import importlib.util
import unittest
from pathlib import Path
from typing import Callable, cast


SCRIPT = Path(__file__).with_name("unsloth_phase0_smoke.py")
module_spec = importlib.util.spec_from_file_location(
    "unsloth_phase0_smoke_test_module",
    str(SCRIPT),
)
if module_spec is None or module_spec.loader is None:
    raise RuntimeError("Could not load unsloth_phase0_smoke.py for tests.")
module = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(module)

validate_smoke_dataset_rows = cast(
    Callable[[object], dict[str, int]],
    getattr(module, "validate_smoke_dataset_rows"),
)
select_text_processing_class = cast(
    Callable[[object], object],
    getattr(module, "select_text_processing_class"),
)


class UnslothSmokeTests(unittest.TestCase):
    """Exercise the fixed smoke-job configuration."""

    def test_manifest_has_no_duplicate_keys(self) -> None:
        """Reject JSON objects that silently overwrite manifest fields."""
        repository_root = Path(__file__).resolve().parent.parent
        manifest_path = (
            repository_root
            / "config"
            / "phase0-unsloth-smoke-job.json"
        )

        def reject_duplicates(
            pairs: list[tuple[str, object]],
        ) -> dict[str, object]:
            result: dict[str, object] = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError(f"Duplicate JSON key: {key}")
                result[key] = value
            return result

        manifest = json.loads(
            manifest_path.read_text(encoding="utf-8"),
            object_pairs_hook=reject_duplicates,
        )
        attempt_ids = [
            attempt["job_id"]
            for attempt in manifest["attempts"]
            if isinstance(attempt, dict)
            and isinstance(attempt.get("job_id"), str)
        ]
        self.assertIn(
            "6b1feb28cc12545d656a6fdf",
            attempt_ids,
        )

    def test_dataset_helper_rejects_held_out_rows(self) -> None:
        """Accept exactly 16 seed and 12 validation rows."""
        rows = [
            {
                "prompt_profile": "none",
                "split": "seed",
                "verified": True,
            }
            for _ in range(16)
        ] + [
            {
                "prompt_profile": "none",
                "split": "validation",
                "verified": True,
            }
            for _ in range(12)
        ]

        counts = validate_smoke_dataset_rows(rows)

        self.assertEqual(
            counts,
            {"seed": 16, "validation": 12},
        )
        with self.assertRaisesRegex(ValueError, "Held-out"):
            validate_smoke_dataset_rows([
                *rows,
                {
                    "prompt_profile": "none",
                    "split": "held-out",
                    "verified": True,
                },
            ])

    def test_multimodal_processor_uses_nested_text_tokenizer(self) -> None:
        """Avoid TRL's image collator for a text-only dataset."""
        text_tokenizer = object()
        multimodal_processor = type(
            "Processor",
            (),
            {"tokenizer": text_tokenizer},
        )()

        selected = select_text_processing_class(multimodal_processor)

        self.assertIs(selected, text_tokenizer)
        self.assertIs(
            select_text_processing_class(text_tokenizer),
            text_tokenizer,
        )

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
        self.assertEqual(
            manifest["base_model_revision"],
            "3764fa359b9082ea5a1e4a5e3ac3aaf6e9671636",
        )
        self.assertEqual(manifest["torch_version"], "2.11.0")
        self.assertEqual(manifest["torchao_version"], "0.18.0")
        self.assertEqual(manifest["unsloth_zoo_version"], "2026.12.6")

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
        self.assertIn('"torchao==0.18.0"', launcher)
        self.assertIn('"unsloth==2026.12.8"', launcher)
        self.assertIn('"unsloth_zoo==2026.12.6"', launcher)
        self.assertIn('"triton==3.6.0"', launcher)
        self.assertIn(
            "processing_class=text_processing_class",
            launcher,
        )
        self.assertIn(
            "select_text_processing_class(tokenizer)",
            launcher,
        )
        self.assertIn("dataset_text_field=\"text\"", launcher)
        self.assertIn("hf_hub_download", launcher)
        self.assertIn("seed", launcher)
        self.assertIn("validation", launcher)


if __name__ == "__main__":
    unittest.main()
