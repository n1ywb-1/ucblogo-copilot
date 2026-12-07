#!/usr/bin/env python3
"""Tests for the cloud retrospective and corrective-action trigger helper."""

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
from unittest.mock import patch


namespace = run_path(str(Path(__file__).with_name("retrocheck.py")))
validate_record = cast(
    Callable[[object, str, str, list[str]], list[str]],
    namespace["validate_record"],
)
validate_record_flexible = cast(
    Callable[..., list[str]],
    namespace["validate_record"],
)
extract_pr_record = cast(
    Callable[[str], dict[str, Any] | None],
    namespace["extract_pr_record"],
)
summarize_ncr_issues = cast(
    Callable[
        [list[dict[str, Any]]],
        tuple[list[str], list[str], list[str]],
    ],
    namespace["summarize_ncr_issues"],
)


REPOSITORY = "n1ywb-1/ucblogo-copilot"
TARGET_SHA = "a" * 40

def valid_ncr_issue(
    ncr_id: str = "NCR-2026-12-04-001",
    *,
    state: str = "OPEN",
    andon: str = "No",
) -> dict[str, Any]:
    """Return a canonical open NCR issue fixture."""
    return {
        "number": 44,
        "title": f"[NCR] {ncr_id}: Valid incident",
        "state": "OPEN",
        "body": (
            "<!-- ucblogo-ncr-v1 -->\n\n"
            "### NCR state\n\n"
            f"{state}\n\n"
            "### Andon\n\n"
            f"{andon}\n"
        ),
        "labels": [{"name": "ncr"}],
    }


def valid_record(*, disposition: str = "retrospective") -> dict[str, Any]:
    """Return a complete canonical retrospective or N/A record."""
    record: dict[str, Any] = {
        "schema": "ucblogo-copilot-retrospective-n-a/v1",
        "kind": disposition,
        "target": {
            "repository": REPOSITORY,
            "artifact": f"{REPOSITORY}@{TARGET_SHA}",
            "revision": TARGET_SHA,
        },
        "task": {
            "id": "CA-0006-CLOUD-RETRO",
            "stage": "Code Review",
        },
        "qa_review_evidence": [
            "Independent QA validated the exact target record.",
        ],
        "open_ncrs": [],
        "residual_risks": [
            "Scheduler behavior remains future and disabled.",
        ],
        "next_action": "Human review only; do not merge or enable scheduler.",
        "approval_state": "pending",
    }
    if disposition == "N/A":
        record["approval_state"] = "not_required"
        record["n_a"] = {
            "reason": (
                "No source corrective-action change was requested for this "
                "exact target."
            ),
            "exact_target": TARGET_SHA,
        }
    return record


