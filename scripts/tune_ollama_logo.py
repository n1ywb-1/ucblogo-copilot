#!/usr/bin/env python3
"""Drive repeatable 4B Ollama baselines through the UCBLogo agent."""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import math
import os
import platform
import re
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Sequence, TypeAlias

SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from ollama_config import (  # noqa: E402
    ModelRequestSettings,
    build_composed_model_config,
    read_model_config,
    resolve_model_request_settings,
)


MODEL = "hf.co/unsloth/Qwen3.5-4B-GGUF:UD-Q4_K_XL"
PROMPT = "print hello world"
OLLAMA_URL = "http://127.0.0.1:11434"
LEDGER_SCHEMA_VERSION = 1
DEFAULT_MODEL_CONFIG_PATH = (
    Path(__file__).resolve().parent.parent
    / "config"
    / "ollama-model-settings.json"
)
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
    context_sweep: bool
    model_config_path: Path
    summarize_run: Path | None
    agent_path: Path
    temperature: float
    top_p: float
    num_ctx: int
    num_predict: int
    explicit_overrides: JsonObject = field(default_factory=dict)
    prompts_file: Path | None = None
    logo_binary: Path | None = None
    dataset_tag: str = "ollama-4b-baseline"
    agent_version: str = "ollama-4b-tuning-v1"
    run_name: str | None = None
    run_config_path: Path | None = None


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
        "--ollama-url",
        config.ollama_url,
        "--model-config",
        str(config.model_config_path),
        "--trajectory-file",
        str(trajectory_file),
        "--dataset-tag",
        config.dataset_tag,
        "--agent-version",
        config.agent_version,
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
    if config.prompts_file is not None:
        command.extend(["--prompts-file", str(config.prompts_file)])
    else:
        command.extend(["--prompt", config.prompt])
    if config.logo_binary is not None:
        command.extend(["--logo-bin", str(config.logo_binary)])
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
    summary_num_ctx = config.num_ctx
    summary_num_predict = config.num_predict
    summary_temperature = config.temperature
    summary_top_p = config.top_p
    summary_runs = config.runs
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
        num_ctx_value = started.get("sampling")
        runs_value = started.get("runs")
        if isinstance(model_value, str):
            summary_model = model_value
        if isinstance(base_model_value, str):
            summary_base_model = base_model_value
        if isinstance(num_thread_value, int):
            summary_num_thread = num_thread_value
        if isinstance(runs_value, int):
            summary_runs = runs_value
        sampling_value = as_object(num_ctx_value)
        if sampling_value is not None:
            ctx_value = sampling_value.get("num_ctx")
            if isinstance(ctx_value, int):
                summary_num_ctx = ctx_value
            predict_value = sampling_value.get("num_predict")
            if isinstance(predict_value, int):
                summary_num_predict = predict_value
            temperature_value = sampling_value.get("temperature")
            if isinstance(temperature_value, (int, float)):
                summary_temperature = float(temperature_value)
            top_p_value = sampling_value.get("top_p")
            if isinstance(top_p_value, (int, float)):
                summary_top_p = float(top_p_value)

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
        f"- Temperature: `{summary_temperature}`",
        f"- Top-p: `{summary_top_p}`",
        f"- num_ctx: `{summary_num_ctx}`",
        f"- num_predict: `{summary_num_predict}`",
        f"- Planned runs: `{summary_runs}`",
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


def resolve_tuning_request_settings(
    candidate_model: str,
    base_model: str,
    explicit_temperature: float | None,
    explicit_top_p: float | None,
    explicit_num_ctx: int | None,
    explicit_num_predict: int | None,
    config_path: Path,
) -> tuple[float, float, int, int]:
    """Resolve tuning request values from config and explicit overrides."""
    payload = read_model_config(config_path)
    models = payload.get("models")
    model_name = (
        candidate_model
        if isinstance(models, dict) and candidate_model in models
        else base_model
    )
    settings, _overrides = resolve_model_request_settings(
        model_name,
        explicit_temperature,
        explicit_top_p,
        explicit_num_ctx,
        explicit_num_predict,
        config_path,
    )
    return (
        settings.temperature,
        settings.top_p,
        settings.num_ctx,
        settings.num_predict,
    )


