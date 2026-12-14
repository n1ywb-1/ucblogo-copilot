#!/usr/bin/env python3
"""Shared manifest, generation, and verification support for Logo roles."""

from __future__ import annotations

import argparse
import datetime
import hashlib
import importlib.util
import ipaddress
import json
import os
import sys
import urllib.parse
import urllib.request
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from types import ModuleType
from typing import Sequence, TypeAlias


JsonObject: TypeAlias = dict[str, object]
PROMPT_PROFILE_VERSION = "logo-role-v1"


class Role(str, Enum):
    """Supported training and evaluation roles."""

    TEACHER = "teacher"
    STUDENT = "student"


@dataclass(frozen=True)
class RolePrompt:
    """One standalone role-run prompt and its optional oracle."""

    prompt: str
    prompt_id: str
    tag: str | list[str] | None = None
    expected_stdout: str | None = None


@dataclass(frozen=True)
class RoleRunConfig:
    """Validated role-run manifest."""

    manifest_path: Path
    manifest_bytes: bytes
    role: Role
    model: str
    prompt_profile: str
    system_prompt: str | None
    system_prompt_path: Path | None
    prompts_file: Path
    ollama_url: str
    output_root: Path
    logo_binary: Path
    temperature: float
    top_p: float
    num_ctx: int
    num_predict: int


def as_object(value: object, label: str) -> JsonObject:
    """Return a JSON object or raise a role-manifest error."""
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be a JSON object.")
    return {str(key): item for key, item in value.items()}


def require_string(payload: JsonObject, key: str) -> str:
    """Read one required nonempty string from a manifest."""
    value = payload.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Manifest field {key!r} must be a nonempty string.")
    return value.strip()


def optional_string(payload: JsonObject, key: str) -> str | None:
    """Read one optional nonempty string from a manifest."""
    value = payload.get(key)
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Manifest field {key!r} must be a nonempty string.")
    return value.strip()


def number_value(
    payload: JsonObject,
    key: str,
    default: float,
) -> float:
    """Read one finite numeric manifest value."""
    value = payload.get(key, default)
    if (
        not isinstance(value, (int, float))
        or isinstance(value, bool)
        or value != value
        or value in {float("inf"), float("-inf")}
    ):
        raise ValueError(f"Manifest field {key!r} must be a finite number.")
    return float(value)


def integer_value(
    payload: JsonObject,
    key: str,
    default: int,
) -> int:
    """Read one positive integer manifest value."""
    value = payload.get(key, default)
    if (
        not isinstance(value, int)
        or isinstance(value, bool)
        or value <= 0
    ):
        raise ValueError(
            f"Manifest field {key!r} must be a positive integer."
        )
    return value


def resolve_path(
    payload: JsonObject,
    key: str,
    base_directory: Path,
) -> Path:
    """Resolve one required manifest path relative to its file."""
    raw = require_string(payload, key)
    path = Path(raw).expanduser()
    if not path.is_absolute():
        path = base_directory / path
    return path.resolve()


