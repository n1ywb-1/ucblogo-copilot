#!/usr/bin/env python3
"""Filter verified teacher trajectories into a no-prompt SFT seed corpus."""

from __future__ import annotations

import argparse
from difflib import SequenceMatcher
import json
import re
import sys
from pathlib import Path
from typing import Sequence, TypeAlias


SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from hashing import sha256_bytes, sha256_text  # noqa: E402
from jsonhelpers import as_object  # noqa: E402


JsonObject: TypeAlias = dict[str, object]
ALLOWED_SPLITS = {"seed", "validation"}


def read_manifest(
    path: Path,
    suite_path: Path | None = None,
) -> tuple[JsonObject, str]:
    """Read and fingerprint the frozen calibration manifest."""
    raw = path.read_text(encoding="utf-8")
    manifest = as_object(json.loads(raw), "Calibration manifest")
    suite_id = manifest.get("suite_id")
    if not isinstance(suite_id, str) or not suite_id:
        raise ValueError("Calibration manifest must define suite_id.")
    if suite_path is None:
        suite_name = manifest.get("suite_path")
        if isinstance(suite_name, str) and suite_name:
            suite_path = path.with_name(suite_name)
        else:
            suite_path = path.with_name(
                "phase0-calibration-prompts.jsonl"
            )
    suite_path = suite_path.expanduser().resolve()
    suite_sha256 = sha256_text(
        suite_path.read_text(encoding="utf-8")
    )
    if manifest.get("suite_sha256") != suite_sha256:
        raise ValueError("Frozen calibration suite SHA-256 mismatch.")
    return manifest, sha256_text(raw)


def normalize_prompt(prompt: str) -> str:
    """Normalize prompt text for exact and near-duplicate checks."""
    return " ".join(prompt.lower().split())


def mask_prompt_numbers(prompt: str) -> str:
    """Mask numeric literals so prompt templates remain comparable."""
    normalized = normalize_prompt(prompt)
    return re.sub(r"\d+(?:\.\d+)?", "<number>", normalized)


def near_duplicate(
    prompt: str,
    existing_prompts: list[str],
    threshold: float = 0.88,
) -> bool:
    """Report whether a prompt is too close to an existing prompt."""
    masked = mask_prompt_numbers(prompt)
    return any(
        SequenceMatcher(
            None,
            masked,
            mask_prompt_numbers(existing),
        ).ratio() >= threshold
        for existing in existing_prompts
    )


def read_held_out_suite(path: Path | None) -> tuple[list[str], str | None]:
    """Read and fingerprint the frozen held-out prompt suite."""
    if path is None:
        return [], None
    resolved = path.expanduser().resolve()
    prompts: list[str] = []
    for line_number, raw_line in enumerate(
        resolved.read_text(encoding="utf-8").splitlines(),
        start=1,
    ):
        if not raw_line.strip():
            continue
        payload = as_object(
            json.loads(raw_line),
            f"Held-out prompt at line {line_number}",
        )
        split = payload.get("split")
        if split != "held-out":
            continue
        prompt = payload.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError(
                f"Held-out prompt at {resolved}:{line_number} "
                "needs a nonempty prompt."
            )
        prompts.append(prompt)
    if not prompts:
        raise ValueError("Held-out prompt suite contains no prompts.")
    return prompts, sha256_text(
        resolved.read_text(encoding="utf-8")
    )