def run_config_string(
    payload: JsonObject,
    key: str,
    default: str | None = None,
) -> str | None:
    """Read one optional nonempty string from a tuning run config."""
    value = payload.get(key, default)
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Run config field {key!r} must be a nonempty string.")
    return value.strip()


def run_config_int(
    payload: JsonObject,
    key: str,
    default: int,
) -> int:
    """Read one integer from a tuning run config."""
    value = payload.get(key, default)
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"Run config field {key!r} must be an integer.")
    return value


def run_config_float(
    payload: JsonObject,
    key: str,
    default: float,
) -> float:
    """Read one finite number from a tuning run config."""
    value = payload.get(key, default)
    if (
        not isinstance(value, (int, float))
        or isinstance(value, bool)
        or not math.isfinite(value)
    ):
        raise ValueError(f"Run config field {key!r} must be a number.")
    return float(value)


def run_config_path(
    payload: JsonObject,
    key: str,
    base_directory: Path,
    default: Path,
) -> Path:
    """Resolve one run-config path relative to the config file."""
    raw = payload.get(key)
    if raw is None:
        path = default
    elif isinstance(raw, str) and raw.strip():
        path = Path(raw).expanduser()
    else:
        raise ValueError(f"Run config field {key!r} must be a path string.")
    if not path.is_absolute():
        path = base_directory / path
    return path.resolve()


