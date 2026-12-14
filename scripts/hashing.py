#!/usr/bin/env python3
"""Shared SHA-256 fingerprint helpers."""

from __future__ import annotations

import hashlib
from pathlib import Path


def sha256_bytes(value: bytes) -> str:
    """Return the SHA-256 hexadecimal digest of bytes."""
    return hashlib.sha256(value).hexdigest()


def sha256_text(value: str) -> str:
    """Return the SHA-256 hexadecimal digest of UTF-8 text."""
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    """Return the SHA-256 hexadecimal digest of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()
