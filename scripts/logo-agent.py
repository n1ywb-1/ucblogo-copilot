#!/usr/bin/env python3
"""Terminal agent that lets a local Ollama model run UCBLogo code."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import TypeAlias

OLLAMA_URL = "http://localhost:11434/api/chat"
DEFAULT_MODEL = "hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL"
MAX_RETRIES = 5
OLLAMA_TIMEOUT_SECONDS = 300
LOGO_TIMEOUT_SECONDS = 10
DEFAULT_TEMPERATURE = 0.05
DEFAULT_TOP_P = 0.9
DEFAULT_NUM_CTX = 4096
DEFAULT_NUM_PREDICT = 512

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
        default=DEFAULT_NUM_PREDICT,
        help=f"Maximum generated tokens (default: {DEFAULT_NUM_PREDICT}).",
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
    if args.num_predict <= 0:
        raise SystemExit("--num-predict must be greater than zero.")

    logo_binary = resolve_logo_binary(args.logo_bin)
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
        f"num_ctx={args.num_ctx}, num_predict={args.num_predict}"
    )
    print(f"Response verbosity: {args.verbosity}")
    if logo_binary:
        print(f"UCBLogo: {logo_binary}")
    else:
        print(
            "UCBLogo: NOT FOUND "
            "(build the Unix terminal target or pass --logo-bin)."
        )
    restriction_status = "OFF" if args.allow_dangerous_logo else "ON"
    print(f"Shell/filesystem restrictions: {restriction_status}")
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
                    num_predict=args.num_predict,
                )
            except OllamaError as exc:
                print(f"\n[Error]: {exc}\n")
                break
            except KeyboardInterrupt:
                print("\n[Stopped: Interrupted]\n")
                return

            messages.append(msg)

            tool_calls = parse_tool_calls(msg.get("tool_calls"))
            if not tool_calls:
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
                            result = (
                                "Error: No executable UCBLogo binary found. "
                                "Build the Unix terminal target or pass --logo-bin."
                            )
                        else:
                            try:
                                result = run_logo(
                                    code,
                                    logo_binary,
                                    timeout_seconds=args.logo_timeout,
                                    allow_dangerous=args.allow_dangerous_logo,
                                )
                            except KeyboardInterrupt:
                                print("\n[Stopped: Interrupted]\n")
                                return
                    print(f"  [Output]: {result}\n")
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
