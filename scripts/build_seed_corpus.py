#!/usr/bin/env python3
"""Filter verified teacher trajectories into a no-prompt SFT seed corpus."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence, TypeAlias


SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from hashing import sha256_bytes, sha256_text  # noqa: E402


JsonObject: TypeAlias = dict[str, object]
ALLOWED_SPLITS = {"seed", "validation"}


def as_object(value: object, label: str) -> JsonObject:
    """Return a JSON object or raise a corpus-validation error."""
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be a JSON object.")
    return {str(key): item for key, item in value.items()}


def read_manifest(path: Path) -> tuple[JsonObject, str]:
    """Read and fingerprint the frozen calibration manifest."""
    raw = path.read_text(encoding="utf-8")
    manifest = as_object(json.loads(raw), "Calibration manifest")
    if manifest.get("suite_id") != "phase0-calibration-v1":
        raise ValueError("Corpus input must use phase0-calibration-v1.")
    if manifest.get("suite_sha256") != sha256_text(
        path.with_name("phase0-calibration-prompts.jsonl").read_text(
            encoding="utf-8",
        )
    ):
        raise ValueError("Frozen calibration suite SHA-256 mismatch.")
    return manifest, sha256_text(raw)


def extract_sft_messages(record: JsonObject) -> list[JsonObject] | None:
    """Convert one verified record to no-prompt SFT messages."""
    if record.get("run_role") != "teacher":
        return None
    if record.get("prompt_profile") != "full":
        return None
    if record.get("ollama") is not None:
        ollama = record.get("ollama")
        if isinstance(ollama, dict) and ollama.get("think") is not False:
            return None
    if record.get("split") not in ALLOWED_SPLITS:
        return None
    oracle = record.get("prompt_oracle")
    outcome = record.get("outcome")
    if not isinstance(oracle, dict) or oracle.get("match") is not True:
        return None
    if not isinstance(outcome, dict) or outcome.get("status") != "success":
        return None

    messages = record.get("messages")
    if not isinstance(messages, list):
        return None
    user_content: str | None = None
    assistant_content: str | None = None
    for message in messages:
        if not isinstance(message, dict):
            return None
        role = message.get("role")
        content = message.get("content")
        if role == "user" and isinstance(content, str):
            user_content = content
        if role == "assistant" and isinstance(content, str):
            assistant_content = content
    if user_content is None or assistant_content is None:
        return None
    return [
        {"role": "user", "content": user_content},
        {"role": "assistant", "content": assistant_content},
    ]


def build_seed_corpus(
    trajectory_path: Path,
    manifest_path: Path,
    output_path: Path,
    output_manifest_path: Path,
) -> JsonObject:
    """Build a verified no-prompt seed JSONL and corpus manifest."""
    manifest, manifest_sha256 = read_manifest(manifest_path)
    suite_sha256 = str(manifest["suite_sha256"])
    records: list[JsonObject] = []
    split_counts = {"seed": 0, "validation": 0}

    for line_number, raw_line in enumerate(
        trajectory_path.read_text(encoding="utf-8").splitlines(),
        start=1,
    ):
        if not raw_line.strip():
            continue
        try:
            record = as_object(
                json.loads(raw_line),
                f"Trajectory record at line {line_number}",
            )
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Invalid trajectory JSON at {trajectory_path}:"
                f"{line_number}: {exc}"
            ) from exc
        prompt_suite = record.get("prompt_suite")
        if not isinstance(prompt_suite, dict):
            continue
        if prompt_suite.get("sha256") != suite_sha256:
            continue
        messages = extract_sft_messages(record)
        if messages is None:
            continue
        split = record.get("split")
        if split not in split_counts:
            continue
        split_counts[str(split)] += 1
        prompt_id = record.get("prompt_id")
        if not isinstance(prompt_id, str):
            continue
        records.append({
            "schema_version": 1,
            "messages": messages,
            "source": "teacher",
            "prompt_id": prompt_id,
            "split": split,
            "suite_id": record.get("suite_id"),
            "difficulty": record.get("difficulty"),
            "expected_source_kind": record.get("expected_source_kind"),
            "teacher": record.get("teacher"),
            "verified": True,
            "prompt_profile": "none",
        })

    if not records:
        raise ValueError("No verified seed-corpus records matched.")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    corpus_bytes = "".join(
        json.dumps(record, ensure_ascii=False) + "\n"
        for record in records
    ).encode("utf-8")
    output_path.write_bytes(corpus_bytes)

    corpus_manifest: JsonObject = {
        "schema_version": 1,
        "corpus_id": "phase0-teacher-seed-v1",
        "suite_id": "phase0-calibration-v1",
        "suite_sha256": suite_sha256,
        "calibration_manifest_sha256": manifest_sha256,
        "source_trajectory": str(trajectory_path.resolve()),
        "source_role": "teacher",
        "source_profile": "full",
        "target_profile": "none",
        "held_out_excluded": True,
        "record_count": len(records),
        "split_counts": split_counts,
        "corpus_sha256": sha256_bytes(corpus_bytes),
        "corpus_path": str(output_path.resolve()),
    }
    output_manifest_path.parent.mkdir(parents=True, exist_ok=True)
    output_manifest_path.write_text(
        json.dumps(corpus_manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return corpus_manifest


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse seed-corpus materialization arguments."""
    parser = argparse.ArgumentParser(
        description="Build verified no-prompt seed JSONL from teacher runs.",
    )
    parser.add_argument("--trajectory-file", type=Path, required=True)
    parser.add_argument(
        "--suite-manifest",
        type=Path,
        default=Path("config/phase0-calibration-manifest.json"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/phase0-teacher-seed-v1.jsonl"),
    )
    parser.add_argument(
        "--manifest-output",
        type=Path,
        default=Path("data/phase0-teacher-seed-v1-manifest.json"),
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Materialize a seed corpus and return a process status."""
    args = parse_args(argv)
    try:
        manifest = build_seed_corpus(
            args.trajectory_file,
            args.suite_manifest,
            args.output,
            args.manifest_output,
        )
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(
        f"Seed corpus: {manifest['corpus_path']} "
        f"({manifest['record_count']} records)",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
