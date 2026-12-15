# Plan: WX Training And Testing Render Mirror

## Status

Approved by the maintainer on 2026-12-15 and prototyped in
`scripts/logo-agent.py`. Focused Python tests, strict typing, a native
Xvfb wx smoke, and a captured turtle-render screenshot passed. Broader visual
training capture remains future work.

## Goal

During unattended testing or training, run two UCBLogo interpreters:

- terminal UCBLogo remains the authoritative executor and oracle;
- wx UCBLogo only renders the same source as an independent turtle display.

The Python runner sends complete Logo source. It does not filter out prose
output, non-turtle commands, procedures, or any other valid Logo.

## What Exists Today

This exact design is not already covered:

- [Native wx Logo Ollama words](native-wx-logo-agent-mvp-v2.md) puts model
  requests inside an interactive wx interpreter.
- The current Python agent selects either terminal or wx. It does not run both.

## Simple Mechanism

1. Start terminal UCBLogo normally.
2. Start wx UCBLogo with a small bootstrap Logo program.
3. The bootstrap enters Logo `FULLSCREEN` mode and polls a known file.
4. When the Python runner has Logo to send, it writes the complete source to
   that file.
5. The wx bootstrap reads and runs the file, then executes `FULLSCREEN` again
   to restore the Logo graphics view.
6. Python continues without waiting for wx output, an ACK, or a NAK.

`FULLSCREEN` here means UCBLogo's `FULLSCREEN`/`FS` primitive. It does not mean
an OS or window-manager fullscreen window. Logo switches to split screen when
source prints, so the final `FULLSCREEN` restores the graphics view after the
source finishes.

The first implementation should use one ordinary file, not hashes, queues,
sequence numbers, or a response protocol. The exact polling and overwrite
details can be implemented in the smallest reliable way.

## Execution Contract

- Send the exact complete source to wx that the terminal interpreter receives.
- Do not alter, extract, classify, or prefilter the source for graphics.
- Use terminal execution for validation, stdout, timeout, and oracle matching.
- Ignore all wx text and dribble output for the result.
- Do not wait for wx before returning the terminal result.
- Keep per-prompt state isolated for both interpreters.
- Add this behavior only when an explicit training or testing mode enables it.

## Acceptance

1. One run starts terminal UCBLogo and wx UCBLogo together.
2. The wx process reaches Logo `FULLSCREEN`.
3. Python writes complete Logo source once and continues.
4. The wx bootstrap runs that source without filtering it.
5. Wx output does not affect the terminal result or oracle.
6. Printing may switch Logo to split screen, then wx returns to `FULLSCREEN`.
7. Disabling the mirror leaves current terminal behavior unchanged.
8. A live Linux/X11 smoke test renders a simple turtle drawing.

<!-- Co-authored by GitHub Copilot. Scope: approved and prototyped wx training render-mirror plan. Active model and reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable. Elapsed wall-clock time for plan and prototype: partial 00:12:00. -->
