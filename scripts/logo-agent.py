#!/usr/bin/env python3
"""Terminal agent that lets a local Ollama model run UCBLogo code."""

from __future__ import annotations

import argparse
import atexit
import http.client
import importlib
import json
import os
import re
import select
import shutil
import subprocess
import sys
import tempfile
import time
import datetime
import hashlib
import urllib.error
import urllib.request
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path
from typing import IO, Protocol, TypeAlias, cast

SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIRECTORY))

from ollama_config import (  # noqa: E402
    build_composed_model_config,
    resolve_model_request_settings,
)

OLLAMA_CHAT_URL = "http://localhost:11434/api/chat"
OLLAMA_GENERATE_URL = "http://localhost:11434/api/generate"
OLLAMA_URL = OLLAMA_CHAT_URL
DEFAULT_MODEL = "hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL"
MAX_RETRIES = 5
OLLAMA_TIMEOUT_SECONDS = 300
LOGO_TIMEOUT_SECONDS = 10
DEFAULT_TEMPERATURE = 0.05
DEFAULT_TOP_P = 0.9
DEFAULT_NUM_CTX = 8192
DEFAULT_NUM_PREDICT = 512
SOURCE_NUM_PREDICT = 512
DEFAULT_MODEL_CONFIG_PATH = (
    Path(__file__).resolve().parent.parent
    / "config"
    / "ollama-model-settings.json"
)

DANGEROUS_LOGO_WORDS = (
    "close",
    "closeall",
    "dribble",
    "editfile",
    "ed",
    "edall",
    "edit",
    "epspict",
    "erasefile",
    "load",
    "loadpict",
    "nodribble",
    "openappend",
    "openread",
    "openupdate",
    "openwrite",
    "po",
    "poall",
    "prefix",
    "reader",
    "save",
    "savepict",
    "savel",
    "setlibloc",
    "setprefix",
    "setread",
    "seteditor",
    "setwrite",
    "shell",
    "writer",
)
_DANGEROUS_LOGO_WORD_PATTERN = re.compile(
    r"(?<![A-Za-z0-9_])("
    + "|".join(re.escape(word) for word in DANGEROUS_LOGO_WORDS)
    + r")(?![A-Za-z0-9_])",
    re.IGNORECASE,
)

JsonObject: TypeAlias = dict[str, object]
ToolCall: TypeAlias = tuple[str, JsonObject]


@dataclass(frozen=True)
class PromptSpec:
    """One standalone prompt from a text or JSONL prompt suite."""

    prompt_id: str
    prompt: str
    tag: str | list[str] | None = None
    verbosity: str | None = None
    expected_stdout: str | None = None
    expected_source_kind: str | None = None
    difficulty: str | None = None
    suite_id: str | None = None
    suite_hash: str | None = None


@dataclass(frozen=True)
class LogoExecutionResult:
    """Structured result from one terminal UCBLogo execution."""

    normalized_source: str
    status: str
    stdout: str
    stderr: str
    validation_error: str | None
    blocked_primitive: str | None
    timed_out: bool
    duration_seconds: float
    raw_output: str

    @property
    def final_run_ok(self) -> bool:
        """Return whether this execution completed successfully."""
        return self.status == "success"


@dataclass
class TrajectoryTracker:
    """Collect execution and retry signals for one standalone task."""

    model_turns: int = 0
    logo_runs: int = 0
    help_calls: int = 0
    retry_attempts: int = 0
    had_intermediate_error: bool = False
    final_run_ok: bool | None = None
    blocked_primitive: str | None = None
    timed_out: bool = False
    final_status: str = "no_run"
    final_stdout: str = ""
    final_stderr: str = ""
    executions: list[LogoExecutionResult] = field(default_factory=list)

    def record_model_turn(self) -> None:
        """Count one model response in the task trajectory."""
        self.model_turns += 1

    def record_help_call(self) -> None:
        """Count one UCBLogo help-tool call."""
        self.help_calls += 1

    def record_retry(self) -> None:
        """Count one actual repair instruction appended to a trajectory."""
        self.retry_attempts += 1

    def record_execution(self, result: LogoExecutionResult) -> None:
        """Record one structured Logo execution as the latest result."""
        self.logo_runs += 1
        self.executions.append(result)
        self.final_run_ok = result.final_run_ok
        self.final_status = result.status
        self.final_stdout = result.stdout
        self.final_stderr = result.stderr
        self.timed_out = self.timed_out or result.timed_out
        if result.blocked_primitive is not None:
            self.blocked_primitive = result.blocked_primitive
        if not result.final_run_ok:
            self.had_intermediate_error = True

    def record_malformed_source(self) -> None:
        """Record a source that was rejected before Logo execution."""
        self.had_intermediate_error = True
        self.final_run_ok = False
        self.final_status = "malformed_source"

    def record_error(self, status: str) -> None:
        """Record a non-execution trajectory error."""
        self.had_intermediate_error = True
        self.final_run_ok = False
        self.final_status = status

DEFAULT_HISTORY_FILE = Path(
    "~/.cache/ucblogo-agent/history"
).expanduser()
DEFAULT_CHAT_LOG_DIR = Path(
    "~/.cache/ucblogo-agent/chats"
).expanduser()
WX_PROCESS: subprocess.Popen[bytes] | None = None
WX_STDIN: IO[bytes] | None = None
WX_STDOUT: IO[bytes] | None = None
WX_WINDOW_ID: str | None = None
WX_DRIBBLE_SOURCE: Path | None = None
WX_DRIBBLE_TARGET: Path | None = None
WX_DRIBBLE_OFFSET = 0
WX_DRIBBLE_ACTIVE = False
WX_DRIBBLE_SESSION_PID: int | None = None
WX_DRIBBLE_IDENTITY: tuple[int, int, int, int] | None = None
WX_MIRROR_PROCESS: subprocess.Popen[bytes] | None = None
WX_MIRROR_INPUT: Path | None = None
TERMINAL_PROCESS: subprocess.Popen[bytes] | None = None
TERMINAL_TEMP_DIRECTORY: Path | None = None
TERMINAL_MASTER_FD: int | None = None
TERMINAL_MARKER_COUNTER = 0




class ReadlineModule(Protocol):
    """Minimal readline operations used by the terminal agent."""

    def add_history(self, line: str) -> None:
        """Add a submitted line to interactive history."""

    def read_history_file(self, filename: str) -> None:
        """Read prior interactive history from a file."""

    def set_history_length(self, length: int) -> None:
        """Limit persisted and in-memory history length."""

    def write_history_file(self, filename: str) -> None:
        """Write interactive history to a file."""

UCB_DIALECT_CHEAT_SHEET = """UCBLogo dialect specifics:
- Bare expressions do not print; use PRINT or SHOW. Bare expression calls can also trigger "You don't say what to do with ..."
- Variables use :name (:x); literal words use an initial double quote ("hello); lists use [ ... ].
- PRINT "hello prints hello. PRINT [hello world] prints hello world. PRINT "hello world is wrong because " quotes only hello.
- If printing a phrase containing spaces, emit PRINT [phrase words] directly. Never emit PRINT "phrase with spaces.
- STOP ends a command procedure; OUTPUT returns a value. Bare arithmetic in a procedure must use OUTPUT or PRINT.
- Define procedures on separate lines: TO name :arg ... lines ... END. Command paths use STOP; result paths use OUTPUT.
- A named procedure can also be created with DEFINE "name [[args] [body-line] ...].
- Ordinary calls are prefix and arity-sensitive. Use (name arg1 arg2 ...) for non-default or vararg arity; parenthesize a prefix result used in arithmetic.
- Arithmetic is infix, e.g. 2 + 3 * 4. Minus signs need care: prefer (minus 3) or parentheses.
- Recursive procedures need explicit base cases and must make progress toward a base case.
- Loops need correct initialization, termination, and counter or accumulator updates.
- Assume UCBLogo is correct. Diagnose generated source, primitive syntax, arity, variable scope, and program control flow rather than blaming UCBLogo.
- MODULO is the remainder primitive. Use (MODULO :n 10) = 0. `%` is not UCBLogo remainder syntax and MUST NOT be emitted.
- != is not UCBLogo. Use `<>` or `NOTEQUAL?` for inequality.
- Example: TO square :n / OUTPUT :n * :n / END / PRINT square 3 prints 9. Do not replace multiplication with REPEAT.
- Semicolon starts a comment; vertical bars delimit one literal word containing spaces or punctuation, e.g. |hello world|.
- RUN runs instruction lists; RUNRESULT collects the value of an instruction list.
- Variables follow dynamic scope rules. LOCAL creates local variables with no initial value. LOCALMAKE creates a local variable and assigns it. MAKE assigns the visible local binding when local, or assigns/creates a global binding otherwise.
- APPLY and library templates use slots such as ?, ?REST, and #; MAP, MAP.SE, FILTER, FOREACH, and REDUCE differ in return behavior.
- Use CATCH "ERROR and read ERROR immediately for caught errors. THROW "SYSTEM exits Logo."""

VERBOSITY_PROMPTS = {
    "source": """
Response mode: SOURCE ONLY.
Return UCBLogo source code only.
Do not add prose, Markdown fences, labels, summaries, or explanation.
The source may be one or more complete UCBLogo instructions or procedure definitions.
Use tools normally and keep tool calls separate from the source-only final response.
""",
    "terse": """
Response mode: TERSE.
Keep the final response to at most two short sentences.
A fenced UCBLogo block is permitted only when source code is useful.
Do not repeat the request or explain tool output that is already visible.
""",
    "verbose": """
Response mode: VERBOSE.
Explain the UCBLogo behavior, assumptions, syntax, test steps, and any relevant dialect differences.
Include source code in a fenced UCBLogo block when code is useful.
Be accurate and specific, but do not repeat already-visible tool output.
""",
}


def build_system_prompt(verbosity: str) -> str:
    """Build a dialect-aware system prompt for one response mode."""
    response_contract = VERBOSITY_PROMPTS[verbosity]
    return """You are a UCBLogo programming assistant with access to live `run_logo` and `get_logo_help` tools.

Follow these strict UCBLogo rules when writing and debugging code:
""" + UCB_DIALECT_CHEAT_SHEET + """
""" + response_contract + """
1. Always test your code with `run_logo` before answering the user.
2. Use `get_logo_help` when you need exact UCBLogo primitive syntax or behavior.
3. Every `to <procname>` definition MUST end with `end` on its own line. Never leave a procedure unclosed.
4. Explicitly output results using `print` or `show` (bare expressions return values without printing and trigger "You don't say what to do with ..." errors).
5. Prefix variable references with `:` (e.g., `:x`) and quote literal words with `"` (e.g., `"hello`).
6. Avoid interactive input commands (`readlist`, `readword`, `readchar`) and GUI/turtle graphics commands unless specifically asked, as `ucblogo` runs headless via stdin.
7. Do not use shell, process, environment, editor, or filesystem primitives. Stay within computation and turtle/printing operations.
8. Assume UCBLogo is correct. If `run_logo` returns an error or unexpected output, diagnose the generated source and UCBLogo invocation, fix the source, and re-run `run_logo`.
9. Do not speculate that UCBLogo has an interpreter bug. Correct the request, syntax, arity, state, or control flow instead."""


def build_generate_system_prompt(verbosity: str) -> str:
    """Build a stateless /api/generate system prompt without tool claims."""
    if verbosity == "source":
        response_contract = """
Response mode: SOURCE ONLY.
Return UCBLogo source code only.
Do not add prose, Markdown fences, labels, summaries, or tool-call JSON.
The source may be one or more complete UCBLogo instructions or procedure definitions.
"""
    else:
        response_contract = VERBOSITY_PROMPTS[verbosity]
    return """You are a UCBLogo programming assistant.

Follow these strict UCBLogo rules when writing and debugging code:
""" + UCB_DIALECT_CHEAT_SHEET + """
""" + response_contract + """
This endpoint does not provide tools. Do not emit tool-call JSON.
Return only the response contract requested above. Any UCBLogo source you
return may be executed by the host agent and reported back in a later turn.
"""


SYSTEM_PROMPT = build_system_prompt("terse")

TOOLS: list[JsonObject] = [
    {
        "type": "function",
        "function": {
            "name": "get_logo_help",
            "description": (
                "Look up bundled UCBLogo help text for one primitive or word."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "word": {
                        "type": "string",
                        "description": "One UCBLogo primitive or word name.",
                    }
                },
                "required": ["word"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_logo",
            "description": "Execute UCBLogo code via the local CLI and return stdout/stderr.",
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "Valid, self-contained UCBLogo code to execute.",
                    }
                },
                "required": ["code"],
            },
        },
    }
]


class OllamaError(RuntimeError):
    """An Ollama HTTP, protocol, or connection error."""


def resolve_history_file(explicit_path: str | None = None) -> Path:
    """Return the persistent interactive prompt history path."""
    if explicit_path:
        return Path(explicit_path).expanduser()
    return DEFAULT_HISTORY_FILE


