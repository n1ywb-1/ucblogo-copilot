#!/usr/bin/env python3
"""Capture reusable host-only evidence identity snapshots.

This module reads Git and artifact state, hashes bytes, renders canonical JSON
or Markdown, and writes snapshots atomically. It does not execute shell,
network, configure, build, test, or mutating Git operations.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Iterable, cast


SCHEMA = "ucblogo-copilot/evidence-identity-capture/v1"
REPOSITORY = "n1ywb-1/ucblogo-copilot"
UTC_TIMESTAMP = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$"
)
GIT_SHA = re.compile(r"^[0-9A-Fa-f]{40}$")
VALID_VERDICTS = {"PASS", "FAIL", "BLOCKED", "N/A"}
VALID_APPROVAL_STATES = {"Approved", "Pending", "Not applicable"}


class CaptureError(ValueError):
    """Evidence capture input or snapshot validation failed."""


def _run_git(worktree: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run one read-only argument-array Git command."""
    environment = os.environ.copy()
    environment.pop("GIT_DIR", None)
    environment.pop("GIT_WORK_TREE", None)
    environment.pop("GIT_INDEX_FILE", None)
    environment.pop("GIT_OBJECT_DIRECTORY", None)
    environment.pop("GIT_ALTERNATE_OBJECT_DIRECTORIES", None)
    return subprocess.run(
        ["git", "-C", str(worktree), *args],
        check=False,
        capture_output=True,
        text=True,
        env=environment,
    )


