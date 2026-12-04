# WASM Upstream Integration PR Tracker

> **Status:** Phase 0 complete. Implementation is proposed and blocked on maintainer authorization.
>
> **Python stop condition:** PR 1 is the forgiveness-first native Python/Pillow wx smoke pilot. PR 2 and later PRs shall not be implemented or submitted until upstream disposition of PR 1 explicitly approves continuation with Python/Pillow. Wasm-only tooling may use JavaScript/Node.

**As of:** 2026-12-03

| Field | Value |
| --- | --- |
| Integration target | [jrincayc/ucblogo-code:master](https://github.com/jrincayc/ucblogo-code) |
| Frozen source snapshot | `7bb80bbda33063ef69383e5d5e4bff5957c72b7f` |
| Master baseline | `9759803a0c0af198a1937c04014b0ee2339ffab5` |
| Merge base | `f0ca245e5215f39de7e24252fd2b1946c321c772` |
| Overall progress | 79 of 541 estimated Fibonacci points complete |
| Remaining | 462 estimated Fibonacci points |
| Authorization boundary | No branch operation, implementation, rebase, commit, PR, push, release, or deployment is authorized by this tracker |

## PR sequence

PR numbers are implementation order, not upstream PR numbers.

| Order | Phase | PR | Estimate |
| ---: | --- | --- | ---: |
| 1 | 1 | wx smoke and CI-owned visual baselines | 13 |
| 2 | 2 | makehelp ASAN red/green fix | 5 |
| 3 | 1 | Python native-result grader pilot | 8 |
| 4 | 1 | terminal objects CI | 5 |
| 5 | 1 | terminal no-objects CI | 5 |
| 6 | 1 | native PTY smoke CI | 8 |
| 7 | 1 | ASAN terminal CI | 8 |
| 8 | 1 | ASAN wx CI | 8 |
| 9 | 1 | expanded native suite tranche | 13 |


## Source of Truth

- [WASM upstream integration plan](./wasm-upstream-integration.md)
- [Phase 0 audit report](./wasm-upstream-phase-0-report.md)
- [Phase 1 test/CI/CD plan](./wasm-upstream-phase-1.md)
- [Integration executive summary](./wasm-upstream-integration-summary.md)
- [Frozen snapshot semantic-set ledger](./wasm-upstream-semantic-sets.md)
- [Upstream roadmap skill reference](../../.github/skills/ucb-logo-build-deploy/references/upstream-roadmap.md)

## Legend

- `[x]` Complete with repository evidence.
- `[ ]` Proposed or planned; not started.
- **Blocked** means a maintainer approval or prerequisite decision is unresolved.
- **Deferred** means the work is intentionally outside the current phase or awaiting a later decision.

Estimate each PR with the Fibonacci scale `1, 2, 3, 5, 8, 13, 21`. Estimates represent relative scope and uncertainty, not calendar time or staff count.

## Phase Summary

| Phase | Status | PR tasks | Estimated points | Remaining after phase | Approval prerequisite |
| --- | --- | ---: | ---: | ---: | --- |
| 0 - Audit | Complete | 11 | 79 | 462 | None; the audit is complete |
| 1 - Test/CI/CD | Blocked | 8 | 68 | 394 | PR 1 upstream disposition, then Python continuation and PR 3–9 scope |
| 2 - Legacy bug fixes | Blocked | 1 | 5 | 389 | PR 2 makehelp TDD scope |
| 3 - General legacy improvements | Blocked | 5 | 19 | 370 | Backward-compatibility and scope approval |
| 4 - Shared C/build compatibility | Blocked | 12 | 83 | 287 | Master overlap and build foundation approval |
| 5 - WebAssembly skeleton | Blocked | 11 | 79 | 208 | Shared/runtime prerequisites and Web scope |
| 6 - Browser experience | Blocked | 13 | 86 | 122 | Runtime/UI prerequisite and feature scope |
| 7 - Tooling/PWA/deployment | Blocked | 12 | 78 | 44 | Toolchain, PWA, deployment, and release policy |
| 8 - Docs/cleanup | Blocked | 9 | 44 | 0 | Final scope and convergence approval |
| **Total** | 79 complete, 462 remaining | **82** | **541** | 0 |  |

## Detailed PR Checklist

### Phase 0 - Audit the frozen snapshot

- [x] Lock upstream master and the frozen snapshot as static integration sources. — **3 pts**
- [x] Record upstream master `9759803a0c0af198a1937c04014b0ee2339ffab5` and merge-base `f0ca245e5215f39de7e24252fd2b1946c321c772`. — **3 pts**
- [x] Lock frozen snapshot `7bb80bbda33063ef69383e5d5e4bff5957c72b7f` and the 512-commit inventory. — **3 pts**
- [x] Inventory 260 snapshot paths, 439 hunk headers, and direct master/snapshot differences. — **8 pts**
- [x] Classify every snapshot path, hunk, and commit into a primary semantic set. — **13 pts**
- [x] Record native, C/ABI, C/JS, runtime, persistence, test, and CI/CD dependency chains. — **8 pts**
- [x] Capture setup-valid baseline evidence for native, unit, PTY, wx, WASM, browser, Node, and source tests. — **13 pts**
- [x] Record P0 makehelp, no-objects suite, wx visual-baseline, and host-topology findings. — **5 pts**
- [x] Build the static convergence ledger for overlap, test/CI, bugs, improvements, shared/Web work, deferred work, and exclusions. — **13 pts**
- [x] Document approval gates for PR disposition, test surfaces, baselines, build policy, PWA/deployment, and GitHub operations. — **5 pts**
- [x] Publish the roadmap, Phase 0 report, Phase 1 plan, summary, and semantic-set ledger. — **5 pts**

### Phase 1 - Test, toolchain, CI/CD, and smoke coverage

- [ ] **PR 1 - wx smoke and CI-owned visual baselines**: add the three-scene/five-stage Python/Pillow smoke and CI-owned PNG baselines. HTML-string/literal-markup coverage remains deferred. — **13 pts**
  - Review question: can wx smoke run reproducibly on CI with reviewable images and approved baselines?
  - Merge gate: all stages and baselines pass; generated stage PNGs/mismatch diagnostics are uploaded as stable artifacts; startup, acknowledgement, capture, completion, and process exit remain distinguishable.
- [ ] **PR 3 - Python native-result grader pilot**: replace weak native result grading with a Python 3 standard-library grader. — **8 pts**
  - Review question: can native wx/Unix CI retain individual-result grading with Python 3 and no third-party package?
  - Merge gate: positive/negative grader tests pass, native builds remain green, and upstream disposition records whether Python is accepted.
- [ ] **PR 4 - Terminal objects CI**: add an objects-enabled Unix terminal unit-test job. — **5 pts**
  - Review question: can terminal objects CI grade the complete suite individually?
  - Merge gate: fresh build, individual report, literal `<&>` output, and existing wx CI are green.
- [ ] **PR 5 - Terminal no-objects CI**: add setup-valid no-objects suite invocation. — **5 pts**
  - Review question: can no-objects CI skip OOP by capability and distinguish setup failure from test failure?
  - Merge gate: no `unknown kindof`, all loaded tests are `Ok`, and earlier jobs remain green.
- [ ] **PR 6 - Native PTY smoke CI**: add Python PTY charmode, termios, prompt, Ctrl-C, and redirected-stdio coverage. — **8 pts**
  - Review question: can PTY smoke prove behavior independently of aggregate process success?
  - Merge gate: the approved setup-valid checks pass and setup/report failures cannot be graded as passes.
- [ ] **PR 7 - ASAN terminal CI**: add objects/no-objects terminal ASAN jobs. — **8 pts**
  - Review question: can terminal ASAN jobs catch sanitizer/crash failures and grade units individually?
  - Merge gate: target/status assertions pass and sanitizer/crash failures remain nonzero.
- [ ] **PR 8 - ASAN wx CI**: add wx ASAN unit/smoke coverage. — **8 pts**
  - Review question: can wx ASAN smoke fail on sanitizer/crash evidence while preserving normal wx CI?
  - Merge gate: ASAN unit/smoke reports are green and normal native CI remains green.
- [ ] **PR 9 - Expanded native suite tranche**: add a setup-valid native unit suite tranche without implementation behavior. — **13 pts**
  - Review question: which native cases can be added as one green, reviewable suite tranche?
  - Merge gate: every candidate is individually green on approved native terminal/wx targets and implementation defects are moved to later Phase 2 PRs.

### Phase 2 - Legacy bug fixes

- [ ] **PR 2 - Makehelp ASAN red/green fix**: add a failing ASAN fixture and extend only the overflowing fixed help-index buffers. — **5 pts**
  - Review question: can the fixed-buffer overflow be proven under ASAN and fixed by changing only the bounds?
  - Merge gate: red and green use identical setup, generated help output remains correct, and the diff contains no unrelated suite/CI/GC/cleanup hunks.
- [ ] **Additional bug-fix PRs**: add none until another candidate has setup-valid red evidence and an independent review question. — **Deferred**

### Phase 3 - General legacy improvements

- [ ] **PR 3.1 - unused member-predicate state**: remove unused `val` state from `memberp_help`. — **3 pts**
- [ ] **PR 3.2 - native `srandom` ABI**: align seed conversion and function-result handling. — **3 pts**
- [ ] **PR 3.3 - native parser prompt handling**: tolerate null prompts and flush prompt text. — **5 pts**
- [ ] **PR 3.4 - POSIX terminal state calls**: preserve cooked/CBREAK restoration with `termios`. — **5 pts**
- [ ] **PR 3.5 - silent native build rules**: enable quiet recipes with `V=1` fallback. — **3 pts**

### Phase 4 - Shared C, build, and native/Web compatibility

- [ ] **PR 4.1 - master/native overlap**: reconcile only actual master/native conflict hunks. — **5 pts**
- [ ] **PR 4.2 - native-safe Autotools/source selection**: isolate native build-object selection. — **5 pts**
- [ ] **PR 4.3 - shared target/backend guards**: add native no-op target guard declarations. — **5 pts**
- [ ] **PR 4.4 - minimum Emscripten skeleton**: compile/link a pinned 4.0.5 browser/Node foundation. — **8 pts**
- [ ] **PR 4.5 - NODE/HTML data contract**: represent HTML-string identity without native output changes. — **8 pts**
- [ ] **PR 4.6 - GC stack/lifetime compatibility**: stabilize native/Wasm stack roots and reserve-tank behavior. — **13 pts**
- [ ] **PR 4.7 - evaluator/control-flow guard**: preserve native evaluator behavior with a narrow guard. — **8 pts**
- [ ] **PR 4.8 - parser/input contract**: share prompt/EOF reader behavior without async browser input. — **5 pts**
- [ ] **PR 4.9 - file/line-key I/O**: preserve native/wx stream precedence and `keyp` behavior. — **5 pts**
- [ ] **PR 4.10 - terminal-neutral printing**: preserve literal native/wx printing contracts. — **5 pts**
- [ ] **PR 4.11 - terminal/no-graphics backend**: preserve terminal state and no-graphics builds. — **8 pts**
- [ ] **PR 4.12 - shared graphics contract**: add a platform-neutral graphics contract without SVG/DOM behavior. — **8 pts**

### Phase 5 - Minimal WebAssembly skeleton

- [ ] **PR 5.1 - browser/Node build profiles**: compile browser and Node Wasm separately. — **8 pts**
- [ ] **PR 5.2 - browser startup/lifecycle**: reach a stable ready state or report startup failure. — **5 pts**
- [ ] **PR 5.3 - Node startup/loader**: execute a tiny Logo script without browser globals. — **5 pts**
- [ ] **PR 5.4 - Asyncify yields/event queue**: yield and re-enter safely. — **8 pts**
- [ ] **PR 5.5 - minimal C/JS bridge**: export only the required source-tested surface. — **8 pts**
- [ ] **PR 5.6 - browser terminal I/O**: route prompt, output, read, key, and EOF through text contracts. — **8 pts**
- [ ] **PR 5.7 - Node console I/O/EOF**: distinguish EOF and `bye` exit behavior. — **8 pts**
- [ ] **PR 5.8 - basic SVG turtle foundation**: produce deterministic core turtle SVG. — **8 pts**
- [ ] **PR 5.9 - browser virtual filesystem/IDBFS**: save, reload, and report storage failure. — **8 pts**
- [ ] **PR 5.10 - Node smoke gate**: grade actual Node Logo and stdin results. — **5 pts**
- [ ] **PR 5.11 - browser smoke gate**: verify startup, terminal, SVG, and `/d` reload in real browsers. — **8 pts**

### Phase 6 - Browser experience

- [ ] **PR 6.1 - terminal layout/output**: make terminal output scrollable and ordered. — **8 pts**
- [ ] **PR 6.2 - keyboard/history/touch input**: preserve caret, submit, stop, and history behavior. — **8 pts**
- [ ] **PR 6.3 - editor workspace**: support apply/discard and predictable focus. — **8 pts**
- [ ] **PR 6.4 - autocomplete layout**: reserve layout and preserve caret/focus. — **5 pts**
- [ ] **PR 6.5 - help dialog/search**: provide accessible help search and insertion. — **8 pts**
- [ ] **PR 6.6 - settings/themes/text/BEL**: make settings visible and persistent. — **5 pts**
- [ ] **PR 6.7 - keyboard/external-reader baseline**: preserve core workflows without a mouse. — **8 pts**
- [ ] **PR 6.8 - graphics controls/split modes**: expose text/split/full graphics modes. — **5 pts**
- [ ] **PR 6.9 - drawing summary**: describe observed SVG/turtle facts on demand. — **5 pts**
- [ ] **PR 6.10 - palette/grayscale/pattern modes**: expose reversible visual modes. — **5 pts**
- [ ] **PR 6.11 - Web runjs/animation primitives**: keep bridge calls bounded and async-safe. — **8 pts**
- [ ] **PR 6.12 - Web text/style/sensor primitives**: preserve native guards and permission state. — **5 pts**
- [ ] **PR 6.13 - curated demos**: ship approved runnable Web demos. — **8 pts**

### Phase 7 - Tooling, CI/CD, packaging, and deployment

- [ ] **PR 7.1 - npm/tooling dependencies**: pin reproducible Web tooling dependencies. — **5 pts**
- [ ] **PR 7.2 - Emscripten SDK pin**: pin and verify the approved SDK. — **8 pts**
- [ ] **PR 7.3 - portable runner/grading**: reject failure, missing, timeout, and pipeline errors. — **8 pts**
- [ ] **PR 7.4 - capability probes**: run manual desktop/browser/Node capability probes. — **5 pts**
- [ ] **PR 7.5 - required Web CI**: add stable browser/Node required checks. — **8 pts**
- [ ] **PR 7.6 - PWA portability**: support root/nested offline production. — **5 pts**
- [ ] **PR 7.7 - PWA identity/icons**: add approved identity, icons, and update affordance. — **8 pts**
- [ ] **PR 7.8 - staging/revision verification**: stage only exact verified content. — **5 pts**
- [ ] **PR 7.9 - manual staging workflow**: upload staging artifacts without publication. — **5 pts**
- [ ] **PR 7.10 - release packaging/provenance**: package verifiable immutable artifacts. — **5 pts**
- [ ] **PR 7.11 - tag-triggered publication**: publish only by a separate approved tag/release. — **8 pts**
- [ ] **PR 7.12 - live verification/iPad runbook**: verify the live revision and human iPad signoff. — **8 pts**

### Phase 8 - Documentation, organization, and cleanup

- [ ] **PR 8.1 - upstream manual**: sync landed primitives and behavior. — **5 pts**
- [ ] **PR 8.2 - Web Edition documentation**: document only shipped behavior and limitations. — **5 pts**
- [ ] **PR 8.3 - approved examples/demos**: validate shipped upstream examples. — **5 pts**
- [ ] **PR 8.4 - help assets/generators**: synchronize generated help sources without committing generated bytes. — **5 pts**
- [ ] **PR 8.5 - platform/build instructions**: document exact CI/toolchain floors. — **5 pts**
- [ ] **PR 8.6 - R-Logo move-only relocation**: perform a behavior-preserving move. — **3 pts**
- [ ] **PR 8.7 - obsolete plan/emscript retirement**: archive or remove resolved guidance. — **3 pts**
- [ ] **PR 8.8 - generated-artifact policy**: remove tracked rebuildable outputs and retain source assets. — **5 pts**
- [ ] **PR 8.9 - final convergence audit**: compare stated scope with the full cumulative diff and ledger. — **8 pts**

## Gantt Chart

The estimate is sequential: one week per phase and no overlap. Phase 0 is complete. Later phases begin only after maintainer approval and a confirmed start date.

```mermaid
gantt
  title WASM Upstream Integration - PR-Estimated Sequential Phases
  dateFormat YYYY-MM-DD
  axisFormat %b %d

  section Completed
  Phase 0 - Audit (79 pts) :done, p0, 2026-11-30, 7d

  section Proposed
  Phase 1 - Test/CI/CD (68 pts) :p1, 2026-12-07, 7d
  Phase 2 - Legacy bug fixes (5 pts) :p2, 2026-12-14, 7d
  Phase 3 - General improvements (19 pts) :p3, 2026-12-21, 7d
  Phase 4 - Shared C/build compatibility (83 pts) :p4, 2026-12-28, 7d
  Phase 5 - WASM skeleton (79 pts) :p5, 2027-01-04, 7d
  Phase 6 - Browser experience (86 pts) :p6, 2027-01-11, 7d
  Phase 7 - Tooling/PWA/deployment (78 pts) :p7, 2027-01-18, 7d
  Phase 8 - Docs/cleanup (44 pts) :p8, 2027-01-25, 7d
```

## Burndown Chart

The baseline is 541 estimated Fibonacci points. Phase 0 has reduced that to 462 remaining points.

```mermaid
xychart-beta
  title "WASM upstream integration PR burndown"
  x-axis ["Baseline", "P0", "P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
  y-axis "Points remaining" 0 --> 541
  line [541, 462, 394, 389, 370, 287, 208, 122, 44, 0]
```

| Milestone | Points remaining | Points completed |
| --- | ---: | ---: |
| Baseline | 541 | 0 |
| End of Phase 0 | 462 | 79 |
| End of Phase 1 | 394 | 147 |
| End of Phase 2 | 389 | 152 |
| End of Phase 3 | 370 | 171 |
| End of Phase 4 | 287 | 254 |
| End of Phase 5 | 208 | 333 |
| End of Phase 6 | 122 | 419 |
| End of Phase 7 | 44 | 497 |
| End of Phase 8 | 0 | 541 |

## Approval Gates

Do not advance past a gate until the maintainer records explicit approval.

1. Approve PR 1 wx/Pillow smoke scope and CI-owned baselines, using upstream disposition to accept or reject native Python/Pillow.
2. After PR 1 acceptance, approve PR 2 makehelp TDD scope and the narrow fixed-buffer correction.
3. Approve PR 3 Python native-result grader scope and standard-library-only policy.
4. Approve PR 4–9 continuation, ASAN scope, PTY scope, and expanded native suite scope.
5. Approve repository move and generated-artifact policy.
6. Approve later shared C, WASM, browser, PWA, service-worker, deployment, and release scope.
7. Approve every push, PR, rebase, force-push, and integration-branch history operation separately.

## Stop Conditions

- Stop after PR 1 until upstream records acceptance or rejection of native Python/Pillow tooling.
- Stop after PR 2 for makehelp scope review if red/green evidence or fixed-array bounds are disputed.
- Stop after PR 3 for Python grader policy review if upstream approval is unresolved.
- Stop for stale, ambiguous, or unverifiable refs and test artifacts.
- Stop for setup failures that cannot be distinguished from behavioral failures.
- Stop for bug-fix, test, or build PR scope containing an unrelated substantive semantic set.
- Stop for stale build, generated, browser, service-worker, or runtime state.
- Stop for unexplained raw-diff hunks or commits in the stated scope.

## Progress Update Rules

- Add repository evidence before checking a PR task.
- Link the exact PR, commit, command, report, or baseline that completed a task.
- Recalculate phase totals whenever a PR is added, removed, split, or merged.
- Preserve merge order and do not mark a PR merged until fresh evidence confirms it.
- Keep the frozen snapshot immutable and do not reconcile ongoing commits on `wasm`.

<!-- Co-authored by GitHub Copilot. Scope: WASM upstream integration PR-based tracker. -->