def parse_run_config(config_path: Path) -> TuningConfig:
    """Load one complete, reusable Ollama tuning invocation."""
    resolved_path = config_path.expanduser().resolve()
    try:
        raw_payload = json.loads(resolved_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid run config JSON in {resolved_path}: {exc}"
        ) from exc
    payload = as_object(raw_payload)
    if payload is None:
        raise ValueError(f"Run config in {resolved_path} must be an object.")
    if payload.get("schema_version") != 1:
        raise ValueError("Run config schema_version must be 1.")

    allowed_keys = {
        "schema_version",
        "run_name",
        "model",
        "base_model",
        "prompt",
        "prompts_file",
        "runs",
        "ollama_url",
        "output_root",
        "model_config",
        "agent_path",
        "logo_binary",
        "temperature",
        "top_p",
        "num_ctx",
        "num_predict",
        "num_thread",
        "dataset_tag",
        "agent_version",
        "dry_run",
    }
    unknown_keys = sorted(set(payload) - allowed_keys)
    if unknown_keys:
        raise ValueError(
            "Unknown run config fields: " + ", ".join(unknown_keys)
        )

    run_name = run_config_string(payload, "run_name")
    if run_name is None:
        raise ValueError("Run config field 'run_name' is required.")
    if Path(run_name).name != run_name or run_name in {".", ".."}:
        raise ValueError("Run config field 'run_name' must be one path name.")

    prompt = run_config_string(payload, "prompt")
    prompts_file = (
        run_config_path(
            payload,
            "prompts_file",
            resolved_path.parent,
            resolved_path.parent,
        )
        if payload.get("prompts_file") is not None
        else None
    )
    if prompt is not None and prompts_file is not None:
        raise ValueError(
            "Run config cannot contain both 'prompt' and 'prompts_file'."
        )
    if prompt is None and prompts_file is None:
        prompt = PROMPT
    if prompts_file is not None:
        if not prompts_file.is_file():
            raise ValueError(f"Prompt suite not found at {prompts_file}")
        prompt_label = f"Prompt suite: {prompts_file}"
    else:
        prompt_label = prompt or PROMPT

    ollama_url = normalize_ollama_url(
        run_config_string(
            payload,
            "ollama_url",
            OLLAMA_URL,
        )
        or OLLAMA_URL
    )
    temperature = run_config_float(payload, "temperature", 0.05)
    top_p = run_config_float(payload, "top_p", 0.9)
    num_ctx = run_config_int(payload, "num_ctx", 4096)
    num_predict = run_config_int(payload, "num_predict", 512)
    runs = run_config_int(payload, "runs", 1)
    num_thread_value = payload.get("num_thread")
    if (
        num_thread_value is not None
        and (
            not isinstance(num_thread_value, int)
            or isinstance(num_thread_value, bool)
        )
    ):
        raise ValueError("Run config field 'num_thread' must be an integer.")
    dry_run = payload.get("dry_run", False)
    if not isinstance(dry_run, bool):
        raise ValueError("Run config field 'dry_run' must be true or false.")
    if runs <= 0:
        raise ValueError("Run config field 'runs' must be greater than zero.")
    if not 0.0 <= temperature <= 2.0:
        raise ValueError(
            "Run config field 'temperature' must be from 0.0 through 2.0."
        )
    if not 0.0 < top_p <= 1.0:
        raise ValueError(
            "Run config field 'top_p' must be greater than 0.0 and at most 1.0."
        )
    if num_ctx <= 0 or num_predict <= 0:
        raise ValueError(
            "Run config fields 'num_ctx' and 'num_predict' "
            "must be greater than zero."
        )
    if num_thread_value is not None and num_thread_value <= 0:
        raise ValueError(
            "Run config field 'num_thread' must be greater than zero."
        )

    base_model = run_config_string(payload, "base_model", MODEL) or MODEL
    model = run_config_string(payload, "model", base_model) or base_model
    if num_thread_value is not None:
        model = f"ucblogo-4b-t{num_thread_value}"
    model_config_path = run_config_path(
        payload,
        "model_config",
        resolved_path.parent,
        DEFAULT_MODEL_CONFIG_PATH,
    )
    output_root = run_config_path(
        payload,
        "output_root",
        resolved_path.parent,
        Path.home() / "ucblogo-pipeline",
    )
    agent_path = run_config_path(
        payload,
        "agent_path",
        resolved_path.parent,
        Path(__file__).with_name("logo-agent.py"),
    )
    logo_binary = (
        run_config_path(
            payload,
            "logo_binary",
            resolved_path.parent,
            resolved_path.parent,
        )
        if payload.get("logo_binary") is not None
        else None
    )
    explicit_overrides: JsonObject = {
        "temperature": temperature,
        "top_p": top_p,
        "num_ctx": num_ctx,
        "num_predict": num_predict,
    }
    return TuningConfig(
        model=model,
        base_model=base_model,
        num_thread=num_thread_value,
        prompt=prompt_label,
        runs=runs,
        ollama_url=ollama_url,
        output_root=output_root,
        dry_run=dry_run,
        context_sweep=False,
        model_config_path=model_config_path,
        summarize_run=None,
        agent_path=agent_path,
        temperature=temperature,
        top_p=top_p,
        num_ctx=num_ctx,
        num_predict=num_predict,
        explicit_overrides=explicit_overrides,
        prompts_file=prompts_file,
        logo_binary=logo_binary,
        dataset_tag=(
            run_config_string(
                payload,
                "dataset_tag",
                "ollama-4b-baseline",
            )
            or "ollama-4b-baseline"
        ),
        agent_version=(
            run_config_string(
                payload,
                "agent_version",
                "ollama-4b-tuning-v1",
            )
            or "ollama-4b-tuning-v1"
        ),
        run_name=run_name,
        run_config_path=resolved_path,
    )