def normalize_ollama_url(value: str) -> str:
    """Validate a self-hosted private or loopback Ollama base URL."""
    parsed = urllib.parse.urlsplit(value.strip().rstrip("/"))
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Manifest field 'ollama_url' must use HTTP or HTTPS.")
    if (
        not parsed.hostname
        or parsed.username
        or parsed.password
        or parsed.path not in {"", "/"}
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError(
            "Manifest field 'ollama_url' must be an uncredentialed base URL."
        )
    hostname = parsed.hostname.lower()
    if hostname == "localhost":
        is_private = True
    else:
        try:
            is_private = ipaddress.ip_address(hostname).is_private
        except ValueError:
            is_private = False
    if not is_private:
        raise ValueError(
            "Manifest field 'ollama_url' must use a private or loopback host."
        )
    return urllib.parse.urlunsplit((
        parsed.scheme,
        parsed.netloc,
        "",
        "",
        "",
    ))


def load_role_config(
    manifest_path: Path,
    expected_role: Role,
) -> RoleRunConfig:
    """Load and enforce one teacher or student role manifest."""
    resolved_manifest = manifest_path.expanduser().resolve()
    manifest_bytes = resolved_manifest.read_bytes()
    try:
        raw_payload = json.loads(
            manifest_bytes.decode("utf-8"),
            parse_constant=lambda value: (_ for _ in ()).throw(
                ValueError(f"Invalid numeric value: {value}")
            ),
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(
            f"Invalid role manifest JSON in {resolved_manifest}: {exc}"
        ) from exc
    payload = as_object(raw_payload, "Role manifest")
    if payload.get("schema_version") != 1:
        raise ValueError("Manifest field 'schema_version' must be 1.")

    allowed_keys = {
        "schema_version",
        "role",
        "model",
        "prompt_profile",
        "system_prompt_file",
        "prompts_file",
        "ollama_url",
        "output_root",
        "logo_binary",
        "temperature",
        "top_p",
        "num_ctx",
        "num_predict",
    }
    unknown_keys = sorted(set(payload) - allowed_keys)
    if unknown_keys:
        raise ValueError(
            "Unknown role manifest fields: " + ", ".join(unknown_keys)
        )

    try:
        role = Role(require_string(payload, "role"))
    except ValueError as exc:
        raise ValueError("Manifest role must be teacher or student.") from exc
    if role is not expected_role:
        raise ValueError(
            f"Manifest role {role.value!r} does not match "
            f"{expected_role.value!r} runner."
        )

    prompt_profile = require_string(payload, "prompt_profile")
    system_prompt_path: Path | None = None
    system_prompt: str | None = None
    if role is Role.TEACHER:
        if prompt_profile != "full":
            raise ValueError("Teacher manifests require the full prompt profile.")
        system_prompt_path = resolve_path(
            payload,
            "system_prompt_file",
            resolved_manifest.parent,
        )
        system_prompt = system_prompt_path.read_text(encoding="utf-8")
        if not system_prompt.strip():
            raise ValueError("Teacher system prompt file must not be empty.")
    else:
        if prompt_profile not in {"none", "minimal"}:
            raise ValueError(
                "Student manifests require the none or minimal prompt profile."
            )
        if payload.get("system_prompt_file") is not None:
            raise ValueError(
                "Student manifests must not load a teacher system prompt."
            )

    prompts_file = resolve_path(
        payload,
        "prompts_file",
        resolved_manifest.parent,
    )
    logo_binary = resolve_path(
        payload,
        "logo_binary",
        resolved_manifest.parent,
    )
    output_root = resolve_path(
        payload,
        "output_root",
        resolved_manifest.parent,
    )
    temperature = number_value(payload, "temperature", 0.05)
    top_p = number_value(payload, "top_p", 0.9)
    if not 0.0 <= temperature <= 2.0:
        raise ValueError("Manifest temperature must be from 0.0 through 2.0.")
    if not 0.0 < top_p <= 1.0:
        raise ValueError("Manifest top_p must be greater than 0.0 and at most 1.0.")
    return RoleRunConfig(
        manifest_path=resolved_manifest,
        manifest_bytes=manifest_bytes,
        role=role,
        model=require_string(payload, "model"),
        prompt_profile=prompt_profile,
        system_prompt=system_prompt,
        system_prompt_path=system_prompt_path,
        prompts_file=prompts_file,
        ollama_url=normalize_ollama_url(
            require_string(payload, "ollama_url"),
        ),
        output_root=output_root,
        logo_binary=logo_binary,
        temperature=temperature,
        top_p=top_p,
        num_ctx=integer_value(payload, "num_ctx", 8192),
        num_predict=integer_value(payload, "num_predict", 512),
    )


def build_system_messages(
    prompt_profile: str,
    system_prompt: str | None,
) -> list[JsonObject]:
    """Build an auditable system-message envelope for one profile."""
    if prompt_profile == "none":
        return []
    if prompt_profile == "minimal":
        return [{
            "role": "system",
            "content": (
                "Return UCBLogo source only. Do not use Markdown fences, "
                "prose, or tool-call JSON."
            ),
        }]
    if prompt_profile == "full" and system_prompt:
        return [{"role": "system", "content": system_prompt}]
    raise ValueError(f"Unsupported prompt profile: {prompt_profile}")


def load_prompts(path: Path) -> list[RolePrompt]:
    """Read and validate one JSONL role prompt suite."""
    prompts: list[RolePrompt] = []
    for line_number, raw_line in enumerate(
        path.read_text(encoding="utf-8").splitlines(),
        start=1,
    ):
        if not raw_line.strip():
            continue
        try:
            payload = as_object(
                json.loads(raw_line),
                f"Prompt at line {line_number}",
            )
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Invalid JSONL prompt at {path}:{line_number}: {exc}"
            ) from exc
        prompt = payload.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError(
                f"Prompt at {path}:{line_number} needs a nonempty prompt."
            )
        prompt_id = payload.get("prompt_id")
        if prompt_id is None:
            prompt_id = hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:16]
        if not isinstance(prompt_id, str) or not prompt_id.strip():
            raise ValueError(
                f"Prompt at {path}:{line_number} has an invalid prompt_id."
            )
        tag = payload.get("tag")
        if tag is not None and not (
            isinstance(tag, str)
            or (
                isinstance(tag, list)
                and all(isinstance(item, str) for item in tag)
            )
        ):
            raise ValueError(
                f"Prompt at {path}:{line_number} has an invalid tag."
            )
        expected_stdout = payload.get("expected_stdout")
        if expected_stdout is not None and not isinstance(
            expected_stdout,
            str,
        ):
            raise ValueError(
                f"Prompt at {path}:{line_number} has invalid expected_stdout."
            )
        prompts.append(RolePrompt(
            prompt=prompt,
            prompt_id=prompt_id.strip(),
            tag=tag,
            expected_stdout=expected_stdout,
        ))
    if not prompts:
        raise ValueError(f"Prompt suite contains no prompts: {path}")
    return prompts


