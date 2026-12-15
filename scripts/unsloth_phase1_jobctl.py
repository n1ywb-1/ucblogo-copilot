#!/usr/bin/env python3
"""Hardened Phase 1 Hugging Face Job controller."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from typing import Sequence, TypeAlias


JsonObject: TypeAlias = dict[str, object]
DATASET_REPO = "n1ywb-1/ucblogo-4b-phase1-v1"
DATASET_FILENAME = "hf-phase1-teacher-corpus-v1.jsonl"
JOB_NAME = "ucblogo-qwen35-4b-phase1-v1"
SCRIPT_FILENAME = "unsloth_phase1.py"
JOBCTL_FILENAME = "unsloth_phase1_jobctl.py"
MANIFEST_FILENAME = "phase1-unsloth-job.json"
NCR_ISSUE_URL = (
    "https://github.com/n1ywb-1/ucblogo-copilot/issues/84"
)


@dataclass(frozen=True)
class JobPackage:
    """One frozen Phase 1 Job package."""

    repository_root: Path
    script_path: Path
    jobctl_path: Path
    manifest_path: Path
    script_sha256: str
    manifest_sha256: str
    manifest: JsonObject


def as_object(value: object, label: str) -> JsonObject:
    """Return a JSON object or raise a validation error."""
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be a JSON object.")
    return {str(key): item for key, item in value.items()}


def sha256_file(path: Path) -> str:
    """Return the SHA-256 digest of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_timestamp(value: object, label: str) -> None:
    """Require one timezone-qualified ISO-8601 timestamp."""
    if not isinstance(value, str) or not value:
        raise ValueError(f"{label} must be a timestamp.")
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{label} must be ISO-8601.") from exc


def repository_root_for(path: Path) -> Path:
    """Return the Git worktree containing a package path."""
    result = run_command([
        "git",
        "-C",
        str(path.parent),
        "rev-parse",
        "--show-toplevel",
    ])
    if result.returncode != 0:
        raise ValueError("Package path is not inside a Git worktree.")
    return Path(result.stdout.strip()).resolve()


def load_package(
    script_path: Path,
    manifest_path: Path,
) -> JobPackage:
    """Load and fingerprint the Phase 1 Job package."""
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
    """Verify all immutable Phase 1 package invariants."""
    required = {
        "run_type",
        "provider",
        "script_sha256",
        "jobctl_sha256",
        "hardware_flavor",
        "timeout",
        "job_name",
        "base_model",
        "base_model_revision",
        "dataset",
        "dataset_filename",
        "dataset_sha256",
        "dataset_row_count",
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
        "held_out_excluded",
        "qLoRA",
        "precision",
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
        "estimated_training_steps",
        "estimated_cost_usd",
        "max_charge_usd",
    }
    missing = sorted(required - set(package.manifest))
    if missing:
        raise ValueError(
            "Job manifest missing fields: " + ", ".join(missing)
        )
    exact_values: JsonObject = {
        "run_type": "phase1-sft",
        "provider": "hugging-face-jobs",
        "hardware_flavor": "a10g-small",
        "timeout": "1h",
        "job_name": JOB_NAME,
        "base_model": "unsloth/Qwen3.5-4B",
        "base_model_revision": (
            "3764fa359b9082ea5a1e4a5e3ac3aaf6e9671636"
        ),
        "dataset": DATASET_REPO,
        "dataset_filename": DATASET_FILENAME,
        "dataset_sha256": (
            "04dd16c809633ac53ac1334d020afc057e694c7d3dd598284c8badadbe7a0e48"
        ),
        "dataset_row_count": 133,
        "output_repo": "n1ywb-1/ucblogo-4b-phase1-v1-adapter",
        "num_epochs": 2,
        "batch_size": 1,
        "gradient_accumulation": 4,
        "learning_rate": 0.0002,
        "max_seq_length": 2048,
        "lora_r": 16,
        "lora_alpha": 16,
        "lora_dropout": 0,
        "seed": 3407,
        "held_out_excluded": True,
        "qLoRA": False,
        "precision": "bf16",
        "trl_version": "0.22.2",
        "transformers_version": "5.2.0",
        "torch_version": "2.11.0",
        "torchvision_version": "0.26.0",
        "torchaudio_version": "2.11.0",
        "torchao_version": "0.18.0",
        "unsloth_version": "2026.12.8",
        "unsloth_zoo_version": "2026.12.6",
        "datasets_version": "4.6.0",
        "tensorboard_version": "2.22.0",
        "huggingface_hub_version": "1.33.0",
        "triton_version": "3.6.0",
        "torchcodec_version": "0.7.0",
        "python_version": "3.12",
        "estimated_training_steps": 68,
        "estimated_cost_usd": 0.51,
        "max_charge_usd": 1.0,
    }
    mismatches = [
        field
        for field, expected in exact_values.items()
        if package.manifest.get(field) != expected
    ]
    if mismatches:
        raise ValueError(
            "Phase 1 manifest invariant mismatch: " + ", ".join(mismatches)
        )
    if package.manifest["script_sha256"] != package.script_sha256:
        raise ValueError("Manifest script SHA does not match the script.")
    if (
        package.manifest["jobctl_sha256"]
        != sha256_file(package.jobctl_path)
    ):
        raise ValueError("Manifest jobctl SHA does not match the controller.")
    script = package.script_path.read_text(encoding="utf-8")
    forbidden = ("tokenizer=tokenizer", 'dataset.filter(')
    if any(text in script for text in forbidden):
        raise ValueError("Phase 1 trainer contains a smoke-only or vision path.")
    required_script = (
        "processing_class=text_processing_class",
        "select_text_processing_class(tokenizer)",
        "validate_phase1_dataset_rows(dataset)",
        "num_train_epochs=args.num_epochs",
        '"datasets==4.6.0"',
        '"torchao==0.18.0"',
        '"unsloth==2026.12.8"',
        '"unsloth_zoo==2026.12.6"',
        '"triton==3.6.0"',
    )
    missing_script = [
        token for token in required_script if token not in script
    ]
    if missing_script:
        raise ValueError(
            "Trainer is missing proven runtime fixes: "
            + ", ".join(missing_script)
        )


