#!/usr/bin/env python3
"""Run no-prompt-first student evaluation from a reviewed manifest."""

from __future__ import annotations

from logo_roles import Role, role_main


if __name__ == "__main__":
    raise SystemExit(role_main(Role.STUDENT))
