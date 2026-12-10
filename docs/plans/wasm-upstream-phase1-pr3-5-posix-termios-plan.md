# Plan: Phase 1 PR 3.5 - POSIX Termios Portability Fix

> **Status:** As-built reconciliation complete. Upstream [PR 301](https://github.com/jrincayc/ucblogo-code/pull/301) merged the termios correction at [`46691a10f38a7598a6df77ed00c0b1a89c6eea76`](https://github.com/jrincayc/ucblogo-code/commit/46691a10f38a7598a6df77ed00c0b1a89c6eea76), and superseded [PR 293](https://github.com/jrincayc/ucblogo-code/pull/293) was closed. This document is retained as historical evidence and does not authorize a second implementation.

## Problem

[NCR-2026-12-07-004](https://github.com/n1ywb-1/ucblogo-copilot/issues/39) identifies a latent native-terminal portability defect.

The defect was introduced by merged upstream [PR 213](https://github.com/jrincayc/ucblogo-code/pull/213). PR 213 removed the obsolete Win32/`sgtty` terminal code but also removed the POSIX `termios`/`tcgetattr`/`tcsetattr` branches from `term.c`. The merged revision is [`f0ca245e5215f39de7e24252fd2b1946c321c772`](https://github.com/jrincayc/ucblogo-code/commit/f0ca245e5215f39de7e24252fd2b1946c321c772).

The merged `term.c` declares only:

- `struct termio tty_cooked, tty_cbreak`;
- `TCGETA` in `term_init`;
- `TCSETA` in `charmode_on` and `charmode_off`;
- no `HAVE_TERMIOS_H` branch.

The expanded native terminal CI checks proposed by the numbered Phase 1 stack were not in place when PR 213 merged. Existing CI compiled the wx backend and did not expose this no-wx build regression.

Draft upstream [Phase 1 PR 4](https://github.com/jrincayc/ucblogo-code/pull/292) is the first proposed CI job that configures UCBLogo with `--disable-wx` and compiles `term.c`. It fails on `ubuntu-latest` because configure detects `termios.h` but not `termio.h`. This failure is setup-valid red evidence for a separate source-fix PR. Phase 1 PR 4 must remain CI-only.

## Proposed implementation

Add a separate, corrective **Phase 1 PR 3.5** before Phase 1 PR 4.

### Review question

Can the native no-wx terminal backend compile and operate consistently on systems that provide POSIX `termios.h` without legacy `termio.h`, while preserving the completed obsolete Win32/`sgtty` cleanup?

### Upstream maintainer brief

- **Behavior:** Native terminal builds use the POSIX terminal API when `termios.h` is available; `termio.h` remains only an explicit legacy fallback.
- **Why welcome:** The fix restores a supported no-wx build path and prevents downstream terminal/no-objects, PTY, and ASAN CI from failing before tests run.
- **Scope:** A narrow `term.c` terminal-state correction, plus directly necessary validation and PR evidence.
- **Compatibility:** Preserve wx behavior, obsolete Win32 terminal removal, and legacy `termio.h` fallback.
- **Residual risk:** macOS/BSD and older Unix behavior need platform evidence after the Linux regression is green; no Win32 restoration is intended.

## Canonical task preflight card

- **Repository identity:** `jrincayc/ucblogo-code`.
- **Repository path:** `/home/jeff/ucblogo-copilot/ucblogo-code`.
- **Worktree path:** `/home/jeff/ucblogo-copilot/ucblogo-code`.
- **Planning branch/evidence branch:** `pr4-terminal-objects-ci-canonical`.
- **Current evidence head:** `3a8afbff0996b4d7b6d84041b4811377b69b8948`.
- **Red evidence revision:** [PR 292](https://github.com/jrincayc/ucblogo-code/pull/292) head `3a8afbff0996b4d7b6d84041b4811377b69b8948`.
- **Current upstream base:** `24cb7201928635cebcec4aee1833e1f5212e83a0`.
- **Dirty state:** The source submodule is clean.
- **Target artifacts:** Proposed Phase 1 PR 3.5 branch, commit, and draft PR; separately, a rebased Phase 1 PR 4 branch and draft PR.
- **Edit permission:** Not granted until this plan is approved.
- **Commit, push, and PR permissions:** Require separate explicit approval.
- **Required skills/instructions:** `safe-bash-ucblogo`, `ucb-logo-build-deploy`, `ucb-logo-interpreter-development`, Markdown formatting, and GC instructions only if implementation unexpectedly crosses GC files.
- **Current task/stage/revision:** Documentation-plan stage for NCR 39; no source implementation.

## Canonical scope guard card

- **Active scope:** Static Phase 1 documentation reconciliation first, followed only by the approved corrective source fix.
- **Active/historical evidence:** NCR 39 and linked PR 292/213/208 evidence are active. Existing plans and NCR 34 are historical inputs, not implementation authority.
- **Allowed source files:** Prefer only `term.c`; allow only a directly necessary terminal regression or CI assertion if independent review proves it is required.
- **Allowed documentation files:** Update every relevant Phase 1 stack, roadmap, summary, tracker, progress, estimate, approval gate, and build/deploy reference. Search the repository for stale PR 4–9 or 8-PR Phase 1 references.
- **Excluded files:** `makehelp.c`, GC/evaluator/memory code, suite expansion, the Python grader, wx implementation, ASAN, PTY implementation, PWA/Web/WASM files, and unrelated cleanup.
- **Protected files/hunks:** The existing Phase 1 PR 4 terminal job, the canonical Phase 1 PR 3 grader, upstream master evidence, repository/host policy files, and all existing PR codes. The PR 4 hunk must remain reviewable and unchanged in content.
- **Stop conditions:** Any source change outside `term.c`, ambiguity about the predecessor head, loss of the obsolete Win32/`sgtty` cleanup, a new C behavior change, a failed test requiring unrelated fixes, or unresolved red/green evidence.
- **Human approval boundaries:** Static documentation reconciliation is a separate approval gate. Source implementation, commit, push, upstream draft PR, PR 4 restack, and live evidence updates require separate approvals.
- **Expected staged-diff shape:** Documentation reconciliation may touch Phase 1 planning/tracker files first. Source implementation later changes only `term.c`, or a separate directly necessary test/CI file.

## Canonical evidence identity card

- **Repository identity:** `jrincayc/ucblogo-code` for source evidence; `n1ywb-1/ucblogo-copilot` for NCR 39 and host planning.
- **Worktree path:** `/home/jeff/ucblogo-copilot/ucblogo-code`.
- **Planning branch/evidence branch:** `pr4-terminal-objects-ci-canonical`.
- **Exact artifact or commit:** NCR 39 and upstream PR 292 head `3a8afbff0996b4d7b6d84041b4811377b69b8948`.
- **Target scope:** no-wx terminal API selection and state handling in `term.c`.
- **Target revision:** `24cb7201928635cebcec4aee1833e1f5212e83a0`.
- **Commands/results:** Upstream CI run `47847853086`, terminal job `146728320549`, detected `termios.h` with no `termio.h`, and a setup-valid `term.c` compile failure.
- **Checker/role:** Independent QA and implementation review.
- **Verdict:** BLOCKED for source implementation until documentation reconciliation and the Phase 1 PR 3/Python gate are approved.
- **Approval state:** NCR 39 open and implementation unapproved.
- **Linked NCR:** [NCR 39](https://github.com/n1ywb-1/ucblogo-copilot/issues/39).
- **Timestamp:** 2026-12-07 UTC.

## Phase 1 PR 3.5

### Title

`Phase 1 PR 3.5: Restore POSIX termios support for native terminal builds`

### Review question

Can the no-wx native terminal backend compile and use POSIX terminal state where `termios.h` is available, while retaining a legacy fallback only when `termio.h` is actually detected?

### Branch and predecessor

- Exact branch name: `p1-pr3-5-posix-termios`.
- Start from the live canonical Phase 1 PR 3 head `50f2ee98d0e228a4be17789b47599f5f657d367c`, or refresh to the exact approved successor/predecessor at implementation time. Do not use the historical `93b239b2f8b6070262564df2dff9324ce3020649` head as the live predecessor.
- PR 3.5 does not bypass upstream approval of the canonical Phase 1 PR 3/Python policy gate. It starts only after that gate authorizes later native PR work.
- If upstream master absorbs PR 3 before implementation, refresh to the resulting approved master/predecessor and record the exact new base.
- The PR 3.5 draft is upstream and separate from the PR 4 draft.

### Scope exception

Phase 1 is primarily test/CI/CD work. PR 3.5 is an explicit corrective exception: it contains only the directly necessary native terminal portability source fix and directly necessary validation, not general C work or Phase 2 implementation expansion.

The change becomes Phase 1 PR 3.5 because it blocks the proposed Phase 1 PR 4 terminal CI; it must not be silently folded into PR 4.

### Production change

In `term.c`:

1. Use `struct termios` state when `HAVE_TERMIOS_H` is defined.
2. Use `tcgetattr(0, &tty_cooked)` and `tcsetattr(0, TCSANOW, &tty_cbreak/tty_cooked)` for `charmode_on` and `charmode_off`.
3. Retain `struct termio` and `TCGETA`/`TCSETA` only under a real `HAVE_TERMIO_H` fallback.
4. Do not add `sgtty`, Win32 terminal modules, Win32 guards, broad header cleanup, or unrelated terminal behavior.

This restores the POSIX split that was present before the later obsolete-terminal cleanup while preserving the intended removal of unsupported Win32/`sgtty` code.

## Test plan

### Red

Use exact upstream PR 292 head `3a8afbff0996b4d7b6d84041b4811377b69b8948` on `ubuntu-latest`:

- wx job passes;
- no-wx terminal objects job fails in `term.c`;
- failure occurs before `make regenerate-help-index`, UnitTests, grading, or artifact creation.

The mismatch remains setup-valid red evidence: configure detects `termios.h` and does not detect `termio.h`.

After PR 3.5 and the PR 4 restack, the same `terminal_objects` job hunk must become green before PR 4 merge readiness is claimed.

### Green

After the source fix:

1. Use a fresh isolated upstream worktree and clean configuration.
2. Run `autoreconf --install`.
3. Run `./configure --enable-objects --enable-gitid --disable-wx --disable-docs`.
4. Assert `HAVE_TERMIOS_H` is set.
5. Assert `HAVE_TERMIO_H` is absent on the Ubuntu target.
6. Assert `OBJECTS` is enabled and `HAVE_WX` is absent.
7. Run `make`.
8. Run `make regenerate-help-index`.
9. Run `tests/UnitTests.lg` in `--disable-wx` mode and preserve the individual report.
10. Run the approved Python grader and require 94/94 `Ok` unless the setup-valid suite result is intentionally refreshed.
11. Retain the terminal result artifact.
12. Rebuild wx and require the existing job remains green.

### Regression boundary

- No `sgtty` or Win32 terminal restoration.
- No grading-contract change.
- No suite expansion.
- No PTY, ASAN, no-objects, PWA, or Web behavior in this PR.
- Legacy `termio.h` fallback may be compile-checked locally or through a separately available old-Unix environment, but must not replace Linux/Ubuntu POSIX verification.

### Negative test

If no PTY fixture is available, do not claim charmode behavior is covered. PR 3.5 is compile/API regression coverage only; charmode behavior remains Phase 1 PR 6 scope.

## Documentation reconciliation

Documentation reconciliation is a separate first stage. It must occur after plan approval and before PR 3.5 source implementation.

Static reconciliation now has 534 estimated points across 81 tasks: parser/prompt work remains with PR 4.8, merged [PR 301](https://github.com/jrincayc/ucblogo-code/pull/301) supplies Phase 1 PR 3.5, and closed [PR 293](https://github.com/jrincayc/ucblogo-code/pull/293) is superseded duplicate work. Phase 1 has 9 tasks/71 points, Phase 2 is complete through PR 290, and the live total is 87 completed points with 447 remaining after PR 301 and PR 290 are counted.

Static updates:

- `docs/plans/wasm-upstream-phase-1.md`
- `docs/plans/wasm-upstream-integration-pr-tracker.md`
- `docs/plans/wasm-upstream-integration.md`
- `docs/plans/wasm-upstream-integration-summary.md`
- `docs/plans/wasm-upstream-integration-progress-plan.md`
- `docs/plans/wasm-upstream-integration-progress.md`
- `.github/skills/ucb-logo-build-deploy/references/upstream-roadmap.md`
- every additional file found by a repository-wide Phase 1 stack grep

Minimum reconciliation edits:

1. Add Phase 1 PR 3.5 after Phase 1 PR 3 and before Phase 1 PR 4 in every ordered Phase 1 sequence.
2. Use the title `Phase 1 PR 3.5: Restore POSIX termios support for native terminal builds`.
3. Assign an estimate of 3 points.
4. Record PR 292 restacked on PR 291 at `1bdeb3013d0b514fb9ab9ce50ab6408b4dd9bc9a` with no termios commit or PR 293 prerequisite.
5. Recalculate the static baseline to 534 estimated points across 81 PR/audit tasks after parser work moved to PR 4.8 and merged PR 301 superseded the former Phase 3 terminal PR; closed PR 293 is excluded.
6. Recalculate Phase 1 to 9 tasks and 71 points.
7. With the existing PR 290 and PR 301 merge evidence and the Phase 3 as-built reconciliation, show 87 complete points and 447 remaining points.
8. Add PR 3.5 to the defect/execution boundary as a narrow corrective source exception.
9. Do not renumber existing PR codes.

Live evidence may be added only after exact PR 3.5 and restacked PR 4 heads exist.

## Implementation packets

### Wave 0 - static documentation reconciliation

- **P1P35-DOC-1 - reconcile Phase 1 documents**
  - **Owner:** documentation worker.
  - **Depends on:** plan approval and exact no-renumbering scope.
  - **Inputs:** Phase 1 plan, integration plan, summary, tracker, progress plans, and build/deploy roadmap.
  - **Outputs:** PR 3.5 inserted after PR 3 and before PR 4; 534/81 totals; Phase 1 71/9 totals; 84/450 state; no existing upstream PR code renumbered.
  - **Readiness:** host worktree state is clean for planning and allowed documentation files are fixed.
  - **Acceptance:** repository-wide grep and Markdown checks pass; independent QA verifies every ordered Phase 1 sequence and estimate table.
  - **Critical path:** source implementation cannot start until this task passes review.

- **P1P35-DOC-2 - independent documentation QA**
  - **Owner:** independent QA.
  - **Depends on:** P1P35-DOC-1.
  - **Inputs:** staged documentation diff and repository-wide grep output.
  - **Outputs:** PASS/FAIL evidence bound to the host HEAD.
  - **Readiness:** no implementation work has started and all task-owned files are staged or otherwise identified.
  - **Isolated state:** read-only review of host files and exact host HEAD.
  - **Serial rationale:** documentation QA must complete before source implementation starts.
  - **Critical path:** yes.
  - **Acceptance:** stale 541/82/68/8/457, 544/83, and 539/82 topologies are gone; only the live 534/81 topology is retained, and no live PR SHA is presented as merged unless merge evidence exists.

### Wave 1 - source red/green fix

- **P1P35-SRC-1 - preserve setup-valid red evidence**
  - **Owner:** QA/build worker.
  - **Depends on:** P1P35-DOC-2 and implementation authorization.
  - **Inputs:** exact PR 292 head and approved upstream predecessor.
  - **Outputs:** fresh isolated Ubuntu no-wx build log showing `termios.h` detected, `termio.h` absent, and the `term.c` compile failure.
  - **Readiness:** clean detached source worktree and approved predecessor.
  - **Isolated state:** dedicated source worktree; no shared build cache or stale generated Makefile.
  - **Serial rationale:** red evidence must be captured before a correction patch is applied.
  - **Critical path:** yes.
  - **Acceptance:** wx evidence remains green; terminal red evidence occurs before UnitTests.

- **P1P35-SRC-2 - implement narrow termios split**
  - **Owner:** C implementation worker.
  - **Depends on:** P1P35-SRC-1.
  - **Inputs:** approved predecessor and exact red evidence.
  - **Outputs:** one coherent `term.c` proposal using `struct termios`/`tcgetattr`/`tcsetattr` under `HAVE_TERMIOS_H`, with legacy `termio.h`/`TCGETA`/`TCSETA` only as fallback.
  - **Readiness:** proposal routed through the reviewer edit gateway.
  - **Isolated state:** one task-owned source worktree or reviewer-edit gateway; no unrelated source edits.
  - **Serial rationale:** production edit follows recorded red evidence and precedes green validation.
  - **Critical path:** yes.
  - **Acceptance:** raw/staged diff is limited to `term.c` terminal state/API hunks; no Win32/`sgtty` code is restored.

- **P1P35-SRC-3 - fresh no-wx green build**
  - **Owner:** build worker.
  - **Depends on:** P1P35-SRC-2.
  - **Inputs:** applied `term.c` patch and clean isolated build tree.
  - **Outputs:** fresh configure/build log, green no-wx objects UnitTests, individual Python grader report, and wx green result.
  - **Readiness:** exact applied revision and clean configure/build state.
  - **Isolated state:** separate build tree or clean build output with old configuration cleaned.
  - **Serial rationale:** green verification follows the proposed `term.c` revision and precedes branch publication.
  - **Acceptance:** Ubuntu no-wx build sees `termios.h` and not `termio.h`, selects the POSIX branch, and UnitTests/grading complete.
  - **Critical path:** PR 3.5 cannot be reviewed or published until this task passes.

### Wave 2 - branch, review, and upstream PR

- **P1P35-GIT-1 - branch and commit**
  - **Owner:** integration/review owner.
  - **Depends on:** P1P35-SRC-3 and exact commit-review approval.
  - **Inputs:** reviewed `term.c` patch and approved predecessor.
  - **Outputs:** exact branch `p1-pr3-5-posix-termios`, committed revision, and staged-diff evidence.
  - **Readiness:** review PASS, source scope PASS, and commit authority granted.
  - **Isolated state:** task-owned branch/worktree; no shared history rewrite.
  - **Serial rationale:** commit identity must exist before push or upstream PR creation.
  - **Critical path:** yes.
  - **Acceptance:** branch/HEAD/base/revision identity card; no unrelated files.

- **P1P35-PR-1 - upstream draft PR**
  - **Owner:** PR owner.
  - **Depends on:** P1P35-GIT-1 and push/PR authority.
  - **Inputs:** exact head, base, title, maintainer brief, red/green evidence, and NCR 39.
  - **Outputs:** draft upstream PR titled `Phase 1 PR 3.5: Restore POSIX termios support for native terminal builds`.
  - **Readiness:** exact commit is pushed only after explicit push/PR authority.
  - **Isolated state:** no local PR mutation; upstream operation occurs only against the named branch.
  - **Serial rationale:** the upstream PR requires the committed head and evidence package.
  - **Critical path:** yes.
  - **Acceptance:** draft is linked bidirectionally to NCR 39 and PR 292; PR 292 remains red; no merge-ready claim is made.

### Wave 3 - PR 4 restack and live evidence

- **P1P35-P4-1 - restack PR 4**
  - **Owner:** integration/rebase owner.
  - **Depends on:** P1P35-PR-1 and separate restack authority.
  - **Inputs:** reviewed PR 3.5 head and PR 4 terminal CI branch.
  - **Outputs:** restacked PR 4 branch/draft, exact head, and patch comparison.
  - **Readiness:** PR 3.5 draft/commit identity and restack authority are exact.
  - **Isolated state:** task-owned restack worktree and named PR 4 branch; no shared history rewrite.
  - **Serial rationale:** PR 4 cannot be safely rebased until PR 3.5 exists and is reviewed.
  - **Acceptance:** the PR 4 `terminal_objects` hunk is content-identical to the approved PR 4 patch and CI turns green after restacking.
  - **Critical path:** PR 4 cannot become merge-ready without this task.

- **P1P35-EVID-1 - live evidence and links**
  - **Owner:** documentation/release evidence owner.
  - **Depends on:** P1P35-P4-1.
  - **Inputs:** exact PR/commit/CI identities.
  - **Outputs:** updated plan/tracker evidence and bidirectional links among NCR 39, PR 3.5, PR 4, PR 292, PR 213, and PR 290.
  - **Readiness:** exact live revisions and CI URLs exist.
  - **Isolated state:** documentation-only edits or issue/PR metadata updates under separate authority.
  - **Serial rationale:** live evidence follows exact PR/commit identities and precedes final QA.
  - **Critical path:** yes for final evidence review.
  - **Acceptance:** no stale or invented live SHA/URL/merge state remains.

### Wave 4 - independent final QA

- **P1P35-QA-1 - final source and PR QA**
  - **Owner:** independent Development QA.
  - **Depends on:** P1P35-P4-1.
  - **Inputs:** PR 3.5 revision, restacked PR 4 revision, CI runs, raw diff, and evidence packet.
  - **Outputs:** exact evidence identity card, PASS/FAIL/BLOCKED verdict, residual risk, and NCR disposition recommendation.
  - **Readiness:** source and live PR identities are stable.
  - **Isolated state:** read-only QA of exact revisions and CI evidence.
  - **Serial rationale:** final QA follows all implementation/restack evidence and gates human/NCR closure.
  - **Critical path:** yes.
  - **Acceptance:** exact revisions match plans/PR metadata, `term.c` source scope passes, no Win32/`sgtty` restoration occurs, and PR 4 CI is green.
  - **Critical path:** human approval/NCR closure cannot proceed before this verdict.

## Stages and approval gates

1. **Plan approval**
   - Human approves this plan and exact Phase 1 PR 3.5 scope.
2. **Static documentation reconciliation**
   - Human approves repository-wide Phase 1 stack, estimate, roadmap, approval-gate, and tracker edits before implementation.
3. **Implementation authorization**
   - Human approves branch creation and tracked source edits.
4. **Review and commit authorization**
   - Human approves the exact commit range and PR 3.5 draft branch.
5. **Push/PR authority**
   - Human approves the exact remote, branch, commit range, and upstream draft PR.
6. **PR 4 restack authority**
   - Human approves the PR 4 rebase, push/update, and draft metadata update.
7. **NCR closure**
   - Independent QA and human approval are required; passing CI alone does not close NCR 39.

## Risks and mitigations

- **Another cleanup PR may remove required POSIX branches:** PR 213 introduced this escaped defect; require a no-wx build on a runner with `termios.h` but no `termio.h`.
- **A fix may reintroduce Win32/`sgtty` code:** limit the diff to `term.c` macro branches and review against PR 213.
- **Wrong predecessor or stale evidence:** refresh PR 3/PR 4 heads and preserve exact SHAs.
- **Broad terminal rewrite:** keep the fix to terminal type/API selection and defer charmode behavior and PTY work to PR 6.
- **Local build success masks runner failure:** require Ubuntu CI evidence.
- **PR 4 patch drift:** compare extracted terminal job and require a content-identical hunk.
- **Orphaned upstream evidence:** add bidirectional links among NCR 39, PR 3.5, and PR 4.

## Process lessons

- No-wx terminal builds must be independently compiled in CI.
- Final PR scope must use full Phase 1 PR codes, not GitHub PR numbers.
- Rebases/squashes must be checked for loss of POSIX fallback branches or restoration of obsolete terminal code.

These updates belong in host planning before implementation, not as unrelated hunks in the PR 3.5 source PR.

<!-- Co-authored by GitHub Copilot. Scope: Phase 1 PR 3.5 and Phase 3 as-built total reconciliation. Model and reasoning-effort setting unavailable. Elapsed: 9 minutes, measured from 2026-12-10T03:13Z through 2026-12-10T03:22Z. Energy (kWh) and CO2: unavailable. -->
