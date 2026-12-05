#!/usr/bin/env python3
"""QA handoff entry validation and append helpers.

This host-only module validates canonical QA and check-result entries and
appends one complete entry without rewriting earlier append-only log content.
"""

from __future__ import annotations

import argparse
import fcntl
import os
import re
import stat
import sys
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import TypeAlias, cast


CANONICAL_HEADING = re.compile(
    r"^### (?P<qa_id>QA-\d{4}-\d{2}-\d{2}-\d{3}) "
    r"— (?P<summary>.+)$"
)
LEGACY_HEADING = re.compile(
    r'^## `(?P<qa_id>QA-\d{4}-\d{2}-\d{2}-\d{3}) '
    r"— (?P<summary>.+)`$"
)
FIELD_LINE_CANONICAL = re.compile(
    r"^- `(?P<field>[^`]+)`: (?P<value>.*)$"
)
FIELD_LINE_LEGACY = re.compile(
    r"^- `(?P<field>[^:`]+): (?P<value>.*)`$"
)
QA_RESULT_ID = re.compile(r"^QA-\d{4}-\d{2}-\d{2}-\d{3}$")
UTC_TIMESTAMP = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
HEX_REVISION = re.compile(
    r"(?<![0-9A-Za-z])[0-9A-Fa-f]{7,64}(?![0-9A-Za-z])"
)

REQUIRED_FIELDS = (
    "UTC timestamp",
    "Task/session",
    "Stage/scope",
    "Check type",
    "Owner/checker",
    "Result",
    "Target revision/artifact",
    "Commands/method",
    "Evidence",
    "Findings/corrections",
    "Residual risks/limits",
    "Supersedes",
)

VALID_RESULTS = {"PASS", "FAIL", "BLOCKED", "N/A"}
PLACEHOLDER_VALUES = {
    "artifact",
    "commit",
    "current",
    "head",
    "latest",
    "main",
    "master",
    "missing",
    "n/a",
    "none",
    "pending",
    "revision",
    "target",
    "tbd",
    "not specified",
    "none specified",
    "unspecified",
    "unknown",
    "unknown target",
    "working copy",
    "working tree",
}

FieldMap: TypeAlias = dict[str, str]
ParsedEntry: TypeAlias = tuple[str, str, int, FieldMap]


class HandoffError(ValueError):
    """A QA handoff entry or append operation was invalid."""


def _parse_entries(markdown: str) -> tuple[list[ParsedEntry], list[str]]:
    """Parse canonical/legacy headings and retain structural errors."""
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

        heading = CANONICAL_HEADING.fullmatch(line)
        if heading is None:
            heading = LEGACY_HEADING.fullmatch(line)
        if heading is not None:
            finish_entry()
            current_id = heading.group("qa_id")
            current_summary = heading.group("summary")
            current_line = line_number
            current_fields = {}
            continue

        if (
            line.startswith("### QA-")
            or line.startswith("## `QA-")
            or line.startswith("## QA-")
            or (
                line.startswith("### ")
                and not CANONICAL_HEADING.fullmatch(line)
            )
        ):
            errors.append(
                f"line {line_number}: malformed QA/check heading"
            )
            finish_entry()
            current_id = None
            current_summary = ""
            current_fields = {}
            continue

        if current_id is None:
            continue

        if not line.strip() or line.startswith("<!--"):
            continue

        field = FIELD_LINE_CANONICAL.fullmatch(line)
        if field is None:
            field = FIELD_LINE_LEGACY.fullmatch(line)
        if field is None:
            if line.startswith("- `"):
                errors.append(
                    f"{current_id} line {line_number}: "
                    "malformed required-field line"
                )
            continue

        name = field.group("field")
        if name not in REQUIRED_FIELDS:
            errors.append(
                f"{current_id} line {line_number}: "
                f"unknown field {name}"
            )
            continue
        if name in current_fields:
            errors.append(
                f"{current_id} line {line_number}: "
                f"duplicate field {name}"
            )
            continue
        current_fields[name] = field.group("value").strip()

    finish_entry()
    return entries, errors


def _is_substantive(value: str) -> bool:
    """Return whether a required evidence or command value is substantive."""
    normalized = value.strip().casefold()
    if not normalized:
        return False
    if normalized in PLACEHOLDER_VALUES:
        return False
    if normalized.startswith(
        (
            "pending ",
            "unknown ",
            "tbd ",
            "not available",
            "not provided",
            "missing ",
            "no evidence",
        )
    ):
        return False
    if normalized.startswith("<") and normalized.endswith(">"):
        return False
    return True


