# Executive Summary: Backporting the Frozen Web Edition into `master`

> **Status:** Revised 2026-12-03 for numbered PR planning and host-wrapper operation. This is the maintainer-facing summary of `wasm-upstream-integration.md`, the frozen-snapshot backport source of truth.

## Goal

Incrementally backport the intentional functionality of the frozen `wasm` snapshot into `jrincayc/ucblogo-code:master` through small, independently reviewable PRs. Master is the healthy integration target; `wasm` is not an ongoing development branch.

The integration credibility comes from disciplined scope, fresh evidence, commented tests, surgical C diffs, and PRs that answer one clear review question.

Planning is maintained in the `/home/jeff/ucblogo-copilot` host wrapper. Upstream integration evidence and work belong in `/home/jeff/ucblogo-code`, with `upstream/master` or an explicitly named predecessor as the base. The wrapper's `n1ywb-1/ucblogo-copilot:master` branch is a pristine mirror and is not an integration branch.

After audit approval, approved frozen-snapshot changes will be pulled or backported into a cumulative integration branch. That branch exists to stage and reconcile integrated work; implementation must still be split into focused upstream PRs rather than submitted as one snapshot merge.

## Backport priority

1. **Recognize the historical PR disposition.** PR #283 was incorporated into upstream ASAN work that has approval and is expected to merge. PR #268 was rejected upstream; it is not an implementation target.
2. **Land PR 1, wx smoke and CI-owned baselines.** Use Python/Pillow and Xvfb for the approved three-scene/five-stage wx visual smoke and upload reviewable stage images. HTML-string/literal-markup remains deferred.
3. **Land PR 1.5, Python cache/temp `.gitignore` hygiene.** Change only `.gitignore`, with standard Python bytecode/cache/test/coverage/local-environment patterns and no generic framework, distribution/build, IDE, secret, or host-policy additions.
4. **Record PR 2, the makehelp TDD fix, as complete.** Upstream [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290) merged the narrow makehelp correction.
5. **Land PR 3, the Python native grader pilot.** Replace weak native result grading with a Python 3 standard-library grader.
6. **Land the remaining Phase 1 native PRs 4–9.** Continue with terminal objects/no-objects, PTY, ASAN, and the expanded native suite.
7. **Close Phase 2 after PR 290.** The final frozen-snapshot hunk audit found no additional setup-valid legacy bug fix; Phase 2 reopens only for a newly demonstrated native defect with explicit scope approval.
8. **Backport general improvements in Phase 3.** Add the remaining backward-compatible collection, numeric, and build-improvement PRs separately from defect repair. Merged upstream PR 301 supplies the Phase 1 PR 3.5 termios-header repair, so it is not counted or reimplemented again.
9. **Land shared foundations in Phase 4.** Reconcile master overlap, build guards, the remaining post-PR-212 GC/NODE compatibility, parser/I/O, terminal/graphics, and the minimum 4.0.5 Emscripten foundation. Split `.gitignore` exclusions by the phase that introduces each generated output.
10. **Land the browser/Node skeleton in Phase 5.** Separate build profiles, startup/lifecycle, bridge, terminal I/O, graphics, persistence, and smoke gates are bite-sized PRs.
11. **Land browser experience in Phase 6.** Terminal, editor/help/settings, accessibility, graphics controls, Web primitives, and demos are feature-sized PRs.
12. **Land tooling/PWA/deployment in Phase 7.** Revalidate the as-built 4.0.5 pin, then gate any toolchain upgrade separately. CI, PWA, staging, packaging, and publication never publish by merge alone.
13. **Finish docs, organization, and cleanup in Phase 8.** The final PR closes the static convergence ledger against the complete cumulative diff.

## Approach

### 1. Phase 0 audits the frozen snapshot

Record master and snapshot SHAs, PR states, and the complete hunk/dependency inventory. Capture fresh baseline evidence and build a static convergence ledger. Phase 0 creates no PR and tracks no ongoing `wasm` commits.

### 2. Phase 1 adds test/CI/CD insurance

