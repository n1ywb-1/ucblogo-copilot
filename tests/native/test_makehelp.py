#!/usr/bin/env python3
"""Host-owned behavior tests for the makehelp replacement roadmap.

These tests exercise the current makehelp executable at a normal process
boundary.  They preserve a future replacement's observable help-index and help
file behavior without imposing ASAN or suite-infrastructure scope on upstream
PR 2.
"""

import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
MAKEHELP_SOURCE = ROOT / "ucblogo-code" / "makehelp.c"


class MakehelpBehaviorTests(unittest.TestCase):
    def compile_and_run(
        self,
        directory: Path,
        usermanual: str,
    ) -> subprocess.CompletedProcess[str]:
        helpfiles = directory / "helpfiles"
        helpfiles.mkdir()
        (directory / "usermanual").write_text(
            usermanual,
            encoding="utf-8",
        )

        executable = directory / "makehelp"
        compiled = subprocess.run(
            [
                "gcc",
                "-std=c11",
                "-O0",
                "-g",
                "-o",
                str(executable),
                str(MAKEHELP_SOURCE),
            ],
            cwd=directory,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(
            compiled.returncode,
            0,
            msg=(
                "makehelp compile failed\n"
                f"stdout:\n{compiled.stdout}\n"
                f"stderr:\n{compiled.stderr}"
            ),
        )

        return subprocess.run(
            [str(executable)],
            cwd=directory,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )

    def test_generates_first_level_help_file_and_indexes(self) -> None:
        fixture = (
            "-\n"
            "ALPHA     First help title\n"
            "\tFirst body line\n"
            "-\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = self.compile_and_run(root, fixture)

            helpcontents = (
                root / "helpfiles" / "HELPCONTENTS"
            ).read_text(encoding="utf-8")
            all_names = (
                root / "helpfiles" / "ALL_NAMES"
            ).read_text(encoding="utf-8")
            helptemp = (root / "helptemp").read_text(encoding="utf-8")
            help_file = (
                root / "helpfiles" / "alpha"
            ).read_text(encoding="utf-8")

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn(
            "Help is available on the following:",
            helpcontents,
        )
        self.assertIn("alpha", all_names)
        self.assertIn("alpha", helptemp)
        self.assertIn("ALPHA     First help title", help_file)
        self.assertIn("First body line", help_file)

    def test_generates_subsection_file_and_names_entry(self) -> None:
        fixture = (
            "-\n"
            "ALPHA     First help title\n"
            "SUB     Subsection title\n"
            "\tSubsection body line\n"
            "-\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = self.compile_and_run(root, fixture)

            all_names = (
                root / "helpfiles" / "ALL_NAMES"
            ).read_text(encoding="utf-8")
            alpha_file = (
                root / "helpfiles" / "alpha"
            ).read_text(encoding="utf-8")
            sub_file = (
                root / "helpfiles" / "sub"
            ).read_text(encoding="utf-8")

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("alpha", all_names)
        self.assertIn("sub", all_names)
        self.assertIn("ALPHA     First help title", alpha_file)
        self.assertIn("Subsection body line", alpha_file)
        self.assertIn("SUB     Subsection title", sub_file)
        self.assertIn("Subsection body line", sub_file)

    def test_host_ci_runs_makehelp_roadmap_suite(self) -> None:
        workflow = (
            ROOT / ".github" / "workflows" / "ci.yaml"
        ).read_text(encoding="utf-8")

        unit_start = workflow.index("- name: Run wx Smoke Unit Tests")
        unit_end = workflow.index("- name: Run Python Static Checks")
        unit_step = workflow[unit_start:unit_end]

        static_start = workflow.index("- name: Run Python Static Checks")
        static_end = workflow.index("- name: Run wx Smoke Tests")
        static_step = workflow[static_start:static_end]

        self.assertIn(
            "python3 -m unittest "
            "tests/native/test_makehelp.py "
            "tests/native/test_wx_smoke.py",
            unit_step,
        )
        self.assertIn(
            "tests/native/test_makehelp.py",
            static_step,
        )


if __name__ == "__main__":
    unittest.main()
