#!/usr/bin/env python3
"""Tests for reusable host-only evidence identity capture."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path
from runpy import run_path
from typing import cast


SCRIPT = Path(__file__).with_name("captureevidence.py")
NAMESPACE = run_path(str(SCRIPT))
capture_snapshot = cast(
    Callable[..., dict[str, object]],
    NAMESPACE["capture_snapshot"],
)
validate_snapshot = cast(
    Callable[[dict[str, object]], list[str]],
    NAMESPACE["validate_snapshot"],
)
write_snapshot = cast(
    Callable[..., None],
    NAMESPACE["write_snapshot"],
)
sha256_file = cast(
    Callable[[Path], str],
    NAMESPACE["sha256_file"],
)


def git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run one argument-array Git command in a temporary fixture."""
    return subprocess.run(
        ["git", "-C", str(root), *args],
        check=False,
        capture_output=True,
        text=True,
    )


def make_git_repo(root: Path) -> str:
    """Create a clean temporary Git repository and return HEAD."""
    subprocess.run(
        ["git", "-C", str(root), "init", "--quiet"],
        check=True,
    )
    git(root, "config", "user.email", "capture@example.invalid")
    git(root, "config", "user.name", "Capture Test")
    (root / "tracked.txt").write_text("fixture\n", encoding="utf-8")
    git(root, "add", "--", "tracked.txt")
    git(root, "commit", "--quiet", "-m", "fixture")
    return git(root, "rev-parse", "HEAD").stdout.strip()


