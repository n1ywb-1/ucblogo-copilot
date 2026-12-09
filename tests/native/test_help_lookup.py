#!/usr/bin/env python3
"""Host-owned behavior tests for the UCB Logo help lookup CLI."""

import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = (
    ROOT
    / ".github"
    / "skills"
    / "ucb-logo-help"
    / "scripts"
    / "get_help.py"
)


class HelpLookupTests(unittest.TestCase):
    def run_lookup(self, word: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["python3", str(SCRIPT), "--", word],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )

    def test_print_lookup_returns_repository_help_file(self) -> None:
        result = self.run_lookup("print")

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("PRINT", result.stdout)

    def test_print_lookup_is_case_insensitive(self) -> None:
        result = self.run_lookup("PRINT")

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("PRINT", result.stdout)

    def test_missing_lookup_reports_no_help_file(self) -> None:
        result = self.run_lookup("definitely-not-a-logo-word")

        self.assertEqual(result.returncode, 1)
        self.assertIn(
            "No help file for Logo word:",
            result.stderr,
        )
