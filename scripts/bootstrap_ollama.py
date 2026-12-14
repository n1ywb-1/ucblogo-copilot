#!/usr/bin/env python3
"""Bootstrap Ollama models and workspace directories for UCBLogo nodes."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Sequence
from urllib import parse as urllib_parse
from urllib.error import URLError
from urllib.request import urlopen


class NodeRole(str, Enum):
    """Supported Ollama bootstrap roles."""

    DEV = "dev"
    WORKER = "worker"
    ALL = "all"


@dataclass(frozen=True)
class ModelCatalog:
    """Ollama model tags managed by this bootstrap script."""

    model_9b: str = "hf.co/unsloth/Qwen3.5-9B-GGUF:UD-Q4_K_XL"
    model_4b: str = "hf.co/unsloth/Qwen3.5-4B-GGUF:UD-Q4_K_XL"
    legacy_36b: str = "Qwen3.6:35B-A3B"


@dataclass(frozen=True)
class BootstrapConfig:
    """Configuration for one bootstrap operation."""

    role: NodeRole = NodeRole.DEV
    work_root: Path = field(
        default_factory=lambda: (
            Path(os.environ["WORK_ROOT"])
            if os.environ.get("WORK_ROOT")
            else Path.home() / "ucblogo-pipeline"
        )
    )
    ollama_host: str = "http://127.0.0.1:11434"
    catalog: ModelCatalog = field(default_factory=ModelCatalog)

    def workspace_dirs(self) -> list[Path]:
        """Return directories created for pipeline data and logs."""
        return [
            self.work_root / "prompts" / "shards",
            self.work_root / "trajectories" / "raw",
            self.work_root / "trajectories" / "verified",
            self.work_root / "logs",
            self.work_root / "tmp",
        ]


def normalize_ollama_host(ollama_host: str) -> str:
    """Validate and normalize an Ollama HTTP(S) base URL."""
    candidate = ollama_host.strip().rstrip("/")
    parsed = urllib_parse.urlparse(candidate)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError(
            "Ollama host must be an HTTP(S) URL "
            "(for example http://127.0.0.1:11434)"
        )
    if not parsed.netloc or parsed.username or parsed.password:
        raise ValueError("Ollama host must include a valid host and port")
    if parsed.path not in {"", "/"} or parsed.query or parsed.fragment:
        raise ValueError("Ollama host must not include a path, query, or fragment")
    return f"{parsed.scheme}://{parsed.netloc}"


def ollama_cli_environment(ollama_host: str) -> dict[str, str]:
    """Build a child-process environment using the same Ollama host."""
    normalized = normalize_ollama_host(ollama_host)
    parsed = urllib_parse.urlparse(normalized)
    environment = os.environ.copy()
    environment["OLLAMA_HOST"] = parsed.netloc
    return environment


def run_ollama(
    ollama_host: str,
    arguments: Sequence[str],
    *,
    capture_output: bool = False,
) -> subprocess.CompletedProcess[str]:
    """Run an Ollama CLI operation with the configured host."""
    return subprocess.run(
        ["ollama", *arguments],
        check=True,
        capture_output=capture_output,
        text=True,
        env=ollama_cli_environment(ollama_host),
    )


def ensure_ollama_ready(ollama_host: str) -> None:
    """Check Ollama availability and validate its tags API response."""
    if shutil.which("ollama") is None:
        raise RuntimeError("ollama binary not found in PATH")

    normalized = normalize_ollama_host(ollama_host)
    run_ollama(normalized, ["--version"])

    tags_url = f"{normalized}/api/tags"
    try:
        with urlopen(tags_url, timeout=5.0) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (
        URLError,
        TimeoutError,
        json.JSONDecodeError,
        UnicodeDecodeError,
    ) as exc:
        raise RuntimeError(
            f"Ollama daemon not reachable at {tags_url}: {exc}"
        ) from exc

    if not isinstance(payload, dict):
        raise RuntimeError(f"Unexpected /api/tags response from {tags_url}")
    if not isinstance(payload.get("models"), list):
        raise RuntimeError(
            f"Unexpected /api/tags model list from {tags_url}"
        )


def prepare_workspace(dirs: Sequence[Path]) -> None:
    """Create the pipeline workspace directories."""
    for directory in dirs:
        directory.mkdir(parents=True, exist_ok=True)


def list_installed_models(ollama_host: str) -> set[str]:
    """Return model names reported by the Ollama CLI."""
    process = run_ollama(
        ollama_host,
        ["list"],
        capture_output=True,
    )
    installed: set[str] = set()
    for line in process.stdout.splitlines()[1:]:
        parts = line.split()
        if parts:
            installed.add(parts[0])
    return installed


def target_models(config: BootstrapConfig) -> list[str]:
    """Return the models required for one node role."""
    if config.role is NodeRole.DEV:
        return [config.catalog.model_9b]
    if config.role is NodeRole.WORKER:
        return [config.catalog.model_4b]
    return [config.catalog.model_9b, config.catalog.model_4b]


def pull_models(ollama_host: str, models: Sequence[str]) -> None:
    """Pull each required model with the configured Ollama host."""
    for model in models:
        print(f"Pulling {model}...")
        run_ollama(ollama_host, ["pull", model])


def remove_legacy_if_present(
    ollama_host: str,
    model_name: str,
    installed: set[str],
) -> None:
    """Remove the obsolete model when it is currently installed."""
    if model_name not in installed:
        return
    print(f"Removing unused legacy model {model_name}...")
    run_ollama(ollama_host, ["rm", model_name])


def should_remove_legacy(config: BootstrapConfig) -> bool:
    """Return whether a role owns legacy-model cleanup."""
    return config.role in {NodeRole.DEV, NodeRole.ALL}


def default_ollama_host() -> str:
    """Return an HTTP(S) host from CLI or environment configuration."""
    host = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
    if "://" not in host:
        host = f"http://{host}"
    return normalize_ollama_host(host)


def parse_args(argv: Sequence[str] | None = None) -> BootstrapConfig:
    """Parse command-line arguments into bootstrap configuration."""
    parser = argparse.ArgumentParser(
        description="Bootstrap Ollama models and UCBLogo workspace.",
    )
    parser.add_argument(
        "--role",
        choices=[role.value for role in NodeRole],
        default=NodeRole.DEV.value,
        help="Node role: dev, worker, or all",
    )
    parser.add_argument(
        "--work-root",
        type=Path,
        default=(
            Path(os.environ["WORK_ROOT"])
            if os.environ.get("WORK_ROOT")
            else Path.home() / "ucblogo-pipeline"
        ),
        help="Root directory for shards, trajectories, and logs",
    )
    parser.add_argument(
        "--ollama-host",
        default=default_ollama_host(),
        help="Ollama HTTP(S) base URL",
    )
    args = parser.parse_args(argv)
    return BootstrapConfig(
        role=NodeRole(args.role),
        work_root=args.work_root,
        ollama_host=normalize_ollama_host(args.ollama_host),
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Run the Ollama bootstrap operation and return a process status."""
    try:
        cfg = parse_args(argv)
        ensure_ollama_ready(cfg.ollama_host)
        prepare_workspace(cfg.workspace_dirs())
        pull_models(cfg.ollama_host, target_models(cfg))
        if should_remove_legacy(cfg):
            installed = list_installed_models(cfg.ollama_host)
            remove_legacy_if_present(
                cfg.ollama_host,
                cfg.catalog.legacy_36b,
                installed,
            )
        run_ollama(cfg.ollama_host, ["list"])
    except (
        RuntimeError,
        subprocess.CalledProcessError,
        OSError,
        UnicodeDecodeError,
        ValueError,
    ) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