def get_ollama_load_stats(
    ollama_url: str,
    timeout_seconds: float = 5.0,
) -> list[JsonObject]:
    """Fetch currently loaded Ollama model and context statistics."""
    try:
        normalized_url = normalize_ollama_url(ollama_url)
    except ValueError:
        return []
    parsed_url = urllib.parse.urlsplit(normalized_url)
    base_path = parsed_url.path.rstrip("/")
    if base_path.endswith("/api/chat") or base_path.endswith("/api/generate"):
        base_path = base_path.rsplit("/api/", 1)[0].rstrip("/")
    ps_path = f"{base_path}/api/ps" if base_path else "/api/ps"
    ps_url = urllib.parse.urlunsplit((
        parsed_url.scheme,
        parsed_url.netloc,
        ps_path,
        "",
        "",
    ))
    req = urllib.request.Request(
        ps_url,
        headers={"Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_seconds) as response:
            value = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError):
        return []

    obj = _as_object(value)
    if obj is None:
        return []
    raw_models = obj.get("models")
    if not isinstance(raw_models, list):
        return []

    models: list[JsonObject] = []
    for raw_model in raw_models:
        model = _as_object(raw_model)
        if model is not None:
            models.append(model)
    return models


def format_ollama_load_stats(
    models: list[JsonObject],
) -> str:
    """Format loaded Ollama model context and memory state."""
    if not models:
        return "Ollama load: unavailable"

    summaries: list[str] = []
    for model in models:
        name = model.get("name")
        context = model.get("context_length")
        size_vram = model.get("size_vram")
        details = _as_object(model.get("details"))
        parameter_size = (
            details.get("parameter_size") if details is not None else None
        )
        name_text = name if isinstance(name, str) else "unknown"
        context_text = str(context) if isinstance(context, int) else "unknown"
        size_text = (
            f"{size_vram / 1_000_000_000:.2f} GB VRAM"
            if isinstance(size_vram, (int, float))
            else "VRAM unknown"
        )
        parameter_text = (
            f", {parameter_size}" if isinstance(parameter_size, str) else ""
        )
        summaries.append(
            f"{name_text} (ctx={context_text}, {size_text}{parameter_text})"
        )
    return "Ollama load: " + "; ".join(summaries)


def format_turn_stats(stats: JsonObject) -> str:
    """Format wall and Ollama counters for one model turn."""
    prompt_tokens = stats.get("prompt_eval_count")
    output_tokens = stats.get("eval_count")
    wall_latency = stats.get("wall_latency_seconds")

    prompt_text = str(prompt_tokens) if isinstance(prompt_tokens, int) else "?"
    output_text = str(output_tokens) if isinstance(output_tokens, int) else "?"
    latency_text = (
        f"{wall_latency:.3f}s"
        if isinstance(wall_latency, (int, float))
        else "?"
    )
    return (
        f"Stats: latency={latency_text}, "
        f"tokens_in={prompt_text}, tokens_out={output_text}"
    )


def configure_readline(
    history_file: Path,
    is_terminal: bool | None = None,
) -> tuple[ReadlineModule | None, str | None]:
    """Enable readline and load interactive history when supported."""
    if is_terminal is None:
        is_terminal = sys.stdin.isatty()
    if not is_terminal:
        return None, None

    try:
        readline = cast(
            ReadlineModule,
            importlib.import_module("readline"),
        )
    except ImportError:
        return None, "Readline is unavailable; using basic terminal input."

    try:
        history_file.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        return readline, f"Could not prepare history directory: {exc}"

    try:
        readline.set_history_length(1000)
        readline.read_history_file(str(history_file))
    except FileNotFoundError:
        pass
    except (AttributeError, OSError) as exc:
        return readline, f"Could not read prompt history: {exc}"
    return readline, None


def save_readline_history(
    readline: ReadlineModule | None,
    history_file: Path,
) -> None:
    """Persist interactive prompt history when readline is active."""
    if readline is None:
        return
    try:
        readline.write_history_file(str(history_file))
    except OSError:
        print(
            f"[Warning]: Could not save prompt history to {history_file}",
            file=sys.stderr,
        )


def _as_object(value: object) -> JsonObject | None:
    """Return a JSON object when value has the expected shape."""
    if not isinstance(value, dict):
        return None
    return {str(key): item for key, item in value.items()}


def _decode_json_object(raw: str) -> JsonObject:
    """Decode one JSON object and reject malformed protocol messages."""
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise OllamaError(f"Ollama returned invalid JSON: {exc}") from exc

    obj = _as_object(value)
    if obj is None:
        raise OllamaError("Ollama returned a JSON value that was not an object.")
    return obj


def _decode_arguments(value: object) -> JsonObject:
    """Normalize Ollama tool arguments into a JSON object."""
    if isinstance(value, dict):
        obj = _as_object(value)
        if obj is not None:
            return obj
    if isinstance(value, str):
        try:
            obj = _decode_json_object(value)
        except OllamaError:
            return {}
        return obj
    return {}


def parse_tool_calls(value: object) -> list[ToolCall]:
    """Extract valid function names and arguments from an Ollama response."""
    if not isinstance(value, list):
        return []

    calls: list[ToolCall] = []
    for raw_call in value:
        call = _as_object(raw_call)
        if call is None:
            continue
        function = _as_object(call.get("function"))
        if function is None:
            continue
        name = function.get("name")
        if not isinstance(name, str) or not name:
            continue
        calls.append((name, _decode_arguments(function.get("arguments"))))
    return calls


def resolve_wx_binary(explicit_path: str | None = None) -> str | None:
    """Resolve an executable wx UCBLogo binary."""
    if explicit_path:
        candidate = Path(explicit_path).expanduser()
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
        return None

    environment_path = os.environ.get("UCBLOGO_WX_BIN")
    if environment_path:
        candidate = Path(environment_path).expanduser()
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def find_wx_window(display: str | None = None) -> str | None:
    """Find the visible wx UCBLogo window."""
    environment = os.environ.copy()
    if display:
        environment["DISPLAY"] = display
    try:
        result = subprocess.run(
            [
                "xdotool",
                "search",
                "--onlyvisible",
                "--name",
                "Berkeley Logo",
            ],
            env=environment,
            text=True,
            capture_output=True,
            timeout=5,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    lines = result.stdout.strip().splitlines()
    return lines[0] if lines else None


def find_wx_process_pid(
    window_id: str,
    display: str | None = None,
) -> int | None:
    """Resolve the PID behind one visible wx window."""
    environment = os.environ.copy()
    if display:
        environment["DISPLAY"] = display
    try:
        result = subprocess.run(
            ["xdotool", "getwindowpid", window_id],
            env=environment,
            text=True,
            capture_output=True,
            timeout=5,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    try:
        return int(result.stdout.strip())
    except ValueError:
        return None


def send_wx_line(
    window_id: str,
    line: str,
    display: str | None = None,
) -> bool:
    """Send one input line to a live wx UCBLogo terminal."""
    environment = os.environ.copy()
    if display:
        environment["DISPLAY"] = display
    try:
        active = subprocess.run(
            ["xdotool", "getactivewindow"],
            env=environment,
            text=True,
            capture_output=True,
            timeout=5,
        )
        if active.returncode != 0:
            return False
        active_window = (
            active.stdout.strip()
            if active.returncode == 0
            else None
        )
        if active.returncode != 0 or active_window is None:
            return False
        if active_window == window_id:
            return False

        target = window_id
        target_name = subprocess.run(
            ["xdotool", "getwindowname", target],
            env=environment,
            text=True,
            capture_output=True,
            timeout=5,
        )
        if (
            target_name.returncode != 0
            or "Berkeley Logo" not in target_name.stdout
        ):
            resolved = find_wx_window(display)
            if resolved is None:
                return False
            target = resolved

        focused = subprocess.run(
            ["xdotool", "windowfocus", "--sync", target],
            env=environment,
            capture_output=True,
            timeout=5,
        )
        if focused.returncode != 0:
            return False
        time.sleep(0.05)
        reacquired = subprocess.run(
            ["xdotool", "getactivewindow"],
            env=environment,
            text=True,
            capture_output=True,
            timeout=5,
        )
        if (
            reacquired.returncode != 0
            or not reacquired.stdout.strip()
            or reacquired.stdout.strip() != target
        ):
            if active_window and active_window != target:
                subprocess.run(
                    ["xdotool", "windowfocus", "--sync", active_window],
                    env=environment,
                    capture_output=True,
                    timeout=5,
                )
            return False
        try:
            typed = subprocess.run(
                [
                    "xdotool",
                    "type",
                    "--clearmodifiers",
                    "--delay",
                    "1",
                    "--",
                    line,
                ],
                env=environment,
                capture_output=True,
                timeout=10,
            )
            if typed.returncode != 0:
                return False
            before_enter = subprocess.run(
                ["xdotool", "getactivewindow"],
                env=environment,
                text=True,
                capture_output=True,
                timeout=5,
            )
            if (
                before_enter.returncode != 0
                or before_enter.stdout.strip() != target
            ):
                if active_window and active_window != target:
                    subprocess.run(
                        ["xdotool", "windowfocus", "--sync", active_window],
                        env=environment,
                        capture_output=True,
                        timeout=5,
                    )
                return False
            entered = subprocess.run(
                ["xdotool", "key", "--clearmodifiers", "Return"],
                env=environment,
                capture_output=True,
                timeout=5,
            )
            return entered.returncode == 0
        finally:
            if active_window and active_window != window_id:
                subprocess.run(
                    ["xdotool", "windowfocus", "--sync", active_window],
                    env=environment,
                    capture_output=True,
                    timeout=5,
                )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def clear_wx_input_buffer(
    window_id: str,
    display: str | None = None,
) -> bool:
    """Conservatively avoid destructive clearing of partial wx input."""
    del window_id, display
    return False


def dribble_directory(explicit_path: str | None = None) -> Path:
    """Return the directory used for saved wx dribble transcripts."""
    if explicit_path:
        return Path(explicit_path).expanduser()
    return Path("~/.cache/ucblogo-agent/dribbles").expanduser()


def wx_mirror_directory(explicit_path: str | None = None) -> Path:
    """Return the directory used for the wx source handoff."""
    if explicit_path:
        return Path(explicit_path).expanduser()
    return Path("~/.cache/ucblogo-agent/wx-mirror").expanduser()


def start_wx_render_mirror(
    wx_binary: str,
    mirror_dir: Path,
    *,
    display: str | None = None,
) -> tuple[Path, subprocess.Popen[bytes]]:
    """Start wx with the local file-polling render bootstrap."""
    mirror_dir.mkdir(parents=True, exist_ok=True)
    input_path = mirror_dir / "mirror-input.lg"
    input_path.unlink(missing_ok=True)
    bootstrap_path = Path(__file__).with_name("wx-render-mirror.lg")
    if not bootstrap_path.is_file():
        raise RuntimeError(
            f"wx render-mirror bootstrap not found: {bootstrap_path}"
        )
    environment = os.environ.copy()
    if display:
        environment["DISPLAY"] = display
    binary_root = Path(wx_binary).resolve().parent
    repository_root = SCRIPT_DIRECTORY.parent / "ucblogo-code"
    runtime_roots = (binary_root, repository_root)
    for variable, name in (
        ("LOGOLIB", "logolib"),
        ("LOGOHELP", "helpfiles"),
        ("CSLS", "csls"),
    ):
        for runtime_root in runtime_roots:
            runtime_path = runtime_root / name
            valid_path = (
                (runtime_path / "Messages").is_file()
                if variable == "LOGOLIB"
                else runtime_path.is_dir()
            )
            if valid_path:
                environment[variable] = str(runtime_path)
                break
    process = subprocess.Popen(
        [wx_binary, str(bootstrap_path)],
        cwd=str(mirror_dir),
        env=environment,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=None,
    )
    return input_path, process


def mirror_wx_render_source(
    code: str,
    execution: LogoExecutionResult,
    input_path: Path | None,
) -> bool:
    """Send successful terminal source to the wx mirror exactly once."""
    if input_path is None or execution.status != "success":
        return False
    temporary_path = input_path.with_name(f"{input_path.name}.tmp")
    temporary_path.write_text(code, encoding="utf-8")
    temporary_path.replace(input_path)
    return True


def publish_wx_render_source(
    code: str,
    execution: LogoExecutionResult,
) -> None:
    """Publish one successful terminal result to the active wx mirror."""
    if WX_MIRROR_INPUT is None:
        return
    if WX_MIRROR_PROCESS is None or WX_MIRROR_PROCESS.poll() is not None:
        print(
            "[Warning]: wx render mirror exited before rendering source."
        )
        return
    try:
        mirror_wx_render_source(
            code,
            execution,
            WX_MIRROR_INPUT,
        )
    except OSError as exc:
        print(f"[Warning]: Could not send Logo to wx render mirror: {exc}")


def close_wx_render_mirror() -> None:
    """Stop the optional wx render process."""
    global WX_MIRROR_PROCESS
    global WX_MIRROR_INPUT
    process = WX_MIRROR_PROCESS
    if process is not None and process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=2)
    WX_MIRROR_PROCESS = None
    WX_MIRROR_INPUT = None


def chat_log_directory(explicit_path: str | None = None) -> Path:
    """Return the directory used for timestamped chat transcripts."""
    if explicit_path:
        return Path(explicit_path).expanduser()
    return DEFAULT_CHAT_LOG_DIR


def create_chat_log(
    log_dir: Path,
    backend: str,
    model: str,
    verbosity: str,
    model_request_config: JsonObject | None = None,
) -> Path:
    """Create a timestamped Markdown chat transcript."""
    log_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.datetime.now().astimezone().strftime(
        "%Y%m%d-%H%M%S"
    )
    path = log_dir / f"ucblogo-chat-{timestamp}.md"
    counter = 1
    while path.exists():
        path = log_dir / f"ucblogo-chat-{timestamp}-{counter}.md"
        counter += 1
    header = (
        "# UCBLogo Agent Chat\n\n"
        f"- Timestamp: {datetime.datetime.now().astimezone().isoformat()}\n"
        f"- Model: `{model}`\n"
        f"- Backend: `{backend}`\n"
        f"- Verbosity: `{verbosity}`\n\n"
    )
    if model_request_config is not None:
        header += "## Model Request Configuration\n\n```json\n"
        header += json.dumps(
            model_request_config,
            indent=2,
            ensure_ascii=False,
        )
        header += "\n```\n\n"
    path.write_text(header, encoding="utf-8")
    return path


def append_chat_log(
    path: Path | None,
    role: str,
    content: str,
    stats: JsonObject | None = None,
) -> None:
    """Append one timestamped role or tool entry to a chat log."""
    if path is None:
        return
    timestamp = datetime.datetime.now().astimezone().isoformat()
    entry = f"## {role} — {timestamp}\n\n"
    entry += content.rstrip() + "\n"
    if stats:
        entry += "\n```text\n"
        for key, value in stats.items():
            entry += f"{key}: {value}\n"
        entry += "```\n"
    entry += "\n"
    with path.open("a", encoding="utf-8") as chat_file:
        chat_file.write(entry)


def wx_dribble_source_candidates(
    transcript_name: str,
    binary_root: Path,
) -> list[Path]:
    """Find the relative wx dribble in process, shell, or binary cwd."""
    candidates: list[Path] = []
    pid = WX_DRIBBLE_SESSION_PID
    if pid is None and WX_PROCESS is not None:
        pid = WX_PROCESS.pid
    if pid is not None:
        proc_cwd = Path(f"/proc/{pid}/cwd")
        if proc_cwd.exists():
            candidates.append(proc_cwd / transcript_name)
        try:
            resolved_cwd = Path(os.readlink(f"/proc/{pid}/cwd"))
            candidates.append(resolved_cwd / transcript_name)
        except (OSError, ValueError):
            pass
    candidates.append(Path.cwd() / transcript_name)
    candidates.append(binary_root / transcript_name)
    return candidates


def find_open_wx_dribble_source(
    session_pid: int,
    proc_root: Path = Path("/proc"),
) -> Path | None:
    """Find a dribble file already open by the wx UCBLogo process."""
    fd_dir = proc_root / str(session_pid) / "fd"
    try:
        descriptors = os.listdir(fd_dir)
    except OSError:
        return None

    candidates: list[tuple[float, Path]] = []
    for descriptor in descriptors:
        fd_path = fd_dir / descriptor
        try:
            target = Path(os.readlink(fd_path))
        except (OSError, ValueError):
            continue
        if (
            target.is_file()
            and target.suffix.lower() in {".log", ".txt"}
        ):
            try:
                candidates.append((target.stat().st_mtime_ns, target))
            except OSError:
                continue

    if not candidates:
        return None
    candidates.sort(key=lambda candidate: candidate[0], reverse=True)
    return candidates[0][1]


def start_persistent_wx_dribble(
    wx_binary: str,
    dribble_dir: Path,
    display: str | None = None,
) -> tuple[Path, Path]:
    """Open one dribble transcript and keep it active for the wx session."""
    global WX_DRIBBLE_SOURCE
    global WX_DRIBBLE_TARGET
    global WX_DRIBBLE_OFFSET
    global WX_DRIBBLE_ACTIVE
    global WX_DRIBBLE_SESSION_PID
    global WX_DRIBBLE_IDENTITY

    window_id = WX_WINDOW_ID
    if window_id is None:
        raise RuntimeError("No visible wx UCBLogo window is available.")

    session_pid = find_wx_process_pid(window_id, display)
    if session_pid is None and WX_PROCESS is not None:
        session_pid = WX_PROCESS.pid
    if (
        WX_DRIBBLE_ACTIVE
        and WX_DRIBBLE_SESSION_PID == session_pid
    ):
        if WX_DRIBBLE_SOURCE is not None and WX_DRIBBLE_TARGET is not None:
            return WX_DRIBBLE_SOURCE, WX_DRIBBLE_TARGET

    open_source = (
        find_open_wx_dribble_source(session_pid)
        if session_pid is not None
        else None
    )
    if open_source is not None:
        try:
            source_text = open_source.read_bytes()
            source_stat = open_source.stat()
            dribble_dir.mkdir(parents=True, exist_ok=True)
            target = dribble_dir / open_source.name
            if open_source.resolve() != target.resolve():
                target.write_bytes(source_text)
        except OSError as exc:
            raise RuntimeError(
                f"Could not inspect the active wx UCBLogo dribble: {exc}"
            ) from exc

        identity = (
            source_stat.st_dev,
            source_stat.st_ino,
            source_stat.st_size,
            source_stat.st_mtime_ns,
        )
        WX_DRIBBLE_SOURCE = open_source
        WX_DRIBBLE_TARGET = target
        WX_DRIBBLE_OFFSET = len(source_text)
        WX_DRIBBLE_IDENTITY = identity
        WX_DRIBBLE_ACTIVE = True
        WX_DRIBBLE_SESSION_PID = session_pid
        return open_source, target

    dribble_dir.mkdir(parents=True, exist_ok=True)
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    transcript_name = f"ucblogo-session-{timestamp}.log"
    transcript_target = dribble_dir / transcript_name
    counter = 1
    while transcript_target.exists():
        transcript_name = f"ucblogo-session-{timestamp}-{counter}.log"
        transcript_target = dribble_dir / transcript_name
        counter += 1

    if not send_wx_line(
        window_id,
        f'dribble "{transcript_name}',
        display,
    ):
        raise RuntimeError("Could not start the wx UCBLogo dribble.")
    binary_root = Path(wx_binary).resolve().parent
    candidates = wx_dribble_source_candidates(
        transcript_name,
        binary_root,
    )
    source = candidates[0]

    WX_DRIBBLE_SOURCE = source
    WX_DRIBBLE_TARGET = transcript_target
    WX_DRIBBLE_OFFSET = 0
    WX_DRIBBLE_ACTIVE = True
    WX_DRIBBLE_SESSION_PID = session_pid
    return source, transcript_target


def sync_wx_dribble() -> str:
    """Copy the persistent dribble and return only newly written text."""
    global WX_DRIBBLE_OFFSET
    global WX_DRIBBLE_IDENTITY

    if WX_DRIBBLE_SOURCE is None or WX_DRIBBLE_TARGET is None:
        return "(No wx dribble active)"
    try:
        target_text = WX_DRIBBLE_SOURCE.read_bytes()
        source_stat = WX_DRIBBLE_SOURCE.stat()
        identity = (
            source_stat.st_dev,
            source_stat.st_ino,
            source_stat.st_size,
            source_stat.st_mtime_ns,
        )
    except OSError as exc:
        return f"(Could not inspect wx dribble: {exc})"
    replaced_or_shrunk = False
    if WX_DRIBBLE_IDENTITY is not None:
        replaced_or_shrunk = (
            WX_DRIBBLE_IDENTITY[0:2] != identity[0:2]
            or len(target_text) < WX_DRIBBLE_OFFSET
            or (
                len(target_text) == WX_DRIBBLE_OFFSET
                and WX_DRIBBLE_IDENTITY[2] == len(target_text)
                and WX_DRIBBLE_IDENTITY[3] != identity[3]
            )
        )
    else:
        replaced_or_shrunk = True
    if replaced_or_shrunk:
        WX_DRIBBLE_OFFSET = 0
    if len(target_text) <= WX_DRIBBLE_OFFSET:
        return "(No new wx dribble output)"

    try:
        start = 0 if replaced_or_shrunk else WX_DRIBBLE_OFFSET
        new_bytes = target_text[start:]
        if WX_DRIBBLE_SOURCE.resolve() != WX_DRIBBLE_TARGET.resolve():
            if replaced_or_shrunk:
                temporary = WX_DRIBBLE_TARGET.with_name(
                    WX_DRIBBLE_TARGET.name + ".tmp"
                )
                temporary.write_bytes(target_text)
                temporary.replace(WX_DRIBBLE_TARGET)
            else:
                with WX_DRIBBLE_TARGET.open("ab") as target:
                    target.write(new_bytes)
        WX_DRIBBLE_OFFSET = len(target_text)
        WX_DRIBBLE_IDENTITY = identity
    except OSError as exc:
        return f"(Could not read/save wx dribble: {exc})"

    return new_bytes.decode("utf-8", errors="replace").strip() or (
        "(No new wx dribble text)"
    )


def collect_wx_dribble_output(timeout_seconds: float = 5.0) -> str:
    """Poll the persistent dribble until one turn has produced output."""
    pieces: list[str] = []
    deadline = time.monotonic() + timeout_seconds
    idle_started: float | None = None

    while time.monotonic() < deadline:
        piece = sync_wx_dribble()
        if (
            piece
            and not piece.startswith("(")
        ):
            pieces.append(piece)
            idle_started = None
        elif pieces:
            if idle_started is None:
                idle_started = time.monotonic()
            elif time.monotonic() - idle_started >= 0.5:
                break
        time.sleep(0.25)

    return "\n".join(pieces).strip()


def read_persistent_wx_output() -> str:
    """Read the complete dribble as a fallback after incremental tail misses."""
    candidates: list[Path] = []
    if WX_DRIBBLE_SOURCE is not None:
        candidates.append(WX_DRIBBLE_SOURCE)
    if WX_DRIBBLE_TARGET is not None:
        candidates.append(WX_DRIBBLE_TARGET)
    text = ""
    for candidate in candidates:
        try:
            candidate_text = candidate.read_text(
                encoding="utf-8",
                errors="replace",
            )
        except OSError:
            continue
        if candidate_text:
            text = candidate_text
            break
    if not text:
        return ""
    lines: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if (
            stripped
            and not stripped.startswith("? ")
            and stripped.lower() != "nodribble"
        ):
            lines.append(stripped)
    return "\n".join(lines).strip()


def close_wx_stdio() -> None:
    """Close the experimental wx stdin/stdout process."""
    global WX_PROCESS
    global WX_STDIN
    global WX_STDOUT
    if WX_STDIN is not None:
        try:
            WX_STDIN.write(b"bye\n")
            WX_STDIN.flush()
        except (BrokenPipeError, OSError):
            pass
    if WX_PROCESS is not None:
        try:
            WX_PROCESS.wait(timeout=2)
        except subprocess.TimeoutExpired:
            WX_PROCESS.terminate()
            try:
                WX_PROCESS.wait(timeout=2)
            except subprocess.TimeoutExpired:
                WX_PROCESS.kill()
        except OSError:
            pass
    for pipe in (WX_STDIN, WX_STDOUT):
        if pipe is not None:
            try:
                pipe.close()
            except OSError:
                pass
    WX_STDIN = None
    WX_STDOUT = None
    WX_PROCESS = None


def close_wx_dribble(display: str | None = None) -> None:
    """Close the persistent wx dribble once and save its complete transcript."""
    global WX_DRIBBLE_ACTIVE
    global WX_DRIBBLE_SOURCE
    global WX_DRIBBLE_TARGET
    global WX_DRIBBLE_OFFSET
    global WX_DRIBBLE_SESSION_PID

    if not WX_DRIBBLE_ACTIVE:
        return
    sync_text = sync_wx_dribble()
    if sync_text.startswith("(Could not") or sync_text.startswith("(No "):
        pass
    WX_DRIBBLE_ACTIVE = False


def report_exit_paths(chat_log: Path | None) -> None:
    """Print chat and wx dribble paths once at process exit."""
    print("\nSession files:")
    if chat_log is not None:
        print(f"Chat log: {chat_log}")
    if WX_DRIBBLE_TARGET is not None:
        print(f"wx dribble: {WX_DRIBBLE_TARGET}")


def ensure_wx_session(
    wx_binary: str,
    display: str | None = None,
    startup_timeout: float = 30.0,
    wx_stdio: bool = False,
) -> str:
    """Launch wx UCBLogo immediately or attach to an existing window."""
    global WX_PROCESS
    global WX_STDIN
    global WX_STDOUT
    global WX_WINDOW_ID
    global WX_DRIBBLE_SOURCE
    global WX_DRIBBLE_TARGET
    global WX_DRIBBLE_OFFSET
    global WX_DRIBBLE_ACTIVE
    global WX_DRIBBLE_SESSION_PID

    WX_WINDOW_ID = None if wx_stdio else find_wx_window(display)
    if WX_WINDOW_ID is not None:
        attached_pid = find_wx_process_pid(WX_WINDOW_ID, display)
        if (
            WX_DRIBBLE_SESSION_PID is not None
            and attached_pid is not None
            and WX_DRIBBLE_SESSION_PID != attached_pid
        ):
            WX_DRIBBLE_SOURCE = None
            WX_DRIBBLE_TARGET = None
            WX_DRIBBLE_OFFSET = 0
            WX_DRIBBLE_ACTIVE = False
        if attached_pid is not None:
            WX_DRIBBLE_SESSION_PID = attached_pid
        return WX_WINDOW_ID

    if WX_PROCESS is not None and WX_PROCESS.poll() is None:
        wx_process_running = True
    else:
        wx_process_running = False

    if not wx_process_running:
        previous_pid = WX_DRIBBLE_SESSION_PID
        if (
            previous_pid is not None
            and (
                WX_PROCESS is None
                or WX_PROCESS.poll() is not None
            )
        ):
            WX_DRIBBLE_SOURCE = None
            WX_DRIBBLE_TARGET = None
            WX_DRIBBLE_OFFSET = 0
            WX_DRIBBLE_ACTIVE = False
            WX_DRIBBLE_SESSION_PID = None
        environment = os.environ.copy()
        if display:
            environment["DISPLAY"] = display
        binary_root = Path(wx_binary).resolve().parent
        runtime_library = binary_root / "logolib"
        runtime_help = binary_root / "helpfiles"
        runtime_csls = binary_root / "csls"
        if runtime_library.is_dir():
            environment["LOGOLIB"] = str(runtime_library)
        if runtime_help.is_dir():
            environment["LOGOHELP"] = str(runtime_help)
        if runtime_csls.is_dir():
            environment["CSLS"] = str(runtime_csls)
        try:
            WX_PROCESS = subprocess.Popen(
                [wx_binary],
                env=environment,
                stdin=subprocess.PIPE if wx_stdio else subprocess.DEVNULL,
                stdout=subprocess.PIPE if wx_stdio else subprocess.DEVNULL,
                stderr=None if wx_stdio else subprocess.DEVNULL,
                cwd=str(binary_root),
            )
            if wx_stdio:
                WX_STDIN = WX_PROCESS.stdin
                WX_STDOUT = WX_PROCESS.stdout
        except (
            FileNotFoundError,
            PermissionError,
            ImportError,
            OSError,
        ) as exc:
            raise RuntimeError(
                f"Could not start wx UCBLogo: {exc}"
            ) from exc

    if wx_stdio:
        if WX_PROCESS is None or WX_PROCESS.poll() is not None:
            raise RuntimeError(
                "Experimental wx stdio UCBLogo process is unavailable."
            )
        return "stdio"

    deadline = time.monotonic() + startup_timeout
    while time.monotonic() < deadline:
        WX_WINDOW_ID = find_wx_window(display)
        if WX_WINDOW_ID is not None:
            return WX_WINDOW_ID
        if WX_PROCESS is not None and WX_PROCESS.poll() is not None:
            raise RuntimeError(
                "wx UCBLogo exited before its window became available."
            )
        time.sleep(0.25)
    raise RuntimeError(
        "wx UCBLogo started but no visible \"Berkeley Logo\" "
        "window was found."
    )


def drain_wx_stdio_output(timeout_seconds: float = 0.5) -> None:
    """Drain startup or prompt bytes before a new wx stdio turn."""
    if WX_STDOUT is None:
        return
    deadline = time.monotonic() + timeout_seconds
    stdout_fd = WX_STDOUT.fileno()
    while time.monotonic() < deadline:
        readable, _, _ = select.select(
            [stdout_fd],
            [],
            [],
            0.1,
        )
        if not readable:
            continue
        try:
            os.read(stdout_fd, 4096)
        except OSError:
            return


def run_wx_stdio_logo(
    code: str,
    timeout_seconds: int,
) -> str:
    """Execute Logo through the experimental wx stdin/stdout bridge."""
    global WX_PROCESS
    if WX_PROCESS is None or WX_PROCESS.poll() is not None:
        return "Error: Experimental wx stdio process is unavailable."
    if WX_STDIN is None or WX_STDOUT is None:
        return "Error: Experimental wx stdio pipes are unavailable."

    drain_wx_stdio_output()
    payload = (
        code.strip()
        + "\n"
    ).encode("utf-8")
    try:
        WX_STDIN.write(payload)
        WX_STDIN.flush()
    except (BrokenPipeError, OSError):
        return "Error: Experimental wx stdio process closed before execution."

    stdout_fd = WX_STDOUT.fileno()
    stdout_bytes = bytearray()
    deadline = time.monotonic() + timeout_seconds
    idle_started: float | None = None
    while time.monotonic() < deadline:
        readable, _, _ = select.select(
            [stdout_fd],
            [],
            [],
            0.1,
        )
        if not readable:
            continue
        try:
            chunk = os.read(stdout_fd, 4096)
        except OSError:
            break
        if not chunk:
            break
        stdout_bytes.extend(chunk)
        idle_started = time.monotonic()
        while time.monotonic() - idle_started < 1.0:
            readable, _, _ = select.select(
                [stdout_fd],
                [],
                [],
                0.1,
            )
            if readable:
                chunk = os.read(stdout_fd, 4096)
                if chunk:
                    stdout_bytes.extend(chunk)
                    idle_started = time.monotonic()
            elif time.monotonic() - idle_started >= 1.0:
                break
        break

    if not stdout_bytes and time.monotonic() >= deadline:
        return (
            f"Error: Experimental wx stdio execution timed out after "
            f"{timeout_seconds}s."
        )

    text = stdout_bytes.decode("utf-8", errors="replace")
    text = text.strip()
    return text or "(No output)"


def run_wx_logo(
    code: str,
    wx_binary: str,
    dribble_dir: Path,
    display: str | None = None,
    allow_dangerous: bool = False,
    wx_stdio: bool = False,
    timeout_seconds: int = LOGO_TIMEOUT_SECONDS,
) -> str:
    """Send Logo to a persistent wx session and save a dribble transcript."""
    structure_error = validate_logo_structure(code)
    if structure_error is not None:
        return f"Error: Refusing unbalanced UCBLogo source: {structure_error}"
    if not allow_dangerous:
        dangerous_word = find_dangerous_logo_word(code)
        if dangerous_word is not None:
            return (
                f"Error: Refusing dangerous UCBLogo primitive '{dangerous_word}'. "
                "Shell and filesystem access are disabled."
            )

    environment = os.environ.copy()
    if display:
        environment["DISPLAY"] = display

    global WX_PROCESS
    global WX_WINDOW_ID

    try:
        window_id = ensure_wx_session(
            wx_binary,
            display,
            wx_stdio=wx_stdio,
        )
    except RuntimeError as exc:
        return f"Error: {exc}"
    if wx_stdio:
        return run_wx_stdio_logo(
            code,
            timeout_seconds=timeout_seconds,
        )
    if not WX_DRIBBLE_ACTIVE:
        try:
            start_persistent_wx_dribble(
                wx_binary,
                dribble_dir,
                display,
            )
        except RuntimeError as exc:
            return f"Error: {exc}"

    for line in code.splitlines():
        if line.strip() and not send_wx_line(
            window_id,
            line,
            display,
        ):
            return "Error: Could not send Logo code to wx UCBLogo."

    dribble_text = collect_wx_dribble_output(timeout_seconds=5.0)
    if not dribble_text:
        dribble_text = read_persistent_wx_output()
    if WX_DRIBBLE_TARGET is None:
        return dribble_text
    return dribble_text


def get_logo_help(word: str) -> str:
    """Return bundled UCBLogo help text for one primitive name."""
    normalized = word.strip()
    if (
        not normalized
        or any(character.isspace() for character in normalized)
        or "/" in normalized
        or "\\" in normalized
        or normalized in {".", ".."}
    ):
        return "Error: Logo help requires a single primitive or word name."

    script_root = Path(__file__).resolve().parent.parent
    help_script = (
        script_root
        / ".github"
        / "skills"
        / "ucb-logo-help"
        / "scripts"
        / "get_help.py"
    )
    if not help_script.is_file():
        return f"Error: UCBLogo help lookup script not found: {help_script}"

    try:
        proc = subprocess.run(
            [sys.executable, str(help_script), "--", normalized],
            text=True,
            capture_output=True,
            timeout=10,
        )
    except KeyboardInterrupt:
        raise
    except subprocess.TimeoutExpired:
        return "Error: UCBLogo help lookup timed out."
    except FileNotFoundError:
        return "Error: Python interpreter not found for UCBLogo help lookup."
    except PermissionError:
        return "Error: UCBLogo help lookup script is not executable."

    output = proc.stdout.strip()
    error = proc.stderr.strip()
    if proc.returncode == 0:
        return output or "(No help text)"
    if error:
        return error
    return f"Error: UCBLogo help lookup failed for '{normalized}'."


def resolve_logo_binary(explicit_path: str | None = None) -> str | None:
    """Find an executable native UCBLogo binary in common local locations."""
    if explicit_path:
        candidate = Path(explicit_path).expanduser()
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
        return None

    environment_path = os.environ.get("UCBLOGO_BIN")
    if environment_path:
        candidate = Path(environment_path).expanduser()
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)

    path_binary = shutil.which("ucblogo")
    if path_binary:
        return path_binary

    script_root = Path(__file__).resolve().parent.parent
    candidates = (
        script_root / "ucblogo-code" / "ucblogo",
        script_root.parent / "ucblogo-code" / "ucblogo",
        script_root / "build-legacy" / "ucblogo",
    )
    for candidate in candidates:
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def find_dangerous_logo_word(code: str) -> str | None:
    """Return the first shell or filesystem word prohibited in safe mode."""
    match = _DANGEROUS_LOGO_WORD_PATTERN.search(code)
    if match is None:
        return None
    return match.group(1).lower()


def validate_logo_structure(code: str) -> str | None:
    """Reject truncated UCBLogo source before it reaches an interactive session."""
    vertical_bar = False
    stack: list[str] = []
    to_depth = 0
    for line in code.splitlines():
        in_comment = False
        quote_word = False
        bare_word = ""
        escaped = False

        def process_word() -> str | None:
            nonlocal to_depth
            word = bare_word.upper()
            if stack or vertical_bar or quote_word:
                return None
            if word == "TO":
                to_depth += 1
            elif word == "END":
                to_depth -= 1
                if to_depth < 0:
                    return "Unexpected END without TO."
            return None

        bare_word = ""
        for char_index, char in enumerate(line):
            if in_comment:
                break
            if (
                char == "!"
                and char_index + 1 < len(line)
                and line[char_index + 1] == "="
                and not vertical_bar
                and not quote_word
                and not stack
            ):
                return "!= is not UCBLogo; use <> or NOTEQUAL?."
            if (
                char == "%"
                and not vertical_bar
                and not quote_word
                and not stack
            ):
                return "% is not UCBLogo; use (MODULO num1 num2)."
            if escaped:
                escaped = False
                continue
            if char == "\\" and quote_word:
                escaped = True
                continue
            if char == ";" and not vertical_bar and not quote_word:
                if bare_word:
                    bare_word_error = process_word()
                    if bare_word_error is not None:
                        return bare_word_error
                    bare_word = ""
                in_comment = True
                break
            if char == "|" and not quote_word:
                if bare_word:
                    bare_word_error = process_word()
                    if bare_word_error is not None:
                        return bare_word_error
                    bare_word = ""
                vertical_bar = not vertical_bar
                continue
            if vertical_bar:
                continue
            if char == '"':
                if bare_word:
                    bare_word_error = process_word()
                    if bare_word_error is not None:
                        return bare_word_error
                    bare_word = ""
                quote_word = True
                continue
            if quote_word:
                if char.isspace() or char in "[](){}":
                    quote_word = False
                    if char.isspace():
                        continue
                else:
                    continue
            if char == "[":
                if bare_word:
                    bare_word_error = process_word()
                    if bare_word_error is not None:
                        return bare_word_error
                    bare_word = ""
                stack.append("[")
            elif char == "]":
                if bare_word:
                    bare_word = ""
                if not stack or stack[-1] != "[":
                    return "Unmatched closing square bracket."
                stack.pop()
            elif char == "(":
                if bare_word:
                    bare_word_error = process_word()
                    if bare_word_error is not None:
                        return bare_word_error
                    bare_word = ""
                stack.append("(")
            elif char == ")":
                if bare_word:
                    bare_word = ""
                if not stack or stack[-1] != "(":
                    return "Unmatched closing parenthesis."
                stack.pop()
            elif char == "{":
                if bare_word:
                    bare_word_error = process_word()
                    if bare_word_error is not None:
                        return bare_word_error
                    bare_word = ""
                stack.append("{")
            elif char == "}":
                if bare_word:
                    bare_word = ""
                if not stack or stack[-1] != "{":
                    return "Unmatched closing brace."
                stack.pop()
            elif char.isspace():
                if bare_word:
                    bare_word_error = process_word()
                    if bare_word_error is not None:
                        return bare_word_error
                    bare_word = ""
            else:
                bare_word += char

        if bare_word:
            bare_word_error = process_word()
            if bare_word_error is not None:
                return bare_word_error

    if vertical_bar:
        return "Unclosed vertical-bar word."
    if stack:
        opening = stack[-1]
        if opening == "[":
            return "Unclosed square bracket or list."
        if opening == "(":
            return "Unclosed parenthesis."
        return "Unclosed brace or array."
    if to_depth:
        return "Unclosed TO procedure; missing END."
    return None


def validate_source_only_response(content: str) -> str | None:
    """Reject prose or malformed source before source-only execution."""
    source = extract_source_only_response(content)
    if not source:
        return "Error: Source-only response contained no UCBLogo source."

    structure_error = validate_logo_structure(source)
    if structure_error is not None:
        return (
            "Error: Source-only response rejected as malformed UCBLogo: "
            f"{structure_error}"
        )

    first_line = source.splitlines()[0].strip()
    lower_line = first_line.lower()
    procedure_header = re.fullmatch(
        r"to\s+[A-Za-z0-9_.]+(?:\s+:[A-Za-z0-9_.]+)*",
        lower_line,
    )
    prose_starts = (
        "i ",
        "i'm ",
        "i'll ",
        "here ",
        "the ",
        "this ",
        "below ",
        "to calculate ",
        "to compute ",
    )
    if (
        procedure_header is None
        and first_line
        and lower_line.startswith(prose_starts)
    ):
        return (
            "Error: Source-only response rejected because it contains "
            "prose instead of UCBLogo source."
        )
    return None


def extract_source_only_response(content: str) -> str:
    """Strip an optional Markdown fence from a source-only model reply."""
    source = content.strip()
    if not source.startswith("```"):
        return source

    lines = source.splitlines()
    if lines and lines[0].startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].strip() == "```":
        lines = lines[:-1]
    return "\n".join(lines).strip()


