# Plan: WASM Upstream Integration Progress Tracker

> **Status:** Planning artifact for the issue-ready progress tracker. It does not authorize implementation, branch operations, commits, pull requests, pushes, rebases, builds, deployment, or generated-artifact changes.

## Problem

Create a GitHub-issue-ready Markdown progress tracker for incremental backporting of the frozen WASM snapshot into upstream `master`. The tracker must preserve the existing phase boundaries and evidence, distinguish completed Phase 0 work from approval-gated future work, provide a detailed task checklist, use a Gantt chart with one-week sequential phases, and use a burndown chart with one point per task.

## Source of Truth

Use these repository documents:

- [WASM upstream integration plan](./wasm-upstream-integration.md) for phases, quality rules, and scope boundaries.
- [Phase 0 audit report](./wasm-upstream-phase-0-report.md) for completed audit evidence and refs.
- [Phase 1 test/CI/CD plan](./wasm-upstream-phase-1.md) for test/CI/CD scope.
- [Integration executive summary](./wasm-upstream-integration-summary.md) for maintainer-facing sequencing.
- [Frozen snapshot semantic-set ledger](./wasm-upstream-semantic-sets.md) for semantic sets and later PR candidates.
- [Upstream roadmap skill reference](../.github/skills/ucb-logo-build-deploy/references/upstream-roadmap.md) for host and roadmap rules.

## Proposed Deliverable

Create `docs/plans/wasm-upstream-integration-progress.md` with:

1. A concise issue header showing overall status, completed points, remaining points, target, frozen snapshot, and implementation authorization boundary.
2. A legend for completed, active, proposed, blocked, and deferred work.
3. Direct links to the source-of-truth documents and relevant evidence.
4. A detailed checklist partitioned by Phase 0 through Phase 8.
5. A summary table for every phase with sequence, status, task count, points remaining, and approval prerequisites.
6. A Mermaid Gantt chart showing nine sequential one-week phases with no overlaps; the completed Phase 0 is an actual historical phase and later phases are a proposed schedule starting after approval.
7. A Mermaid burndown chart and a companion table. Until difficulty is assigned, every top-level checklist item counts as exactly one point.
8. Approval gates, stop conditions, progress-update guidance, and the no-push/no-PR/no-implementation boundary.

## Checklist and Counting Assumptions

- Each top-level `- [ ]` or `- [x]` item is one task point.
- Every phase starts with a one-point phase objective or exit item so the burndown maps to phase deliverables as well as individual work.
- Phase 0 tasks are checked because the audit report states the audit is complete.
- The makehelp fix and PR #283 disposition remain approval-gated even though they have completed evidence or candidate status.
- All later implementation tasks remain unchecked pending authorization.
- Use 111 total points in the draft: 11 completed Phase 0 points and 100 remaining points.
- The burndown sequence is 111 at baseline, 100 now after Phase 0, then 89, 77, 66, 55, 42, 28, 12, and 0 at the end of Phases 1 through 8.

## Gantt Assumptions

- Use calendar dates beginning Monday 2026-11-30: Phase 0 is 2026-11-30 through 2026-12-06, then Phases 1 through 8 occupy consecutive seven-day periods.
- Mark Phase 0 done and mark Phase 1 onward as proposed work rather than claiming implementation has started.
- If the repository later adopts a different start date, the relative Week 1 through Week 9 labels in the chart and table remain valid and the exact dates should be updated.
- PR #283 disposition and maintainer approvals are prerequisites, not extra overlapping Gantt lanes.

## Detailed Phase Checklists

Draft each checklist against the existing plans:

- **Phase 0:** immutable refs, raw hunk inventory, semantic classification, dependency graph, baseline evidence, convergence ledger, and approval gates.
- **Phase 1:** PR #283 disposition, ASAN CI, normal/ASAN unit grading, PTY and wx smoke, CI-owned baselines, expanded Logo suite, individual result reporting, and test documentation.
- **Phase 2:** makehelp and exact-scope approval, setup-valid red/green evidence, narrow legacy regression, native matrix, ASAN/memory gates, and other demonstrated bug-fix PRs.
- **Phase 3:** backward-compatible general improvements, platform/build cleanup, parser/I/O/printing/GC/graphics/terminal work, and separate bug-fix versus improvement PR boundaries.
- **Phase 4:** master overlap reconciliation, build foundation, target guards, GC/NODE compatibility, evaluator, parser/I/O, graphics, terminal, and WASM foundation.
- **Phase 5:** browser/Node targets, startup/lifecycle, bridge, terminal I/O, SVG graphics, filesystem/persistence, and browser/Node smoke gates.
- **Phase 6:** terminal/editor/help/settings, mobile input, accessibility, themes/BEL, graphics controls, demos, and Web primitives.
- **Phase 7:** npm/toolchain, CI, PWA/Workbox, staging/deployment, release tags, live verification, and rollback policy.
- **Phase 8:** manuals, examples, platform support, build instructions, repository organization, obsolete plans, cleanup, and final convergence accounting.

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

<!-- Co-authored by GitHub Copilot. Scope: WASM upstream integration progress tracker planning artifact. Model and reasoning-effort setting: unavailable. -->
