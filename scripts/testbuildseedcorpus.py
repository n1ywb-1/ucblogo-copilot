#!/usr/bin/env python3
"""Tests for verified teacher-to-seed corpus materialization."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Callable, cast


SCRIPT = Path(__file__).with_name("build_seed_corpus.py")
module_spec = importlib.util.spec_from_file_location(
    "build_seed_corpus_test_module",
    str(SCRIPT),
)
if module_spec is None or module_spec.loader is None:
    raise RuntimeError("Could not load build_seed_corpus.py for tests.")
module = importlib.util.module_from_spec(module_spec)
sys.modules[module_spec.name] = module
module_spec.loader.exec_module(module)


def build_seed_corpus(
    trajectory_path: Path,
    manifest_path: Path,
    output_path: Path,
    output_manifest_path: Path,
    corpus_id: str = "phase0-teacher-seed-v1",
    suite_path: Path | None = None,
    held_out_suite_path: Path | None = None,
) -> dict[str, object]:
    """Call the corpus builder through a typed test wrapper."""
    builder = cast(
        Callable[
            [
                Path,
                Path,
                Path,
                Path,
                str,
                Path | None,
                Path | None,
            ],
            dict[str, object],
        ],
        getattr(module, "build_seed_corpus"),
    )
    return builder(
        trajectory_path,
        manifest_path,
        output_path,
        output_manifest_path,
        corpus_id,
        suite_path,
        held_out_suite_path,
    )


class BuildSeedCorpusTests(unittest.TestCase):
    """Exercise seed filtering and no-prompt conversion."""

    def test_build_seed_excludes_held_out_and_mismatches(self) -> None:
        """Select only matched seed and validation teacher records."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            suite_path = directory / "phase0-calibration-prompts.jsonl"
            suite_path.write_text(
                '{"prompt":"PRINT 4"}\n',
                encoding="utf-8",
            )
            manifest_path = directory / "phase0-calibration-manifest.json"
            suite_raw = suite_path.read_bytes()
            manifest_path.write_text(
                json.dumps({
                    "suite_id": "phase0-calibration-v1",
                    "suite_sha256": hashlib.sha256(
                        suite_raw,
                    ).hexdigest(),
                }),
                encoding="utf-8",
            )
            trajectory_path = directory / "teacher.jsonl"
            records = [
                {
                    "run_role": "teacher",
                    "prompt_profile": "full",
                    "ollama": {"think": False},
                    "split": "seed",
                    "prompt_id": "seed-001",
                    "suite_id": "phase0-calibration-v1",
                    "difficulty": "easy",
                    "expected_source_kind": "instruction",
                    "teacher": {
                        "model": "teacher",
                        "backend": "ollama",
                    },
                    "prompt_suite": {
                        "sha256": hashlib.sha256(suite_raw).hexdigest(),
                    },
                    "prompt_oracle": {"match": True},
                    "outcome": {"status": "success"},
                    "messages": [
                        {"role": "system", "content": "full prompt"},
                        {"role": "user", "content": "PRINT 4"},
                        {"role": "assistant", "content": "PRINT 4"},
                    ],
                },
                {
                    "run_role": "teacher",
                    "prompt_profile": "full",
                    "ollama": {"think": False},
                    "split": "held-out",
                    "prompt_id": "held-out-001",
                    "prompt_suite": {
                        "sha256": hashlib.sha256(suite_raw).hexdigest(),
                    },
                    "prompt_oracle": {"match": True},
                    "outcome": {"status": "success"},
                    "messages": [
                        {"role": "user", "content": "held-out"},
                        {"role": "assistant", "content": "PRINT 5"},
                    ],
                },
            ]
            trajectory_path.write_text(
                "".join(json.dumps(record) + "\n" for record in records),
                encoding="utf-8",
            )
            output_path = directory / "seed.jsonl"
            output_manifest_path = directory / "seed-manifest.json"

            corpus = build_seed_corpus(
                trajectory_path,
                manifest_path,
                output_path,
                output_manifest_path,
            )

            corpus_rows = [
                json.loads(line)
                for line in output_path.read_text(
                    encoding="utf-8",
                ).splitlines()
                if line
            ]

        self.assertEqual(corpus["record_count"], 1)
        self.assertEqual(corpus["split_counts"], {
            "seed": 1,
            "validation": 0,
        })
        self.assertEqual(
            corpus_rows[0]["messages"],
            [
                {"role": "user", "content": "PRINT 4"},
                {"role": "assistant", "content": "PRINT 4"},
            ],
        )
        self.assertNotIn("system", corpus_rows[0]["messages"][0])

    def test_phase1_builder_freezes_dedup_and_held_out_rules(self) -> None:
        """Reject exact duplicates and held-out-near prompts in Phase 1."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            suite_path = directory / "phase1-corpus-inventory-v1.jsonl"
            suite_path.write_text(
                '{"prompt":"PRINT 11","prompt_id":"phase1-001"}\n',
                encoding="utf-8",
            )
            suite_sha256 = hashlib.sha256(
                suite_path.read_bytes(),
            ).hexdigest()
            manifest_path = directory / "phase1-corpus-manifest.json"
            manifest_path.write_text(
                json.dumps({
                    "suite_id": "phase1-corpus-inventory-v1",
                    "suite_path": suite_path.name,
                    "suite_sha256": suite_sha256,
                }),
                encoding="utf-8",
            )
            held_out_path = directory / "held-out.jsonl"
            held_out_path.write_text(
                (
                    '{"prompt":"Return UCBLogo source that shows '
                    '[hello world] exactly.","prompt_id":"held-out-001",'
                    '"split":"held-out"}\n'
                ),
                encoding="utf-8",
            )
            records = []
            for prompt_id, prompt in (
                ("phase1-001", "PRINT 11"),
                ("phase1-001-copy", "PRINT 11"),
                (
                    "phase1-near-held-out",
                    "Return UCBLogo source that shows [hello world] exactly.",
                ),
            ):
                records.append({
                    "run_role": "teacher",
                    "prompt_profile": "full",
                    "ollama": {"think": False},
                    "split": "seed",
                    "prompt_id": prompt_id,
                    "tag": ["arithmetic"],
                    "difficulty": "easy",
                    "provenance": "project-authored-phase1-v1",
                    "suite_id": "phase1-corpus-inventory-v1",
                    "prompt_suite": {"sha256": suite_sha256},
                    "prompt_oracle": {"match": True},
                    "outcome": {"status": "success"},
                    "messages": [
                        {"role": "system", "content": "full prompt"},
                        {"role": "user", "content": prompt},
                        {"role": "assistant", "content": prompt},
                    ],
                })
            trajectory_path = directory / "teacher.jsonl"
            trajectory_path.write_text(
                "".join(json.dumps(record) + "\n" for record in records),
                encoding="utf-8",
            )
            output_path = directory / "phase1.jsonl"
            output_manifest_path = directory / "phase1-manifest.json"

            corpus = build_seed_corpus(
                trajectory_path,
                manifest_path,
                output_path,
                output_manifest_path,
                corpus_id="phase1-teacher-corpus-v1",
                suite_path=suite_path,
                held_out_suite_path=held_out_path,
            )

        self.assertEqual(corpus["record_count"], 1)
        excluded_counts = cast(
            dict[str, int],
            corpus["excluded_counts"],
        )
        self.assertEqual(excluded_counts["exact_duplicate"], 1)
        self.assertEqual(excluded_counts["held_out"], 1)
        self.assertEqual(
            corpus["corpus_id"],
            "phase1-teacher-corpus-v1",
        )

    def test_phase1_inventory_has_no_held_out_overlap(self) -> None:
        """Reject exact and near-held-out text in the Phase 1 inventory."""
        repository_root = Path(__file__).resolve().parent.parent
        phase1_path = (
            repository_root
            / "config"
            / "phase1-corpus-inventory-v1.jsonl"
        )
        held_out_path = (
            repository_root
            / "config"
            / "phase0-calibration-prompts.jsonl"
        )
        normalize = cast(
            Callable[[str], str],
            getattr(module, "normalize_prompt"),
        )
        is_near_duplicate = cast(
            Callable[[str, list[str]], bool],
            getattr(module, "near_duplicate"),
        )
        phase1_rows = [
            json.loads(line)
            for line in phase1_path.read_text(
                encoding="utf-8",
            ).splitlines()
            if line
        ]
        held_out_rows = [
            json.loads(line)
            for line in held_out_path.read_text(
                encoding="utf-8",
            ).splitlines()
            if line
        ]
        held_out_prompts = [
            str(row["prompt"])
            for row in held_out_rows
            if row.get("split") == "held-out"
        ]
        read_held_out_suite = cast(
            Callable[
                [Path | None],
                tuple[list[str], str | None],
            ],
            getattr(module, "read_held_out_suite"),
        )
        held_out_only, held_out_sha256 = read_held_out_suite(
            held_out_path
        )
        phase1_prompts = [
            str(row["prompt"])
            for row in phase1_rows
        ]
        normalized_inventory = [
            normalize(prompt)
            for prompt in phase1_prompts
        ]

        self.assertEqual(len(phase1_rows), 200)
        self.assertEqual(
            len(set(normalized_inventory)),
            len(normalized_inventory),
        )
        self.assertEqual(len(held_out_only), 12)
        self.assertIsInstance(held_out_sha256, str)
        overlaps = [
            str(row["prompt_id"])
            for row in phase1_rows
            if is_near_duplicate(
                str(row["prompt"]),
                held_out_prompts,
            )
        ]
        self.assertEqual(overlaps, [])

    def test_repository_seed_corpus_is_verified(self) -> None:
        """Require the checked-in seed corpus to stay held-out-free."""
        repository_root = Path(__file__).resolve().parent.parent
        corpus_path = (
            repository_root
            / "data"
            / "phase0-teacher-seed-v1.jsonl"
        )
        manifest_path = (
            repository_root
            / "data"
            / "phase0-teacher-seed-v1-manifest.json"
        )
        if not corpus_path.is_file():
            self.skipTest("Seed corpus has not been materialized.")
        rows = [
            json.loads(line)
            for line in corpus_path.read_text(
                encoding="utf-8",
            ).splitlines()
            if line
        ]
        manifest = json.loads(
            manifest_path.read_text(encoding="utf-8"),
        )

        self.assertEqual(len(rows), 28)
        self.assertEqual(manifest["record_count"], 28)
        self.assertEqual(manifest["split_counts"], {
            "seed": 16,
            "validation": 12,
        })
        self.assertTrue(
            all(row["split"] in {"seed", "validation"} for row in rows)
        )
        self.assertTrue(
            all(
                all(message["role"] != "system"
                    for message in row["messages"])
                for row in rows
            )
        )
        phase1_corpus_path = (
            repository_root
            / "data"
            / "phase1-teacher-corpus-v1.jsonl"
        )
        if phase1_corpus_path.is_file():
            phase1_rows = [
                json.loads(line)
                for line in phase1_corpus_path.read_text(
                    encoding="utf-8",
                ).splitlines()
                if line
            ]
            phase1_manifest = json.loads(
                (
                    repository_root
                    / "data"
                    / "phase1-teacher-corpus-v1-manifest.json"
                ).read_text(encoding="utf-8")
            )
            hf_export = (
                repository_root
                / "data"
                / "hf-phase1-teacher-corpus-v1.jsonl"
            )
            corpus_sha256 = hashlib.sha256(
                phase1_corpus_path.read_bytes()
            ).hexdigest()
            hf_sha256 = hashlib.sha256(
                hf_export.read_bytes()
            ).hexdigest()
            self.assertEqual(len(phase1_rows), 133)
            self.assertEqual(
                phase1_manifest["held_out_prompt_count"],
                12,
            )
            self.assertEqual(
                phase1_manifest["corpus_sha256"],
                corpus_sha256,
            )
            self.assertEqual(
                phase1_manifest["hf_export_sha256"],
                hf_sha256,
            )
            human_review = phase1_manifest["human_review"]
            self.assertEqual(
                human_review["outcome"],
                "repair-authority-approved",
            )
            self.assertEqual(
                human_review["repaired_prompt_ids"],
                [
                    "phase1-syntax-009",
                    "phase1-tutor-004",
                ],
            )
            for row in phase1_rows:
                assistant = row["messages"][1]["content"]
                self.assertNotIn("```", assistant)


if __name__ == "__main__":
    unittest.main()