def _git_value(worktree: Path, *args: str) -> str | None:
    """Return Git stdout or None when the read command fails."""
    result = _run_git(worktree, *args)
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def sha256_file(path: Path) -> str:
    """Return the SHA-256 hex digest over exact file bytes."""
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _valid_timestamp(timestamp: str) -> bool:
    """Return whether timestamp is exact UTC calendar format."""
    if not UTC_TIMESTAMP.fullmatch(timestamp):
        return False
    try:
        parsed = datetime.strptime(timestamp, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    return parsed.strftime("%Y-%m-%dT%H:%M:%SZ") == timestamp


def _anchored_path(worktree: Path, path: Path) -> Path:
    """Anchor a relative path to the selected worktree."""
    if path.is_absolute():
        return path
    return worktree.resolve() / path


def _gitlink(worktree: Path, source: str) -> str | None:
    """Read a host HEAD or index gitlink for ucblogo-code."""
    if source == "head":
        line = _git_value(worktree, "ls-tree", "HEAD", "--", "ucblogo-code")
    else:
        line = _git_value(worktree, "ls-files", "--stage", "--", "ucblogo-code")
    if not line:
        return None
    fields = line.split()
    if len(fields) < 2:
        return None
    if source == "head":
        if fields[0] != "160000":
            return None
        candidate = fields[2].split("\t", 1)[0] if len(fields) >= 3 else ""
    else:
        if fields[0] != "160000":
            return None
        candidate = fields[1]
    return candidate if GIT_SHA.fullmatch(candidate) else None


def _display_path(worktree: Path, path: Path) -> str:
    """Return an absolute or worktree-relative path for stable JSON."""
    resolved = path.resolve()
    root = worktree.resolve()
    try:
        return resolved.relative_to(root).as_posix()
    except ValueError:
        return str(resolved)


def _artifact_identity(worktree: Path, path: Path) -> dict[str, object]:
    """Capture one regular file or one fail-closed artifact disposition."""
    try:
        resolved = path.resolve()
    except (OSError, RuntimeError) as error:
        return {
            "path": str(path),
            "regular_file": False,
            "size": None,
            "sha256": None,
            "error": str(error),
        }

    root = worktree.resolve()
    try:
        resolved.relative_to(root)
    except ValueError:
        return {
            "path": str(resolved),
            "regular_file": False,
            "size": None,
            "sha256": None,
            "error": "path resolves outside worktree",
        }

    if path.is_symlink():
        return {
            "path": _display_path(worktree, path),
            "regular_file": False,
            "size": None,
            "sha256": None,
            "error": "symlink artifact target",
        }
    if not path.is_file():
        return {
            "path": _display_path(worktree, path),
            "regular_file": False,
            "size": None,
            "sha256": None,
            "error": "missing or non-file artifact",
        }

    try:
        size = path.stat().st_size
        digest = sha256_file(path)
    except OSError as error:
        return {
            "path": _display_path(worktree, path),
            "regular_file": False,
            "size": None,
            "sha256": None,
            "error": str(error),
        }
    return {
        "path": _display_path(worktree, path),
        "regular_file": True,
        "size": size,
        "sha256": digest,
        "error": None,
    }


def _optional_file_identity(
    worktree: Path,
    path: Path | None,
) -> dict[str, object]:
    """Capture optional configure/binary/report file identity."""
    if path is None:
        return {
            "path": None,
            "regular_file": False,
            "size": None,
            "sha256": None,
            "error": None,
        }
    anchored = _anchored_path(worktree, path)
    identity = _artifact_identity(worktree, anchored)
    if identity["regular_file"]:
        identity["executable"] = os.access(anchored, os.X_OK)
    return identity


def capture_snapshot(
    *,
    worktree: Path,
    repository: str,
    task_id: str,
    stage: str,
    scope: str,
    artifacts: Iterable[Path] = (),
    timestamp: str | None = None,
    checker: str = "Development QA",
    approval_state: str = "Pending",
    linked_ncr: str = "N/A",
    supersedes: str = "None",
    configure: str | None = None,
    build_dir: Path | None = None,
    binary: Path | None = None,
    report_sources: Iterable[Path] = (),
    reports: Iterable[Path] = (),
    expected_head: str | None = None,
    expected_gitlink: str | None = None,
    expected_submodule_head: str | None = None,
) -> dict[str, object]:
    """Capture exact live identity and a deterministic verdict."""
    if timestamp is None:
        timestamp = ""
    root = worktree.resolve()
    reasons: list[str] = []
    if repository != REPOSITORY:
        reasons.append("repository identity mismatch")
    origin = _git_value(root, "config", "--get", "remote.origin.url")
    if origin is not None:
        owner_repo = re.sub(
            r"^(?:git@[^:]+:|https://[^/]+/|ssh://[^/]+/)",
            "",
            origin,
        ).removesuffix(".git")
        if owner_repo != REPOSITORY:
            reasons.append("live origin repository mismatch")
    if not root.is_dir():
        reasons.append("worktree missing or not a directory")
        reasons.append("host repository identity unavailable")
    if not _valid_timestamp(timestamp):
        reasons.append("malformed UTC timestamp")
    if not task_id.strip():
        reasons.append("missing task_id")
    if not stage.strip():
        reasons.append("missing stage")
    if not scope.strip():
        reasons.append("missing target scope")
    if not checker.strip():
        reasons.append("missing checker")
    if approval_state not in VALID_APPROVAL_STATES:
        reasons.append("invalid approval_state")
    if approval_state == "Pending":
        reasons.append("approval Pending")

    if not root.is_dir():
        host_status = ""
        host_head = None
        host_branch = "UNKNOWN"
        host_gitlink = None
        index_gitlink = None
    else:
        host_status = _git_value(root, "status", "--porcelain=v1",
                                 "--untracked-files=all") or ""
        host_head = _git_value(root, "rev-parse", "--verify", "HEAD")
        branch = _git_value(root, "symbolic-ref", "--short", "-q", "HEAD")
        host_branch = branch if branch is not None else "DETACHED"
        host_gitlink = _gitlink(root, "head")
        index_gitlink = _gitlink(root, "index")

        if host_head is None or not GIT_SHA.fullmatch(host_head):
            reasons.append("host HEAD is missing or invalid")
        if host_status:
            reasons.append("dirty host worktree")
        if host_gitlink is not None and index_gitlink is not None:
            if host_gitlink != index_gitlink:
                reasons.append("host HEAD/index gitlink mismatch")

    submodule_path = root / "ucblogo-code"
    submodule_present = submodule_path.is_dir()
    submodule_status = ""
    submodule_head = None
    submodule_branch = "UNKNOWN"
    if submodule_present:
        submodule_status = _git_value(
            submodule_path,
            "status",
            "--porcelain=v1",
            "--untracked-files=all",
        ) or ""
        submodule_head = _git_value(
            submodule_path,
            "rev-parse",
            "--verify",
            "HEAD",
        )
        submodule_branch = (
            _git_value(
                submodule_path,
                "symbolic-ref",
                "--short",
                "-q",
                "HEAD",
            )
            or "DETACHED"
        )
        if submodule_status:
            reasons.append("dirty submodule worktree")
        if submodule_head is None or not GIT_SHA.fullmatch(submodule_head):
            reasons.append("submodule HEAD is missing or invalid")
        if (
            host_gitlink is not None
            and submodule_head is not None
            and submodule_head != host_gitlink
        ):
            reasons.append("submodule HEAD mismatches host gitlink")
    elif host_gitlink is not None:
        reasons.append("submodule missing")

    if expected_head is not None:
        if host_head is None or host_head.lower() != expected_head.lower():
            reasons.append("stale host HEAD")
    if expected_gitlink is not None:
        if host_gitlink is None or host_gitlink.lower() != expected_gitlink.lower():
            reasons.append("stale host gitlink")
    if expected_submodule_head is not None:
        if (
            submodule_head is None
            or submodule_head.lower() != expected_submodule_head.lower()
        ):
            reasons.append("stale submodule HEAD")

    artifacts_snapshot: list[dict[str, object]] = []
    for artifact in artifacts:
        path = artifact if artifact.is_absolute() else root / artifact
        identity = _artifact_identity(root, path)
        artifacts_snapshot.append(identity)
        if identity["error"] is not None:
            reasons.append(
                f"artifact blocked: {identity['path']}: {identity['error']}"
            )

    configure_identity: dict[str, object] | None = None
    if configure is not None or build_dir is not None:
        anchored_build_dir = (
            _anchored_path(root, build_dir) if build_dir is not None else None
        )
        configure_identity = {
            "invocation": configure,
            "build_dir": (
                str(anchored_build_dir) if anchored_build_dir is not None else None
            ),
            "evidence": [],
        }
        evidence = configure_identity["evidence"]
        if isinstance(evidence, list) and anchored_build_dir is not None:
            for name in ("config.status", "config.log"):
                evidence_path = anchored_build_dir / name
                if evidence_path.is_file():
                    evidence.append(
                        _artifact_identity(root, evidence_path)
                    )
        evidence_found = isinstance(evidence, list) and bool(evidence)
        if not evidence_found:
            reasons.append("missing applicable configure evidence")

    binary_identity = _optional_file_identity(root, binary)
    if binary is not None and binary_identity["error"] is not None:
        reasons.append("binary blocked")

    report_source_snapshot = [
        _artifact_identity(root, _anchored_path(root, path))
        for path in report_sources
    ]
    report_snapshot = [
        _artifact_identity(root, _anchored_path(root, path))
        for path in reports
    ]
    for report in report_source_snapshot + report_snapshot:
        if report["error"] is not None:
            reasons.append("report identity blocked")

    verdict = "BLOCKED" if reasons else "PASS"
    return {
        "schema": SCHEMA,
        "capture_timestamp": timestamp,
        "repository": repository,
        "worktree": str(root),
        "host": {
            "branch": host_branch,
            "head": host_head,
            "status": host_status,
            "dirty": bool(host_status),
            "head_gitlink": host_gitlink,
            "index_gitlink": index_gitlink,
        },
        "submodule": {
            "present": submodule_present,
            "path": "ucblogo-code",
            "branch": submodule_branch,
            "head": submodule_head,
            "status": submodule_status,
            "dirty": bool(submodule_status),
        },
        "target": {
            "task_id": task_id,
            "stage": stage,
            "scope": scope,
            "checker": checker,
            "approval_state": approval_state,
            "linked_ncr": linked_ncr,
            "supersedes": supersedes,
        },
        "artifacts": artifacts_snapshot,
        "configure": configure_identity,
        "binary": binary_identity if binary is not None else None,
        "report_sources": report_source_snapshot,
        "reports": report_snapshot,
        "verdict": verdict,
        "verdict_reasons": reasons,
    }


def validate_snapshot(snapshot: dict[str, object]) -> list[str]:
    """Return stale/hash/schema errors for a captured snapshot."""
    errors: list[str] = []
    if snapshot.get("schema") != SCHEMA:
        errors.append("invalid evidence snapshot schema")
    timestamp = snapshot.get("capture_timestamp")
    if not isinstance(timestamp, str) or not _valid_timestamp(timestamp):
        errors.append("malformed UTC timestamp")
    host = snapshot.get("host")
    if not isinstance(host, dict):
        errors.append("missing host identity")
    worktree_value = snapshot.get("worktree")
    worktree = Path(str(worktree_value)) if isinstance(worktree_value, str) else None
    if worktree is None:
        errors.append("missing worktree identity")

    if worktree is not None:
        target = snapshot.get("target")
        target_map = target if isinstance(target, dict) else {}
        artifact_paths: list[Path] = []
        artifacts = snapshot.get("artifacts")
        if isinstance(artifacts, list):
            for artifact in artifacts:
                if not isinstance(artifact, dict):
                    continue
                path_value = artifact.get("path")
                if isinstance(path_value, str):
                    candidate = Path(path_value)
                    artifact_paths.append(
                        candidate
                        if candidate.is_absolute()
                        else worktree / candidate
                    )
        live = capture_snapshot(
            worktree=worktree,
            repository=str(snapshot.get("repository", "")),
            task_id=str(target_map.get("task_id", "")),
            stage=str(target_map.get("stage", "")),
            scope=str(target_map.get("scope", "")),
            artifacts=artifact_paths,
            timestamp=timestamp if isinstance(timestamp, str) else "",
            checker=str(target_map.get("checker", "")),
            approval_state=str(target_map.get("approval_state", "")),
            linked_ncr=str(target_map.get("linked_ncr", "N/A")),
            supersedes=str(target_map.get("supersedes", "None")),
        )
        recorded_host = snapshot.get("host")
        live_host = live["host"]
        if isinstance(recorded_host, dict) and isinstance(live_host, dict):
            for field in ("branch", "head", "head_gitlink", "index_gitlink"):
                if recorded_host.get(field) != live_host.get(field):
                    errors.append(f"stale live host identity: {field}")
            if live_host.get("dirty"):
                errors.append("stale live host: dirty worktree")
        recorded_submodule = snapshot.get("submodule")
        live_submodule = live["submodule"]
        if (
            isinstance(recorded_submodule, dict)
            and isinstance(live_submodule, dict)
        ):
            for field in ("present", "branch", "head", "dirty"):
                if recorded_submodule.get(field) != live_submodule.get(field):
                    errors.append(f"stale live submodule identity: {field}")

    verdict = snapshot.get("verdict")
    if verdict not in VALID_VERDICTS:
        errors.append("invalid verdict")

    artifacts = snapshot.get("artifacts")
    if isinstance(artifacts, list):
        for artifact in artifacts:
            if not isinstance(artifact, dict):
                errors.append("malformed artifact identity")
                continue
            path_value = artifact.get("path")
            recorded_hash = artifact.get("sha256")
            if not isinstance(path_value, str):
                continue
            candidate = Path(path_value)
            if worktree is not None and not candidate.is_absolute():
                candidate = worktree / candidate
            if candidate.is_symlink() or not candidate.is_file():
                errors.append("stale artifact: missing, symlink, or non-file")
                continue
            try:
                current_hash = sha256_file(candidate)
            except OSError as error:
                errors.append(f"stale artifact: {error}")
                continue
            if recorded_hash != current_hash:
                errors.append("stale artifact hash")
    else:
        errors.append("missing artifact identity list")

    binary = snapshot.get("binary")
    if isinstance(binary, dict) and binary.get("path") is not None:
        path_value = binary.get("path")
        recorded_hash = binary.get("sha256")
        if isinstance(path_value, str):
            candidate = Path(path_value)
            if worktree is not None and not candidate.is_absolute():
                candidate = worktree / candidate
            if candidate.is_file():
                try:
                    if sha256_file(candidate) != recorded_hash:
                        errors.append("stale binary hash")
                except OSError as error:
                    errors.append(f"stale binary: {error}")
            else:
                errors.append("stale binary: missing or non-file")

    for field in ("report_sources", "reports"):
        values = snapshot.get(field)
        if not isinstance(values, list):
            continue
        for report in values:
            if not isinstance(report, dict):
                errors.append(f"malformed {field} identity")
                continue
            path_value = report.get("path")
            recorded_hash = report.get("sha256")
            if not isinstance(path_value, str):
                continue
            candidate = Path(path_value)
            if worktree is not None and not candidate.is_absolute():
                candidate = worktree / candidate
            if candidate.is_file():
                try:
                    if sha256_file(candidate) != recorded_hash:
                        errors.append(f"stale {field} hash")
                except OSError as error:
                    errors.append(f"stale {field}: {error}")
            else:
                errors.append(f"stale {field}: missing or non-file")
    return errors


def render_markdown(snapshot: dict[str, object]) -> str:
    """Render canonical Markdown from a captured JSON snapshot."""
    host = snapshot["host"]
    submodule = snapshot["submodule"]
    target = snapshot["target"]
    if not isinstance(host, dict):
        host = {}
    if not isinstance(submodule, dict):
        submodule = {}
    if not isinstance(target, dict):
        target = {}
    lines = [
        "# Evidence Identity Card",
        "",
        f"- Repository: `{snapshot['repository']}`",
        f"- Worktree: `{snapshot['worktree']}`",
        f"- Host branch: `{host.get('branch')}`",
        f"- Host HEAD: `{host.get('head')}`",
        f"- Host dirty: `{host.get('dirty')}`",
        f"- Host status: `{host.get('status')}`",
        f"- Host HEAD gitlink: `{host.get('head_gitlink')}`",
        f"- Index gitlink: `{host.get('index_gitlink')}`",
        f"- Submodule present: `{submodule.get('present')}`",
        f"- Submodule branch: `{submodule.get('branch')}`",
        f"- Submodule HEAD: `{submodule.get('head')}`",
        f"- Submodule dirty: `{submodule.get('dirty')}`",
        f"- Submodule status: `{submodule.get('status')}`",
        f"- Timestamp: `{snapshot['capture_timestamp']}`",
        f"- Task: `{target.get('task_id')}`",
        f"- Stage: `{target.get('stage')}`",
        f"- Target scope: `{target.get('scope')}`",
        f"- Checker: `{target.get('checker')}`",
        f"- Approval state: `{target.get('approval_state')}`",
        f"- Verdict: `{snapshot['verdict']}`",
        f"- Linked NCR: `{target.get('linked_ncr')}`",
        f"- Supersedes: `{target.get('supersedes')}`",
        "",
    ]
    artifacts = snapshot.get("artifacts")
    if isinstance(artifacts, list):
        lines.extend(["## Artifacts", ""])
        for artifact in artifacts:
            if isinstance(artifact, dict):
                lines.append(
                    f"- `{artifact.get('path')}`: "
                    f"size `{artifact.get('size')}`, "
                    f"SHA-256 `{artifact.get('sha256')}`, "
                    f"regular `{artifact.get('regular_file')}`, "
                    f"error `{artifact.get('error')}`"
                )
        lines.append("")
    configure = snapshot.get("configure")
    if isinstance(configure, dict):
        lines.extend([
            "## Configure",
            "",
            f"- Invocation: `{configure.get('invocation')}`",
            f"- Build directory: `{configure.get('build_dir')}`",
            "",
        ])
    binary = snapshot.get("binary")
    if isinstance(binary, dict):
        lines.extend([
            "## Binary",
            "",
            f"- `{binary.get('path')}`: "
            f"size `{binary.get('size')}`, "
            f"SHA-256 `{binary.get('sha256')}`, "
            f"regular `{binary.get('regular_file')}`, "
            f"executable `{binary.get('executable')}`",
            "",
        ])
    for field_name in ("report_sources", "reports"):
        values = snapshot.get(field_name)
        if isinstance(values, list) and values:
            heading = "Report sources" if field_name == "report_sources" else "Reports"
            lines.extend([f"## {heading}", ""])
            for value in values:
                if isinstance(value, dict):
                    lines.append(
                        f"- `{value.get('path')}`: "
                        f"size `{value.get('size')}`, "
                        f"SHA-256 `{value.get('sha256')}`, "
                        f"regular `{value.get('regular_file')}`"
                    )
            lines.append("")
    return "\n".join(lines)


def write_snapshot(output: Path, snapshot: dict[str, object]) -> None:
    """Atomically write canonical JSON without overwriting any existing file."""
    if output.is_symlink():
        raise CaptureError("snapshot output must not be a symlink")
    if output.exists():
        raise CaptureError("snapshot output already exists")
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise CaptureError("snapshot output already exists")

    content = json.dumps(snapshot, indent=2, sort_keys=True) + "\n"
    fd = -1
    temp_name: str | None = None
    try:
        fd, temp_name = tempfile.mkstemp(
            prefix=f".{output.name}.",
            suffix=".tmp",
            dir=str(output.parent),
        )
        with os.fdopen(fd, "wb") as temp_file:
            fd = -1
            temp_file.write(content.encode("utf-8"))
            temp_file.flush()
            os.fsync(temp_file.fileno())
        if output.exists():
            raise CaptureError("snapshot output already exists")
        os.link(temp_name, output)
        os.unlink(temp_name)
        temp_name = None
    finally:
        if fd >= 0:
            os.close(fd)
        if temp_name is not None:
            try:
                os.unlink(temp_name)
            except FileNotFoundError:
                pass


def _build_parser() -> argparse.ArgumentParser:
    """Build the capture/validate command-line interface."""
    parser = argparse.ArgumentParser(
        description="Capture reusable host-only evidence identity.",
    )
    subcommands = parser.add_subparsers(dest="command", required=True)

    capture = subcommands.add_parser("capture")
    capture.add_argument("--task-id", required=True)
    capture.add_argument("--stage", required=True)
    capture.add_argument("--repository", default=REPOSITORY)
    capture.add_argument("--worktree", required=True, type=Path)
    capture.add_argument("--scope", default="evidence capture")
    capture.add_argument("--artifact", action="append", type=Path, default=[])
    capture.add_argument("--configure")
    capture.add_argument("--build-dir", type=Path)
    capture.add_argument("--binary", type=Path)
    capture.add_argument("--report-source", action="append", type=Path, default=[])
    capture.add_argument("--report", action="append", type=Path, default=[])
    capture.add_argument("--timestamp")
    capture.add_argument("--checker", default="Development QA")
    capture.add_argument("--approval-state", default="Pending")
    capture.add_argument("--linked-ncr", default="N/A")
    capture.add_argument("--supersedes", default="None")
    capture.add_argument("--expected-head")
    capture.add_argument("--expected-gitlink")
    capture.add_argument("--expected-submodule-head")
    capture.add_argument("--output", type=Path)
    capture.add_argument("--format", choices=("json", "markdown"), default="json")

    validate = subcommands.add_parser("validate")
    validate.add_argument("--input", required=True, type=Path)
    validate.add_argument("--target-head")
    validate.add_argument("--target-gitlink")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the evidence capture CLI."""
    args = _build_parser().parse_args(argv)
    if args.command == "capture":
        snapshot = capture_snapshot(
            worktree=args.worktree,
            repository=args.repository,
            task_id=args.task_id,
            stage=args.stage,
            scope=args.scope,
            artifacts=args.artifact,
            timestamp=args.timestamp,
            checker=args.checker,
            approval_state=args.approval_state,
            linked_ncr=args.linked_ncr,
            supersedes=args.supersedes,
            configure=args.configure,
            build_dir=args.build_dir,
            binary=args.binary,
            report_sources=args.report_source,
            reports=args.report,
            expected_head=args.expected_head,
            expected_gitlink=args.expected_gitlink,
            expected_submodule_head=args.expected_submodule_head,
        )
        errors = validate_snapshot(snapshot)
        if errors:
            snapshot["verdict"] = "BLOCKED"
            snapshot["verdict_reasons"] = errors

        if args.output is not None:
            try:
                write_snapshot(args.output, snapshot)
            except (CaptureError, OSError) as error:
                print(f"ERROR: {error}", file=sys.stderr)
                return 1
        if args.format == "markdown":
            sys.stdout.write(render_markdown(snapshot))
        else:
            sys.stdout.write(json.dumps(snapshot, indent=2, sort_keys=True) + "\n")
        if snapshot["verdict"] == "BLOCKED":
            reasons = cast(list[str], snapshot["verdict_reasons"])
            for reason in reasons:
                print(f"ERROR: {reason}", file=sys.stderr)
            return 1
        return 0

    try:
        with args.input.open("r", encoding="utf-8") as source:
            snapshot = json.load(source)
    except (OSError, json.JSONDecodeError) as read_error:
        print(f"ERROR: cannot read snapshot: {read_error}", file=sys.stderr)
        return 1
    if not isinstance(snapshot, dict):
        print("ERROR: snapshot must be a JSON object", file=sys.stderr)
        return 1

    errors = validate_snapshot(snapshot)
    host = snapshot.get("host")
    if args.target_head is not None:
        if not isinstance(host, dict):
            errors.append("missing host identity")
        elif host.get("head") != args.target_head:
            errors.append("stale target HEAD")
    if args.target_gitlink is not None:
        if not isinstance(host, dict):
            errors.append("missing host identity")
        elif host.get("head_gitlink") != args.target_gitlink:
            errors.append("stale target gitlink")
    if errors:
        for validation_error in errors:
            print(f"ERROR: {validation_error}", file=sys.stderr)
        print("BLOCKED", file=sys.stdout)
        return 1
    print("PASS", file=sys.stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