def increment_count(counts: dict[str, int], key: str) -> None:
    """Increment one named count in a mutable count map."""
    counts[key] = counts.get(key, 0) + 1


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
    corpus_id: str = "phase0-teacher-seed-v1",
    suite_path: Path | None = None,
    held_out_suite_path: Path | None = None,
) -> JsonObject:
    """Build a deduplicated no-prompt seed JSONL and corpus manifest."""
    manifest, manifest_sha256 = read_manifest(
        manifest_path,
        suite_path,
    )
    suite_sha256 = str(manifest["suite_sha256"])
    records: list[JsonObject] = []
    split_counts = {"seed": 0, "validation": 0}
    tag_counts: dict[str, int] = {}
    difficulty_counts: dict[str, int] = {}
    excluded_counts = {
        "held_out": 0,
        "mismatch_or_failed": 0,
        "exact_duplicate": 0,
        "near_duplicate": 0,
        "source_pair_duplicate": 0,
        "unknown_split": 0,
        "missing_prompt_id": 0,
    }
    held_out_prompts, held_out_sha256 = read_held_out_suite(
        held_out_suite_path
    )
    accepted_prompt_text: list[str] = []
    accepted_normalized_prompts: set[str] = set()
    source_pair_hashes: set[str] = set()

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
        split = record.get("split")
        if split == "held-out":
            excluded_counts["held_out"] += 1
            continue
        if split not in split_counts:
            excluded_counts["unknown_split"] += 1
            continue
        messages = extract_sft_messages(record)
        if messages is None:
            excluded_counts["mismatch_or_failed"] += 1
            continue
        prompt_id = record.get("prompt_id")
        if not isinstance(prompt_id, str):
            excluded_counts["missing_prompt_id"] += 1
            continue
        user_content = messages[0].get("content")
        assistant_content = messages[1].get("content")
        if not isinstance(user_content, str) or not isinstance(
            assistant_content,
            str,
        ):
            excluded_counts["mismatch_or_failed"] += 1
            continue
        normalized_prompt = normalize_prompt(user_content)
        if normalized_prompt in accepted_normalized_prompts:
            excluded_counts["exact_duplicate"] += 1
            continue
        if near_duplicate(user_content, accepted_prompt_text):
            excluded_counts["near_duplicate"] += 1
            continue
        if held_out_prompts and near_duplicate(
            user_content,
            held_out_prompts,
        ):
            excluded_counts["held_out"] += 1
            continue
        source_pair_hash = sha256_text(
            normalized_prompt
            + "\n"
            + normalize_prompt(assistant_content)
        )
        if source_pair_hash in source_pair_hashes:
            excluded_counts["source_pair_duplicate"] += 1
            continue

        split_counts[str(split)] += 1
        accepted_normalized_prompts.add(normalized_prompt)
        accepted_prompt_text.append(user_content)
        source_pair_hashes.add(source_pair_hash)
        difficulty = record.get("difficulty")
        if isinstance(difficulty, str):
            increment_count(difficulty_counts, difficulty)
        tag = record.get("tag")
        if isinstance(tag, str):
            increment_count(tag_counts, tag)
        elif isinstance(tag, list):
            for item in tag:
                if isinstance(item, str):
                    increment_count(tag_counts, item)
        corpus_record: JsonObject = {
            "schema_version": 1,
            "messages": messages,
            "source": "teacher",
            "prompt_id": prompt_id,
            "split": split,
            "suite_id": record.get("suite_id"),
            "difficulty": record.get("difficulty"),
            "expected_source_kind": record.get("expected_source_kind"),
            "teacher": record.get("teacher"),
            "provenance": record.get("provenance"),
            "tag": record.get("tag"),
            "source_pair_sha256": source_pair_hash,
            "verified": True,
            "prompt_profile": "none",
        }
        records.append(corpus_record)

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
        "corpus_id": corpus_id,
        "suite_id": manifest["suite_id"],
        "suite_sha256": suite_sha256,
        "calibration_manifest_sha256": manifest_sha256,
        "source_trajectory": str(trajectory_path.resolve()),
        "source_role": "teacher",
        "source_profile": "full",
        "target_profile": "none",
        "held_out_excluded": True,
        "held_out_suite": (
            str(held_out_suite_path.expanduser().resolve())
            if held_out_suite_path is not None
            else None
        ),
        "held_out_suite_sha256": held_out_sha256,
        "held_out_prompt_count": len(held_out_prompts),
        "near_duplicate_threshold": 0.88,
        "record_count": len(records),
        "split_counts": split_counts,
        "tag_counts": dict(sorted(tag_counts.items())),
        "difficulty_counts": dict(sorted(difficulty_counts.items())),
        "excluded_counts": excluded_counts,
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
        description="Build verified no-prompt SFT JSONL from teacher runs.",
    )
    parser.add_argument("--trajectory-file", type=Path, required=True)
    parser.add_argument(
        "--suite-manifest",
        type=Path,
        default=Path("config/phase0-calibration-manifest.json"),
    )
    parser.add_argument(
        "--suite-file",
        type=Path,
        default=None,
    )
    parser.add_argument(
        "--held-out-suite",
        type=Path,
        default=None,
    )
    parser.add_argument(
        "--corpus-id",
        default="phase0-teacher-seed-v1",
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
            corpus_id=args.corpus_id,
            suite_path=args.suite_file,
            held_out_suite_path=args.held_out_suite,
        )
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(
        f"SFT corpus: {manifest['corpus_path']} "
        f"({manifest['record_count']} records)",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
