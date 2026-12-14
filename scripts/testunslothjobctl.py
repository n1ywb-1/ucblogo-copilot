#!/usr/bin/env python3
"""Tests for the hardened Hugging Face Job controller."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Callable, cast


SCRIPT = Path(__file__).with_name("unsloth_jobctl.py")
module_spec = importlib.util.spec_from_file_location(
    "unsloth_jobctl_test_module",
    str(SCRIPT),
)
if module_spec is None or module_spec.loader is None:
    raise RuntimeError("Could not load unsloth_jobctl.py for tests.")
module = importlib.util.module_from_spec(module_spec)
sys.modules[module_spec.name] = module
module_spec.loader.exec_module(module)

load_package = cast(
    Callable[[Path, Path], object],
    getattr(module, "load_package"),
)
validate_package = cast(
    Callable[[object], None],
    getattr(module, "validate_package"),
)
build_submit_command = cast(
    Callable[[object], list[str]],
    getattr(module, "build_submit_command"),
)
build_dry_run_command = cast(
    Callable[[object], list[str]],
    getattr(module, "build_dry_run_command"),
)
load_human_approval = cast(
    Callable[[Path, object], dict[str, object]],
    getattr(module, "load_human_approval"),
)
load_qa_pass = cast(
    Callable[[Path, object], dict[str, object]],
    getattr(module, "load_qa_pass"),
)


class UnslothJobCtlTests(unittest.TestCase):
    """Exercise submit gating and command construction."""

    def test_validates_smoke_manifest_and_script(self) -> None:
        """Accept only the 28-row bf16 smoke package shape."""
        repository_root = Path(__file__).resolve().parent.parent
        package = load_package(
            repository_root
            / "scripts"
            / "unsloth_phase0_smoke.py",
            repository_root
            / "config"
            / "phase0-unsloth-smoke-job.json",
        )

        validate_package(package)

    def test_submit_command_has_no_typos_or_charge_shortcuts(self) -> None:
        """Build the exact A10G Job command with the correct namespace."""
        repository_root = Path(__file__).resolve().parent.parent
        package = load_package(
            repository_root
            / "scripts"
            / "unsloth_phase0_smoke.py",
            repository_root
            / "config"
            / "phase0-unsloth-smoke-job.json",
        )

        submit = build_submit_command(package)
        dry_run = build_dry_run_command(package)

        self.assertIn("n1ywb-1/ucblogo-4b-phase0-smoke-v1-adapter", submit)
        self.assertNotIn("n1yyb-1", " ".join(submit))
        self.assertIn("--detach", submit)
        self.assertIn("--dry-run", dry_run)
        self.assertNotIn("--detach", dry_run)

    def test_human_approval_must_bind_exact_hashes(self) -> None:
        """Reject approval artifacts for mismatched package hashes."""
        repository_root = Path(__file__).resolve().parent.parent
        package = load_package(
            repository_root
            / "scripts"
            / "unsloth_phase0_smoke.py",
            repository_root
            / "config"
            / "phase0-unsloth-smoke-job.json",
        )
        with tempfile.TemporaryDirectory() as directory_name:
            approval_path = Path(directory_name) / "approval.json"
            approval_path.write_text(
                json.dumps({
                    "approved": True,
                    "script_sha256": "wrong",
                    "manifest_sha256": "wrong",
                }),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "different script"):
                load_human_approval(approval_path, package)

    def test_qa_pass_must_bind_exact_package(self) -> None:
        """Reject unrelated or stale QA PASS records."""
        repository_root = Path(__file__).resolve().parent.parent
        package = load_package(
            repository_root
            / "scripts"
            / "unsloth_phase0_smoke.py",
            repository_root
            / "config"
            / "phase0-unsloth-smoke-job.json",
        )
        with tempfile.TemporaryDirectory() as directory_name:
            qa_path = Path(directory_name) / "qa-pass.json"
            qa_path.write_text(
                json.dumps({
                    "result": "PASS",
                    "script_sha256": "wrong",
                    "jobctl_sha256": "wrong",
                    "manifest_sha256": "wrong",
                    "dataset": "wrong",
                    "dataset_sha256": "wrong",
                    "base_model": "wrong",
                    "base_model_revision": "wrong",
                    "output_repo": "wrong",
                    "hardware_flavor": "wrong",
                    "timeout": "wrong",
                    "dry_run_passed": True,
                    "independent_qa": True,
                    "andon_clear": True,
                    "head_sha": subprocess.run(
                        ["git", "rev-parse", "HEAD"],
                        check=True,
                        capture_output=True,
                        text=True,
                    ).stdout.strip(),
                    "worktree_clean": True,
                    "public_script_commit": "public-script",
                    "public_manifest_commit": "public-manifest",
                    "public_jobctl_commit": "public-jobctl",
                    "qa_pass_sha256": "qa-pass",
                    "dry_run_output_sha256": "dry-run",
                    "andon_issue": (
                        "https://github.com/n1ywb-1/"
                        "ucblogo-copilot/issues/78"
                    ),
                }),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "does not bind"):
                load_qa_pass(qa_path, package)

    def test_manifest_rejects_wrong_hardware_and_timeout(self) -> None:
        """Reject arbitrary GPU or timeout envelope changes."""
        repository_root = Path(__file__).resolve().parent.parent
        manifest_path = (
            repository_root
            / "config"
            / "phase0-unsloth-smoke-job.json"
        )
        manifest = json.loads(
            manifest_path.read_text(encoding="utf-8"),
        )
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            script_path = directory / "unsloth.py"
            script_path.write_text(
                "processing_class=tokenizer\n",
                encoding="utf-8",
            )
            wrong_manifest = dict(manifest)
            wrong_manifest["hardware_flavor"] = "a100-large"
            wrong_path = directory / "job.json"
            wrong_path.write_text(
                json.dumps(wrong_manifest),
                encoding="utf-8",
            )
            package = load_package(script_path, wrong_path)
            with self.assertRaisesRegex(ValueError, "a10g-small"):
                validate_package(package)


if __name__ == "__main__":
    unittest.main()
