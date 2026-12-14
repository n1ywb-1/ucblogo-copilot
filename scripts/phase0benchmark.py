#!/usr/bin/env python3
"""Prepare and run a paired Phase 0 baseline/post-training benchmark."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence, TypeAlias


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT_ROOT = Path.home() / "ucblogo-models" / "phase0-smoke-v1"
HF_CLI = REPOSITORY_ROOT / ".venv" / "bin" / "hf"
STUDENT_RUNNER = REPOSITORY_ROOT / "scripts" / "logo-student.py"
BASE_OLLAMA_MODEL = (
    "hf.co/unsloth/Qwen3.5-4B-GGUF:UD-Q4_K_XL"
)
CANDIDATE_MODEL = "ucblogo-qwen35-4b-phase0-smoke-v1"
ADAPTER_REPOSITORY = (
    "n1ywb-1/ucblogo-4b-phase0-smoke-v1-adapter"
)
ADAPTER_REVISION = "509a8da00353423b03db6a5d37313e7d26682255"
ADAPTER_SHA256 = (
    "01179b27e335fa2cec5e6d63666ae9f6f5fbe61c046018afbed29f61932d2903"
)
SUITE_SHA256 = (
    "339358cc4f1d154d5ad81f680bd9bcddb986c79144305d7a529b7f87dc646cdb"
)
JsonObject: TypeAlias = dict[str, object]


@dataclass(frozen=True)
class PreparedBenchmark:
    """One fully prepared, local benchmark plan."""

    root: Path
    adapter_directory: Path
    modelfile: Path
    plan: Path
    candidate_none: Path
    candidate_minimal: Path


def file_sha256(path: Path) -> str:
    """Return the SHA-256 digest of one file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def json_object(value: object, label: str) -> JsonObject:
    """Return one validated JSON object."""
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be a JSON object.")
    return {str(key): item for key, item in value.items()}