def parse_args(argv: Sequence[str] | None = None) -> TuningConfig:
    """Parse hardware-tuning command-line options."""
    parser = argparse.ArgumentParser(
        description="Run repeatable Ollama 4B baselines through the Logo agent.",
    )
    parser.add_argument(
        "--run-config",
        type=Path,
        default=None,
        help="Load a complete tuning invocation from a JSON run artifact.",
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
        "--context-sweep",
        action="store_true",
        help="Run 1K, 2K, 4K, 8K, 16K, and 32K contexts with 5 runs each.",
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
        "--model-config",
        type=Path,
        default=DEFAULT_MODEL_CONFIG_PATH,
        help=f"Model settings JSON (default: {DEFAULT_MODEL_CONFIG_PATH}).",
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
        default=None,
        help="Fixed baseline temperature (overrides model config).",
    )
    parser.add_argument(
        "--top-p",
        type=float,
        default=None,
        help="Fixed baseline top-p (overrides model config).",
    )
    parser.add_argument(
        "--num-ctx",
        type=int,
        default=None,
        help="Fixed baseline context window (overrides model config).",
    )
    parser.add_argument(
        "--num-predict",
        type=int,
        default=None,
        help="Fixed baseline output token limit (overrides model config).",
    )
    args = parser.parse_args(argv)
    if args.run_config is not None:
        try:
            return parse_run_config(args.run_config)
        except (OSError, ValueError) as exc:
            parser.error(f"Invalid --run-config: {exc}")
    if args.runs <= 0:
        parser.error("--runs must be greater than zero.")
    if (
        args.temperature is not None
        and not 0.0 <= args.temperature <= 2.0
    ):
        parser.error("--temperature must be from 0.0 through 2.0.")
    if (
        args.top_p is not None
        and not 0.0 < args.top_p <= 1.0
    ):
        parser.error("--top-p must be greater than 0.0 and at most 1.0.")
    if args.num_ctx is not None and args.num_ctx <= 0:
        parser.error("--num-ctx must be greater than zero.")
    if args.num_predict is not None and args.num_predict <= 0:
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
    try:
        (
            temperature,
            top_p,
            num_ctx,
            num_predict,
        ) = resolve_tuning_request_settings(
            candidate_model,
            args.base_model,
            args.temperature,
            args.top_p,
            args.num_ctx,
            args.num_predict,
            args.model_config.expanduser(),
        )
    except (OSError, ValueError) as exc:
        parser.error(f"Invalid --model-config: {exc}")
    explicit_overrides: JsonObject = {}
    if args.temperature is not None:
        explicit_overrides["temperature"] = args.temperature
    if args.top_p is not None:
        explicit_overrides["top_p"] = args.top_p
    if args.num_ctx is not None:
        explicit_overrides["num_ctx"] = args.num_ctx
    if args.num_predict is not None:
        explicit_overrides["num_predict"] = args.num_predict
    return TuningConfig(
        model=candidate_model,
        base_model=args.base_model,
        num_thread=args.num_thread,
        prompt=PROMPT,
        runs=args.runs,
        ollama_url=ollama_url,
        output_root=args.output_root,
        dry_run=args.dry_run,
        context_sweep=args.context_sweep,
        summarize_run=args.summarize_run,
        model_config_path=args.model_config.expanduser(),
        agent_path=args.agent_path.expanduser(),
        temperature=temperature,
        top_p=top_p,
        num_ctx=num_ctx,
        num_predict=num_predict,
        explicit_overrides=explicit_overrides,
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


def read_run_records(run_directory: Path) -> list[JsonObject]:
    """Read one tuning ledger as typed JSON objects."""
    ledger_path = run_directory / "tuning-ledger.jsonl"
    records: list[JsonObject] = []
    if not ledger_path.is_file():
        return records
    for line in ledger_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = as_object(json.loads(line))
        if record is not None:
            records.append(record)
    return records


def context_summary(run_directory: Path, num_ctx: int) -> JsonObject:
    """Summarize wall latency and success for one context candidate."""
    records = read_run_records(run_directory)
    wall_values: list[float] = []
    for record in records:
        if record.get("event") != "baseline_run":
            continue
        wall_value = record.get("wall_seconds")
        if isinstance(wall_value, (int, float)):
            wall_values.append(float(wall_value))
    success_count = 0
    for record in records:
        if record.get("event") != "baseline_run":
            continue
        trajectory_value = record.get("trajectory_path")
        if not isinstance(trajectory_value, str):
            continue
        trajectory = Path(trajectory_value)
        if not trajectory.is_file():
            continue
        for line in trajectory.read_text(encoding="utf-8").splitlines():
            trajectory_record = as_object(json.loads(line))
            if trajectory_record is None:
                continue
            outcome = as_object(trajectory_record.get("outcome"))
            if outcome is not None and outcome.get("status") == "success":
                success_count += 1

    mean_wall = (
        statistics.mean(wall_values)
        if wall_values
        else None
    )
    median_wall = (
        statistics.median(wall_values)
        if wall_values
        else None
    )
    return {
        "num_ctx": num_ctx,
        "runs": len(wall_values),
        "successes": success_count,
        "mean_wall_seconds": mean_wall,
        "median_wall_seconds": median_wall,
        "min_wall_seconds": min(wall_values) if wall_values else None,
        "max_wall_seconds": max(wall_values) if wall_values else None,
        "wall_seconds": wall_values,
        "run_directory": str(run_directory),
    }


def write_context_chart(
    sweep_directory: Path,
    summaries: list[JsonObject],
) -> tuple[Path, Path]:
    """Write CSV and SVG context comparison artifacts."""
    csv_path = sweep_directory / "context-comparison.csv"
    csv_lines = [
        "num_ctx,runs,successes,mean_wall_seconds,"
        "median_wall_seconds,min_wall_seconds,max_wall_seconds,"
        "wall_seconds,run_directory"
    ]
    for summary in summaries:
        wall_values = summary.get("wall_seconds")
        wall_text = (
            ";".join(str(value) for value in wall_values)
            if isinstance(wall_values, list)
            else ""
        )
        csv_lines.append(
            ",".join(
                (
                    str(summary["num_ctx"]),
                    str(summary["runs"]),
                    str(summary["successes"]),
                    str(summary["mean_wall_seconds"]),
                    str(summary["median_wall_seconds"]),
                    str(summary["min_wall_seconds"]),
                    str(summary["max_wall_seconds"]),
                    wall_text,
                    str(summary["run_directory"]),
                )
            )
        )
    csv_path.write_text(
        "\n".join(csv_lines) + "\n",
        encoding="utf-8",
    )

    svg_path = sweep_directory / "context-comparison.svg"
    chart_width = 960
    chart_height = 560
    left = 90
    right = 40
    top = 70
    bottom = 90
    plot_width = chart_width - left - right
    plot_height = chart_height - top - bottom
    means = [
        float(summary["mean_wall_seconds"])
        for summary in summaries
        if isinstance(summary["mean_wall_seconds"], float)
    ]
    maximum = max(means) if means else 1.0
    axis_max = maximum * 1.15
    svg_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{chart_width}" height="{chart_height}" '
            f'viewBox="0 0 {chart_width} {chart_height}">'
        ),
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        (
            '<text x="480" y="36" text-anchor="middle" '
            'font-family="sans-serif" font-size="24" '
            'font-weight="bold">4B Ollama Request Context vs Latency</text>'
        ),
        (
            '<text x="480" y="58" text-anchor="middle" '
            'font-family="sans-serif" font-size="14" '
            'fill="#555555">5 matched runs per context; '
            'print hello world; /api/generate</text>'
        ),
    ]
    for grid_index in range(6):
        grid_value = axis_max * grid_index / 5
        y = top + plot_height - (
            plot_height * grid_value / axis_max
        )
        svg_lines.append(
            (
                f'<line x1="{left}" y1="{y:.1f}" '
                f'x2="{chart_width - right}" y2="{y:.1f}" '
                'stroke="#dddddd" stroke-width="1"/>'
            )
        )
        svg_lines.append(
            (
                f'<text x="{left - 12}" y="{y + 5:.1f}" '
                'text-anchor="end" font-family="sans-serif" '
                f'font-size="12">{grid_value:.1f}s</text>'
            )
        )

    band_width = plot_width / len(summaries)
    bar_width = band_width * 0.55
    for index, summary in enumerate(summaries):
        mean_value = summary["mean_wall_seconds"]
        min_value = summary["min_wall_seconds"]
        max_value = summary["max_wall_seconds"]
        summary_num_ctx = summary["num_ctx"]
        if not isinstance(summary_num_ctx, int):
            continue
        if not isinstance(mean_value, float):
            continue
        center = left + band_width * (index + 0.5)
        bar_height = plot_height * mean_value / axis_max
        bar_x = center - bar_width / 2
        bar_y = top + plot_height - bar_height
        svg_lines.append(
            (
                f'<rect x="{bar_x:.1f}" y="{bar_y:.1f}" '
                f'width="{bar_width:.1f}" height="{bar_height:.1f}" '
                'fill="#3b82f6"/>'
            )
        )
        if isinstance(min_value, float) and isinstance(max_value, float):
            min_y = top + plot_height - (
                plot_height * min_value / axis_max
            )
            max_y = top + plot_height - (
                plot_height * max_value / axis_max
            )
            svg_lines.append(
                (
                    f'<line x1="{center:.1f}" y1="{max_y:.1f}" '
                    f'x2="{center:.1f}" y2="{min_y:.1f}" '
                    'stroke="#1f2937" stroke-width="2"/>'
                )
            )
            svg_lines.append(
                (
                    f'<line x1="{center - 8:.1f}" y1="{min_y:.1f}" '
                    f'x2="{center + 8:.1f}" y2="{min_y:.1f}" '
                    'stroke="#1f2937" stroke-width="2"/>'
                )
            )
            svg_lines.append(
                (
                    f'<line x1="{center - 8:.1f}" y1="{max_y:.1f}" '
                    f'x2="{center + 8:.1f}" y2="{max_y:.1f}" '
                    'stroke="#1f2937" stroke-width="2"/>'
                )
            )
        svg_lines.append(
            (
                f'<text x="{center:.1f}" y="{bar_y - 8:.1f}" '
                'text-anchor="middle" font-family="sans-serif" '
                f'font-size="12" font-weight="bold">'
                f'{mean_value:.1f}s</text>'
            )
        )
        svg_lines.append(
            (
                f'<text x="{center:.1f}" y="{top + plot_height + 28:.1f}" '
                'text-anchor="middle" font-family="sans-serif" '
                f'font-size="12">'
                f'{summary_num_ctx // 1024}K</text>'
            )
        )
    svg_lines.extend(
        (
            (
                f'<text x="{left + plot_width / 2:.1f}" '
                f'y="{chart_height - 24}" text-anchor="middle" '
                'font-family="sans-serif" font-size="15">'
                'Request context (num_ctx)</text>'
            ),
            '</svg>',
        )
    )
    svg_path.write_text(
        "\n".join(svg_lines) + "\n",
        encoding="utf-8",
    )
    return csv_path, svg_path


