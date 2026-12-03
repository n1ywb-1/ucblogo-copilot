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
| Overall progress | 11 of 111 task points complete |
| Remaining | 100 task points |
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

Until difficulty is assigned, each top-level checklist item counts as exactly one task point. Nested text or notes do not add points.

## Source of Truth

- [WASM upstream integration plan](https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-integration.md)
- [Phase 0 audit report](https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-phase-0-report.md)
- [Phase 1 test/CI/CD plan](https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-phase-1.md)
- [Integration executive summary](https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-integration-summary.md)
- [Frozen snapshot semantic-set ledger](https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-semantic-sets.md)
- [Upstream roadmap skill reference](https://github.com/n1ywb-1/ucblogo-copilot/blob/main/.github/skills/ucb-logo-build-deploy/references/upstream-roadmap.md)

## Phase Summary

| Phase | Status | Task points | Remaining after phase | Approval prerequisite |
| --- | --- | ---: | ---: | --- |
| 0 - Audit | Complete | 11 | 100 | None; the audit is complete |
| 1 - Test/CI/CD | Blocked | 11 | 89 | PR #283 disposition and test/CI scope |
| 2 - Legacy bug fixes | Blocked | 12 | 77 | Exact makehelp scope and setup-valid bug evidence |
| 3 - General legacy improvements | Blocked | 11 | 66 | Backward-compatibility and scope approval |
| 4 - Shared C/build compatibility | Blocked | 11 | 55 | Master overlap and build foundation approval |
| 5 - WebAssembly skeleton | Blocked | 13 | 42 | Shared/runtime prerequisites and Web scope |
| 6 - Browser experience | Blocked | 14 | 28 | Runtime/UI prerequisite and feature scope |
| 7 - Tooling/PWA/deployment | Blocked | 16 | 12 | Toolchain, PWA, deployment, and release policy |
| 8 - Docs/cleanup | Blocked | 12 | 0 | Final scope and convergence approval |
| **Total** | 11 complete, 100 remaining | **111** | 0 |  |

## Detailed Checklist

### Phase 0 - Audit the frozen snapshot

- [x] Complete the Phase 0 objective: lock upstream master and the frozen snapshot as static integration sources.
- [x] Lock upstream master at `9759803a0c0af198a1937c04014b0ee2339ffab5` and record merge-base `f0ca245e5215f39de7e24252fd2b1946c321c772`.
- [x] Lock frozen snapshot `7bb80bbda33063ef69383e5d5e4bff5957c72b7f` and record the immutable 512-commit inventory.
- [x] Inventory the 260 snapshot paths, 439 hunk headers, and direct master/snapshot differences.
- [x] Classify every snapshot path, hunk, and commit into a primary semantic set.
- [x] Record the native build, C/ABI, C/JS bridge, browser runtime, persistence, test, and CI/CD dependency chains.
- [x] Capture setup-valid master/snapshot baseline evidence for native, unit, PTY, wx, WASM, browser, Node, and source tests.
- [x] Record P0 makehelp, no-objects suite, wx visual-baseline, and host-topology findings.
- [x] Build the static convergence ledger for master overlap, test/CI, bugs, improvements, shared/Web work, deferred work, and exclusions.
- [x] Document approval gates for PR disposition, test surfaces, baselines, build policy, PWA/deployment, and GitHub operations.
- [x] Publish the roadmap, Phase 0 report, Phase 1 plan, summary, and semantic-set ledger.

### Phase 1 - Test, toolchain, CI/CD, and smoke coverage

- [ ] Dispose of PR #283 and PR #268 as superseded, retired, reopened, or explicitly deferred.
- [ ] Add normal and ASAN CI builds for approved wx and Unix terminal targets.
- [ ] Grade UnitTests results individually for wx and Unix terminal targets.
- [ ] Create setup-valid no-objects and objects suite invocation paths for master.
- [ ] Approve and backport the exact Unix PTY smoke scope.
- [ ] Approve and backport the exact wx smoke scope.
- [ ] Establish CI-owned wx turtle-graphics baselines and visual-diff policy.
- [ ] Backport the approved expanded Logo unit suite after hardening gates exist.
- [ ] Add individual missing, empty, timed-out, failed, skipped, and passed report handling.
- [ ] Add only the minimum build, toolchain, runner, and workflow plumbing needed to compile and grade tests.
- [ ] Complete Phase 1 scope-integrity QA and test documentation without C behavior or Web implementation.

### Phase 2 - Legacy bug fixes

- [ ] Complete the makehelp fix objective and obtain approval for the exact narrow upstream PR scope.
- [ ] Demonstrate setup-valid makehelp red evidence on master with a standalone ASAN reproducer.
- [ ] Backport the makehelp fix and demonstrate green evidence against the same setup.
- [ ] Add or update the smallest makehelp regression test.
- [ ] Run the relevant native terminal, objects/no-objects, and ASAN/memory matrix for makehelp.
- [ ] Reject unrelated cleanup or general modernization in the makehelp PR.
- [ ] Inventory additional demonstrated legacy wrong behavior and rank it behind severe narrow candidates.
- [ ] Require setup-valid failing evidence for every additional legacy bug candidate.
- [ ] Reimplement or backport the smallest focused fix for each approved bug.
- [ ] Add a focused regression test for every approved bug fix.
- [ ] Run wx, Unix terminal, objects/no-objects, and relevant memory gates for each bug-fix PR.
- [ ] Complete scope-integrity QA before submitting or merging each bug-fix PR.

### Phase 3 - General legacy improvements

- [ ] Complete the general-improvement objective and reject candidates that claim to repair demonstrated wrong behavior.
- [ ] Classify and document every candidate as general improvement, bug fix, or shared prerequisite.
- [ ] Establish backward-compatibility evidence for native APIs and behavior.
- [ ] Backport platform and build-boundary cleanup that is behavior-preserving or explicitly justified.
- [ ] Backport compatible parser and input-contract improvements.
- [ ] Backport compatible file, I/O, printing, and terminal-neutral improvements.
- [ ] Backport compatible GC/lifetime and NODE-layout improvements.
- [ ] Backport compatible evaluator/control-flow improvements.
- [ ] Backport compatible graphics and warning/overflow improvements.
- [ ] Keep every general improvement in a separate PR or disclosed technical dependency, away from bug-fix scope.
- [ ] Run focused plus legacy native regression suites for every general-improvement PR.

### Phase 4 - Shared C, build, and native/Web compatibility

- [ ] Complete the shared-compatibility objective on an approved master-based integration line.
- [ ] Reconcile master/native overlap from CD, README, Windows installer/build files, `LogoFrame.h`, and `wxTerminal.cpp`.
- [ ] Land the serial build foundation in `configure.ac`, `Makefile.am`, and target selection.
- [ ] Add platform target guards and native/Web boundary contracts.
- [ ] Backport GC/lifetime, NODE layout, and object memory compatibility after approved ASAN/GC boundaries.
- [ ] Backport evaluator/control-flow and shared startup compatibility.
- [ ] Backport parser, file I/O, and printing contracts.
- [ ] Backport shared graphics and terminal-neutral operations.
- [ ] Land the minimum Emscripten foundation needed to compile the later WASM skeleton.
- [ ] Verify clean native object/no-object and wx/terminal builds for the shared C stack.
- [ ] Complete shared-C scope-integrity QA and upstream baseline exception reporting.

### Phase 5 - Minimal WebAssembly skeleton

- [ ] Complete the browser and Node skeleton objective after shared C and build prerequisites land.
- [ ] Create an independently buildable browser target.
- [ ] Create an independently buildable Node target.
- [ ] Verify clean source and build identity for the selected Emscripten profile.
- [ ] Backport WASM startup and shutdown lifecycle behavior.
- [ ] Backport Asyncify/yield and event-queue behavior.
- [ ] Backport the initial C/JS primitive and global-export bridge.
- [ ] Backport terminal input/output and HTML terminal integration.
- [ ] Backport SVG turtle rendering and the minimum graphics contract.
- [ ] Backport virtual-filesystem and IDBFS lifecycle behavior.
- [ ] Backport upload, download, save/load, and storage-status paths.
- [ ] Pass browser startup, Node suite, and relevant native smoke gates.
- [ ] Approve the generated-artifact, HTML, Wasm, and rebuild policy before submission.

### Phase 6 - Browser experience

- [ ] Complete the browser-experience objective on the approved Web runtime foundation.
- [ ] Backport terminal layout and HTML output behavior.
- [ ] Backport keyboard, touch, and mobile terminal input behavior.
- [ ] Backport the Web editor and workspace integration.
- [ ] Backport autocomplete and help surfaces.
- [ ] Backport themes and BEL cue behavior.
- [ ] Backport settings persistence and settings UI.
- [ ] Backport keyboard, contrast, screen-reader, and accessibility behavior.
- [ ] Backport graphics controls and split-screen behavior.
- [ ] Backport SVG palette, pen, labels, fill, and mouse primitives.
- [ ] Backport Logo demos and visual examples.
- [ ] Backport approved Web-specific primitives in feature-sized PRs.
- [ ] Add or update browser acceptance fixtures for each approved feature.
- [ ] Run desktop/mobile Chrome and approved Firefox or Safari gates.

### Phase 7 - Tooling, CI/CD, packaging, and deployment

- [ ] Complete the packaging and deployment objective with explicit approval for every publish step.
- [ ] Backport npm scripts and package metadata required by the approved build.
- [ ] Pin and document the approved Emscripten/Node toolchain policy.
- [ ] Backport native CI build and test support.
- [ ] Backport browser CI build and TestCafe support.
- [ ] Backport Node CI build and Logo-suite support.
- [ ] Preserve individual-result grading and retain logs/artifacts on failure.
- [ ] Backport the approved PWA manifest.
- [ ] Backport service-worker lifecycle behavior.
- [ ] Backport Workbox build and cache configuration.
- [ ] Establish source identity and rebuild/generation for HTML, Wasm, and worker outputs.
- [ ] Backport staging or preview workflows without publishing to production.
- [ ] Obtain deploy approval for the exact workflow and target.
- [ ] Define release-tag, deployment, and changelog policy.
- [ ] Verify live HTML, Wasm, worker, assets, startup, and browser behavior.
- [ ] Document rollback and operational recovery procedures.

### Phase 8 - Documentation, organization, and cleanup

- [ ] Complete final documentation and convergence cleanup.
- [ ] Update the upstream manual and Web Edition documentation.
- [ ] Update examples and demos for upstream-supported behavior.
- [ ] Record platform support and target limitations.
- [ ] Update build, test, and CI instructions.
- [ ] Organize repository paths and replace stale host-wrapper assumptions.
- [ ] Backport or document approved repository move-only paths.
- [ ] Remove or retire obsolete plans and emscript-based setup work.
- [ ] Separate cleanup-only commits from behavior and keep them independently reviewable.
- [ ] Refresh the static convergence ledger for landed, deferred, and excluded capabilities.
- [ ] Perform final scope-integrity QA against raw diffs and commit history.
- [ ] Confirm native and Web completion gates, remaining risks, and maintainer sign-off.

## Gantt Chart

The estimate is sequential: one week per phase and no overlap. Phase 0 is an audit milestone. Later phases begin only after maintainer approval and a confirmed start date.

```mermaid
gantt
  title WASM Upstream Integration - Sequential One-Week Phases
  dateFormat YYYY-MM-DD
  axisFormat %b %d

  section Completed
  Phase 0 - Audit :done, p0, 2026-11-30, 7d

  section Proposed
  Phase 1 - Test/CI/CD :p1, 2026-12-07, 7d
  Phase 2 - Legacy bug fixes :p2, 2026-12-14, 7d
  Phase 3 - General improvements :p3, 2026-12-21, 7d
  Phase 4 - Shared C/build compatibility :p4, 2026-12-28, 7d
  Phase 5 - WASM skeleton :p5, 2027-01-04, 7d
  Phase 6 - Browser experience :p6, 2027-01-11, 7d
  Phase 7 - Tooling/PWA/deployment :p7, 2027-01-18, 7d
  Phase 8 - Docs/cleanup :p8, 2027-01-25, 7d
```

## Burndown Chart

All 111 top-level checklist items begin at one point each. The baseline is 111; Phase 0 has already reduced that to 100. Each later value is measured at the end of the named phase.

```mermaid
xychart-beta
  title "WASM upstream integration burndown"
  x-axis ["Baseline", "P0", "P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
  y-axis "Points remaining" 0 --> 111
  line [111, 100, 89, 77, 66, 55, 42, 28, 12, 0]
```

| Milestone | Points remaining | Points completed at milestone |
| --- | ---: | ---: |
| Baseline | 111 | 0 |
| End of Phase 0 | 100 | 11 |
| End of Phase 1 | 89 | 22 |
| End of Phase 2 | 77 | 34 |
| End of Phase 3 | 66 | 45 |
| End of Phase 4 | 55 | 56 |
| End of Phase 5 | 42 | 69 |
| End of Phase 6 | 28 | 83 |
| End of Phase 7 | 12 | 99 |
| End of Phase 8 | 0 | 111 |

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
