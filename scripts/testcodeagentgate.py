#!/usr/bin/env python3
"""Tests for gated local code-agent retries."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from codeagentgate import (  # noqa: E402
    GateRunError,
    build_attempt_prompt,
    gate_failure_category,
    run_trials,
    select_gate,
)


def completed(
    returncode: int,
    *,
    stdout: str = "",
    stderr: str = "",
) -> subprocess.CompletedProcess[str]:
    """Return one completed-process fixture."""
    return subprocess.CompletedProcess(
        args=[],
        returncode=returncode,
        stdout=stdout,
        stderr=stderr,
    )


class CodeAgentGateTests(unittest.TestCase):
    """Exercise retries, accepted output, and metadata-only telemetry."""

    def test_records_only_ast_node_categories(self) -> None:
        """Preserve structural diagnostics without generated text."""
        category = gate_failure_category(
            "FAIL: Snippet top-level AST: Import+FunctionDef."
        )
        self.assertEqual(category, "structure:Import+FunctionDef")

    def test_builds_three_distinct_prompts_per_cycle(self) -> None:
        """Inject bounded prompt entropy without carrying source context."""
        prompts = [
            build_attempt_prompt(
                "Generate one hashing helper.",
                attempt=attempt,
                previous_category="structure:Import+FunctionDef",
            )
            for attempt in (1, 2, 3)
        ]
        restarted = build_attempt_prompt(
            "Generate one hashing helper.",
            attempt=4,
            previous_category="behavior",
        )

        self.assertEqual(len(set(prompts)), 3)
        self.assertEqual(restarted, prompts[0])
        self.assertNotIn("Import+FunctionDef", prompts[1])
        self.assertIn("structure:Import+FunctionDef", prompts[2])

    def test_selects_gate_by_generated_task_kind(self) -> None:
        """Route object helpers separately from hashing helpers."""
        self.assertEqual(
            select_gate("object").name,
            "checkjsonhelper.py",
        )
        self.assertEqual(
            select_gate("text").name,
            "checkhashing.py",
        )
        self.assertEqual(
            select_gate("ollama-url").name,
            "checkollamaurl.py",
        )

    def test_object_gate_receives_no_hashing_kind_argument(self) -> None:
        """Do not append a hashing-only selector to the JSON gate."""
        attempts = [
            completed(0, stdout="generated source"),
            completed(0, stdout="PASS"),
        ]
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            with patch(
                "codeagentgate.subprocess.run",
                side_effect=attempts,
            ) as run:
                run_trials(
                    generator_command=["generator"],
                    gate_command=["json-gate"],
                    kind="object",
                    model="test-model",
                    language="Python",
                    runtime="CPython",
                    prompt_variant="minimal",
                    prompt_profile="generic",
                    prompt="private task text",
                    max_attempts=1,
                    telemetry_path=directory / "telemetry.jsonl",
                    accepted_output=directory / "accepted.py",
                )

        self.assertEqual(
            run.call_args_list[1].args[0],
            ["json-gate"],
        )

    def test_ollama_url_gate_receives_no_hashing_kind_argument(self) -> None:
        """Do not append a hashing-only selector to the URL gate."""
        attempts = [
            completed(0, stdout="generated source"),
            completed(0, stdout="PASS"),
        ]
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            with patch(
                "codeagentgate.subprocess.run",
                side_effect=attempts,
            ) as run:
                run_trials(
                    generator_command=["generator"],
                    gate_command=["url-gate"],
                    kind="ollama-url",
                    model="test-model",
                    language="Python",
                    runtime="CPython",
                    prompt_variant="minimal",
                    prompt_profile="generic",
                    prompt="private task text",
                    max_attempts=1,
                    telemetry_path=directory / "telemetry.jsonl",
                    accepted_output=directory / "accepted.py",
                )

        self.assertEqual(
            run.call_args_list[1].args[0],
            ["url-gate"],
        )

    def test_records_direct_expression_category(self) -> None:
        """Preserve the expression family without generated text."""
        category = gate_failure_category(
            "FAIL: Return expression category: direct_sha256."
        )
        self.assertEqual(category, "expression:direct_sha256")

    def test_records_json_gate_categories(self) -> None:
        """Classify JSON helper failures without retaining output."""
        self.assertEqual(
            gate_failure_category(
                "FAIL: Guard must raise one ValueError."
            ),
            "guard_shape",
        )
        self.assertEqual(
            gate_failure_category(
                "FAIL: Valid dictionary behavior is incorrect."
            ),
            "behavior:valid_object",
        )

    def test_retries_until_gate_passes_and_discards_failure(self) -> None:
        """Stop after the first accepted response."""
        attempts = [
            completed(0, stdout="rejected secret one"),
            completed(1, stderr="FAIL: Snippet structure"),
            completed(0, stdout="accepted source"),
            completed(0, stdout="PASS: generated snippet"),
        ]
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            telemetry = directory / "telemetry.jsonl"
            accepted = directory / "accepted.py"
            with patch(
                "codeagentgate.subprocess.run",
                side_effect=attempts,
            ):
                result = run_trials(
                    generator_command=["generator"],
                    gate_command=["gate"],
                    kind="file",
                    model="test-model",
                    language="Python",
                    runtime="CPython",
                    prompt_variant="minimal",
                    prompt_profile="generic",
                    prompt="private task text",
                    max_attempts=3,
                    telemetry_path=telemetry,
                    accepted_output=accepted,
                )
            records = [
                json.loads(line)
                for line in telemetry.read_text(
                    encoding="utf-8",
                ).splitlines()
            ]
            accepted_text = accepted.read_text(encoding="utf-8")
            telemetry_text = telemetry.read_text(encoding="utf-8")

        self.assertEqual(result.attempt, 2)
        self.assertEqual(accepted_text, "accepted source")
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]["gate_result"], "failed")
        self.assertEqual(records[1]["gate_result"], "passed")
        self.assertNotIn("rejected secret one", telemetry_text)
        self.assertNotIn("accepted source", telemetry_text)
        self.assertNotIn("private task text", telemetry_text)

    def test_stops_after_configured_attempt_limit(self) -> None:
        """Return a controlled failure after all attempts are exhausted."""
        attempts = [
            completed(0, stdout="rejected source"),
            completed(1, stderr="FAIL: Snippet structure"),
        ] * 3
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            telemetry = directory / "telemetry.jsonl"
            accepted = directory / "accepted.py"
            accepted.write_text("stale accepted source", encoding="utf-8")
            with patch(
                "codeagentgate.subprocess.run",
                side_effect=attempts,
            ):
                with self.assertRaisesRegex(
                    GateRunError,
                    "after 3 attempts",
                ):
                    run_trials(
                        generator_command=["generator"],
                        gate_command=["gate"],
                        kind="file",
                        model="test-model",
                        language="Python",
                        runtime="CPython",
                        prompt_variant="minimal",
                        prompt_profile="generic",
                        prompt="private task text",
                        max_attempts=3,
                        telemetry_path=telemetry,
                        accepted_output=accepted,
                    )
            records = telemetry.read_text(
                encoding="utf-8",
            ).splitlines()
            self.assertFalse(accepted.exists())

        self.assertEqual(len(records), 3)

    def test_retries_gate_launch_and_records_timeout_failures(self) -> None:
        """Bound child execution and preserve safe failure telemetry."""
        attempts = [
            completed(0, stdout="generated source"),
            OSError("gate launch failed"),
            completed(0, stdout="generated source"),
            subprocess.TimeoutExpired(["gate"], 17),
            completed(0, stdout="accepted source"),
            completed(0, stdout="PASS"),
        ]
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            telemetry = directory / "telemetry.jsonl"
            accepted = directory / "accepted.py"
            with patch(
                "codeagentgate.subprocess.run",
                side_effect=attempts,
            ) as run:
                result = run_trials(
                    generator_command=["generator"],
                    gate_command=["gate"],
                    kind="file",
                    model="test-model",
                    language="Python",
                    runtime="CPython",
                    prompt_variant="minimal",
                    prompt_profile="generic",
                    prompt="private task text",
                    max_attempts=3,
                    timeout_seconds=17,
                    telemetry_path=telemetry,
                    accepted_output=accepted,
                )
            records = [
                json.loads(line)
                for line in telemetry.read_text(
                    encoding="utf-8",
                ).splitlines()
            ]

        self.assertEqual(result.attempt, 3)
        self.assertEqual(
            [record["failure_category"] for record in records],
            ["gate_launch", "gate_timeout", None],
        )
        self.assertEqual(records[2]["generator_result"], "passed")
        self.assertTrue(all(
            call.kwargs["timeout"] == 17
            for call in run.call_args_list
        ))

    def test_retries_generator_timeout_with_telemetry(self) -> None:
        """Continue after a bounded generator timeout."""
        attempts = [
            subprocess.TimeoutExpired(["generator"], 9),
            completed(0, stdout="accepted source"),
            completed(0, stdout="PASS"),
        ]
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            telemetry = directory / "telemetry.jsonl"
            with patch(
                "codeagentgate.subprocess.run",
                side_effect=attempts,
            ):
                result = run_trials(
                    generator_command=["generator"],
                    gate_command=["gate"],
                    kind="file",
                    model="test-model",
                    language="Python",
                    runtime="CPython",
                    prompt_variant="minimal",
                    prompt_profile="generic",
                    prompt="private task text",
                    max_attempts=2,
                    timeout_seconds=9,
                    telemetry_path=telemetry,
                    accepted_output=directory / "accepted.py",
                )
            records = [
                json.loads(line)
                for line in telemetry.read_text(
                    encoding="utf-8",
                ).splitlines()
            ]

        self.assertEqual(result.attempt, 2)
        self.assertEqual(
            records[0]["failure_category"],
            "generator_timeout",
        )
        self.assertEqual(records[0]["gate_result"], "skipped")

    def test_retries_generator_launch_failure_with_telemetry(self) -> None:
        """Continue after a generator launch failure."""
        attempts = [
            OSError("generator launch failed"),
            completed(0, stdout="accepted source"),
            completed(0, stdout="PASS"),
        ]
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            telemetry = directory / "telemetry.jsonl"
            with patch(
                "codeagentgate.subprocess.run",
                side_effect=attempts,
            ):
                result = run_trials(
                    generator_command=["generator"],
                    gate_command=["gate"],
                    kind="file",
                    model="test-model",
                    language="Python",
                    runtime="CPython",
                    prompt_variant="minimal",
                    prompt_profile="generic",
                    prompt="private task text",
                    max_attempts=2,
                    telemetry_path=telemetry,
                    accepted_output=directory / "accepted.py",
                )
            records = [
                json.loads(line)
                for line in telemetry.read_text(
                    encoding="utf-8",
                ).splitlines()
            ]

        self.assertEqual(result.attempt, 2)
        self.assertEqual(
            records[0]["failure_category"],
            "generator_launch",
        )
        self.assertEqual(records[0]["gate_result"], "skipped")

    def test_stale_output_unlink_failure_stops_before_generation(self) -> None:
        """Reject stale output that cannot be safely invalidated."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            accepted = directory / "accepted.py"
            accepted.write_text("stale accepted source", encoding="utf-8")
            with patch(
                "codeagentgate.Path.unlink",
                side_effect=OSError("unlink failed"),
            ), patch(
                "codeagentgate.subprocess.run",
            ) as run:
                with self.assertRaisesRegex(
                    GateRunError,
                    "could not remove stale accepted output",
                ):
                    run_trials(
                        generator_command=["generator"],
                        gate_command=["gate"],
                        kind="file",
                        model="test-model",
                        language="Python",
                        runtime="CPython",
                        prompt_variant="minimal",
                        prompt_profile="generic",
                        prompt="private task text",
                        max_attempts=1,
                        telemetry_path=directory / "telemetry.jsonl",
                        accepted_output=accepted,
                    )

        run.assert_not_called()

    def test_atomic_output_write_precedes_pass_telemetry(self) -> None:
        """Do not record PASS until accepted output is durable."""
        attempts = [
            completed(0, stdout="accepted source"),
            completed(0, stdout="PASS"),
        ]
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            telemetry = directory / "telemetry.jsonl"
            accepted = directory / "accepted.py"
            with patch(
                "codeagentgate.subprocess.run",
                side_effect=attempts,
            ), patch(
                "codeagentgate.atomic_write_text",
                side_effect=OSError("write failed"),
            ):
                with self.assertRaisesRegex(
                    GateRunError,
                    "could not publish accepted output",
                ):
                    run_trials(
                        generator_command=["generator"],
                        gate_command=["gate"],
                        kind="file",
                        model="test-model",
                        language="Python",
                        runtime="CPython",
                        prompt_variant="minimal",
                        prompt_profile="generic",
                        prompt="private task text",
                        max_attempts=1,
                        telemetry_path=telemetry,
                        accepted_output=accepted,
                    )
            records = [
                json.loads(line)
                for line in telemetry.read_text(
                    encoding="utf-8",
                ).splitlines()
            ]

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["gate_result"], "write_error")
        self.assertEqual(
            records[0]["failure_category"],
            "accepted_output_write",
        )
        self.assertFalse(accepted.exists())


if __name__ == "__main__":
    unittest.main()
