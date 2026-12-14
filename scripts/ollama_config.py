#!/usr/bin/env python3
"""Shared Ollama model-request configuration resolution."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import TypeAlias


JsonObject: TypeAlias = dict[str, object]


@dataclass(frozen=True)
class ModelRequestSettings:
    """Effective request settings for one Ollama model."""

    temperature: float
    top_p: float
    num_ctx: int
    num_predict: int


def read_model_config(config_path: Path) -> JsonObject:
    """Read and validate the top-level model-config JSON object."""
    try:
        payload = json.loads(config_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid model settings JSON in {config_path}: {exc}"
        ) from exc
    if not isinstance(payload, dict):
        raise ValueError(
            f"Model settings in {config_path} must be a JSON object."
        )
    return payload


def resolve_model_request_settings(
    model: str,
    explicit_temperature: float | None,
    explicit_top_p: float | None,
    explicit_num_ctx: int | None,
    explicit_num_predict: int | None,
    config_path: Path,
) -> tuple[ModelRequestSettings, JsonObject]:
    """Resolve effective request settings and explicit CLI overrides."""
    payload = read_model_config(config_path)
    models = payload.get("models")
    defaults = payload.get("default")
    if not isinstance(models, dict):
        raise ValueError(
            f"Model settings in {config_path} must contain a models object."
        )
    if not isinstance(defaults, dict):
        raise ValueError(
            f"Model settings in {config_path} must contain a default object."
        )

    selected = dict(defaults)
    model_settings = models.get(model)
    if isinstance(model_settings, dict):
        selected.update(model_settings)

    selected.setdefault("temperature", 0.05)
    selected.setdefault("top_p", 0.9)
    selected.setdefault("num_ctx", 8192)
    selected.setdefault("num_predict", 512)

    temperature = selected.get("temperature")
    top_p = selected.get("top_p")
    num_ctx = selected.get("num_ctx")
    num_predict = selected.get("num_predict")
    if (
        not isinstance(temperature, (int, float))
        or isinstance(temperature, bool)
        or not isinstance(top_p, (int, float))
        or isinstance(top_p, bool)
        or not isinstance(num_ctx, int)
        or isinstance(num_ctx, bool)
        or num_ctx <= 0
        or not isinstance(num_predict, int)
        or isinstance(num_predict, bool)
        or num_predict <= 0
    ):
        raise ValueError(
            f"Model settings in {config_path} contain invalid request values."
        )

    explicit_overrides: JsonObject = {}
    if explicit_temperature is not None:
        explicit_overrides["temperature"] = explicit_temperature
    if explicit_top_p is not None:
        explicit_overrides["top_p"] = explicit_top_p
    if explicit_num_ctx is not None:
        explicit_overrides["num_ctx"] = explicit_num_ctx
    if explicit_num_predict is not None:
        explicit_overrides["num_predict"] = explicit_num_predict

    settings = ModelRequestSettings(
        temperature=(
            explicit_temperature
            if explicit_temperature is not None
            else float(temperature)
        ),
        top_p=(
            explicit_top_p
            if explicit_top_p is not None
            else float(top_p)
        ),
        num_ctx=(
            explicit_num_ctx
            if explicit_num_ctx is not None
            else num_ctx
        ),
        num_predict=(
            explicit_num_predict
            if explicit_num_predict is not None
            else num_predict
        ),
    )
    return settings, explicit_overrides


def model_config_sha256(config_path: Path) -> str:
    """Return the SHA-256 fingerprint of a model-config file."""
    return hashlib.sha256(config_path.read_bytes()).hexdigest()


def build_composed_model_config(
    model: str,
    config_path: Path,
    settings: ModelRequestSettings,
    explicit_overrides: JsonObject,
    ollama_url: str,
    ollama_api: str,
    think: bool,
    generate_stop: list[str],
    backend: str,
    persistent_terminal: bool,
) -> JsonObject:
    """Build one machine-readable composed-request artifact."""
    payload = read_model_config(config_path)
    return {
        "schema_version": 1,
        "model": model,
        "model_config": {
            "path": str(config_path),
            "sha256": model_config_sha256(config_path),
            "payload": payload,
        },
        "explicit_overrides": explicit_overrides,
        "effective_request": {
            "temperature": settings.temperature,
            "top_p": settings.top_p,
            "num_ctx": settings.num_ctx,
            "num_predict": settings.num_predict,
            "think": think,
            "generate_stop": generate_stop,
        },
        "ollama": {
            "base_url": ollama_url,
            "api": ollama_api,
        },
        "logo": {
            "backend": backend,
            "persistent_terminal": persistent_terminal,
        },
    }