class RetroCheckTests(unittest.TestCase):
    """Validate canonical records and trigger evidence boundaries."""

    def test_workflow_declares_triggers_and_no_mutation(self) -> None:
        """Keep PR 8 deterministic, cloud-only, and scheduler-disabled."""
        workflow = (
            Path(__file__).parents[1]
            / ".github"
            / "workflows"
            / "corrective-actions.yaml"
        )
        if not workflow.is_file():
            self.fail("cloud corrective-action workflow is missing")
        text = workflow.read_text(encoding="utf-8")
        for trigger in (
            "push:",
            "pull_request:",
            "workflow_dispatch:",
            "schedule:",
        ):
            self.assertIn(trigger, text)
        for activity in (
            "- opened",
            "- synchronize",
            "- reopened",
            "- edited",
            "- ready_for_review",
        ):
            self.assertIn(activity, text)
        self.assertIn("actions/checkout@v4", text)
        self.assertIn("scripts/retrocheck.py", text)
        self.assertIn("gh issue list", text)
        self.assertIn("createdAt", text)
        self.assertIn("--ncr-issues", text)
        self.assertIn("issues: read", text)
        self.assertIn("actions/upload-artifact@v4", text)
        self.assertIn(
            "(github.event_name == 'workflow_dispatch' "
            "&& inputs.target_sha) || github.sha",
            text,
        )
        prohibited = (
            "gh pr create",
            "gh issue create",
            "gh issue edit",
            "gh issue close",
            "git push",
            "git merge",
            "deploy",
        )
        for phrase in prohibited:
            self.assertNotIn(phrase, text.casefold())

    def test_accepts_complete_retrospective(self) -> None:
        """Accept a complete exact-target retrospective."""
        self.assertEqual(
            validate_record(valid_record(), TARGET_SHA, REPOSITORY, []),
            [],
        )

    def test_accepts_complete_na_with_reason_and_exact_target(self) -> None:
        """Accept N/A only with a reason and exact target."""
        record = valid_record(disposition="N/A")
        self.assertEqual(
            validate_record(record, TARGET_SHA, REPOSITORY, []),
            [],
        )

    def test_rejects_stale_or_missing_na_identity(self) -> None:
        """Reject stale revisions and incomplete N/A identity."""
        stale = valid_record(disposition="N/A")
        stale["target"] = dict(cast(dict[str, Any], stale["target"]))
        cast(dict[str, Any], stale["target"])["revision"] = "b" * 40
        stale_errors = validate_record(
            stale,
            TARGET_SHA,
            REPOSITORY,
            [],
        )
        self.assertTrue(
            any("revision" in error for error in stale_errors),
        )

        missing_na = valid_record(disposition="N/A")
        del missing_na["n_a"]
        missing_errors = validate_record(
            missing_na,
            TARGET_SHA,
            REPOSITORY,
            [],
        )
        self.assertTrue(
            any("N/A" in error for error in missing_errors),
        )

    def test_rejects_missing_or_mismatched_fields(self) -> None:
        """Reject incomplete, stale, or wrong-repository records."""
        missing = valid_record()
        del missing["next_action"]
        errors = validate_record(missing, TARGET_SHA, REPOSITORY, [])
        self.assertTrue(any("next_action" in error for error in errors))

        wrong_repository = valid_record()
        cast(dict[str, Any], wrong_repository["target"])[
            "repository"
        ] = "other/repository"
        errors = validate_record(
            wrong_repository,
            TARGET_SHA,
            REPOSITORY,
            [],
        )
        self.assertTrue(
            any("repository" in error for error in errors),
        )

        wrong_artifact = valid_record()
        cast(dict[str, Any], wrong_artifact["target"])[
            "artifact"
        ] = "unbound-text"
        errors = validate_record(
            wrong_artifact,
            TARGET_SHA,
            REPOSITORY,
            [],
        )
        self.assertTrue(
            any("target.artifact" in error for error in errors),
        )

        wrong_task = valid_record()
        cast(dict[str, Any], wrong_task["task"])[
            "id"
        ] = "CA-9999-OTHER-TASK"
        errors = validate_record(
            wrong_task,
            TARGET_SHA,
            REPOSITORY,
            [],
        )
        self.assertTrue(
            any("task.id" in error for error in errors),
        )

    def test_rejects_noncanonical_record_path(self) -> None:
        """Bind changed-file records to the exact target-SHA filename."""
        errors = validate_record_flexible(
            valid_record(),
            TARGET_SHA,
            REPOSITORY,
            [],
            canonical_path="docs/quality/retrospectives/random.json",
        )
        self.assertTrue(
            any("canonical" in error for error in errors),
        )

    def test_open_ncr_summary_requires_current_record_ids(self) -> None:
        """Require the record to name the actual open NCR set."""
        open_ncr = [
            valid_ncr_issue(
                "NCR-2026-12-04-002",
                state="OPEN",
                andon="No",
            )
        ]
        ids, states, andons = summarize_ncr_issues(open_ncr)
        self.assertEqual(ids, ["NCR-2026-12-04-002"])
        self.assertEqual(states, ["OPEN"])
        self.assertEqual(andons, ["No"])

        record = valid_record()
        record["open_ncrs"] = ["NCR-2026-12-04-002"]
        errors = validate_record(
            record,
            TARGET_SHA,
            REPOSITORY,
            ["NCR-2026-12-04-002"],
        )
        self.assertEqual(errors, [])

    def test_summarizes_live_issue_status_shapes(self) -> None:
        """Accept canonical titles and legacy/issue-form status bodies."""
        legacy = valid_ncr_issue("NCR-2026-12-06-019")
        legacy.update(
            {
                "number": 19,
                "title": "[NCR] Phase 1 PR 3 review",
                "createdAt": "2026-12-06T12:00:00Z",
                "body": "# NCR\n\n- **Status:** OPEN\n- **Andon:** No",
            }
        )
        blocked = valid_ncr_issue("NCR-2026-12-06-020")
        blocked.update(
            {
                "number": 20,
                "title": "[NCR] Upstream PR release gate",
                "createdAt": "2026-12-06T12:00:00Z",
                "body": "# NCR\n\n- **Status:** BLOCKED_ANDON",
            }
        )
        pending = valid_ncr_issue("NCR-2026-12-06-021")
        pending.update(
            {
                "number": 21,
                "title": "[NCR] Wrong makehelp patch",
                "createdAt": "2026-12-06T12:00:00Z",
                "body": (
                    "# NCR\n\n"
                    "- **Status:** PENDING_UPSTREAM_MERGE"
                ),
            }
        )
        explicit = valid_ncr_issue("NCR-2026-12-06-003")
        explicit.update(
            {
                "number": 23,
                "title": "[NCR] Cloud release-gate handoff",
                "createdAt": "2026-12-06T12:00:00Z",
                "body": (
                    "# NCR\n\n"
                    "- **Status:** OPEN\n"
                    "- NCR ID: NCR-2026-12-06-003"
                ),
            }
        )

        ids, states, andons = summarize_ncr_issues(
            [blocked, legacy, pending, explicit]
        )
        self.assertEqual(
            ids,
            [
                "NCR-2026-12-06-003",
                "NCR-2026-12-06-019",
                "NCR-2026-12-06-020",
                "NCR-2026-12-06-021",
            ],
        )
        self.assertEqual(
            states,
            ["OPEN", "OPEN", "BLOCKED_ANDON", "OPEN"],
        )
        self.assertEqual(andons, ["No", "No", "Yes", "No"])

    def test_extracts_supplied_pr_record_marker(self) -> None:
        """Parse an exact PR-body canonical record marker."""
        record = valid_record()
        body = (
            "Draft PR summary\n\n"
            "<!-- retrocheck-record\n"
            + json.dumps(record, sort_keys=True)
            + "\n-->"
        )
        extracted = extract_pr_record(body)
        self.assertIsNotNone(extracted)
        if extracted is None:
            self.fail("expected a PR-body retrospective record")
        self.assertEqual(extracted["schema"], record["schema"])

    def test_cli_writes_valid_evidence_and_rejects_stale_target(self) -> None:
        """Exercise machine-readable evidence and stale-record failure."""
        script = Path(__file__).with_name("retrocheck.py")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            record = root / "record.json"
            ncr_issues = root / "ncr-issues.json"
            valid_output = root / "valid.json"
            stale_output = root / "stale.json"

            record.write_text(
                json.dumps(valid_record()),
                encoding="utf-8",
            )
            ncr_issues.write_text(
                json.dumps([]),
                encoding="utf-8",
            )

            valid = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--event-name",
                    "workflow_dispatch",
                    "--repository",
                    REPOSITORY,
                    "--ref",
                    "refs/heads/copilot/ca-cloud-retrospective",
                    "--head-sha",
                    TARGET_SHA,
                    "--target-sha",
                    TARGET_SHA,
                    "--record",
                    str(record),
                    "--repository-root",
                    str(root),
                    "--ncr-issues",
                    str(ncr_issues),
                    "--output",
                    str(valid_output),
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(valid.returncode, 0, valid.stderr)
            valid_evidence = json.loads(
                valid_output.read_text(encoding="utf-8")
            )
            self.assertEqual(
                valid_evidence["target"]["head_sha"],
                TARGET_SHA,
            )
            self.assertEqual(
                valid_evidence["retrospective"]["verdict"],
                "valid",
            )
            self.assertEqual(
                valid_evidence["target"]["target_sha"],
                TARGET_SHA,
            )
            self.assertEqual(
                valid_evidence["target"]["head_ref"],
                "refs/heads/copilot/ca-cloud-retrospective",
            )

            stale_record = valid_record()
            stale_record["target"] = dict(
                cast(dict[str, Any], stale_record["target"])
            )
            cast(dict[str, Any], stale_record["target"])[
                "revision"
            ] = "b" * 40
            record.write_text(
                json.dumps(stale_record),
                encoding="utf-8",
            )
            stale = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--event-name",
                    "workflow_dispatch",
                    "--repository",
                    REPOSITORY,
                    "--ref",
                    "refs/heads/copilot/ca-cloud-retrospective",
                    "--head-sha",
                    TARGET_SHA,
                    "--target-sha",
                    TARGET_SHA,
                    "--record",
                    str(record),
                    "--repository-root",
                    str(root),
                    "--ncr-issues",
                    str(ncr_issues),
                    "--output",
                    str(stale_output),
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(stale.returncode, 1)
            stale_evidence = json.loads(
                stale_output.read_text(encoding="utf-8")
            )
            self.assertEqual(
                stale_evidence["retrospective"]["verdict"],
                "stale",
            )

    def test_manual_supplied_path_stays_in_repository(self) -> None:
        """Reject absolute and parent-escaping supplied record paths."""
        script = Path(__file__).with_name("retrocheck.py")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            outside = root.parent / "outside-retro.json"
            outside.write_text(json.dumps(valid_record()), encoding="utf-8")
            try:
                for index, supplied in enumerate(
                    (
                        str(outside),
                        "../outside-retro.json",
                    )
                ):
                    result = subprocess.run(
                        [
                            sys.executable,
                            str(script),
                            "--event-name",
                            "workflow_dispatch",
                            "--repository",
                            REPOSITORY,
                            "--ref",
                            "refs/heads/test",
                            "--head-sha",
                            TARGET_SHA,
                            "--target-sha",
                            TARGET_SHA,
                            "--record",
                            supplied,
                            "--repository-root",
                            str(root),
                            "--output",
                            str(root / f"rejected-{index}.json"),
                        ],
                        check=False,
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("inside the repository root", result.stderr)
            finally:
                outside.unlink(missing_ok=True)

    def test_push_schedule_and_pr_event_identity(self) -> None:
        """Keep exact event identity distinct for each trigger mode."""
        main = namespace["main"]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            ncr_issues = root / "ncr-issues.json"
            ncr_issues.write_text(json.dumps([]), encoding="utf-8")
            changed_file_patcher = patch.dict(
                main.__globals__,
                {
                    "_changed_files": lambda _root, _base, _head: [],
                    "_push_changed_files": (
                        lambda _root, _base, _head: []
                    ),
                },
            )
            changed_file_patcher.start()
            self.addCleanup(changed_file_patcher.stop)

            push_output = root / "push.json"
            push_event = root / "push-event.json"
            push_event.write_text(
                json.dumps(
                    {
                        "name": "push",
                        "before": "b" * 40,
                        "after": TARGET_SHA,
                    }
                ),
                encoding="utf-8",
            )
            push_status = main(
                [
                    "--event-name",
                    "push",
                    "--repository-root",
                    str(root),
                    "--event-file",
                    str(push_event),
                    "--ncr-issues",
                    str(ncr_issues),
                    "--ref",
                    "refs/heads/test",
                    "--output",
                    str(push_output),
                ]
            )
            self.assertEqual(push_status, 0)
            push_evidence = json.loads(
                push_output.read_text(encoding="utf-8")
            )
            self.assertEqual(
                push_evidence["target"]["head_ref"],
                "refs/heads/test",
            )
            self.assertEqual(
                push_evidence["target"]["target_sha"],
                TARGET_SHA,
            )
            self.assertEqual(
                push_evidence["target"]["head_sha"],
                TARGET_SHA,
            )
            self.assertEqual(
                push_evidence["target"]["base_sha"],
                "b" * 40,
            )
            self.assertEqual(
                push_evidence["target"]["push_before_sha"],
                "b" * 40,
            )
            self.assertEqual(
                push_evidence["target"]["push_after_sha"],
                TARGET_SHA,
            )

            pr_output = root / "pr.json"
            pr_event = root / "pr-event.json"
            record = valid_record()
            pr_event.write_text(
                json.dumps(
                    {
                        "name": "pull_request",
                        "pull_request": {
                            "number": 44,
                            "head": {
                                "sha": TARGET_SHA,
                                "ref": "copilot/topic",
                            },
                            "base": {
                                "sha": "b" * 40,
                            },
                            "body": (
                                "<!-- retrocheck-record\n"
                                + json.dumps(record)
                                + "\n-->"
                            ),
                        },
                    }
                ),
                encoding="utf-8",
            )
            pr_status = main(
                [
                    "--event-name",
                    "pull_request",
                    "--repository-root",
                    str(root),
                    "--event-file",
                    str(pr_event),
                    "--ncr-issues",
                    str(ncr_issues),
                    "--output",
                    str(pr_output),
                ]
            )
            self.assertEqual(pr_status, 0)
            pr_evidence = json.loads(
                pr_output.read_text(encoding="utf-8")
            )
            self.assertEqual(
                pr_evidence["target"]["head_sha"],
                TARGET_SHA,
            )
            self.assertEqual(
                pr_evidence["target"]["head_ref"],
                "copilot/topic",
            )
            self.assertEqual(
                pr_evidence["target"]["ref"],
                "refs/pull/44/head",
            )
            self.assertEqual(
                pr_evidence["target"]["pr_number"],
                44,
            )
            self.assertEqual(
                pr_evidence["target"]["pr_base_sha"],
                "b" * 40,
            )
            self.assertEqual(
                pr_evidence["target"]["pr_head_sha"],
                TARGET_SHA,
            )

            schedule_output = root / "schedule.json"
            schedule_status = main(
                [
                    "--event-name",
                    "schedule",
                    "--repository-root",
                    str(root),
                    "--head-sha",
                    TARGET_SHA,
                    "--target-sha",
                    TARGET_SHA,
                    "--ncr-issues",
                    str(ncr_issues),
                    "--output",
                    str(schedule_output),
                ]
            )
            self.assertEqual(schedule_status, 0)
            schedule_evidence = json.loads(
                schedule_output.read_text(encoding="utf-8")
            )
            self.assertEqual(
                schedule_evidence["target"]["target_sha"],
                TARGET_SHA,
            )
            self.assertEqual(
                schedule_evidence["target"]["head_sha"],
                TARGET_SHA,
            )

            mismatched_schedule = main(
                [
                    "--event-name",
                    "schedule",
                    "--repository-root",
                    str(root),
                    "--head-sha",
                    TARGET_SHA,
                    "--target-sha",
                    "b" * 40,
                    "--ncr-issues",
                    str(ncr_issues),
                    "--output",
                    str(root / "schedule-mismatch.json"),
                ]
            )
            self.assertEqual(mismatched_schedule, 1)

    def test_pr_body_does_not_bypass_noncanonical_changed_file(self) -> None:
        """Reject a noncanonical record changed beside a valid PR body."""
        main = namespace["main"]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            ncr_issues = root / "ncr-issues.json"
            ncr_issues.write_text(json.dumps([]), encoding="utf-8")
            event_file = root / "event.json"
            event_file.write_text(
                json.dumps(
                    {
                        "name": "pull_request",
                        "pull_request": {
                            "number": 45,
                            "head": {
                                "sha": TARGET_SHA,
                                "ref": "copilot/topic",
                            },
                            "base": {"sha": "b" * 40},
                            "body": (
                                "<!-- retrocheck-record\n"
                                + json.dumps(valid_record())
                                + "\n-->"
                            ),
                        },
                    }
                ),
                encoding="utf-8",
            )
            with patch.dict(
                main.__globals__,
                {
                    "_changed_files": (
                        lambda _root, _base, _head: [
                            "docs/quality/retrospectives/random.json"
                        ]
                    ),
                },
            ):
                result = main(
                    [
                        "--event-name",
                        "pull_request",
                        "--repository-root",
                        str(root),
                        "--event-file",
                        str(event_file),
                        "--ncr-issues",
                        str(ncr_issues),
                        "--output",
                        str(root / "coexistence.json"),
                    ]
                )
            self.assertEqual(result, 1)

    def test_rejects_incomplete_event_identities(self) -> None:
        """Require exact push, PR, schedule, and dispatch identity fields."""
        main = namespace["main"]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            ncr_issues = root / "ncr-issues.json"
            ncr_issues.write_text(json.dumps([]), encoding="utf-8")
            cases: list[dict[str, Any]] = [
                {
                    "name": "push",
                    "after": TARGET_SHA,
                },
                {
                    "name": "pull_request",
                    "pull_request": {
                        "head": {
                            "sha": TARGET_SHA,
                            "ref": "copilot/topic",
                        },
                        "base": {"sha": "b" * 40},
                    },
                },
                {
                    "name": "schedule",
                },
                {
                    "name": "workflow_dispatch",
                },
            ]
            for index, event in enumerate(cases):
                event_file = root / f"event-{index}.json"
                event_file.write_text(
                    json.dumps(event),
                    encoding="utf-8",
                )
                arguments = [
                    "--event-name",
                    str(event["name"]),
                    "--repository-root",
                    str(root),
                    "--event-file",
                    str(event_file),
                    "--ncr-issues",
                    str(ncr_issues),
                    "--output",
                    str(root / f"output-{index}.json"),
                ]
                if event["name"] == "workflow_dispatch":
                    arguments.extend(
                        [
                            "--head-sha",
                            TARGET_SHA,
                            "--target-sha",
                            "b" * 40,
                        ]
                    )
                result = main(arguments)
                self.assertEqual(result, 1)

            missing_ref = root / "missing-ref.json"
            missing_ref.write_text(
                json.dumps(
                    {
                        "name": "pull_request",
                        "pull_request": {
                            "number": 46,
                            "head": {"sha": TARGET_SHA},
                            "base": {"sha": "b" * 40},
                        },
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(
                main(
                    [
                        "--event-name",
                        "pull_request",
                        "--repository-root",
                        str(root),
                        "--event-file",
                        str(missing_ref),
                        "--ncr-issues",
                        str(ncr_issues),
                        "--output",
                        str(root / "missing-ref-output.json"),
                    ]
                ),
                1,
            )

    def test_rejects_repository_override(self) -> None:
        """Do not accept evidence for a different repository identity."""
        main = namespace["main"]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            ncr_issues = root / "ncr-issues.json"
            ncr_issues.write_text(json.dumps([]), encoding="utf-8")
            result = main(
                [
                    "--event-name",
                    "schedule",
                    "--repository",
                    "other/repository",
                    "--repository-root",
                    str(root),
                    "--head-sha",
                    TARGET_SHA,
                    "--target-sha",
                    TARGET_SHA,
                    "--ncr-issues",
                    str(ncr_issues),
                    "--output",
                    str(root / "repository.json"),
                ]
            )
            self.assertEqual(result, 1)


if __name__ == "__main__":
    unittest.main()