def _has_exact_target_identity(target: str) -> bool:
    """Return whether target text includes a recognizable revision identity."""
    normalized = target.casefold()
    if HEX_REVISION.search(target) is None:
        return False
    stripped = target.strip()
    if re.fullmatch(r"[0-9A-Fa-f]{40}", stripped):
        return True
    if re.fullmatch(r"[0-9A-Fa-f]{64}", stripped):
        return True
    return any(
        marker in normalized
        for marker in (
            "/",
            "\\",
            " at ",
            "artifact ",
            "commit ",
            "hash ",
            "head ",
            "range ",
            "revision ",
            "sha ",
        )
    )


def _validate_entry(
    qa_id: str,
    summary: str,
    line_number: int,
    fields: FieldMap,
    *,
    strict_target: bool = False,
) -> list[str]:
    """Validate one parsed QA/check-result entry."""
    errors: list[str] = []
    if not summary.strip():
        errors.append(f"{qa_id} line {line_number}: heading summary is empty")

    for field in REQUIRED_FIELDS:
        if field not in fields:
            errors.append(
                f"{qa_id} line {line_number}: "
                f"missing required field {field}"
            )
        elif not fields[field].strip():
            errors.append(
                f"{qa_id} line {line_number}: "
                f"empty required field {field}"
            )

    if errors:
        return errors

    timestamp = fields["UTC timestamp"]
    if not UTC_TIMESTAMP.fullmatch(timestamp):
        errors.append(
            f"{qa_id} line {line_number}: UTC timestamp must use "
            "YYYY-MM-DDTHH:MM:SSZ"
        )
    else:
        try:
            parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        except ValueError:
            errors.append(
                f"{qa_id} line {line_number}: invalid UTC timestamp"
            )
        else:
            if parsed.tzinfo != timezone.utc:
                errors.append(
                    f"{qa_id} line {line_number}: timestamp must use UTC"
                )
            elif timestamp[:10] != qa_id[len("QA-"):len("QA-") + 10]:
                errors.append(
                    f"{qa_id} line {line_number}: "
                    "UTC timestamp date must match the QA result ID date"
                )

    result = fields["Result"]
    if result not in VALID_RESULTS:
        errors.append(
            f"{qa_id} line {line_number}: invalid Result {result}"
        )

    target = fields["Target revision/artifact"]
    target_normalized = target.strip().casefold()
    target_is_placeholder = (
        target_normalized in PLACEHOLDER_VALUES
        or (
            target_normalized.startswith("<")
            and target_normalized.endswith(">")
        )
        or (
            target_normalized.startswith(
                ("unknown ", "pending ", "tbd ", "not specified")
            )
        )
    )
    target_mentions_revision = (
        "head" in target_normalized
        or "branch" in target_normalized
        or "revision" in target_normalized
    )
    if (
        target_is_placeholder
        or (
            strict_target
            and not _has_exact_target_identity(target)
        )
        or (
            target_mentions_revision
            and HEX_REVISION.search(target) is None
        )
    ):
        errors.append(
            f"{qa_id} line {line_number}: "
            "missing exact target/revision"
        )

    commands = fields["Commands/method"]
    if not _is_substantive(commands):
        errors.append(
            f"{qa_id} line {line_number}: "
            "missing exact Commands/method evidence"
        )

    evidence = fields["Evidence"]
    if not _is_substantive(evidence):
        errors.append(
            f"{qa_id} line {line_number}: missing exact Evidence"
        )

    supersedes = fields["Supersedes"]
    if supersedes != "None" and not QA_RESULT_ID.fullmatch(supersedes):
        errors.append(
            f"{qa_id} line {line_number}: "
            "invalid Supersedes; use None or a QA-YYYY-MM-DD-NNN ID"
        )
    if supersedes == qa_id:
        errors.append(
            f"{qa_id} line {line_number}: "
            "Supersedes cannot reference itself"
        )

    if result == "N/A":
        if not evidence or not evidence.strip():
            errors.append(
                f"{qa_id} line {line_number}: "
                "N/A Result requires reasoned Evidence"
            )

    return errors