def logo_result_needs_retry(result: str) -> bool:
    """Identify failed Logo execution so the chat loop can force a repair."""
    lowered = " ".join(result.lower().split())
    prompt_lines = [
        line.strip().lower()
        for line in result.splitlines()
        if line.strip()
    ]
    if any(
        line == "?"
        or line.startswith("? ")
        or line.startswith("?\t")
        for line in prompt_lines
    ):
        return True

    if (
        lowered.startswith("error:")
        or lowered.startswith("[stderr]")
        or lowered.startswith("error: ")
    ):
        return True

    error_markers = (
        "logo: fatal internal error",
        "out of space",
        "stack overflow",
        "turtle out of bounds",
        "doesn't like",
        "didn't output",
        "not enough inputs",
        "too many inputs",
        "too many (",
        "you don't say what to do",
        "has no value",
        "unexpected ')'",
        "unexpected ']'",
        "unexpected '}'",
        "i don't know how",
        "can't find catch tag",
        "is already defined",
        "stopping...",
        "already dribbling",
        "file system error",
        "assuming you mean",
        "assuming you meant",
        "shadowed",
        "throw \"error",
        "is a primitive",
        "can't use to",
        "without test",
        "couldn't initialize graphics",
        "macro returned",
        "can only use",
        "apply doesn't like",
        "end inside multi-line",
        "logo: out of memory",
        "bad default expression",
        "can't use output or stop",
        "i can't open",
        "can't open",
        "file already open",
        "file not open",
        "already open",
        "not open",
        "file not found",
        "runlist",
        "variable name",
        "not enough memory",
        "can't keyp",
        "warning:",
        "end expected",
        "to expected",
        "unmatched",
        "unclosed",
        "unexpected end",
        "could not send logo",
    )
    return any(marker in lowered for marker in error_markers)


