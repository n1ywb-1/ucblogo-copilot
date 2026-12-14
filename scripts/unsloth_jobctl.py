#!/usr/bin/env python3
"""Hardened Hugging Face Jobs submission and monitoring."""

from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence, TypeAlias


JsonObject: TypeAlias = dict[str, object]


@dataclass(frozen=True)
class JobPackage:
    """One frozen, QA-gated Hugging Face Job package."""

    repository_root: Path
    script_path: Path
    jobctl_path: Path
    manifest_path: Path
    script_sha256: str
    manifest_sha256: str
    manifest: JsonObject


def as_object(value: object, label: str) -> JsonObject:
    """Return a JSON object or raise a package-validation error."""
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be a JSON object.")
    return {str(key): item for key, item in value.items()}


def sha256_file(path: Path) -> str:
    """Return the SHA-256 fingerprint of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_timestamp(value: object, label: str) -> None:
    """Require one timezone-qualified ISO-8601 timestamp."""
    if not isinstance(value, str) or not value:
        raise ValueError(f"{label} must be a timestamp.")
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(
            f"{label} must be ISO-8601."
        ) from exc


def validate_public_commit_revisions(
    public_script_commit: object,
    public_manifest_commit: object,
    public_jobctl_commit: object,
    live_main_commit: object,
) -> None:
    """Bind public file commits to the live public main revision."""
    commits = {
        "public_script_commit": public_script_commit,
        "public_manifest_commit": public_manifest_commit,
        "public_jobctl_commit": public_jobctl_commit,
    }
    for field, commit in commits.items():
        if (
            not isinstance(commit, str)
            or re.fullmatch(r"[0-9a-f]{40}", commit) is None
        ):
            raise ValueError(
                f"QA PASS {field} must be a 40-character SHA."
            )
    if (
        not isinstance(live_main_commit, str)
        or re.fullmatch(r"[0-9a-f]{40}", live_main_commit) is None
    ):
        raise ValueError(
            "Live public manifest commit must be a 40-character SHA."
        )
    if public_manifest_commit != live_main_commit:
        raise ValueError(
            "Public manifest commit does not match live public main."
        )


def repository_root_for(path: Path) -> Path:
    """Resolve the Git worktree containing a package path."""
    result = subprocess.run(
        [
            "git",
            "-C",
            str(path.parent),
            "rev-parse",
            "--show-toplevel",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise ValueError("Package path is not inside a Git worktree.")
    return Path(result.stdout.strip()).resolve()


def load_package(
    script_path: Path,
    manifest_path: Path,
) -> JobPackage:
    """Load and fingerprint one smoke Job package."""
    script_path = script_path.expanduser().resolve()
    manifest_path = manifest_path.expanduser().resolve()
    jobctl_path = Path(__file__).resolve()
    repository_root = repository_root_for(jobctl_path)
    manifest = as_object(
        json.loads(manifest_path.read_text(encoding="utf-8")),
        "Job manifest",
    )
    return JobPackage(
        repository_root=repository_root,
        script_path=script_path,
        jobctl_path=jobctl_path,
        manifest_path=manifest_path,
        script_sha256=sha256_file(script_path),
        manifest_sha256=sha256_file(manifest_path),
        manifest=manifest,
    )


def validate_package(package: JobPackage) -> None:
    """Verify package invariants before a dry run or submit."""
    required = {
        "run_type",
        "provider",
        "script_sha256",
        "jobctl_sha256",
        "hardware_flavor",
        "timeout",
        "base_model",
        "dataset",
        "dataset_sha256",
        "output_repo",
        "num_epochs",
        "batch_size",
        "gradient_accumulation",
        "learning_rate",
        "max_seq_length",
        "lora_r",
        "lora_alpha",
        "lora_dropout",
        "seed",
        "dataset_sha256",
        "base_model",
        "base_model_revision",
        "output_repo",
        "trl_version",
        "transformers_version",
        "torch_version",
        "torchvision_version",
        "torchaudio_version",
        "torchao_version",
        "unsloth_version",
        "unsloth_zoo_version",
        "datasets_version",
        "tensorboard_version",
        "huggingface_hub_version",
        "triton_version",
        "torchcodec_version",
        "python_version",
        "held_out_excluded",
        "qLoRA",
        "precision",
    }
    missing = sorted(required - set(package.manifest))
    if missing:
        raise ValueError(
            "Job manifest missing fields: " + ", ".join(missing)
        )
    if package.manifest["run_type"] != "smoke-only":
        raise ValueError("Only smoke-only Jobs are permitted.")
    if package.manifest["provider"] != "hugging-face-jobs":
        raise ValueError("Provider must be hugging-face-jobs.")
    if package.manifest["script_sha256"] != package.script_sha256:
        raise ValueError("Manifest script SHA does not match the script.")
    if (
        package.manifest["jobctl_sha256"]
        != sha256_file(package.jobctl_path)
    ):
        raise ValueError("Manifest jobctl SHA does not match the controller.")
    if package.manifest["hardware_flavor"] != "a10g-small":
        raise ValueError("Smoke hardware must be a10g-small.")
    if package.manifest["timeout"] != "1h":
        raise ValueError("Smoke timeout must be 1h.")
    if package.manifest["held_out_excluded"] is not True:
        raise ValueError("Held-out records must be excluded.")
    if package.manifest["qLoRA"] is not False:
        raise ValueError("This package permits bf16 LoRA only.")
    if package.manifest["precision"] != "bf16":
        raise ValueError("Precision must be bf16.")
    if package.manifest["num_epochs"] != 1:
        raise ValueError("Smoke run must use exactly one epoch.")
    if package.manifest["lora_r"] != 16:
        raise ValueError("LoRA rank must be 16.")
    if package.manifest["lora_alpha"] != 16:
        raise ValueError("LoRA alpha must be 16.")
    if package.manifest["lora_dropout"] != 0:
        raise ValueError("LoRA dropout must be 0.")
    if package.manifest["max_seq_length"] != 2048:
        raise ValueError("Max sequence length must be 2048.")
    if package.manifest["batch_size"] != 1:
        raise ValueError("Per-device batch size must be 1.")
    if package.manifest["gradient_accumulation"] != 4:
        raise ValueError("Gradient accumulation must be 4.")
    if package.manifest["learning_rate"] != 0.0002:
        raise ValueError("Learning rate must be 0.0002.")
    if package.manifest["seed"] != 3407:
        raise ValueError("Seed must be 3407.")
    if package.manifest["base_model"] != "unsloth/Qwen3.5-4B":
        raise ValueError("Base model must be unsloth/Qwen3.5-4B.")
    if package.manifest["base_model_revision"] != (
        "3764fa359b9082ea5a1e4a5e3ac3aaf6e9671636"
    ):
        raise ValueError("Base model revision is not the frozen revision.")
    if (
        package.manifest["output_repo"]
        != "n1ywb-1/ucblogo-4b-phase0-smoke-v1-adapter"
    ):
        raise ValueError("Output repo namespace or name is incorrect.")
    if package.manifest["dataset"] != (
        "n1ywb-1/ucblogo-4b-phase0-smoke-v1"
    ):
        raise ValueError("Dataset repo is incorrect.")
    dataset_sha256 = str(package.manifest["dataset_sha256"])
    if (
        dataset_sha256
        != "e325247d900b741dbbbd2bbf65434640abc72cfce8a7c810d1666ac40b92f03f"
        or re.fullmatch(r"[0-9a-f]{64}", dataset_sha256) is None
    ):
        raise ValueError("Dataset SHA-256 is not the frozen smoke SHA.")
    if package.manifest["trl_version"] != "0.22.2":
        raise ValueError("Pinned TRL version must be 0.22.2.")
    if package.manifest["transformers_version"] != "5.2.0":
        raise ValueError("Pinned Transformers version must be 5.2.0.")
    if package.manifest["torch_version"] != "2.11.0":
        raise ValueError("Pinned torch version must be 2.11.0.")
    if package.manifest["torchvision_version"] != "0.26.0":
        raise ValueError("Pinned torchvision version must be 0.26.0.")
    if package.manifest["torchaudio_version"] != "2.11.0":
        raise ValueError("Pinned torchaudio version must be 2.11.0.")
    if package.manifest["torchao_version"] != "0.18.0":
        raise ValueError("Pinned torchao version must be 0.18.0.")
    if package.manifest["unsloth_version"] != "2026.12.8":
        raise ValueError("Pinned Unsloth version must be 2026.12.8.")
    if package.manifest["unsloth_zoo_version"] != "2026.12.6":
        raise ValueError("Pinned Unsloth Zoo version must be 2026.12.6.")
    if package.manifest["datasets_version"] != "4.6.0":
        raise ValueError("Pinned datasets version must be 4.6.0.")
    if package.manifest["tensorboard_version"] != "2.22.0":
        raise ValueError("Pinned tensorboard version must be 2.22.0.")
    if package.manifest["huggingface_hub_version"] != "1.33.0":
        raise ValueError("Pinned Hugging Face Hub version must be 1.33.0.")
    if package.manifest["triton_version"] != "3.6.0":
        raise ValueError("Pinned Triton version must be 3.6.0.")
    if package.manifest["torchcodec_version"] != "0.7.0":
        raise ValueError("Pinned TorchCodec version must be 0.7.0.")
    if package.manifest["python_version"] != "3.12":
        raise ValueError("Pinned Python version must be 3.12.")

    script = package.script_path.read_text(encoding="utf-8")
    if "tokenizer=tokenizer" in script:
        raise ValueError(
            "Unsupported TRL constructor field: tokenizer=tokenizer"
        )
    if "processing_class=text_processing_class" not in script:
        raise ValueError(
            "Smoke script must use its text-only processing class."
        )
    if "select_text_processing_class(tokenizer)" not in script:
        raise ValueError(
            "Smoke script must unwrap multimodal processors for text SFT."
        )
    dependency_pins = (
        '"torch==2.11.0"',
        '"torchvision==0.26.0"',
        '"torchaudio==2.11.0"',
        '"transformers==5.2.0"',
        '"trl==0.22.2"',
        '"unsloth==2026.12.8"',
        '"unsloth_zoo==2026.12.6"',
        '"datasets==4.6.0"',
        '"huggingface_hub==1.33.0"',
        '"tensorboard==2.22.0"',
        '"torchao==0.18.0"',
        '"triton==3.6.0"',
    )
    missing_pins = [
        dependency
        for dependency in dependency_pins
        if dependency not in script
    ]
    if missing_pins:
        raise ValueError(
            "Script dependency pins missing: "
            + ", ".join(missing_pins)
        )


def build_submit_command(package: JobPackage) -> list[str]:
    """Build the exact approved Hugging Face Job command."""
    manifest = package.manifest
    return [
        ".venv/bin/hf",
        "jobs",
        "uv",
        "run",
        "--detach",
        "--flavor",
        str(manifest["hardware_flavor"]),
        "--timeout",
        str(manifest["timeout"]),
        "--secrets",
        "HF_TOKEN",
        "--name",
        "ucblogo-qwen35-4b-smoke-retry4",
        str(package.script_path),
        "--dataset",
        str(manifest["dataset"]),
        "--base-model",
        str(manifest["base_model"]),
        "--base-model-revision",
        str(manifest["base_model_revision"]),
        "--output-repo",
        str(manifest["output_repo"]),
        "--num-epochs",
        str(manifest["num_epochs"]),
        "--dataset-sha256",
        str(manifest["dataset_sha256"]),
        "--max-seq-length",
        str(manifest["max_seq_length"]),
        "--batch-size",
        str(manifest["batch_size"]),
        "--gradient-accumulation",
        str(manifest["gradient_accumulation"]),
        "--learning-rate",
        str(manifest["learning_rate"]),
        "--lora-r",
        str(manifest["lora_r"]),
        "--lora-alpha",
        str(manifest["lora_alpha"]),
        "--seed",
        str(manifest["seed"]),
    ]


def build_dry_run_command(package: JobPackage) -> list[str]:
    """Build the exact no-submit HF Jobs dry-run command."""
    command = build_submit_command(package)
    submit_index = command.index("--detach")
    command.pop(submit_index)
    command.insert(submit_index, "--dry-run")
    return command


def sha256_git_blob(
    repository_root: Path,
    commit: str,
    path: Path,
) -> str:
    """Return the SHA-256 of one file blob at a Git commit."""
    try:
        relative_path = path.relative_to(repository_root).as_posix()
    except ValueError as exc:
        raise ValueError(
            f"Package path is outside the Git worktree: {path}"
        ) from exc
    result = subprocess.run(
        [
            "git",
            "-C",
            str(repository_root),
            "show",
            f"{commit}:{relative_path}",
        ],
        check=False,
        capture_output=True,
    )
    if result.returncode != 0:
        raise ValueError(
            f"Package commit does not contain {relative_path}."
        )
    return hashlib.sha256(result.stdout).hexdigest()


def validate_package_commit(
    package: JobPackage,
    package_commit: object,
) -> None:
    """Verify the current package bytes are frozen at an ancestor commit."""
    if not isinstance(package_commit, str) or re.fullmatch(
        r"[0-9a-f]{40}",
        package_commit,
    ) is None:
        raise ValueError(
            "Evidence package_commit must be a 40-character SHA."
        )
    ancestor = subprocess.run(
        [
            "git",
            "-C",
            str(package.repository_root),
            "merge-base",
            "--is-ancestor",
            package_commit,
            "HEAD",
        ],
        check=False,
        capture_output=True,
    )
    if ancestor.returncode == 1:
        raise ValueError(
            "Evidence package_commit is not an ancestor of current HEAD."
        )
    if ancestor.returncode != 0:
        raise ValueError("Could not verify evidence package_commit ancestry.")
    expected_paths = (
        (package.script_path, package.script_sha256, "script"),
        (
            package.jobctl_path,
            sha256_file(package.jobctl_path),
            "Job controller",
        ),
        (package.manifest_path, package.manifest_sha256, "manifest"),
    )
    for path, current_sha256, label in expected_paths:
        committed_sha256 = sha256_git_blob(
            package.repository_root,
            package_commit,
            path,
        )
        if committed_sha256 != current_sha256:
            raise ValueError(
                f"Current {label} does not match evidence package_commit."
            )


def load_qa_pass(
    path: Path,
    package: JobPackage,
) -> JsonObject:
    """Read one independent QA PASS record."""
    payload = as_object(
        json.loads(path.read_text(encoding="utf-8")),
        "QA PASS",
    )
    if payload.get("result") != "PASS":
        raise ValueError("QA PASS record does not contain result=PASS.")
    required_fields = (
        "script_sha256",
        "jobctl_sha256",
        "manifest_sha256",
        "dataset",
        "dataset_sha256",
        "base_model",
        "base_model_revision",
        "output_repo",
        "hardware_flavor",
        "timeout",
        "dry_run_passed",
        "independent_qa",
        "andon_clear",
        "package_commit",
        "package_worktree_clean",
        "public_script_commit",
        "public_manifest_commit",
        "public_jobctl_commit",
        "qa_verifier",
        "qa_timestamp",
        "andon_issue",
    )
    missing = [field for field in required_fields if field not in payload]
    if missing:
        raise ValueError(
            "QA PASS missing fields: " + ", ".join(missing)
        )
    exact_fields = {
        "script_sha256": package.script_sha256,
        "jobctl_sha256": sha256_file(package.jobctl_path),
        "manifest_sha256": package.manifest_sha256,
        "dataset": str(package.manifest["dataset"]),
        "dataset_sha256": str(package.manifest["dataset_sha256"]),
        "base_model": str(package.manifest["base_model"]),
        "base_model_revision": str(
            package.manifest["base_model_revision"]
        ),
        "output_repo": str(package.manifest["output_repo"]),
        "hardware_flavor": str(package.manifest["hardware_flavor"]),
        "timeout": str(package.manifest["timeout"]),
    }
    mismatches = [
        field
        for field, expected in exact_fields.items()
        if payload.get(field) != expected
    ]
    if mismatches:
        raise ValueError(
            "QA PASS does not bind to package fields: "
            + ", ".join(mismatches)
        )
    for field in (
        "public_script_commit",
        "public_manifest_commit",
        "public_jobctl_commit",
    ):
        commit = payload.get(field)
        if (
            not isinstance(commit, str)
            or re.fullmatch(r"[0-9a-f]{40}", commit) is None
        ):
            raise ValueError(
                f"QA PASS {field} must be a 40-character SHA."
            )
    for field in ("dry_run_passed", "independent_qa", "andon_clear"):
        if payload.get(field) is not True:
            raise ValueError(
                f"QA PASS gate field {field} must be true."
            )
    if payload.get("qa_verifier") != "Development QA":
        raise ValueError(
            "QA PASS qa_verifier must identify Development QA."
        )
    validate_timestamp(payload.get("qa_timestamp"), "QA PASS qa_timestamp")
    if payload.get("andon_issue") != (
        "https://github.com/n1ywb-1/"
        "ucblogo-copilot/issues/78"
    ):
        raise ValueError(
            "QA PASS andon_issue must bind to NCR #78."
        )
    if payload.get("package_worktree_clean") is not True:
        raise ValueError(
            "QA PASS package_worktree_clean must be true."
        )
    validate_package_commit(package, payload.get("package_commit"))
    return payload


def load_human_approval(
    path: Path,
    package: JobPackage,
    qa_pass_sha256: str | None = None,
) -> JsonObject:
    """Read a human approval tied to one exact package."""
    payload = as_object(
        json.loads(path.read_text(encoding="utf-8")),
        "Human approval",
    )
    if payload.get("approved") is not True:
        raise ValueError("Human approval record is not approved.")
    if payload.get("script_sha256") != package.script_sha256:
        raise ValueError("Human approval is bound to a different script.")
    if payload.get("manifest_sha256") != package.manifest_sha256:
        raise ValueError("Human approval is bound to a different manifest.")
    jobctl_sha256 = sha256_file(package.jobctl_path)
    if payload.get("jobctl_sha256") != jobctl_sha256:
        raise ValueError("Human approval is bound to a different jobctl.")
    required_fields = (
        "public_script_commit",
        "public_manifest_commit",
        "public_jobctl_commit",
        "qa_pass_sha256",
        "dry_run_passed",
        "independent_qa",
        "andon_clear",
        "package_worktree_clean",
        "package_commit",
        "approved_by",
        "approval_timestamp",
        "max_timeout",
        "max_charge_usd",
        "andon_issue",
        "live_issue_closed",
    )
    missing = [
        field
        for field in required_fields
        if field not in payload
    ]
    if missing:
        raise ValueError(
            "Human approval missing fields: " + ", ".join(missing)
        )
    if qa_pass_sha256 is not None:
        if payload.get("qa_pass_sha256") != qa_pass_sha256:
            raise ValueError(
                "Human approval does not bind to the QA PASS file."
            )
    for field in (
        "public_script_commit",
        "public_manifest_commit",
        "public_jobctl_commit",
    ):
        if not isinstance(payload.get(field), str):
            raise ValueError(
                f"Human approval missing {field}."
            )
        if re.fullmatch(
            r"[0-9a-f]{40}",
            str(payload.get(field)),
        ) is None:
            raise ValueError(
                f"Human approval {field} must be a 40-character SHA."
            )
    for field in ("public_script_commit", "public_manifest_commit"):
        if not isinstance(payload.get(field), str):
            raise ValueError(
                f"Human approval missing {field}."
            )
    exact_fields = {
        "dataset": str(package.manifest["dataset"]),
        "dataset_sha256": str(package.manifest["dataset_sha256"]),
        "base_model": str(package.manifest["base_model"]),
        "base_model_revision": str(
            package.manifest["base_model_revision"]
        ),
        "output_repo": str(package.manifest["output_repo"]),
        "hardware_flavor": str(package.manifest["hardware_flavor"]),
        "timeout": str(package.manifest["timeout"]),
    }
    mismatches = [
        field
        for field, expected in exact_fields.items()
        if payload.get(field) != expected
    ]
    if mismatches:
        raise ValueError(
            "Human approval does not bind to package fields: "
            + ", ".join(mismatches)
        )
    for field in ("dry_run_passed", "independent_qa", "andon_clear"):
        if payload.get(field) is not True:
            raise ValueError(
                f"Human approval gate field {field} must be true."
            )
    approved_by = payload.get("approved_by")
    if not isinstance(approved_by, str) or not approved_by.strip():
        raise ValueError(
            "Human approval approved_by must be identified."
        )
    validate_timestamp(
        payload.get("approval_timestamp"),
        "Human approval approval_timestamp",
    )
    if payload.get("max_timeout") != "1h":
        raise ValueError(
            "Human approval max_timeout must be 1h."
        )
    if payload.get("max_charge_usd") != 1.0:
        raise ValueError(
            "Human approval max_charge_usd must be 1.0."
        )
    if payload.get("andon_issue") != (
        "https://github.com/n1ywb-1/"
        "ucblogo-copilot/issues/78"
    ):
        raise ValueError(
            "Human approval andon_issue must bind to NCR #78."
        )
    if payload.get("live_issue_closed") is not True:
        raise ValueError(
            "Human approval live_issue_closed must be true."
        )
    if payload.get("package_worktree_clean") is not True:
        raise ValueError(
            "Human approval package_worktree_clean must be true."
        )
    validate_package_commit(package, payload.get("package_commit"))
    return payload


def run_command(command: Sequence[str]) -> subprocess.CompletedProcess[str]:
    """Run one HF CLI command and preserve its result."""
    return subprocess.run(
        list(command),
        check=False,
        capture_output=True,
        text=True,
    )


def validate_worktree_package(package: JobPackage) -> None:
    """Require the submitted package paths to be committed and clean."""
    paths = [
        package.script_path,
        package.manifest_path,
        package.jobctl_path,
    ]
    try:
        relative_paths = [
            path.relative_to(package.repository_root).as_posix()
            for path in paths
        ]
    except ValueError as exc:
        raise ValueError(
            "Package path is outside the Git worktree."
        ) from exc
    status = run_command(
        [
            "git",
            "-C",
            str(package.repository_root),
            "status",
            "--porcelain",
            "--",
            *relative_paths,
        ],
    )
    if status.returncode != 0:
        raise ValueError("Could not verify package worktree status.")
    if status.stdout.strip():
        raise ValueError(
            "Submit blocked: package files are dirty or untracked."
        )
    for path in relative_paths:
        diff = run_command(
            [
                "git",
                "-C",
                str(package.repository_root),
                "diff",
                "--quiet",
                "HEAD",
                "--",
                path,
            ],
        )
        if diff.returncode != 0:
            raise ValueError(
                f"Submit blocked: package file differs from HEAD: {path}"
            )


def verify_no_retry4_or_active_job() -> None:
    """Block submit if retry4 or another active smoke Job exists."""
    result = run_command(
        [".venv/bin/hf", "jobs", "ls", "-a", "--format", "json"],
    )
    if result.returncode != 0:
        raise ValueError("Could not verify current Hugging Face Jobs.")
    try:
        jobs = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError("Could not parse Hugging Face Jobs JSON.") from exc
    if not isinstance(jobs, list):
        raise ValueError("Unexpected Hugging Face Jobs JSON.")
    for job in jobs:
        if not isinstance(job, dict):
            continue
        status = job.get("status")
        if status in {"RUNNING", "SCHEDULING"}:
            raise ValueError(
                "Another Hugging Face Job is running or scheduling."
            )


def get_live_dataset_main_commit() -> str:
    """Return the live public dataset main commit SHA."""
    result = run_command([
        "curl",
        "-fsS",
        "https://huggingface.co/api/datasets/"
        "n1ywb-1/ucblogo-4b-phase0-smoke-v1/revision/main",
    ])
    if result.returncode != 0:
        raise ValueError(
            "Could not verify live public dataset main revision."
        )
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError(
            "Could not parse live public dataset main revision."
        ) from exc
    if not isinstance(payload, dict):
        raise ValueError(
            "Unexpected live public dataset main revision."
        )
    commit = payload.get("sha")
    if (
        not isinstance(commit, str)
        or re.fullmatch(r"[0-9a-f]{40}", commit) is None
    ):
        raise ValueError(
            "Live public dataset main SHA is malformed."
        )
    return commit


def verify_ncr_closed() -> None:
    """Require the canonical Phase 0 NCR to be closed."""
    result = run_command([
        "gh",
        "issue",
        "view",
        "78",
        "--repo",
        "n1ywb-1/ucblogo-copilot",
        "--json",
        "state",
    ])
    if result.returncode != 0:
        raise ValueError("Could not verify NCR #78 state.")
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError("Could not parse NCR #78 state.") from exc
    if not isinstance(payload, dict) or payload.get("state") != "CLOSED":
        raise ValueError("NCR #78 must be closed before submit.")


def verify_public_package(
    package: JobPackage,
    qa_pass: JsonObject,
) -> None:
    """Verify public script and manifest bytes against the package."""
    public_script_commit = qa_pass.get("public_script_commit")
    public_manifest_commit = qa_pass.get("public_manifest_commit")
    public_jobctl_commit = qa_pass.get("public_jobctl_commit")
    live_main_commit = get_live_dataset_main_commit()
    validate_public_commit_revisions(
        public_script_commit,
        public_manifest_commit,
        public_jobctl_commit,
        live_main_commit,
    )
    if not isinstance(public_script_commit, str):
        raise ValueError("QA PASS public_script_commit is missing.")
    if not isinstance(public_manifest_commit, str):
        raise ValueError("QA PASS public_manifest_commit is missing.")
    if not isinstance(public_jobctl_commit, str):
        raise ValueError("QA PASS public_jobctl_commit is missing.")
    with tempfile.TemporaryDirectory() as directory_name:
        directory = Path(directory_name)
        main_directory = directory / "main"
        main_directory.mkdir()
        script_result = run_command([
            ".venv/bin/hf",
            "download",
            "n1ywb-1/ucblogo-4b-phase0-smoke-v1",
            "unsloth_phase0_smoke.py",
            "--repo-type",
            "dataset",
            "--revision",
            public_script_commit,
            "--local-dir",
            str(directory),
        ])
        if script_result.returncode != 0:
            raise ValueError("Could not verify public smoke script.")
        public_script = directory / "unsloth_phase0_smoke.py"
        if sha256_file(public_script) != package.script_sha256:
            raise ValueError("Public script does not match package SHA.")
        main_script_result = run_command([
            ".venv/bin/hf",
            "download",
            "n1ywb-1/ucblogo-4b-phase0-smoke-v1",
            "unsloth_phase0_smoke.py",
            "--repo-type",
            "dataset",
            "--revision",
            live_main_commit,
            "--local-dir",
            str(main_directory),
        ])
        if main_script_result.returncode != 0:
            raise ValueError("Could not verify public smoke script on main.")
        main_script = main_directory / "unsloth_phase0_smoke.py"
        if sha256_file(main_script) != package.script_sha256:
            raise ValueError("Public main script does not match package SHA.")

        manifest_result = run_command([
            ".venv/bin/hf",
            "download",
            "n1ywb-1/ucblogo-4b-phase0-smoke-v1",
            "phase0-unsloth-smoke-job.json",
            "--repo-type",
            "dataset",
            "--revision",
            public_manifest_commit,
            "--local-dir",
            str(directory),
        ])
        if manifest_result.returncode != 0:
            raise ValueError("Could not verify public smoke manifest.")
        public_manifest = directory / "phase0-unsloth-smoke-job.json"
        if sha256_file(public_manifest) != package.manifest_sha256:
            raise ValueError("Public manifest does not match package SHA.")
        main_manifest_result = run_command([
            ".venv/bin/hf",
            "download",
            "n1ywb-1/ucblogo-4b-phase0-smoke-v1",
            "phase0-unsloth-smoke-job.json",
            "--repo-type",
            "dataset",
            "--revision",
            live_main_commit,
            "--local-dir",
            str(main_directory),
        ])
        if main_manifest_result.returncode != 0:
            raise ValueError("Could not verify public manifest on main.")
        main_manifest = main_directory / "phase0-unsloth-smoke-job.json"
        if sha256_file(main_manifest) != package.manifest_sha256:
            raise ValueError("Public main manifest does not match package SHA.")

        jobctl_result = run_command([
            ".venv/bin/hf",
            "download",
            "n1ywb-1/ucblogo-4b-phase0-smoke-v1",
            "unsloth_jobctl.py",
            "--repo-type",
            "dataset",
            "--revision",
            public_jobctl_commit,
            "--local-dir",
            str(directory),
        ])
        if jobctl_result.returncode != 0:
            raise ValueError("Could not verify public Job controller.")
        public_jobctl = directory / "unsloth_jobctl.py"
        if sha256_file(public_jobctl) != sha256_file(
            package.jobctl_path
        ):
            raise ValueError(
                "Public Job controller does not match package SHA."
            )
        main_jobctl_result = run_command([
            ".venv/bin/hf",
            "download",
            "n1ywb-1/ucblogo-4b-phase0-smoke-v1",
            "unsloth_jobctl.py",
            "--repo-type",
            "dataset",
            "--revision",
            live_main_commit,
            "--local-dir",
            str(main_directory),
        ])
        if main_jobctl_result.returncode != 0:
            raise ValueError("Could not verify public Job controller on main.")
        main_jobctl = main_directory / "unsloth_jobctl.py"
        if sha256_file(main_jobctl) != sha256_file(
            package.jobctl_path
        ):
            raise ValueError(
                "Public main Job controller does not match package SHA."
            )


def verify_live_dry_run(package: JobPackage) -> None:
    """Resolve the launcher dependencies before checking the HF job config."""
    resolution = run_command([
        "uv",
        "--no-config",
        "pip",
        "compile",
        str(package.script_path),
        "--python-version",
        str(package.manifest["python_version"]),
        "--python-platform",
        "x86_64-manylinux_2_36",
        "--no-header",
    ])
    sys.stdout.write(resolution.stdout)
    sys.stderr.write(resolution.stderr)
    if resolution.returncode != 0:
        raise ValueError("Smoke launcher dependency resolution failed.")

    command = build_dry_run_command(package)
    result = run_command(command)
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    if result.returncode != 0:
        raise ValueError("Live HF Jobs dry-run failed.")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse Job control arguments."""
    parser = argparse.ArgumentParser(
        description="Validate and gate Hugging Face Job submissions.",
    )
    parser.add_argument(
        "--script",
        type=Path,
        default=Path("scripts/unsloth_phase0_smoke.py"),
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("config/phase0-unsloth-smoke-job.json"),
    )
    parser.add_argument(
        "action",
        choices=("validate", "dry-run", "submit"),
    )
    parser.add_argument("--qa-pass")
    parser.add_argument("--human-approval")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Run one hardened Job control action."""
    args = parse_args(argv)
    try:
        package = load_package(args.script, args.manifest)
        validate_package(package)
        if args.action == "validate":
            print(
                f"Package valid: script={package.script_sha256} "
                f"manifest={package.manifest_sha256}",
            )
            return 0
        if args.action == "dry-run":
            verify_live_dry_run(package)
            return 0
        if args.action == "submit":
            if not args.qa_pass or not args.human_approval:
                raise ValueError(
                    "Submit requires --qa-pass and --human-approval."
                )
            qa_pass = load_qa_pass(
                Path(args.qa_pass).expanduser().resolve(),
                package,
            )
            qa_pass_path = Path(args.qa_pass).expanduser().resolve()
            qa_pass_sha = sha256_file(qa_pass_path)
            human = load_human_approval(
                Path(args.human_approval).expanduser().resolve(),
                package,
                qa_pass_sha,
            )
            for field in (
                "public_script_commit",
                "public_manifest_commit",
                "public_jobctl_commit",
            ):
                if human.get(field) != qa_pass.get(field):
                    raise ValueError(
                        f"Human approval public commit mismatch: {field}"
                    )
            if human.get("package_commit") != qa_pass.get("package_commit"):
                raise ValueError(
                    "Human approval package_commit does not match QA PASS."
                )
            verify_ncr_closed()
            validate_worktree_package(package)
            verify_live_dry_run(package)
            verify_no_retry4_or_active_job()
            verify_public_package(package, qa_pass)
            command = build_submit_command(package)
            result = run_command(command)
            sys.stdout.write(result.stdout)
            sys.stderr.write(result.stderr)
            return result.returncode
    except (
        json.JSONDecodeError,
        OSError,
        subprocess.SubprocessError,
        ValueError,
    ) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