def make_submodule_fixture(root: Path) -> tuple[Path, str, str]:
    """Create a clean host repository and matching local submodule."""
    source = root / "source"
    parent = root / "parent"
    source.mkdir()
    parent.mkdir()
    source_head = make_git_repo(source)
    parent_head = make_git_repo(parent)
    added = subprocess.run(
        [
            "git",
            "-c",
            "protocol.file.allow=always",
            "-C",
            str(parent),
            "submodule",
            "add",
            "--quiet",
            str(source),
            "ucblogo-code",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    if added.returncode != 0:
        raise AssertionError(added.stderr)
    git(parent, "add", "--", ".gitmodules", "ucblogo-code")
    git(parent, "commit", "--quiet", "-m", "add submodule")
    parent_head = git(parent, "rev-parse", "HEAD").stdout.strip()
    submodule = parent / "ucblogo-code"
    submodule_head = git(submodule, "rev-parse", "HEAD").stdout.strip()
    if submodule_head != source_head:
        raise AssertionError("submodule fixture did not match source HEAD")
    return parent, parent_head, submodule_head


class EvidenceCaptureTests(unittest.TestCase):
    """Test live identity capture and stale/mismatch verdicts."""

    def test_clean_host_fixture_is_pass_and_hashes_bytes(self) -> None:
        """A clean matching host fixture emits PASS and exact hashes."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            head = make_git_repo(root)
            artifact = root / "evidence.bin"
            artifact.write_bytes(b"\x00\xff\x10")
            git(root, "add", "--", "evidence.bin")
            git(root, "commit", "--quiet", "-m", "evidence")
            head = git(root, "rev-parse", "HEAD").stdout.strip()

            snapshot = capture_snapshot(
                worktree=root,
                repository="n1ywb-1/ucblogo-copilot",
                task_id="ECR-54",
                stage="Test",
                scope="host-only capture fixture",
                artifacts=(artifact,),
                timestamp="2026-12-11T01:00:00Z",
                checker="Development QA",
                approval_state="Approved",
                linked_ncr="NCR-2026-12-09-001",
            )

            self.assertEqual(snapshot["verdict"], "PASS")
            host = cast(dict[str, object], snapshot["host"])
            self.assertEqual(host["head"], head)
            artifacts_object = snapshot["artifacts"]
            self.assertIsInstance(artifacts_object, list)
            artifacts = cast(list[dict[str, object]], artifacts_object)
            self.assertEqual(
                artifacts[0]["sha256"],
                hashlib.sha256(b"\x00\xff\x10").hexdigest(),
            )

    def test_dirty_host_is_blocked(self) -> None:
        """Tracked or untracked host changes block PASS."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_git_repo(root)
            (root / "dirty.txt").write_text("dirty\n", encoding="utf-8")

            snapshot = capture_snapshot(
                worktree=root,
                repository="n1ywb-1/ucblogo-copilot",
                task_id="ECR-54",
                stage="Test",
                scope="dirty fixture",
                artifacts=(),
                timestamp="2026-12-11T01:00:00Z",
                approval_state="Approved",
            )

            self.assertEqual(snapshot["verdict"], "BLOCKED")
            reasons = cast(list[str], snapshot["verdict_reasons"])
            self.assertTrue(
                any("dirty host" in reason for reason in reasons)
            )

    def test_malformed_timestamp_is_blocked(self) -> None:
        """Caller timestamp must use canonical UTC seconds."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_git_repo(root)

            snapshot = capture_snapshot(
                worktree=root,
                repository="n1ywb-1/ucblogo-copilot",
                task_id="ECR-54",
                stage="Test",
                scope="timestamp fixture",
                artifacts=(),
                timestamp="2026-12-11",
            )

            self.assertEqual(snapshot["verdict"], "BLOCKED")

            snapshot = capture_snapshot(
                worktree=root,
                repository="n1ywb-1/ucblogo-copilot",
                task_id="ECR-54",
                stage="Test",
                scope="impossible timestamp fixture",
                artifacts=(),
                timestamp="2026-99-99T99:99:99Z",
                approval_state="Approved",
            )
            self.assertEqual(snapshot["verdict"], "BLOCKED")

    def test_unapproved_capture_is_blocked(self) -> None:
        """Pending approval may not produce PASS."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_git_repo(root)

            snapshot = capture_snapshot(
                worktree=root,
                repository="n1ywb-1/ucblogo-copilot",
                task_id="ECR-54",
                stage="Test",
                scope="approval fixture",
                artifacts=(),
                timestamp="2026-12-11T01:00:00Z",
                approval_state="Pending",
            )

            self.assertEqual(snapshot["verdict"], "BLOCKED")
            reasons = cast(list[str], snapshot["verdict_reasons"])
            self.assertTrue(
                any("approval Pending" in reason for reason in reasons)
            )

    def test_missing_configure_evidence_is_blocked(self) -> None:
        """Applicable configure evidence is required."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_git_repo(root)
            build_dir = root / "build"
            build_dir.mkdir()

            snapshot = capture_snapshot(
                worktree=root,
                repository="n1ywb-1/ucblogo-copilot",
                task_id="ECR-54",
                stage="Test",
                scope="configure fixture",
                artifacts=(),
                timestamp="2026-12-11T01:00:00Z",
                approval_state="Approved",
                configure="./configure --enable-objects",
                build_dir=build_dir,
            )

            self.assertEqual(snapshot["verdict"], "BLOCKED")
            reasons = cast(list[str], snapshot["verdict_reasons"])
            self.assertTrue(
                any("missing applicable configure evidence" in reason
                    for reason in reasons)
            )

    def test_zero_crlf_ascii_and_binary_hashes(self) -> None:
        """SHA-256 computes over exact bytes for each file kind."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_git_repo(root)
            files = (
                root / "ascii.txt",
                root / "crlf.txt",
                root / "binary.bin",
                root / "zero.txt",
            )
            files[0].write_text("ascii\n", encoding="utf-8")
            files[1].write_bytes(b"a\r\nb\r\n")
            files[2].write_bytes(b"\x00\x01\xfe\xff")
            files[3].write_bytes(b"")

            snapshot = capture_snapshot(
                worktree=root,
                repository="n1ywb-1/ucblogo-copilot",
                task_id="ECR-54",
                stage="Test",
                scope="hash fixture",
                artifacts=files,
                timestamp="2026-12-11T01:00:00Z",
            )

            artifacts_object = snapshot["artifacts"]
            artifacts = cast(list[dict[str, object]], artifacts_object)
            expected = (
                hashlib.sha256(b"ascii\n").hexdigest(),
                hashlib.sha256(b"a\r\nb\r\n").hexdigest(),
                hashlib.sha256(b"\x00\x01\xfe\xff").hexdigest(),
                hashlib.sha256(b"").hexdigest(),
            )
            self.assertEqual(
                tuple(item["sha256"] for item in artifacts),
                expected,
            )

    def test_symlink_artifact_is_blocked(self) -> None:
        """Symlinks are rejected as ambiguous artifact targets."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_git_repo(root)
            target = root / "target.txt"
            target.write_text("target\n", encoding="utf-8")
            link = root / "link.txt"
            link.symlink_to(target)

            snapshot = capture_snapshot(
                worktree=root,
                repository="n1ywb-1/ucblogo-copilot",
                task_id="ECR-54",
                stage="Test",
                scope="symlink fixture",
                artifacts=(link,),
                timestamp="2026-12-11T01:00:00Z",
            )

            self.assertEqual(snapshot["verdict"], "BLOCKED")

    def test_validate_snapshot_rejects_stale_hash(self) -> None:
        """Validation rejects a snapshot whose target bytes changed."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_git_repo(root)
            artifact = root / "evidence.txt"
            artifact.write_text("before\n", encoding="utf-8")
            snapshot = capture_snapshot(
                worktree=root,
                repository="n1ywb-1/ucblogo-copilot",
                task_id="ECR-54",
                stage="Test",
                scope="stale fixture",
                artifacts=(artifact,),
                timestamp="2026-12-11T01:00:00Z",
            )
            artifact.write_text("after\n", encoding="utf-8")

            errors = validate_snapshot(snapshot)

            self.assertTrue(
                any("stale artifact hash" in error for error in errors)
            )

    def test_write_snapshot_never_overwrites(self) -> None:
        """Explicit snapshot output fails closed on an existing path."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / "snapshot.json"
            output.write_text("existing\n", encoding="utf-8")
            snapshot = {
                "schema": "ucblogo-copilot/evidence-identity-capture/v1",
                "capture_timestamp": "2026-12-11T01:00:00Z",
            }

            with self.assertRaises(ValueError):
                write_snapshot(output, snapshot)

            self.assertEqual(output.read_text("utf-8"), "existing\n")

    def test_matching_submodule_is_clean_and_passes(self) -> None:
        """A clean matching submodule and gitlink emit PASS."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            parent, _parent_head, submodule_head = make_submodule_fixture(root)

            snapshot = capture_snapshot(
                worktree=parent,
                repository="n1ywb-1/ucblogo-copilot",
                task_id="ECR-54",
                stage="Test",
                scope="submodule fixture",
                artifacts=(),
                timestamp="2026-12-11T01:00:00Z",
                approval_state="Approved",
            )

            self.assertEqual(snapshot["verdict"], "PASS")
            submodule = cast(
                dict[str, object],
                snapshot["submodule"],
            )
            self.assertEqual(submodule["head"], submodule_head)

    def test_dirty_mismatched_submodule_is_blocked(self) -> None:
        """Dirty submodule state and gitlink mismatch are BLOCKED."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            parent, _parent_head, submodule_head = make_submodule_fixture(root)
            submodule = parent / "ucblogo-code"
            (submodule / "dirty.txt").write_text("dirty\n", encoding="utf-8")

            snapshot = capture_snapshot(
                worktree=parent,
                repository="n1ywb-1/ucblogo-copilot",
                task_id="ECR-54",
                stage="Test",
                scope="dirty submodule fixture",
                artifacts=(),
                timestamp="2026-12-11T01:00:00Z",
            )

            self.assertEqual(snapshot["verdict"], "BLOCKED")
            reasons = cast(list[str], snapshot["verdict_reasons"])
            self.assertTrue(
                any("dirty submodule" in reason for reason in reasons)
            )
            captured = cast(dict[str, object], snapshot["submodule"])
            self.assertEqual(captured["head"], submodule_head)

    def test_missing_submodule_is_blocked(self) -> None:
        """A host gitlink with no submodule directory is BLOCKED."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            parent, _parent_head, _submodule_head = make_submodule_fixture(root)
            submodule = parent / "ucblogo-code"
            submodule.rename(parent / "removed-submodule")

            snapshot = capture_snapshot(
                worktree=parent,
                repository="n1ywb-1/ucblogo-copilot",
                task_id="ECR-54",
                stage="Test",
                scope="missing submodule fixture",
                artifacts=(),
                timestamp="2026-12-11T01:00:00Z",
            )

            self.assertEqual(snapshot["verdict"], "BLOCKED")
            reasons = cast(list[str], snapshot["verdict_reasons"])
            self.assertTrue(
                any("submodule missing" in reason for reason in reasons)
            )

    def test_submodule_head_mismatch_is_blocked(self) -> None:
        """A submodule HEAD differing from host gitlink is BLOCKED."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            parent, _parent_head, submodule_head = make_submodule_fixture(root)
            submodule = parent / "ucblogo-code"
            (submodule / "next.txt").write_text("next\n", encoding="utf-8")
            git(submodule, "add", "--", "next.txt")
            git(submodule, "commit", "--quiet", "-m", "mismatch")
            new_submodule_head = git(
                submodule,
                "rev-parse",
                "HEAD",
            ).stdout.strip()
            self.assertNotEqual(new_submodule_head, submodule_head)

            snapshot = capture_snapshot(
                worktree=parent,
                repository="n1ywb-1/ucblogo-copilot",
                task_id="ECR-54",
                stage="Test",
                scope="submodule mismatch fixture",
                artifacts=(),
                timestamp="2026-12-11T01:00:00Z",
                approval_state="Approved",
            )

            self.assertEqual(snapshot["verdict"], "BLOCKED")
            reasons = cast(list[str], snapshot["verdict_reasons"])
            self.assertTrue(
                any("submodule HEAD mismatches host gitlink" in reason
                    for reason in reasons)
            )

    def test_cli_capture_and_validate_are_available(self) -> None:
        """The CLI emits canonical JSON and validates it."""
        with tempfile.TemporaryDirectory() as directory:
            container = Path(directory)
            root = container / "repo"
            root.mkdir()
            make_git_repo(root)
            script = Path(__file__).with_name("captureevidence.py")
            output = container / "snapshot.json"
            capture = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "capture",
                    "--task-id",
                    "ECR-54",
                    "--stage",
                    "Test",
                    "--repository",
                    "n1ywb-1/ucblogo-copilot",
                    "--worktree",
                    str(root),
                    "--scope",
                    "CLI fixture",
                    "--timestamp",
                    "2026-12-11T01:00:00Z",
                    "--approval-state",
                    "Approved",
                    "--output",
                    str(output),
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(capture.returncode, 0, capture.stderr)
            snapshot = json.loads(output.read_text(encoding="utf-8"))
            validate = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "validate",
                    "--input",
                    str(output),
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(validate.returncode, 0, validate.stderr)
            self.assertEqual(validate.stdout.strip(), "PASS")
            self.assertEqual(snapshot["verdict"], "PASS")


class EvidenceTemplateTests(unittest.TestCase):
    """Test the Markdown template contract."""

    def test_template_has_required_sections(self) -> None:
        """Require canonical fields and verdict definitions."""
        template = (
            Path(__file__).parents[1]
            / "docs"
            / "templates"
            / "evidence-identity-card.md"
        )
        text = template.read_text(encoding="utf-8")
        for required in (
            "Repository identity",
            "Worktree",
            "Branch",
            "Host HEAD",
            "Index gitlink",
            "Submodule HEAD",
            "SHA-256",
            "PASS",
            "FAIL",
            "BLOCKED",
            "N/A",
        ):
            self.assertIn(required, text)


if __name__ == "__main__":
    unittest.main()
