# WASM Upstream Integration Progress

This is an umbrella issue to track progress on the Web Edition upstream merge.

> **Status:** Phase 0 and Phase 2 are complete. Phase 1 is awaiting the bottom-up upstream review and merge cycle; planned PR 1.5 follows PR 1 as the `.gitignore`-only repository-hygiene PR. Phases 3–8 remain approval-gated and are revised against the as-built review queue.
>
> **As of:** 2026-12-11 14:59 UTC
>
> **PR stack workflow:** Every upstream PR starts in draft. The maintainer reviews the stack, gives the final approval to the bottom PR, marks it ready, and asks for upstream review. Upstream merges that PR, then the remaining PRs are restacked and the cycle repeats. [PR 289](https://github.com/jrincayc/ucblogo-code/pull/289) is currently recorded as ready for upstream review and is the active bottom PR. This tracker does not authorize or perform PR state changes.

| Field | Value |
| --- | --- |
| Integration target | [`jrincayc/ucblogo-code:master`](https://github.com/jrincayc/ucblogo-code) |
| Frozen source snapshot | `7bb80bbda33063ef69383e5d5e4bff5957c72b7f` |
| Current master baseline | [`003cc461d29195cf6b529d4a68e34ee171c25830`](https://github.com/jrincayc/ucblogo-code/commit/003cc461d29195cf6b529d4a68e34ee171c25830) |
| Merge base | `f0ca245e5215f39de7e24252fd2b1946c321c772` |
| Overall progress | 100 of 548 estimated Fibonacci points complete |
| Remaining | 448 estimated Fibonacci points |
| Authorization boundary | No branch operation, implementation, rebase, commit, PR, push, release, or deployment is authorized by this tracker |

## References

- https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-integration-summary.md
- https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-integration.md
- https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-phase-0.md
- https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-phase-0-report.md
- https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-semantic-sets.md
- https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-phase-1.md
- https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-integration-pr-tracker.md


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
- [PR-based integration tracker](https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-integration-pr-tracker.md)
- [Integration executive summary](https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-integration-summary.md)
- [Frozen snapshot semantic-set ledger](https://github.com/n1ywb-1/ucblogo-copilot/blob/main/docs/plans/wasm-upstream-semantic-sets.md)
- [Upstream roadmap skill reference](https://github.com/n1ywb-1/ucblogo-copilot/blob/main/.github/skills/ucb-logo-build-deploy/references/upstream-roadmap.md)

## Phase Summary

| Phase | Status | Tasks | Estimated points | Remaining after phase | Approval prerequisite |
| --- | --- | ---: | ---: | ---: | --- |
| 0 - Audit | Complete | 11 | 79 | 469 | None; the audit is complete |
| 1 - Test/CI/CD | Awaiting upstream review | 11 | 85 | 384 | PR 1–9 and planned PR 1.5 require upstream review/merge; Python disposition remains open |
| 2 - Legacy bug fixes | Complete | 1 | 5 | 379 | PR 290 merged; no additional frozen-snapshot Phase 2 PR found |
| 3 - General legacy improvements | Blocked | 3 | 9 | 370 | Merged PR 301 supplies the former termios item; parser/prompt work remains with PR 4.8 |
| 4 - Shared C/build compatibility | Blocked | 12 | 83 | 287 | Master overlap and build foundation approval |
| 5 - WebAssembly skeleton | Blocked | 11 | 79 | 208 | Shared/runtime prerequisites and Web scope |
| 6 - Browser experience | Blocked | 13 | 86 | 122 | Runtime/UI prerequisite and feature scope |
| 7 - Tooling/PWA/deployment | Blocked | 12 | 78 | 44 | Toolchain, PWA, deployment, and release policy |
| 8 - Docs/cleanup | Blocked | 9 | 44 | 0 | Final scope and convergence approval |
| **Total** | 100 complete, 448 remaining | **83** | **548** | 0 |  |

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

- [ ] **PR 1 - wx smoke and CI-owned baselines**: add three-scene/five-stage Python/Pillow visual smoke and reviewable image artifacts. HTML-string/literal-markup remains deferred. — **13 pts**
- [ ] **PR 1.5 - Python cache/temp `.gitignore` hygiene**: add only standard Python bytecode, cache, test/coverage, local-environment, Jupyter, and PEP 582 ignore entries. — **1 pt**
- [ ] **PR 3 - Python native-result grader pilot**: replace weak native JavaScript/Node grading with Python 3. — **8 pts**
- [x] **PR 3.5 - POSIX termios portability fix**: complete in master; upstream [PR 293](https://github.com/jrincayc/ucblogo-code/pull/293) was closed after the `term.c` fix was cherry-picked/effectively merged, and [PR 301](https://github.com/jrincayc/ucblogo-code/pull/301) supplies the merge-commit record. — **3 pts**
- [ ] **PR 4 - terminal objects CI**: run and grade the complete objects-enabled unit suite. — **5 pts**
- [ ] **PR 5 - terminal no-objects CI**: establish setup-valid no-objects suite invocation. — **5 pts**
- [ ] **PR 6 - native PTY smoke CI**: add approved Python PTY coverage. — **8 pts**
- [ ] **PR 7 - ASAN terminal CI**: add objects/no-objects ASAN jobs. — **8 pts**
- [ ] **PR 8 - ASAN wx CI**: add wx ASAN unit/smoke jobs. — **8 pts**
- [ ] **PR 9 - expanded native suite tranche**: add setup-valid native unit cases only. — **13 pts**

### Phase 2 - Legacy bug fixes

- [x] **PR 2 - makehelp ASAN red/green fix**: merged as [upstream PR 290](https://github.com/jrincayc/ucblogo-code/pull/290). — **5 pts**
- **Phase 2 closure audit complete:** no additional frozen-snapshot PR remains. A newly discovered native defect requires explicit reopening and setup-valid red/green evidence.

### Phase 3 - General legacy improvements

- [ ] **PR 3.1** unused member-predicate state — **3 pts**
- [ ] **PR 3.2** native `srandom` ABI — **3 pts**
- [ ] **PR 3.3** silent native build rules — **3 pts**

Former parser/prompt work remains owned by PR 4.8. The former POSIX terminal
item is complete through merged [PR 301](https://github.com/jrincayc/ucblogo-code/pull/301)
and is removed from the remaining baseline.

### Phase 4 - Shared C, build, and native/Web compatibility

- [ ] **PR 4.1** master/native overlap — **5 pts**
- [ ] **PR 4.2** native-safe Autotools/source selection — **5 pts**
- [ ] **PR 4.3** shared target/backend guards — **5 pts**
- [ ] **PR 4.4** minimum Emscripten skeleton — **8 pts**
- [ ] **PR 4.5** NODE/HTML data contract — **8 pts**
- [ ] **PR 4.6** remaining GC/lifetime compatibility after the PR 212 predecessor — **13 pts**
- [ ] **PR 4.7** evaluator/control-flow guard — **8 pts**
- [ ] **PR 4.8** parser/input contract — **5 pts**
- [ ] **PR 4.9** file/line-key I/O — **5 pts**
- [ ] **PR 4.10** terminal-neutral printing — **5 pts**
- [ ] **PR 4.11** terminal/no-graphics backend — **8 pts**
- [ ] **PR 4.12** shared graphics contract — **8 pts**

### Phase 5 - Minimal WebAssembly skeleton

- [ ] **PR 5.1** browser/Node build profiles — **8 pts**
- [ ] **PR 5.2** browser startup/lifecycle — **5 pts**
- [ ] **PR 5.3** Node startup/loader — **5 pts**
- [ ] **PR 5.4** Asyncify yields/event queue — **8 pts**
- [ ] **PR 5.5** minimal C/JS bridge — **8 pts**
- [ ] **PR 5.6** browser terminal I/O — **8 pts**
- [ ] **PR 5.7** Node console I/O/EOF — **8 pts**
- [ ] **PR 5.8** basic SVG turtle foundation — **8 pts**
- [ ] **PR 5.9** browser virtual filesystem/IDBFS — **8 pts**
- [ ] **PR 5.10** Node smoke gate — **5 pts**
- [ ] **PR 5.11** browser startup/terminal/SVG/filesystem smoke gate — **8 pts**

### Phase 6 - Browser experience

- [ ] **PR 6.1** terminal layout/output — **8 pts**
- [ ] **PR 6.2** keyboard/history/touch input — **8 pts**
- [ ] **PR 6.3** editor workspace — **8 pts**
- [ ] **PR 6.4** autocomplete layout — **5 pts**
- [ ] **PR 6.5** help dialog/search — **8 pts**
- [ ] **PR 6.6** settings/themes/text/BEL — **5 pts**
- [ ] **PR 6.7** keyboard/external-reader baseline — **8 pts**
- [ ] **PR 6.8** graphics controls/split modes — **5 pts**
- [ ] **PR 6.9** drawing summary — **5 pts**
- [ ] **PR 6.10** palette/grayscale/pattern modes — **5 pts**
- [ ] **PR 6.11** Web runjs/animation primitives — **8 pts**
- [ ] **PR 6.12** Web text/style/sensor primitives — **5 pts**
- [ ] **PR 6.13** curated demos — **8 pts**

### Phase 7 - Tooling, CI/CD, packaging, and deployment

- [ ] **PR 7.1** npm/tooling dependencies — **5 pts**
- [ ] **PR 7.2** Emscripten SDK pin review; retain 4.0.5 unless an upgrade is separately justified — **8 pts**
- [ ] **PR 7.3** portable runner/grading — **8 pts**
- [ ] **PR 7.4** capability probes — **5 pts**
- [ ] **PR 7.5** required browser/Node CI — **8 pts**
- [ ] **PR 7.6** PWA portability — **5 pts**
- [ ] **PR 7.7** PWA identity/icons — **8 pts**
- [ ] **PR 7.8** staging/revision verification — **5 pts**
- [ ] **PR 7.9** manual staging workflow — **5 pts**
- [ ] **PR 7.10** release packaging/provenance — **5 pts**
- [ ] **PR 7.11** tag-triggered publication — **8 pts**
- [ ] **PR 7.12** live verification/iPad runbook — **8 pts**

### Phase 8 - Documentation, organization, and cleanup

- [ ] **PR 8.1** upstream manual — **5 pts**
- [ ] **PR 8.2** Web Edition documentation — **5 pts**
- [ ] **PR 8.3** approved examples/demos — **5 pts**
- [ ] **PR 8.4** help assets/generators — **5 pts**
- [ ] **PR 8.5** platform/build instructions — **5 pts**
- [ ] **PR 8.6** R-Logo move-only relocation — **3 pts**
- [ ] **PR 8.7** obsolete plan/emscript retirement — **3 pts**
- [ ] **PR 8.8** generated-artifact policy without host-only `.gitignore` exclusions — **5 pts**
- [ ] **PR 8.9** final convergence audit — **8 pts**

## Gantt Chart

The estimate is condensed: Phase 0 and the completed Phase 1/2 PR work are
shown in one completed stream, with no separate Phase 2 execution lane. Later
phases begin only after maintainer approval and a confirmed start date.

```mermaid
gantt
  title WASM Upstream Integration - PR-Estimated Sequential Phases
  dateFormat YYYY-MM-DD
  axisFormat %b %d

  section Completed
  Phase 0 - Audit (79 pts) :done, p0, 2026-11-30, 7d
  Phase 1/2 completed PRs (8 pts) :done, p1p2actual, 2026-12-07, 4d

  section Proposed
  Phase 1 - remaining work (69 pts) :p1, 2026-12-10, 7d
  Phase 3 - General improvements (9 pts) :p3, 2026-12-17, 7d
  Phase 4 - Shared C/build compatibility (83 pts) :p4, 2026-12-24, 7d
  Phase 5 - WASM skeleton (79 pts) :p5, 2026-12-31, 7d
  Phase 6 - Browser experience (86 pts) :p6, 2027-01-07, 7d
  Phase 7 - Tooling/PWA/deployment (78 pts) :p7, 2027-01-14, 7d
  Phase 8 - Docs/cleanup (44 pts) :p8, 2027-01-21, 7d
```

## Burndown Chart

The baseline is 548 estimated Fibonacci points. Completed Phase 0 and Phase 1/2
PR work leave 448 points remaining. Each later value is measured at the end
of the named phase.

```mermaid
xychart-beta
  title "WASM upstream integration burndown"
  x-axis ["Baseline", "P0", "Current", "P1", "P3", "P4", "P5", "P6", "P7", "P8"]
  y-axis "Points remaining" 0 --> 548
  line [548, 469, 448, 379, 370, 287, 208, 122, 44, 0]
```

| Milestone | Points remaining | Points completed at milestone |
| --- | ---: | ---: |
| Baseline | 548 | 0 |
| End of Phase 0 | 469 | 79 |
| Current: combined Phase 1/2 completed work | 448 | 100 |
| Projected end of Phase 1 | 379 | 169 |
| End of Phase 3 | 370 | 178 |
| End of Phase 4 | 287 | 261 |
| End of Phase 5 | 208 | 340 |
| End of Phase 6 | 122 | 426 |
| End of Phase 7 | 44 | 504 |
| End of Phase 8 | 0 | 548 |

## Approval Gates

Do not advance past a gate until the maintainer records explicit approval.

1. Approve PR 1 wx/Pillow smoke scope, CI-owned baselines, and reviewable screenshot artifacts.
2. Approve `.gitignore`-only PR 1.5 for standard Python cache/temp, test/coverage, local-environment, Jupyter, and PEP 582 entries.
3. **Completed:** [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290) merged the makehelp TDD scope and fixed-buffer correction; no additional frozen-snapshot Phase 2 PR is planned.
4. Approve PR 3 Python native-result grader scope and standard-library-only policy.
5. Approve PR 4–9 terminal, PTY, ASAN, and expanded-suite scope.
6. Approve repository move and generated-artifact policy.
7. Approve later shared C, WASM, browser, PWA, service-worker, deployment, and release scope.
8. Approve every push, PR, rebase, force-push, and integration-branch history operation separately.

## Stop Conditions

Stop and report an andon for:

- additional Phase 1 native PR implementation before upstream records the Python/Pillow disposition; the completed PR 290 merge does not count as that approval;
- PR 1.5 scope outside `.gitignore`, or patterns that hide tracked source/UCBLogo build output or add generic framework, distribution/build, IDE, secret, or host-policy exclusions without separate approval;
- makehelp fixture or fix scope that adds suite, CI, ASAN/GC, or cleanup changes;
- Pillow/package or wx-baseline scope without explicit approval;
- implementation or PR work without explicit authorization;
- stale, ambiguous, or unverifiable refs and test artifacts;
- setup failures that cannot be distinguished from behavioral failures;
- approval-gated paths or baselines without approval;
- bug-fix, test, or build PR scope containing an unrelated substantive semantic set;
- stale build, generated, browser, service-worker, or runtime state;
- unexplained raw-diff hunks or commits in the stated scope.

## Progress Update Rules

- Whenever the PR tracker document is committed and pushed to GitHub, update
  this GitHub tracker issue with the corresponding committed tracker state.
  Local commits alone or unpushed work shall not trigger the issue update.
- Add repository evidence before checking a future task.
- Link to the exact PR, commit, command, report, or baseline that completed a task.
- Do not mark a PR as merged or a push as complete unless fresh evidence confirms it.
- Recalculate task totals and remaining points whenever checklist items are added, removed, split, or completed.
- Preserve the no-overlap schedule unless phases are explicitly replanned.
- Keep the frozen snapshot immutable and do not create ongoing reconciliation commits on `wasm`.

<!-- Co-authored by GitHub Copilot. Scope: WASM upstream Phase 3-8 progress reconciliation. Model and reasoning-effort setting unavailable. Elapsed: 9 minutes, measured from 2026-12-10T03:13Z through 2026-12-10T03:22Z. Energy (kWh) and CO2: unavailable. -->
