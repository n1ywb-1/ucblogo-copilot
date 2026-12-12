#!/usr/bin/env python3
"""Terminal agent that lets a local Ollama model run UCBLogo code."""

from __future__ import annotations

import argparse
import atexit
import importlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import urllib.parse
from pathlib import Path
from typing import Protocol, TypeAlias, cast

OLLAMA_URL = "http://localhost:11434/api/chat"
DEFAULT_MODEL = "hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL"
MAX_RETRIES = 5
OLLAMA_TIMEOUT_SECONDS = 300
LOGO_TIMEOUT_SECONDS = 10
DEFAULT_TEMPERATURE = 0.05
DEFAULT_TOP_P = 0.9
DEFAULT_NUM_CTX = 8192
DEFAULT_NUM_PREDICT = 512
SOURCE_NUM_PREDICT = 32

DANGEROUS_LOGO_WORDS = (
    "chdir",
    "close",
    "closeall",
    "copyfile",
    "createfile",
    "deletefile",
    "directory",
    "dribble",
    "editfile",
    "ed",
    "edall",
    "edit",
    "editor",
    "epspict",
    "erasefile",
    "export",
    "getenv",
    "import",
    "load",
    "loadpict",
    "mkdir",
    "netaccept",
    "netclose",
    "netconnect",
    "netlisten",
    "netreceive",
    "netsend",
    "netshutdown",
    "netselect",
    "nodribble",
    "open",
    "openappend",
    "openread",
    "openupdate",
    "openwrite",
    "po",
    "poall",
    "prefix",
    "reader",
    "renamefile",
    "rmdir",
    "save",
    "savepict",
    "savel",
    "saves",
    "setenv",
    "setlibloc",
    "setprefix",
    "setread",
    "seteditor",
    "setwrite",
    "shell",
    "system",
    "udpclose",
    "udpopen",
    "udpreceive",
    "udpsend",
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

DEFAULT_HISTORY_FILE = Path(
    "~/.cache/ucblogo-agent/history"
).expanduser()
WX_PROCESS: subprocess.Popen[bytes] | None = None
WX_WINDOW_ID: str | None = None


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
- Example: TO square :n / OUTPUT :n * :n / END / PRINT square 3 prints 9. Do not replace multiplication with REPEAT.
- Semicolon starts a comment; vertical bars delimit one literal word containing spaces or punctuation, e.g. |hello world|.
- RUN runs instruction lists; RUNRESULT collects the value of an instruction list.
- Variables are dynamically scoped. MAKE changes the nearest/local binding; LOCALMAKE creates a local binding.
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
8. If `run_logo` returns an error or unexpected output, analyze the exact UCBLogo error message, fix the bug, and re-run `run_logo`."""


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
    parsed_url = urllib.parse.urlparse(ollama_url)
    ps_url = parsed_url._replace(path="/api/ps", query="", fragment="").geturl()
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
        focused = subprocess.run(
            [
                "xdotool",
                "windowfocus",
                "--sync",
                window_id,
            ],
            env=environment,
            capture_output=True,
            timeout=5,
        )
        if focused.returncode != 0:
            return False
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
        entered = subprocess.run(
            [
                "xdotool",
                "key",
                "--clearmodifiers",
                "Return",
            ],
            env=environment,
            capture_output=True,
            timeout=5,
        )
        return entered.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def dribble_directory(explicit_path: str | None = None) -> Path:
    """Return the directory used for saved wx dribble transcripts."""
    if explicit_path:
        return Path(explicit_path).expanduser()
    return Path("~/.cache/ucblogo-agent/dribbles").expanduser()


def run_wx_logo(
    code: str,
    wx_binary: str,
    dribble_dir: Path,
    display: str | None = None,
    allow_dangerous: bool = False,
) -> str:
    """Send Logo to a persistent wx session and save a dribble transcript."""
    normalized = normalize_logo_code(code)
    if not allow_dangerous:
        dangerous_word = find_dangerous_logo_word(normalized)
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

    binary_root = Path(wx_binary).resolve().parent
    if WX_WINDOW_ID is None:
        WX_WINDOW_ID = find_wx_window(display)
    if WX_PROCESS is None or WX_PROCESS.poll() is not None:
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
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                cwd=str(binary_root),
            )
        except (FileNotFoundError, PermissionError, OSError) as exc:
            return f"Error: Could not start wx UCBLogo: {exc}"

    deadline = time.monotonic() + 30.0
    while WX_WINDOW_ID is None and time.monotonic() < deadline:
        time.sleep(0.25)
        WX_WINDOW_ID = find_wx_window(display)
    if WX_WINDOW_ID is None:
        return (
            "Error: wx UCBLogo started but no visible "
            "\"Berkeley Logo\" window was found."
        )

    dribble_dir.mkdir(parents=True, exist_ok=True)
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    transcript_name = f"ucblogo-{timestamp}.log"
    transcript = dribble_dir / transcript_name
    counter = 1
    while transcript.exists():
        transcript_name = f"ucblogo-{timestamp}-{counter}.log"
        transcript = dribble_dir / transcript_name
        counter += 1

    if not send_wx_line(
        WX_WINDOW_ID,
        f'dribble "{transcript_name}',
        display,
    ):
        return "Error: Could not send dribble setup to wx UCBLogo."
    time.sleep(0.15)

    for line in normalized.splitlines():
        if line.strip() and not send_wx_line(
            WX_WINDOW_ID,
            line,
            display,
        ):
            send_wx_line(WX_WINDOW_ID, "nodribble", display)
            return "Error: Could not send Logo code to wx UCBLogo."

    if not send_wx_line(WX_WINDOW_ID, "nodribble", display):
        return "Error: Could not close the wx UCBLogo dribble."

    deadline = time.monotonic() + 5.0
    while time.monotonic() < deadline:
        source_candidates: list[Path] = []
        if WX_PROCESS is not None:
            proc_cwd = Path(f"/proc/{WX_PROCESS.pid}/cwd")
            if proc_cwd.exists():
                source_candidates.append(proc_cwd / transcript_name)
        source_candidates.append(Path.cwd() / transcript_name)
        source_candidates.append(binary_root / transcript_name)

        for source in source_candidates:
            if source.is_file():
                try:
                    text = source.read_text(
                        encoding="utf-8",
                        errors="replace",
                    )
                except OSError:
                    continue
                if text:
                    try:
                        shutil.copyfile(source, transcript)
                    except OSError as exc:
                        return (
                            f"Error: Could not save wx dribble "
                            f"{source}: {exc}"
                        )
                    return f"{text.strip()}\n[Dribble]: {transcript}"
        time.sleep(0.1)
    return f"Error: Dribble transcript was not produced: {transcript}"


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


def normalize_logo_code(code: str) -> str:
    """Normalize known ambiguous multiword PRINT and SHOW forms."""
    normalized_lines: list[str] = []
    pattern = re.compile(
        r"(?P<indent>\s*)(?P<command>PRINT|PR|SHOW)\s+"
        r'"(?P<phrase>[^"\[\]]*\s[^"\[\]]*)\s*$',
        re.IGNORECASE,
    )
    for line in code.splitlines():
        match = pattern.fullmatch(line)
        if match is None:
            normalized_lines.append(line)
            continue
        indent = match.group("indent")
        command = match.group("command")
        phrase = match.group("phrase").strip()
        normalized_lines.append(f"{indent}{command} [{phrase}]")
    return "\n".join(normalized_lines)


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


def build_safe_prelude() -> str:
    """Shadow host-facing primitives during an isolated safe-mode run."""
    lines = ['make "redefp "true']
    for word in DANGEROUS_LOGO_WORDS:
        lines.append(
            f'define "{word} [[[args]] '
            f'[throw "error [Dangerous primitive {word} is disabled]]]'
        )
    return "\n".join(lines) + "\n"


def run_logo(
    code: str,
    logo_binary: str,
    timeout_seconds: int = LOGO_TIMEOUT_SECONDS,
    allow_dangerous: bool = False,
) -> str:
    """Execute a complete UCBLogo input and append a clean interpreter exit."""
    code = normalize_logo_code(code)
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
        "--ollama-url",
        default=OLLAMA_URL,
        help=f"Ollama chat API URL (default: {OLLAMA_URL}).",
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
        default=DEFAULT_TEMPERATURE,
        help=f"Ollama sampling temperature (default: {DEFAULT_TEMPERATURE}).",
    )
    parser.add_argument(
        "--top-p",
        type=float,
        default=DEFAULT_TOP_P,
        help=f"Ollama nucleus sampling value (default: {DEFAULT_TOP_P}).",
    )
    parser.add_argument(
        "--num-ctx",
        type=int,
        default=DEFAULT_NUM_CTX,
        help=f"Ollama context window size (default: {DEFAULT_NUM_CTX}).",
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
        "--prompt",
        default=None,
        help="Send one prompt, print the result, and exit.",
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
        "--dribble-dir",
        default=None,
        help="Directory for saved wx dribble transcripts.",
    )
    return parser.parse_args()


def main() -> None:
    """Run the interactive terminal chat loop."""
    args = parse_args()
    if args.logo_timeout <= 0:
        raise SystemExit("--logo-timeout must be greater than zero.")
    if args.ollama_timeout <= 0:
        raise SystemExit("--ollama-timeout must be greater than zero.")
    if not 0.0 <= args.temperature <= 2.0:
        raise SystemExit("--temperature must be from 0.0 through 2.0.")
    if not 0.0 < args.top_p <= 1.0:
        raise SystemExit("--top-p must be greater than 0.0 and at most 1.0.")
    if args.num_ctx <= 0:
        raise SystemExit("--num-ctx must be greater than zero.")
    if args.num_predict is not None and args.num_predict <= 0:
        raise SystemExit("--num-predict must be greater than zero.")

    num_predict = args.num_predict
    if num_predict is None:
        num_predict = (
            SOURCE_NUM_PREDICT
            if args.verbosity == "source"
            else DEFAULT_NUM_PREDICT
        )

    logo_binary = (
        resolve_wx_binary(args.wx_bin)
        if args.backend == "wx"
        else resolve_logo_binary(args.logo_bin)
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
        f"Ollama: temperature={args.temperature}, top_p={args.top_p}, "
        f"num_ctx={args.num_ctx}, num_predict={num_predict}"
    )
    load_stats = get_ollama_load_stats(args.ollama_url)
    print(format_ollama_load_stats(load_stats))
    print(f"Response verbosity: {args.verbosity}")
    print(f"Execution backend: {args.backend}")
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
    if args.prompt is None and not args.no_history:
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
    while True:
        if one_shot_prompt is not None:
            user_input = one_shot_prompt.strip()
        else:
            try:
                user_input = input("You: ").strip()
            except EOFError:
                print()
                break
            except KeyboardInterrupt:
                print("\n[Stopped: Interrupted]\n")
                return
            if readline_module is not None and user_input:
                readline_module.add_history(user_input)
        if user_input.lower() in {"exit", "quit"}:
            break
        if not user_input:
            continue

        messages.append({"role": "user", "content": user_input})

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                msg = stream_chat_with_ollama(
                    messages,
                    model=args.model,
                    think=args.think,
                    ollama_url=args.ollama_url,
                    timeout_seconds=args.ollama_timeout,
                    temperature=args.temperature,
                    top_p=args.top_p,
                    num_ctx=args.num_ctx,
                    num_predict=num_predict,
                )
            except OllamaError as exc:
                print(f"\n[Error]: {exc}\n")
                break
            except KeyboardInterrupt:
                print("\n[Stopped: Interrupted]\n")
                return

            raw_stats = msg.get("_stats")
            if isinstance(raw_stats, dict):
                print(f"\n{format_turn_stats(raw_stats)}\n")
            chat_msg = {
                key: value
                for key, value in msg.items()
                if key != "_stats"
            }
            messages.append(chat_msg)

            tool_calls = parse_tool_calls(msg.get("tool_calls"))
            if not tool_calls:
                if args.verbosity == "source":
                    content = msg.get("content")
                    if isinstance(content, str):
                        source = extract_source_only_response(content)
                        if source:
                            print(
                                f"\n  [Attempt {attempt}/{MAX_RETRIES} "
                                "- Running Logo]\n"
                                f"{source}\n  [/Running Logo]"
                            )
                            if logo_binary is None:
                                if args.backend == "wx":
                                    result = (
                                        "Error: No wx UCBLogo binary found. "
                                        "Pass --wx-bin or set UCBLOGO_WX_BIN."
                                    )
                                else:
                                    result = (
                                        "Error: No executable UCBLogo binary found. "
                                        "Build the Unix terminal target or pass "
                                        "--logo-bin."
                                    )
                            else:
                                try:
                                    if args.backend == "wx":
                                        result = run_wx_logo(
                                            source,
                                            logo_binary,
                                            dribble_directory(args.dribble_dir),
                                            display=args.wx_display,
                                            allow_dangerous=args.allow_dangerous_logo,
                                        )
                                    else:
                                        result = run_logo(
                                            source,
                                            logo_binary,
                                            timeout_seconds=args.logo_timeout,
                                            allow_dangerous=args.allow_dangerous_logo,
                                        )
                                except KeyboardInterrupt:
                                    print("\n[Stopped: Interrupted]\n")
                                    return
                            print(f"\n  Logo output:\n{result}\n")
                break

            for name, arguments in tool_calls:
                if name == "get_logo_help":
                    word = arguments.get("word")
                    if not isinstance(word, str) or not word.strip():
                        result = (
                            "Error: get_logo_help requires a non-empty "
                            "'word' string."
                        )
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
                            return
                    print(f"  [Help]: {result}\n")
                    messages.append({
                        "role": "tool",
                        "content": result,
                    })
                elif name == "run_logo":
                    code = arguments.get("code")
                    if not isinstance(code, str) or not code.strip():
                        result = "Error: run_logo requires a non-empty string 'code'."
                        print(
                            f"\n  [Attempt {attempt}/{MAX_RETRIES} "
                            "- Running Logo]\n"
                        )
                    else:
                        print(
                            f"\n  [Attempt {attempt}/{MAX_RETRIES} - Running Logo]"
                            f"\n{code}\n  [/Running Logo]"
                        )
                        if logo_binary is None:
                            if args.backend == "wx":
                                result = (
                                    "Error: No wx UCBLogo binary found. "
                                    "Pass --wx-bin or set UCBLOGO_WX_BIN."
                                )
                            else:
                                result = (
                                    "Error: No executable UCBLogo binary found. "
                                    "Build the Unix terminal target or pass --logo-bin."
                                )
                        else:
                            try:
                                if args.backend == "wx":
                                    result = run_wx_logo(
                                        code,
                                        logo_binary,
                                        dribble_directory(args.dribble_dir),
                                        display=args.wx_display,
                                        allow_dangerous=args.allow_dangerous_logo,
                                    )
                                else:
                                    result = run_logo(
                                        code,
                                        logo_binary,
                                        timeout_seconds=args.logo_timeout,
                                        allow_dangerous=args.allow_dangerous_logo,
                                    )
                            except KeyboardInterrupt:
                                print("\n[Stopped: Interrupted]\n")
                                return
                    print(f"\n  Logo output:\n{result}\n")
                    messages.append({
                        "role": "tool",
                        "content": result,
                    })
                else:
                    result = f"Error: unknown tool '{name}'."
                    print(f"\n  [Unknown Tool]: {name}\n")
                    print(f"  [Output]: {result}\n")
                    messages.append({
                        "role": "tool",
                        "content": result,
                    })
        else:
            print(f"\n[Stopped: Reached max {MAX_RETRIES} attempts without a final answer.]\n")

        if one_shot_prompt is not None:
            break


if __name__ == "__main__":
    main()
