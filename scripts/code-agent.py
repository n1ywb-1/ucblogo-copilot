#!/usr/bin/env python3
"""Generate framework-independent code with a local Ollama model."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Sequence, TypeAlias


DEFAULT_MODEL = (
    "hf.co/sylvester-francis/"
    "typescript-slm-1.5b-full:Q4_K_M"
)
DEFAULT_OLLAMA_URL = "http://127.0.0.1:11434"
DEFAULT_TIMEOUT_SECONDS = 180

JsonObject: TypeAlias = dict[str, object]


class CodeAgentError(RuntimeError):
    """An Ollama HTTP, protocol, or connection error."""


def normalize_ollama_url(ollama_url: str) -> str:
    """Validate and normalize an Ollama host or API endpoint."""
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
    return urllib.parse.urlunsplit((
        parsed.scheme,
        parsed.netloc,
        parsed.path.rstrip("/"),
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
        suffix = f"/api/{ollama_api}"
        base_path = path.rsplit("/api/", 1)[0].rstrip("/")
        path = f"{base_path}{suffix}"
    else:
        base_path = path.rstrip("/")
        path = (
            f"{base_path}/api/{ollama_api}"
            if base_path
            else f"/api/{ollama_api}"
        )
    return urllib.parse.urlunsplit((
        parsed.scheme,
        parsed.netloc,
        path,
        "",
        "",
    ))


def extract_code_response(content: str) -> str:
    """Strip one surrounding Markdown fence and normalize whitespace."""
    code = content.strip()
    if not code:
        return ""
    if not code.startswith("```"):
        return code

    lines = code.splitlines()
    if lines and lines[0].startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].strip() == "```":
        lines = lines[:-1]
    return "\n".join(lines).strip()


def build_generate_request(
    model: str,
    prompt: str,
    language: str,
    runtime: str,
    num_ctx: int,
    num_predict: int,
    temperature: float,
    top_p: float,
    prompt_variant: str = "baseline",
    prompt_profile: str = "auto",
) -> JsonObject:
    """Build a stateless code-only Ollama generate request."""
    if prompt_profile == "browser-esm":
        system_prompt = (
            "Browser JavaScript ES module. Return code only. "
            "No prose or Markdown fences."
        )
        prompt_text = f"Task: {prompt}"
    elif prompt_profile == "dom-aria":
        system_prompt = (
            "Browser JavaScript DOM snippet. Return code only. "
            "Use native DOM methods and ARIA attributes. "
            "No prose or fences."
        )
        prompt_text = f"Task: {prompt}"
    elif prompt_profile == "node-cjs":
        system_prompt = (
            "Node.js JavaScript CommonJS. Return code only. "
            "Use module.exports. No prose or fences."
        )
        prompt_text = f"Task: {prompt}"
    elif prompt_profile == "web-component":
        system_prompt = (
            "Browser JavaScript Custom Element. Return code only. "
            "Use native Custom Elements and Shadow DOM. "
            "No prose or fences."
        )
        prompt_text = f"Task: {prompt}"
    elif prompt_profile == "html-css":
        system_prompt = (
            "HTML/CSS fragment. Return code only. "
            "Use native elements and CSS. No full document, prose, or fences."
        )
        prompt_text = f"Task: {prompt}"
    elif prompt_profile == "cpp":
        system_prompt = (
            "C++17 only. Return one small function or snippet. "
            "No main or prose unless explicitly required."
        )
        prompt_text = f"Task: {prompt}"
    elif prompt_profile == "python":
        system_prompt = (
            "Python 3 only. Return one small function or snippet. "
            "Include one focused assert when useful. No prose or fences."
        )
        prompt_text = f"Task: {prompt}"
    elif prompt_profile == "auto":
        if prompt_variant == "hybrid":
            if "html" in language.lower():
                system_prompt = (
                    "HTML/CSS fragment. Return code only. "
                    "Use native elements and CSS. "
                    "No full document, prose, or fences."
                )
                prompt_text = f"Task: {prompt}"
            elif "python" in language.lower():
                system_prompt = (
                    "Python 3 only. Return one small function or snippet. "
                    "Include one focused assert when useful. "
                    "No prose or fences."
                )
                prompt_text = f"Task: {prompt}"
            else:
                system_prompt = (
                    f"Output only {language} code for {runtime}. "
                    "No prose or fences."
                )
                prompt_text = prompt
        elif prompt_variant == "compact":
            system_prompt = (
                f"Return one self-contained {language} snippet for "
                f"{runtime}. Source code only. No prose or Markdown fences."
            )
            prompt_text = f"Task: {prompt}"
        elif prompt_variant == "minimal":
            system_prompt = (
                f"Output only {language} code for {runtime}. "
                "No prose or fences."
            )
            prompt_text = prompt
        elif prompt_variant == "baseline":
            system_prompt = (
                "You are a code-generation assistant. "
                "Return source code only. "
                "Do not add prose, Markdown fences, labels, or explanations. "
                f"Target language: {language}. "
                f"Target runtime: {runtime}."
            )
            prompt_text = (
                f"Language: {language}\n"
                f"Runtime: {runtime}\n"
                f"Task:\n{prompt}"
            )
        else:
            raise ValueError(
                "Prompt variant must be baseline, compact, or minimal."
            )
    elif prompt_profile == "generic":
        system_prompt = (
            f"Output one small {language} snippet for {runtime}. "
            "Code only. No prose or fences."
        )
        prompt_text = prompt
    else:
        raise ValueError(
            "Unknown prompt profile."
        )
    return {
        "model": model,
        "system": system_prompt,
        "prompt": prompt_text,
        "stream": False,
        "options": {
            "temperature": temperature,
            "top_p": top_p,
            "num_ctx": num_ctx,
            "num_predict": num_predict,
        },
    }


def generate_with_ollama(
    model: str,
    prompt: str,
    language: str,
    runtime: str,
    ollama_url: str = DEFAULT_OLLAMA_URL,
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
    num_ctx: int = 4096,
    num_predict: int = 256,
    temperature: float = 0.05,
    top_p: float = 0.9,
    prompt_variant: str = "baseline",
    prompt_profile: str = "auto",
) -> JsonObject:
    """Generate one complete code response from Ollama."""
    endpoint = resolve_ollama_endpoint(ollama_url, "generate")
    payload = build_generate_request(
        model=model,
        prompt=prompt,
        language=language,
        runtime=runtime,
        num_ctx=num_ctx,
        num_predict=num_predict,
        temperature=temperature,
        top_p=top_p,
        prompt_variant=prompt_variant,
        prompt_profile=prompt_profile,
    )
    request = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(
            request,
            timeout=timeout_seconds,
        ) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        raise CodeAgentError(
            f"Ollama HTTP error {exc.code}: {exc.reason}"
        ) from exc
    except urllib.error.URLError as exc:
        raise CodeAgentError(
            f"Could not connect to Ollama at {endpoint}: {exc.reason}"
        ) from exc
    except TimeoutError as exc:
        raise CodeAgentError(
            f"Ollama request timed out after {timeout_seconds}s"
        ) from exc
    except (OSError, json.JSONDecodeError) as exc:
        raise CodeAgentError(
            f"Ollama generate failed at {endpoint}: {exc}"
        ) from exc

    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise CodeAgentError(
            f"Ollama returned invalid JSON: {exc}"
        ) from exc
    if not isinstance(value, dict):
        raise CodeAgentError("Ollama returned a non-object JSON response.")

    done_reason = value.get("done_reason")
    if done_reason == "length":
        raise CodeAgentError("Ollama stopped because the output hit num_predict.")

    response_text = value.get("response")
    if not isinstance(response_text, str):
        raise CodeAgentError("Ollama generate response lacked a text response.")

    code = extract_code_response(response_text)
    if not code:
        raise CodeAgentError("Ollama generate returned no code.")

    result: JsonObject = {
        "code": code,
        "raw_response": response_text,
        "done_reason": (
            done_reason if isinstance(done_reason, str) else "stop"
        ),
    }
    for field_name in (
        "prompt_eval_count",
        "eval_count",
        "prompt_eval_duration",
        "eval_duration",
        "load_duration",
        "total_duration",
    ):
        if field_name in value:
            result[field_name] = value[field_name]
    return result


def parse_args(
    argv: Sequence[str] | None = None,
) -> argparse.Namespace:
    """Parse the code-generation CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Generate code with a local Ollama model.",
    )
    parser.add_argument("prompt", nargs="?")
    parser.add_argument(
        "--prompt-file",
        type=Path,
        help="Read the task prompt from a UTF-8 text file.",
    )
    parser.add_argument(
        "--language",
        default="JavaScript",
        help="Target language or format.",
    )
    parser.add_argument(
        "--runtime",
        default="Browser",
        help="Target runtime, for example Browser or Node.js.",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
    )
    parser.add_argument(
        "--ollama-url",
        default=DEFAULT_OLLAMA_URL,
    )
    parser.add_argument("--num-ctx", type=int, default=4096)
    parser.add_argument("--num-predict", type=int, default=256)
    parser.add_argument("--temperature", type=float, default=0.05)
    parser.add_argument("--top-p", type=float, default=0.9)
    parser.add_argument(
        "--prompt-variant",
        choices=("baseline", "compact", "minimal", "hybrid"),
        default="hybrid",
    )
    parser.add_argument(
        "--prompt-profile",
        choices=(
            "auto",
            "browser-esm",
            "dom-aria",
            "node-cjs",
            "web-component",
            "html-css",
            "cpp",
            "python",
            "generic",
        ),
        default="auto",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=DEFAULT_TIMEOUT_SECONDS,
    )
    parser.add_argument(
        "--raw",
        action="store_true",
        help="Print the model response without fence stripping.",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Run one code-generation request and return a process status."""
    args = parse_args(argv)
    if args.prompt and args.prompt_file:
        print(
            "ERROR: prompt and --prompt-file are mutually exclusive.",
            file=sys.stderr,
        )
        return 2
    if args.prompt_file:
        try:
            prompt = args.prompt_file.read_text(encoding="utf-8").strip()
        except (OSError, UnicodeDecodeError) as exc:
            print(f"ERROR: Could not read prompt file: {exc}", file=sys.stderr)
            return 2
    elif args.prompt:
        prompt = args.prompt
    elif not sys.stdin.isatty():
        prompt = sys.stdin.read().strip()
    else:
        print("ERROR: Provide a prompt argument or --prompt-file.", file=sys.stderr)
        return 2

    if not prompt:
        print("ERROR: Prompt cannot be empty.", file=sys.stderr)
        return 2

    try:
        result = generate_with_ollama(
            model=args.model,
            prompt=prompt,
            language=args.language,
            runtime=args.runtime,
            ollama_url=args.ollama_url,
            timeout_seconds=args.timeout,
            num_ctx=args.num_ctx,
            num_predict=args.num_predict,
            temperature=args.temperature,
            top_p=args.top_p,
            prompt_variant=args.prompt_variant,
            prompt_profile=args.prompt_profile,
        )
    except (CodeAgentError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    code = result["code"]
    if not isinstance(code, str):
        print("ERROR: Ollama returned invalid code output.", file=sys.stderr)
        return 1
    if args.raw:
        raw_code = result["raw_response"]
        if not isinstance(raw_code, str):
            print("ERROR: Ollama returned invalid raw output.", file=sys.stderr)
            return 1
        print(raw_code)
    else:
        print(code)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
