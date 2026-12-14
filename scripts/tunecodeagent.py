#!/usr/bin/env python3
"""Run tiny prompt-variant benchmarks for the local code agent."""

from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Callable, Sequence, cast


SCRIPT_DIRECTORY = Path(__file__).resolve().parent
CODE_AGENT_PATH = SCRIPT_DIRECTORY / "code-agent.py"
DEFAULT_SUITE = (
    SCRIPT_DIRECTORY.parent / "data" / "code-agent-tiny.jsonl"
)

module_spec = importlib.util.spec_from_file_location(
    "code_agent_benchmark_module",
    str(CODE_AGENT_PATH),
)
if module_spec is None or module_spec.loader is None:
    raise RuntimeError("Could not load code-agent.py for benchmarks.")
code_agent_module = importlib.util.module_from_spec(module_spec)
sys.modules[module_spec.name] = code_agent_module
module_spec.loader.exec_module(code_agent_module)
namespace = code_agent_module.__dict__

generate_with_ollama = cast(
    Callable[..., dict[str, object]],
    namespace["generate_with_ollama"],
)


def load_suite(path: Path) -> list[dict[str, object]]:
    """Load a JSON Lines benchmark suite and validate its shape."""
    suite: list[dict[str, object]] = []
    with path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON at {path}:{line_number}: {exc}"
                ) from exc
            if not isinstance(item, dict):
                raise ValueError(
                    f"Suite item at {path}:{line_number} is not an object."
                )
            required = (
                "id",
                "profile",
                "language",
                "runtime",
                "prompt",
                "checks",
            )
            if any(name not in item for name in required):
                raise ValueError(
                    f"Suite item at {path}:{line_number} is incomplete."
                )
            if not isinstance(item["checks"], list):
                raise ValueError(
                    f"Suite checks at {path}:{line_number} must be an array."
                )
            suite.append(item)
    if not suite:
        raise ValueError(f"Benchmark suite is empty: {path}")
    return suite


