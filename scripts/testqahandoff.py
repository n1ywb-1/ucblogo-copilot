#!/usr/bin/env python3
"""Tests for the QA and Deliverable Handoff Helper."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import fcntl
import os
import time
from unittest.mock import patch
import unittest
from collections.abc import Callable
from pathlib import Path
from runpy import run_path
from typing import cast


namespace = run_path(str(Path(__file__).with_name("qahandoff.py")))
validate_markdown = cast(
    Callable[[str], list[str]],
    namespace["validate_markdown"],
)
append_entry = cast(
    Callable[[Path, Path], str],
    namespace["append_entry"],
)


VALID_ENTRY = """\
### QA-2026-12-04-001 — Valid helper implementation check

- `UTC timestamp`: 2026-12-04T12:00:00Z
- `Task/session`: CA-0005 / Handoff helper implementation
- `Stage/scope`: TDD Implementation
- `Check type`: Independent QA
- `Owner/checker`: Development QA
- `Result`: PASS
- `Target revision/artifact`: scripts/qahandoff.py at fba3845
- `Commands/method`: python3 scripts/testqahandoff.py
- `Evidence`: The focused unittest suite passed for the exact helper artifact.
- `Findings/corrections`: No defects identified.
- `Residual risks/limits`: Atomic append behavior depends on local filesystems.
- `Supersedes`: None
"""


class QAHandOffValidatorTests(unittest.TestCase):
    """Test canonical QA entries and append behavior."""

    def test_accepts_valid_entry(self) -> None:
        """Accept a complete canonical PASS entry."""
        self.assertEqual(validate_markdown(VALID_ENTRY), [])

    def test_rejects_incomplete_entry(self) -> None:
        """Reject missing or empty required fields."""
        incomplete = VALID_ENTRY.replace(
            "- `Evidence`: The focused unittest suite passed "
            "for the exact helper artifact.\n",
            "",
        )
        errors = validate_markdown(incomplete)
        self.assertTrue(
            any("missing required field Evidence" in error for error in errors)
        )

    def test_rejects_duplicate_result_ids(self) -> None:
        """Reject repeated result IDs in one document."""
        repeated = VALID_ENTRY + "\n" + VALID_ENTRY
        errors = validate_markdown(repeated)
        self.assertTrue(
            any("duplicate QA result ID" in error for error in errors)
        )

    def test_accepts_valid_superseding_entry(self) -> None:
        """Accept a correction that names an earlier result."""
        correction = VALID_ENTRY.replace(
            "QA-2026-12-04-001",
            "QA-2026-12-04-002",
        ).replace(
            "- `Result`: PASS",
            "- `Result`: PASS",
        ).replace(
            "- `Supersedes`: None",
            "- `Supersedes`: QA-2026-12-04-001",
        )
        document = VALID_ENTRY + "\n" + correction
        self.assertEqual(validate_markdown(document), [])

    def test_rejects_malformed_supersedes(self) -> None:
        """Require None or a canonical QA result ID."""
        invalid = VALID_ENTRY.replace(
            "- `Supersedes`: None",
            "- `Supersedes`: OLD-001",
        )
        errors = validate_markdown(invalid)
        self.assertTrue(
            any("invalid Supersedes" in error for error in errors)
        )

    def test_rejects_invalid_result(self) -> None:
        """Reject results outside the canonical allowed set."""
        invalid = VALID_ENTRY.replace(
            "- `Result`: PASS",
            "- `Result`: OK",
        )
        errors = validate_markdown(invalid)
        self.assertTrue(
            any("invalid Result" in error for error in errors)
        )

    def test_rejects_missing_exact_target_or_revision(self) -> None:
        """Reject vague or placeholder target/revision values."""
        invalid = VALID_ENTRY.replace(
            "- `Target revision/artifact`: scripts/qahandoff.py at fba3845",
            "- `Target revision/artifact`: HEAD",
        )
        errors = validate_markdown(invalid)
        self.assertTrue(
            any("exact target/revision" in error for error in errors)
        )

        bare_artifact = VALID_ENTRY.replace(
            "- `Target revision/artifact`: scripts/qahandoff.py at fba3845",
            "- `Target revision/artifact`: scripts/qahandoff.py",
        )
        self.assertTrue(
            any(
                "exact target/revision" in error
                for error in validate_markdown(bare_artifact)
            )
        )

        vague_revision = VALID_ENTRY.replace(
            "- `Target revision/artifact`: scripts/qahandoff.py at fba3845",
            "- `Target revision/artifact`: latest commit",
        )
        self.assertTrue(
            any(
                "exact target/revision" in error
                for error in validate_markdown(vague_revision)
            )
        )

        build_id = VALID_ENTRY.replace(
            "- `Target revision/artifact`: scripts/qahandoff.py at fba3845",
            "- `Target revision/artifact`: build 20261205",
        )
        self.assertTrue(
            any(
                "exact target/revision" in error
                for error in validate_markdown(build_id)
            )
        )

        bare_sha = VALID_ENTRY.replace(
            "- `Target revision/artifact`: scripts/qahandoff.py at fba3845",
            (
                "- `Target revision/artifact`: "
                "030a605d70ad9cd9be1a852831986c9a4530bcc4"
            ),
        )
        self.assertEqual(validate_markdown(bare_sha), [])

    def test_new_entry_requires_canonical_syntax(self) -> None:
        """Require canonical syntax for appendable entry files."""
        legacy = VALID_ENTRY.replace(
            "### QA-2026-12-04-001 — Valid helper implementation check",
            "## `QA-2026-12-04-001 — Valid helper implementation check`",
        )
        legacy = legacy.replace("- `UTC timestamp`: ", "- `UTC timestamp: ")
        legacy = legacy.replace("- `Task/session`: ", "- `Task/session: ")
        _qa_id, errors = namespace["_validate_entry_document"](legacy)
        self.assertTrue(
            any("canonical QA/check heading" in error for error in errors)
        )

    def test_rejects_missing_evidence_or_commands(self) -> None:
        """Require command/method and evidence fields."""
        invalid = VALID_ENTRY.replace(
            "- `Commands/method`: python3 scripts/testqahandoff.py",
            "- `Commands/method`: ",
        ).replace(
            "- `Evidence`: The focused unittest suite passed "
            "for the exact helper artifact.",
            "- `Evidence`: ",
        )
        errors = validate_markdown(invalid)
        self.assertTrue(
            any("empty required field Commands/method" in error
                for error in errors)
        )
        self.assertTrue(
            any("empty required field Evidence" in error
                for error in errors)
        )

    def test_cli_append_is_append_only_and_duplicate_safe(self) -> None:
        """Append through the CLI once, preserving the earlier prefix."""
        script = Path(__file__).with_name("qahandoff.py")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            qa_log = root / "qa-result-log.md"
            first_entry = root / "first.md"
            second_entry = root / "second.md"
            duplicate_entry = root / "duplicate.md"

            seed = VALID_ENTRY.replace(
                "QA-2026-12-04-001",
                "QA-2026-12-04-000",
            )
            qa_log.write_text(
                "# QA and Check Result Log\n\n" + seed,
                encoding="utf-8",
            )
            first_entry.write_text(VALID_ENTRY, encoding="utf-8")

            first_result = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "append",
                    str(qa_log),
                    str(first_entry),
                ],
                capture_output=True,
                check=False,
                text=True,
            )
            self.assertEqual(first_result.returncode, 0, first_result.stderr)

            prefix = b"# QA and Check Result Log\n\n"
            first_bytes = qa_log.read_bytes()
            self.assertTrue(first_bytes.startswith(prefix))

            correction = VALID_ENTRY.replace(
                "QA-2026-12-04-001",
                "QA-2026-12-04-002",
            ).replace(
                "- `Supersedes`: None",
                "- `Supersedes`: QA-2026-12-04-001",
            )
            second_entry.write_text(correction, encoding="utf-8")
            second_result = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "append",
                    str(qa_log),
                    str(second_entry),
                ],
                capture_output=True,
                check=False,
                text=True,
            )
            self.assertEqual(second_result.returncode, 0, second_result.stderr)

            second_bytes = qa_log.read_bytes()
            self.assertTrue(second_bytes.startswith(first_bytes))

            duplicate_entry.write_text(VALID_ENTRY, encoding="utf-8")
            before_duplicate = qa_log.read_bytes()
            duplicate_result = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "append",
                    str(qa_log),
                    str(duplicate_entry),
                ],
                capture_output=True,
                check=False,
                text=True,
            )
            self.assertNotEqual(duplicate_result.returncode, 0)
            self.assertEqual(qa_log.read_bytes(), before_duplicate)

    def test_append_api_validates_before_write(self) -> None:
        """The Python append API must reject invalid entries without writes."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            qa_log = root / "qa.md"
            entry_file = root / "entry.md"
            qa_log.write_text(
                "# QA Log\n\n"
                + VALID_ENTRY.replace(
                    "QA-2026-12-04-001",
                    "QA-2026-12-04-000",
                ),
                encoding="utf-8",
            )
            entry_file.write_text(
                VALID_ENTRY.replace("- `Result`: PASS", "- `Result`: NOPE"),
                encoding="utf-8",
            )
            before = qa_log.read_bytes()
            with self.assertRaises(ValueError):
                append_entry(qa_log, entry_file)
            self.assertEqual(qa_log.read_bytes(), before)

    def test_rejects_empty_log_and_single_dangling_supersedes(self) -> None:
        """Require at least one entry and a resolvable predecessor."""
        self.assertTrue(
            any("no QA/check-result entries" in error
                for error in validate_markdown("# QA Log\n"))
        )
        dangling = VALID_ENTRY.replace(
            "- `Supersedes`: None",
            "- `Supersedes`: QA-2026-12-04-999",
        )
        self.assertTrue(
            any(
                "does not exist" in error
                for error in validate_markdown(dangling)
            )
        )

    def test_append_serializes_concurrent_writers(self) -> None:
        """Block a CLI writer until the stable append lock is released."""
        script = Path(__file__).with_name("qahandoff.py")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            qa_log = root / "qa.md"
            entry_file = root / "entry.md"
            lock_path = root / ".qa.md.lock"
            qa_log.write_text(
                "# QA Log\n\n"
                + VALID_ENTRY.replace(
                    "QA-2026-12-04-001",
                    "QA-2026-12-04-000",
                ),
                encoding="utf-8",
            )
            entry_file.write_text(VALID_ENTRY, encoding="utf-8")

            lock_fd = os.open(
                lock_path,
                os.O_RDWR | os.O_CREAT,
                0o600,
            )
            try:
                fcntl.flock(lock_fd, fcntl.LOCK_EX)
                process = subprocess.Popen(
                    [
                        sys.executable,
                        str(script),
                        "append",
                        str(qa_log),
                        str(entry_file),
                    ],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                )
                time.sleep(0.2)
                self.assertIsNone(process.poll())
            finally:
                fcntl.flock(lock_fd, fcntl.LOCK_UN)
                os.close(lock_fd)

            stdout, stderr = process.communicate(timeout=5)
            self.assertEqual(process.returncode, 0, stderr)
            self.assertIn("APPENDED:", stdout)
            self.assertIn("QA-2026-12-04-001", qa_log.read_text("utf-8"))

    def test_two_concurrent_appends_preserve_both_entries(self) -> None:
        """Serialize two simultaneous writers without losing either entry."""
        script = Path(__file__).with_name("qahandoff.py")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            qa_log = root / "qa.md"
            first_entry = root / "first.md"
            second_entry = root / "second.md"
            qa_log.write_text(
                "# QA Log\n\n"
                + VALID_ENTRY.replace(
                    "QA-2026-12-04-001",
                    "QA-2026-12-04-000",
                ),
                encoding="utf-8",
            )
            first_entry.write_text(VALID_ENTRY, encoding="utf-8")
            second_entry.write_text(
                VALID_ENTRY.replace(
                    "QA-2026-12-04-001",
                    "QA-2026-12-04-002",
                ),
                encoding="utf-8",
            )
            processes = [
                subprocess.Popen(
                    [
                        sys.executable,
                        str(script),
                        "append",
                        str(qa_log),
                        str(entry),
                    ],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                )
                for entry in (first_entry, second_entry)
            ]
            for process in processes:
                _stdout, stderr = process.communicate(timeout=10)
                self.assertEqual(process.returncode, 0, stderr)

            final_text = qa_log.read_text(encoding="utf-8")
            self.assertEqual(final_text.count("QA-2026-12-04-000"), 1)
            self.assertEqual(final_text.count("QA-2026-12-04-001"), 1)
            self.assertEqual(final_text.count("QA-2026-12-04-002"), 1)
            self.assertEqual(validate_markdown(final_text), [])

    def test_append_runs_post_replace_semantic_validation(self) -> None:
        """Fail conservatively if post-replace semantic validation fails."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            qa_log = root / "qa.md"
            entry_file = root / "entry.md"
            qa_log.write_text(
                "# QA Log\n\n"
                + VALID_ENTRY.replace(
                    "QA-2026-12-04-001",
                    "QA-2026-12-04-000",
                ),
                encoding="utf-8",
            )
            entry_file.write_text(VALID_ENTRY, encoding="utf-8")
            real_validate = cast(
                Callable[[str], list[str]],
                append_entry.__globals__["validate_markdown"],
            )
            calls = 0

            def force_post_failure(markdown: str) -> list[str]:
                """Fail the third semantic validation after replacement."""
                nonlocal calls
                calls += 1
                if calls == 3:
                    return ["forced post-append validation failure"]
                return real_validate(markdown)

            with patch.dict(
                append_entry.__globals__,
                {"validate_markdown": force_post_failure},
            ):
                with self.assertRaisesRegex(
                    ValueError,
                    "post-append validation",
                ):
                    append_entry(qa_log, entry_file)

    def test_append_fails_when_directory_fsync_fails(self) -> None:
        """Treat directory sync failure as an unsuccessful append."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            qa_log = root / "qa.md"
            entry_file = root / "entry.md"
            qa_log.write_text(
                "# QA Log\n\n"
                + VALID_ENTRY.replace(
                    "QA-2026-12-04-001",
                    "QA-2026-12-04-000",
                ),
                encoding="utf-8",
            )
            entry_file.write_text(VALID_ENTRY, encoding="utf-8")
            real_fsync = os.fsync
            calls = 0

            def fail_directory_sync(file_descriptor: int) -> None:
                """Fail only the second fsync, which targets the directory."""
                nonlocal calls
                calls += 1
                if calls == 2:
                    raise OSError("forced directory fsync failure")
                real_fsync(file_descriptor)

            with patch(
                "os.fsync",
                side_effect=fail_directory_sync,
            ):
                with self.assertRaisesRegex(
                    ValueError,
                    "could not fsync qa log directory",
                ):
                    append_entry(qa_log, entry_file)

    def test_append_rejects_symlink_and_invalid_utf8(self) -> None:
        """Reject aliasing and undecodable entry/log inputs."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            qa_log = root / "qa.md"
            qa_link = root / "qa-link.md"
            entry_file = root / "entry.md"
            qa_log.write_text(
                "# QA Log\n\n"
                + VALID_ENTRY.replace(
                    "QA-2026-12-04-001",
                    "QA-2026-12-04-000",
                ),
                encoding="utf-8",
            )
            qa_link.symlink_to(qa_log)
            entry_file.write_text(VALID_ENTRY, encoding="utf-8")

            with self.assertRaises(ValueError):
                append_entry(qa_link, entry_file)

            entry_file.write_bytes(b"\xff")
            with self.assertRaises(ValueError):
                append_entry(qa_log, entry_file)


class QAHandOffPolicyTests(unittest.TestCase):
    """Test required handoff and appender policy assertions."""

    def test_qa_plan_edit_permission_is_explicit_and_bounded(self) -> None:
        """Require explicit QA plan editing without implementation writes."""
        qa_policy = Path(
            ".github/agents/development-qa.agent.md"
        ).read_text(encoding="utf-8")
        tool_line = next(
            line for line in qa_policy.splitlines()
            if line.startswith("tools:")
        )
        policy = qa_policy.casefold()
        self.assertIn("edit", tool_line.casefold())
        self.assertIn("explicitly assigned", policy)
        self.assertIn("plan or test plan", policy)
        self.assertIn("do not edit source", policy)
        self.assertIn("git history", policy)
        self.assertIn("fresh qa", policy)

    def test_handoff_register_is_explicit(self) -> None:
        """Require exact handoff fields and no unresolved Andon closure."""
        orchestration = Path(
            ".github/workflows/development-orchestration.md"
        ).read_text(encoding="utf-8")
        required = (
            "QA result",
            "exact revision/artifact",
            "test report",
            "retrospective",
            "unresolved NCR",
            "residual risk",
            "unresolved/incomplete Andon closure",
        )
        for item in required:
            self.assertIn(item.casefold(), orchestration.casefold())

    def test_appender_owner_and_validation_are_explicit(self) -> None:
        """Require a named appender with before and after validation."""
        qa_policy = Path(
            ".github/agents/development-qa.agent.md"
        ).read_text(encoding="utf-8")
        orchestrator = Path(
            ".github/agents/development-orchestrator.agent.md"
        ).read_text(encoding="utf-8")
        combined = qa_policy + "\n" + orchestrator
        self.assertIn("appender owner", combined.casefold())
        self.assertIn("validate before appending", combined.casefold())
        self.assertIn("validate after appending", combined.casefold())


if __name__ == "__main__":
    unittest.main()
