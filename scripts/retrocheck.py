#!/usr/bin/env python3
"""Validate cloud retrospectives and emit trigger evidence.

The helper is deterministic and standard-library-only. It validates one
canonical retrospective or explicit N/A record, summarizes the forward NCR
issues, and writes machine-readable trigger evidence. It never invokes a
model, mutates source, creates PRs or issues, merges, deploys, or schedules
corrective work.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


REPOSITORY = "n1ywb-1/ucblogo-copilot"
SCHEMA = "ucblogo-copilot-retrospective-n-a/v1"
TASK_ID = "CA-0006-CLOUD-RETRO"
HEX_SHA = re.compile(r"^[0-9A-Fa-f]{40}$")
NCR_ID = re.compile(r"^NCR-\d{4}-\d{2}-\d{2}-\d{3}$")
NCR_TITLE = re.compile(
    r"^\[NCR\] (?P<ncr_id>NCR-\d{4}-\d{2}-\d{2}-\d{3}): .+$"
)
NCR_LEGACY_TITLE = re.compile(r"^\[NCR\] .+$")
NCR_BODY_ID = re.compile(
    r"\b(?P<ncr_id>NCR-\d{4}-\d{2}-\d{2}-\d{3})\b"
)
APPROVAL_STATES = {"approved", "pending", "not_required"}


class ValidationError(ValueError):
    """A trigger or record validation operation failed."""


def _as_mapping(value: object) -> dict[str, Any]:
    """Return a JSON object or raise a focused validation error."""
    if not isinstance(value, dict):
        raise ValidationError("expected a JSON object")
    return value


def _required_string(
    mapping: dict[str, Any],
    field: str,
    *,
    prefix: str = "",
) -> str:
    """Read a required non-empty string field."""
    value = mapping.get(field)
    if not isinstance(value, str) or not value.strip():
        name = f"{prefix}.{field}" if prefix else field
        raise ValidationError(f"missing required field {name}")
    if value.strip().casefold().startswith(
        ("pending ", "unknown ", "tbd ", "not provided")
    ):
        name = f"{prefix}.{field}" if prefix else field
        raise ValidationError(f"{name} is not substantive")
    return value.strip()


def _string_list(
    mapping: dict[str, Any],
    field: str,
) -> list[str]:
    """Read a required JSON string array."""
    value = mapping.get(field)
    if not isinstance(value, list):
        raise ValidationError(f"missing required field {field}")
    strings: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item.strip():
            raise ValidationError(f"{field} must contain only strings")
        strings.append(item.strip())
    if not strings:
        raise ValidationError(f"{field} must contain at least one value")
    return strings


def validate_record(
    record: object,
    target_sha: str,
    repository: str,
    open_ncr_ids: list[str],
    *,
    canonical_path: str | None = None,
) -> list[str]:
    """Return canonical-record validation errors."""
    errors: list[str] = []
    try:
        root = _as_mapping(record)
    except ValidationError as error:
        return [str(error)]

    schema = root.get("schema")
    if schema != SCHEMA:
        errors.append(
            f"invalid or missing schema; expected {SCHEMA}"
        )

    kind = root.get("kind")
    if kind not in {"retrospective", "N/A"}:
        errors.append("invalid kind; use retrospective or N/A")

    target = root.get("target")
    if not isinstance(target, dict):
        errors.append("missing required field target")
    else:
        record_repository = target.get("repository")
        if record_repository != repository:
            errors.append(
                "target.repository does not match the exact repository"
            )
        record_sha = target.get("revision")
        if not isinstance(record_sha, str) or not HEX_SHA.fullmatch(
            record_sha
        ):
            errors.append(
                "target.revision must be an exact 40-character SHA"
            )
        elif record_sha.casefold() != target_sha.casefold():
            errors.append(
                "stale target.revision; record and trigger SHA differ"
            )
        artifact = target.get("artifact")
        if not isinstance(artifact, str) or not artifact.strip():
            errors.append("missing required field target.artifact")
        elif artifact.strip() != f"{repository}@{target_sha}":
            errors.append(
                "target.artifact must equal <repository>@<exact-target-SHA>"
            )

    task = root.get("task")
    if not isinstance(task, dict):
        errors.append("missing required field task")
    else:
        task_id = task.get("id")
        if not isinstance(task_id, str) or not task_id.strip():
            errors.append("missing required field task.id")
        elif task_id.strip() != TASK_ID:
            errors.append(
                f"task.id must equal {TASK_ID}"
            )
        stage = task.get("stage")
        if not isinstance(stage, str) or not stage.strip():
            errors.append("missing required field task.stage")

    expected_path = (
        f"docs/quality/retrospectives/{target_sha}.json"
    )
    if canonical_path is not None and canonical_path != expected_path:
        errors.append(
            "retrospective file path must be the canonical "
            "docs/quality/retrospectives/<target-sha>.json path"
        )

    try:
        qa_evidence = _string_list(root, "qa_review_evidence")
        if qa_evidence:
            for evidence in qa_evidence:
                if evidence.casefold() in {
                    "none",
                    "n/a",
                    "pending",
                    "unknown",
                }:
                    errors.append(
                        "qa_review_evidence must name exact evidence"
                    )
    except ValidationError as error:
        errors.append(str(error))

    try:
        record_open_ncrs = _string_list(root, "open_ncrs")
    except ValidationError as error:
        # Permit an explicit empty open-NCR set.
        if "missing required field open_ncrs" == str(error):
            record_open_ncrs = []
            errors.append(str(error))
        elif "at least one value" in str(error):
            record_open_ncrs = []
            if "open_ncrs" in str(error):
                pass
        else:
            record_open_ncrs = []
            errors.append(str(error))

    if "open_ncrs" in root:
        value = root["open_ncrs"]
        if isinstance(value, list) and not value:
            record_open_ncrs = []
        elif isinstance(value, list):
            record_open_ncrs = []
            for item in value:
                if not isinstance(item, str) or not item.strip():
                    errors.append(
                        "open_ncrs must contain only NCR IDs"
                    )
                    continue
                identifier = item.strip()
                if not NCR_ID.fullmatch(identifier):
                    errors.append(
                        "open_ncrs must contain canonical NCR IDs"
                    )
                record_open_ncrs.append(identifier)
    else:
        record_open_ncrs = []

    if len(record_open_ncrs) != len(set(record_open_ncrs)):
        errors.append("open_ncrs contains duplicate NCR IDs")
    if set(record_open_ncrs) != set(open_ncr_ids):
        errors.append(
            "open_ncrs is stale or incomplete compared with the "
            "forward NCR issue set"
        )

    try:
        residual_risks = _string_list(root, "residual_risks")
        if residual_risks:
            for risk in residual_risks:
                if risk.casefold() in {"unknown", "pending", "tbd"}:
                    errors.append(
                        "residual_risks must state explicit residual risk "
                        "or N/A"
                    )
    except ValidationError as error:
        errors.append(str(error))

    try:
        next_action = _required_string(root, "next_action")
        if not next_action:
            errors.append("missing required field next_action")
    except ValidationError as error:
        errors.append(str(error))

    approval_state = root.get("approval_state")
    if approval_state not in APPROVAL_STATES:
        errors.append(
            "invalid approval_state; use approved, pending, or not_required"
        )
    elif kind == "N/A" and approval_state != "not_required":
        errors.append(
            "N/A approval_state must be not_required"
        )
    elif kind == "retrospective" and approval_state == "not_required":
        errors.append(
            "retrospective approval_state must be approved or pending"
        )

    if kind == "N/A":
        na = root.get("n_a")
        if not isinstance(na, dict):
            errors.append("missing required N/A object n_a")
        else:
            reason = na.get("reason")
            if not isinstance(reason, str) or not reason.strip():
                errors.append("missing required N/A reason n_a.reason")
            exact_target = na.get("exact_target")
            if not isinstance(exact_target, str) or not HEX_SHA.fullmatch(
                exact_target
            ):
                errors.append(
                    "N/A n_a.exact_target must be an exact 40-character SHA"
                )
            elif exact_target.casefold() != target_sha.casefold():
                errors.append(
                    "N/A n_a.exact_target is stale or differs from "
                    "the trigger target"
                )
    elif kind == "retrospective":
        # Retrospectives must not substitute a reasoned N/A field.
        pass

    return errors


def extract_pr_record(body: str) -> dict[str, Any] | None:
    """Extract a canonical PR-body record marker, if present."""
    marker = re.search(
        r"<!--\s*retrocheck-record\s*(\{.*\})\s*-->",
        body,
        flags=re.DOTALL,
    )
    if marker is None:
        return None
    try:
        value = json.loads(marker.group(1))
    except json.JSONDecodeError:
        return None
    if not isinstance(value, dict):
        return None
    return value


def summarize_ncr_issues(
    issues: list[dict[str, Any]],
) -> tuple[list[str], list[str], list[str]]:
    """Return canonical open NCR IDs, states, and Andon values."""
    open_ids: list[str] = []
    open_states: list[str] = []
    open_andons: list[str] = []
    seen: set[str] = set()

    for issue in issues:
        number = issue.get("number")
        state = issue.get("state")
        if state != "OPEN":
            continue

        labels = issue.get("labels")
        if not isinstance(labels, list):
            continue
        label_names = {
            label.get("name")
            for label in labels
            if isinstance(label, dict)
        }
        if "ncr" not in label_names:
            continue

        title = issue.get("title")
        if not isinstance(title, str):
            raise ValidationError(
                f"NCR issue #{number} has no title"
            )
        match = NCR_TITLE.fullmatch(title.strip())
        if match is not None:
            ncr_id = match.group("ncr_id")
        elif NCR_LEGACY_TITLE.fullmatch(title.strip()) is not None:
            body = issue.get("body")
            body_text = body if isinstance(body, str) else ""
            body_match = NCR_BODY_ID.search(body_text)
            if body_match is not None:
                ncr_id = body_match.group("ncr_id")
            else:
                created_at = issue.get("createdAt")
                if not isinstance(created_at, str):
                    raise ValidationError(
                        f"NCR issue #{number} lacks a legacy identity"
                    )
                date_match = re.match(
                    r"^(?P<date>\d{4}-\d{2}-\d{2})",
                    created_at,
                )
                if date_match is None:
                    raise ValidationError(
                        f"NCR issue #{number} has invalid createdAt"
                    )
                if not isinstance(number, int):
                    raise ValidationError(
                        f"NCR issue #{number} has no issue number"
                    )
                ncr_id = (
                    f"NCR-{date_match.group('date')}-{number:03d}"
                )
        else:
            raise ValidationError(
                f"NCR issue #{number} has a noncanonical title"
            )
        if ncr_id in seen:
            raise ValidationError(
                f"NCR issue #{number} duplicates {ncr_id}"
            )
        seen.add(ncr_id)

        body = issue.get("body")
        body_text = body if isinstance(body, str) else ""
        ncr_state = "OPEN"
        state_match = re.search(
            r"(?im)^(?:[-*]\s*)?(?:\*\*Status:\*\*|Status:|"
            r"\*\*NCR state:\*\*|NCR state)\s*"
            r"(BLOCKED_ANDON|CONTAINED|FIXED_PENDING_VERIFY)\s*$",
            body_text,
        )
        if state_match is not None:
            ncr_state = state_match.group(1)
        else:
            form_state_match = re.search(
                r"(?im)^###\s*NCR state\s*\n+\s*"
                r"(BLOCKED_ANDON|CONTAINED|FIXED_PENDING_VERIFY)\b",
                body_text,
            )
            if form_state_match is not None:
                ncr_state = form_state_match.group(1)

        andon = "No"
        if re.search(
            r"(?im)(?:Andon:\s*Yes|[-*]\s*\*\*Andon:\*\*\s*Yes)",
            body_text,
        ):
            andon = "Yes"
        if ncr_state == "BLOCKED_ANDON":
            andon = "Yes"

        open_ids.append(ncr_id)
        open_states.append(ncr_state)
        open_andons.append(andon)

    order = sorted(range(len(open_ids)), key=lambda index: open_ids[index])
    return (
        [open_ids[index] for index in order],
        [open_states[index] for index in order],
        [open_andons[index] for index in order],
    )


def _read_ncr_issues(path: Path) -> list[dict[str, Any]]:
    """Read and validate the open NCR issue JSON array."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise ValidationError(
            f"cannot read NCR issues {path}: {error}"
        ) from error
    try:
        value = json.loads(text)
    except json.JSONDecodeError as error:
        raise ValidationError(
            f"invalid JSON in NCR issue set {path}: {error}"
        ) from error
    if not isinstance(value, list):
        raise ValidationError("NCR issue set must be a JSON array")

    issues: list[dict[str, Any]] = []
    for item in value:
        if not isinstance(item, dict):
            raise ValidationError(
                "NCR issue set must contain only JSON objects"
            )
        issues.append(item)
    return issues


