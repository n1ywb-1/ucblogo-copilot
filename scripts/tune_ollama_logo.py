#!/usr/bin/env python3
"""Drive repeatable 4B Ollama baselines through the UCBLogo agent."""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence, TypeAlias


MODEL = "hf.co/unsloth/Qwen3.5-4B-GGUF:UD-Q4_K_XL"
PROMPT = "print hello world"
OLLAMA_URL = "http://127.0.0.1:11434"
LEDGER_SCHEMA_VERSION = 1
JsonObject: TypeAlias = dict[str, object]


@dataclass(frozen=True)
class TuningConfig:
    """One hardware-tuning invocation."""

    model: str
    base_model: str
    num_thread: int | None
    prompt: str
    runs: int
    ollama_url: str
    output_root: Path
    dry_run: bool
    summarize_run: Path | None
    agent_path: Path
    temperature: float
    top_p: float
    num_ctx: int
    num_predict: int


def timestamp_slug() -> str:
    """Return a UTC timestamp suitable for a tuning directory name."""
    return datetime.datetime.now(datetime.timezone.utc).strftime(
        "%Y%m%dT%H%M%SZ"
    )


def as_object(value: object) -> JsonObject | None:
    """Return a JSON object if value has the expected shape."""
    if not isinstance(value, dict):
        return None
    return {str(key): item for key, item in value.items()}


def normalize_ollama_url(ollama_url: str) -> str:
    """Normalize an Ollama host without accepting credentials or a query."""
    candidate = ollama_url.strip().rstrip("/")
    if "://" not in candidate:
        candidate = f"http://{candidate}"
    parsed = urllib.parse.urlsplit(candidate)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Ollama URL must use HTTP or HTTPS.")
    if not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Ollama URL must include a valid host.")
    if parsed.query or parsed.fragment:
        raise ValueError("Ollama URL must not include a query or fragment.")
    if parsed.path not in {"", "/"}:
        raise ValueError("Ollama URL must be a host, not an API endpoint.")
    try:
        parsed.port
    except ValueError as exc:
        raise ValueError("Ollama URL includes an invalid port.") from exc
    path = parsed.path.rstrip("/")
    return urllib.parse.urlunsplit(
        (parsed.scheme, parsed.netloc, path, "", "")
    )


def ollama_environment(ollama_url: str) -> dict[str, str]:
    """Build an Ollama CLI environment for one host."""
    environment = os.environ.copy()
    environment["OLLAMA_HOST"] = normalize_ollama_url(ollama_url)
    return environment


def run_command(
    arguments: Sequence[str],
    *,
    ollama_url: str | None = None,
    timeout_seconds: int = 30,
    capture_output: bool = True,
) -> subprocess.CompletedProcess[str]:
    """Run one argument-bound subprocess with an optional Ollama host."""
    environment = os.environ.copy()
    if ollama_url is not None:
        environment = ollama_environment(ollama_url)
    return subprocess.run(
        list(arguments),
        check=False,
        capture_output=capture_output,
        text=True,
        timeout=timeout_seconds,
        env=environment,
    )


