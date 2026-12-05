#!/usr/bin/env python3
"""Validate the consolidated non-conformance register.

The register is intentionally append-only. This validator checks the forward
Markdown entries without modifying or reconciling historical quality records.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import TypeAlias


ENTRY_HEADING = re.compile(
    r"^### (?P<ncr_id>NCR-\d{4}-\d{2}-\d{2}-\d{3}) — (?P<summary>.+)$"
)
FIELD_LINE = re.compile(r"^- `(?P<field>[^`]+)`: (?P<value>.*)$")
NCR_ID = re.compile(r"^NCR-\d{4}-\d{2}-\d{2}-\d{3}$")
UTC_TIMESTAMP = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")

REQUIRED_FIELDS = (
    "NCR ID",
    "UTC timestamp",
    "Detector",
    "Task/stage",
    "Repository/worktree",
    "Branch",
    "Artifact/revision",
    "Evidence",
    "Observed",
    "Severity",
    "Impact",
    "Andon",
    "Containment",
    "State",
    "Correction owner",
    "Correction",
    "Validation",
    "Duplicate of",
    "Human approval",
    "Residual risks",
)

STATES = {
    "OPEN",
    "CONTAINED",
    "FIXED_PENDING_VERIFY",
    "RESOLVED",
    "BLOCKED_ANDON",
    "HUMAN_APPROVED_CLOSED",
    "DUPLICATE",
}
SEVERITIES = {"Low", "Medium", "High", "Critical"}
PENDING_VALUES = {"pending", "n/a", "none", "not yet", "not required"}

FieldMap: TypeAlias = dict[str, str]
ParsedEntry: TypeAlias = tuple[str, str, int, FieldMap]


def _parse_entries(markdown: str) -> tuple[list[ParsedEntry], list[str]]:
    """Parse NCR headings and fields while retaining structural errors."""
    entries: list[ParsedEntry] = []
    errors: list[str] = []
    current_id: str | None = None
    current_summary = ""
    current_line = 0
    current_fields: FieldMap = {}
    in_fence = False

    def finish_entry() -> None:
        """Commit the current parsed entry."""
        if current_id is not None:
            entries.append(
                (
                    current_id,
                    current_summary,
                    current_line,
                    current_fields.copy(),
                )
            )

    for line_number, line in enumerate(markdown.splitlines(), start=1):
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        heading = ENTRY_HEADING.fullmatch(line)
        if heading is not None:
            finish_entry()
            current_id = heading.group("ncr_id")
            current_summary = heading.group("summary")
            current_line = line_number
            current_fields = {}
            continue
        if line.startswith("### NCR"):
            errors.append(f"line {line_number}: malformed NCR heading")
            continue
        if current_id is None:
            continue
        field = FIELD_LINE.fullmatch(line)
        if field is None:
            continue
        name = field.group("field")
        if name in current_fields:
            errors.append(
                f"{current_id} line {line_number}: duplicate field {name}"
            )
            continue
        current_fields[name] = field.group("value").strip()

    finish_entry()
    return entries, errors


def _is_complete(value: str) -> bool:
    """Return whether a field contains resolution evidence."""
    normalized = value.strip().casefold()
    return (
        normalized not in PENDING_VALUES
        and not normalized.startswith("pending ")
    )


def _validate_entry(
    ncr_id: str,
    summary: str,
    line_number: int,
    fields: FieldMap,
) -> list[str]:
    """Validate one parsed NCR entry."""
    errors: list[str] = []
    if not summary.strip():
        errors.append(f"{ncr_id} line {line_number}: heading summary is empty")

    for field in REQUIRED_FIELDS:
        if field not in fields:
            errors.append(
                f"{ncr_id} line {line_number}: missing required field {field}"
            )
        elif not fields[field].strip():
            errors.append(
                f"{ncr_id} line {line_number}: empty required field {field}"
            )

    if errors:
        return errors

    if fields["NCR ID"] != ncr_id:
        errors.append(
            f"{ncr_id} line {line_number}: NCR ID does not match heading"
        )
    if not UTC_TIMESTAMP.fullmatch(fields["UTC timestamp"]):
        errors.append(
            f"{ncr_id} line {line_number}: UTC timestamp must use "
            "YYYY-MM-DDTHH:MM:SSZ"
        )
    else:
        try:
            parsed = datetime.fromisoformat(
                fields["UTC timestamp"].replace("Z", "+00:00")
            )
        except ValueError:
            errors.append(
                f"{ncr_id} line {line_number}: invalid UTC timestamp"
            )
        else:
            if parsed.tzinfo != timezone.utc:
                errors.append(
                    f"{ncr_id} line {line_number}: timestamp must use UTC"
                )

    state = fields["State"]
    andon = fields["Andon"]
    human_approval = fields["Human approval"]
    correction = fields["Correction"]
    validation = fields["Validation"]

    if state not in STATES:
        errors.append(f"{ncr_id} line {line_number}: invalid State {state}")
    if fields["Severity"] not in SEVERITIES:
        errors.append(
            f"{ncr_id} line {line_number}: invalid Severity "
            f"{fields['Severity']}"
        )
    if andon not in {"Yes", "No"}:
        errors.append(f"{ncr_id} line {line_number}: Andon must be Yes or No")

    if state == "RESOLVED":
        if andon == "Yes":
            errors.append(
                f"{ncr_id} line {line_number}: Andon NCR cannot use RESOLVED"
            )
        if human_approval.casefold() != "not required":
            errors.append(
                f"{ncr_id} line {line_number}: non-Andon resolution requires "
                "Human approval: Not required"
            )
        if not _is_complete(correction) or not _is_complete(validation):
            errors.append(
                f"{ncr_id} line {line_number}: resolved NCR needs complete "
                "correction and validation"
            )

    if state == "BLOCKED_ANDON":
        if andon != "Yes":
            errors.append(
                f"{ncr_id} line {line_number}: BLOCKED_ANDON requires "
                "Andon: Yes"
            )
        if human_approval.casefold() != "pending":
            errors.append(
                f"{ncr_id} line {line_number}: blocked Andon must keep human "
                "approval Pending"
            )

    if state == "HUMAN_APPROVED_CLOSED":
        if andon != "Yes":
            errors.append(
                f"{ncr_id} line {line_number}: HUMAN_APPROVED_CLOSED requires "
                "Andon: Yes"
            )
        if "approved by" not in human_approval.casefold():
            errors.append(
                f"{ncr_id} line {line_number}: Andon closure requires "
                "explicit human approval"
            )
        if not _is_complete(correction) or not _is_complete(validation):
            errors.append(
                f"{ncr_id} line {line_number}: human-approved closure needs "
                "complete correction and validation"
            )

    if state == "DUPLICATE":
        if fields["Duplicate of"] == "N/A" or not NCR_ID.fullmatch(
            fields["Duplicate of"]
        ):
            errors.append(
                f"{ncr_id} line {line_number}: DUPLICATE requires "
                "Duplicate of to name an NCR ID"
            )

    if state != "DUPLICATE" and fields["Duplicate of"] != "N/A":
        errors.append(
            f"{ncr_id} line {line_number}: non-duplicate NCR must set "
            "Duplicate of: N/A"
        )

    return errors


def validate_markdown(markdown: str) -> list[str]:
    """Return validation errors for a non-conformance register."""
    entries, errors = _parse_entries(markdown)
    seen_ids: set[str] = set()
    for ncr_id, summary, line_number, fields in entries:
        if ncr_id in seen_ids:
            errors.append(f"{ncr_id} line {line_number}: duplicate NCR ID")
        seen_ids.add(ncr_id)
        errors.extend(_validate_entry(ncr_id, summary, line_number, fields))
    for ncr_id, _, line_number, fields in entries:
        if fields.get("State") != "DUPLICATE":
            continue
        duplicate_of = fields.get("Duplicate of", "")
        if duplicate_of == ncr_id:
            errors.append(
                f"{ncr_id} line {line_number}: Duplicate of cannot reference "
                "itself"
            )
        elif NCR_ID.fullmatch(duplicate_of) and duplicate_of not in seen_ids:
            errors.append(
                f"{ncr_id} line {line_number}: Duplicate of target does not "
                "exist in this register"
            )
    return errors


def validate_file(path: Path) -> list[str]:
    """Validate one UTF-8 NCR register file."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        return [f"{path}: {error}"]
    return validate_markdown(text)


def main() -> int:
    """Validate one or more non-conformance registers."""
    parser = argparse.ArgumentParser(
        description="Validate the append-only non-conformance register."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        type=Path,
        default=[Path("docs/quality/non-conformance-register.md")],
        help=(
            "register path "
            "(default: docs/quality/non-conformance-register.md)"
        ),
    )
    args = parser.parse_args()
    failed = False
    for path in args.paths:
        errors = validate_file(path)
        if errors:
            failed = True
            for error in errors:
                print(f"ERROR: {error}", file=sys.stderr)
        else:
            print(f"PASS: {path}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