def build_logo_retry_instruction(result: str) -> str:
    """Build an explicit protocol message for repairing and rerunning Logo."""
    return (
        "RETRY REQUIRED: the previous run_logo result failed:\n"
        f"{result}\n"
        "Analyze the exact error and Do not repeat the same failed source "
        "unchanged. Fix the complete UCBLogo source and address the exact "
        "reported root cause. For recursion, verify base cases and progress "
        "toward a base case. For loops, verify initialization, termination, "
        "and counter or accumulator updates. "
        "Assume UCBLogo is correct; diagnose the generated source, syntax, "
        "arity, variable scope, and control flow rather than blaming UCBLogo. "
        "If the output is ambiguous, use it as failure evidence and do not "
        "guess that the run succeeded. "
        "MUST retry with run_logo. Do not answer the user until run_logo "
        "succeeds with the requested result."
    )


def build_safe_prelude() -> str:
    """Shadow host-facing primitives during an isolated safe-mode run."""
    lines = ['make "redefp "true']
    for word in DANGEROUS_LOGO_WORDS:
        lines.append(
            f'define "{word} [[[args]] '
            f'[throw "error [Dangerous primitive {word} is disabled]]]'
        )
    return "\n".join(lines) + "\n"


def build_terminal_environment(
    logo_binary: str,
    directory: str,
) -> dict[str, str]:
    """Build the isolated environment shared by terminal Logo processes."""
    safe_environment = {
        "HOME": directory,
        "TMPDIR": directory,
        "LANG": "C.UTF-8",
        "TERM": "dumb",
        "LOGNAME": "logo-agent",
        "PATH": "",
    }
    binary_root = Path(logo_binary).resolve().parent
    runtime_library = binary_root / "logolib"
    runtime_help = binary_root / "helpfiles"
    runtime_csls = binary_root / "csls"
    if runtime_library.is_dir():
        safe_environment["LOGOLIB"] = str(runtime_library)
    if runtime_help.is_dir():
        safe_environment["LOGOHELP"] = str(runtime_help)
    if runtime_csls.is_dir():
        safe_environment["CSLS"] = str(runtime_csls)
    return safe_environment


def next_terminal_marker() -> str:
    """Create a turn marker that is unlikely to collide with Logo output."""
    global TERMINAL_MARKER_COUNTER
    TERMINAL_MARKER_COUNTER += 1
    return f"__UCBLOGO_AGENT_END_{os.getpid()}_{TERMINAL_MARKER_COUNTER}__"


def clean_terminal_output(output: str) -> str:
    """Remove terminal prompts and trailing whitespace from Logo output."""
    lines: list[str] = []
    for line in output.splitlines():
        if line:
            lines.append(line)
    if lines and lines[-1] == "? ":
        lines.pop()
    return "\n".join(lines).strip("\n").strip("\r")


def write_terminal_payload(file_descriptor: int, payload: bytes) -> bool:
    """Write a complete payload to a persistent terminal PTY."""
    remaining = memoryview(payload)
    while remaining:
        try:
            written = os.write(file_descriptor, remaining)
        except InterruptedError:
            continue
        except (BrokenPipeError, OSError):
            return False
        if written <= 0:
            return False
        remaining = remaining[written:]
    return True


def collect_persistent_terminal_output(
    process: subprocess.Popen[bytes],
    marker: str,
    timeout_seconds: int,
) -> tuple[str, str] | None:
    """Read persistent terminal output until its turn marker or timeout."""
    global TERMINAL_MASTER_FD
    if TERMINAL_MASTER_FD is None:
        return ("", "")

    marker_bytes = marker.encode("utf-8")
    stdout_bytes = bytearray()
    deadline = time.monotonic() + timeout_seconds
    master_fd = TERMINAL_MASTER_FD

    while time.monotonic() < deadline:
        remaining = deadline - time.monotonic()
        readable, _, _ = select.select(
            [master_fd],
            [],
            [],
            min(0.1, remaining),
        )
        if readable:
            try:
                chunk = os.read(master_fd, 4096)
            except OSError:
                chunk = b""
            if chunk:
                stdout_bytes.extend(chunk)

        marker_index = stdout_bytes.find(marker_bytes)
        if marker_index >= 0:
            prefix = bytes(stdout_bytes[:marker_index])
            stdout_text = clean_terminal_output(
                prefix.decode("utf-8", errors="replace")
            )
            return stdout_text, ""

        if process.poll() is not None:
            stdout_text = clean_terminal_output(
                bytes(stdout_bytes).decode("utf-8", errors="replace")
            )
            return_code = process.poll()
            return (
                stdout_text,
                f"Error: UCBLogo process closed before marker "
                f"(exit status {return_code}).",
            )

    return None


