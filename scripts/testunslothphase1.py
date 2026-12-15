#!/usr/bin/env python3
"""Tests for the Phase 1 Unsloth training launcher."""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
from typing import Callable, cast
import unittest


SCRIPT = Path(__file__).with_name("unsloth_phase1.py")
module_spec = importlib.util.spec_from_file_location(
    "unsloth_phase1_test_module",
    str(SCRIPT),
)
if module_spec is None or module_spec.loader is None:
    raise RuntimeError("Could not load unsloth_phase1.py for tests.")
module = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(module)

validate_rows = cast(
    Callable[[object], dict[str, int]],
    getattr(module, "validate_phase1_dataset_rows"),
)
select_processing_class = cast(
    Callable[[object], object],
    getattr(module, "select_text_processing_class"),
)
parse_args = cast(
    Callable[[list[str]], argparse.Namespace],
    getattr(module, "parse_args"),
)
validate_args = cast(
    Callable[[object], None],
    getattr(module, "validate_args"),
)


class UnslothPhase1Tests(unittest.TestCase):
    """Exercise the immutable Phase 1 launcher contract."""

    def test_dataset_helper_rejects_held_out_rows(self) -> None:
        """Accept exactly 47 seed and 86 validation rows."""
        rows = [
            {
                "prompt_profile": "none",
                "split": "seed",
                "verified": True,
            }
            for _ in range(47)
        ] + [
            {
                "prompt_profile": "none",
                "split": "validation",
                "verified": True,
            }
            for _ in range(86)
        ]

        self.assertEqual(
            validate_rows(rows),
            {"seed": 47, "validation": 86},
        )
        with self.assertRaisesRegex(ValueError, "Held-out"):
            validate_rows([
                *rows,
                {
                    "prompt_profile": "none",
                    "split": "held-out",
                    "verified": True,
                },
            ])

    def test_processor_unwraps_nested_tokenizer(self) -> None:
        """Avoid the TRL vision collator for the Phase 1 text dataset."""
        tokenizer = object()
        processor = type("Processor", (), {"tokenizer": tokenizer})()

        self.assertIs(select_processing_class(processor), tokenizer)
        self.assertIs(select_processing_class(tokenizer), tokenizer)

    def test_default_arguments_are_frozen_for_two_epochs(self) -> None:
        """Pin the Phase 1 runtime, dataset, and model identities."""
        args = parse_args([])
        validate_args(args)

        self.assertEqual(args.num_epochs, 2)
        self.assertEqual(
            args.dataset,
            "n1ywb-1/ucblogo-4b-phase1-v1",
        )
        self.assertEqual(
            args.output_repo,
            "n1ywb-1/ucblogo-4b-phase1-v1-adapter",
        )
        self.assertEqual(
            args.dataset_sha256,
            "04dd16c809633ac53ac1334d020afc057e694c7d3dd598284c8badadbe7a0e48",
        )
        self.assertEqual(args.learning_rate, 2e-4)

    def test_launcher_keeps_text_only_and_bf16_invariants(self) -> None:
        """Keep the proven dependency and TRL text-path fixes visible."""
        launcher = SCRIPT.read_text(encoding="utf-8")

        self.assertIn("row_count != EXPECTED_ROW_COUNT", launcher)
        self.assertIn("load_in_4bit=False", launcher)
        self.assertIn("load_in_16bit=True", launcher)
        self.assertIn("processing_class=text_processing_class", launcher)
        self.assertIn("select_text_processing_class(tokenizer)", launcher)
        self.assertIn('"datasets==4.6.0"', launcher)
        self.assertIn('"torchao==0.18.0"', launcher)
        self.assertIn('"unsloth_zoo==2026.12.6"', launcher)

    def test_public_export_has_frozen_row_count_and_hash(self) -> None:
        """Bind the launcher to the exact checked-in 133-row export."""
        repository_root = Path(__file__).resolve().parent.parent
        export_path = (
            repository_root
            / "data"
            / "hf-phase1-teacher-corpus-v1.jsonl"
        )
        rows = [
            json.loads(line)
            for line in export_path.read_text(
                encoding="utf-8",
            ).splitlines()
            if line
        ]

        self.assertEqual(len(rows), 133)
        self.assertEqual(
            validate_rows(rows),
            {"seed": 47, "validation": 86},
        )


if __name__ == "__main__":
    unittest.main()
