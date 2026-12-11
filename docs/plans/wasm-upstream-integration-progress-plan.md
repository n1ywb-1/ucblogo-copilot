# Plan: WASM Upstream Integration Progress Tracker

> **Status:** Planning artifact for the issue-ready progress tracker. It does not authorize implementation, branch operations, commits, pull requests, pushes, rebases, builds, deployment, or generated-artifact changes.

## Problem

Create a GitHub-issue-ready Markdown progress tracker for incremental backporting of the frozen WASM snapshot into upstream `master`. The tracker must preserve the existing phase boundaries and evidence, distinguish completed Phase 0 work from approval-gated future work, provide a detailed task checklist, use a Gantt chart with one-week sequential phases, and use a burndown chart with one point per task.

## Source of Truth

Use these repository documents:

- [WASM upstream integration plan](./wasm-upstream-integration.md) for phases, quality rules, and scope boundaries.
- [Phase 0 audit report](./wasm-upstream-phase-0-report.md) for completed audit evidence and refs.
- [Phase 1 test/CI/CD plan](./wasm-upstream-phase-1.md) for test/CI/CD scope.
- [PR-based integration tracker](./wasm-upstream-integration-pr-tracker.md) for Fibonacci estimates and PR-ordered checklist tasks.
- [Integration executive summary](./wasm-upstream-integration-summary.md) for maintainer-facing sequencing.
- [Frozen snapshot semantic-set ledger](./wasm-upstream-semantic-sets.md) for semantic sets and later PR candidates.
- [Upstream roadmap skill reference](../../.github/skills/ucb-logo-build-deploy/references/upstream-roadmap.md) for host and roadmap rules.

## Proposed Deliverable

Create `docs/plans/wasm-upstream-integration-progress.md` with:

1. A concise issue header showing overall status, completed points, remaining points, target, frozen snapshot, and implementation authorization boundary.
2. A legend for completed, active, proposed, blocked, and deferred work.
3. Direct links to the source-of-truth documents and relevant evidence.
4. A detailed checklist partitioned by Phase 0 through Phase 8.
5. A summary table for every phase with sequence, status, task count, points remaining, and approval prerequisites.
6. A Mermaid Gantt chart showing nine sequential one-week phases with no overlaps; the completed Phase 0 is an actual historical phase and later phases are a proposed schedule starting after approval.
7. A Mermaid burndown chart and a companion table. Assign relative Fibonacci estimates to each top-level checklist item; use `1, 2, 3, 5, 8, 13, 21` and reconcile the sum whenever a PR is split or merged.
8. Approval gates, stop conditions, progress-update guidance, and the no-push/no-PR/no-implementation boundary.

## Checklist and Counting Assumptions

- Each top-level `- [ ]` or `- [x]` item is one PR or audit task and receives a Fibonacci estimate.
- Phase 0 uses the evidence-based estimates already recorded in the tracker.
- Phase 0 tasks are checked because the audit report states the audit is complete.
- PR #283 is incorporated into approved upstream ASAN work and is not a separate Phase 1 or Phase 2 PR. PR #268 is rejected upstream.
- The makehelp fix is complete through merged upstream PR 290; Phase 2 has no additional frozen-snapshot PR.
- PR 1 is the forgiveness-first native Python/Pillow pilot. It adds wx smoke, Pillow visual diffs, CI-owned baselines, and reviewable image artifacts.
- PR 2 makehelp merged as an owner-directed out-of-order exception; Phase 2 is complete. Remaining Phase 1 work still follows the Python/Pillow disposition; Wasm-only tooling may use JavaScript/Node.
- The PR-based tracker at `docs/plans/wasm-upstream-integration-pr-tracker.md` is the estimate/checklist view. It assigns 534 total points across 81 PR/audit tasks and does not duplicate PR 2 in Phase 1 and Phase 2. Former parser/prompt work remains owned by PR 4.8, while Phase 1 PR 3.5 / merged upstream PR 301 supersedes the former Phase 3 terminal PR and closed PR 293 is not counted again.
- Phase 0 and Phase 2 are checked; all future implementation tasks remain unchecked pending authorization.
- Recalculate the actual baseline and phase burndown whenever a PR is added, removed, or split.
- Whenever the PR tracker document is committed and pushed to GitHub, also
  update the GitHub tracker issue to match the corresponding committed tracker
  state. Do not update the issue for local-only or unpushed tracker changes.
