# Phase 3/4 Orchestration Plan

> **Status:** MAI-only implementation preplan. It assumes upstream
> [PR 212](https://github.com/jrincayc/ucblogo-code/pull/212) will be accepted
> and merged. Live upstream [PR 301](https://github.com/jrincayc/ucblogo-code/pull/301)
> is already merged, while [PR 293](https://github.com/jrincayc/ucblogo-code/pull/293)
> is closed as superseded duplicate work. Implementation remains unauthorized until the normal Plan and
> Test Plan stages pass their gates.

## Task Preflight Card

- Repository identity: host `n1ywb-1/ucblogo-copilot`; source
  `n1ywb-1/ucblogo-code`
- Repository path: `/home/jeff/ucblogo-copilot`
- Source worktree path: `/home/jeff/ucblogo-copilot/ucblogo-code`
- Host branch: `main`
- Host base SHA: `28b9063a35e3fcce0431826c627d50fd087cd683`
- Host base definition: the exact reviewed host HEAD before this correction
  commit; a subsequent plan commit may advance HEAD without changing source
  scope
- Host dirty state: source submodule pointer modified; `.worktrees/` remains
  untracked
- Source branch: `experiment/pure-logo-test-grader`
- Source planning SHA: `3eec15e8533dbf57336cceecf6299ed42b33e5c7`
- Source dirty state: clean
- Target artifacts: this plan and later Stage-2/Stage-3 deliverables only
- Allowed files: host planning documents and future explicitly approved source
  packets
- Excluded/protected files: implementation source is excluded until Test Plan
  approval; source worktrees, pushes, merges, and PR publication are excluded
- Edit/commit/push/PR permission: plan commit is authorized; source
  implementation, pushes, and draft PR publication require the continuing
  workflow and explicit stage approval
- Required skills: build/deploy, interpreter development, safe Bash
- Current stage/revision: preplan / Phase 3/4 research
- Verification evidence: host and source SHAs confirmed with `git rev-parse`;
  live upstream master and PR dispositions confirmed with `gh pr view`

## Scope Guard Card

- Active scope: Phase 3 PR 3.1–3.3 and Phase 4 PR 4.1–4.12
- Excluded: implementation outside these numbered PR scopes, Phase 5+,
  generated artifacts, source edits for speculative cleanup, pushes, merges,
  and PR publication before the applicable stage gates
- Protected files/hunks: no implementation-specific hunks are pre-approved
- Historical evidence: frozen snapshot, prior PR heads, and tracker state may
  inform the plan but do not establish that a change is on live master
- Human approval boundary: implementation starts only after Plan, Test Plan,
  and each packet gate receive explicit approval
- Expected staged-diff shape: one coherent PR scope per packet; no generated
  artifacts or unrelated cleanup
- Stop conditions: evidence contradicts the merge assumption, exact source
  base changes, or a planned PR duplicates an upstream predecessor

## Merge Assumption

Planning proceeds under the assumption that PR 212 will be accepted and
merged. PR 212 is the GC/ASAN predecessor for PR 4.6.

Live evidence is different: upstream PR 301 is merged at
`46691a10f38a7598a6df77ed00c0b1a89c6eea76`, and PR 293 is closed as superseded
duplicate work. PR 301 supplies the merged POSIX terminal-header repair;
PR 293 is not a second terminal implementation PR to repeat.

Implementation packets must record exact merge commits before worktrees are
created. PR 212 is still open with `CHANGES_REQUESTED` and PR 4.6 remains
blocked until it merges or receives explicit maintainer approval.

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

1. Confirm the final upstream/master revision and PR 212/PR 301 disposition.
2. Confirm maintainer approval for each numbered PR scope.
3. Record PR 212 ancestry and exclude duplicated ASAN/fake-stack work.
4. Record PR 301 ancestry and avoid duplicate terminal-header changes.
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
- PR 301 → PR 4.11/terminal precedence, without duplicate work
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
- Stop if a proposed PR duplicates PR 212 or PR 301.
- Roll back the PR-level commit range, not peer work.
- Do not rewrite pushed history without explicit approval.
- Pause dependent work after an escaped defect or prior-gate failure.

## Evidence Identity Card

- Repository: `n1ywb-1/ucblogo-copilot`
- Host worktree: `/home/jeff/ucblogo-copilot`
- Host base/reviewed revision:
  `28b9063a35e3fcce0431826c627d50fd087cd683`
- Source worktree: `/home/jeff/ucblogo-copilot/ucblogo-code`
- Source planning revision: `3eec15e8533dbf57336cceecf6299ed42b33e5c7`
- Target scope: Phase 3/4 orchestration Plan and worker-readiness metadata
- Artifact: `docs/plans/wasm-upstream-phase-3-4-orchestration-plan.md`
- Artifact verification: hash and blob recorded at commit/QA time by the
  independent verifier; not embedded in the file to avoid self-reference
- Commands/results:
  `git rev-parse HEAD`, `git status --short --branch`,
  `git submodule status`, and `gh pr view 212|293|301`
- Checker: independent MAI-only Development QA
- Verdict: pending fresh QA; no implementation approval
- Approval: host planning commit approved; source implementation not approved
- Linked NCR: required by QA only if this Plan record is found stale or false
- Live upstream master: `46691a10f38a7598a6df77ed00c0b1a89c6eea76`
- Live PR 212: open; `CHANGES_REQUESTED`; no merge commit
- Live PR 293: closed as superseded duplicate work
- Live PR 301: merged as `46691a10f38a7598a6df77ed00c0b1a89c6eea76`
- Verification time: 2026-12-10 UTC
- Evidence basis: `gh pr view` and read-only upstream-master history

## Upstream Maintainer Brief

- Behavior: preserve native collection, random, build, parser/I/O, GC,
  printing, terminal, and graphics semantics.
- Welcome value: backport the frozen snapshot in small, independently
  reviewable compatibility increments.
- Scope: Phase 3 PR 3.1–3.3 plus only proven Phase 4 master gaps.
- Evidence: native/wx predicate, random, and build regressions; ASAN/GC where
  applicable; 4.0.5 browser/Node checks when the pinned SDK is available.
- Risk: PR 212 remains open and PR 4.6 is blocked; PR 301 has already landed
  the terminal-header repair, so PR 293 and PR 4.11 must not duplicate it.

## Plan Todos

- Complete bounded MAI-only research with exact symbols and tests
- Resolve live merge assumptions and predecessor commits
- Approve the implementation Plan
- Approve the Test Plan
- Create short-lived swimlane branches and draft PR task cards
- Run staged implementation, review, and QA gates

## Implementation Plan

### Packet matrix

| Packet | Owning files or symbols | Ready state | Required dependency |
| --- | --- | --- | --- |
| P3-1 | `lists.c`; `memberp_help`; `tests/UnitTests-Predicates.lg` | Ready for Plan/Test Plan approval | Upstream master |
| P3-2 | `math.c`; `lrerandom`; `tests/UnitTests-Random.lg` | Ready for Plan/Test Plan approval | Upstream master |
| P3-3 | `configure.ac`; `Makefile.am` | Ready for Plan/Test Plan approval | Upstream master |
| P4-1 | `.github/workflows/cd.yaml`; `LogoFrame.h`; `README.md`; `inno/ucblogo.iss`; `makefile.msys`; `winbuild.sh`; `wxTerminal.cpp` | Audit first | Master/native hunk inventory |
| P4-2 | `configure.ac`; `Makefile.am`; help/logolib Makefiles; owned `.gitignore` | Blocked until P3-3 land/result review | P3-3; P4-1 |
| P4-3 | `logo.h`; `globals.h`; target guards | Ready only after exact guard hunk inventory | P4-2 |
| P4-4 | `configure.ac`; `Makefile.am`; `.gitignore` | Blocked locally | P4-2/P4-3; pinned Emscripten 4.0.5 |
| P4-5 | `logo.h`; `globals.h`; `logodata.c`; `init.c`; `mem.c` HTML sweep | Blocked until hunk/GC test evidence | P4-3/P4-4 |
| P4-6 | `mem.c`; `main.c`; `globals.h`; remaining GC/lifetime delta | Blocked | Merged PR 212 |
| P4-7 | `eval.c`; native NIL/UNBOUND/control hunks | Blocked until native-only hunk inventory | P4-3 |
| P4-8 | `parse.c`; `globals.h`; `reader` prompt/EOF contract | Blocked until nullable-prompt approval | P4-3 |
| P4-9 | `files.c`; `globals.h`; stream precedence and `keyp` | Blocked until native/wx hunk inventory | P4-3 |
| P4-10 | `print.c`; `logo.h`; `globals.h`; literal printing/dribble | Blocked until HTML/native hunk split | P4-5 |
| P4-11 | `term.c`; `nographics.c`; backend Makefiles | Closed by merged PR 301 | PR 301 merge at `46691a1` |
| P4-12 | `graphics.c`; backend Makefile selection | Candidate for re-estimation/closure | Proven native-only gap |

### Live revision gate

- PR 301 is merged into upstream master at `46691a1`; PR 4.11 is therefore
  already landed and must not be reimplemented unless fresh no-graphics
  evidence establishes a separate gap.
- PR 293 is closed as superseded and is not the merged terminal implementation; do not
  create a second PR or worktree for its scope.
- PR 212 remains open with `CHANGES_REQUESTED`; PR 4.6 remains blocked pending
  merge or explicit maintainer approval.
- Worktree creation bases later PRs on the exact resolved upstream-master SHA,
  not the planning-only frozen snapshot SHA.

### Execution waves

1. Create three private Phase 3 worktrees from live upstream master.
2. Implement and test PR 3.1, 3.2, and 3.3 in parallel swimlanes.
3. Integrate reviewed green packets early into one trunk branch.
4. Recheck the trunk with native terminal and wx/object profiles.
5. Open independent draft PRs for coherent Phase 3 changes.
6. Begin only Phase 4 packets whose exact master gap is proven.
7. Keep PR 4.6 closed while PR 212 is open with unresolved review findings.
8. Close PR 4.11 as landed through PR 301 unless fresh no-graphics evidence
   creates a separately approved packet.

### PR packet P3-1: member-predicate cleanup

- Branch: `copilot/phase3-p31-member-predicate`
- Files: `lists.c`, `tests/UnitTests-Predicates.lg`
- Change: remove only the unused `val` declaration and assignment in
  `memberp_help`.
- Tests: list, array, word, substring, member tail, and aggregate behavior.
- Acceptance: focused suite and native terminal/wx objects/no-objects suites
  retain the same predicate results.

### PR packet P3-2: native srandom ABI

- Branch: `copilot/phase3-p32-random-abi`
- Files: `math.c`, `tests/UnitTests-Random.lg`
- Change: use `unsigned int` seed conversion and discard the srandom/srand
  return consistently.
- Tests: repeated explicit-seed sequences and default-seed repeatability;
  negative and zero boundary inputs.
- Acceptance: native builds compile on declared platforms and all existing
  random tests plus rerandom checks pass.
- Exclude: `init.c` startup seeding unless separately approved.

### PR packet P3-3: silent native build rules

- Branch: `copilot/phase3-p33-silent-build`
- Files: `configure.ac`, `Makefile.am`
- Change: add Automake silent-rules support and wrap native custom recipes
  with supported silent-rule behavior.
- Tests: clean native terminal objects/no-objects and wx profiles, normal
  quiet output, and `V=1` full-command output.
- Acceptance: selected sources and targets remain unchanged.

### Worker-ready P3 handoff

| Packet | Isolated write state | Input | Dependencies | Ready | Focused check | Output contract | Integration owner | Review/commit owner |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P3-1 | Private worktree; only `lists.c` and `tests/UnitTests-Predicates.lg` | Exact live-master base | None | After Plan and Test Plan approval | Predicate list/array/word/substring assertions; native terminal and wx suites | One C cleanup hunk plus focused test additions | Trunk integration lead | Fresh reviewer; packet committer |
| P3-2 | Private worktree; only `math.c` and `tests/UnitTests-Random.lg` | Exact live-master base | None | After Plan and Test Plan approval | Repeated explicit/default seed sequences and boundary seeds | Unsigned-seed ABI hunk plus rerandom tests | Trunk integration lead | Fresh reviewer; packet committer |
| P3-3 | Private worktree; only `configure.ac` and `Makefile.am` | Exact live-master base | None | After Plan and Test Plan approval | Quiet and `V=1` native terminal/wx objects/no-objects builds | Silent-rules/build recipe hunks only; no source-selection change | Trunk integration lead | Fresh reviewer; packet committer |

P3 packets may run concurrently because their primary source and test files do
not overlap. P3-3 must integrate with the trunk before P4-2/P4-3 branch bases
are accepted.

### P4 worker-readiness boundary

P4-1 through P4-12 are not implementation-worker-ready until exact master
gaps and hunk ownership are established. P4-1, P4-4, P4-5, P4-6, P4-8, P4-9,
P4-10, and P4-12 require research or prerequisite evidence before a packet
owns a file. P4-11 is closed at the reviewed master merge; P4-11 shall not
create a duplicate work packet unless fresh no-graphics evidence is approved.

### Phase 4 packet review

- PR 4.1: audit before implementation; proceed only after a concrete
  master/native conflict list is established.
- PR 4.2 and 4.3: serial build-foundation packets after P3-3.
- PR 4.4: blocked locally until pinned Emscripten 4.0.5 can be activated and
  exact toolchain verification is available.
- PR 4.5: backport only a proven hunk-level HTML/NODE contract with focused
  GC coverage.
- PR 4.7/4.8/4.9/4.10: copy only native-compatible hunks; exclude snapshot
  Web yield/async and mixed-evaluator hunks.
- PR 4.12: re-estimate or close if no native-only graphics capability gap is
  proved.

### Integration and PR publication

- The trunk branch is private and cumulative only until ready to publish;
  peer swimlanes do not merge into each other.
- Private branches rebase onto trunk revisions before integration.
- Each draft PR includes maintainer-facing scope, the behavior invariant,
  exact validation, and a blocker section when incomplete.
- Review comments record partial work, unresolved merge assumptions, and the
  exact failed or skipped check.

<!-- Co-authored by GitHub Copilot. Scope: Phase 3/4 orchestration plan.
Model: MAI Code 2 Flash; reasoning-effort setting unavailable. Energy (kWh)
and CO2: unavailable. -->
