#!/usr/bin/env python3
"""Export a verified PEFT adapter through a local llama.cpp GGUF pipeline."""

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


JsonObject: TypeAlias = dict[str, object]
DEFAULT_BASE_MODEL_ID = "unsloth/Qwen3.5-4B"
DEFAULT_QUANTIZATION = "Q4_K_M"
DEFAULT_ADAPTER_SHA256 = (
    "01179b27e335fa2cec5e6d63666ae9f6f5fbe61c046018afbed29f61932d2903"
)


@dataclass(frozen=True)
class ExportPaths:
    """Exact inputs and outputs for one local GGUF export."""

    adapter: Path
    base_gguf: Path
    adapter_gguf: Path
    merged_gguf: Path
    quantized_gguf: Path
    manifest: Path


def file_sha256(path: Path) -> str:
    """Return the SHA-256 digest of one existing file."""
    if not path.is_file():
        raise ValueError(f"Required file not found: {path}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def required_path(path: Path, label: str) -> Path:
    """Resolve and validate one required file or directory."""
    resolved = path.expanduser().resolve()
    if not resolved.exists():
        raise ValueError(f"{label} not found: {resolved}")
    return resolved


def export_paths(
    adapter_directory: Path,
    base_gguf: Path,
    output_directory: Path,
) -> ExportPaths:
    """Build exact output paths for one export."""
    adapter = required_path(adapter_directory, "Adapter directory")
    base = required_path(base_gguf, "Base GGUF")
    output = output_directory.expanduser().resolve()
    return ExportPaths(
        adapter=adapter,
        base_gguf=base,
        adapter_gguf=output / "adapter.gguf",
        merged_gguf=output / "merged-f16.gguf",
        quantized_gguf=output / "merged-q4_k_m.gguf",
        manifest=output / "export-manifest.json",
    )


def run_step(label: str, command: Sequence[str]) -> float:
    """Run one conversion step and return its wall-clock duration."""
    started = time.perf_counter()
    result = subprocess.run(list(command), check=False)
    elapsed = time.perf_counter() - started
    if result.returncode != 0:
        raise RuntimeError(f"{label} failed with exit code {result.returncode}.")
    return round(elapsed, 3)


def build_commands(
    paths: ExportPaths,
    llama_cpp_root: Path,
    python: Path,
    base_model_id: str,
    quantization: str,
) -> tuple[tuple[str, list[str]], ...]:
    """Build the exact single-worker conversion commands."""
    root = required_path(llama_cpp_root, "llama.cpp root")
    export_lora = root / "build" / "bin" / "llama-export-lora"
    quantize = root / "build" / "bin" / "llama-quantize"
    converter = root / "convert_lora_to_gguf.py"
    required_path(export_lora, "llama-export-lora")
    required_path(quantize, "llama-quantize")
    required_path(converter, "LoRA converter")
    required_path(python, "Python interpreter")
    return (
        (
            "convert_adapter",
            [
                str(python),
                str(converter),
                str(paths.adapter),
                "--outfile",
                str(paths.adapter_gguf),
                "--outtype",
                "f16",
                "--base-model-id",
                base_model_id,
            ],
        ),
        (
            "merge_adapter",
            [
                str(export_lora),
                "-m",
                str(paths.base_gguf),
                "--lora",
                str(paths.adapter_gguf),
                "-o",
                str(paths.merged_gguf),
                "-t",
                "1",
            ],
        ),
        (
            "quantize_model",
            [
                str(quantize),
                "--allow-requantize",
                str(paths.merged_gguf),
                str(paths.quantized_gguf),
                quantization,
                "1",
            ],
        ),
    )


def export(
    paths: ExportPaths,
    llama_cpp_root: Path,
    python: Path,
    expected_adapter_sha256: str,
    base_model_id: str,
    quantization: str,
    force: bool,
) -> JsonObject:
    """Run and hash one complete local LoRA-to-GGUF export."""
    adapter_model = paths.adapter / "adapter_model.safetensors"
    actual_adapter_sha256 = file_sha256(adapter_model)
    if actual_adapter_sha256 != expected_adapter_sha256:
        raise ValueError("Adapter model SHA-256 does not match expectation.")
    paths.manifest.parent.mkdir(parents=True, exist_ok=True)
    outputs = (
        paths.adapter_gguf,
        paths.merged_gguf,
        paths.quantized_gguf,
        paths.manifest,
    )
    existing = [str(path) for path in outputs if path.exists()]
    if existing and not force:
        raise ValueError(
            "Export outputs already exist; use --force: "
            + ", ".join(existing)
        )
    commands = build_commands(
        paths,
        llama_cpp_root,
        python,
        base_model_id,
        quantization,
    )
    durations: JsonObject = {}
    for label, command in commands:
        durations[label + "_seconds"] = run_step(label, command)
    manifest: JsonObject = {
        "schema_version": 1,
        "base_model_id": base_model_id,
        "base_gguf": str(paths.base_gguf),
        "base_gguf_sha256": file_sha256(paths.base_gguf),
        "adapter_directory": str(paths.adapter),
        "adapter_model_sha256": actual_adapter_sha256,
        "adapter_gguf": str(paths.adapter_gguf),
        "adapter_gguf_sha256": file_sha256(paths.adapter_gguf),
        "merged_gguf": str(paths.merged_gguf),
        "merged_gguf_sha256": file_sha256(paths.merged_gguf),
        "quantized_gguf": str(paths.quantized_gguf),
        "quantization": quantization,
        "quantized_gguf_sha256": file_sha256(paths.quantized_gguf),
        "worker_count": 1,
        "allow_requantize": True,
        "durations": durations,
    }
    paths.manifest.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return manifest


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse local LoRA-to-GGUF export arguments."""
    parser = argparse.ArgumentParser(
        description="Export one verified Phase 0 LoRA adapter to Ollama GGUF.",
    )
    parser.add_argument("--adapter-directory", type=Path, required=True)
    parser.add_argument("--base-gguf", type=Path, required=True)
    parser.add_argument("--output-directory", type=Path, required=True)
    parser.add_argument(
        "--llama-cpp-root",
        type=Path,
        required=True,
    )
    parser.add_argument(
        "--python",
        type=Path,
        default=Path(sys.executable),
    )
    parser.add_argument(
        "--expected-adapter-sha256",
        default=DEFAULT_ADAPTER_SHA256,
    )
    parser.add_argument(
        "--base-model-id",
        default=DEFAULT_BASE_MODEL_ID,
    )
    parser.add_argument(
        "--quantization",
        default=DEFAULT_QUANTIZATION,
    )
    parser.add_argument("--force", action="store_true")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Run one hardened local GGUF export."""
    args = parse_args(argv)
    try:
        paths = export_paths(
            args.adapter_directory,
            args.base_gguf,
            args.output_directory,
        )
        manifest = export(
            paths,
            args.llama_cpp_root,
            args.python,
            args.expected_adapter_sha256,
            args.base_model_id,
            args.quantization,
            args.force,
        )
        print(
            "Exported GGUF: "
            + str(manifest["quantized_gguf_sha256"])
            + " "
            + str(manifest["quantized_gguf"])
        )
        return 0
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
