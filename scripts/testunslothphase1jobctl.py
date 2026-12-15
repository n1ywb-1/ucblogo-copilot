#!/usr/bin/env python3
"""Tests for the Phase 1 Hugging Face Job controller."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import subprocess
import sys
from typing import Callable, cast
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).with_name("unsloth_phase1_jobctl.py")
module_spec = importlib.util.spec_from_file_location(
    "unsloth_phase1_jobctl_test_module",
    str(SCRIPT),
)
if module_spec is None or module_spec.loader is None:
    raise RuntimeError(
        "Could not load unsloth_phase1_jobctl.py for tests."
    )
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


class UnslothPhase1JobCtlTests(unittest.TestCase):
    """Exercise Phase 1 package identity and command construction."""

    def test_validates_phase1_manifest_and_script(self) -> None:
        """Accept the exact 133-row, two-epoch package."""
        repository_root = Path(__file__).resolve().parent.parent
        package = load_package(
            repository_root / "scripts" / "unsloth_phase1.py",
            repository_root / "config" / "phase1-unsloth-job.json",
        )

        validate_package(package)

    def test_submit_command_has_distinct_phase1_identity(self) -> None:
        """Use only Phase 1 repos and avoid smoke identities."""
        repository_root = Path(__file__).resolve().parent.parent
        package = load_package(
            repository_root / "scripts" / "unsloth_phase1.py",
            repository_root / "config" / "phase1-unsloth-job.json",
        )
        submit = build_submit_command(package)
        dry_run = build_dry_run_command(package)

        command = " ".join(submit)
        self.assertIn("ucblogo-qwen35-4b-phase1-v1", command)
        self.assertIn("ucblogo-4b-phase1-v1-adapter", command)
        self.assertNotIn("phase0-smoke", command)
        self.assertIn("--detach", submit)
        self.assertIn("--dry-run", dry_run)
        self.assertNotIn("--detach", dry_run)

    def test_dependency_failure_stops_before_hf_dry_run(self) -> None:
        """Reject a dependency graph before calling Hugging Face."""
        repository_root = Path(__file__).resolve().parent.parent
        package = load_package(
            repository_root / "scripts" / "unsloth_phase1.py",
            repository_root / "config" / "phase1-unsloth-job.json",
        )
        failed = subprocess.CompletedProcess(["uv"], 1, "", "")
        with patch.object(
            module,
            "run_command",
            return_value=failed,
        ) as run:
            with self.assertRaisesRegex(
                ValueError,
                "dependency resolution failed",
            ):
                module.verify_live_dry_run(package)
        run.assert_called_once_with([
            "uv",
            "--no-config",
            "pip",
            "compile",
            str(
                SCRIPT.resolve().with_name("unsloth_phase1.py")
            ),
            "--python-version",
            "3.12",
            "--python-platform",
            "x86_64-manylinux_2_36",
            "--no-header",
        ])


if __name__ == "__main__":
    unittest.main()