- New upstream PRs start in draft. The maintainer reviews the complete stack, gives final approval to the bottom PR, marks only that PR ready, and asks for upstream review. Upstream merge is followed by restacking the remaining PRs and repeating the review/approval cycle.
- Do not infer PR readiness or merge completion from CI alone. Keep live PR state and tracker classifications synchronized from fresh GitHub evidence without changing PR state in this planning document.

## Gantt Assumptions

- Use calendar dates beginning Monday 2026-11-30: Phase 0 is 2026-11-30 through 2026-12-06, completed Phase 1/2 PR work occupies 2026-12-07 through 2026-12-10, remaining Phase 1 work starts 2026-12-10, and Phases 3 through 8 occupy consecutive seven-day periods.
- Mark the 87 completed Phase 0 and Phase 1/2 PR points as done; mark remaining Phase 1 and Phases 3 onward as in-flight, proposed, or blocked according to live evidence.
- If the repository later adopts a different start date, the relative phase labels in the chart and table remain valid and the exact dates should be updated.
- PR #283 and PR #268 historical dispositions are recorded, not future Gantt lanes.

## Detailed Phase Checklists

Draft each checklist against the exact numbered stacks:

- **Phase 0:** immutable refs, raw hunk inventory, semantic classification, dependency graph, baseline evidence, convergence ledger, and approval gates.
- **Phase 1:** PR 1 wx/Pillow smoke; PR 3 Python native-grader pilot; PR 4–9 terminal objects/no-objects, PTY, ASAN, and expanded suite work.
  PR 1 currently covers only Text, Graphics, and File I/O (five captures). Restore HTML-string/literal-markup after Phase 4 PR 4.5 and PR 4.10.
- **Phase 2:** complete with merged PR 2 makehelp; the final frozen-snapshot audit found no additional legacy bug-fix PR.
- **Phase 3:** PRs 3.1–3.3 for behavior-preserving collection, random ABI, and silent build rules. PR 4.8 owns parser/prompt work, and merged upstream PR 301 supplies the implemented POSIX terminal-header repair for Phase 1 PR 3.5.
- **Phase 4:** PRs 4.1–4.12 for master overlap, build guards, NODE/HTML/GC, evaluator, parser/I/O/printing, terminal, and graphics foundations. PR 4.2 and PR 8.8 split `.gitignore` ownership by introduced build/output behavior; PR 4.6 excludes work already carried by corrected PR 212.
- **Phase 5:** PRs 5.1–5.11 for browser/Node profiles, startup, Asyncify/bridge, terminal I/O, SVG, IDBFS, and browser/Node smoke gates.
- **Phase 6:** PRs 6.1–6.13 for terminal, keyboard/touch, editor, autocomplete/help/settings, accessibility, graphics, Web primitives, and demos.
- **Phase 7:** PRs 7.1–7.12 for tooling, SDK, runners, CI, PWA, staging, packaging, publication, and live verification. The as-built 4.0.5 Emscripten pin is the baseline; an upgrade remains optional and separately approved.
- **Phase 8:** PRs 8.1–8.9 for manual/help/examples/platform docs, move-only/obsolete cleanup, generated-artifact policy, and cumulative audit.

## Validation

1. Count top-level checked and unchecked task boxes and reconcile both with the burndown table.
2. Verify that the file links and repository refs match the source documents.
3. Check that no proposed work is described as started, merged, pushed, or approved unless already evidenced.
4. Run `node scripts/format-whitespace.js --check --changed` after the tracker is staged or changed.
5. Inspect the final diff for Markdown whitespace and issue readability.

## Plan Todos

- Finish source and evidence review.
- Draft the issue-ready tracker in `docs/plans/`.
- Reconcile task counts with the Gantt and burndown data.
- Format and verify the final Markdown diff.

<!-- Co-authored by GitHub Copilot. Scope: WASM upstream Phase 3-8 progress-plan reconciliation. Model and reasoning-effort setting unavailable. Elapsed: 9 minutes, measured from 2026-12-10T03:13Z through 2026-12-10T03:22Z. Energy (kWh) and CO2: unavailable. -->
