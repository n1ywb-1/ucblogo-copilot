#!/usr/bin/env python3
"""Tests for the non-conformance register validator."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path
from runpy import run_path
from typing import cast


namespace = run_path(str(Path(__file__).with_name("ncrvalidator.py")))
validate_markdown = cast(
    Callable[[str], list[str]],
    namespace["validate_markdown"],
)


VALID_RESOLVED = """\
# Non-Conformance Register

### NCR-2026-12-04-001 — Invalid task worktree

- `NCR ID`: NCR-2026-12-04-001
- `UTC timestamp`: 2026-12-04T12:00:00Z
- `Detector`: Development Worker
- `Task/stage`: TEST-1 / TDD implementation
- `Repository/worktree`: n1ywb-1/ucblogo-copilot / /tmp/copilot/test-1
- `Branch`: copilot/test-1
- `Artifact/revision`: abc1234
- `Evidence`: QA-2026-12-04-001
- `Observed`: Work began before the approved worktree identity was verified.
- `Severity`: High
- `Impact`: One isolated implementation packet was at risk.
- `Andon`: No
- `Containment`: No file was changed; work stopped.
- `State`: RESOLVED
- `Correction owner`: Development Lead
- `Correction`: Recreated the task in the approved isolated worktree.
- `Validation`: Fresh preflight and git status passed.
- `Duplicate of`: N/A
- `Human approval`: Not required
- `Residual risks`: None identified.
"""


class NonConformanceValidatorTests(unittest.TestCase):
    """Validate NCR structure, state, and closure evidence."""

    def test_accepts_resolved_entry_without_andon(self) -> None:
        """Accept a complete immediately corrected NCR."""
        self.assertEqual(validate_markdown(VALID_RESOLVED), [])

    def test_accepts_blocked_andon_pending_human_approval(self) -> None:
        """Accept a complete blocked NCR while human approval is pending."""
        text = VALID_RESOLVED.replace(
            "- `Andon`: No",
            "- `Andon`: Yes",
        ).replace(
            "- `State`: RESOLVED",
            "- `State`: BLOCKED_ANDON",
        ).replace(
            (
                "- `Correction`: Recreated the task in the approved "
                "isolated worktree."
            ),
            (
                "- `Correction`: Recreate the task after the missing "
                "scope is approved."
            ),
        ).replace(
            "- `Validation`: Fresh preflight and git status passed.",
            "- `Validation`: Pending correction.",
        ).replace(
            "- `Human approval`: Not required",
            "- `Human approval`: Pending",
        )
        self.assertEqual(validate_markdown(text), [])

    def test_accepts_human_approved_andon_closure(self) -> None:
        """Accept a blocked NCR only after explicit human closure."""
        text = VALID_RESOLVED.replace(
            "- `Andon`: No",
            "- `Andon`: Yes",
        ).replace(
            "- `State`: RESOLVED",
            "- `State`: HUMAN_APPROVED_CLOSED",
        ).replace(
            "- `Human approval`: Not required",
            "- `Human approval`: Approved by human maintainer on 2026-12-04.",
        )
        self.assertEqual(validate_markdown(text), [])

    def test_rejects_missing_required_field(self) -> None:
        """Reject an NCR that cannot support later review."""
        text = VALID_RESOLVED.replace("- `Evidence`: QA-2026-12-04-001\n", "")
        errors = validate_markdown(text)
        self.assertTrue(
            any(
                "missing required field Evidence" in error
                for error in errors
            )
        )

    def test_rejects_invalid_state_and_title_id_mismatch(self) -> None:
        """Reject unrecognized states and mismatched record identity."""
        invalid_state = VALID_RESOLVED.replace(
            "- `State`: RESOLVED",
            "- `State`: FIXED",
        )
        self.assertTrue(
            any(
                "invalid State" in error
                for error in validate_markdown(invalid_state)
            )
        )

        mismatched_id = VALID_RESOLVED.replace(
            "- `NCR ID`: NCR-2026-12-04-001",
            "- `NCR ID`: NCR-2026-12-04-002",
        )
        self.assertTrue(
            any(
                "does not match heading" in error
                for error in validate_markdown(mismatched_id)
            )
        )

    def test_rejects_premature_or_unapproved_resolution(self) -> None:
        """Do not permit resolved Andons or pending human-approved closure."""
        andon_resolved = VALID_RESOLVED.replace(
            "- `Andon`: No",
            "- `Andon`: Yes",
        )
        self.assertTrue(
            any(
                "Andon NCR" in error
                for error in validate_markdown(andon_resolved)
            )
        )

        closed_without_approval = VALID_RESOLVED.replace(
            "- `Andon`: No",
            "- `Andon`: Yes",
        ).replace(
            "- `State`: RESOLVED",
            "- `State`: HUMAN_APPROVED_CLOSED",
        )
        self.assertTrue(
            any(
                "human approval" in error
                for error in validate_markdown(closed_without_approval)
            )
        )

    def test_rejects_duplicate_ids_and_duplicate_without_source(self) -> None:
        """Require unique NCR IDs and identify the source duplicate."""
        repeated_entry = VALID_RESOLVED.split(
            "# Non-Conformance Register\n",
            1,
        )[1]
        repeated = VALID_RESOLVED + "\n" + repeated_entry
        self.assertTrue(
            any(
                "duplicate NCR ID" in error
                for error in validate_markdown(repeated)
            )
        )

        duplicate = VALID_RESOLVED.replace(
            "- `State`: RESOLVED",
            "- `State`: DUPLICATE",
        )
        self.assertTrue(
            any(
                "Duplicate of" in error
                for error in validate_markdown(duplicate)
            )
        )

    def test_duplicate_must_reference_an_existing_ncr(self) -> None:
        """Reject dangling and self-referential duplicate links."""
        dangling = VALID_RESOLVED.replace(
            "- `State`: RESOLVED",
            "- `State`: DUPLICATE",
        ).replace(
            "- `Duplicate of`: N/A",
            "- `Duplicate of`: NCR-2026-12-04-999",
        )
        self.assertTrue(
            any(
                "Duplicate of target does not exist" in error
                for error in validate_markdown(dangling)
            )
        )

        self_reference = dangling.replace(
            "- `Duplicate of`: NCR-2026-12-04-999",
            "- `Duplicate of`: NCR-2026-12-04-001",
        )
        self.assertTrue(
            any(
                "cannot reference itself" in error
                for error in validate_markdown(self_reference)
            )
        )

    def test_cli_validates_multiple_files(self) -> None:
        """Return distinct process codes for valid and invalid registers."""
        script = Path(__file__).with_name("ncrvalidator.py")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            valid = root / "valid.md"
            invalid = root / "invalid.md"
            valid.write_text(VALID_RESOLVED, encoding="utf-8")
            invalid.write_text(
                VALID_RESOLVED.replace("- `State`: RESOLVED\n", ""),
                encoding="utf-8",
            )

            valid_result = subprocess.run(
                [sys.executable, str(script), str(valid)],
                capture_output=True,
                check=False,
                text=True,
            )
            invalid_result = subprocess.run(
                [sys.executable, str(script), str(invalid)],
                capture_output=True,
                check=False,
                text=True,
            )

        self.assertEqual(valid_result.returncode, 0, valid_result.stderr)
        self.assertNotEqual(invalid_result.returncode, 0)
        self.assertIn("missing required field State", invalid_result.stderr)


if __name__ == "__main__":
    unittest.main()
