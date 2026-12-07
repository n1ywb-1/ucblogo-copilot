#!/usr/bin/env python3
"""Tests for deterministic corrective-action queue selection."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path
from runpy import run_path
from typing import Any, cast


namespace = run_path(str(Path(__file__).with_name("caqueue.py")))
QueuePlanner = Callable[
    [list[dict[str, Any]], list[dict[str, Any]], int],
    dict[str, Any],
]
plan_queue = cast(
    QueuePlanner,
    namespace["plan_queue"],
)
QueueError = cast(type[Exception], namespace["QueueError"])


def canonical_issue(
    number: int,
    ncr_id: str,
    *,
    state: str = "OPEN",
    severity: str = "Medium",
    repository: str = "n1ywb-1/ucblogo-copilot",
    marker: str = "<!-- ucblogo-ncr-v1 -->",
) -> dict[str, Any]:
    """Return one complete canonical NCR fixture."""
    return {
        "number": number,
        "state": "OPEN",
        "title": "[NCR] " + ncr_id + ": Test defect",
        "body": (
            marker
            + "\n\n"
            + "## Repository/worktree\n\n"
            + "`"
            + repository
            + "` / `/tmp/copilot/test`\n\n"
            + "## Severity\n\n"
            + severity
            + "\n\n"
            + "## Proposed correction / owner / allowed scope\n\n"
            + "Host-only correction in one PR.\n\n"
            + "## Target checks\n\n"
            + "Focused regression and strict checks.\n\n"
            + "## NCR state\n\n"
            + state
            + "\n"
        ),
        "labels": [{"name": "ncr"}],
        "createdAt": "2026-12-01T00:00:00Z",
    }


def queue_pr(
    number: int,
    *,
    title: str = "Correct a queued NCR",
    body: str = "Evidence is under review.",
    head_ref: str = "copilot/ca-candidate",
) -> dict[str, Any]:
    """Return one open corrective draft PR fixture."""
    return {
        "number": number,
        "state": "OPEN",
        "isDraft": True,
        "headRefName": head_ref,
        "title": title,
        "body": body,
        "labels": [
            {"name": "automation"},
            {"name": "corrective-action"},
        ],
    }


class CorrectiveActionQueueTests(unittest.TestCase):
    """Validate queue selection and safe dispatch boundaries."""

    def test_selects_highest_priority_host_candidate(self) -> None:
        """Prefer contained/high severity host work and skip blocked/source."""
        blocked = canonical_issue(
            1,
            "NCR-2026-12-01-001",
            state="BLOCKED_ANDON",
            severity="Critical",
        )
        source = canonical_issue(
            2,
            "NCR-2026-12-02-002",
            repository="n1ywb-1/ucblogo-code",
            severity="Critical",
        )
        open_high = canonical_issue(
            3,
            "NCR-2026-12-03-003",
            severity="High",
        )
        contained_medium = canonical_issue(
            4,
            "NCR-2026-12-04-004",
            state="CONTAINED",
            severity="Medium",
        )
        plan = plan_queue(
            [blocked, source, open_high, contained_medium],
            [],
            10,
        )
        selection = cast(dict[str, Any], plan["selection"])
        self.assertEqual(selection["issue_number"], 4)
        self.assertEqual(
            selection["ncr_id"],
            "NCR-2026-12-04-004",
        )
        self.assertTrue(plan["dispatch_allowed"])

    def test_rejects_duplicate_ncr_ids(self) -> None:
        """Fail closed when one exact NCR ID has multiple open issues."""
        first = canonical_issue(10, "NCR-2026-12-05-010")
        second = canonical_issue(11, "NCR-2026-12-05-010")
        with self.assertRaises(QueueError):
            plan_queue([first, second], [], 10)

    def test_stops_at_combined_queue_cap(self) -> None:
        """Do not select another item once the combined cap is full."""
        issue = canonical_issue(20, "NCR-2026-12-06-020")
        plan = plan_queue([issue], [], 1)
        self.assertIsNone(plan["selection"])
        self.assertFalse(plan["dispatch_allowed"])
        self.assertEqual(plan["stop_reason"], "queue_cap_reached")

    def test_skips_issue_with_open_draft_pr(self) -> None:
        """Deduplicate a canonical NCR already represented by a draft PR."""
        issue = canonical_issue(30, "NCR-2026-12-07-030")
        pr = queue_pr(
            31,
            body=(
                "Corrects NCR-2026-12-07-030 and resolves "
                "https://github.com/n1ywb-1/ucblogo-copilot/issues/30."
            ),
        )
        plan = plan_queue([issue], [pr], 10)
        self.assertIsNone(plan["selection"])
        skipped = cast(list[dict[str, Any]], plan["skipped"])
        self.assertTrue(
            any(
                item["issue_number"] == 30
                and item["reason"] == "open_draft_pr_exists"
                for item in skipped
            )
        )

    def test_rejects_noncanonical_issue_marker(self) -> None:
        """Ignore markerless issues before any dispatch decision."""
        issue = canonical_issue(
            40,
            "NCR-2026-12-07-040",
            marker="<-- wrong -->",
        )
        plan = plan_queue([issue], [], 10)
        self.assertIsNone(plan["selection"])
        self.assertEqual(plan["queue"]["canonical_ncr_count"], 0)

    def test_cli_writes_deterministic_plan(self) -> None:
        """Write one machine-readable queue plan through the CLI."""
        script = Path(__file__).with_name("caqueue.py")
        issue = canonical_issue(50, "NCR-2026-12-07-050")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            issues = root / "issues.json"
            pull_requests = root / "pull-requests.json"
            output = root / "plan.json"
            issues.write_text(json.dumps([issue]), encoding="utf-8")
            pull_requests.write_text("[]", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--issues",
                    str(issues),
                    "--pull-requests",
                    str(pull_requests),
                    "--cap",
                    "10",
                    "--output",
                    str(output),
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            evidence = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(
                evidence["selection"]["ncr_id"],
                "NCR-2026-12-07-050",
            )
            self.assertEqual(evidence["queue"]["combined_count"], 1)

    def test_scheduler_workflow_is_manual_and_disabled_by_default(
        self,
    ) -> None:
        """Keep scheduling disabled and dispatch the pilot only explicitly."""
        workflow = (
            Path(__file__).parents[1]
            / ".github"
            / "workflows"
            / "corrective-action-scheduler.yaml"
        )
        text = workflow.read_text(encoding="utf-8")
        self.assertIn("workflow_dispatch:", text)
        self.assertNotIn("schedule:", text)
        self.assertIn("dispatch_pilot:", text)
        self.assertIn("default: false", text)
        self.assertIn("scripts/caqueue.py", text)
        self.assertIn(
            "gh workflow run corrective-action-pilot.lock.yml",
            text,
        )
        self.assertIn("actions: write", text)
        self.assertNotIn("COPILOT_GITHUB_TOKEN", text)


if __name__ == "__main__":
    unittest.main()
