# WASM Upstream Integration Progress

This is an umbrella issue to track progress on the Web Edition upstream merge.

> **Status:** Phase 0 complete. Phases 1-8 are proposed and implementation/PR work remains blocked on maintainer approval.
>
> **As of:** 2026-12-03

| Field | Value |
| --- | --- |
| Integration target | [`jrincayc/ucblogo-code:master`](https://github.com/jrincayc/ucblogo-code) |
| Frozen source snapshot | `7bb80bbda33063ef69383e5d5e4bff5957c72b7f` |
| Master baseline | `9759803a0c0af198a1937c04014b0ee2339ffab5` |
| Merge base | `f0ca245e5215f39de7e24252fd2b1946c321c772` |
| Overall progress | 79 of 1010 estimated points complete |
| Remaining | 931 estimated points |
| Authorization boundary | No branch operation, implementation, rebase, commit, PR, push, release, or deployment is authorized by this tracker |

## References

- https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-integration-summary.md
- https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-integration.md
- https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-phase-0.md
- https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-phase-0-report.md
- https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-semantic-sets.md
- https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-phase-1.md


## Legend

- `[x]` Complete with repository evidence.
- `[ ]` Proposed or planned; not started.
- **Blocked** means a maintainer approval or prerequisite decision is unresolved.
- **Deferred** means the work is intentionally outside the current phase or awaiting a later decision.

Estimate each top-level checklist item with the Fibonacci scale `1, 2, 3, 5, 8, 13, 21`. The estimates represent relative scope and uncertainty rather than calendar time or staff count. Phase 0 points are retrospective estimates for the audit work already completed.

## Source of Truth

- [WASM upstream integration plan](https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-integration.md)
- [Phase 0 audit report](https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-phase-0-report.md)
- [Phase 1 test/CI/CD plan](https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-phase-1.md)
- [Integration executive summary](https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-integration-summary.md)
- [Frozen snapshot semantic-set ledger](https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-semantic-sets.md)
- [Upstream roadmap skill reference](https://github.com/n1ywb-1/ucblogo-copilot/blob/main/.github/skills/ucb-logo-build-deploy/references/upstream-roadmap.md)

## Phase Summary

| Phase | Status | Tasks | Estimated points | Remaining after phase | Approval prerequisite |
| --- | --- | ---: | ---: | ---: | --- |
| 0 - Audit | Complete | 11 | 79 | 931 | None; the audit is complete |
| 1 - Test/CI/CD | Blocked | 11 | 81 | 850 | PR #283 disposition and test/CI scope |
| 2 - Legacy bug fixes | Blocked | 12 | 101 | 749 | Exact makehelp scope and setup-valid bug evidence |
| 3 - General legacy improvements | Blocked | 11 | 97 | 652 | Backward-compatibility and scope approval |
| 4 - Shared C/build compatibility | Blocked | 11 | 126 | 526 | Master overlap and build foundation approval |
| 5 - WebAssembly skeleton | Blocked | 13 | 138 | 388 | Shared/runtime prerequisites and Web scope |
| 6 - Browser experience | Blocked | 14 | 147 | 241 | Runtime/UI prerequisite and feature scope |
| 7 - Tooling/PWA/deployment | Blocked | 16 | 144 | 97 | Toolchain, PWA, deployment, and release policy |
| 8 - Docs/cleanup | Blocked | 12 | 97 | 0 | Final scope and convergence approval |
| **Total** | 79 complete, 931 remaining | **111** | **1010** | 0 |  |

## Detailed Checklist

### Phase 0 - Audit the frozen snapshot

- [x] Complete the Phase 0 objective: lock upstream master and the frozen snapshot as static integration sources. — **3 pts**
- [x] Lock upstream master at `9759803a0c0af198a1937c04014b0ee2339ffab5` and record merge-base `f0ca245e5215f39de7e24252fd2b1946c321c772`. — **3 pts**
- [x] Lock frozen snapshot `7bb80bbda33063ef69383e5d5e4bff5957c72b7f` and record the immutable 512-commit inventory. — **3 pts**
- [x] Inventory the 260 snapshot paths, 439 hunk headers, and direct master/snapshot differences. — **8 pts**
- [x] Classify every snapshot path, hunk, and commit into a primary semantic set. — **13 pts**
- [x] Record the native build, C/ABI, C/JS bridge, browser runtime, persistence, test, and CI/CD dependency chains. — **8 pts**
- [x] Capture setup-valid master/snapshot baseline evidence for native, unit, PTY, wx, WASM, browser, Node, and source tests. — **13 pts**
- [x] Record P0 makehelp, no-objects suite, wx visual-baseline, and host-topology findings. — **5 pts**
- [x] Build the static convergence ledger for master overlap, test/CI, bugs, improvements, shared/Web work, deferred work, and exclusions. — **13 pts**
- [x] Document approval gates for PR disposition, test surfaces, baselines, build policy, PWA/deployment, and GitHub operations. — **5 pts**
- [x] Publish the roadmap, Phase 0 report, Phase 1 plan, summary, and semantic-set ledger. — **5 pts**

### Phase 1 - Test, toolchain, CI/CD, and smoke coverage

- [ ] Dispose of PR #283 and PR #268 as superseded, retired, reopened, or explicitly deferred. — **5 pts**
- [ ] Add normal and ASAN CI builds for approved wx and Unix terminal targets. — **8 pts**
- [ ] Grade UnitTests results individually for wx and Unix terminal targets. — **5 pts**
- [ ] Create setup-valid no-objects and objects suite invocation paths for master. — **5 pts**
- [ ] Approve and backport the exact Unix PTY smoke scope. — **8 pts**
- [ ] Approve and backport the exact wx smoke scope. — **8 pts**
- [ ] Establish CI-owned wx turtle-graphics baselines and visual-diff policy. — **8 pts**
- [ ] Backport the approved expanded Logo unit suite after hardening gates exist. — **13 pts**
- [ ] Add individual missing, empty, timed-out, failed, skipped, and passed report handling. — **8 pts**
- [ ] Add only the minimum build, toolchain, runner, and workflow plumbing needed to compile and grade tests. — **8 pts**
- [ ] Complete Phase 1 scope-integrity QA and test documentation without C behavior or Web implementation. — **5 pts**

### Phase 2 - Legacy bug fixes

- [ ] Complete the makehelp fix objective and obtain approval for the exact narrow upstream PR scope. — **3 pts**
- [ ] Demonstrate setup-valid makehelp red evidence on master with a standalone ASAN reproducer. — **5 pts**
- [ ] Backport the makehelp fix and demonstrate green evidence against the same setup. — **5 pts**
- [ ] Add or update the smallest makehelp regression test. — **5 pts**
- [ ] Run the relevant native terminal, objects/no-objects, and ASAN/memory matrix for makehelp. — **8 pts**
- [ ] Reject unrelated cleanup or general modernization in the makehelp PR. — **2 pts**
- [ ] Inventory additional demonstrated legacy wrong behavior and rank it behind severe narrow candidates. — **8 pts**
- [ ] Require setup-valid failing evidence for every additional legacy bug candidate. — **13 pts**
- [ ] Reimplement or backport the smallest focused fix for each approved bug. — **21 pts**
- [ ] Add a focused regression test for every approved bug fix. — **13 pts**
- [ ] Run wx, Unix terminal, objects/no-objects, and relevant memory gates for each bug-fix PR. — **13 pts**
- [ ] Complete scope-integrity QA before submitting or merging each bug-fix PR. — **5 pts**

### Phase 3 - General legacy improvements

- [ ] Complete the general-improvement objective and reject candidates that claim to repair demonstrated wrong behavior. — **3 pts**
- [ ] Classify and document every candidate as general improvement, bug fix, or shared prerequisite. — **5 pts**
- [ ] Establish backward-compatibility evidence for native APIs and behavior. — **8 pts**
- [ ] Backport platform and build-boundary cleanup that is behavior-preserving or explicitly justified. — **13 pts**
- [ ] Backport compatible parser and input-contract improvements. — **8 pts**
- [ ] Backport compatible file, I/O, printing, and terminal-neutral improvements. — **8 pts**
- [ ] Backport compatible GC/lifetime and NODE-layout improvements. — **13 pts**
- [ ] Backport compatible evaluator/control-flow improvements. — **13 pts**
- [ ] Backport compatible graphics and warning/overflow improvements. — **8 pts**
- [ ] Keep every general improvement in a separate PR or disclosed technical dependency, away from bug-fix scope. — **5 pts**
- [ ] Run focused plus legacy native regression suites for every general-improvement PR. — **13 pts**

### Phase 4 - Shared C, build, and native/Web compatibility

- [ ] Complete the shared-compatibility objective on an approved master-based integration line. — **3 pts**
- [ ] Reconcile master/native overlap from CD, README, Windows installer/build files, `LogoFrame.h`, and `wxTerminal.cpp`. — **13 pts**
- [ ] Land the serial build foundation in `configure.ac`, `Makefile.am`, and target selection. — **13 pts**
- [ ] Add platform target guards and native/Web boundary contracts. — **8 pts**
- [ ] Backport GC/lifetime, NODE layout, and object memory compatibility after approved ASAN/GC boundaries. — **21 pts**
- [ ] Backport evaluator/control-flow and shared startup compatibility. — **13 pts**
- [ ] Backport parser, file I/O, and printing contracts. — **13 pts**
- [ ] Backport shared graphics and terminal-neutral operations. — **13 pts**
- [ ] Land the minimum Emscripten foundation needed to compile the later WASM skeleton. — **13 pts**
- [ ] Verify clean native object/no-object and wx/terminal builds for the shared C stack. — **8 pts**
- [ ] Complete shared-C scope-integrity QA and upstream baseline exception reporting. — **8 pts**

### Phase 5 - Minimal WebAssembly skeleton

- [ ] Complete the browser and Node skeleton objective after shared C and build prerequisites land. — **5 pts**
- [ ] Create an independently buildable browser target. — **13 pts**
- [ ] Create an independently buildable Node target. — **8 pts**
- [ ] Verify clean source and build identity for the selected Emscripten profile. — **5 pts**
- [ ] Backport WASM startup and shutdown lifecycle behavior. — **13 pts**
- [ ] Backport Asyncify/yield and event-queue behavior. — **13 pts**
- [ ] Backport the initial C/JS primitive and global-export bridge. — **13 pts**
- [ ] Backport terminal input/output and HTML terminal integration. — **13 pts**
- [ ] Backport SVG turtle rendering and the minimum graphics contract. — **13 pts**
- [ ] Backport virtual-filesystem and IDBFS lifecycle behavior. — **13 pts**
- [ ] Backport upload, download, save/load, and storage-status paths. — **13 pts**
- [ ] Pass browser startup, Node suite, and relevant native smoke gates. — **8 pts**
- [ ] Approve the generated-artifact, HTML, Wasm, and rebuild policy before submission. — **8 pts**

### Phase 6 - Browser experience

- [ ] Complete the browser-experience objective on the approved Web runtime foundation. — **3 pts**
- [ ] Backport terminal layout and HTML output behavior. — **13 pts**
- [ ] Backport keyboard, touch, and mobile terminal input behavior. — **13 pts**
- [ ] Backport the Web editor and workspace integration. — **13 pts**
- [ ] Backport autocomplete and help surfaces. — **13 pts**
- [ ] Backport themes and BEL cue behavior. — **8 pts**
- [ ] Backport settings persistence and settings UI. — **8 pts**
- [ ] Backport keyboard, contrast, screen-reader, and accessibility behavior. — **13 pts**
- [ ] Backport graphics controls and split-screen behavior. — **8 pts**
- [ ] Backport SVG palette, pen, labels, fill, and mouse primitives. — **13 pts**
- [ ] Backport Logo demos and visual examples. — **8 pts**
- [ ] Backport approved Web-specific primitives in feature-sized PRs. — **13 pts**
- [ ] Add or update browser acceptance fixtures for each approved feature. — **8 pts**
- [ ] Run desktop/mobile Chrome and approved Firefox or Safari gates. — **13 pts**

### Phase 7 - Tooling, CI/CD, packaging, and deployment

- [ ] Complete the packaging and deployment objective with explicit approval for every publish step. — **5 pts**
- [ ] Backport npm scripts and package metadata required by the approved build. — **8 pts**
- [ ] Pin and document the approved Emscripten/Node toolchain policy. — **8 pts**
- [ ] Backport native CI build and test support. — **13 pts**
- [ ] Backport browser CI build and TestCafe support. — **13 pts**
- [ ] Backport Node CI build and Logo-suite support. — **8 pts**
- [ ] Preserve individual-result grading and retain logs/artifacts on failure. — **8 pts**
- [ ] Backport the approved PWA manifest. — **8 pts**
- [ ] Backport service-worker lifecycle behavior. — **13 pts**
- [ ] Backport Workbox build and cache configuration. — **8 pts**
- [ ] Establish source identity and rebuild/generation for HTML, Wasm, and worker outputs. — **8 pts**
- [ ] Backport staging or preview workflows without publishing to production. — **5 pts**
- [ ] Obtain deploy approval for the exact workflow and target. — **13 pts**
- [ ] Define release-tag, deployment, and changelog policy. — **5 pts**
- [ ] Verify live HTML, Wasm, worker, assets, startup, and browser behavior. — **13 pts**
- [ ] Document rollback and operational recovery procedures. — **8 pts**

### Phase 8 - Documentation, organization, and cleanup

- [ ] Complete final documentation and convergence cleanup. — **5 pts**
- [ ] Update the upstream manual and Web Edition documentation. — **13 pts**
- [ ] Update examples and demos for upstream-supported behavior. — **8 pts**
- [ ] Record platform support and target limitations. — **8 pts**
- [ ] Update build, test, and CI instructions. — **13 pts**
- [ ] Organize repository paths and replace stale host-wrapper assumptions. — **8 pts**
- [ ] Backport or document approved repository move-only paths. — **5 pts**
- [ ] Remove or retire obsolete plans and emscript-based setup work. — **5 pts**
- [ ] Separate cleanup-only commits from behavior and keep them independently reviewable. — **8 pts**
- [ ] Refresh the static convergence ledger for landed, deferred, and excluded capabilities. — **8 pts**
- [ ] Perform final scope-integrity QA against raw diffs and commit history. — **13 pts**
- [ ] Confirm native and Web completion gates, remaining risks, and maintainer sign-off. — **3 pts**

## Gantt Chart

The estimate is sequential: one week per phase and no overlap. Phase 0 is an audit milestone. Later phases begin only after maintainer approval and a confirmed start date.

```mermaid
gantt
  title WASM Upstream Integration - Sequential One-Week Phases
  dateFormat YYYY-MM-DD
  axisFormat %b %d

  section Completed
  Phase 0 - Audit (79 pts) :done, p0, 2026-11-30, 7d

  section Proposed
  Phase 1 - Test/CI/CD (81 pts) :p1, 2026-12-07, 7d
  Phase 2 - Legacy bug fixes (101 pts) :p2, 2026-12-14, 7d
  Phase 3 - General improvements (97 pts) :p3, 2026-12-21, 7d
  Phase 4 - Shared C/build compatibility (126 pts) :p4, 2026-12-28, 7d
  Phase 5 - WASM skeleton (138 pts) :p5, 2027-01-04, 7d
  Phase 6 - Browser experience (147 pts) :p6, 2027-01-11, 7d
  Phase 7 - Tooling/PWA/deployment (144 pts) :p7, 2027-01-18, 7d
  Phase 8 - Docs/cleanup (97 pts) :p8, 2027-01-25, 7d
```

## Burndown Chart

The baseline is 1010 estimated points. Phase 0 has already reduced that to 931 remaining points. Each later value is measured at the end of the named phase.

```mermaid
xychart-beta
  title "WASM upstream integration burndown"
  x-axis ["Baseline", "P0", "P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
  y-axis "Points remaining" 0 --> 1010
  line [1010, 931, 850, 749, 652, 526, 388, 241, 97, 0]
```

| Milestone | Points remaining | Points completed at milestone |
| --- | ---: | ---: |
| Baseline | 1010 | 0 |
| End of Phase 0 | 931 | 79 |
| End of Phase 1 | 850 | 160 |
| End of Phase 2 | 749 | 261 |
| End of Phase 3 | 652 | 358 |
| End of Phase 4 | 526 | 484 |
| End of Phase 5 | 388 | 622 |
| End of Phase 6 | 241 | 769 |
| End of Phase 7 | 97 | 913 |
| End of Phase 8 | 0 | 1010 |

## Approval Gates

Do not advance past a gate until the maintainer records explicit approval.

1. Dispose of PR #283 and PR #268.
2. Approve the exact makehelp PR scope and evidence package.
3. Approve normal and ASAN CI for Unix terminal and wx targets.
4. Approve exact PTY and wx smoke paths and baselines.
5. Approve the CI matrix, build/toolchain expansion, and individual-result policy.
6. Approve repository move and generated-artifact policy.
7. Approve later shared C, WASM, browser, PWA, service-worker, deployment, and release scope.
8. Approve every push, PR, rebase, force-push, and integration-branch history operation separately.

## Stop Conditions

Stop and report an andon for:

- implementation or PR work without explicit authorization;
- stale, ambiguous, or unverifiable refs and test artifacts;
- setup failures that cannot be distinguished from behavioral failures;
- approval-gated paths or baselines without approval;
- bug-fix, test, or build PR scope containing an unrelated substantive semantic set;
- stale build, generated, browser, service-worker, or runtime state;
- unexplained raw-diff hunks or commits in the stated scope.

## Progress Update Rules

- Add repository evidence before checking a future task.
- Link to the exact PR, commit, command, report, or baseline that completed a task.
- Do not mark a PR as merged or a push as complete unless fresh evidence confirms it.
- Recalculate task totals and remaining points whenever checklist items are added, removed, split, or completed.
- Preserve the no-overlap schedule unless phases are explicitly replanned.
- Keep the frozen snapshot immutable and do not create ongoing reconciliation commits on `wasm`.

<!-- Co-authored by GitHub Copilot. Scope: WASM upstream integration progress tracker. Model and reasoning-effort setting unavailable. -->
