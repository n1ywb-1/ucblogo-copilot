#!/usr/bin/env python3
"""Retry local code generation until a strict gate accepts one response."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence, TypeAlias


SCRIPT_DIRECTORY = Path(__file__).resolve().parent
DEFAULT_GENERATOR = SCRIPT_DIRECTORY / "code-agent.py"
DEFAULT_GATE = SCRIPT_DIRECTORY / "checkhashing.py"
DEFAULT_JSON_GATE = SCRIPT_DIRECTORY / "checkjsonhelper.py"
DEFAULT_URL_GATE = SCRIPT_DIRECTORY / "checkollamaurl.py"
DEFAULT_MODEL = (
    "hf.co/sylvester-francis/"
    "typescript-slm-1.5b-full:Q4_K_M"
)
DEFAULT_TELEMETRY = (
    SCRIPT_DIRECTORY.parent / "data" / "code-agent-gate-telemetry.jsonl"
)
JsonObject: TypeAlias = dict[str, object]


class GateRunError(RuntimeError):
    """All local generation attempts failed the configured gate."""


@dataclass(frozen=True)
class GateRunResult:
    """One accepted generation result."""

    attempt: int
    output_length: int


def select_gate(kind: str) -> Path:
    """Return the strict gate for one generated task family."""
    if kind == "object":
        return DEFAULT_JSON_GATE
    if kind == "ollama-url":
        return DEFAULT_URL_GATE
    return DEFAULT_GATE


def utc_now() -> str:
    """Return a UTC timestamp suitable for telemetry."""
    return datetime.now(timezone.utc).isoformat()


def append_telemetry(path: Path, record: JsonObject) -> None:
    """Append and sync one metadata-only JSONL record."""
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = (
        json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n"
    ).encode("utf-8")
    with path.open("ab") as handle:
        handle.write(encoded)
        handle.flush()
        os.fsync(handle.fileno())


def atomic_write_text(path: Path, text: str) -> None:
    """Atomically publish UTF-8 text and sync it before replacement."""
    path.parent.mkdir(parents=True, exist_ok=True)
    file_descriptor, temporary_name = tempfile.mkstemp(
        dir=path.parent,
        prefix=f".{path.name}.",
    )
    temporary_path = Path(temporary_name)
    try:
        with os.fdopen(file_descriptor, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        temporary_path.replace(path)
        directory_descriptor = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory_descriptor)
        finally:
            os.close(directory_descriptor)
    except BaseException:
        if temporary_path.exists():
            temporary_path.unlink()
        raise


def gate_failure_category(stderr: str) -> str:
    """Map fixed gate failures to safe categories without recording output."""
    node_types_marker = "Snippet top-level AST:"
    if node_types_marker in stderr:
        node_types = (
            stderr.split(node_types_marker, 1)[1]
            .split(".", 1)[0]
            .strip()
        )
        if (
            node_types == "empty"
            or all(
                name.isidentifier()
                and name[0].isupper()
                for name in node_types.split("+")
            )
        ):
            return f"structure:{node_types}"
    expression_marker = "Return expression category:"
    if expression_marker in stderr:
        category = (
            stderr.split(expression_marker, 1)[1]
            .split(".", 1)[0]
            .strip()
        )
        if category in {"delegated", "direct_sha256", "other"}:
            return f"expression:{category}"
    markers = (
        ("Syntax error:", "syntax"),
        ("Snippet must contain exactly one function.", "structure"),
        ("Function must be named", "function_name"),
        ("Function must be undecorated", "signature"),
        ("Function must not have decorators.", "signature"),
        ("Return annotation must", "return_annotation"),
        ("Function must return dict[str, object].", "return_annotation"),
        ("Function must have one simple argument.", "argument_shape"),
        ("Function must have two simple arguments.", "argument_shape"),
        ("Function arguments are incorrect.", "argument_shape"),
        ("Function argument annotations are incorrect.", "argument_type"),
        ("Function argument annotation is incorrect.", "argument_type"),
        ("Function body must contain one return.", "body_shape"),
        ("Function body must contain a guard and return.", "body_shape"),
        ("Function must begin with a dict guard.", "guard_shape"),
        ("Guard must raise one ValueError.", "guard_shape"),
        ("Guard must raise ValueError.", "guard_shape"),
        ("Guard must not have an else branch.", "guard_shape"),
        ("Function must return a normalized dictionary.",
         "return_expression"),
        ("Function must return a dictionary comprehension.",
         "return_expression"),
        ("Function must return a value.", "missing_value"),
        ("Return expression does not match", "expression"),
        ("Valid dictionary behavior is incorrect.", "behavior:valid_object"),
        ("ValueError message is incorrect.", "behavior:error_message"),
        ("Non-dict input was accepted.", "behavior:invalid_object"),
        ("Behavior returned", "behavior"),
    )
    for marker, category in markers:
        if marker in stderr:
            return category
    return "gate_protocol"


def build_attempt_prompt(
    prompt: str,
    *,
    attempt: int,
    previous_category: str | None,
) -> str:
    """Vary one bounded prompt within a three-attempt cycle."""
    if attempt <= 0:
        raise ValueError("attempt must be positive.")
    position = (attempt - 1) % 3
    if position == 0:
        return prompt
    if position == 1:
        return (
            f"{prompt}\n"
            "Use the simplest direct implementation and no extra code."
        )
    category = previous_category or "unknown"
    return (
        f"{prompt}\n"
        f"The previous attempt failed the local gate category {category}. "
        "Correct the output format and emit only the requested function."
    )


def run_trials(
    *,
    generator_command: list[str],
    gate_command: list[str],
    kind: str,
    model: str,
    language: str,
    runtime: str,
    prompt_variant: str,
    prompt_profile: str,
    prompt: str,
    max_attempts: int,
    telemetry_path: Path,
    accepted_output: Path,
    timeout_seconds: int = 180,
) -> GateRunResult:
    """Run generation and gating until one response is accepted."""
    if max_attempts <= 0:
        raise ValueError("max_attempts must be positive.")
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be positive.")
    if accepted_output.exists() or accepted_output.is_symlink():
        if accepted_output.is_dir() and not accepted_output.is_symlink():
            raise ValueError("accepted_output must not be a directory.")
        try:
            accepted_output.unlink()
        except OSError as exc:
            raise GateRunError(
                "could not remove stale accepted output"
            ) from exc
    prompt_sha256 = hashlib.sha256(
        prompt.encode("utf-8"),
    ).hexdigest()
    previous_category: str | None = None

    for attempt in range(1, max_attempts + 1):
        started_at = utc_now()
        started = time.perf_counter()
        attempt_prompt = build_attempt_prompt(
            prompt,
            attempt=attempt,
            previous_category=previous_category,
        )
        record: JsonObject = {
            "schema_version": 1,
            "started_at": started_at,
            "kind": kind,
            "attempt": attempt,
            "max_attempts": max_attempts,
            "model": model,
            "language": language,
            "runtime": runtime,
            "prompt_variant": prompt_variant,
            "prompt_profile": prompt_profile,
            "prompt_length": len(attempt_prompt),
            "prompt_sha256": prompt_sha256,
            "attempt_prompt_sha256": hashlib.sha256(
                attempt_prompt.encode("utf-8"),
            ).hexdigest(),
            "prompt_cycle": (attempt - 1) // 3 + 1,
            "prompt_cycle_attempt": (attempt - 1) % 3 + 1,
            "timeout_seconds": timeout_seconds,
        }
        try:
            generated = subprocess.run(
                [*generator_command, attempt_prompt],
                capture_output=True,
                text=True,
                check=False,
                timeout=timeout_seconds,
            )
        except subprocess.TimeoutExpired:
            record.update({
                "generator_result": "timeout",
                "failure_category": "generator_timeout",
                "gate_result": "skipped",
            })
        except OSError:
            record.update({
                "generator_result": "error",
                "failure_category": "generator_launch",
                "gate_result": "skipped",
            })
        else:
            record.update({
                "generator_result": (
                    "passed"
                    if generated.returncode == 0
                    else "failed"
                ),
                "generator_exit_code": generated.returncode,
                "output_length": len(generated.stdout),
            })
            if generated.returncode != 0:
                record.update({
                    "failure_category": "generator_exit",
                    "gate_result": "skipped",
                })
            else:
                gate_args = (
                    gate_command
                    if kind in {"object", "ollama-url"}
                    else [*gate_command, kind]
                )
                try:
                    gated = subprocess.run(
                        gate_args,
                        input=generated.stdout,
                        capture_output=True,
                        text=True,
                        check=False,
                        timeout=timeout_seconds,
                    )
                except subprocess.TimeoutExpired:
                    record.update({
                        "gate_result": "timeout",
                        "failure_category": "gate_timeout",
                    })
                except OSError:
                    record.update({
                        "gate_result": "error",
                        "failure_category": "gate_launch",
                    })
                else:
                    record.update({
                        "gate_result": (
                            "passed"
                            if gated.returncode == 0
                            else "failed"
                        ),
                        "gate_exit_code": gated.returncode,
                    })
                    if gated.returncode == 0:
                        record["failure_category"] = None
                    else:
                        record["failure_category"] = gate_failure_category(
                            gated.stderr,
                        )
        record["finished_at"] = utc_now()
        record["elapsed_ms"] = round(
            (time.perf_counter() - started) * 1000,
        )
        failure_category = record.get("failure_category")
        previous_category = (
            failure_category
            if isinstance(failure_category, str)
            else None
        )
        if record.get("gate_result") == "passed":
            try:
                atomic_write_text(accepted_output, generated.stdout)
            except OSError as exc:
                record.update({
                    "gate_result": "write_error",
                    "failure_category": "accepted_output_write",
                })
                append_telemetry(telemetry_path, record)
                raise GateRunError(
                    "could not publish accepted output"
                ) from exc
            append_telemetry(telemetry_path, record)
            return GateRunResult(
                attempt=attempt,
                output_length=len(generated.stdout),
            )
        append_telemetry(telemetry_path, record)

    raise GateRunError(
        f"No generated response passed the gate after {max_attempts} attempts."
    )


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse gated generation and retry arguments."""
    parser = argparse.ArgumentParser(
        description="Retry local code generation behind a strict gate.",
    )
    parser.add_argument(
        "kind",
        choices=("bytes", "text", "file", "object", "ollama-url"),
    )
    parser.add_argument(
        "accepted_output",
        type=Path,
    )
    parser.add_argument("prompt")
    parser.add_argument("--language", default="Python")
    parser.add_argument("--runtime", default="CPython")
    parser.add_argument(
        "--prompt-variant",
        choices=("baseline", "compact", "minimal", "hybrid"),
        default="minimal",
    )
    parser.add_argument(
        "--prompt-profile",
        choices=("auto", "browser-esm", "dom-aria", "node-cjs",
                 "web-component", "html-css", "cpp", "python", "generic"),
        default="generic",
    )
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--attempts", type=int, default=10)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument(
        "--telemetry",
        type=Path,
        default=DEFAULT_TELEMETRY,
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the gated local retry loop."""
    args = parse_args(argv)
    generator_command = [
        sys.executable,
        str(DEFAULT_GENERATOR),
        "--language",
        args.language,
        "--runtime",
        args.runtime,
        "--prompt-variant",
        args.prompt_variant,
        "--prompt-profile",
        args.prompt_profile,
        "--model",
        args.model,
    ]
    try:
        result = run_trials(
            generator_command=generator_command,
            gate_command=[sys.executable, str(select_gate(args.kind))],
            kind=args.kind,
            model=args.model,
            language=args.language,
            runtime=args.runtime,
            prompt_variant=args.prompt_variant,
            prompt_profile=args.prompt_profile,
            prompt=args.prompt,
            max_attempts=args.attempts,
            telemetry_path=args.telemetry,
            accepted_output=args.accepted_output,
            timeout_seconds=args.timeout,
        )
    except (GateRunError, OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(
        f"PASS: attempt {result.attempt}, "
        f"accepted {result.output_length} characters "
        f"at {args.accepted_output}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
