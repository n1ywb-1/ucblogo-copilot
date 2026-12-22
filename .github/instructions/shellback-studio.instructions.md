---
description: "Use when editing Shellback Studio components, demos, styles, or tests under shellback-studio/."
applyTo: "shellback-studio/**"
---
# Shellback Studio Front-End Rules

- Load the [Shellback Studio frontend skill](../skills/shellback-studio-frontend/SKILL.md) before changing components, demos, or tests. Load the [color theme skill](../skills/shellback-studio-color-theme/SKILL.md) for any color work.
- Work test-first: add failing TestCafe acceptance cases for user-visible behavior and Mocha unit tests for pure logic before implementing.
- Components are controlled. They emit `shellback-*` intent events, and the host owns canonical state.
- Every token is a word, including Logo and S-expression punctuation. Edit words with a double-click or a double-tap. Keep invalid edits visible as uncommitted drafts, and apply drag-and-snap swaps only when both resulting rows are valid.
- Every state needs a cue other than color, along with semantic `--shellback-color-*` tokens, `forced-colors` support, and targets of at least 44 pixels.
- `shellback-studio/` is a nested Git repository. Commit there, staging only the changed files and never `plans/`, `screenshots/`, `reports/`, or `dist/`. Lint and format only the changed files.

<!-- Co-authored by GitHub Copilot. Scope: Shellback Studio front-end instructions. Model and reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs available. -->