def write_json(path: Path, payload: JsonObject) -> None:
    """Write one deterministic, UTF-8 JSON artifact."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def download_adapter(adapter_directory: Path) -> None:
    """Download the pinned Hugging Face adapter without contacting Ollama."""
    if not HF_CLI.is_file():
        raise ValueError(f"Hugging Face CLI not found at {HF_CLI}.")
    result = subprocess.run(
        [
            str(HF_CLI),
            "download",
            ADAPTER_REPOSITORY,
            "--revision",
            ADAPTER_REVISION,
            "--local-dir",
            str(adapter_directory),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            "Could not download pinned adapter: " + result.stderr.strip()
        )


def validate_adapter(adapter_directory: Path) -> str:
    """Verify the required adapter files and exact model tensor bytes."""
    required = (
        "adapter_config.json",
        "adapter_model.safetensors",
        "tokenizer.json",
        "tokenizer_config.json",
    )
    missing = [
        name
        for name in required
        if not (adapter_directory / name).is_file()
    ]
    if missing:
        raise ValueError(
            "Downloaded adapter is incomplete: " + ", ".join(missing)
        )
    actual = file_sha256(adapter_directory / "adapter_model.safetensors")
    if actual != ADAPTER_SHA256:
        raise ValueError(
            "Downloaded adapter SHA-256 differs from the trained artifact."
        )
    return actual


def role_manifest(
    model: str,
    prompt_profile: str,
) -> JsonObject:
    """Build one student evaluation manifest for the frozen suite."""
    return {
        "schema_version": 1,
        "role": "student",
        "model": model,
        "prompt_profile": prompt_profile,
        "prompts_file": str(
            REPOSITORY_ROOT / "config" / "phase0-calibration-prompts.jsonl"
        ),
        "ollama_url": "http://127.0.0.1:11434",
        "output_root": str(Path.home() / "ucblogo-pipeline"),
        "logo_binary": str(REPOSITORY_ROOT / "ucblogo-code" / "ucblogo"),
        "temperature": 0.05,
        "top_p": 0.9,
        "num_ctx": 4096,
        "num_predict": 128,
    }


def prepare(
    output_root: Path,
    merged_gguf: Path | None = None,
) -> PreparedBenchmark:
    """Download and stage all benchmark inputs without Ollama access."""
    resolved_root = output_root.expanduser().resolve()
    adapter_directory = resolved_root / "adapter"
    adapter_directory.mkdir(parents=True, exist_ok=True)
    download_adapter(adapter_directory)
    adapter_sha256 = validate_adapter(adapter_directory)

    modelfile = resolved_root / "Modelfile"
    if merged_gguf is None:
        modelfile.write_text(
            f"FROM {BASE_OLLAMA_MODEL}\n"
            f"ADAPTER {adapter_directory}\n",
            encoding="utf-8",
        )
    else:
        resolved_gguf = merged_gguf.expanduser().resolve()
        if not resolved_gguf.is_file():
            raise ValueError(f"Merged GGUF not found: {resolved_gguf}")
        modelfile.write_text(
            f"FROM {resolved_gguf}\n",
            encoding="utf-8",
        )

    candidate_none = resolved_root / "candidate-none.json"
    candidate_minimal = resolved_root / "candidate-minimal.json"
    write_json(
        candidate_none,
        role_manifest(CANDIDATE_MODEL, "none"),
    )
    write_json(
        candidate_minimal,
        role_manifest(CANDIDATE_MODEL, "minimal"),
    )

    plan_path = resolved_root / "benchmark-plan.json"
    plan: JsonObject = {
        "schema_version": 1,
        "prepared_at": None,
        "adapter": {
            "repository": ADAPTER_REPOSITORY,
            "revision": ADAPTER_REVISION,
            "sha256": adapter_sha256,
            "directory": str(adapter_directory),
        },
        "base_model": BASE_OLLAMA_MODEL,
        "candidate_model": CANDIDATE_MODEL,
        "modelfile": str(modelfile),
        "merged_gguf": (
            str(merged_gguf.expanduser().resolve())
            if merged_gguf is not None
            else None
        ),
        "suite": {
            "path": str(
                REPOSITORY_ROOT
                / "config"
                / "phase0-calibration-prompts.jsonl"
            ),
            "sha256": SUITE_SHA256,
            "prompt_count": 40,
            "held_out_count": 12,
        },
        "runs": [
            {
                "profile": "none",
                "baseline_config": str(
                    REPOSITORY_ROOT
                    / "config"
                    / "student-calibration-none.json"
                ),
                "candidate_config": str(candidate_none),
            },
            {
                "profile": "minimal",
                "baseline_config": str(
                    REPOSITORY_ROOT
                    / "config"
                    / "student-calibration-minimal.json"
                ),
                "candidate_config": str(candidate_minimal),
            },
        ],
        "historical_baseline": {
            "none": {"matched": 6, "total": 40, "held_out_matched": 2},
            "minimal": {
                "matched": 8,
                "total": 40,
                "held_out_matched": 5,
            },
        },
        "execution_requires": "--allow-ollama",
    }
    plan_path.write_text(
        json.dumps(plan, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return PreparedBenchmark(
        root=resolved_root,
        adapter_directory=adapter_directory,
        modelfile=modelfile,
        plan=plan_path,
        candidate_none=candidate_none,
        candidate_minimal=candidate_minimal,
    )


def load_plan(path: Path) -> JsonObject:
    """Load and validate the prepared benchmark plan."""
    payload = json_object(
        json.loads(path.expanduser().read_text(encoding="utf-8")),
        "Benchmark plan",
    )
    adapter = json_object(payload.get("adapter"), "Adapter identity")
    if adapter.get("revision") != ADAPTER_REVISION:
        raise ValueError("Benchmark plan has a different adapter revision.")
    if adapter.get("sha256") != ADAPTER_SHA256:
        raise ValueError("Benchmark plan has a different adapter hash.")
    return payload


def calibration_summaries(output_root: Path) -> set[Path]:
    """Return all existing role calibration-summary paths."""
    root = output_root.expanduser().resolve() / "logo-role-runs"
    return set(root.glob("*/calibration-summary.json"))


def run_role_manifest(config_path: Path) -> JsonObject:
    """Run one student manifest and return its new calibration summary."""
    payload = json_object(
        json.loads(config_path.read_text(encoding="utf-8")),
        "Role manifest",
    )
    output_root = Path(str(payload["output_root"])).expanduser()
    before = calibration_summaries(output_root)
    result = subprocess.run(
        [
            sys.executable,
            str(STUDENT_RUNNER),
            "--run-config",
            str(config_path),
        ],
        check=False,
    )
    time.sleep(0.1)
    new_summaries = calibration_summaries(output_root) - before
    if result.returncode not in {0, 1} or len(new_summaries) != 1:
        raise RuntimeError(
            "Role run did not produce exactly one calibration summary."
        )
    summary_path = new_summaries.pop()
    return json_object(
        json.loads(summary_path.read_text(encoding="utf-8")),
        "Calibration summary",
    )


def profile_match_count(summary: JsonObject) -> tuple[int, int]:
    """Return total and held-out oracle matches."""
    total = summary.get("matched")
    split = json_object(summary.get("split"), "Calibration split summary")
    held_out = json_object(
        split.get("held-out"),
        "Held-out calibration summary",
    )
    held_out_total = held_out.get("matched")
    if not isinstance(total, int) or not isinstance(held_out_total, int):
        raise ValueError("Calibration summary match counts must be integers.")
    return total, held_out_total


def benchmark_comparison(
    plan: JsonObject,
    candidate_summaries: dict[str, JsonObject],
) -> JsonObject:
    """Compare candidate pass counts with frozen historical baselines."""
    historical = json_object(
        plan.get("historical_baseline"),
        "Historical baseline",
    )
    comparisons: JsonObject = {}
    for profile, summary in candidate_summaries.items():
        baseline = json_object(
            historical.get(profile),
            f"{profile} historical baseline",
        )
        candidate_matched, candidate_held_out = profile_match_count(summary)
        baseline_matched = baseline.get("matched")
        baseline_held_out = baseline.get("held_out_matched")
        if (
            not isinstance(baseline_matched, int)
            or not isinstance(baseline_held_out, int)
        ):
            raise ValueError("Historical baseline match counts are invalid.")
        comparisons[profile] = {
            "baseline_matched": baseline_matched,
            "candidate_matched": candidate_matched,
            "delta_matched": candidate_matched - baseline_matched,
            "baseline_held_out_matched": baseline_held_out,
            "candidate_held_out_matched": candidate_held_out,
            "delta_held_out_matched": (
                candidate_held_out - baseline_held_out
            ),
            "candidate_summary": summary,
        }
    return comparisons


def execute(
    plan_path: Path,
    allow_ollama: bool,
    candidate_only: bool = False,
) -> int:
    """Run one prepared, explicitly authorized paired Ollama benchmark."""
    if not allow_ollama:
        raise ValueError(
            "Ollama access requires the explicit --allow-ollama flag."
        )
    plan = load_plan(plan_path)
    modelfile = Path(str(plan["modelfile"]))
    create = subprocess.run(
        [
            "ollama",
            "create",
            CANDIDATE_MODEL,
            "-f",
            str(modelfile),
        ],
        check=False,
    )
    if create.returncode != 0:
        return create.returncode

    runs = plan.get("runs")
    if not isinstance(runs, list):
        raise ValueError("Benchmark plan runs must be an array.")
    candidate_summaries: dict[str, JsonObject] = {}
    for raw_run in runs:
        run = json_object(raw_run, "Benchmark run")
        config_keys = (
            ("candidate_config",)
            if candidate_only
            else ("baseline_config", "candidate_config")
        )
        for config_key in config_keys:
            config_path = Path(str(run[config_key]))
            summary = run_role_manifest(config_path)
            if config_key == "candidate_config":
                profile = str(run["profile"])
                candidate_summaries[profile] = summary
    result_path = plan_path.expanduser().resolve().with_name(
        "benchmark-results.json"
    )
    write_json(
        result_path,
        {
            "schema_version": 1,
            "plan": str(plan_path.expanduser().resolve()),
            "candidate_model": plan["candidate_model"],
            "comparisons": benchmark_comparison(
                plan,
                candidate_summaries,
            ),
        },
    )
    print(f"Benchmark comparison: {result_path}")
    return 0


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse benchmark preparation and execution arguments."""
    parser = argparse.ArgumentParser(
        description=(
            "Prepare or execute a Phase 0 Ollama post-training benchmark."
        ),
    )
    subparsers = parser.add_subparsers(dest="action", required=True)
    prepare_parser = subparsers.add_parser("prepare")
    prepare_parser.add_argument(
        "--output-root",
        type=Path,
        default=DEFAULT_OUTPUT_ROOT,
    )
    prepare_parser.add_argument(
        "--merged-gguf",
        type=Path,
    )
    execute_parser = subparsers.add_parser("execute")
    execute_parser.add_argument("plan", type=Path)
    execute_parser.add_argument("--allow-ollama", action="store_true")
    execute_parser.add_argument("--candidate-only", action="store_true")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Prepare or execute the Phase 0 benchmark."""
    args = parse_args(argv)
    try:
        if args.action == "prepare":
            prepared = prepare(args.output_root, args.merged_gguf)
            print(f"Prepared benchmark plan: {prepared.plan}")
            print(f"Adapter directory: {prepared.adapter_directory}")
            print(f"Modelfile: {prepared.modelfile}")
            return 0
        return execute(
            args.plan,
            args.allow_ollama,
            args.candidate_only,
        )
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