def build_submit_command(package: JobPackage) -> list[str]:
    """Build the exact approved Phase 1 submit command."""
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
        str(manifest["job_name"]),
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
    """Build the exact non-billable Phase 1 dry-run command."""
    command = build_submit_command(package)
    index = command.index("--detach")
    command[index] = "--dry-run"
    return command


def run_command(command: Sequence[str]) -> subprocess.CompletedProcess[str]:
    """Run a command and preserve stdout/stderr."""
    return subprocess.run(
        list(command),
        check=False,
        capture_output=True,
        text=True,
    )


def verify_live_dry_run(package: JobPackage) -> None:
    """Resolve dependencies before the live HF configuration dry-run."""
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
        raise ValueError("Phase 1 launcher dependency resolution failed.")
    result = run_command(build_dry_run_command(package))
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    if result.returncode != 0:
        raise ValueError("Live Phase 1 HF Jobs dry-run failed.")


def sha256_git_blob(
    repository_root: Path,
    commit: str,
    path: Path,
) -> str:
    """Return the SHA-256 of a committed Git blob."""
    relative_path = path.relative_to(repository_root).as_posix()
    result = run_command([
        "git",
        "-C",
        str(repository_root),
        "show",
        f"{commit}:{relative_path}",
    ])
    if result.returncode != 0:
        raise ValueError(f"Package commit does not contain {relative_path}.")
    return hashlib.sha256(result.stdout.encode("utf-8")).hexdigest()


def validate_package_commit(
    package: JobPackage,
    package_commit: object,
) -> None:
    """Require current package bytes to match an immutable ancestor."""
    if (
        not isinstance(package_commit, str)
        or re.fullmatch(r"[0-9a-f]{40}", package_commit) is None
    ):
        raise ValueError(
            "Evidence package_commit must be a 40-character SHA."
        )
    ancestor = run_command([
        "git",
        "-C",
        str(package.repository_root),
        "merge-base",
        "--is-ancestor",
        package_commit,
        "HEAD",
    ])
    if ancestor.returncode != 0:
        raise ValueError(
            "Evidence package_commit is not an ancestor of current HEAD."
        )
    paths = (
        package.script_path,
        package.jobctl_path,
        package.manifest_path,
    )
    for path in paths:
        committed = sha256_git_blob(
            package.repository_root,
            package_commit,
            path,
        )
        if committed != sha256_file(path):
            raise ValueError(
                f"Current package file does not match package_commit: {path}"
            )


def validate_worktree_package(package: JobPackage) -> None:
    """Require package files to be committed and clean."""
    paths = [
        package.script_path,
        package.manifest_path,
        package.jobctl_path,
    ]
    relative = [
        path.relative_to(package.repository_root).as_posix()
        for path in paths
    ]
    result = run_command([
        "git",
        "-C",
        str(package.repository_root),
        "status",
        "--porcelain",
        "--",
        *relative,
    ])
    if result.returncode != 0 or result.stdout.strip():
        raise ValueError(
            "Submit blocked: package files are dirty or untracked."
        )


def verify_no_active_job() -> None:
    """Block submit when any Hugging Face Job is running or scheduling."""
    result = run_command([
        ".venv/bin/hf",
        "jobs",
        "list",
        "--status",
        "RUNNING,SCHEDULING",
    ])
    if result.returncode != 0:
        raise ValueError("Could not verify current Hugging Face Jobs.")
    output = result.stdout
    if "No results found." not in output:
        raise ValueError(
            "Another Hugging Face Job is running or scheduling."
        )