def close_terminal_logo() -> None:
    """Exit and clean the persistent terminal UCBLogo process."""
    global TERMINAL_PROCESS
    global TERMINAL_TEMP_DIRECTORY
    global TERMINAL_MASTER_FD

    process = TERMINAL_PROCESS
    directory = TERMINAL_TEMP_DIRECTORY
    master_fd = TERMINAL_MASTER_FD
    TERMINAL_PROCESS = None
    TERMINAL_TEMP_DIRECTORY = None
    TERMINAL_MASTER_FD = None

    if process is not None and process.poll() is None:
        try:
            if master_fd is not None:
                if not write_terminal_payload(master_fd, b"bye\r"):
                    raise BrokenPipeError
            process.wait(timeout=1)
        except (BrokenPipeError, OSError, subprocess.TimeoutExpired):
            process.terminate()
            try:
                process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=1)

    if master_fd is not None:
        try:
            os.close(master_fd)
        except OSError:
            pass

    if directory is not None:
        shutil.rmtree(directory, ignore_errors=True)


def start_persistent_terminal_logo(
    logo_binary: str,
    timeout_seconds: int = LOGO_TIMEOUT_SECONDS,
    allow_dangerous: bool = False,
) -> str | None:
    """Start one persistent terminal UCBLogo process and return an error."""
    global TERMINAL_PROCESS
    global TERMINAL_TEMP_DIRECTORY
    global TERMINAL_MASTER_FD

    if TERMINAL_PROCESS is not None and TERMINAL_PROCESS.poll() is None:
        return None
    close_terminal_logo()

    if os.name == "nt" or not hasattr(os, "openpty"):
        return "Error: Persistent terminal mode is Unix-only."

    directory = tempfile.mkdtemp(prefix="ucblogo-agent-")
    safe_environment = build_terminal_environment(logo_binary, directory)
    try:
        import termios

        master_fd, slave_fd = os.openpty()
        attributes = termios.tcgetattr(slave_fd)
        attributes[3] &= ~termios.ECHO
        termios.tcsetattr(slave_fd, termios.TCSAFLUSH, attributes)
        process = subprocess.Popen(
            [logo_binary],
            stdin=slave_fd,
            stdout=slave_fd,
            stderr=slave_fd,
            cwd=directory,
            env=safe_environment,
            bufsize=0,
        )
        os.close(slave_fd)
    except (FileNotFoundError, PermissionError, OSError) as exc:
        if "master_fd" in locals():
            os.close(master_fd)
        if "slave_fd" in locals():
            os.close(slave_fd)
        shutil.rmtree(directory, ignore_errors=True)
        return f"Error: Could not start UCBLogo: {exc}"

    TERMINAL_PROCESS = process
    TERMINAL_TEMP_DIRECTORY = Path(directory)
    TERMINAL_MASTER_FD = master_fd

    prelude = "" if allow_dangerous else build_safe_prelude()
    marker = next_terminal_marker()
    prelude_payload = prelude.replace("\n", "\r")
    startup_payload = (
        f"{prelude_payload}print \"|{marker}|\"\r"
    ).encode("utf-8")
    try:
        if not write_terminal_payload(master_fd, startup_payload):
            close_terminal_logo()
            return "Error: UCBLogo closed while starting."
    except (BrokenPipeError, OSError):
        close_terminal_logo()
        return "Error: UCBLogo closed while starting."

    startup_output = collect_persistent_terminal_output(
        process,
        marker,
        timeout_seconds,
    )
    if startup_output is None:
        close_terminal_logo()
        return (
            f"Error: UCBLogo startup timed out after {timeout_seconds}s."
        )
    startup_stdout, startup_stderr = startup_output
    if startup_stderr.startswith("Error: UCBLogo process closed"):
        close_terminal_logo()
        return startup_stderr
    return None


def run_persistent_logo(
    code: str,
    logo_binary: str,
    timeout_seconds: int = LOGO_TIMEOUT_SECONDS,
    allow_dangerous: bool = False,
) -> str:
    """Execute Logo in a persistent terminal interpreter."""
    global TERMINAL_PROCESS
    global TERMINAL_MASTER_FD

    structure_error = validate_logo_structure(code)
    if structure_error is not None:
        return f"Error: Refusing unbalanced UCBLogo source: {structure_error}"
    if not allow_dangerous:
        dangerous_word = find_dangerous_logo_word(code)
        if dangerous_word is not None:
            return (
                f"Error: Refusing dangerous UCBLogo primitive '{dangerous_word}'. "
                "Shell and filesystem access are disabled."
            )

    if TERMINAL_PROCESS is None or TERMINAL_PROCESS.poll() is not None:
        startup_error = start_persistent_terminal_logo(
            logo_binary,
            timeout_seconds,
            allow_dangerous,
        )
        if startup_error is not None:
            return startup_error

    process = TERMINAL_PROCESS
    if process is None or TERMINAL_MASTER_FD is None:
        return "Error: Persistent UCBLogo process is unavailable."

    marker = next_terminal_marker()
    code_payload = code.strip().replace("\n", "\r")
    payload = f'{code_payload}\rprint "|{marker}|"\r'.encode("utf-8")
    try:
        if not write_terminal_payload(TERMINAL_MASTER_FD, payload):
            close_terminal_logo()
            return "Error: UCBLogo process closed before execution."
    except (BrokenPipeError, OSError):
        close_terminal_logo()
        return "Error: UCBLogo process closed before execution."

    output = collect_persistent_terminal_output(
        process,
        marker,
        timeout_seconds,
    )
    if output is None:
        close_terminal_logo()
        return (
            f"Error: UCBLogo execution timed out after {timeout_seconds}s "
            "(check for infinite recursion or unclosed 'to' block)."
        )

    stdout_text, stderr_text = output
    if stderr_text.startswith("Error: UCBLogo process closed"):
        close_terminal_logo()
        if stdout_text:
            return f"{stdout_text}\n[STDERR]\n{stderr_text}"
        return stderr_text
    if stderr_text:
        stdout_text += f"\n[STDERR]\n{stderr_text}"
    return stdout_text or "(No output)"


def run_logo(
    code: str,
    logo_binary: str,
    timeout_seconds: int = LOGO_TIMEOUT_SECONDS,
    allow_dangerous: bool = False,
) -> str:
    """Execute a complete UCBLogo input and append a clean interpreter exit."""
    structure_error = validate_logo_structure(code)
    if structure_error is not None:
        return f"Error: Refusing unbalanced UCBLogo source: {structure_error}"
    prelude = ""
    if not allow_dangerous:
        dangerous_word = find_dangerous_logo_word(code)
        if dangerous_word is not None:
            return (
                f"Error: Refusing dangerous UCBLogo primitive '{dangerous_word}'. "
                "Shell and filesystem access are disabled."
            )
        prelude = build_safe_prelude()

    payload = f"{prelude}{code.strip()}\nbye\n"
    with tempfile.TemporaryDirectory(prefix="ucblogo-agent-") as directory:
        safe_environment = {
            "HOME": directory,
            "TMPDIR": directory,
            "LANG": "C.UTF-8",
            "TERM": "dumb",
            "LOGNAME": "logo-agent",
            "PATH": "",
        }
        binary_root = Path(logo_binary).resolve().parent
        runtime_library = binary_root / "logolib"
        runtime_help = binary_root / "helpfiles"
        runtime_csls = binary_root / "csls"
        if runtime_library.is_dir():
            safe_environment["LOGOLIB"] = str(runtime_library)
        if runtime_help.is_dir():
            safe_environment["LOGOHELP"] = str(runtime_help)
        if runtime_csls.is_dir():
            safe_environment["CSLS"] = str(runtime_csls)
        try:
            proc = subprocess.run(
                [logo_binary],
                input=payload,
                text=True,
                capture_output=True,
                timeout=timeout_seconds,
                cwd=directory,
                env=safe_environment,
            )
            output = proc.stdout.strip()
            if proc.stderr.strip():
                output += f"\n[STDERR]\n{proc.stderr.strip()}"
            if proc.returncode != 0:
                exit_error = (
                    f"Error: UCBLogo process exited with status "
                    f"{proc.returncode}"
                )
                if "[STDERR]\n" in output:
                    output += f"\n{exit_error}"
                else:
                    output += f"\n[STDERR]\n{exit_error}"
            return output or "(No output)"
        except subprocess.TimeoutExpired:
            return (
                f"Error: UCBLogo execution timed out after {timeout_seconds}s "
                "(check for infinite recursion or unclosed 'to' block)."
            )
        except FileNotFoundError:
            return f"Error: UCBLogo binary not found: {logo_binary}"
        except PermissionError:
            return f"Error: UCBLogo binary is not executable: {logo_binary}"
        except KeyboardInterrupt:
            raise


def classify_logo_execution(
    normalized_source: str,
    raw_output: str,
    duration_seconds: float,
) -> LogoExecutionResult:
    """Convert a terminal Logo return string into a structured result."""
    lowered = raw_output.lower()
    validation_error: str | None = None
    blocked_primitive: str | None = None
    timed_out = (
        raw_output.startswith("Error: UCBLogo execution timed out")
        or raw_output.startswith("Error: UCBLogo startup timed out")
    )

    if raw_output.startswith("Error: Refusing unbalanced UCBLogo source"):
        status = "malformed_source"
        validation_error = raw_output
    elif raw_output.startswith("Error: Refusing dangerous UCBLogo primitive"):
        status = "blocked"
        blocked_primitive = find_dangerous_logo_word(normalized_source)
    elif raw_output.startswith("Error: No executable UCBLogo binary found"):
        status = "no_binary"
    elif raw_output.startswith("Error: UCBLogo binary not found"):
        status = "no_binary"
    elif raw_output.startswith("Error: UCBLogo binary is not executable"):
        status = "no_binary"
    elif timed_out:
        status = "timeout"
    elif (
        raw_output.startswith("Error: UCBLogo process closed")
        or "[STDERR]\nError: UCBLogo process closed" in raw_output
        or "[STDERR]\nError: UCBLogo process exited" in raw_output
    ):
        status = "process_closed"
    elif logo_result_needs_retry(raw_output):
        status = "error"
    else:
        status = "success"

    stdout = raw_output
    stderr = ""
    marker = "[STDERR]\n"
    if marker in raw_output:
        stdout, stderr = raw_output.split(marker, 1)
    if status == "success" and stdout.strip() == "(No output)":
        stdout = ""

    return LogoExecutionResult(
        normalized_source=normalized_source,
        status=status,
        stdout=stdout.strip("\n"),
        stderr=stderr.strip("\n"),
        validation_error=validation_error,
        blocked_primitive=blocked_primitive,
        timed_out=timed_out,
        duration_seconds=duration_seconds,
        raw_output=raw_output,
    )


def execute_terminal_logo(
    code: str,
    *,
    logo_binary: str | None,
    persistent_terminal: bool,
    allow_dangerous: bool,
    timeout_seconds: int,
) -> LogoExecutionResult:
    """Execute source through one terminal-only structured result path."""
    started = time.perf_counter()
    normalized_source = code
    validation_error = validate_logo_structure(normalized_source)
    if validation_error is not None:
        raw_output = (
            "Error: Refusing unbalanced UCBLogo source: "
            f"{validation_error}"
        )
    elif logo_binary is None:
        raw_output = (
            "Error: No executable UCBLogo binary found. "
            "Build the Unix terminal target or pass --logo-bin."
        )
    elif not allow_dangerous:
        blocked_primitive = find_dangerous_logo_word(normalized_source)
        if blocked_primitive is not None:
            raw_output = (
                f"Error: Refusing dangerous UCBLogo primitive "
                f"'{blocked_primitive}'. "
                "Shell and filesystem access are disabled."
            )
        elif persistent_terminal:
            raw_output = run_persistent_logo(
                normalized_source,
                logo_binary,
                timeout_seconds=timeout_seconds,
                allow_dangerous=allow_dangerous,
            )
        else:
            raw_output = run_logo(
                normalized_source,
                logo_binary,
                timeout_seconds=timeout_seconds,
                allow_dangerous=allow_dangerous,
            )
    elif persistent_terminal:
        raw_output = run_persistent_logo(
            normalized_source,
            logo_binary,
            timeout_seconds=timeout_seconds,
            allow_dangerous=allow_dangerous,
        )
    else:
        raw_output = run_logo(
            normalized_source,
            logo_binary,
            timeout_seconds=timeout_seconds,
            allow_dangerous=allow_dangerous,
        )
    duration_seconds = time.perf_counter() - started
    return classify_logo_execution(
        normalized_source,
        raw_output,
        duration_seconds,
    )


def resolve_model_num_ctx(
    model: str,
    explicit_num_ctx: int | None,
    config_path: Path,
) -> int:
    """Resolve only context for compatibility with focused callers/tests."""
    settings, _overrides = resolve_model_request_settings(
        model,
        None,
        None,
        explicit_num_ctx,
        None,
        config_path,
    )
    return settings.num_ctx


def resolve_ollama_api(
    ollama_api: str,
    verbosity: str,
) -> str:
    """Resolve auto API selection for a response mode."""
    if ollama_api == "auto":
        return "generate" if verbosity == "source" else "chat"
    return ollama_api


def normalize_ollama_url(ollama_url: str) -> str:
    """Validate and normalize an Ollama HTTP(S) base URL or API endpoint."""
    candidate = ollama_url.strip().rstrip("/")
    if "://" not in candidate:
        candidate = f"http://{candidate}"
    parsed = urllib.parse.urlsplit(candidate)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError(
            "Ollama URL must use HTTP or HTTPS "
            "(for example http://127.0.0.1:11434)"
        )
    if not parsed.hostname:
        raise ValueError("Ollama URL must include a valid host.")
    if parsed.username or parsed.password:
        raise ValueError("Ollama URL must not include embedded credentials.")
    if parsed.query or parsed.fragment:
        raise ValueError("Ollama URL must not include a query or fragment.")
    try:
        port = parsed.port
    except ValueError as exc:
        raise ValueError("Ollama URL includes an invalid port.") from exc
    if port is not None and not 1 <= port <= 65535:
        raise ValueError("Ollama URL port must be from 1 through 65535.")
    path = parsed.path.rstrip("/")
    return urllib.parse.urlunsplit((
        parsed.scheme,
        parsed.netloc,
        path,
        "",
        "",
    ))


def resolve_ollama_endpoint(
    ollama_url: str,
    ollama_api: str,
) -> str:
    """Return the Ollama chat or generate endpoint for a configured URL."""
    normalized = normalize_ollama_url(ollama_url)
    parsed = urllib.parse.urlsplit(normalized)
    path = parsed.path.rstrip("/")
    if path.endswith("/api/chat") or path.endswith("/api/generate"):
        suffix = "/api/chat" if ollama_api == "chat" else "/api/generate"
        base_path = path.rsplit("/api/", 1)[0].rstrip("/")
        path = f"{base_path}{suffix}"
        return urllib.parse.urlunsplit((
            parsed.scheme,
            parsed.netloc,
            path,
            "",
            "",
        ))
    base_path = path.rstrip("/")
    path = f"{base_path}/api/{ollama_api}" if base_path else f"/api/{ollama_api}"
    return urllib.parse.urlunsplit((
        parsed.scheme,
        parsed.netloc,
        path,
        "",
        "",
    ))


