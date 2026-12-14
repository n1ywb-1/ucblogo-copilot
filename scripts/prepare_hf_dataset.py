#!/usr/bin/env python3
"""Convert the Phase 0 seed corpus to a Hugging Face chat-dataset export."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence, TypeAlias


SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from hashing import sha256_bytes  # noqa: E402


JsonObject: TypeAlias = dict[str, object]


def prepare_dataset(
    source: Path,
    output: Path,
    expected_row_count: int = 28,
) -> tuple[int, str]:
    """Write ShareGPT-style messages and return row count and SHA-256."""
    rows: list[JsonObject] = []
    for line_number, raw_line in enumerate(
        source.read_text(encoding="utf-8").splitlines(),
        start=1,
    ):
        if not raw_line.strip():
            continue
        payload = json.loads(raw_line)
        if not isinstance(payload, dict):
            raise ValueError(
                f"Seed row at {source}:{line_number} is not an object."
            )
        messages = payload.get("messages")
        if not isinstance(messages, list):
            raise ValueError(
                f"Seed row at {source}:{line_number} has no messages."
            )
        sharegpt_messages: list[JsonObject] = []
        for message in messages:
            if not isinstance(message, dict):
                raise ValueError(
                    f"Seed row at {source}:{line_number} has invalid messages."
                )
            role = message.get("role")
            content = message.get("content")
            if role not in {"user", "assistant"}:
                raise ValueError(
                    f"Seed row at {source}:{line_number} has invalid role."
                )
            if not isinstance(content, str):
                raise ValueError(
                    f"Seed row at {source}:{line_number} has invalid content."
                )
            sharegpt_role = "human" if role == "user" else "gpt"
            sharegpt_messages.append({
                "from": sharegpt_role,
                "value": content,
            })
        row: JsonObject = {
            "messages": sharegpt_messages,
            "prompt_id": payload.get("prompt_id"),
            "split": payload.get("split"),
            "verified": True,
            "prompt_profile": "none",
        }
        for field in (
            "suite_id",
            "difficulty",
            "tag",
            "source",
            "provenance",
            "source_pair_sha256",
            "expected_source_kind",
            "teacher",
        ):
            if field in payload:
                row[field] = payload[field]
        rows.append(row)
    if len(rows) != expected_row_count:
        raise ValueError(
            f"Expected {expected_row_count} rows, found {len(rows)}."
        )
    encoded = "".join(
        json.dumps(row, ensure_ascii=False) + "\n"
        for row in rows
    ).encode("utf-8")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(encoded)
    return len(rows), sha256_bytes(encoded)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse Hugging Face dataset export arguments."""
    parser = argparse.ArgumentParser(
        description="Prepare a ShareGPT Hugging Face SFT export.",
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=Path("data/phase0-teacher-seed-v1.jsonl"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/hf-phase0-teacher-seed-v1.jsonl"),
    )
    parser.add_argument(
        "--expected-row-count",
        type=int,
        default=28,
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Generate the HF ShareGPT export."""
    args = parse_args(argv)
    if args.expected_row_count <= 0:
        print("ERROR: --expected-row-count must be positive.", file=sys.stderr)
        return 1
    row_count, corpus_sha256 = prepare_dataset(
        args.source,
        args.output,
        args.expected_row_count,
    )
    print(
        f"HF dataset: {args.output} "
        f"({row_count} rows, SHA-256 {corpus_sha256})",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
