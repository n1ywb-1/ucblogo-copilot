#!/usr/bin/env python3
"""Shared JSON shape helpers."""

from __future__ import annotations


def as_object(
    value: object,
    label: str,
) -> dict[str, object]:
    """Return a copied JSON object with normalized string keys."""
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be a JSON object.")
    return {str(key): item for key, item in value.items()}
