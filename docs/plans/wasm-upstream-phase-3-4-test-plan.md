# Phase 3/4 Test Plan

> **Status:** Test Plan for the MAI-only normal workflow. This document
> specifies tests but does not implement test patches, source changes,
> branches, builds, draft PRs, pushes, or merges.

## Task Preflight Card

- Repository identity: host `n1ywb-1/ucblogo-copilot`; source
  `n1ywb-1/ucblogo-code`
- Repository path: `/home/jeff/ucblogo-copilot`
- Source worktree path: `/home/jeff/ucblogo-copilot/ucblogo-code`
- Host branch: `main`
- Host Plan revision:
  `434ab5bd7becd4e96de4c2e07c0325702bc485eb`
- Source planning revision:
  `3eec15e8533dbf57336cceecf6299ed42b33e5c7`
- Live upstream master:
  `46691a10f38a7598a6df77ed00c0b1a89c6eea76`
- Target artifacts: this Test Plan only
- Allowed files: this host planning document
- Excluded/protected files: source/test implementation, worktrees, branches,
  build outputs, generated artifacts, pushes, merges, and PRs
- Edit/commit/push/PR permission: Test Plan document only
- Required skills: build/deploy, interpreter development, safe Bash
- Current stage/revision: Test Plan / post-Plan approval

## Scope Guard Card

- Active scope:
  - P3-1 `lists.c` / member-predicate behavior
  - P3-2 `math.c` / native `srandom` ABI
  - P3-3 `configure.ac` / `Makefile.am` / silent build rules
- Excluded:
  - Test implementation in source
  - P4 implementation packets
  - PR 212/PR 293/PR 301 reimplementation
  - Phase 5+
  - Generated Web/WASM artifacts
- Protected hunks: no source hunks are approved in this stage
- Human approval boundary: implementation starts only after this Test Plan
  passes QA and receives explicit approval

## Evidence Identity Card

- Plan source:
  [Phase 3/4 orchestration Plan](wasm-upstream-phase-3-4-orchestration-plan.md)
- Plan QA result: PASS at host `434ab5b`
- Live master:
  `46691a10f38a7598a6df77ed00c0b1a89c6eea76`
- PR 212: open, `CHANGES_REQUESTED`, no merge commit
- PR 293: open, no merge commit
- PR 301: merged into live master at `46691a1`
- Verification basis: live `gh pr view` and upstream master history

## Test Plan Preconditions

Before implementation:

1. Verify the exact live master SHA and all active branch bases.
2. Use a fresh master-based worktree for P3-1, P3-2, and P3-3.
3. Keep P3-1, P3-2, and P3-3 primary source ownership separate.
4. Install only already-approved native build dependencies.
5. Preserve existing `UnitTests.lg` suite registration.
6. Do not add third-party grader or browser dependencies to P3 work.

Setup for native terminal profiles:

```sh
autoreconf --install
./configure --disable-wasm --disable-wx --disable-x11 --enable-objects --enable-gitid --disable-docs
make regenerate-help-index
make
```

Setup for terminal without objects:

```sh
autoreconf --install
./configure --disable-wasm --disable-wx --disable-x11 --disable-objects --disable-gitid --disable-docs
make regenerate-help-index
make
```

Setup for wx objects:

```sh
autoreconf --install
./configure --disable-wasm --enable-wx --enable-objects --enable-gitid --disable-docs
make regenerate-help-index
make
```

## P3-1: Member-Predicate Behavior

### Goal

Prove that removing unused `val` state from `memberp_help` does not change
`member`, `memberp`, `member?`, `substringp`, or `substring?` behavior.

### Red/Green Disposition

This is behavior-preserving cleanup, not a demonstrated wrong behavior.
Expected red evidence is not appropriate. The baseline suite and proposed
focused assertions must be green before and after the C edit.

### Baseline Cases

