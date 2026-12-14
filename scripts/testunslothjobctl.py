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
from unittest.mock import patch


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
JobPackage = cast(
    Callable[..., object],
    getattr(module, "JobPackage"),
)
load_human_approval = cast(
    Callable[[Path, object], dict[str, object]],
    getattr(module, "load_human_approval"),
)
load_qa_pass = cast(
    Callable[[Path, object], dict[str, object]],
    getattr(module, "load_qa_pass"),
)
validate_package_commit = cast(
    Callable[[object, object], None],
    getattr(module, "validate_package_commit"),
)
sha256_file = cast(
    Callable[[Path], str],
    getattr(module, "sha256_file"),
)
validate_public_commit_revisions = cast(
    Callable[[object, object, object, object], None],
    getattr(module, "validate_public_commit_revisions"),
)
validate_timestamp = cast(
    Callable[[object, str], None],
    getattr(module, "validate_timestamp"),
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

    def test_dry_run_stops_before_hf_on_resolution_failure(self) -> None:
        """A resolver error prevents the provider configuration check."""
        package = load_package(
            SCRIPT.with_name("unsloth_phase0_smoke.py"),
            SCRIPT.resolve().parent.parent / "config"
            / "phase0-unsloth-smoke-job.json",
        )
        failed_resolution = subprocess.CompletedProcess(
            ["uv"], 1, "", "",
        )
        with patch.object(
            module, "run_command", return_value=failed_resolution,
        ) as run:
            with self.assertRaisesRegex(ValueError, "resolution failed"):
                module.verify_live_dry_run(package)
        run.assert_called_once_with([
            "uv", "--no-config", "pip", "compile",
            str(SCRIPT.resolve().with_name("unsloth_phase0_smoke.py")),
            "--python-version", "3.12",
            "--python-platform", "x86_64-manylinux_2_36", "--no-header",
        ])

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
                    "package_commit": "a" * 40,
                    "package_worktree_clean": True,
                    "public_script_commit": "a" * 40,
                    "public_manifest_commit": "b" * 40,
                    "public_jobctl_commit": "c" * 40,
                    "qa_pass_sha256": "qa-pass",
                    "dry_run_output_sha256": "dry-run",
                    "andon_issue": (
                        "https://github.com/n1ywb-1/"
                        "ucblogo-copilot/issues/78"
                    ),
                    "qa_verifier": "Development QA",
                    "qa_timestamp": "2026-12-14T18:00:00Z",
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
            script_path = (
                repository_root
                / "scripts"
                / "unsloth_phase0_smoke.py"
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

    def test_public_commit_revisions_require_live_main(self) -> None:
        """Reject public file revisions disconnected from live main."""
        validate_public_commit_revisions(
            "a" * 40,
            "b" * 40,
            "c" * 40,
            "b" * 40,
        )
        with self.assertRaisesRegex(ValueError, "live public main"):
            validate_public_commit_revisions(
                "a" * 40,
                "d" * 40,
                "c" * 40,
                "b" * 40,
            )
        with self.assertRaisesRegex(ValueError, "40-character SHA"):
            validate_public_commit_revisions(
                "wrong",
                "b" * 40,
                "c" * 40,
                "b" * 40,
            )

    def test_evidence_timestamps_must_be_iso8601(self) -> None:
        """Reject missing or malformed evidence timestamps."""
        validate_timestamp(
            "2026-12-14T18:00:00Z",
            "QA timestamp",
        )
        with self.assertRaisesRegex(ValueError, "ISO-8601"):
            validate_timestamp(
                "not-a-time",
                "QA timestamp",
            )

    def test_package_commit_survives_evidence_only_commits(self) -> None:
        """Allow QA evidence after the frozen package commit."""
        with tempfile.TemporaryDirectory() as directory_name:
            repository = Path(directory_name)

            def git(*args: str) -> subprocess.CompletedProcess[str]:
                return subprocess.run(
                    ["git", "-C", str(repository), *args],
                    check=True,
                    capture_output=True,
                    text=True,
                )

            git("init", "-q")
            git("config", "user.email", "qa@example.invalid")
            git("config", "user.name", "QA Test")
            script_path = repository / "smoke.py"
            jobctl_path = repository / "jobctl.py"
            manifest_path = repository / "job.json"
            script_path.write_text("script\n", encoding="utf-8")
            jobctl_path.write_text("controller\n", encoding="utf-8")
            manifest_path.write_text("{}\n", encoding="utf-8")
            git("add", "smoke.py", "jobctl.py", "job.json")
            git("commit", "-q", "-m", "Freeze package")
            package_commit = git("rev-parse", "HEAD").stdout.strip()

            package = JobPackage(
                repository_root=repository,
                script_path=script_path,
                jobctl_path=jobctl_path,
                manifest_path=manifest_path,
                script_sha256=sha256_file(script_path),
                manifest_sha256=sha256_file(manifest_path),
                manifest={},
            )
            evidence_path = repository / "qa-pass.json"
            evidence_path.write_text("{}\n", encoding="utf-8")
            git("add", "qa-pass.json")
            git("commit", "-q", "-m", "Record QA evidence")

            validate_package_commit(package, package_commit)

            script_path.write_text("changed\n", encoding="utf-8")
            changed_package = JobPackage(
                repository_root=repository,
                script_path=script_path,
                jobctl_path=jobctl_path,
                manifest_path=manifest_path,
                script_sha256=sha256_file(script_path),
                manifest_sha256=sha256_file(manifest_path),
                manifest={},
            )
            with self.assertRaisesRegex(ValueError, "does not match"):
                validate_package_commit(
                    changed_package,
                    package_commit,
                )


if __name__ == "__main__":
    unittest.main()
