# Phase 3/4 Orchestration Plan

> **Status:** Approved trunk-based implementation preplan. This plan assumes
> upstream [PR 212](https://github.com/jrincayc/ucblogo-code/pull/212) and
> [PR 293](https://github.com/jrincayc/ucblogo-code/pull/293) will be accepted
> and merged. It does not authorize implementation until the normal research,
> Plan, and Test Plan stages pass their gates.

## Task Preflight Card

- Repository identity: host `n1ywb-1/ucblogo-copilot`; source
  `n1ywb-1/ucblogo-code`
- Repository path: `/home/jeff/ucblogo-copilot`
- Source worktree path: `/home/jeff/ucblogo-copilot/ucblogo-code`
- Host branch: `main`
- Source planning SHA: `3eec15e8533dbf57336cceecf6299ed42b33e5c7`
- Dirty state: source submodule modified; host has an existing submodule
  gitlink change and untracked `.worktrees/`
- Edit/commit/push/PR permission: plan commit is authorized; source
  implementation, pushes, and draft PR publication require the continuing
  workflow and explicit stage approval
- Required skills: build/deploy, interpreter development, safe Bash
- Current stage/revision: preplan / Phase 3/4 research

## Scope Guard Card

- Active scope: Phase 3 PR 3.1–3.3 and Phase 4 PR 4.1–4.12
- Excluded: implementation outside these numbered PR scopes, Phase 5+,
  generated artifacts, source edits for speculative cleanup, pushes, merges,
  and PR publication before the applicable stage gates
- Protected files/hunks: no implementation-specific hunks are pre-approved
- Stop conditions: evidence contradicts the merge assumption, exact source
  base changes, or a planned PR duplicates an upstream predecessor

## Merge Assumption

Planning proceeds under the assumption that PR 212 and PR 293 are accepted and
merged. PR 212 is the GC/ASAN predecessor for PR 4.6. PR 293 supplies the
implemented POSIX terminal-header repair and supersedes the former Phase 3
terminal work.

The assumption is a planning aid, not evidence that the PRs have merged.
Implementation packets must record the actual merge commits before their
worktrees are created.

## Trunk-Based Swimlane Model

- Use one approved integration trunk.
- Give each swimlane a short-lived private branch and isolated worktree.
- Integrate early and often into the trunk whenever a dependency or shared
  code change is ready.
- Rebase private branches onto the current trunk before integration.
- Resolve conflicts in the private branch or at the trunk integration gate.
- Avoid merge commits unless repository history requires them.
- Do not rebase commits already shared or pushed without explicit approval.
- Draft PR work may be published incrementally only for work with a coherent
  upstream review boundary.

## Shared Gates

1. Confirm the final upstream/master revision and PR 212/293 merge commits.
2. Confirm maintainer approval for each numbered PR scope.
3. Record PR 212 ancestry and exclude duplicated ASAN/fake-stack work.
4. Record PR 293 ancestry and avoid duplicate terminal-header changes.
5. Create one fresh master-based worktree and private branch per coherent PR
   swimlane.
6. Reserve integration ownership to one lead; PR workers do not integrate
   peer branches directly.

## Phase 3 Swimlanes

### PR 3.1: collection cleanup

- Ownership: `lists.c`, `memberp_help`, and
  `member`/`member?`/`substring?` focused coverage
- Status: independent of math and build-rule swimlanes
- Validation: native and wx predicate suites remain green

### PR 3.2: random ABI

- Ownership: `math.c`, `lrerandom`, and random sequence boundaries
- Status: independent of collection and build recipes
- Validation: native compile without signature mismatch and stable rerandom
  sequences

### PR 3.3: silent build rules

- Ownership: `configure.ac`, `Makefile.am`, and supported silent recipes
- Status: build-rule integration candidate
- Validation: clean native/wx builds in normal and `V=1` modes with unchanged
  target/source selection

Phase 3 branches integrate early into the trunk. Run native terminal and wx
regression matrices after trunk updates.

## Phase 4 Foundation Lane

1. PR 4.1 master/native overlap reconciliation
2. PR 4.2 native-safe build/source selection
3. PR 4.3 shared target/backend guard declarations
4. PR 4.4 minimum Emscripten 4.0.5 compile/link skeleton

The foundation lane is serial because source/build selection, guard macros,
and target profiles determine whether later C work compiles. PR 4.1 must
precede snapshot-derived native changes.

## Phase 4 Parallel Swimlanes

### Data and memory

- PR 4.5: NODE/HTML data contract in `logo.h`, `globals.h`, `logodata.c`,
  `init.c`, and `mem.c`
- PR 4.6: remaining GC/lifetime delta after merged or approved PR 212

### Interpreter contracts

- PR 4.7: evaluator/control guard in `eval.c`
- PR 4.8: parser/input contract in `parse.c` and `globals.h`
- PR 4.9: file/line-key I/O in `files.c` and `globals.h`

PR 4.8 requires explicit approval for nullable-prompt semantics and every
nullable-prompt dereference.

### Output and platform adapters

- PR 4.10: terminal-neutral printing in `print.c`
- PR 4.11: terminal/no-graphics backend in `term.c`, `nographics.c`, and
  backend Makefile branches
- PR 4.12: shared graphics contract in `graphics.c` and backend selection

These swimlanes may develop in parallel but integrate early when they share
headers, build inputs, or runtime state.

## Dependency Graph

- Phase 3.1, 3.2 → Phase 3 trunk integration
- Phase 3.3 → Phase 4.2/4.4 foundation
- PR 212 → PR 4.6
- PR 293 → PR 4.11/terminal precedence, without duplicate work
- 4.1 → 4.2 → 4.3 → 4.4
- 4.3/4.4 → 4.5/4.7/4.8/4.9/4.10/4.11/4.12
- 4.5 → 4.6
- 4.6 → shared GC-dependent validation

## Conflict Resolution

- Reconcile master overlap in PR 4.1 before copying snapshot hunks.
- Keep `.gitignore` additions narrow: only paths introduced by 4.2 and 4.4.
- Keep build/Makefile changes hunk-limited.
- Mixed files (`eval.c`, `parse.c`, `print.c`, `files.c`, `graphics.c`,
  `logo.h`, `globals.h`) require hunk-level ownership and cumulative diff
  review.
- Integrate reviewed branches promptly into the trunk.

## Validation Matrix

- Phase 3: native/wx predicate, random, and build matrices.
- Phase 4 foundation: native terminal/wx objects/no-objects and browser/Node
  4.0.5 link checks.
- Data/GC: conversion/GC tests, ASAN where applicable, and native/wx
  regressions.
- Parser/I/O/printing: PTY, EOF, redirected input, `keyp`, file/line behavior,
  literal printing, wx, and dribble cases.
- Terminal/graphics: terminal state, no-graphics builds, native turtle, and
  wx smoke/visual gates.

## Rollback and Stop Rules

- Stop if upstream approval or the exact predecessor merge state contradicts
  this assumption.
- Stop if a proposed PR duplicates PR 212 or PR 293.
- Roll back the PR-level commit range, not peer work.
- Do not rewrite pushed history without explicit approval.
- Pause dependent work after an escaped defect or prior-gate failure.

## Plan Todos

- Complete bounded MAI-only research with exact symbols and tests
- Resolve live merge assumptions and predecessor commits
- Approve the implementation Plan
- Approve the Test Plan
- Create short-lived swimlane branches and draft PR task cards
- Run staged implementation, review, and QA gates

<!-- Co-authored by GitHub Copilot. Scope: Phase 3/4 orchestration plan.
Model: MAI Code 2 Flash; reasoning-effort setting unavailable. Energy (kWh)
and CO2: unavailable. -->