Before editing, add no test implementation. Run or inspect the existing
`UnitTests-Predicates.lg` suite and record the baseline.

### Proposed Discriminating Cases

Add compact assertions to `tests/UnitTests-Predicates.lg`, and register each
new procedure in `MAKE "Tests.Predicates`:

- List membership:
  - `MEMBERP "b [a b c]` produces true.
  - `MEMBERP "x [a b c]` produces false.
  - `MEMBER "b [a b c]` produces `[b c]`.
  - `MEMBER "x [a b c]` produces the empty list.
- Word/substring membership:
  - `MEMBERP "bc "abc` produces true.
  - `MEMBERP "x "abc` produces false.
  - `SUBSTRINGP "b "abc` produces true.
  - `SUBSTRINGP "z "abc` produces false.
- Array membership:
  - `MEMBERP "b {a b c}` produces true.
  - `MEMBERP "x {a b c}` produces false.
- Aggregate input:
  - aggregate first input does not crash or change predicate output.
- Case-insensitive behavior:
  - repeated positive and negative checks with differing letter case.

Each test procedure shall output one boolean and avoid side effects.

### Validation Commands

Run the suite in terminal objects, terminal no-objects, and wx objects
profiles:

```sh
timeout 120s ./ucblogo "$GITHUB_WORKSPACE/tests/UnitTests.lg" - -f "$GITHUB_WORKSPACE/logo-unit-test-results.txt" -x
```

Use `node scripts/grade-logo-test-results.js --github-actions` for the native
terminal report and the existing xvfb wx job for wx.

### Acceptance

- No list, word, array, substring, or aggregate result changes.
- Existing predicate tests remain green.
- `lists.c` contains no behavior change beyond unused `val` removal.
- Native terminal objects/no-objects and wx objects jobs pass.

### Teardown

Return the private worktree to a clean state. Preserve no temporary
result files unless the PR retains reviewable evidence.

## P3-2: Native Srandom ABI

### Goal

Prove that `lrerandom` uses the POSIX seed ABI without changing ordinary
seed-sequence behavior.

### Red/Green Disposition

No setup-valid ABI mismatch or wrong-sequence defect is established in this
plan. Before the C edit, the proposed reset-sequence tests shall be green.
An ABI compile check is red only if the platform or signature evidence
demonstrates a mismatch.

### Proposed Cases

Add compact assertions to `tests/UnitTests-Random.lg`:

- Explicit-seed repeatability:
  - reset seed `12345`, collect a small sequence;
  - reset seed `12345`, collect the same sequence;
  - compare equal.
- Default-seed repeatability:
  - reset with no input, collect a sequence;
  - reset with no input, collect the same sequence.
- Boundary seeds:
  - reset with `0`;
  - reset with `-1`;
  - reset with a positive value larger than signed 32-bit range, only if
    FIXNUM/ABI coverage is approved for that platform.
- Ordinary random ranges:
  - existing monadic/dyadic/negative/bad-range tests remain green.

The test shall compare sequences, not hardcode implementation-specific values.

### Validation Commands

Run native terminal objects/no-objects suites and wx objects suite. Add compile
verification for `HAVE_SRANDOM` with the platform's native toolchain.

### Acceptance

- Native builds compile without a `srandom`/seed signature mismatch.
- Explicit/default reset sequences repeat.
- Existing random range behavior remains unchanged.
- `init.c` startup seeding is not changed in P3-2.

### Teardown

Remove temporary sequence output from private build/test worktrees.

## P3-3: Silent Native Build Rules

### Goal

Enable Automake silent native build output without changing targets or source
selection.

### Red/Green Disposition

This is build plumbing, not a demonstrated build defect. The baseline build
target matrix shall pass before the recipe edit and remain green after it.

### Proposed Cases

- Default terminal objects build:
  - configure succeeds;
  - build uses the same core and terminal sources;
  - normal output is quiet;
  - no target/source selection changes.