The ordered implementation stack starts with PR 1 wx/Pillow smoke and CI-owned baselines, then PR 1.5 for Python cache/temp `.gitignore` hygiene, then the now-completed PR 2 makehelp TDD fix, then PR 3 the Python native-result grader. PR 4–9 cover terminal objects/no-objects, PTY, ASAN, and the expanded suite. Exact PR scopes and merge gates are in [the Phase 1 plan](./wasm-upstream-phase-1.md). The PR-by-PR estimates and issue checklist are maintained in [the PR tracker](./wasm-upstream-integration-pr-tracker.md).

Native wx and Unix terminal tooling uses Python 3 and approved system packages as the proposed scripting base. PR 1 is intentionally the forgiveness-first acceptance pilot: it adds wx/Pillow smoke, CI-owned baselines, and reviewable screenshot artifacts. PR 1.5 is a separate `.gitignore`-only change and does not establish or revise the native-tooling policy. PR 2 madehelp is already merged, and PR 3 replaces weak native result grading with a Python standard-library grader. Remaining native PR implementation is subject to the upstream Python/Pillow disposition; Wasm-only tooling may use JavaScript/Node.

Phase 1 contains no C behavior, runtime, UI, PWA, deployment, or generated-artifact implementation. A test that reveals a defect opens a separate later implementation PR.

### PR stack landing protocol

Every upstream PR starts in draft. The maintainer reviews the complete stack, performs a final review and approval of the PR at the bottom of the stack, and asks for upstream review only for that bottom PR. Upstream approves and merges the bottom PR; the remaining PRs are then restacked/rebased onto updated master, the stack is reviewed again, and the cycle repeats. Higher PRs do not become merge-ready merely because their own CI passes.

For the current Phase 1 stack, upstream [PR 289](https://github.com/jrincayc/ucblogo-code/pull/289) is currently ready for upstream review and is the active bottom PR. This summary records the process only; it does not change, mark ready, restack, merge, or otherwise operate any PR.

### 3. Phase 2 fixes broken legacy behavior

Phase 2 is complete for the frozen snapshot: PR 290 is merged, and no other fix-shaped snapshot hunk established a setup-valid legacy-native defect. Future defects must supply fresh evidence and explicit Phase 2 reopening; Web-origin reader changes belong in PR 4.8 rather than being inferred as native bug fixes.

### 4. Phase 3 improves legacy code generally

Backport backward-compatible general improvements only after the Phase 1 review queue resolves. The as-built termios correction removes the former terminal item from Phase 3, leaving collection cleanup, `srandom` ABI alignment, and silent build rules. Improvements to parser/I/O, printing, GC/lifetime, graphics, and terminals remain in the shared later phases unless new native evidence reopens Phase 2.

### 5. Later phases backport remaining implementation

The numbered Phase 4–8 stacks are in [the integration source of truth](./wasm-upstream-integration.md). Each later PR has a dependency, exact source scope, merge gate, validation target, and explicit exclusions. PR 4.6 starts from the corrected PR 212 state and excludes duplicated ASAN/fake-stack work. `.gitignore` is not copied wholesale from the snapshot because it contains host-only exclusions; each generated-output rule belongs to the PR that introduces it.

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

- accepted ASAN integration is merged;
- all approved Phase 1 test/CI/CD PRs are merged or explicitly deferred;
- Phase 2 is closed with one evidence-backed, merged, green PR and no additional frozen-snapshot inventory;
- Phase 3 general legacy improvements are backward-compatible and independently justified, with no duplicated termios work;
- master contains incremental C, runtime, UI, persistence, tooling, PWA, deployment, and documentation backports;
- native and Web targets are green;
- no frozen-snapshot capability remains unexplained;
- PR #268 remains recorded as upstream-rejected and excluded;
- master is the canonical integrated source.

<!-- Co-authored by GitHub Copilot. Scope: frozen-WASM Phase 3-8 executive reconciliation. Model and reasoning-effort setting unavailable. Elapsed: 9 minutes, measured from 2026-12-10T03:13Z through 2026-12-10T03:22Z. Energy (kWh) and CO2: unavailable. -->
