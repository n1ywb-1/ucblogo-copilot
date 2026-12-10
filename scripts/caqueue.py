#!/usr/bin/env python3
"""Plan one deterministic corrective-action scheduler dispatch.

The helper consumes repository issue and pull-request JSON captured by the
workflow. It protects against incomplete 1000-item fetch evidence, computes
informational queue counts, and then selects one exact candidate. It validates
canonical NCR identities and excludes unsupported or already-linked work. It
never calls GitHub, writes repository state, dispatches a workflow, or creates
an issue or pull request.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, TypedDict


SCHEMA = "ucblogo-copilot/corrective-action-queue-plan/v1"
REPOSITORY = "n1ywb-1/ucblogo-copilot"
QUEUE_FETCH_LIMIT = 1000
NCR_MARKER = "<!-- ucblogo-ncr-v1 -->"
NCR_TITLE = re.compile(
    r"^\[NCR\] (?P<ncr_id>NCR-\d{4}-\d{2}-\d{2}-\d{3}): (?P<summary>.+)$"
)
NCR_ID = re.compile(r"NCR-\d{4}-\d{2}-\d{2}-\d{3}")
VALID_NCR_STATES = {
    "OPEN",
    "CONTAINED",
    "FIXED_PENDING_VERIFY",
    "RESOLVED",
    "BLOCKED_ANDON",
    "HUMAN_APPROVED_CLOSED",
    "DUPLICATE",
}
SELECTABLE_NCR_STATES = {"OPEN", "CONTAINED"}
STATE_PRIORITY = {"CONTAINED": 0, "OPEN": 1}
SEVERITY_PRIORITY = {
    "Critical": 0,
    "High": 1,
    "Medium": 2,
    "Low": 3,
}
SOURCE_REPOSITORIES = (
    "n1ywb-1/ucblogo-code",
    "jrincayc/ucblogo-code",
)


class QueueError(ValueError):
    """Queue evidence or configuration is invalid."""


class QueueSelection(TypedDict):
    """One exact queue item selected for manual pilot dispatch."""

    issue_number: int
    ncr_id: str
    title: str
    state: str
    severity: str
    created_at: str


class QueueSkip(TypedDict):
    """One canonical queue item excluded with a stable reason."""

    issue_number: int
    ncr_id: str
    reason: str


class QueueSummary(TypedDict):
    """Informational corrective queue counts."""

    canonical_ncr_count: int
    corrective_draft_pr_count: int
    combined_count: int


class QueuePlan(TypedDict):
    """Machine-readable deterministic scheduler result."""

    schema: str
    repository: str
    queue: QueueSummary
    selection: QueueSelection | None
    skipped: list[QueueSkip]
    dispatch_allowed: bool
    stop_reason: str


def _read_json_list(path: Path, description: str) -> list[dict[str, Any]]:
    """Read a JSON array containing only objects."""
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        message = "cannot read valid " + description + " JSON"
        raise QueueError(message) from error
    if not isinstance(value, list):
        raise QueueError(description + " JSON must be an array")
    result: list[dict[str, Any]] = []
    for item in value:
        if not isinstance(item, dict):
            raise QueueError(description + " JSON must contain only objects")
        result.append(item)
    return result


def _text(mapping: dict[str, Any], field: str) -> str:
    """Return one string field, or an empty string."""
    value = mapping.get(field)
    return value if isinstance(value, str) else ""


def _positive_integer(mapping: dict[str, Any], field: str) -> int | None:
    """Return one positive integer field."""
    value = mapping.get(field)
    if not isinstance(value, int) or value <= 0:
        return None
    return value


def _label_names(mapping: dict[str, Any]) -> set[str]:
    """Return validated label names from one GitHub object."""
    labels = mapping.get("labels")
    if not isinstance(labels, list):
        return set()
    names: set[str] = set()
    for label in labels:
        if not isinstance(label, dict):
            continue
        name = label.get("name")
        if isinstance(name, str):
            names.add(name)
    return names


def _section(body: str, heading: str) -> str:
    """Return one level-2 or level-3 Markdown section."""
    wanted = heading.casefold()
    inside = False
    lines: list[str] = []
    for line in body.splitlines():
        stripped = line.strip()
        is_heading = stripped.startswith("## ") or stripped.startswith("### ")
        if is_heading:
            name = stripped.lstrip("#").strip().casefold()
            if inside:
                break
            if name == wanted:
                inside = True
            continue
        if inside:
            lines.append(stripped)
    return "\n".join(lines).strip()


def _state(body: str) -> str:
    """Extract one canonical NCR state from the issue body."""
    section = _section(body, "NCR state")
    matches = sorted(
        token
        for token in VALID_NCR_STATES
        if re.search(r"(?<![A-Z_])" + token + r"(?![A-Z_])", section)
    )
    if not matches:
        return ""
    if len(matches) == 1:
        return matches[0]
    raise QueueError("ambiguous NCR state: " + ", ".join(matches))


def _severity(body: str) -> str:
    """Extract one supported severity from the issue body."""
    section = _section(body, "Severity")
    for severity in SEVERITY_PRIORITY:
        if re.search(r"\b" + severity + r"\b", section, re.IGNORECASE):
            return severity
    return ""


def _is_canonical_issue(issue: dict[str, Any]) -> bool:
    """Return whether an open issue is a canonical NCR queue item."""
    if _text(issue, "state") != "OPEN":
        return False
    if "ncr" not in _label_names(issue):
        return False
    if not _text(issue, "body").startswith(NCR_MARKER):
        return False
    return NCR_TITLE.fullmatch(_text(issue, "title")) is not None


def _queue_pr_number(pull_request: dict[str, Any]) -> int | None:
    """Return the number when a PR belongs to the corrective queue."""
    if _text(pull_request, "state") != "OPEN":
        return None
    if pull_request.get("isDraft") is not True:
        return None

    labels = _label_names(pull_request)
    head_ref = _text(pull_request, "headRefName")
    has_queue_labels = {
        "automation",
        "corrective-action",
    }.issubset(labels)
    has_queue_branch = (
        head_ref.startswith("ca/")
        or head_ref.startswith("copilot/ca-")
    )
    if not has_queue_labels and not has_queue_branch:
        return None
    return _positive_integer(pull_request, "number")


def _linked_issue_number_and_ids(
    pull_request: dict[str, Any],
) -> set[str]:
    """Return exact issue references and NCR IDs in one queue PR."""
    content = _text(pull_request, "title") + "\n" + _text(
        pull_request,
        "body",
    )
    references = set(NCR_ID.findall(content))
    references.update(
        match.group(1)
        for match in re.finditer(
            r"(?<![A-Za-z0-9/])#(?P<number>[1-9][0-9]*)",
            content,
        )
    )
    return references


def _candidate_skip_reason(
    issue: dict[str, Any],
    *,
    linked_references: set[str],
) -> tuple[QueueSkip | None, QueueSelection | None]:
    """Return an exclusion or selected candidate from one canonical issue."""
    number = _positive_integer(issue, "number")
    title_match = NCR_TITLE.fullmatch(_text(issue, "title"))
    if number is None or title_match is None:
        raise QueueError("canonical NCR has invalid identity fields")

    ncr_id = title_match.group("ncr_id")
    body = _text(issue, "body")
    if ncr_id in linked_references or str(number) in linked_references:
        return (
            {
                "issue_number": number,
                "ncr_id": ncr_id,
                "reason": "open_draft_pr_exists",
            },
            None,
        )

    repository_section = _section(body, "Repository/worktree")
    if REPOSITORY not in repository_section:
        return (
            {
                "issue_number": number,
                "ncr_id": ncr_id,
                "reason": "repository_not_explicit",
            },
            None,
        )
    if any(repo in repository_section for repo in SOURCE_REPOSITORIES):
        return (
            {
                "issue_number": number,
                "ncr_id": ncr_id,
                "reason": "source_repository",
            },
            None,
        )

    state = _state(body)
    if state not in SELECTABLE_NCR_STATES:
        return (
            {
                "issue_number": number,
                "ncr_id": ncr_id,
                "reason": "ncr_state_not_selectable",
            },
            None,
        )

    severity = _severity(body)
    if severity not in SEVERITY_PRIORITY:
        return (
            {
                "issue_number": number,
                "ncr_id": ncr_id,
                "reason": "severity_missing",
            },
            None,
        )
    if not _section(body, "Proposed correction / owner / allowed scope"):
        return (
            {
                "issue_number": number,
                "ncr_id": ncr_id,
                "reason": "correction_scope_missing",
            },
            None,
        )
    if not _section(body, "Target checks"):
        return (
            {
                "issue_number": number,
                "ncr_id": ncr_id,
                "reason": "target_checks_missing",
            },
            None,
        )

    return (
        None,
        {
            "issue_number": number,
            "ncr_id": ncr_id,
            "title": title_match.group("summary"),
            "state": state,
            "severity": severity,
            "created_at": _text(issue, "createdAt"),
        },
    )


def plan_queue(
    issues: list[dict[str, Any]],
    pull_requests: list[dict[str, Any]],
) -> QueuePlan:
    """Return one deterministic queue plan without side effects."""
    if len(issues) >= QUEUE_FETCH_LIMIT:
        raise QueueError(
            "issue fetch limit 1000 reached; evidence may be incomplete"
        )
    if len(pull_requests) >= QUEUE_FETCH_LIMIT:
        raise QueueError(
            "pull-request fetch limit 1000 reached; "
            "evidence may be incomplete"
        )

    canonical_issues = [
        issue for issue in issues if _is_canonical_issue(issue)
    ]
    seen_ids: set[str] = set()
    for issue in canonical_issues:
        match = NCR_TITLE.fullmatch(_text(issue, "title"))
        if match is None:
            raise QueueError("canonical NCR title parse failed")
        ncr_id = match.group("ncr_id")
        if ncr_id in seen_ids:
            raise QueueError("duplicate canonical NCR ID")
        seen_ids.add(ncr_id)

    queue_prs: list[dict[str, Any]] = []
    linked_references: set[str] = set()
    for pull_request in pull_requests:
        if _queue_pr_number(pull_request) is None:
            continue
        queue_prs.append(pull_request)
        linked_references.update(_linked_issue_number_and_ids(pull_request))

    combined_count = len(canonical_issues) + len(queue_prs)
    queue: QueueSummary = {
        "canonical_ncr_count": len(canonical_issues),
        "corrective_draft_pr_count": len(queue_prs),
        "combined_count": combined_count,
    }
    skipped: list[QueueSkip] = []
    candidates: list[QueueSelection] = []
    for issue in canonical_issues:
        skip, candidate = _candidate_skip_reason(
            issue,
            linked_references=linked_references,
        )
        if skip is not None:
            skipped.append(skip)
        if candidate is not None:
            candidates.append(candidate)

    candidates.sort(
        key=lambda candidate: (
            STATE_PRIORITY[candidate["state"]],
            SEVERITY_PRIORITY[candidate["severity"]],
            candidate["created_at"],
            candidate["issue_number"],
        )
    )
    selection = candidates[0] if candidates else None
    dispatch_allowed = selection is not None
    if selection is None:
        stop_reason = "no_eligible_canonical_ncr"
    else:
        stop_reason = "selected"

    return {
        "schema": SCHEMA,
        "repository": REPOSITORY,
        "queue": queue,
        "selection": selection,
        "skipped": skipped,
        "dispatch_allowed": dispatch_allowed,
        "stop_reason": stop_reason,
    }


def _write_plan(path: Path, plan: QueuePlan) -> None:
    """Write one deterministic queue plan."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(plan, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _build_parser() -> argparse.ArgumentParser:
    """Build the command-line interface."""
    parser = argparse.ArgumentParser(
        description="Plan one corrective-action pilot dispatch.",
    )
    parser.add_argument("--issues", type=Path, required=True)
    parser.add_argument("--pull-requests", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Build and write one queue plan."""
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        issues = _read_json_list(args.issues, "issues")
        pull_requests = _read_json_list(
            args.pull_requests,
            "pull requests",
        )
        plan = plan_queue(issues, pull_requests)
        _write_plan(args.output, plan)
    except QueueError as error:
        print("ERROR: " + str(error), file=sys.stderr)
        return 1
    print(json.dumps(plan, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