def get_live_dataset_main_commit() -> str:
    """Return the public dataset main revision."""
    result = run_command([
        "curl",
        "-fsS",
        "https://huggingface.co/api/datasets/"
        f"{DATASET_REPO}/revision/main",
    ])
    if result.returncode != 0:
        raise ValueError("Could not verify live Phase 1 dataset revision.")
    payload = as_object(
        json.loads(result.stdout),
        "Live dataset revision",
    )
    commit = payload.get("sha")
    if (
        not isinstance(commit, str)
        or re.fullmatch(r"[0-9a-f]{40}", commit) is None
    ):
        raise ValueError("Live Phase 1 dataset SHA is malformed.")
    return str(commit)


def verify_ncr_closed() -> None:
    """Require the Phase 1 held-out-count NCR to remain closed."""
    result = run_command([
        "gh",
        "issue",
        "view",
        "84",
        "--repo",
        "n1ywb-1/ucblogo-copilot",
        "--json",
        "state",
    ])
    if result.returncode != 0:
        raise ValueError("Could not verify NCR #84 state.")
    payload = as_object(json.loads(result.stdout), "NCR #84 state")
    if payload.get("state") != "CLOSED":
        raise ValueError("NCR #84 must be closed before submit.")


def load_qa_pass(path: Path, package: JobPackage) -> JsonObject:
    """Load and bind a fresh independent QA PASS."""
    payload = as_object(
        json.loads(path.read_text(encoding="utf-8")),
        "QA PASS",
    )
    required = (
        "result",
        "script_sha256",
        "jobctl_sha256",
        "manifest_sha256",
        "dataset",
        "dataset_sha256",
        "dataset_revision",
        "base_model",
        "base_model_revision",
        "output_repo",
        "hardware_flavor",
        "timeout",
        "dry_run_passed",
        "dependency_resolution_passed",
        "independent_qa",
        "andon_clear",
        "package_commit",
        "package_worktree_clean",
        "public_script_commit",
        "public_jobctl_commit",
        "public_manifest_commit",
        "public_dataset_commit",
        "qa_verifier",
        "qa_timestamp",
    )
    missing = [field for field in required if field not in payload]
    if missing:
        raise ValueError(
            "QA PASS missing fields: " + ", ".join(missing)
        )
    exact_fields = {
        "result": "PASS",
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
        "qa_verifier": "Development QA",
    }
    mismatches = [
        field
        for field, expected in exact_fields.items()
        if payload.get(field) != expected
    ]
    if mismatches:
        raise ValueError(
            "QA PASS does not bind to Phase 1 package fields: "
            + ", ".join(mismatches)
        )
    for field in (
        "dry_run_passed",
        "dependency_resolution_passed",
        "independent_qa",
        "andon_clear",
        "package_worktree_clean",
    ):
        if payload.get(field) is not True:
            raise ValueError(f"QA PASS {field} must be true.")
    validate_timestamp(payload.get("qa_timestamp"), "QA PASS qa_timestamp")
    validate_package_commit(package, payload.get("package_commit"))
    for field in (
        "public_script_commit",
        "public_jobctl_commit",
        "public_manifest_commit",
        "public_dataset_commit",
        "dataset_revision",
    ):
        value = payload.get(field)
        if (
            not isinstance(value, str)
            or re.fullmatch(r"[0-9a-f]{40}", value) is None
        ):
            raise ValueError(f"QA PASS {field} must be a 40-character SHA.")
    public_dataset = payload["public_dataset_commit"]
    if any(
        payload[field] != public_dataset
        for field in (
            "public_script_commit",
            "public_jobctl_commit",
            "public_manifest_commit",
            "dataset_revision",
        )
    ):
        raise ValueError(
            "QA PASS public package revisions must match the dataset commit."
        )
    return payload