def _read_json_object(path: Path) -> dict[str, Any]:
    """Read one JSON object."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise ValidationError(f"cannot read {path}: {error}") from error
    try:
        value = json.loads(text)
    except json.JSONDecodeError as error:
        raise ValidationError(f"invalid JSON in {path}: {error}") from error
    return _as_mapping(value)


def _read_event(event_file: str | None) -> dict[str, Any]:
    """Read the GitHub event payload."""
    if not event_file:
        return {}
    path = Path(event_file)
    if not path.is_file():
        raise ValidationError(f"event payload does not exist: {path}")
    return _read_json_object(path)


def _mapping(value: object) -> dict[str, Any]:
    """Narrow an object to a JSON mapping."""
    if isinstance(value, dict):
        return value
    return {}


def _changed_files(
    repository_root: Path,
    base_sha: str,
    head_sha: str,
) -> list[str]:
    """Read exact changed-file names between two Git revisions."""
    if not HEX_SHA.fullmatch(base_sha) or not HEX_SHA.fullmatch(head_sha):
        raise ValidationError(
            "changed-file comparison requires exact 40-character SHAs"
        )
    result = subprocess.run(
        [
            "git",
            "-C",
            str(repository_root),
            "diff",
            "--name-only",
            base_sha,
            head_sha,
            "--",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise ValidationError(
            f"cannot inspect changed files for {base_sha}..{head_sha}: "
            f"{detail}"
        )
    return sorted(
        line.strip()
        for line in result.stdout.splitlines()
        if line.strip()
    )


def _push_changed_files(
    repository_root: Path,
    before_sha: str,
    after_sha: str,
) -> list[str]:
    """Read exact changed files for a push, including branch creation."""
    if re.fullmatch(r"0{40}", before_sha):
        result = subprocess.run(
            [
                "git",
                "-C",
                str(repository_root),
                "diff-tree",
                "--root",
                "--no-commit-id",
                "--name-only",
                "-r",
                after_sha,
            ],
            check=False,
            capture_output=True,
            text=True,
        )
    else:
        return _changed_files(repository_root, before_sha, after_sha)
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise ValidationError(
            f"cannot inspect push changed files for {after_sha}: {detail}"
        )
    return sorted(
        line.strip()
        for line in result.stdout.splitlines()
        if line.strip()
    )


def _verify_commit(repository_root: Path, sha: str) -> bool:
    """Return whether a SHA resolves to an exact commit in the checkout."""
    if not HEX_SHA.fullmatch(sha):
        return False
    result = subprocess.run(
        [
            "git",
            "-C",
            str(repository_root),
            "rev-parse",
            "--verify",
            f"{sha}^{{commit}}",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return False
    resolved = result.stdout.strip()
    return resolved.casefold() == sha.casefold()


def _resolve_repository_path(
    repository_root: Path,
    value: str,
) -> Path:
    """Resolve one repository-relative path and reject root escapes."""
    root = repository_root.resolve()
    candidate = (root / value).resolve()
    try:
        candidate.relative_to(root)
    except ValueError as error:
        raise ValidationError(
            "supplied path must resolve inside the repository root"
        ) from error
    return candidate


def _load_supplied_record(
    value: str,
    repository_root: Path,
) -> tuple[dict[str, Any], str]:
    """Load a JSON record from inline JSON or a repository-relative path."""
    stripped = value.strip()
    if not stripped:
        raise ValidationError("supplied retrospective record is empty")
    if stripped.startswith("{"):
        try:
            parsed = json.loads(stripped)
        except json.JSONDecodeError as error:
            raise ValidationError(
                f"invalid supplied retrospective JSON: {error}"
            ) from error
        return _as_mapping(parsed), "inline"
    path = _resolve_repository_path(repository_root, stripped)
    if not path.is_file():
        raise ValidationError(
            f"supplied retrospective record does not exist: {path}"
        )
    relative = path.relative_to(repository_root.resolve()).as_posix()
    return _read_json_object(path), relative


def _generated_na(
    event_name: str,
    target_sha: str,
    repository: str,
    open_ncr_ids: list[str],
) -> dict[str, Any]:
    """Generate an explicit event-bound N/A record without source mutation."""
    if event_name == "push":
        reason = (
            "No retrospective or N/A source file changed in this push; "
            "the cloud trigger generated this exact-push-SHA N/A "
            "without mutating source."
        )
    elif event_name == "schedule":
        reason = (
            "Scheduled queue validation requires no source change; "
            "the cloud trigger generated this exact-head-SHA N/A "
            "for the latest open corrective-action queue state."
        )
    else:
        reason = (
            "Manual queue validation was requested without an explicit "
            "target record; the cloud trigger generated this exact-runner-"
            "SHA N/A without mutating source."
        )
    return {
        "schema": SCHEMA,
        "kind": "N/A",
        "target": {
            "repository": repository,
            "artifact": f"{repository}@{target_sha}",
            "revision": target_sha,
        },
        "task": {
            "id": TASK_ID,
            "stage": "Cloud corrective-action trigger",
        },
        "qa_review_evidence": [
            (
                f"GitHub Actions {event_name} payload validated by "
                f"{TASK_ID} at exact SHA {target_sha}"
            ),
            "Forward NCR issues parsed and validated by retrocheck.",
        ],
        "open_ncrs": open_ncr_ids,
        "residual_risks": [
            "Scheduler and autonomous PR behavior remain future and disabled.",
        ],
        "next_action": (
            "Review the trigger evidence; do not create a PR, issue, merge, "
            "deploy, or enable scheduler behavior."
        ),
        "approval_state": "not_required",
        "n_a": {
            "reason": reason,
            "exact_target": target_sha,
        },
    }


def _parse_pr_number(event: dict[str, Any]) -> int | None:
    """Return the PR number from a pull_request event payload."""
    number = event.get("number")
    if isinstance(number, int):
        return number
    pull_request = _mapping(event.get("pull_request"))
    number = pull_request.get("number")
    if isinstance(number, int):
        return number
    return None


def _build_evidence(
    *,
    event_name: str,
    repository: str,
    ref: str,
    branch: str,
    head_sha: str,
    target_sha: str,
    head_ref: str,
    base_sha: str | None,
    pr_number: int | None,
    pr_base_sha: str | None,
    pr_head_sha: str | None,
    push_before_sha: str | None,
    push_after_sha: str | None,
    changed_files: list[str],
    record_verdict: str,
    record_source: str,
    record: dict[str, Any] | None,
    open_ids: list[str],
    open_states: list[str],
    open_andons: list[str],
) -> dict[str, Any]:
    """Build the machine-readable trigger evidence object."""
    blocked_andons = [
        identifier
        for identifier, state in zip(open_ids, open_states)
        if state == "BLOCKED_ANDON"
    ]

    kind: str | None = None
    approval_state: str | None = None
    if record is not None:
        kind_value = record.get("kind")
        approval_value = record.get("approval_state")
        if isinstance(kind_value, str):
            kind = kind_value
        if isinstance(approval_value, str):
            approval_state = approval_value

    eligibility_reasons: list[str] = []
    eligible = record_verdict == "valid"
    if record_verdict != "valid":
        eligible = False
        eligibility_reasons.append(
            "retrospective/N-A record is missing, stale, or invalid"
        )
    if blocked_andons:
        eligible = False
        eligibility_reasons.append(
            "unresolved incomplete BLOCKED_ANDON NCR: "
            + ", ".join(blocked_andons)
        )
    if kind == "N/A":
        eligible = False
        eligibility_reasons.append(
            "N/A disposition does not authorize a corrective action"
        )
    if approval_state not in {"approved", "not_required"}:
        eligible = False
        eligibility_reasons.append(
            "approval state is pending or absent"
        )
    if kind == "retrospective" and not open_ids:
        eligible = False
        eligibility_reasons.append(
            "no open corrective-action queue candidate"
        )

    if eligible:
        eligibility_reasons.append(
            "open corrective-action candidate exists; trigger record is valid"
        )

    return {
        "schema": "ucblogo-copilot/corrective-action-trigger-evidence/v1",
        "target": {
            "event": event_name,
            "repository": repository,
            "ref": ref,
            "branch": branch,
            "head_sha": head_sha,
            "target_sha": target_sha,
            "head_ref": head_ref,
            "base_sha": base_sha,
            "pr_number": pr_number,
            "pr_base_sha": pr_base_sha,
            "pr_head_sha": pr_head_sha,
            "push_before_sha": push_before_sha,
            "push_after_sha": push_after_sha,
            "changed_files": changed_files,
        },
        "retrospective": {
            "verdict": record_verdict,
            "source": record_source,
            "kind": kind,
            "approval_state": approval_state,
        },
        "open_ncr_summary": {
            "count": len(open_ids),
            "ids": open_ids,
            "states": open_states,
            "andon": open_andons,
            "blocked_andon_count": len(blocked_andons),
        },
        "next_corrective_action_eligibility": {
            "eligible": eligible,
            "reasons": eligibility_reasons,
        },
    }


def _write_evidence(path: Path, evidence: dict[str, Any]) -> None:
    """Write compact indented JSON evidence."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(evidence, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _build_parser() -> argparse.ArgumentParser:
    """Build the command-line interface."""
    parser = argparse.ArgumentParser(
        description=(
            "Validate one cloud retrospective/N-A record and emit "
            "machine-readable corrective-action trigger evidence."
        )
    )
    parser.add_argument("--event-name", default="")
    parser.add_argument("--repository", default=REPOSITORY)
    parser.add_argument("--ref", default="")
    parser.add_argument("--head-sha", default="")
    parser.add_argument("--target-sha", default="")
    parser.add_argument(
        "--record",
        default="",
        help="inline JSON or path for an explicit retrospective/N-A",
    )
    parser.add_argument(
        "--event-file",
        default="",
        help="GitHub event payload JSON path",
    )
    parser.add_argument(
        "--ncr-issues",
        type=Path,
        default=Path("open-ncr-issues.json"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("corrective-action-trigger.json"),
    )
    parser.add_argument(
        "--repository-root",
        type=Path,
        default=Path("."),
    )
    parser.add_argument(
        "--verify-target",
        action="store_true",
        help="require the target SHA to resolve to a commit in checkout",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Validate the event and record, write evidence, and return status."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    record: dict[str, Any] | None = None
    record_source = "missing"
    record_verdict = "missing"
    open_ids: list[str] = []
    open_states: list[str] = []
    open_andons: list[str] = []
    changed_files: list[str] = []
    errors: list[str] = []

    event_name = args.event_name or ""
    repository = args.repository or REPOSITORY
    if repository != REPOSITORY:
        errors.append(
            f"repository must equal exact host identity {REPOSITORY}"
        )
    ref = args.ref or ""
    branch = ""
    head_sha = args.head_sha or ""
    base_sha: str | None = None
    pr_number: int | None = None
    pr_base_sha: str | None = None
    pr_head_sha: str | None = None
    push_before_sha: str | None = None
    push_after_sha: str | None = None
    target_sha = args.target_sha.strip()
    head_ref = ""

    try:
        event = _read_event(args.event_file or None)
        if not event_name and isinstance(event.get("name"), str):
            event_name = event["name"]

        if event_name == "pull_request":
            pull_request = _mapping(event.get("pull_request"))
            head = _mapping(pull_request.get("head"))
            base = _mapping(pull_request.get("base"))
            pr_head_sha = head.get("sha") if isinstance(
                head.get("sha"), str
            ) else None
            pr_base_sha = base.get("sha") if isinstance(
                base.get("sha"), str
            ) else None
            if pr_head_sha is None:
                raise ValidationError(
                    "pull_request event has no exact pull_request.head.sha"
                )
            if pr_base_sha is None:
                raise ValidationError(
                    "pull_request event has no exact pull_request.base.sha"
                )
            target_sha = pr_head_sha
            head_sha = pr_head_sha
            base_sha = pr_base_sha
            pr_number = _parse_pr_number(event)
            if pr_number is None:
                raise ValidationError(
                    "pull_request event has no exact PR number"
                )
            head_ref_value = head.get("ref")
            branch = (
                head_ref_value
                if isinstance(head_ref_value, str)
                else ""
            )
            if not branch:
                raise ValidationError(
                    "pull_request event has no exact pull_request.head.ref"
                )
            head_ref = branch
            ref = f"refs/pull/{pr_number}/head" if pr_number else (
                "refs/pull/unknown/head"
            )
            if pr_base_sha is not None:
                changed_files = _changed_files(
                    args.repository_root,
                    pr_base_sha,
                    pr_head_sha,
                )
        elif event_name == "push":
            push_before_sha = (
                event.get("before")
                if isinstance(event.get("before"), str)
                else None
            )
            push_after_sha = (
                event.get("after")
                if isinstance(event.get("after"), str)
                else None
            )
            if push_after_sha is None:
                raise ValidationError(
                    "push event has no exact push after SHA"
                )
            if not HEX_SHA.fullmatch(push_after_sha):
                raise ValidationError(
                    "push event after SHA is not an exact 40-character SHA"
                )
            if push_before_sha is None:
                raise ValidationError(
                    "push event has no exact push before SHA"
                )
            if not HEX_SHA.fullmatch(push_before_sha):
                raise ValidationError(
                    "push event before SHA is not an exact "
                    "40-character SHA"
                )
            target_sha = push_after_sha
            head_sha = push_after_sha
            base_sha = push_before_sha
            head_ref = ref
            if ref.startswith("refs/heads/"):
                branch = ref[len("refs/heads/"):]
            elif ref:
                branch = ref
            if push_before_sha is not None:
                changed_files = _push_changed_files(
                    args.repository_root,
                    push_before_sha,
                    push_after_sha,
                )
        else:
            if (
                event_name in {"schedule", "workflow_dispatch"}
                and not HEX_SHA.fullmatch(head_sha)
            ):
                raise ValidationError(
                    f"{event_name} has no exact checkout head SHA"
                )
            if not target_sha:
                target_sha = head_sha
            elif (
                event_name in {"schedule", "workflow_dispatch"}
                and head_sha
                and target_sha.casefold() != head_sha.casefold()
            ):
                raise ValidationError(
                    f"{event_name} target SHA must equal the exact "
                    "checkout head"
                )
            if ref.startswith("refs/heads/"):
                branch = ref[len("refs/heads/"):]
                head_ref = ref
            elif ref:
                branch = ref
                head_ref = ref

        if not HEX_SHA.fullmatch(target_sha):
            raise ValidationError(
                "target SHA must be an exact 40-character SHA"
            )
        if args.verify_target and not _verify_commit(
            args.repository_root,
            target_sha,
        ):
            raise ValidationError(
                f"target SHA does not resolve to a commit: {target_sha}"
            )

        explicit_record: dict[str, Any] | None = None
        explicit_path: str | None = None
        if args.record:
            explicit_record, explicit_path = _load_supplied_record(
                args.record,
                args.repository_root,
            )

        ncr_issues = _read_ncr_issues(args.ncr_issues)
        open_ids, open_states, open_andons = summarize_ncr_issues(
            ncr_issues
        )

        changed_record_paths = [
            path
            for path in changed_files
            if path.startswith("docs/quality/retrospectives/")
            and path.endswith(".json")
        ]
        if len(changed_record_paths) > 1:
            raise ValidationError(
                "pull_request/push changed multiple retrospective "
                "records; supply exactly one"
            )
        if changed_record_paths:
            changed_record_path = changed_record_paths[0]
            expected_changed_path = (
                f"docs/quality/retrospectives/{target_sha}.json"
            )
            if changed_record_path != expected_changed_path:
                raise ValidationError(
                    "changed retrospective path must equal "
                    "docs/quality/retrospectives/<target-sha>.json"
                )

        if event_name == "pull_request" and explicit_record is None:
            pr_body = event.get("pull_request")
            pr_mapping = _mapping(pr_body)
            body = pr_mapping.get("body")
            if isinstance(body, str):
                explicit_record = extract_pr_record(body)

        if explicit_record is not None:
            record = explicit_record
            record_source = (
                "workflow_dispatch"
                if args.record
                else "pull_request_body"
            )
        else:
            if changed_record_paths:
                record_path = _resolve_repository_path(
                    args.repository_root,
                    changed_record_paths[0],
                )
                record = _read_json_object(record_path)
                record_source = f"changed_file:{changed_record_paths[0]}"
                explicit_path = changed_record_paths[0]
            elif event_name == "pull_request":
                raise ValidationError(
                    "pull_request requires a changed or supplied "
                    "retrospective/N-A record in the PR"
                )
            elif event_name == "push":
                record = _generated_na(
                    event_name,
                    target_sha,
                    repository,
                    open_ids,
                )
                record_source = "generated_push_n_a"
            elif event_name == "schedule":
                record = _generated_na(
                    event_name,
                    target_sha,
                    repository,
                    open_ids,
                )
                record_source = "generated_schedule_n_a"
            elif args.target_sha:
                canonical_path = (
                    args.repository_root
                    / "docs"
                    / "quality"
                    / "retrospectives"
                    / f"{target_sha}.json"
                )
                if canonical_path.is_file():
                    record = _read_json_object(canonical_path)
                    record_source = f"canonical:{canonical_path.as_posix()}"
                    explicit_path = (
                        canonical_path.relative_to(
                            args.repository_root.resolve()
                        ).as_posix()
                    )
                else:
                    raise ValidationError(
                        "manual target SHA requires a supplied or canonical "
                        "retrospective/N-A record"
                    )
            else:
                record = _generated_na(
                    event_name,
                    target_sha,
                    repository,
                    open_ids,
                )
                record_source = f"generated_{event_name}_n_a"

        record_path_for_validation: str | None = None
        if record_source.startswith("changed_file:"):
            record_path_for_validation = explicit_path
        elif record_source.startswith("canonical:"):
            record_path_for_validation = explicit_path

        record_errors = validate_record(
            record,
            target_sha,
            repository,
            open_ids,
            canonical_path=record_path_for_validation,
        )
        if record_errors:
            stale_errors = (
                "stale" in error or "differs" in error
                for error in record_errors
            )
            if any(stale_errors):
                record_verdict = "stale"
            else:
                record_verdict = "invalid"
            errors.extend(record_errors)
        else:
            record_verdict = "valid"

        blocked_andons = [
            identifier
            for identifier, state in zip(open_ids, open_states)
            if state == "BLOCKED_ANDON"
        ]
        if blocked_andons:
            errors.append(
                "unresolved incomplete BLOCKED_ANDON NCR: "
                + ", ".join(blocked_andons)
            )

    except ValidationError as error:
        errors.append(str(error))

    evidence = _build_evidence(
        event_name=event_name,
        repository=repository,
        ref=ref,
        branch=branch,
        head_sha=head_sha,
        target_sha=target_sha,
        head_ref=head_ref,
        base_sha=base_sha,
        pr_number=pr_number,
        pr_base_sha=pr_base_sha,
        pr_head_sha=pr_head_sha,
        push_before_sha=push_before_sha,
        push_after_sha=push_after_sha,
        changed_files=changed_files,
        record_verdict=record_verdict,
        record_source=record_source,
        record=record,
        open_ids=open_ids,
        open_states=open_states,
        open_andons=open_andons,
    )

    try:
        _write_evidence(args.output, evidence)
    except OSError as error:
        print(
            f"ERROR: cannot write trigger evidence {args.output}: {error}",
            file=sys.stderr,
        )
        return 1

    print(json.dumps(evidence, sort_keys=True))
    if errors:
        for validation_error in errors:
            print(f"ERROR: {validation_error}", file=sys.stderr)
        return 1
    print("PASS: cloud retrospective/N-A trigger evidence is valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
