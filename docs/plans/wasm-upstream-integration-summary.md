# Executive Summary: Backporting the Frozen Web Edition into `master`

> **Status:** Revised 2026-12-02 for host-wrapper operation. This is the maintainer-facing summary of `wasm-upstream-integration.md`, the frozen-snapshot backport source of truth.

## Goal

Incrementally backport the intentional functionality of the frozen `wasm` snapshot into `jrincayc/ucblogo-code:master` through small, independently reviewable PRs. Master is the healthy integration target; `wasm` is not an ongoing development branch.

The integration credibility comes from disciplined scope, fresh evidence, commented tests, surgical C diffs, and PRs that answer one clear review question.

Planning is maintained in the `/home/jeff/ucblogo-copilot` host wrapper. Upstream integration evidence and work belong in `/home/jeff/ucblogo-code`, with `upstream/master` or an explicitly named predecessor as the base. The wrapper's `n1ywb-1/ucblogo-copilot:master` branch is a pristine mirror and is not an integration branch.

After audit approval, approved frozen-snapshot changes will be pulled or backported into a cumulative integration branch. That branch exists to stage and reconcile integrated work; implementation must still be split into focused upstream PRs rather than submitted as one snapshot merge.

## Backport priority

1. **Dispose of ASAN integration separately.** PR #283 is closed/unmerged and predates this plan. Its ASAN/fake-stack GC work is a historical exception, not a template for future PR history. Record whether it is superseded, retired, or reopened before planning the next PR.
2. **Land the makehelp fix early.** Keep this severe, narrow legacy bug fix outside the test-infrastructure PRs and submit it as soon as setup-valid review evidence is available.
3. **Add ASAN CI and unit-test runs next.** Run normal and ASAN builds and grade unit results for wx and Unix terminal targets where supported.
4. **Merge wx smoke and visual-diff coverage.** Preserve CI-owned turtle-graphics screenshots and visual baselines; change baselines only for intentional appearance changes.
5. **Backport the expanded test suite.** Increase Logo unit coverage after the ASAN and visual smoke gates are established.
6. **Phase 2: backport other legacy bug fixes.** Enter only demonstrated regressions or incorrect legacy behavior, with red/green or equivalent evidence and a legacy-proof validation matrix.
7. **Phase 3: backport general legacy improvements.** Add backward-compatible native/C improvements that are not bug fixes, kept separate from defect repair and modernization when practical.
8. **Later phases: backport shared, Web, packaging, and cleanup work.** Land shared compatibility, the WASM skeleton, runtime, UI, PWA/deployment, docs, and organization in master-based capability phases.

## Approach

### 1. Phase 0 audits the frozen snapshot

Record master and snapshot SHAs, PR states, and the complete hunk/dependency inventory. Capture fresh baseline evidence and build a static convergence ledger. Phase 0 creates no PR and tracks no ongoing `wasm` commits.

### 2. Phase 1 adds test/CI/CD insurance

After PR #283 disposition, the next PRs should maximize useful regression coverage with the minimum maintainable infrastructure:

- expanded Logo unit cases for wx and Unix console;
- memory/GC/ASAN and allocation-heavy cases where approved;
- PTY and wx smoke infrastructure;
- CI-owned baselines;
- individual result grading and visible failure reporting;
- only the build/toolchain plumbing required to run tests.

Phase 1 contains no C behavior, runtime, UI, PWA, deployment, or generated-artifact implementation. A test that reveals a defect opens a separate later implementation PR.

### 3. Phase 2 fixes broken legacy behavior

Backport demonstrable legacy bugs as narrow PRs with setup-valid failing evidence, focused regression coverage, and green native validation. Do not combine an unrelated general improvement or cleanup.

### 4. Phase 3 improves legacy code generally

Backport backward-compatible general improvements only after bug-fix priorities are addressed. These should improve maintainability, platform boundaries, parser/I/O, printing, GC/lifetime, graphics, terminals, build support, or testability without claiming to repair a known wrong behavior.

### 5. Later phases backport remaining implementation

Phase 4 covers shared C/build compatibility, Phase 5 the WASM skeleton, Phase 6 the browser experience, Phase 7 tooling/CI/CD/PWA/deployment, and Phase 8 docs/organization/cleanup.

### 6. Preserve scope and rationale

Every PR explains the overall purpose and each meaningful semantic block:

- problem and necessity;
- Web Edition versus general UCBLogo purpose;
- affected legacy invariant;
- fresh evidence; and
- excluded neighboring work.

General UCBLogo improvements are not hidden inside ASAN or test PRs. An unrelated fix is separate unless explicitly accepted.

### 7. Keep C surgical and scope QA strict

C backports preserve line endings and whitespace and exclude unrelated cleanup or formatting. More than one substantive semantic set is a warning; mandatory test/build/CI support may remain coupled, but unrelated implementation behavior must move to a later PR.

Before submission, compare the stated scope against the complete raw diff and commit history.

## Maintainer value

The sequence establishes upstream confidence before implementation backports: observable regression coverage, small review units, documented test intent, and a static convergence ledger for the frozen snapshot.

## Completion criteria

The effort is complete when:

- ASAN integration is merged or superseded;
- Phase 1 test/CI/CD insurance is merged or explicitly deferred;
- Phase 2 legacy bug fixes are separately scoped and green;
- Phase 3 general legacy improvements are backward-compatible and independently justified;
- master contains incremental C, runtime, UI, persistence, tooling, PWA, deployment, and documentation backports;
- native and Web targets are green;
- no frozen-snapshot capability remains unexplained;
- PR #268 is superseded or explicitly retired when upstream scope warrants it;
- master is the canonical integrated source.

<!-- Co-authored by GitHub Copilot. Scope: frozen-WASM upstream backport executive summary. Model: MAI Code 2 Flash; reasoning-effort setting unavailable. -->