def run_context_sweep(config: TuningConfig) -> Path:
    """Run six matched context candidates and write one comparison set."""
    sweep_root = (
        config.output_root
        / "ollama-tuning"
        / f"{timestamp_slug()}-4b-context-sweep"
    )
    sweep_root.mkdir(parents=True, exist_ok=True)
    run_directories: list[Path] = []
    for num_ctx in (1024, 2048, 4096, 8192, 16384, 32768):
        candidate = replace(
            config,
            num_ctx=num_ctx,
            runs=5,
            dry_run=config.dry_run,
            output_root=sweep_root,
        )
        run_directory = run_baseline(candidate)
        run_directories.append(run_directory)

    summaries = [
        context_summary(
            run_directory,
            num_ctx,
        )
        for run_directory, num_ctx in zip(
            run_directories,
            (1024, 2048, 4096, 8192, 16384, 32768),
        )
    ]
    csv_path, svg_path = write_context_chart(
        sweep_root,
        summaries,
    )
    summary_lines = [
        "# Ollama 4B Context Sweep",
        "",
        f"- Model: `{config.model}`",
        "- Prompt: `print hello world`",
        "- API: `/api/generate`",
        "- Runs per context: `5`",
        "",
        "| Context | Mean wall (s) | Median (s) | Min (s) | Max (s) | Successes |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for summary in summaries:
        mean_value = summary["mean_wall_seconds"]
        median_value = summary["median_wall_seconds"]
        min_value = summary["min_wall_seconds"]
        max_value = summary["max_wall_seconds"]
        summary_num_ctx = summary["num_ctx"]
        if not isinstance(summary_num_ctx, int):
            continue
        summary_lines.append(
            "| "
            + " | ".join(
                (
                    f"{summary_num_ctx} ({summary_num_ctx // 1024}K)",
                    f"{mean_value:.3f}" if isinstance(mean_value, float) else "-",
                    f"{median_value:.3f}" if isinstance(median_value, float) else "-",
                    f"{min_value:.3f}" if isinstance(min_value, float) else "-",
                    f"{max_value:.3f}" if isinstance(max_value, float) else "-",
                    f"{summary['successes']}/{summary['runs']}",
                )
            )
            + " |"
        )
    summary_lines.extend(
        (
            "",
            "## Chart And Data",
            "",
            f"- SVG: `{svg_path}`",
            f"- CSV: `{csv_path}`",
            "",
        )
    )
    (sweep_root / "context-sweep-summary.md").write_text(
        "\n".join(summary_lines),
        encoding="utf-8",
    )
    return sweep_root


def run_baseline(config: TuningConfig) -> Path:
    """Run matched 4B baselines and append one tuning ledger."""
    run_directory_name = config.run_name or (
        f"{timestamp_slug()}-4b-numctx-{config.num_ctx}"
    )
    run_directory = config.output_root / "ollama-tuning" / run_directory_name
    if config.run_config_path is not None and run_directory.exists():
        raise RuntimeError(
            f"Run output already exists at {run_directory}; "
            "choose a unique run_name."
        )
    run_directory.mkdir(parents=True, exist_ok=False)
    ledger = run_directory / "tuning-ledger.jsonl"
    run_config_artifact = run_directory / "run-config.json"
    run_config_sha256: str | None = None
    if config.run_config_path is not None:
        run_config_bytes = config.run_config_path.read_bytes()
        run_config_artifact.write_bytes(run_config_bytes)
        run_config_sha256 = hashlib.sha256(run_config_bytes).hexdigest()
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
    if config.model_config_path.is_file():
        model_settings = ModelRequestSettings(
            temperature=config.temperature,
            top_p=config.top_p,
            num_ctx=config.num_ctx,
            num_predict=config.num_predict,
        )
        composed_model_config = build_composed_model_config(
            config.model,
            config.model_config_path,
            model_settings,
            config.explicit_overrides,
            config.ollama_url,
            "generate",
            False,
            [],
            "terminal",
            False,
        )
    else:
        composed_model_config = {
            "schema_version": 1,
            "model": config.model,
            "model_config": {
                "path": str(config.model_config_path),
                "status": "not_found",
                "sha256": None,
                "payload": None,
            },
            "explicit_overrides": config.explicit_overrides,
            "effective_request": {
                "temperature": config.temperature,
                "top_p": config.top_p,
                "num_ctx": config.num_ctx,
                "num_predict": config.num_predict,
                "think": False,
                "generate_stop": [],
            },
            "ollama": {
                "base_url": config.ollama_url,
                "api": "generate",
            },
            "logo": {
                "backend": "terminal",
                "persistent_terminal": False,
            },
        }
    composed_config_path = (
        run_directory / "composed-model-config.json"
    )
    composed_config_path.write_text(
        json.dumps(
            composed_model_config,
            indent=2,
            ensure_ascii=False,
        ) + "\n",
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
            **(
                {"prompts_file": str(config.prompts_file)}
                if config.prompts_file is not None
                else {}
            ),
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
            "explicit_overrides": config.explicit_overrides,
            "composed_model_config": composed_model_config,
            "composed_model_config_path": str(composed_config_path),
            "snapshot_path": str(run_directory / "snapshot.json"),
            **(
                {
                    "run_config_source": str(config.run_config_path),
                    "run_config_artifact_path": str(run_config_artifact),
                    "run_config_sha256": run_config_sha256,
                }
                if config.run_config_path is not None
                else {}
            ),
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
        if config.context_sweep:
            if config.dry_run:
                raise RuntimeError(
                    "Context sweep dry-run is not implemented; "
                    "run without --dry-run."
                )
            sweep_directory = run_context_sweep(config)
            print(f"Ollama 4B context sweep: {sweep_directory}")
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
