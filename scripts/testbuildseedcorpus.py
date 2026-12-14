#!/usr/bin/env python3
"""Tests for verified teacher-to-seed corpus materialization."""

from __future__ import annotations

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
) -> dict[str, object]:
    """Call the corpus builder through a typed test wrapper."""
    builder = cast(
        Callable[
            [Path, Path, Path, Path],
            dict[str, object],
        ],
        getattr(module, "build_seed_corpus"),
    )
    return builder(
        trajectory_path,
        manifest_path,
        output_path,
        output_manifest_path,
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
            import hashlib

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


if __name__ == "__main__":
    unittest.main()