- `V=1` terminal objects build:
  - every relevant compile/link command is visible.
- Default terminal no-objects build:
  - no objects source is selected;
  - normal output is quiet.
- `V=1` terminal no-objects build:
  - full command lines are visible.
- wx objects build:
  - wx/C++ sources remain selected;
  - normal quiet output and `V=1` full output both work.
- Custom native recipe:
  - `git.c`/`make regenerate-help-index` behavior remains unchanged.

### Validation Matrix

| Profile | Configure flags | Quiet check | V=1 check |
| --- | --- | --- | --- |
| Terminal objects | `--disable-wasm --disable-wx --disable-x11 --enable-objects --enable-gitid --disable-docs` | Default make | `make V=1` |
| Terminal no-objects | `--disable-wasm --disable-wx --disable-x11 --disable-objects --disable-gitid --disable-docs` | Default make | `make V=1` |
| wx objects | `--disable-wasm --enable-wx --enable-objects --enable-gitid --disable-docs` | Default make | `make V=1` |

### Acceptance

- Same source lists and target binaries before and after.
- Default output suppresses routine compile/link noise.
- `V=1` exposes complete commands.
- Existing UnitTests suites pass in each relevant native profile.
- mac/dmg and packaging recipes remain outside P3-3 unless separately
  approved.

### Teardown

Clean only the private build profile. Do not switch or clean pre-existing
user worktrees.

## Aggregate P3 Validation

Run focused and aggregate checks after each packet green state:

- P3-1: predicate suite plus native terminal/wx suites.
- P3-2: random suite plus native terminal/wx suites.
- P3-3: clean build/source matrix plus native terminal/wx suites.
- Trunk integration: rebase private packets onto the approved trunk; run only
  affected suites, then native terminal objects/no-objects and wx objects.

No unrelated Logo suite should be expanded in P3 implementation.

## Fixture And Artifact Policy

- Compact Logo assertions are the only P3 fixtures.
- No copied large files or sensitive data are required.
- Terminal and wx result text may be retained as review evidence.
- Baseline mismatch images are not applicable to P3.
- No generated build outputs or source-generated artifacts are committed.

## Phase 4 Test Boundary

P4 test definitions remain blocked until exact master gaps and hunks exist.

- P4-1: master/native conflict inventory plus raw-diff review.
- P4-2/P4-3: native build and target guard matrix.
- P4-4: exact Emscripten 4.0.5 browser/Node link verification.
- P4-5/P4-6: HTML/NODE identity and GC/ASAN stress.
- P4-7: evaluator suites.
- P4-8: PTY, redirected input, EOF, and nullable-prompt cases if approved.
- P4-9: file streams, `keyp`, EOF, and line behavior.
- P4-10: literal terminal, wx markup, and dribble behavior.
- P4-11: closed by merged PR 301; no duplicate terminal test packet.
- P4-12: native turtle/wx smoke only if a native-only gap is proved.

## Rollback and Stop Rules

- Reject a setup/syntax failure as an invalid red result.
- Stop a packet while an unexpected suite failure is diagnosed.
- Do not start dependent packet work until the failing invariant is resolved.
- Retain exact worktree SHA, commit SHA, command, environment, and report.
- Roll back only the packet commit range; do not revert peer work.
- Do not rewrite pushed history.

## Upstream Maintainer Brief

- Behavior: P3 preserves member-predicate, random-sequence, and native build
  behavior.
- Welcome value: focused tests make these compatibility improvements
  reviewable and resistant to ABI/build regressions.
- Scope: P3-1 test/cleanup, P3-2 seed ABI/random reset coverage, P3-3 build
  output/source-selection coverage.
- Evidence: native terminal objects/no-objects, wx objects, and existing
  result grading.
- Risk: P3-2 seed-width behavior and P3-3 Automake profile coverage remain
  platform-sensitive; P4 work is not implied as implementation-ready.