def validate_markdown(markdown: str) -> list[str]:
    """Return validation errors for a QA/check-result Markdown document."""
    entries, errors = _parse_entries(markdown)
    if not entries:
        errors.append("document contains no QA/check-result entries")
    seen_ids: set[str] = set()
    entry_ids: set[str] = set()

    strict_target = len(entries) == 1
    for qa_id, summary, line_number, fields in entries:
        entry_ids.add(qa_id)
        if qa_id in seen_ids:
            errors.append(
                f"{qa_id} line {line_number}: duplicate QA result ID"
            )
        seen_ids.add(qa_id)
        errors.extend(
            _validate_entry(
                qa_id,
                summary,
                line_number,
                fields,
                strict_target=strict_target,
            )
        )

    for qa_id, _summary, line_number, fields in entries:
        supersedes = fields.get("Supersedes")
        if (
            supersedes is not None
            and supersedes != "None"
            and QA_RESULT_ID.fullmatch(supersedes)
            and supersedes not in entry_ids
        ):
            errors.append(
                f"{qa_id} line {line_number}: "
                f"Supersedes target {supersedes} does not exist"
            )

    return errors


def _validate_entry_document(markdown: str) -> tuple[str, list[str]]:
    """Validate that one entry-file Markdown document contains one entry."""
    entries, errors = _parse_entries(markdown)
    if len(
        [
            line
            for line in markdown.splitlines()
            if CANONICAL_HEADING.fullmatch(line)
        ]
    ) != 1:
        errors.append(
            "entry file must use one canonical QA/check heading"
        )
    if len(entries) != 1:
        errors.append(
            "entry file must contain exactly one QA/check-result entry"
        )
        return "", errors

    qa_id, summary, line_number, fields = entries[0]
    errors.extend(
        _validate_entry(
            qa_id,
            summary,
            line_number,
            fields,
            strict_target=True,
        )
    )

    heading_seen = False
    for line in markdown.splitlines():
        heading = CANONICAL_HEADING.fullmatch(line)
        if heading is not None:
            heading_seen = True
            continue
        if not line.strip() or line.startswith("<!--"):
            continue
        if not heading_seen:
            errors.append(
                "entry file contains content before the QA/check heading"
            )
            continue
        canonical_field = FIELD_LINE_CANONICAL.fullmatch(line)
        if canonical_field is None:
            errors.append(
                "entry file contains content outside canonical entry fields"
            )

    return qa_id, errors


def _entry_separator(original: bytes) -> bytes:
    """Return an append separator that preserves all original bytes."""
    if not original:
        return b""
    if original.endswith(b"\n\n"):
        return b""
    if original.endswith(b"\n"):
        return b"\n"
    return b"\n\n"


@contextmanager
def _append_lock(qa_log: Path) -> Iterator[None]:
    """Serialize appends with one stable lock inode beside the QA log."""
    lock_path = qa_log.with_name(f".{qa_log.name}.lock")
    flags = os.O_RDWR | os.O_CREAT
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        lock_fd = os.open(lock_path, flags, 0o600)
    except OSError as exc:
        raise HandoffError(f"could not open QA log lock: {exc}") from exc
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX)
        yield
    finally:
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_UN)
        finally:
            os.close(lock_fd)