def ollama_json(
    url: str,
    payload: JsonObject,
    timeout_seconds: float = 300.0,
) -> JsonObject:
    """POST one JSON object to a local Ollama endpoint."""
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
        decoded = json.loads(response.read().decode("utf-8"))
    return as_object(decoded, f"Ollama response from {url}")


def load_agent_module() -> ModuleType:
    """Load the unchanged interactive agent's shared execution helpers."""
    agent_path = Path(__file__).with_name("logo-agent.py")
    spec = importlib.util.spec_from_file_location(
        "ucblogo_role_agent_support",
        agent_path,
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load shared agent at {agent_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def prompt_fingerprint(system_prompt: str | None) -> str | None:
    """Return the exact system-prompt fingerprint or null for no prompt."""
    if system_prompt is None:
        return None
    return hashlib.sha256(system_prompt.encode("utf-8")).hexdigest()


def timestamp_slug() -> str:
    """Return a UTC timestamp suitable for a run directory."""
    return datetime.datetime.now(datetime.timezone.utc).strftime(
        "%Y%m%dT%H%M%SZ"
    )


def run_role(config: RoleRunConfig) -> Path:
    """Run all prompts for one role and write immutable local evidence."""
    if not config.logo_binary.is_file():
        raise RuntimeError(f"UCBLogo binary not found: {config.logo_binary}")
    prompts = load_prompts(config.prompts_file)
    agent = load_agent_module()
    messages_prefix = build_system_messages(
        config.prompt_profile,
        config.system_prompt,
    )
    system_prompt = (
        str(messages_prefix[0]["content"]) if messages_prefix else None
    )
    run_directory = (
        config.output_root
        / "logo-role-runs"
        / f"{config.role.value}-{timestamp_slug()}"
    )
    run_directory.mkdir(parents=True, exist_ok=False)
    trajectory_path = run_directory / "trajectories.jsonl"
    (run_directory / "run-config.json").write_bytes(config.manifest_bytes)
    (run_directory / "prompt-sha256.txt").write_text(
        f"{prompt_fingerprint(system_prompt) or 'null'}\n",
        encoding="utf-8",
    )

    model_identity = ollama_json(
        f"{config.ollama_url}/api/show",
        {"model": config.model},
    )
    model_identity_bytes = (
        json.dumps(model_identity, indent=2, ensure_ascii=False) + "\n"
    ).encode("utf-8")
    model_show_path = run_directory / "model-show.json"
    model_show_path.write_bytes(model_identity_bytes)
    prompt_suite_bytes = config.prompts_file.read_bytes()
    (run_directory / "prompt-suite.jsonl").write_bytes(prompt_suite_bytes)
    model_identity_sha256 = hashlib.sha256(
        model_identity_bytes,
    ).hexdigest()
    prompt_suite_sha256 = hashlib.sha256(
        prompt_suite_bytes,
    ).hexdigest()
    (run_directory / "model-show-sha256.txt").write_text(
        f"{model_identity_sha256}\n",
        encoding="utf-8",
    )

    all_passed = True
    for prompt in prompts:
        request_messages = [
            *messages_prefix,
            {"role": "user", "content": prompt.prompt},
        ]
        request_payload: JsonObject = {
            "model": config.model,
            "prompt": prompt.prompt,
            "stream": False,
            "think": False,
            "options": {
                "temperature": config.temperature,
                "top_p": config.top_p,
                "num_ctx": config.num_ctx,
                "num_predict": config.num_predict,
            },
        }
        if messages_prefix:
            request_payload["system"] = messages_prefix[0]["content"]
        response = ollama_json(
            f"{config.ollama_url}/api/generate",
            request_payload,
        )
        content = response.get("response")
        if not isinstance(content, str):
            raise RuntimeError("Ollama response did not contain text response.")
        validation_error = agent.validate_source_only_response(content)
        source = agent.extract_source_only_response(content)
        execution = None
        if validation_error is None:
            execution = agent.execute_terminal_logo(
                source,
                logo_binary=str(config.logo_binary),
                persistent_terminal=False,
                allow_dangerous=False,
                timeout_seconds=10,
            )
        if execution is None:
            final_status = "malformed_source"
            final_stdout = ""
            final_stderr = validation_error or ""
            oracle_match = None
        else:
            final_status = str(execution.status)
            final_stdout = str(execution.stdout)
            final_stderr = str(execution.stderr)
            oracle_match = (
                None
                if prompt.expected_stdout is None
                else agent.normalize_stdout_oracle(
                    final_stdout,
                    execution.normalized_source,
                )
                == agent.normalize_stdout_oracle(prompt.expected_stdout)
            )
        if (
            final_status != "success"
            or oracle_match is False
        ):
            all_passed = False
        record_messages = [
            *request_messages,
            {"role": "assistant", "content": content},
        ]
        record: JsonObject = {
            "schema_version": 1,
            "timestamp": datetime.datetime.now().astimezone().isoformat(),
            "run_role": config.role.value,
            "prompt_id": prompt.prompt_id,
            "tag": prompt.tag,
            "prompt_profile": config.prompt_profile,
            "prompt_profile_version": PROMPT_PROFILE_VERSION,
            "prompt_sha256": prompt_fingerprint(system_prompt),
            "teacher": {
                "model": config.model,
                "backend": "ollama",
            },
            "sampling": {
                "temperature": config.temperature,
                "top_p": config.top_p,
                "num_ctx": config.num_ctx,
                "num_predict": config.num_predict,
            },
            "ollama": {
                "api": "generate",
                "think": False,
                "base_url": config.ollama_url,
            },
            "system_prompt_path": (
                str(config.system_prompt_path)
                if config.system_prompt_path is not None
                else None
            ),
            "run_config_sha256": hashlib.sha256(
                config.manifest_bytes,
            ).hexdigest(),
            "prompt_suite": {
                "path": str(config.prompts_file),
                "sha256": prompt_suite_sha256,
            },
            "model_identity": {
                "path": str(model_show_path),
                "sha256": model_identity_sha256,
                "details": model_identity.get("details"),
            },
            "messages": record_messages,
            "prompt_oracle": {
                "expected_stdout": prompt.expected_stdout,
                "status": (
                    "not_applicable"
                    if oracle_match is None
                    else "matched" if oracle_match else "mismatch"
                ),
                "match": oracle_match,
            },
            "outcome": {
                "status": final_status,
                "final_stdout": final_stdout,
                "final_stderr": final_stderr,
            },
        }
        encoded = (json.dumps(record, ensure_ascii=False) + "\n").encode(
            "utf-8",
        )
        with trajectory_path.open("ab") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())

    (run_directory / "result.json").write_text(
        json.dumps(
            {"passed": all_passed, "trajectory_path": str(trajectory_path)},
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    return run_directory


def role_main(role: Role, argv: Sequence[str] | None = None) -> int:
    """Run one role-specific manifest from a thin command-line entry point."""
    parser = argparse.ArgumentParser(
        description=f"Run the UCBLogo {role.value} model role.",
    )
    parser.add_argument(
        "--run-config",
        type=Path,
        required=True,
        help="Role-specific JSON run manifest.",
    )
    args = parser.parse_args(argv)
    try:
        config = load_role_config(args.run_config, role)
        run_directory = run_role(config)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    result = json.loads(
        (run_directory / "result.json").read_text(encoding="utf-8"),
    )
    print(f"UCBLogo {role.value} evidence: {run_directory}")
    return 0 if result.get("passed") is True else 1