def build_generate_messages(
    messages: list[JsonObject],
) -> tuple[str, str]:
    """Convert chat history into system and prompt fields for /api/generate."""
    system_prompt = ""
    prompt_lines: list[str] = []
    for message in messages:
        role = message.get("role")
        content = message.get("content")
        if not isinstance(role, str) or not isinstance(content, str):
            continue
        if role == "system":
            system_prompt = content
        elif role == "user":
            prompt_lines.append(f"User:\n{content}")
        elif role == "assistant":
            prompt_lines.append(f"Assistant:\n{content}")
        elif role == "tool":
            name = message.get("name")
            tool_name = name if isinstance(name, str) and name else "tool"
            prompt_lines.append(f"Tool ({tool_name}):\n{content}")
    prompt_lines.append("Assistant:")
    return system_prompt, "\n\n".join(prompt_lines)


def stream_generate_with_ollama(
    messages: list[JsonObject],
    model: str,
    think: bool,
    ollama_url: str = OLLAMA_GENERATE_URL,
    timeout_seconds: int = OLLAMA_TIMEOUT_SECONDS,
    temperature: float = DEFAULT_TEMPERATURE,
    top_p: float = DEFAULT_TOP_P,
    num_ctx: int = DEFAULT_NUM_CTX,
    num_predict: int = DEFAULT_NUM_PREDICT,
    generate_stop: list[str] | None = None,
) -> JsonObject:
    """Stream one stateless Ollama /api/generate response."""
    turn_started = time.perf_counter()
    system_prompt, prompt = build_generate_messages(messages)
    request_options: JsonObject = {
        "temperature": temperature,
        "top_p": top_p,
        "num_ctx": num_ctx,
        "num_predict": num_predict,
    }
    if generate_stop:
        request_options["stop"] = generate_stop
    req = urllib.request.Request(
        ollama_url,
        data=json.dumps({
            "model": model,
            "system": system_prompt,
            "prompt": prompt,
            "stream": True,
            "think": think,
            "options": request_options,
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )

    full_response: list[str] = []
    full_thinking: list[str] = []
    turn_stats: JsonObject = {}
    in_thinking = False
    in_content = False
    done_seen = False
    done_reason: str | None = None

    try:
        with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
            for raw_line in resp:
                line = raw_line.decode("utf-8").strip()
                if not line:
                    continue
                chunk = _decode_json_object(line)
                thinking_piece = chunk.get("thinking")
                if isinstance(thinking_piece, str) and thinking_piece:
                    if not in_thinking:
                        print("\n  [Thinking]\n", end="", flush=True)
                        in_thinking = True
                    print(thinking_piece, end="", flush=True)
                    full_thinking.append(thinking_piece)
                response_piece = chunk.get("response")
                if isinstance(response_piece, str) and response_piece:
                    if in_thinking:
                        print("\n  [/Thinking]\n", end="", flush=True)
                        in_thinking = False
                    if not in_content:
                        print("\nQwen: ", end="", flush=True)
                        in_content = True
                    print(response_piece, end="", flush=True)
                    full_response.append(response_piece)
                if chunk.get("done") is True:
                    done_seen = True
                    reason = chunk.get("done_reason")
                    if isinstance(reason, str):
                        done_reason = reason
                    for field_name in (
                        "prompt_eval_count",
                        "eval_count",
                        "prompt_eval_duration",
                        "eval_duration",
                        "load_duration",
                        "total_duration",
                    ):
                        if field_name in chunk:
                            turn_stats[field_name] = chunk[field_name]
                    if in_thinking:
                        print("\n  [/Thinking]", flush=True)
                    if in_content:
                        print("\n", flush=True)
                    break
    except urllib.error.HTTPError as exc:
        raise OllamaError(
            f"Ollama HTTP error {exc.code}: {exc.reason}"
        ) from exc
    except urllib.error.URLError as exc:
        raise OllamaError(
            f"Could not connect to Ollama at {ollama_url}: {exc.reason}"
        ) from exc
    except TimeoutError as exc:
        raise OllamaError(
            f"Ollama request timed out after {timeout_seconds}s"
        ) from exc
    except (
        http.client.HTTPException,
        ConnectionResetError,
        BrokenPipeError,
        OSError,
    ) as exc:
        raise OllamaError(
            f"Ollama generate stream failed at {ollama_url}: {exc}"
        ) from exc

    if not done_seen:
        raise OllamaError(
            f"Ollama generate stream ended before done=true at {ollama_url}"
        )
    if done_reason in {"length", "cancelled", "error", "incomplete"}:
        raise OllamaError(
            f"Ollama generate stopped with done_reason={done_reason}"
        )

    assembled_msg: JsonObject = {
        "role": "assistant",
        "content": "".join(full_response),
    }
    if full_thinking:
        assembled_msg["thinking"] = "".join(full_thinking)
    turn_stats["wall_latency_seconds"] = (
        time.perf_counter() - turn_started
    )
    assembled_msg["_stats"] = turn_stats
    return assembled_msg


def stream_chat_with_ollama(
    messages: list[JsonObject],
    model: str,
    think: bool,
    ollama_url: str = OLLAMA_URL,
    timeout_seconds: int = OLLAMA_TIMEOUT_SECONDS,
    temperature: float = DEFAULT_TEMPERATURE,
    top_p: float = DEFAULT_TOP_P,
    num_ctx: int = DEFAULT_NUM_CTX,
    num_predict: int = DEFAULT_NUM_PREDICT,
) -> JsonObject:
    """Stream one Ollama chat response and assemble its model message."""
    turn_started = time.perf_counter()
    req = urllib.request.Request(
        ollama_url,
        data=json.dumps({
            "model": model,
            "messages": messages,
            "tools": TOOLS,
            "stream": True,
            "think": think,
            "options": {
                "temperature": temperature,
                "top_p": top_p,
                "num_ctx": num_ctx,
                "num_predict": num_predict,
            },
        }).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )

    full_thinking: list[str] = []
    full_content: list[str] = []
    tool_calls: list[JsonObject] = []
    in_thinking = False
    in_content = False
    turn_stats: JsonObject = {}
    done_seen = False
    done_reason: str | None = None

    try:
        with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
            for raw_line in resp:
                line = raw_line.decode("utf-8").strip()
                if not line:
                    continue

                chunk = _decode_json_object(line)
                msg = _as_object(chunk.get("message"))
                if msg is None:
                    msg = {}

                thinking_piece = msg.get("thinking")
                if isinstance(thinking_piece, str) and thinking_piece:
                    if not in_thinking:
                        print("\n  [Thinking]\n", end="", flush=True)
                        in_thinking = True
                    print(thinking_piece, end="", flush=True)
                    full_thinking.append(thinking_piece)

                content_piece = msg.get("content")
                if isinstance(content_piece, str) and content_piece:
                    if in_thinking:
                        print("\n  [/Thinking]\n", end="", flush=True)
                        in_thinking = False
                    if not in_content:
                        print("\nQwen: ", end="", flush=True)
                        in_content = True
                    print(content_piece, end="", flush=True)
                    full_content.append(content_piece)

                raw_tool_calls = msg.get("tool_calls")
                if isinstance(raw_tool_calls, list):
                    for raw_call in raw_tool_calls:
                        call = _as_object(raw_call)
                        if call is not None:
                            tool_calls.append(call)

                if chunk.get("done") is True:
                    done_seen = True
                    reason = chunk.get("done_reason")
                    if isinstance(reason, str):
                        done_reason = reason
                    for field in (
                        "prompt_eval_count",
                        "eval_count",
                        "prompt_eval_duration",
                        "eval_duration",
                        "load_duration",
                        "total_duration",
                    ):
                        if field in chunk:
                            turn_stats[field] = chunk[field]
                    if in_thinking:
                        print("\n  [/Thinking]", flush=True)
                    if in_content:
                        print("\n", flush=True)
                    break
    except urllib.error.HTTPError as exc:
        raise OllamaError(
            f"Ollama HTTP error {exc.code}: {exc.reason}"
        ) from exc
    except urllib.error.URLError as exc:
        raise OllamaError(
            f"Could not connect to Ollama at {ollama_url}: {exc.reason}"
        ) from exc
    except TimeoutError as exc:
        raise OllamaError(
            f"Ollama request timed out after {timeout_seconds}s"
        ) from exc
    except (
        http.client.HTTPException,
        ConnectionResetError,
        BrokenPipeError,
        OSError,
    ) as exc:
        raise OllamaError(
            f"Ollama chat stream failed at {ollama_url}: {exc}"
        ) from exc

    if not done_seen:
        raise OllamaError(
            f"Ollama chat stream ended before done=true at {ollama_url}"
        )
    if done_reason in {"length", "cancelled", "error", "incomplete"}:
        raise OllamaError(
            f"Ollama chat stopped with done_reason={done_reason}"
        )

    assembled_msg: JsonObject = {
        "role": "assistant",
        "content": "".join(full_content),
    }
    if full_thinking:
        assembled_msg["thinking"] = "".join(full_thinking)
    if tool_calls:
        assembled_msg["tool_calls"] = tool_calls
    turn_stats["wall_latency_seconds"] = (
        time.perf_counter() - turn_started
    )
    assembled_msg["_stats"] = turn_stats

    return assembled_msg


def prompt_id_for_text(prompt: str) -> str:
    """Create a stable short identifier for a prompt-suite item."""
    digest = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
    return f"prompt-{digest[:12]}"


def load_prompt_specs(
    prompts_file: str,
    default_tag: str | None,
    default_verbosity: str,
) -> list[PromptSpec]:
    """Load a plain-text or JSONL prompt suite."""
    path = Path(prompts_file).expanduser()
    if not path.is_file():
        raise SystemExit(f"--prompts-file is not a file: {path}")
    suite_hash = hashlib.sha256(path.read_bytes()).hexdigest()
    suite_id = path.name

    specs: list[PromptSpec] = []
    if path.suffix.lower() == ".jsonl":
        for line_number, raw_line in enumerate(
            path.read_text(encoding="utf-8").splitlines(),
            start=1,
        ):
            line = raw_line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise SystemExit(
                    f"Invalid JSONL at {path}:{line_number}: {exc.msg}"
                ) from exc
            if not isinstance(item, dict):
                raise SystemExit(
                    f"JSONL prompt at {path}:{line_number} must be an object."
                )
            prompt = item.get("prompt")
            if not isinstance(prompt, str) or not prompt.strip():
                raise SystemExit(
                    f"JSONL prompt at {path}:{line_number} needs a nonempty "
                    "\"prompt\" string."
                )
            prompt = prompt.strip()
            prompt_id_value = item.get("prompt_id")
            if prompt_id_value is not None:
                if not isinstance(prompt_id_value, str) or not prompt_id_value.strip():
                    raise SystemExit(
                        f"JSONL prompt at {path}:{line_number} has an invalid "
                        "\"prompt_id\"."
                    )
                prompt_id = prompt_id_value.strip()
            else:
                prompt_id = prompt_id_for_text(prompt)

            tag_value = item.get("tag", default_tag)
            if tag_value is not None and not isinstance(
                tag_value,
                (str, list),
            ):
                raise SystemExit(
                    f"JSONL prompt at {path}:{line_number} has an invalid "
                    "\"tag\"."
                )
            if isinstance(tag_value, list):
                if not all(
                    isinstance(value, str) and value.strip()
                    for value in tag_value
                ):
                    raise SystemExit(
                        f"JSONL prompt at {path}:{line_number} has an invalid "
                        "\"tag\" list."
                    )

            verbosity = item.get("verbosity", default_verbosity)
            if verbosity not in ("source", "terse", "verbose"):
                raise SystemExit(
                    f"JSONL prompt at {path}:{line_number} has an invalid "
                    "\"verbosity\"."
                )

            expected_stdout = item.get("expected_stdout")
            if expected_stdout is not None and not isinstance(
                expected_stdout,
                str,
            ):
                raise SystemExit(
                    f"JSONL prompt at {path}:{line_number} has an invalid "
                    "\"expected_stdout\"."
                )
            expected_source_kind = item.get("expected_source_kind")
            if expected_source_kind is not None and not isinstance(
                expected_source_kind,
                str,
            ):
                raise SystemExit(
                    f"JSONL prompt at {path}:{line_number} has an invalid "
                    "\"expected_source_kind\"."
                )
            difficulty = item.get("difficulty")
            if difficulty is not None and not isinstance(difficulty, str):
                raise SystemExit(
                    f"JSONL prompt at {path}:{line_number} has an invalid "
                    "\"difficulty\"."
                )

            specs.append(
                PromptSpec(
                    prompt_id=prompt_id,
                    prompt=prompt,
                    tag=tag_value,
                    verbosity=verbosity,
                    expected_stdout=expected_stdout,
                    expected_source_kind=expected_source_kind,
                    difficulty=difficulty,
                    suite_id=suite_id,
                    suite_hash=suite_hash,
                )
            )
    else:
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            prompt = raw_line.strip()
            if not prompt or prompt.startswith("#"):
                continue
            specs.append(
                PromptSpec(
                    prompt_id=prompt_id_for_text(prompt),
                    prompt=prompt,
                    tag=default_tag,
                    verbosity=default_verbosity,
                    suite_id=suite_id,
                    suite_hash=suite_hash,
                )
            )
    return specs


def normalize_stdout_oracle(
    stdout: str,
    source: str | None = None,
) -> str:
    """Normalize terminal noise for prompt-oracle comparison."""
    logo_banner_lines = {
        "Welcome to Berkeley Logo",
        "Thank you for using Logo.",
        "Have a nice day.",
    }
    procedure_names = {
        match.group(1).lower()
        for match in re.finditer(
            r"(?im)^\s*to\s+([^\s;]+)",
            source or "",
        )
    }
    normalized_lines = [
        line.strip()
        for line in stdout.strip().splitlines()
        if line.strip()
    ]
    return "\n".join(
        line
        for line in normalized_lines
        if not (
            line in logo_banner_lines
            or line.startswith("Welcome to Berkeley Logo")
            or line.startswith("Thank you for using Logo.")
            or line.startswith("Have a nice day.")
            or any(
                line.lower() == f"{name} defined"
                for name in procedure_names
            )
        )
    )


def append_trajectory_record(
    trajectory_file: Path,
    *,
    prompt: PromptSpec,
    model: str,
    teacher_backend: str,
    agent_version: str,
    backend: str,
    ollama_api: str,
    persistent_terminal: bool,
    verbosity: str,
    think: bool,
    include_thinking: bool,
    temperature: float,
    top_p: float,
    num_ctx: int,
    num_predict: int,
    messages: list[JsonObject],
    tracker: TrajectoryTracker,
    generate_stop: list[str] | None = None,
    model_request_config: JsonObject | None = None,
) -> None:
    """Append one standalone task record to JSONL."""
    trajectory_file.parent.mkdir(parents=True, exist_ok=True)
    clean_messages: list[JsonObject] = []
    assistant_thinking: list[JsonObject] = []
    for message_index, message in enumerate(messages):
        clean_message = {
            key: value
            for key, value in message.items()
            if key != "_stats"
            and key != "thinking"
        }
        clean_messages.append(clean_message)
        thinking = message.get("thinking")
        if include_thinking and isinstance(thinking, str) and thinking:
            assistant_thinking.append({
                "message_index": message_index,
                "content": thinking,
            })

    oracle_status = "not_applicable"
    oracle_match: bool | None = None
    if prompt.expected_stdout is not None:
        if tracker.final_status in {"success"}:
            final_source = (
                tracker.executions[-1].normalized_source
                if tracker.executions
                else None
            )
            oracle_match = (
                normalize_stdout_oracle(
                    tracker.final_stdout,
                    final_source,
                )
                == normalize_stdout_oracle(prompt.expected_stdout)
            )
            oracle_status = "matched" if oracle_match else "mismatch"
        else:
            oracle_status = "not_evaluated"

    if oracle_status == "mismatch":
        status = "oracle_mismatch"
    elif tracker.timed_out:
        status = "timeout"
    elif tracker.blocked_primitive is not None:
        status = "blocked"
    elif tracker.final_run_ok is True:
        status = "success"
    elif tracker.final_run_ok is False:
        status = "failed"
    else:
        status = "no_run"

    executions: list[JsonObject] = []
    for execution in tracker.executions:
        source_hash = hashlib.sha256(
            execution.normalized_source.encode("utf-8")
        ).hexdigest()
        executions.append({
            "source_hash": source_hash,
            "status": execution.status,
            "stdout": execution.stdout,
            "stderr": execution.stderr,
            "validation_error": execution.validation_error,
            "blocked_primitive": execution.blocked_primitive,
            "timed_out": execution.timed_out,
            "duration_seconds": execution.duration_seconds,
            "raw_output": execution.raw_output,
        })

    record: JsonObject = {
        "schema_version": 1,
        "timestamp": datetime.datetime.now().astimezone().isoformat(),
        "prompt_id": prompt.prompt_id,
        "prompt_suite": {
            "id": prompt.suite_id,
            "sha256": prompt.suite_hash,
        },
        "agent_version": agent_version,
        "tag": prompt.tag,
        "teacher": {
            "model": model,
            "backend": teacher_backend,
        },
        "backend": backend,
        "ollama_api": ollama_api,
        "persistent_logo": persistent_terminal,
        "verbosity": verbosity,
        "think": think,
        "sampling": {
            "temperature": temperature,
            "top_p": top_p,
            "num_ctx": num_ctx,
            "num_predict": num_predict,
            **(
                {"stop": generate_stop}
                if ollama_api == "generate" and generate_stop
                else {}
            ),
        },
        "model_request_config": model_request_config,
        "prompt_oracle": {
            "expected_stdout": prompt.expected_stdout,
            "expected_source_kind": prompt.expected_source_kind,
            "difficulty": prompt.difficulty,
            "status": oracle_status,
            "match": oracle_match,
        },
        "assistant_thinking": assistant_thinking,
        "tools": TOOLS if ollama_api == "chat" else [],
        "messages": clean_messages,
        "outcome": {
            "status": status,
            "model_turns": tracker.model_turns,
            "logo_runs": tracker.logo_runs,
            "help_calls": tracker.help_calls,
            "retry_attempts": tracker.retry_attempts,
            "had_intermediate_error": tracker.had_intermediate_error,
            "final_run_ok": tracker.final_run_ok,
            "blocked_primitive": tracker.blocked_primitive,
            "timed_out": tracker.timed_out,
            "final_status": tracker.final_status,
            "final_stdout": tracker.final_stdout,
            "final_stderr": tracker.final_stderr,
            "executions": executions,
        },
    }
    encoded = (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8")
    with trajectory_file.open("ab") as handle:
        handle.write(encoded)
        handle.flush()
        os.fsync(handle.fileno())


def close_and_report_exit(
    display: str | None,
    chat_log: Path | None,
) -> None:
    """Close persistent Logo state and print session paths once."""
    close_terminal_logo()
    close_wx_render_mirror()
    close_wx_stdio()
    close_wx_dribble(display)
    report_exit_paths(chat_log)


def parse_args() -> argparse.Namespace:
    """Parse terminal-agent command-line options."""
    parser = argparse.ArgumentParser(
        description="Interactive UCBLogo agent powered by local Ollama.",
    )
    parser.add_argument(
        "--think",
        action="store_true",
        help="Enable model thinking/reasoning mode (disabled by default for faster tool calls).",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"Ollama model tag to use (default: {DEFAULT_MODEL}).",
    )
    parser.add_argument(
        "--logo-bin",
        default=None,
        help="Path to the Unix UCBLogo executable.",
    )
    parser.add_argument(
        "--no-persistent-logo",
        dest="persistent_terminal",
        action="store_false",
        help="Start a fresh Unix UCBLogo process for each run_logo call.",
    )
    parser.add_argument(
        "--ollama-url",
        default=OLLAMA_URL,
        help=(
            "Ollama API host or chat/generate endpoint "
            f"(default: {OLLAMA_URL})."
        ),
    )
    parser.add_argument(
        "--ollama-api",
        choices=("auto", "chat", "generate"),
        default="auto",
        help=(
            "Ollama request API: source verbosity uses generate in auto mode; "
            "chat is used for terse and verbose, unless explicitly selected."
        ),
    )
    parser.add_argument(
        "--generate-stop",
        action="append",
        default=[],
        help="Stop text for /api/generate requests (repeatable).",
    )
    parser.add_argument(
        "--logo-timeout",
        type=int,
        default=LOGO_TIMEOUT_SECONDS,
        help=f"UCBLogo timeout in seconds (default: {LOGO_TIMEOUT_SECONDS}).",
    )
    parser.add_argument(
        "--ollama-timeout",
        type=int,
        default=OLLAMA_TIMEOUT_SECONDS,
        help=f"Ollama timeout in seconds (default: {OLLAMA_TIMEOUT_SECONDS}).",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=None,
        help="Ollama sampling temperature (overrides model config).",
    )
    parser.add_argument(
        "--top-p",
        type=float,
        default=None,
        help="Ollama nucleus sampling value (overrides model config).",
    )
    parser.add_argument(
        "--num-ctx",
        type=int,
        default=None,
        help=(
            "Ollama context window size "
            "(overrides model-config/default context selection)."
        ),
    )
    parser.add_argument(
        "--model-config",
        type=Path,
        default=DEFAULT_MODEL_CONFIG_PATH,
        help=f"Model settings JSON (default: {DEFAULT_MODEL_CONFIG_PATH}).",
    )
    parser.add_argument(
        "--num-predict",
        type=int,
        default=None,
        help=(
            "Maximum generated tokens "
            f"(source: {SOURCE_NUM_PREDICT}; prose: {DEFAULT_NUM_PREDICT})."
        ),
    )
    parser.add_argument(
        "--allow-dangerous-logo",
        action="store_true",
        help=(
            "Allow shell and filesystem primitives. Disabled by default "
            "for terminal safety."
        ),
    )
    parser.add_argument(
        "--repair-invalid-logo",
        action="store_true",
        help=(
            "Opt in to automatic model repair/retry after invalid Logo "
            "(disabled by default for training-data capture)."
        ),
    )
    parser.add_argument(
        "--prompt",
        default=None,
        help="Send one prompt, print the result, and exit.",
    )
    parser.add_argument(
        "--prompts-file",
        default=None,
        help=(
            "Read standalone prompts from plain text or JSONL. "
            "--prompt and --prompts-file are mutually exclusive."
        ),
    )
    parser.add_argument(
        "--trajectory-file",
        default=None,
        help=(
            "Append standalone prompt trajectories as JSONL. "
            "Interactive chat is not captured unless opted in."
        ),
    )
    parser.add_argument(
        "--dataset-tag",
        default=None,
        help="Default tag written into prompt trajectory records.",
    )
    parser.add_argument(
        "--teacher-model",
        default=None,
        help="Teacher model name recorded in trajectories (default: --model).",
    )
    parser.add_argument(
        "--teacher-backend",
        choices=("ollama", "github-copilot", "other"),
        default="ollama",
        help="Backend used to generate teacher trajectories.",
    )
    parser.add_argument(
        "--agent-version",
        default="development",
        help="Agent revision or version recorded in trajectory metadata.",
    )
    parser.add_argument(
        "--log-interactive-trajectories",
        action="store_true",
        help="Opt in to trajectory capture for interactive chat turns.",
    )
    parser.add_argument(
        "--include-thinking",
        action="store_true",
        help=(
            "Retain assistant thinking fields in exported trajectory JSONL "
            "(excluded by default)."
        ),
    )
    parser.add_argument(
        "--verbosity",
        choices=("source", "terse", "verbose"),
        default="terse",
        help="Model response style: source-only, terse, or verbose.",
    )
    parser.add_argument(
        "--history-file",
        default=None,
        help="Persistent readline history file (default: ~/.cache/ucblogo-agent/history).",
    )
    parser.add_argument(
        "--no-history",
        action="store_true",
        help="Disable readline history loading and saving.",
    )
    parser.add_argument(
        "--backend",
        choices=("terminal", "wx"),
        default="terminal",
        help="Logo execution backend: terminal or persistent wx GUI.",
    )
    parser.add_argument(
        "--wx-bin",
        default=None,
        help="Path to the wx UCBLogo executable.",
    )
    parser.add_argument(
        "--wx-display",
        default=None,
        help="X11 display for wx UCBLogo (default: $DISPLAY).",
    )
    parser.add_argument(
        "--wx-mirror",
        action="store_true",
        help=(
            "Run an optional wx turtle renderer beside the terminal backend. "
            "wx receives complete successful source without affecting results."
        ),
    )
    parser.add_argument(
        "--wx-mirror-dir",
        default=None,
        help="Directory for the wx render-mirror source handoff.",
    )
    parser.add_argument(
        "--wx-stdio",
        action="store_true",
        help=(
            "Experimental: use stdin/stdout instead of X11 and dribble "
            "for wx UCBLogo."
        ),
    )
    parser.add_argument(
        "--dribble-dir",
        default=None,
        help="Directory for saved wx dribble transcripts.",
    )
    parser.add_argument(
        "--chat-log-dir",
        default=None,
        help="Directory for timestamped chat logs.",
    )
    parser.add_argument(
        "--no-chat-log",
        action="store_true",
        help="Disable chat transcript logging.",
    )
    return parser.parse_args()


def main() -> int:
    """Run the interactive terminal chat loop."""
    global WX_MIRROR_INPUT
    global WX_MIRROR_PROCESS
    args = parse_args()
    if args.prompt is not None and args.prompts_file is not None:
        raise SystemExit("--prompt and --prompts-file are mutually exclusive.")
    if args.log_interactive_trajectories and args.trajectory_file is None:
        raise SystemExit(
            "--log-interactive-trajectories requires --trajectory-file."
        )
    if args.include_thinking and args.trajectory_file is None:
        raise SystemExit("--include-thinking requires --trajectory-file.")
    if args.logo_timeout <= 0:
        raise SystemExit("--logo-timeout must be greater than zero.")
    if args.ollama_timeout <= 0:
        raise SystemExit("--ollama-timeout must be greater than zero.")
    if (
        args.temperature is not None
        and not 0.0 <= args.temperature <= 2.0
    ):
        raise SystemExit("--temperature must be from 0.0 through 2.0.")
    if (
        args.top_p is not None
        and not 0.0 < args.top_p <= 1.0
    ):
        raise SystemExit("--top-p must be greater than 0.0 and at most 1.0.")
    if args.num_ctx is not None and args.num_ctx <= 0:
        raise SystemExit("--num-ctx must be greater than zero.")
    if args.num_predict is not None and args.num_predict <= 0:
        raise SystemExit("--num-predict must be greater than zero.")
    if args.wx_mirror and args.backend != "terminal":
        raise SystemExit("--wx-mirror requires --backend terminal.")
    try:
        args.ollama_url = normalize_ollama_url(args.ollama_url)
    except ValueError as exc:
        raise SystemExit(f"Invalid --ollama-url: {exc}") from exc

    try:
        model_settings, explicit_overrides = resolve_model_request_settings(
            args.model,
            args.temperature,
            args.top_p,
            args.num_ctx,
            args.num_predict,
            args.model_config.expanduser(),
        )
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Invalid --model-config: {exc}") from exc
    effective_temperature = model_settings.temperature
    effective_top_p = model_settings.top_p
    effective_num_ctx = model_settings.num_ctx
    effective_num_predict = model_settings.num_predict
    startup_ollama_api = resolve_ollama_api(
        args.ollama_api,
        args.verbosity,
    )
    composed_model_config = build_composed_model_config(
        args.model,
        args.model_config.expanduser(),
        model_settings,
        explicit_overrides,
        args.ollama_url,
        startup_ollama_api,
        args.think,
        args.generate_stop,
        args.backend,
        args.persistent_terminal,
    )

    trajectory_file = (
        Path(args.trajectory_file).expanduser()
        if args.trajectory_file is not None
        else None
    )
    if trajectory_file is not None:
        trajectory_file.parent.mkdir(parents=True, exist_ok=True)
        composed_config_path = (
            trajectory_file.parent / "composed-model-config.json"
        )
        composed_config_path.write_text(
            json.dumps(
                composed_model_config,
                indent=2,
                ensure_ascii=False,
            ) + "\n",
            encoding="utf-8",
        )
    teacher_model = args.teacher_model or args.model
    batch_prompt_specs: list[PromptSpec] = []
    if args.prompts_file is not None:
        batch_prompt_specs = load_prompt_specs(
            args.prompts_file,
            args.dataset_tag,
            args.verbosity,
        )
        if not batch_prompt_specs:
            raise SystemExit(
                f"--prompts-file contains no prompts: {args.prompts_file}"
            )

    logo_binary = (
        resolve_wx_binary(args.wx_bin)
        if args.backend == "wx"
        else resolve_logo_binary(args.logo_bin)
    )
    wx_mirror_binary = (
        resolve_wx_binary(args.wx_bin)
        if args.wx_mirror
        else None
    )
    chat_log: Path | None = None
    if not args.no_chat_log:
        try:
            chat_log = create_chat_log(
                chat_log_directory(args.chat_log_dir),
                args.backend,
                args.model,
                args.verbosity,
                composed_model_config,
            )
            print(f"Chat log: {chat_log}")
        except OSError as exc:
            print(f"[Warning]: Could not create chat log: {exc}")
    if args.backend == "wx" and logo_binary is not None:
        try:
            window_id = ensure_wx_session(
                logo_binary,
                display=args.wx_display,
                wx_stdio=args.wx_stdio,
            )
            if args.wx_stdio:
                print(f"wx stdio: ON (window {window_id})")
            else:
                dribble_source, dribble_target = start_persistent_wx_dribble(
                    logo_binary,
                    dribble_directory(args.dribble_dir),
                    display=args.wx_display,
                )
                print(f"wx window: {window_id}")
                print(f"wx dribble: {dribble_target}")
            atexit.register(
                close_and_report_exit,
                args.wx_display,
                chat_log,
            )
        except RuntimeError as exc:
            print(f"[Warning]: {exc}")
    elif args.backend == "terminal":
        if logo_binary is not None and args.persistent_terminal:
            startup_error = start_persistent_terminal_logo(
                logo_binary,
                timeout_seconds=args.logo_timeout,
                allow_dangerous=args.allow_dangerous_logo,
            )
            if startup_error is not None:
                print(f"[Warning]: {startup_error}")
        if args.wx_mirror:
            if wx_mirror_binary is None:
                print(
                    "[Warning]: wx render mirror is disabled because no wx "
                    "UCBLogo binary was found. Pass --wx-bin or set "
                    "UCBLOGO_WX_BIN."
                )
            else:
                try:
                    WX_MIRROR_INPUT, WX_MIRROR_PROCESS = (
                        start_wx_render_mirror(
                            wx_mirror_binary,
                            wx_mirror_directory(args.wx_mirror_dir),
                            display=args.wx_display,
                        )
                    )
                    print(f"wx render mirror: ON ({WX_MIRROR_INPUT})")
                except (OSError, RuntimeError) as exc:
                    print(f"[Warning]: Could not start wx render mirror: {exc}")
        atexit.register(
            close_and_report_exit,
            None,
            chat_log,
        )
    messages: list[JsonObject] = [
        {"role": "system", "content": build_system_prompt(args.verbosity)},
    ]

    think_status = "ON" if args.think else "OFF"
    print(
        f"Connected to {args.model} | Thinking: {think_status} "
        f"| Max turns: {MAX_RETRIES}"
    )
    print(
        f"Ollama: temperature={effective_temperature}, "
        f"top_p={effective_top_p}, num_ctx={effective_num_ctx}, "
        f"num_predict={effective_num_predict}"
    )
    print(f"Ollama API: {startup_ollama_api}")
    if trajectory_file is not None:
        capture_status = "ON" if (
            batch_prompt_specs
            or args.prompt is not None
            or args.log_interactive_trajectories
        ) else "OFF"
        print(
            f"Trajectory file: {trajectory_file} "
            f"(capture={capture_status}, "
            f"thinking={'ON' if args.include_thinking else 'OFF'})"
        )
    load_stats = get_ollama_load_stats(args.ollama_url)
    print(format_ollama_load_stats(load_stats))
    print(f"Response verbosity: {args.verbosity}")
    print(f"Execution backend: {args.backend}")
    if args.backend == "terminal":
        persistence_status = "ON" if args.persistent_terminal else "OFF"
        print(f"Terminal persistence: {persistence_status}")
        print(
            "wx render mirror: "
            f"{'ON' if WX_MIRROR_PROCESS is not None else 'OFF'}"
        )
    if logo_binary:
        print(f"UCBLogo: {logo_binary}")
    else:
        if args.backend == "wx":
            print(
                "wx UCBLogo: NOT FOUND "
                "(pass --wx-bin or set UCBLOGO_WX_BIN)."
            )
        else:
            print(
                "UCBLogo: NOT FOUND "
                "(build the Unix terminal target or pass --logo-bin)."
            )
    restriction_status = "OFF" if args.allow_dangerous_logo else "ON"
    print(f"Shell/filesystem restrictions: {restriction_status}")

    readline_module: ReadlineModule | None = None
    if (
        args.prompt is None
        and args.prompts_file is None
        and not args.no_history
    ):
        history_file = resolve_history_file(args.history_file)
        readline_module, history_warning = configure_readline(history_file)
        if history_warning:
            print(f"[Warning]: {history_warning}")
        elif readline_module is not None:
            print(f"Prompt history: {history_file}")
        atexit.register(
            save_readline_history,
            readline_module,
            history_file,
        )

    print("Type 'exit' to quit.\n")

    one_shot_prompt = args.prompt
    batch_prompt_index = 0
    request_failures = 0
    while True:
        current_prompt: PromptSpec | None = None
        effective_verbosity = args.verbosity
        effective_num_predict = model_settings.num_predict
        effective_tag = args.dataset_tag
        if batch_prompt_specs:
            if batch_prompt_index >= len(batch_prompt_specs):
                break
            current_prompt = batch_prompt_specs[batch_prompt_index]
            batch_prompt_index += 1
            effective_verbosity = (
                current_prompt.verbosity
                if current_prompt.verbosity is not None
                else args.verbosity
            )
            effective_tag = (
                current_prompt.tag
                if current_prompt.tag is not None
                else args.dataset_tag
            )
            messages = [
                {"role": "system", "content": build_system_prompt(effective_verbosity)}
            ]
            if args.backend == "terminal" and args.persistent_terminal:
                close_terminal_logo()
            user_input = current_prompt.prompt
        elif one_shot_prompt is not None:
            user_input = one_shot_prompt.strip()
            current_prompt = PromptSpec(
                prompt_id=prompt_id_for_text(user_input),
                prompt=user_input,
                tag=args.dataset_tag,
                verbosity=args.verbosity,
            )
        else:
            try:
                user_input = input("You: ").strip()
            except EOFError:
                print()
                break
            except KeyboardInterrupt:
                print("\n[Stopped: Interrupted]\n")
                return 130

            if readline_module is not None and user_input:
                readline_module.add_history(user_input)
        if user_input.lower() in {"exit", "quit"}:
            break
        if not user_input:
            continue
        if current_prompt is None:
            current_prompt = PromptSpec(
                prompt_id=prompt_id_for_text(user_input),
                prompt=user_input,
                tag=args.dataset_tag,
                verbosity=args.verbosity,
            )

        append_chat_log(chat_log, "User", user_input)
        messages.append({"role": "user", "content": user_input})
        logo_retry_result: str | None = None
        tracker = TrajectoryTracker()

        for attempt in range(1, MAX_RETRIES + 1):
            effective_ollama_api = resolve_ollama_api(
                args.ollama_api,
                effective_verbosity,
            )
            effective_ollama_url = resolve_ollama_endpoint(
                args.ollama_url,
                effective_ollama_api,
            )
            if (
                effective_ollama_api == "generate"
                and messages
                and messages[0].get("role") == "system"
            ):
                messages[0] = {
                    "role": "system",
                    "content": build_generate_system_prompt(
                        effective_verbosity
                    ),
                }
            try:
                if effective_ollama_api == "generate":
                    msg = stream_generate_with_ollama(
                        messages,
                        model=args.model,
                        think=args.think,
                        ollama_url=effective_ollama_url,
                        timeout_seconds=args.ollama_timeout,
                        temperature=effective_temperature,
                        top_p=effective_top_p,
                        num_ctx=effective_num_ctx,
                        num_predict=effective_num_predict,
                        generate_stop=args.generate_stop,
                    )
                else:
                    msg = stream_chat_with_ollama(
                        messages,
                        model=args.model,
                        think=args.think,
                        ollama_url=effective_ollama_url,
                        timeout_seconds=args.ollama_timeout,
                        temperature=effective_temperature,
                        top_p=effective_top_p,
                        num_ctx=effective_num_ctx,
                        num_predict=effective_num_predict,
                    )
            except OllamaError as exc:
                print(f"\n[Error]: {exc}\n")
                tracker.record_error("ollama_error")
                request_failures += 1
                break
            except KeyboardInterrupt:
                print("\n[Stopped: Interrupted]\n")
                return 130

            tracker.record_model_turn()
            raw_stats = msg.get("_stats")
            if isinstance(raw_stats, dict):
                print(f"\n{format_turn_stats(raw_stats)}\n")
                append_chat_log(chat_log, "Stats", "", raw_stats)
            chat_msg = {
                key: value
                for key, value in msg.items()
                if key != "_stats"
            }
            assistant_content = msg.get("content")
            if isinstance(assistant_content, str) and assistant_content:
                append_chat_log(chat_log, "Assistant", assistant_content)
            messages.append(chat_msg)

            tool_calls = parse_tool_calls(msg.get("tool_calls"))
            if not tool_calls:
                if effective_verbosity == "source":
                    content = msg.get("content")
                    if isinstance(content, str):
                        source_error = validate_source_only_response(content)
                        if source_error is not None:
                            result = source_error
                            tracker.record_malformed_source()
                            print(f"\n  Logo output:\n{result}\n")
                            append_chat_log(
                                chat_log,
                                "Tool: run_logo",
                                result,
                            )
                            messages.append({
                                "role": "tool",
                                "name": "run_logo",
                                "content": result,
                            })
                            logo_retry_result = result
                            if attempt < MAX_RETRIES:
                                tracker.record_retry()
                                instruction = build_logo_retry_instruction(result)
                                append_chat_log(
                                    chat_log,
                                    "Retry",
                                    instruction,
                                )
                                messages.append({
                                    "role": "user",
                                    "content": instruction,
                                })
                                continue
                            break
                        source = extract_source_only_response(content)
                        if source:
                            print(
                                f"\n  [Attempt {attempt}/{MAX_RETRIES} "
                                "- Running Logo]\n"
                                f"{source}\n  [/Running Logo]"
                            )
                            if args.backend == "wx":
                                if logo_binary is None:
                                    result = (
                                        "Error: No wx UCBLogo binary found. "
                                        "Pass --wx-bin or set UCBLOGO_WX_BIN."
                                    )
                                else:
                                    try:
                                        result = run_wx_logo(
                                            source,
                                            logo_binary,
                                            dribble_directory(args.dribble_dir),
                                            display=args.wx_display,
                                            allow_dangerous=args.allow_dangerous_logo,
                                            wx_stdio=args.wx_stdio,
                                            timeout_seconds=args.logo_timeout,
                                        )
                                    except KeyboardInterrupt:
                                        print("\n[Stopped: Interrupted]\n")
                                        return 130
                            else:
                                try:
                                    execution = execute_terminal_logo(
                                        source,
                                        logo_binary=logo_binary,
                                        persistent_terminal=args.persistent_terminal,
                                        allow_dangerous=args.allow_dangerous_logo,
                                        timeout_seconds=args.logo_timeout,
                                    )
                                except KeyboardInterrupt:
                                    print("\n[Stopped: Interrupted]\n")
                                    return 130
                                tracker.record_execution(execution)
                                result = execution.raw_output
                                publish_wx_render_source(source, execution)
                            print(f"\n  Logo output:\n{result}\n")
                            append_chat_log(
                                chat_log,
                                "Tool: run_logo",
                                result,
                            )
                            messages.append({
                                "role": "tool",
                                "name": "run_logo",
                                "content": result,
                            })
                            if logo_result_needs_retry(result):
                                logo_retry_result = result
                                if attempt < MAX_RETRIES:
                                    tracker.record_retry()
                                    instruction = build_logo_retry_instruction(result)
                                    append_chat_log(
                                        chat_log,
                                        "Retry",
                                        instruction,
                                    )
                                    messages.append({
                                        "role": "user",
                                        "content": instruction,
                                    })
                                    continue
                                break
                            logo_retry_result = None
                break

            for name, arguments in tool_calls:
                if name == "get_logo_help":
                    tracker.record_help_call()
                    word = arguments.get("word")
                    if not isinstance(word, str) or not word.strip():
                        result = (
                            "Error: get_logo_help requires a non-empty "
                            "'word' string."
                        )
                        tracker.record_error("invalid_tool_arguments")
                        print(
                            f"\n  [Attempt {attempt}/{MAX_RETRIES} "
                            "- Looking Up Logo Help]\n"
                        )
                    else:
                        print(
                            f"\n  [Attempt {attempt}/{MAX_RETRIES} "
                            f"- Looking Up Logo Help: {word}]\n"
                        )
                        try:
                            result = get_logo_help(word)
                        except KeyboardInterrupt:
                            print("\n[Stopped: Interrupted]\n")
                            return 130
                    print(f"  [Help]: {result}\n")
                    append_chat_log(chat_log, "Tool: get_logo_help", result)
                    messages.append({
                        "role": "tool",
                        "name": "get_logo_help",
                        "content": result,
                    })
                elif name == "run_logo":
                    code = arguments.get("code")
                    if not isinstance(code, str) or not code.strip():
                        result = "Error: run_logo requires a non-empty string 'code'."
                        tracker.record_malformed_source()
                        print(
                            f"\n  [Attempt {attempt}/{MAX_RETRIES} "
                            "- Running Logo]\n"
                        )
                    else:
                        print(
                            f"\n  [Attempt {attempt}/{MAX_RETRIES} - Running Logo]"
                            f"\n{code}\n  [/Running Logo]"
                        )
                        if args.backend == "wx":
                            if logo_binary is None:
                                result = (
                                    "Error: No wx UCBLogo binary found. "
                                    "Pass --wx-bin or set UCBLOGO_WX_BIN."
                                )
                            else:
                                try:
                                    result = run_wx_logo(
                                        code,
                                        logo_binary,
                                        dribble_directory(args.dribble_dir),
                                        display=args.wx_display,
                                        allow_dangerous=args.allow_dangerous_logo,
                                        wx_stdio=args.wx_stdio,
                                        timeout_seconds=args.logo_timeout,
                                    )
                                except KeyboardInterrupt:
                                    print("\n[Stopped: Interrupted]\n")
                                    return 130
                        else:
                            try:
                                execution = execute_terminal_logo(
                                    code,
                                    logo_binary=logo_binary,
                                    persistent_terminal=args.persistent_terminal,
                                    allow_dangerous=args.allow_dangerous_logo,
                                    timeout_seconds=args.logo_timeout,
                                )
                            except KeyboardInterrupt:
                                print("\n[Stopped: Interrupted]\n")
                                return 130
                            tracker.record_execution(execution)
                            result = execution.raw_output
                            publish_wx_render_source(code, execution)
                    print(f"\n  Logo output:\n{result}\n")
                    append_chat_log(chat_log, "Tool: run_logo", result)
                    messages.append({
                        "role": "tool",
                        "name": "run_logo",
                        "content": result,
                    })
                    if logo_result_needs_retry(result):
                        logo_retry_result = result
                        if attempt < MAX_RETRIES:
                            tracker.record_retry()
                            instruction = build_logo_retry_instruction(result)
                            append_chat_log(chat_log, "Retry", instruction)
                            messages.append({
                                "role": "user",
                                "content": instruction,
                            })
                        logo_retry_result = None
                    else:
                        logo_retry_result = None
                else:
                    result = f"Error: unknown tool '{name}'."
                    tracker.record_error("unknown_tool")
                    print(f"\n  [Unknown Tool]: {name}\n")
                    print(f"  [Output]: {result}\n")
                    messages.append({
                        "role": "tool",
                        "name": name,
                        "content": result,
                    })
        else:
            print(f"\n[Stopped: Reached max {MAX_RETRIES} attempts without a final answer.]\n")

        should_capture = (
            trajectory_file is not None
            and (
                bool(batch_prompt_specs)
                or one_shot_prompt is not None
                or args.log_interactive_trajectories
            )
        )
        if (
            should_capture
            and trajectory_file is not None
            and current_prompt is not None
        ):
            append_trajectory_record(
                trajectory_file,
                prompt=current_prompt,
                model=teacher_model,
                teacher_backend=args.teacher_backend,
                agent_version=args.agent_version,
                backend=args.backend,
                ollama_api=resolve_ollama_api(
                    args.ollama_api,
                    effective_verbosity,
                ),
                persistent_terminal=args.persistent_terminal,
                verbosity=effective_verbosity,
                think=args.think,
                include_thinking=args.include_thinking,
                temperature=effective_temperature,
                top_p=effective_top_p,
                num_ctx=effective_num_ctx,
                num_predict=effective_num_predict,
                messages=messages,
                tracker=tracker,
                generate_stop=args.generate_stop,
                model_request_config=composed_model_config,
            )

        if one_shot_prompt is not None:
            break
    return 1 if request_failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