def check_javascript_syntax(code: str) -> bool:
    """Check JavaScript syntax with Node's module parser."""
    try:
        completed = subprocess.run(
            [
                "node",
                "--input-type=module",
                "--check",
                "-",
            ],
            input=code,
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return completed.returncode == 0


def check_python_syntax(code: str) -> bool:
    """Check Python syntax without executing it."""
    try:
        compile(code, "<code-agent>", "exec")
    except (SyntaxError, ValueError):
        return False
    return True


def check_cpp_syntax(code: str) -> bool:
    """Check C++ syntax with g++ without linking or running."""
    try:
        completed = subprocess.run(
            ["g++", "-std=c++17", "-x", "c++", "-fsyntax-only", "-"],
            input=code,
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return completed.returncode == 0


def check_output(
    item: dict[str, object],
    code: str,
) -> tuple[bool, list[str]]:
    """Apply expected-text and syntax checks to one model response."""
    misses: list[str] = []
    lower_code = code.lower()
    raw_checks = item["checks"]
    if not isinstance(raw_checks, list):
        return False, ["invalid-checks"]
    for check in raw_checks:
        if not isinstance(check, str):
            misses.append("invalid-check")
            continue
        if check.lower() not in lower_code:
            misses.append(check)

    language = str(item["language"]).lower()
    syntax_ok = True
    if "javascript" in language or "html" in language:
        if "javascript" in language:
            syntax_ok = check_javascript_syntax(code)
    elif "c++" in language:
        syntax_ok = check_cpp_syntax(code)
    elif "python" in language:
        syntax_ok = check_python_syntax(code)

    if not syntax_ok:
        misses.append("syntax")
    return not misses, misses


def run_variant(
    suite: list[dict[str, object]],
    variant: str,
    model: str,
    ollama_url: str,
) -> list[dict[str, object]]:
    """Run every suite item once for one prompt variant."""
    rows: list[dict[str, object]] = []
    for item in suite:
        started = time.perf_counter()
        num_predict = item.get("num_predict")
        if not isinstance(num_predict, int) or num_predict <= 0:
            num_predict = 128
        try:
            result = generate_with_ollama(
                model=model,
                prompt=str(item["prompt"]),
                language=str(item["language"]),
                runtime=str(item["runtime"]),
                ollama_url=ollama_url,
                num_ctx=2048,
                num_predict=num_predict,
                temperature=0.05,
                top_p=0.9,
                prompt_variant=(
                    "minimal"
                    if variant in ("family", "hybrid")
                    else variant
                ),
                prompt_profile=(
                    str(item["profile"])
                    if variant == "family"
                    else (
                        "html-css"
                        if (
                            variant == "hybrid"
                            and str(item["profile"]) == "html-css"
                        )
                        else "auto"
                    )
                ),
            )
            code = str(result["code"])
            passed, misses = check_output(item, code)
            status = "pass" if passed else "fail"
        except Exception as exc:
            code = ""
            misses = [type(exc).__name__]
            status = "error"
            result = {}
        elapsed = time.perf_counter() - started
        eval_count = result.get("eval_count")
        eval_duration = result.get("eval_duration")
        tokens_per_second = None
        if (
            isinstance(eval_count, int)
            and isinstance(eval_duration, (int, float))
            and eval_duration > 0
        ):
            tokens_per_second = round(
                eval_count / (eval_duration / 1_000_000_000),
                2,
            )
        rows.append({
            "id": item["id"],
            "variant": variant,
            "status": status,
            "misses": misses,
            "elapsed_seconds": round(elapsed, 2),
            "eval_count": eval_count,
            "prompt_eval_count": result.get("prompt_eval_count"),
            "tokens_per_second": tokens_per_second,
            "total_duration_ns": result.get("total_duration"),
        })
    return rows


def summarize(rows: list[dict[str, object]]) -> dict[str, object]:
    """Summarize pass rate and throughput for one variant."""
    passed = sum(
        1
        for row in rows
        if row["status"] == "pass"
    )
    rates: list[float] = []
    elapsed_values: list[float] = []
    for row in rows:
        rate = row["tokens_per_second"]
        if isinstance(rate, (int, float)):
            rates.append(float(rate))
        elapsed = row["elapsed_seconds"]
        if isinstance(elapsed, (int, float)):
            elapsed_values.append(float(elapsed))
    return {
        "passed": passed,
        "total": len(rows),
        "pass_rate": round(passed / len(rows), 3),
        "median_tokens_per_second": (
            sorted(rates)[len(rates) // 2]
            if rates
            else None
        ),
        "median_elapsed_seconds": (
            sorted(elapsed_values)[len(elapsed_values) // 2]
            if elapsed_values
            else None
        ),
    }


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse benchmark runner arguments."""
    parser = argparse.ArgumentParser(
        description="Benchmark small code-agent prompts.",
    )
    parser.add_argument(
        "--suite",
        type=Path,
        default=DEFAULT_SUITE,
    )
    parser.add_argument(
        "--variant",
        choices=("baseline", "compact", "minimal", "family", "hybrid", "all"),
        default="all",
    )
    parser.add_argument(
        "--model",
        default=(
            "hf.co/sylvester-francis/"
            "typescript-slm-1.5b-full:Q4_K_M"
        ),
    )
    parser.add_argument(
        "--ollama-url",
        default="http://127.0.0.1:11434",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the selected prompt variants and print JSON."""
    args = parse_args(argv)
    try:
        suite = load_suite(args.suite)
        variants = (
            ["baseline", "compact", "minimal", "family", "hybrid"]
            if args.variant == "all"
            else [args.variant]
        )
        report: dict[str, object] = {
            "model": args.model,
            "suite": str(args.suite),
            "variants": {},
        }
        for variant in variants:
            rows = run_variant(
                suite=suite,
                variant=variant,
                model=args.model,
                ollama_url=args.ollama_url,
            )
            variants_report = cast(
                dict[str, object],
                report["variants"],
            )
            variants_report[variant] = {
                "summary": summarize(rows),
                "rows": rows,
            }
            print(
                json.dumps({
                    "model": args.model,
                    "variant": variant,
                    "summary": summarize(rows),
                    "rows": rows,
                }, indent=2),
                flush=True,
            )
        return 0
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
