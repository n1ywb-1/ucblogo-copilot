---
name: shellback-studio-frontend
description: "Develop, test, and review Shellback Studio front-end components: Lit web components, Ledger rows, hunks, bars, atoms, editable words, punctuation words, drag and snap, syntax validation, demos, TestCafe acceptance tests, visual baselines, accessibility, and theme integration. Use for any Shellback Studio UI feature, fix, or review."
argument-hint: "Describe the Shellback Studio component, interaction, or test task."
---

# Shellback Studio Frontend

This is the standard way to build the Shellback Studio front end. Shellback is
its own Git repository nested at `shellback-studio/` inside the host wrapper;
run commands and commit from that directory. For colors, load the
[color theme skill](../shellback-studio-color-theme/SKILL.md).

## Procedure

1. **Clarify behavior before code.** Resolve ambiguous interaction rules (what
   happens on an invalid edit, drop, or snap) with `ask_user` before writing
   tests. Record decisions in the test names and the README.
2. **Write the failing tests first.** Add a TestCafe acceptance case for every
   user-visible behavior and Mocha unit tests for pure logic such as validators.
   Run them and confirm the new cases fail for the intended reason. See
   [testing](./references/testing.md).
3. **Implement the component contract.** Follow the
   [component and interaction rules](./references/component-rules.md):
   controlled components, intent events, host-owned state, editable words,
   atomic validated drops, and cues that do not rely on color alone.
4. **Update the demo host.** Each component demo under `demo/components/` owns
   canonical state, applies only valid intent events, and shows emitted events
   in its inspector so tests and humans can observe them.
5. **Go green, then refactor.** Run the narrowest browser script and unit tests,
   then lint and format only the changed files.
6. **Document the contract.** Update `README.md` for new elements, properties,
   events, or theme hooks, with Copilot attribution.
7. **Commit atomically** in the nested repository, staging only the files the
   change touched. Never stage `plans/`, `screenshots/`, `reports/`, or `dist/`.
8. **Report evidence.** Name the browser and version, the scripts run, and the
   individual pass and fail counts. Note any skipped or unavailable coverage.

## Reference Index

| Reference | Load when |
| --- | --- |
| [Component and interaction rules](./references/component-rules.md) | designing or changing a component, its events, editing, drag and snap, validation, styling, or accessibility |
| [Testing and validation](./references/testing.md) | writing or running unit, TestCafe, or visual tests, linting, or committing |

<!-- Co-authored by GitHub Copilot. Scope: Shellback Studio front-end workflow skill. Model and reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs available. -->