def fetch_loaded_models(ollama_url: str) -> list[JsonObject]:
    """Fetch loaded model records from Ollama `/api/ps`."""
    normalized = normalize_ollama_url(ollama_url)
    parsed = urllib.parse.urlsplit(normalized)
    ps_url = urllib.parse.urlunsplit(
        (parsed.scheme, parsed.netloc, "/api/ps", "", "")
    )
    request = urllib.request.Request(
        ps_url,
        headers={"Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=5.0) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (
        urllib.error.URLError,
        urllib.error.HTTPError,
        TimeoutError,
        json.JSONDecodeError,
        UnicodeDecodeError,
    ) as exc:
        raise RuntimeError(f"Could not query Ollama at {ps_url}: {exc}") from exc

    payload_object = as_object(payload)
    if payload_object is None:
        raise RuntimeError("Ollama `/api/ps` returned a non-object response.")
    raw_models = payload_object.get("models")
    if not isinstance(raw_models, list):
        raise RuntimeError("Ollama `/api/ps` returned no model list.")

    models: list[JsonObject] = []
    for raw_model in raw_models:
        model = as_object(raw_model)
        if model is not None:
            models.append(model)
    return models


def loaded_model_names(ollama_url: str) -> list[str]:
    """Return names of models currently loaded by Ollama."""
    names: list[str] = []
    for model in fetch_loaded_models(ollama_url):
        name = model.get("name")
        if isinstance(name, str) and name:
            names.append(name)
    return names


def unload_loaded_models(ollama_url: str) -> list[str]:
    """Stop every loaded model and verify that Ollama has none loaded."""
    stopped: list[str] = []
    for name in loaded_model_names(ollama_url):
        result = run_command(
            ["ollama", "stop", name],
            ollama_url=ollama_url,
            timeout_seconds=60,
        )
        if result.returncode != 0:
            raise RuntimeError(
                f"Could not unload {name}: {result.stderr.strip()}"
            )
        stopped.append(name)

    remaining = loaded_model_names(ollama_url)
    if remaining:
        raise RuntimeError(
            "Ollama still has loaded models after unload: "
            + ", ".join(remaining)
        )
    return stopped


def read_memory_snapshot() -> JsonObject:
    """Read host memory and cgroup limits."""
    snapshot: JsonObject = {}
    try:
        meminfo = Path("/proc/meminfo").read_text(encoding="utf-8")
        snapshot["meminfo"] = meminfo
    except OSError as exc:
        snapshot["meminfo_error"] = str(exc)

    cgroup_memory = Path("/sys/fs/cgroup/memory.max")
    try:
        snapshot["cgroup_memory_max"] = cgroup_memory.read_text(
            encoding="utf-8"
        ).strip()
    except OSError:
        snapshot["cgroup_memory_max"] = None
    return snapshot


def snapshot_hardware() -> JsonObject:
    """Snapshot CPU, memory, platform, and accelerator evidence."""
    snapshot: JsonObject = {
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "memory": read_memory_snapshot(),
    }
    lscpu = run_command(["lscpu"], timeout_seconds=10)
    snapshot["lscpu"] = lscpu.stdout if lscpu.returncode == 0 else lscpu.stderr

    lspci = run_command(
        ["lspci", "-nn"],
        timeout_seconds=10,
    )
    if lspci.returncode == 0:
        graphics = [
            line
            for line in lspci.stdout.splitlines()
            if "vga" in line.lower()
            or "3d" in line.lower()
            or "display" in line.lower()
        ]
        snapshot["graphics_devices"] = graphics
    else:
        snapshot["graphics_devices"] = []
    return snapshot


def sha256_text(text: str) -> str:
    """Hash text without changing its bytes."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def snapshot_ollama(config: TuningConfig) -> JsonObject:
    """Snapshot Ollama version, service environment, and 4B model metadata."""
    version = run_command(
        ["ollama", "--version"],
        ollama_url=config.ollama_url,
        timeout_seconds=10,
    )
    modelfile = run_command(
        ["ollama", "show", "--modelfile", config.model],
        ollama_url=config.ollama_url,
        timeout_seconds=30,
    )
    parameters = run_command(
        ["ollama", "show", "--parameters", config.model],
        ollama_url=config.ollama_url,
        timeout_seconds=30,
    )
    systemd = run_command(
        ["systemctl", "cat", "ollama.service"],
        timeout_seconds=10,
    )
    override = run_command(
        [
            "systemctl",
            "show",
            "ollama.service",
            "-p",
            "Environment",
        ],
        timeout_seconds=10,
    )
    modelfile_text = modelfile.stdout
    return {
        "ollama_version": version.stdout.strip(),
        "model_modelfile": modelfile_text,
        "model_modelfile_sha256": sha256_text(modelfile_text),
        "model_parameters": parameters.stdout.strip(),
        "systemd_unit": systemd.stdout,
        "systemd_environment": override.stdout.strip(),
        "loaded_models": fetch_loaded_models(config.ollama_url),
    }


def append_jsonl(path: Path, record: JsonObject) -> None:
    """Append one JSON object to a stable tuning ledger."""
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8")
    with path.open("ab") as handle:
        handle.write(encoded)
        handle.flush()
        os.fsync(handle.fileno())


def build_agent_command(
    config: TuningConfig,
    run_directory: Path,
    run_number: int,
) -> tuple[list[str], Path, Path]:
    """Build the existing Logo-agent command for one baseline run."""
    trajectory_file = (
        run_directory / "trajectories" / f"run-{run_number:03d}.jsonl"
    )
    chat_directory = run_directory / "chats"
    command = [
        sys.executable,
        str(config.agent_path),
        "--model",
        config.model,
        "--ollama-api",
        "generate",
        "--no-persistent-logo",
        "--verbosity",
        "source",
        "--prompt",
        config.prompt,
        "--ollama-url",
        config.ollama_url,
        "--trajectory-file",
        str(trajectory_file),
        "--dataset-tag",
        "ollama-4b-baseline",
        "--agent-version",
        "ollama-4b-tuning-v1",
        "--chat-log-dir",
        str(chat_directory),
        "--no-history",
        "--temperature",
        str(config.temperature),
        "--top-p",
        str(config.top_p),
        "--num-ctx",
        str(config.num_ctx),
        "--num-predict",
        str(config.num_predict),
    ]
    return command, trajectory_file, chat_directory


def markdown_value(value: object) -> str:
    """Format one JSON value for a Markdown baseline table."""
    if value is None:
        return "-"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, (int, float)):
        return str(value)
    text = str(value).replace("|", "\\|").replace("\n", " ")
    return text if text else "-"


def parse_chat_stats(chat_directory: Path) -> JsonObject:
    """Read Ollama counters from the Logo agent's existing chat logs."""
    stats: JsonObject = {}
    chat_paths = (
        sorted(chat_directory.glob("*.md"))
        if chat_directory.is_dir()
        else [chat_directory]
    )
    for chat_path in chat_paths:
        text = chat_path.read_text(encoding="utf-8")
        for key in (
            "wall_latency_seconds",
            "prompt_eval_count",
            "eval_count",
            "load_duration",
            "prompt_eval_duration",
            "eval_duration",
            "total_duration",
        ):
            match = re.search(
                rf"(?m)^{re.escape(key)}:\s*([0-9]+(?:\.[0-9]+)?)$",
                text,
            )
            if match is not None:
                raw = match.group(1)
                stats[key] = (
                    float(raw)
                    if "." in raw
                    else int(raw)
                )
    return stats


def write_summary(run_directory: Path, config: TuningConfig) -> Path:
    """Summarize 4B baseline evidence from existing agent-owned logs."""
    ledger_path = run_directory / "tuning-ledger.jsonl"
    ledger_records: list[JsonObject] = []
    if ledger_path.is_file():
        for line in ledger_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                record = json.loads(line)
                record_object = as_object(record)
                if record_object is not None:
                    ledger_records.append(record_object)

    summary_model = config.model
    summary_base_model = config.base_model
    summary_num_thread = config.num_thread
    tuning_started = [
        record
        for record in ledger_records
        if record.get("event") == "tuning_started"
    ]
    if tuning_started:
        started = tuning_started[0]
        model_value = started.get("model")
        base_model_value = started.get("base_model")
        num_thread_value = started.get("num_thread")
        if isinstance(model_value, str):
            summary_model = model_value
        if isinstance(base_model_value, str):
            summary_base_model = base_model_value
        if isinstance(num_thread_value, int):
            summary_num_thread = num_thread_value

    summary_lines = [
        "# Ollama 4B Baseline",
        "",
        f"- Model: `{summary_model}`",
        f"- Base model: `{summary_base_model}`",
        (
            f"- num_thread: `{summary_num_thread}`"
            if summary_num_thread is not None
            else "- num_thread: baseline/default"
        ),
        f"- Prompt: `{config.prompt}`",
        "- API: `/api/generate`",
        f"- Temperature: `{config.temperature}`",
        f"- Top-p: `{config.top_p}`",
        f"- num_ctx: `{config.num_ctx}`",
        f"- num_predict: `{config.num_predict}`",
        f"- Planned runs: `{config.runs}`",
        "",
        "| Run | Wall (s) | Agent return | Status | Final stdout | "
        "Prompt tokens | Output tokens | Trajectory | Chat |",
        "|---:|---:|---:|---|---|---:|---:|---|---|",
    ]

    run_records = [
        record
        for record in ledger_records
        if record.get("event") == "baseline_run"
    ]
    if not run_records:
        for run_number in range(1, config.runs + 1):
            summary_lines.append(
                f"| {run_number} | - | - | planned | - | - | - | - | - |"
            )
    else:
        for run_record in run_records:
            ledger_run_number = run_record.get("run_number")
            if not isinstance(ledger_run_number, int):
                continue
            trajectory_path = run_record.get("trajectory_path")
            chat_directory = run_record.get("chat_log_directory")

            status = "-"
            final_stdout = "-"
            if isinstance(trajectory_path, str):
                trajectory = Path(trajectory_path)
                if trajectory.is_file():
                    records = [
                        as_object(json.loads(line))
                        for line in trajectory.read_text(
                            encoding="utf-8"
                        ).splitlines()
                        if line.strip()
                    ]
                    valid_records = [
                        record for record in records if record is not None
                    ]
                    if valid_records:
                        outcome = valid_records[-1].get("outcome")
                        outcome_object = as_object(outcome)
                        if outcome_object is not None:
                            status_value = outcome_object.get("status")
                            stdout_value = outcome_object.get("final_stdout")
                            status = (
                                str(status_value)
                                if isinstance(status_value, str)
                                else "-"
                            )
                            final_stdout = (
                                str(stdout_value)
                                if isinstance(stdout_value, str)
                                else "-"
                            )
                            final_stdout = (
                                final_stdout.replace("|", "\\|")
                                .replace("\n", " ")
                            )

            stats: JsonObject = {}
            chat_log_path = run_record.get("chat_log_path")
            if isinstance(chat_log_path, str):
                stats = parse_chat_stats(Path(chat_log_path))
            elif isinstance(chat_directory, str):
                chat_directory_path = Path(chat_directory)
                chat_paths = (
                    sorted(chat_directory_path.glob("*.md"))
                    if chat_directory_path.is_dir()
                    else []
                )
                if (
                    ledger_run_number > 0
                    and ledger_run_number <= len(chat_paths)
                ):
                    stats = parse_chat_stats(
                        chat_paths[ledger_run_number - 1]
                    )
            prompt_tokens = stats.get("prompt_eval_count")
            output_tokens = stats.get("eval_count")
            wall_latency = stats.get("wall_latency_seconds")
            wall_text = (
                f"{wall_latency:.3f}"
                if isinstance(wall_latency, float)
                else "-"
            )
            summary_lines.append(
                "| "
                + " | ".join(
                    (
                        str(ledger_run_number),
                        wall_text,
                        markdown_value(run_record.get("agent_returncode")),
                        status,
                        final_stdout,
                        markdown_value(prompt_tokens),
                        markdown_value(output_tokens),
                        (
                            f"`{trajectory_path}`"
                            if isinstance(trajectory_path, str)
                            else "-"
                        ),
                        (
                            f"`{chat_directory}`"
                            if isinstance(chat_directory, str)
                            else "-"
                        ),
                    )
                )
                + " |"
            )

    summary_lines.extend([
        "",
        "## Evidence",
        "",
        f"- Tuning ledger: `{ledger_path}`",
        f"- Snapshot: `{run_directory / 'snapshot.json'}`",
        "",
    ])
    summary_path = run_directory / "summary.md"
    summary_path.write_text(
        "\n".join(summary_lines),
        encoding="utf-8",
    )
    return summary_path


def parse_args(argv: Sequence[str] | None = None) -> TuningConfig:
    """Parse hardware-tuning command-line options."""
    parser = argparse.ArgumentParser(
        description="Run repeatable Ollama 4B baselines through the Logo agent.",
    )
    parser.add_argument(
        "--runs",
        type=int,
        default=3,
        help="Matched baseline runs (default: 3).",
    )
    parser.add_argument(
        "--output-root",
        type=Path,
        default=(
            Path(os.environ["WORK_ROOT"])
            if os.environ.get("WORK_ROOT")
            else Path.home() / "ucblogo-pipeline"
        ),
        help="Root directory for tuning evidence.",
    )
    parser.add_argument(
        "--ollama-url",
        default=OLLAMA_URL,
        help=f"Ollama host (default: {OLLAMA_URL}).",
    )
    parser.add_argument(
        "--agent-path",
        type=Path,
        default=Path(__file__).with_name("logo-agent.py"),
        help="Existing Logo-agent script.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Create the run directory and print the sequence without running.",
    )
    parser.add_argument(
        "--summarize-run",
        type=Path,
        default=None,
        help="Regenerate summary.md from an existing tuning run directory.",
    )
    parser.add_argument(
        "--base-model",
        default=MODEL,
        help=f"Source GGUF model (default: {MODEL}).",
    )
    parser.add_argument(
        "--num-thread",
        type=int,
        default=None,
        help="Create a derived model with an Ollama num_thread parameter.",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.05,
        help="Fixed baseline temperature (default: 0.05).",
    )
    parser.add_argument(
        "--top-p",
        type=float,
        default=0.9,
        help="Fixed baseline top-p (default: 0.9).",
    )
    parser.add_argument(
        "--num-ctx",
        type=int,
        default=8192,
        help="Fixed baseline context window (default: 8192).",
    )
    parser.add_argument(
        "--num-predict",
        type=int,
        default=512,
        help="Fixed baseline output token limit (default: 512).",
    )
    args = parser.parse_args(argv)
    if args.runs <= 0:
        parser.error("--runs must be greater than zero.")
    if not 0.0 <= args.temperature <= 2.0:
        parser.error("--temperature must be from 0.0 through 2.0.")
    if not 0.0 < args.top_p <= 1.0:
        parser.error("--top-p must be greater than 0.0 and at most 1.0.")
    if args.num_ctx <= 0:
        parser.error("--num-ctx must be greater than zero.")
    if args.num_predict <= 0:
        parser.error("--num-predict must be greater than zero.")
    if args.num_thread is not None and args.num_thread <= 0:
        parser.error("--num-thread must be greater than zero.")
    try:
        ollama_url = normalize_ollama_url(args.ollama_url)
    except ValueError as exc:
        parser.error(f"Invalid --ollama-url: {exc}")

    candidate_model = (
        f"ucblogo-4b-t{args.num_thread}"
        if args.num_thread is not None
        else MODEL
    )
    return TuningConfig(
        model=candidate_model,
        base_model=args.base_model,
        num_thread=args.num_thread,
        prompt=PROMPT,
        runs=args.runs,
        ollama_url=ollama_url,
        output_root=args.output_root,
        dry_run=args.dry_run,
        summarize_run=args.summarize_run,
        agent_path=args.agent_path.expanduser(),
        temperature=args.temperature,
        top_p=args.top_p,
        num_ctx=args.num_ctx,
        num_predict=args.num_predict,
    )


def create_thread_variant(
    config: TuningConfig,
    modelfile_path: Path,
) -> str:
    """Create one derived model that fixes Ollama num_thread."""
    if config.num_thread is None:
        return config.model
    modelfile_text = (
        f"FROM {config.base_model}\n"
        f"PARAMETER num_thread {config.num_thread}\n"
    )
    modelfile_path.write_text(modelfile_text, encoding="utf-8")
    result = run_command(
        [
            "ollama",
            "create",
            config.model,
            "--file",
            str(modelfile_path),
        ],
        ollama_url=config.ollama_url,
        timeout_seconds=300,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"Could not create {config.model}: {result.stderr.strip()}"
        )
    return modelfile_text


def run_baseline(config: TuningConfig) -> Path:
    """Run matched 4B baselines and append one tuning ledger."""
    run_directory = (
        config.output_root
        / "ollama-tuning"
        / f"{timestamp_slug()}-4b-baseline"
    )
    run_directory.mkdir(parents=True, exist_ok=True)
    ledger = run_directory / "tuning-ledger.jsonl"
    if config.num_thread is not None and not config.dry_run:
        create_thread_variant(
            config,
            run_directory / "Modelfile",
        )
    snapshot = {
        "hardware": snapshot_hardware(),
        "ollama": snapshot_ollama(config),
    }
    (run_directory / "snapshot.json").write_text(
        json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    append_jsonl(
        ledger,
        {
            "schema_version": LEDGER_SCHEMA_VERSION,
            "event": "tuning_started",
            "timestamp": datetime.datetime.now(
                datetime.timezone.utc
            ).isoformat(),
            "model": config.model,
            "prompt": config.prompt,
            "phase": "baseline",
            "runs": config.runs,
            "base_model": config.base_model,
            **(
                {"num_thread": config.num_thread}
                if config.num_thread is not None
                else {}
            ),
            "sampling": {
                "temperature": config.temperature,
                "top_p": config.top_p,
                "num_ctx": config.num_ctx,
                "num_predict": config.num_predict,
            },
            "snapshot_path": str(run_directory / "snapshot.json"),
            "dry_run": config.dry_run,
        },
    )

    if config.dry_run:
        for run_number in range(1, config.runs + 1):
            command, trajectory, chat_directory = build_agent_command(
                config,
                run_directory,
                run_number,
            )
            append_jsonl(
                ledger,
                {
                    "schema_version": LEDGER_SCHEMA_VERSION,
                    "event": "planned_run",
                    "timestamp": datetime.datetime.now(
                        datetime.timezone.utc
                    ).isoformat(),
                    "model": config.model,
                    "run_number": run_number,
                    "command": command,
                    "trajectory_path": str(trajectory),
                    "chat_log_directory": str(chat_directory),
                },
            )
        summary_path = write_summary(run_directory, config)
        append_jsonl(
            ledger,
            {
                "schema_version": LEDGER_SCHEMA_VERSION,
                "event": "summary_created",
                "timestamp": datetime.datetime.now(
                    datetime.timezone.utc
                ).isoformat(),
                "model": config.model,
                "summary_path": str(summary_path),
                "dry_run": True,
            },
        )
        return run_directory

    unload_loaded_models(config.ollama_url)
    for run_number in range(1, config.runs + 1):
        pre_loaded = fetch_loaded_models(config.ollama_url)
        command, trajectory, chat_directory = build_agent_command(
            config,
            run_directory,
            run_number,
        )
        chat_directory.mkdir(parents=True, exist_ok=True)
        chat_paths_before = {
            chat_path.resolve()
            for chat_path in chat_directory.glob("*.md")
        }
        started = time.perf_counter()
        result = run_command(
            command,
            ollama_url=config.ollama_url,
            timeout_seconds=600,
            capture_output=False,
        )
        wall_seconds = time.perf_counter() - started
        post_loaded = fetch_loaded_models(config.ollama_url)
        chat_paths_after = {
            chat_path.resolve()
            for chat_path in chat_directory.glob("*.md")
        }
        new_chat_paths = sorted(chat_paths_after - chat_paths_before)
        chat_log_path = new_chat_paths[0] if new_chat_paths else None
        append_jsonl(
            ledger,
            {
                "schema_version": LEDGER_SCHEMA_VERSION,
                "event": "baseline_run",
                "timestamp": datetime.datetime.now(
                    datetime.timezone.utc
                ).isoformat(),
                "model": config.model,
                "run_number": run_number,
                "prompt": config.prompt,
                "phase": "baseline",
                "wall_seconds": wall_seconds,
                "agent_returncode": result.returncode,
                "pre_loaded_models": pre_loaded,
                "post_loaded_models": post_loaded,
                "trajectory_path": str(trajectory),
                "chat_log_directory": str(chat_directory),
                **(
                    {"chat_log_path": str(chat_log_path)}
                    if chat_log_path is not None
                    else {}
                ),
                "command": command,
            },
        )
        unload_loaded_models(config.ollama_url)

    summary_path = write_summary(run_directory, config)
    append_jsonl(
        ledger,
        {
            "schema_version": LEDGER_SCHEMA_VERSION,
            "event": "tuning_finished",
            "timestamp": datetime.datetime.now(
                datetime.timezone.utc
            ).isoformat(),
            "model": config.model,
            "phase": "baseline",
            "runs_completed": config.runs,
            "ledger_path": str(ledger),
            "summary_path": str(summary_path),
        },
    )
    return run_directory


def main(argv: Sequence[str] | None = None) -> int:
    """Run 4B Ollama baseline tuning."""
    try:
        config = parse_args(argv)
        if config.summarize_run is not None:
            if not config.summarize_run.is_dir():
                raise RuntimeError(
                    f"Tuning run not found at {config.summarize_run}"
                )
            summary_path = write_summary(config.summarize_run, config)
            print(f"Ollama 4B tuning summary: {summary_path}")
            return 0
        if not config.agent_path.is_file():
            raise RuntimeError(
                f"Logo agent not found at {config.agent_path}"
            )
        run_directory = run_baseline(config)
        print(f"Ollama 4B tuning evidence: {run_directory}")
        return 0
    except (
        RuntimeError,
        subprocess.SubprocessError,
        OSError,
        ValueError,
    ) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