def load_human_approval(
    path: Path,
    package: JobPackage,
    qa_pass_sha256: str,
) -> JsonObject:
    """Load and bind the exact paid Job approval."""
    payload = as_object(
        json.loads(path.read_text(encoding="utf-8")),
        "Human approval",
    )
    required = (
        "approved",
        "script_sha256",
        "jobctl_sha256",
        "manifest_sha256",
        "qa_pass_sha256",
        "dataset",
        "dataset_sha256",
        "dataset_revision",
        "base_model",
        "base_model_revision",
        "output_repo",
        "hardware_flavor",
        "timeout",
        "package_commit",
        "public_dataset_commit",
        "approved_by",
        "approval_timestamp",
        "max_timeout",
        "max_charge_usd",
    )
    missing = [field for field in required if field not in payload]
    if missing:
        raise ValueError(
            "Human approval missing fields: " + ", ".join(missing)
        )
    exact_fields = {
        "approved": True,
        "script_sha256": package.script_sha256,
        "jobctl_sha256": sha256_file(package.jobctl_path),
        "manifest_sha256": package.manifest_sha256,
        "qa_pass_sha256": qa_pass_sha256,
        "dataset": str(package.manifest["dataset"]),
        "dataset_sha256": str(package.manifest["dataset_sha256"]),
        "base_model": str(package.manifest["base_model"]),
        "base_model_revision": str(
            package.manifest["base_model_revision"]
        ),
        "output_repo": str(package.manifest["output_repo"]),
        "hardware_flavor": str(package.manifest["hardware_flavor"]),
        "timeout": str(package.manifest["timeout"]),
        "max_timeout": "1h",
        "max_charge_usd": 1.0,
    }
    mismatches = [
        field
        for field, expected in exact_fields.items()
        if payload.get(field) != expected
    ]
    if mismatches:
        raise ValueError(
            "Human approval does not bind to exact Phase 1 package: "
            + ", ".join(mismatches)
        )
    approved_by = payload.get("approved_by")
    if not isinstance(approved_by, str) or not approved_by.strip():
        raise ValueError("Human approval must identify approved_by.")
    validate_timestamp(
        payload.get("approval_timestamp"),
        "Human approval approval_timestamp",
    )
    validate_package_commit(package, payload.get("package_commit"))
    return payload


def verify_public_package(
    package: JobPackage,
    qa_pass: JsonObject,
) -> None:
    """Verify public package and dataset bytes at the live main revision."""
    public_commit = qa_pass.get("public_dataset_commit")
    live_commit = get_live_dataset_main_commit()
    if public_commit != live_commit:
        raise ValueError(
            "QA public package commit does not match live dataset main."
        )
    files = {
        SCRIPT_FILENAME: package.script_sha256,
        JOBCTL_FILENAME: sha256_file(package.jobctl_path),
        MANIFEST_FILENAME: package.manifest_sha256,
        DATASET_FILENAME: str(package.manifest["dataset_sha256"]),
    }
    with tempfile.TemporaryDirectory() as directory_name:
        for filename, expected_sha256 in files.items():
            result = run_command([
                ".venv/bin/hf",
                "download",
                DATASET_REPO,
                filename,
                "--repo-type",
                "dataset",
                "--revision",
                live_commit,
                "--local-dir",
                directory_name,
            ])
            if result.returncode != 0:
                raise ValueError(
                    f"Could not download public Phase 1 file: {filename}"
                )
            public_path = Path(directory_name) / filename
            if sha256_file(public_path) != expected_sha256:
                raise ValueError(
                    f"Public Phase 1 file does not match: {filename}"
                )


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse Phase 1 Job control arguments."""
    parser = argparse.ArgumentParser(
        description="Validate and gate the Phase 1 Hugging Face Job.",
    )
    parser.add_argument(
        "--script",
        type=Path,
        default=Path("scripts/unsloth_phase1.py"),
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("config/phase1-unsloth-job.json"),
    )
    parser.add_argument(
        "action",
        choices=("validate", "dry-run", "submit"),
    )
    parser.add_argument("--qa-pass")
    parser.add_argument("--human-approval")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Run one Phase 1 control action."""
    args = parse_args(argv)
    try:
        package = load_package(args.script, args.manifest)
        validate_package(package)
        if args.action == "validate":
            print(
                f"Phase 1 package valid: script={package.script_sha256} "
                f"manifest={package.manifest_sha256}"
            )
            return 0
        if args.action == "dry-run":
            verify_live_dry_run(package)
            return 0
        if not args.qa_pass or not args.human_approval:
            raise ValueError(
                "Submit requires --qa-pass and --human-approval."
            )
        qa_path = Path(args.qa_pass).expanduser().resolve()
        approval_path = Path(args.human_approval).expanduser().resolve()
        qa_pass = load_qa_pass(qa_path, package)
        approval = load_human_approval(
            approval_path,
            package,
            sha256_file(qa_path),
        )
        if approval.get("package_commit") != qa_pass.get("package_commit"):
            raise ValueError(
                "Human approval package_commit does not match QA PASS."
            )
        if approval.get("public_dataset_commit") != qa_pass.get(
            "public_dataset_commit"
        ):
            raise ValueError(
                "Human approval public revision does not match QA PASS."
            )
        verify_ncr_closed()
        validate_worktree_package(package)
        verify_live_dry_run(package)
        verify_no_active_job()
        verify_public_package(package, qa_pass)
        result = run_command(build_submit_command(package))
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


if __name__ == "__main__":
    raise SystemExit(main())
