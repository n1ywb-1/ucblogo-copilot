#!/usr/bin/env python3
"""Tests for Hugging Face dataset export preparation."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from prepare_hf_dataset import prepare_dataset  # noqa: E402


class PrepareHFDatasetTests(unittest.TestCase):
    """Exercise smoke-dataset ShareGPT conversion."""

    def test_package_style_help_imports_shared_helper(self) -> None:
        """Support execution through the scripts namespace package."""
        repository_root = Path(__file__).resolve().parent.parent

        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "scripts.prepare_hf_dataset",
                "--help",
            ],
            cwd=repository_root,
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)

    def test_prepare_dataset_requires_28_rows(self) -> None:
        """Reject exports that are incomplete or over-expanded."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            source = directory / "seed.jsonl"
            source.write_text(
                json.dumps({
                    "messages": [
                        {"role": "user", "content": "PRINT 4"},
                        {"role": "assistant", "content": "PRINT 4"},
                    ],
                    "prompt_id": "smoke-001",
                    "split": "seed",
                }) + "\n",
                encoding="utf-8",
            )
            output = directory / "hf.jsonl"

            with self.assertRaisesRegex(ValueError, "28 smoke rows"):
                prepare_dataset(source, output)

    def test_prepare_dataset_converts_chat_messages(self) -> None:
        """Convert 28 ChatML rows to ShareGPT messages."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            source = directory / "seed.jsonl"
            rows = [
                {
                    "messages": [
                        {"role": "user", "content": f"Prompt {index}"},
                        {"role": "assistant", "content": f"Answer {index}"},
                    ],
                    "prompt_id": f"smoke-{index:03d}",
                    "split": "seed",
                }
                for index in range(28)
            ]
            source.write_text(
                "".join(json.dumps(row) + "\n" for row in rows),
                encoding="utf-8",
            )
            output = directory / "hf.jsonl"

            row_count, corpus_sha256 = prepare_dataset(source, output)
            exported = [
                json.loads(line)
                for line in output.read_text(
                    encoding="utf-8",
                ).splitlines()
                if line
            ]

        self.assertEqual(row_count, 28)
        self.assertEqual(len(corpus_sha256), 64)
        self.assertEqual(
            exported[0]["messages"],
            [
                {"from": "human", "value": "Prompt 0"},
                {"from": "gpt", "value": "Answer 0"},
            ],
        )
        self.assertTrue(
            all(row["prompt_profile"] == "none" for row in exported)
        )


if __name__ == "__main__":
    unittest.main()