def append_entry(qa_log: Path, entry_file: Path) -> str:
    """Validate and atomically append one entry to an append-only QA log."""
    if qa_log.is_symlink():
        raise HandoffError("qa log must not be a symbolic link")
    if not qa_log.is_file():
        raise HandoffError(
            f"qa log is missing or not a regular file: {qa_log}"
        )
    if entry_file.is_symlink():
        raise HandoffError("entry file must not be a symbolic link")
    if not entry_file.is_file():
        raise HandoffError(
            f"entry file is missing or not a regular file: {entry_file}"
        )

    try:
        entry_text = entry_file.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise HandoffError("entry file is not valid UTF-8") from exc

    qa_id, entry_errors = _validate_entry_document(entry_text)
    if entry_errors:
        raise HandoffError("; ".join(entry_errors))

    with _append_lock(qa_log):
        try:
            log_text = qa_log.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise HandoffError("qa log is not valid UTF-8") from exc

        log_errors = validate_markdown(log_text)
        if log_errors:
            raise HandoffError(
                "qa log is malformed or not appendable: "
                + "; ".join(log_errors)
            )

        existing_entries, _errors = _parse_entries(log_text)
        existing_ids = {entry[0] for entry in existing_entries}
        if qa_id in existing_ids:
            raise HandoffError(f"duplicate QA result ID {qa_id}")

        entry_fields = _parse_entries(entry_text)[0][0][3]
        supersedes = entry_fields["Supersedes"]
        if supersedes != "None" and supersedes not in existing_ids:
            raise HandoffError(
                f"Supersedes target {supersedes} does not exist in the qa log"
            )

        original = qa_log.read_bytes()
        entry_bytes = entry_text.strip().encode("utf-8") + b"\n"
        new_bytes = original + _entry_separator(original) + entry_bytes

        if not new_bytes.startswith(original):
            raise HandoffError(
                "append would move or rewrite earlier qa log content"
            )
        try:
            new_text = new_bytes.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise HandoffError("combined QA log is not valid UTF-8") from exc
        new_errors = validate_markdown(new_text)
        if new_errors:
            raise HandoffError(
                "combined qa log would be invalid: "
                + "; ".join(new_errors)
            )

        fd = -1
        temp_name: str | None = None
        directory_fd = -1
        try:
            try:
                directory_fd = os.open(
                    str(qa_log.parent),
                    os.O_RDONLY,
                )
            except OSError as exc:
                raise HandoffError(
                    f"could not open qa log directory for fsync: {exc}"
                ) from exc
            fd, temp_name = tempfile.mkstemp(
                prefix=f".{qa_log.name}.",
                suffix=".tmp",
                dir=str(qa_log.parent),
            )
            os.fchmod(fd, stat.S_IMODE(qa_log.stat().st_mode))
            with os.fdopen(fd, "wb") as temp_file:
                fd = -1
                temp_file.write(new_bytes)
                temp_file.flush()
                os.fsync(temp_file.fileno())
            os.replace(temp_name, qa_log)
            temp_name = None

            try:
                os.fsync(directory_fd)
            except OSError as exc:
                raise HandoffError(
                    f"could not fsync qa log directory: {exc}"
                ) from exc

            after = qa_log.read_bytes()
            if not after.startswith(original):
                raise HandoffError(
                    "append moved or rewrote earlier qa log content"
                )
            if after != new_bytes:
                raise HandoffError(
                    "atomic qa log append did not produce a complete entry"
                )
            final_errors = validate_markdown(
                after.decode("utf-8", errors="strict")
            )
            if final_errors:
                raise HandoffError(
                    "qa log failed post-append validation: "
                    + "; ".join(final_errors)
                )
        finally:
            if fd >= 0:
                os.close(fd)
            if directory_fd >= 0:
                os.close(directory_fd)
            if temp_name is not None:
                try:
                    os.unlink(temp_name)
                except FileNotFoundError:
                    pass

    return qa_id


def _build_parser() -> argparse.ArgumentParser:
    """Build the host-only QA handoff command-line parser."""
    parser = argparse.ArgumentParser(
        description=(
            "Validate canonical QA/check entries and append them safely."
        ),
    )
    subcommands = parser.add_subparsers(dest="command", required=True)
    validate_parser = subcommands.add_parser(
        "validate",
        help="validate a QA log or one entry file",
    )
    validate_parser.add_argument("file", type=Path)
    append_parser = subcommands.add_parser(
        "append",
        help="append one complete entry atomically",
    )
    append_parser.add_argument("qa_log", type=Path)
    append_parser.add_argument("entry_file", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the QA handoff CLI."""
    args = _build_parser().parse_args(argv)
    command = cast(str, args.command)

    if command == "validate":
        file_path = cast(Path, args.file)
        try:
            text = file_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            print(f"ERROR: cannot read {file_path}: {exc}", file=sys.stderr)
            return 1

        entries, _structural_errors = _parse_entries(text)
        errors = validate_markdown(text)

        if errors:
            for error in errors:
                print(f"ERROR: {error}", file=sys.stderr)
            return 1

        print(
            f"VALID: {file_path} ({len(entries)} QA/check entries)",
            file=sys.stdout,
        )
        return 0

    qa_log = cast(Path, args.qa_log)
    entry_file = cast(Path, args.entry_file)
    try:
        qa_id = append_entry(qa_log, entry_file)
    except (HandoffError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(
        f"APPENDED: {qa_id} to {qa_log}",
        file=sys.stdout,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
