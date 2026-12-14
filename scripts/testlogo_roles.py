#!/usr/bin/env python3
"""Tests for the teacher and student role runners."""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import cast

SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from logo_roles import (  # noqa: E402
    Role,
    build_system_messages,
    load_role_config,
    load_prompts,
)


class LogoRolesTests(unittest.TestCase):
    """Exercise role manifests and prompt-profile separation."""

    def test_teacher_requires_full_tuned_prompt(self) -> None:
        """Load a teacher manifest with an explicit prompt artifact."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            prompt_path = directory / "teacher.txt"
            prompt_path.write_text(
                "Return valid UCBLogo source only.\n",
                encoding="utf-8",
            )
            prompts_path = directory / "prompts.jsonl"
            prompts_path.write_text(
                '{"prompt":"PRINT 4","expected_stdout":"4"}\n',
                encoding="utf-8",
            )
            manifest_path = directory / "teacher.json"
            manifest_path.write_text(
                json.dumps({
                    "schema_version": 1,
                    "role": "teacher",
                    "model": "local-teacher",
                    "prompt_profile": "full",
                    "system_prompt_file": prompt_path.name,
                    "prompts_file": prompts_path.name,
                    "ollama_url": "http://127.0.0.1:11434",
                    "output_root": "output",
                    "logo_binary": "ucblogo",
                    "temperature": 0.05,
                    "top_p": 0.9,
                    "num_ctx": 8192,
                    "num_predict": 128,
                }),
                encoding="utf-8",
            )

            config = load_role_config(manifest_path, Role.TEACHER)

        self.assertEqual(config.role, Role.TEACHER)
        self.assertEqual(config.prompt_profile, "full")
        self.assertEqual(
            config.system_prompt,
            "Return valid UCBLogo source only.\n",
        )

    def test_teacher_rejects_none_profile(self) -> None:
        """Prevent teacher and student policy from sharing a no-prompt role."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            (directory / "prompts.jsonl").write_text(
                '{"prompt":"PRINT 4"}\n',
                encoding="utf-8",
            )
            manifest_path = directory / "teacher.json"
            manifest_path.write_text(
                json.dumps({
                    "schema_version": 1,
                    "role": "teacher",
                    "model": "local-teacher",
                    "prompt_profile": "none",
                    "prompts_file": "prompts.jsonl",
                    "ollama_url": "http://127.0.0.1:11434",
                    "output_root": "output",
                    "logo_binary": "ucblogo",
                }),
                encoding="utf-8",
            )

            with self.assertRaisesRegex(
                ValueError,
                "full prompt profile",
            ):
                load_role_config(manifest_path, Role.TEACHER)

    def test_roles_reject_public_ollama_hosts(self) -> None:
        """Keep capture traffic on loopback or private self-hosted nodes."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            (directory / "prompts.jsonl").write_text(
                '{"prompt":"PRINT 4"}\n',
                encoding="utf-8",
            )
            manifest_path = directory / "student.json"
            manifest_path.write_text(
                json.dumps({
                    "schema_version": 1,
                    "role": "student",
                    "model": "local-student",
                    "prompt_profile": "none",
                    "prompts_file": "prompts.jsonl",
                    "ollama_url": "http://8.8.8.8:11434",
                    "output_root": "output",
                    "logo_binary": "ucblogo",
                }),
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "private"):
                load_role_config(manifest_path, Role.STUDENT)

    def test_roles_accept_private_ollama_host(self) -> None:
        """Allow the configured backup-laptop Ollama node."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            (directory / "prompts.jsonl").write_text(
                '{"prompt":"PRINT 4"}\n',
                encoding="utf-8",
            )
            manifest_path = directory / "student.json"
            manifest_path.write_text(
                json.dumps({
                    "schema_version": 1,
                    "role": "student",
                    "model": "local-student",
                    "prompt_profile": "none",
                    "prompts_file": "prompts.jsonl",
                    "ollama_url": "http://192.168.1.172:11434",
                    "output_root": "output",
                    "logo_binary": "ucblogo",
                }),
                encoding="utf-8",
            )

            config = load_role_config(manifest_path, Role.STUDENT)

        self.assertEqual(
            config.ollama_url,
            "http://192.168.1.172:11434",
        )

    def test_student_rejects_full_profile(self) -> None:
        """Keep the student evaluator free of the teacher crutch."""
        with tempfile.TemporaryDirectory() as directory_name:
            directory = Path(directory_name)
            (directory / "prompts.jsonl").write_text(
                '{"prompt":"PRINT 4"}\n',
                encoding="utf-8",
            )
            manifest_path = directory / "student.json"
            manifest_path.write_text(
                json.dumps({
                    "schema_version": 1,
                    "role": "student",
                    "model": "local-student",
                    "prompt_profile": "full",
                    "prompts_file": "prompts.jsonl",
                    "ollama_url": "http://127.0.0.1:11434",
                    "output_root": "output",
                    "logo_binary": "ucblogo",
                }),
                encoding="utf-8",
            )

            with self.assertRaisesRegex(
                ValueError,
                "none or minimal prompt profile",
            ):
                load_role_config(manifest_path, Role.STUDENT)

    def test_none_and_minimal_messages_are_distinct(self) -> None:
        """Omit the system message for none and keep minimal protocol-only."""
        self.assertEqual(build_system_messages("none", None), [])
        minimal = build_system_messages("minimal", None)
        self.assertEqual(len(minimal), 1)
        self.assertIn(
            "Return UCBLogo source only",
            cast(str, minimal[0]["content"]),
        )

    def test_prompt_loader_preserves_phase1_provenance(self) -> None:
        """Carry project-authored Phase 1 provenance into trajectories."""
        with tempfile.TemporaryDirectory() as directory_name:
            prompts_path = Path(directory_name) / "phase1.jsonl"
            prompts_path.write_text(
                json.dumps({
                    "prompt": "PRINT 17",
                    "prompt_id": "phase1-arith-001",
                    "split": "seed",
                    "provenance": "project-authored-phase1-v1",
                }) + "\n",
                encoding="utf-8",
            )

            prompts = load_prompts(prompts_path)

        self.assertEqual(len(prompts), 1)
        self.assertEqual(
            prompts[0].provenance,
            "project-authored-phase1-v1",
        )

    def test_repository_role_manifests_are_resolvable(self) -> None:
        """Keep checked-in teacher and student entry manifests valid."""
        repository_root = Path(__file__).resolve().parent.parent
        teacher = load_role_config(
            repository_root / "config" / "teacher-smoke.json",
            Role.TEACHER,
        )
        student = load_role_config(
            repository_root / "config" / "student-smoke.json",
            Role.STUDENT,
        )
        student_minimal = load_role_config(
            repository_root
            / "config"
            / "student-calibration-minimal.json",
            Role.STUDENT,
        )
        backup_none = load_role_config(
            repository_root
            / "config"
            / "student-calibration-backup-none.json",
            Role.STUDENT,
        )
        backup_minimal = load_role_config(
            repository_root
            / "config"
            / "student-calibration-backup-minimal.json",
            Role.STUDENT,
        )
        teacher_phase1 = load_role_config(
            repository_root
            / "config"
            / "teacher-phase1.json",
            Role.TEACHER,
        )

        self.assertEqual(teacher.prompt_profile, "full")
        self.assertEqual(teacher_phase1.prompt_profile, "full")
        self.assertEqual(teacher_phase1.num_predict, 512)
        self.assertEqual(student.prompt_profile, "none")
        self.assertEqual(
            student.ollama_url,
            "http://127.0.0.1:11434",
        )
        self.assertEqual(student_minimal.prompt_profile, "minimal")
        self.assertIsNone(student_minimal.system_prompt)
        self.assertIsNone(student.system_prompt)
        self.assertEqual(backup_none.prompt_profile, "none")
        self.assertEqual(
            backup_none.ollama_url,
            "http://192.168.1.172:11434",
        )
        self.assertIsNone(backup_none.system_prompt)
        self.assertEqual(backup_minimal.prompt_profile, "minimal")
        self.assertEqual(
            backup_minimal.ollama_url,
            "http://192.168.1.172:11434",
        )
        self.assertIsNone(backup_minimal.system_prompt)

    def test_phase0_calibration_suite_is_frozen_and_executable(self) -> None:
        """Require 40 unique prompts, exact splits, and stdout oracles."""
        repository_root = Path(__file__).resolve().parent.parent
        suite_path = (
            repository_root
            / "config"
            / "phase0-calibration-prompts.jsonl"
        )
        prompts = load_prompts(suite_path)

        self.assertEqual(len(prompts), 40)
        self.assertEqual(
            len({prompt.prompt_id for prompt in prompts}),
            40,
        )
        self.assertTrue(
            all(prompt.expected_stdout is not None for prompt in prompts)
        )
        split_counts: dict[str, int] = {}
        for prompt in prompts:
            if prompt.split is not None:
                split_counts[prompt.split] = (
                    split_counts.get(prompt.split, 0) + 1
                )
        self.assertEqual(
            split_counts,
            {
                "seed": 16,
                "validation": 12,
                "held-out": 12,
            },
        )

        manifest_path = (
            repository_root
            / "config"
            / "phase0-calibration-manifest.json"
        )
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["suite_id"], "phase0-calibration-v1")
        self.assertEqual(manifest["prompt_count"], 40)
        self.assertEqual(manifest["split_counts"], split_counts)
        suite_sha256 = hashlib.sha256(suite_path.read_bytes()).hexdigest()
        self.assertEqual(manifest["suite_sha256"], suite_sha256)
        self.assertTrue(
            all(prompt.suite_id == "phase0-calibration-v1"
                for prompt in prompts)
        )

    def test_phase1_inventory_is_frozen_and_unique(self) -> None:
        """Require 200 unique Phase 1 prompts with executable oracles."""
        repository_root = Path(__file__).resolve().parent.parent
        suite_path = (
            repository_root
            / "config"
            / "phase1-corpus-inventory-v1.jsonl"
        )
        prompts = load_prompts(suite_path)

        self.assertEqual(len(prompts), 200)
        self.assertEqual(
            len({prompt.prompt_id for prompt in prompts}),
            200,
        )
        self.assertEqual(
            len({prompt.prompt.lower() for prompt in prompts}),
            200,
        )
        self.assertTrue(
            all(prompt.expected_stdout is not None for prompt in prompts)
        )
        self.assertTrue(
            all(prompt.split in {"seed", "validation"}
                for prompt in prompts)
        )
        self.assertTrue(
            all(prompt.suite_id == "phase1-corpus-inventory-v1"
                for prompt in prompts)
        )
        self.assertTrue(
            all(prompt.provenance == "project-authored-phase1-v1"
                for prompt in prompts)
        )

        manifest_path = (
            repository_root
            / "config"
            / "phase1-corpus-inventory-manifest.json"
        )
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        split_counts: dict[str, int] = {}
        for prompt in prompts:
            if prompt.split is not None:
                split_counts[prompt.split] = (
                    split_counts.get(prompt.split, 0) + 1
                )
        self.assertEqual(manifest["suite_id"], "phase1-corpus-inventory-v1")
        self.assertEqual(manifest["prompt_count"], 200)
        self.assertEqual(manifest["split_counts"], split_counts)
        suite_sha256 = hashlib.sha256(suite_path.read_bytes()).hexdigest()
        self.assertEqual(manifest["suite_sha256"], suite_sha256)

    def test_phase0_baseline_comparison_is_frozen(self) -> None:
        """Pin the teacher, none, and minimal calibration counts."""
        repository_root = Path(__file__).resolve().parent.parent
        comparison_path = (
            repository_root
            / "config"
            / "phase0-baseline-comparison.json"
        )
        comparison = json.loads(
            comparison_path.read_text(encoding="utf-8"),
        )

        teacher = comparison["teacher"]
        student_none = comparison["student_none"]
        student_minimal = comparison["student_minimal"]
        delta = comparison["delta_minimal_minus_none"]
        self.assertEqual(teacher["matched"], 40)
        self.assertEqual(student_none["matched"], 6)
        self.assertEqual(student_minimal["matched"], 8)
        self.assertEqual(delta["matched"], 2)
        self.assertEqual(delta["held_out_matched"], 3)


if __name__ == "__main__":
    unittest.main()
