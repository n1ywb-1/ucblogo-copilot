# WASM Upstream Integration PR Tracker

> **Status:** Phase 0 complete. Planned PR 2 is merged; planned PR 1 remains open upstream. The full Phase 1 stack (PR 3, 3.5, and 4–9) is now open upstream by owner direction: [#291](https://github.com/jrincayc/ucblogo-code/pull/291), [#293](https://github.com/jrincayc/ucblogo-code/pull/293), and [#292](https://github.com/jrincayc/ucblogo-code/pull/292) are marked ready for review, and [#295](https://github.com/jrincayc/ucblogo-code/pull/295)–[#299](https://github.com/jrincayc/ucblogo-code/pull/299) remain drafts. Merge readiness and later implementation remain blocked on upstream decisions.
>
> **Python stop condition:** PR 1 is the forgiveness-first native Python/Pillow wx smoke pilot. Upstream [PR 289](https://github.com/jrincayc/ucblogo-code/pull/289) is the decision gate. Merged [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290) does not demonstrate approval of native Python/Pillow. **Recorded deviation (owner-directed, 2026-12-07/08 UTC):** later native PRs were opened upstream ([#291](https://github.com/jrincayc/ucblogo-code/pull/291), [#292](https://github.com/jrincayc/ucblogo-code/pull/292), [#293](https://github.com/jrincayc/ucblogo-code/pull/293) ready for review; [#295](https://github.com/jrincayc/ucblogo-code/pull/295)–[#299](https://github.com/jrincayc/ucblogo-code/pull/299) drafts) ahead of the PR 289 disposition. None is merge-ready until upstream records the Python/Pillow decision. Wasm-only tooling may use JavaScript/Node.

**As of:** 2026-12-08 05:00 UTC

| Field | Value |
| --- | --- |
| Integration target | [jrincayc/ucblogo-code:master](https://github.com/jrincayc/ucblogo-code) |
| Frozen source snapshot | [`7bb80bbda33063ef69383e5d5e4bff5957c72b7f`](https://github.com/jrincayc/ucblogo-code/commit/7bb80bbda33063ef69383e5d5e4bff5957c72b7f) |
| Phase 0 master baseline | [`9759803a0c0af198a1937c04014b0ee2339ffab5`](https://github.com/jrincayc/ucblogo-code/commit/9759803a0c0af198a1937c04014b0ee2339ffab5) |
| Current master baseline | [`24cb7201928635cebcec4aee1833e1f5212e83a0`](https://github.com/jrincayc/ucblogo-code/commit/24cb7201928635cebcec4aee1833e1f5212e83a0) (merged [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290)) |
| Merge base | [`f0ca245e5215f39de7e24252fd2b1946c321c772`](https://github.com/jrincayc/ucblogo-code/commit/f0ca245e5215f39de7e24252fd2b1946c321c772) |
| Overall progress | 84 of 544 estimated Fibonacci points complete |
| Remaining | 460 estimated Fibonacci points |
| Open upstream queue | 10 PRs awaiting upstream review/merge: [#212](https://github.com/jrincayc/ucblogo-code/pull/212), [#289](https://github.com/jrincayc/ucblogo-code/pull/289), [#291](https://github.com/jrincayc/ucblogo-code/pull/291), [#292](https://github.com/jrincayc/ucblogo-code/pull/292), [#293](https://github.com/jrincayc/ucblogo-code/pull/293), [#295](https://github.com/jrincayc/ucblogo-code/pull/295), [#296](https://github.com/jrincayc/ucblogo-code/pull/296), [#297](https://github.com/jrincayc/ucblogo-code/pull/297), [#298](https://github.com/jrincayc/ucblogo-code/pull/298), and [#299](https://github.com/jrincayc/ucblogo-code/pull/299) |
| Authorization boundary | This tracker does not authorize any further branch operation, implementation, rebase, commit, PR, push, release, or deployment |

## PR sequence

PR numbers are implementation order, not upstream PR numbers.

| Order | Phase | PR | Estimate |
| ---: | --- | --- | ---: |
| 1 | 1 | wx smoke and CI-owned visual baselines | 13 |
| 2 | 2 | makehelp ASAN red/green fix | 5 |
| 3 | 1 | Python native-result grader pilot | 8 |
| 3.5 | 1 | POSIX termios portability fix | 3 |
| 4 | 1 | terminal objects CI | 5 |
| 5 | 1 | terminal no-objects CI | 5 |
| 6 | 1 | native PTY smoke CI | 8 |
| 7 | 1 | ASAN terminal CI | 8 |
| 8 | 1 | ASAN wx CI | 8 |
| 9 | 1 | expanded native suite tranche | 13 |

## Upstream PR registry

### Current integration PRs

Open status, passing checks, and mergeability describe where the workflow is;
they do not establish upstream acceptance or tracker completion.

| Upstream PR | Short summary | Workflow status | Where it is now | Related links |
| --- | --- | --- | --- | --- |
| [jrincayc/ucblogo-code#289](https://github.com/jrincayc/ucblogo-code/pull/289) | Phase 1 PR 1: adds reproducible native wx smoke captures, CI-owned PNG baselines, visual diffs, and diagnostics without interpreter behavior changes. | **WAITING FOR UPSTREAM MERGE** | Open, mergeable/`CLEAN`, required CI passed, head [`1654fc13f398343b218095ad0c4cfec69b0c88c0`](https://github.com/jrincayc/ucblogo-code/commit/1654fc13f398343b218095ad0c4cfec69b0c88c0); upstream review must also decide native Python/Pillow policy. | [Reviewed fork PR 2](https://github.com/n1ywb-1/ucblogo-code/pull/2); [upstream CI run](https://github.com/jrincayc/ucblogo-code/actions/runs/47606124486); [resolved body-omission NCR](../quality/non-conformance-register.md#ncr-2026-12-06-001--upstream-pr-289-omitted-reviewed-fork-pr-2-screenshots-and-maintainer-prose). |
| [jrincayc/ucblogo-code#291](https://github.com/jrincayc/ucblogo-code/pull/291) | Phase 1 PR 3: replaces weak native AWK result grading with a Python 3 standard-library grader and grader unit tests. | **READY FOR REVIEW — WAITING FOR UPSTREAM MERGE** | Open, ready for review, head [`50f2ee98d0e228a4be17789b47599f5f657d367c`](https://github.com/jrincayc/ucblogo-code/commit/50f2ee98d0e228a4be17789b47599f5f657d367c), branch `pr3-python-grader-canonical`; live [CI run 47872337453](https://github.com/jrincayc/ucblogo-code/actions/runs/47872337453) green with 25/25 grader unit tests and 94/94 UnitTests; also the upstream Python-policy decision subject. | [Fork PR 4](https://github.com/n1ywb-1/ucblogo-code/pull/4); [PR 289 policy gate](https://github.com/jrincayc/ucblogo-code/pull/289). |
| [jrincayc/ucblogo-code#292](https://github.com/jrincayc/ucblogo-code/pull/292) | Phase 1 PR 4: adds the `terminal_objects` no-wx unit-test CI job with Ubuntu `HAVE_TERMIOS_H`/`HAVE_TERMIO_H` configure assertions. | **READY FOR REVIEW — WAITING FOR UPSTREAM MERGE** | Open, ready for review, restacked head [`4a0aaf72f5690cb278fc5119cdba4d700e4ea28d`](https://github.com/jrincayc/ucblogo-code/commit/4a0aaf72f5690cb278fc5119cdba4d700e4ea28d) stacked on PR 291 plus the PR 3.5 termios fix; live [CI run 47978177986](https://github.com/jrincayc/ucblogo-code/actions/runs/47978177986) green: [terminal job](https://github.com/jrincayc/ucblogo-code/actions/runs/47978177986/job/147180701981) 94/94 with grading and artifact retention, [wx job](https://github.com/jrincayc/ucblogo-code/actions/runs/47978177986/job/147180702468) 94/94; independent QA PASS 2026-12-08. | [Fork PR 5](https://github.com/n1ywb-1/ucblogo-code/pull/5); [PR 293 prerequisite](https://github.com/jrincayc/ucblogo-code/pull/293); [NCR 39](https://github.com/n1ywb-1/ucblogo-copilot/issues/39). |
| [jrincayc/ucblogo-code#293](https://github.com/jrincayc/ucblogo-code/pull/293) | Phase 1 PR 3.5: restores POSIX termios support in `term.c`, fixing the no-wx regression introduced by merged [PR 213](https://github.com/jrincayc/ucblogo-code/pull/213) against prior [PR 224](https://github.com/jrincayc/ucblogo-code/pull/224)/[PR 246](https://github.com/jrincayc/ucblogo-code/pull/246) work. | **READY FOR REVIEW — WAITING FOR UPSTREAM MERGE** | Open, ready for review, standalone head [`ee9b4a3871e3f8847ebca15a9f18fa46df938f15`](https://github.com/jrincayc/ucblogo-code/commit/ee9b4a3871e3f8847ebca15a9f18fa46df938f15) on master [`24cb720`](https://github.com/jrincayc/ucblogo-code/commit/24cb7201928635cebcec4aee1833e1f5212e83a0), diff `term.c` only (+20); live [CI run 47982119223](https://github.com/jrincayc/ucblogo-code/actions/runs/47982119223) green; independent QA PASS 2026-12-08; regression history and explanatory review recorded on the PR. | [NCR 39](https://github.com/n1ywb-1/ucblogo-copilot/issues/39); [dependent PR 292](https://github.com/jrincayc/ucblogo-code/pull/292). |
| [jrincayc/ucblogo-code#295](https://github.com/jrincayc/ucblogo-code/pull/295) | Phase 1 PR 5: adds the `terminal_no_objects` CI job and capability-conditional OOP suite loading. | **DRAFT — OPENED, QA AND RESTACK PENDING** | Open draft, head [`be98c211b55f0cef3528439a21560ae93527d615`](https://github.com/jrincayc/ucblogo-code/commit/be98c211b55f0cef3528439a21560ae93527d615) from stacked fork branch `pr5-terminal-noobjects-ci`; opened 2026-12-08 ~04:50 UTC; independent QA, live CI assessment, and restack onto the live PR 291/293/292 predecessors are pending. | [Fork PR 6](https://github.com/n1ywb-1/ucblogo-code/pull/6). |
| [jrincayc/ucblogo-code#296](https://github.com/jrincayc/ucblogo-code/pull/296) | Phase 1 PR 6: adds the Python PTY smoke harness, 9 PTY unit tests, and the `terminal_pty` CI job. | **DRAFT — OPENED, QA AND RESTACK PENDING** | Open draft, head [`3295a46c2acb9bc0c416a5ea2e1f3252fcc38019`](https://github.com/jrincayc/ucblogo-code/commit/3295a46c2acb9bc0c416a5ea2e1f3252fcc38019) from stacked fork branch `pr6-pty-smoke-ci`; opened 2026-12-08 ~04:50 UTC; QA, live CI assessment, and restack pending. | [Fork PR 7](https://github.com/n1ywb-1/ucblogo-code/pull/7). |
| [jrincayc/ucblogo-code#297](https://github.com/jrincayc/ucblogo-code/pull/297) | Phase 1 PR 7: adds the terminal objects/no-objects ASAN CI matrix; intentionally red until the separate `mem.c:614` GC defect is repaired. | **DRAFT — OPENED, QA AND RESTACK PENDING** | Open draft, head [`4b7d8aec63ef4efe985e2ba534bf999e9b35902a`](https://github.com/jrincayc/ucblogo-code/commit/4b7d8aec63ef4efe985e2ba534bf999e9b35902a) from stacked fork branch `pr7-asan-terminal-ci`; opened 2026-12-08 ~04:51 UTC; the documented `mem.c:614` stack-buffer-overflow red gate is expected evidence, not a suite pass; QA and restack pending. | [Fork PR 8](https://github.com/n1ywb-1/ucblogo-code/pull/8). |
| [jrincayc/ucblogo-code#298](https://github.com/jrincayc/ucblogo-code/pull/298) | Phase 1 PR 8: adds the wx ASAN unit-test job under Xvfb; same expected-red `mem.c:614` gate as PR 7. | **DRAFT — OPENED, QA AND RESTACK PENDING** | Open draft, head [`21484790119bb78ef5ed65765e302f9a31945298`](https://github.com/jrincayc/ucblogo-code/commit/21484790119bb78ef5ed65765e302f9a31945298) from stacked fork branch `pr8-asan-wx-ci`; opened 2026-12-08 ~04:51 UTC; QA, live CI assessment, and restack pending. | [Fork PR 9](https://github.com/n1ywb-1/ucblogo-code/pull/9). |
| [jrincayc/ucblogo-code#299](https://github.com/jrincayc/ucblogo-code/pull/299) | Phase 1 PR 9: expands the native suite with 8 literal file/character I/O cases (102/102 objects, 73/73 no-objects locally). | **DRAFT — OPENED, QA AND RESTACK PENDING** | Open draft, head [`3900f1228b7eb5e982f0734e9b74f22c8c8efefb`](https://github.com/jrincayc/ucblogo-code/commit/3900f1228b7eb5e982f0734e9b74f22c8c8efefb) from stacked fork branch `pr9-expanded-native-suite`; opened 2026-12-08 ~04:52 UTC; QA, live CI assessment, and restack pending. | [Fork PR 10](https://github.com/n1ywb-1/ucblogo-code/pull/10). |
| [jrincayc/ucblogo-code#212](https://github.com/jrincayc/ucblogo-code/pull/212) | Historical ASAN prerequisite: integrates AddressSanitizer and GC fake-stack handling; incorporates closed [PR 283](https://github.com/jrincayc/ucblogo-code/pull/283). | **WAITING FOR UPSTREAM MERGE** | Open, mergeable/`CLEAN`, required CI passed, head [`fa3ed7a97021e5993c2749f505ee25df5a3c15f2`](https://github.com/jrincayc/ucblogo-code/commit/fa3ed7a97021e5993c2749f505ee25df5a3c15f2); the owner commented that there was no objection, but no formal approval decision is recorded. | [Incorporated PR 283](https://github.com/jrincayc/ucblogo-code/pull/283); [upstream CI run](https://github.com/jrincayc/ucblogo-code/actions/runs/46703945405). |

### Merged integration PRs

| Upstream PR | Short summary | Workflow status | Merge evidence | Related links |
| --- | --- | --- | --- | --- |
| [jrincayc/ucblogo-code#290](https://github.com/jrincayc/ucblogo-code/pull/290) | Phase 2 PR 2: fixes makehelp fixed-buffer overflow with a narrow `makehelp.c` change. | **MERGED** | Merged at 2026-12-07 01:08:53 UTC as [`24cb7201928635cebcec4aee1833e1f5212e83a0`](https://github.com/jrincayc/ucblogo-code/commit/24cb7201928635cebcec4aee1833e1f5212e83a0); required CI passed. | [Merged head](https://github.com/jrincayc/ucblogo-code/commit/eef2553c0d75bcc3cca07b8594b463b6255122f3); [upstream CI run](https://github.com/jrincayc/ucblogo-code/actions/runs/47720526536); [NCR #20](https://github.com/n1ywb-1/ucblogo-copilot/issues/20); [NCR #21](https://github.com/n1ywb-1/ucblogo-copilot/issues/21); [release retrospective](../reports/wasm-pr2-release-retrospective-2026-12-06.md). |

### Historical integration PRs

| Upstream PR | Short summary | Workflow status | Disposition | Related links |
| --- | --- | --- | --- | --- |
| [jrincayc/ucblogo-code#268](https://github.com/jrincayc/ucblogo-code/pull/268) | Original broad Web Edition/WASM-target submission. | **CLOSED — REJECTED, UNMERGED** | Not an active merge target; the frozen `wasm` snapshot is instead reconciled through the numbered incremental PR plan. | [Frozen snapshot](https://github.com/jrincayc/ucblogo-code/commit/7bb80bbda33063ef69383e5d5e4bff5957c72b7f); [integration plan](./wasm-upstream-integration.md). |
| [jrincayc/ucblogo-code#269](https://github.com/jrincayc/ucblogo-code/pull/269) | Review artifact for legacy-file changes from the Web Edition work. | **CLOSED — UNMERGED REVIEW ARTIFACT** | Historical comparison only; not waiting for merge and not in the implementation sequence. | [Original Web PR 268](https://github.com/jrincayc/ucblogo-code/pull/268); [Phase 0 report](./wasm-upstream-phase-0-report.md). |
| [jrincayc/ucblogo-code#283](https://github.com/jrincayc/ucblogo-code/pull/283) | Focused ASAN fake-stack GC-root marking fix. | **CLOSED — INCORPORATED INTO PR 212** | Not waiting to merge separately; its work is carried by [PR 212](https://github.com/jrincayc/ucblogo-code/pull/212). | [Incorporating PR 212](https://github.com/jrincayc/ucblogo-code/pull/212); [closed head](https://github.com/jrincayc/ucblogo-code/commit/2e1ca7f731d4942d3edc1deff5cbd481975696e9). |

The open PRs waiting for upstream review or merge are
[#212](https://github.com/jrincayc/ucblogo-code/pull/212),
[#289](https://github.com/jrincayc/ucblogo-code/pull/289), and the Phase 1
stack
[#291](https://github.com/jrincayc/ucblogo-code/pull/291),
[#292](https://github.com/jrincayc/ucblogo-code/pull/292),
[#293](https://github.com/jrincayc/ucblogo-code/pull/293),
[#295](https://github.com/jrincayc/ucblogo-code/pull/295),
[#296](https://github.com/jrincayc/ucblogo-code/pull/296),
[#297](https://github.com/jrincayc/ucblogo-code/pull/297),
[#298](https://github.com/jrincayc/ucblogo-code/pull/298), and
[#299](https://github.com/jrincayc/ucblogo-code/pull/299). Merged
[#290](https://github.com/jrincayc/ucblogo-code/pull/290) is complete and not in
the active merge queue. Closed PRs
[#268](https://github.com/jrincayc/ucblogo-code/pull/268),
[#269](https://github.com/jrincayc/ucblogo-code/pull/269), and
[#283](https://github.com/jrincayc/ucblogo-code/pull/283) are not part of the
active merge queue.

## Source of Truth

- [WASM upstream integration plan](./wasm-upstream-integration.md)
- [Phase 0 audit report](./wasm-upstream-phase-0-report.md)
- [Phase 1 test/CI/CD plan](./wasm-upstream-phase-1.md)
- [Integration executive summary](./wasm-upstream-integration-summary.md)
- [Frozen snapshot semantic-set ledger](./wasm-upstream-semantic-sets.md)
- [Upstream roadmap skill reference](../../.github/skills/ucb-logo-build-deploy/references/upstream-roadmap.md)

## Legend

- `[x]` Complete with repository evidence.
- `[ ]` Proposed, in flight, or planned, with the live sub-status recorded
  where applicable.
- **Waiting for upstream merge** means an upstream PR is open and is not a
  completed tracker item until GitHub records the merge.
- **Blocked** means a maintainer approval or prerequisite decision is unresolved.
- **Deferred** means the work is intentionally outside the current phase or awaiting a later decision.

Estimate each PR with the Fibonacci scale `1, 2, 3, 5, 8, 13, 21`. Estimates represent relative scope and uncertainty, not calendar time or staff count.

## Phase Summary

| Phase | Status | PR tasks | Estimated points | Remaining after phase | Approval prerequisite |
| --- | --- | ---: | ---: | ---: | --- |
| 0 - Audit | Complete | 11 | 79 | 465 | None; the audit is complete |
| 1 - Test/CI/CD | In flight | 9 | 71 | 394 | [PR 289](https://github.com/jrincayc/ucblogo-code/pull/289) upstream disposition and Python/Pillow decision; PR 3, 3.5, and 4 are open upstream ready for review, PR 5–9 are upstream drafts, and all remain blocked on that gate |
| 2 - Legacy bug fixes | Complete | 1 | 5 | 389 | [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290) merged upstream out of the planned PR order |
| 3 - General legacy improvements | Blocked | 5 | 19 | 370 | Backward-compatibility and scope approval |
| 4 - Shared C/build compatibility | Blocked | 12 | 83 | 287 | Master overlap and build foundation approval |
| 5 - WebAssembly skeleton | Blocked | 11 | 79 | 208 | Shared/runtime prerequisites and Web scope |
| 6 - Browser experience | Blocked | 13 | 86 | 122 | Runtime/UI prerequisite and feature scope |
| 7 - Tooling/PWA/deployment | Blocked | 12 | 78 | 44 | Toolchain, PWA, deployment, and release policy |
| 8 - Docs/cleanup | Blocked | 9 | 44 | 0 | Final scope and convergence approval |
| **Total** | 84 complete, 460 remaining | **83** | **544** | 0 |  |

## Detailed PR Checklist

### Phase 0 - Audit the frozen snapshot

- [x] Lock upstream master and the frozen snapshot as static integration sources. — **3 pts**
- [x] Record upstream master [`9759803a0c0af198a1937c04014b0ee2339ffab5`](https://github.com/jrincayc/ucblogo-code/commit/9759803a0c0af198a1937c04014b0ee2339ffab5) and merge-base [`f0ca245e5215f39de7e24252fd2b1946c321c772`](https://github.com/jrincayc/ucblogo-code/commit/f0ca245e5215f39de7e24252fd2b1946c321c772). — **3 pts**
- [x] Lock frozen snapshot [`7bb80bbda33063ef69383e5d5e4bff5957c72b7f`](https://github.com/jrincayc/ucblogo-code/commit/7bb80bbda33063ef69383e5d5e4bff5957c72b7f) and the 512-commit inventory. — **3 pts**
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
  - Live status: [upstream PR 289](https://github.com/jrincayc/ucblogo-code/pull/289) is open, mergeable, and CI-green. **Waiting for upstream review and merge.**
  - Completion rule: retain the unchecked state and 13 points until upstream records the merge.
  - Review question: can wx smoke run reproducibly on CI with reviewable images and approved baselines?
  - Merge gate: all stages and baselines pass; generated stage PNGs/mismatch diagnostics are uploaded as stable artifacts; startup, acknowledgement, capture, completion, and process exit remain distinguishable.
- [ ] **PR 3 - Python native-result grader pilot**: replace weak native result grading with a Python 3 standard-library grader. — **8 pts**
  - Live status: [upstream PR 291](https://github.com/jrincayc/ucblogo-code/pull/291) is open and marked ready for review at head [`50f2ee9`](https://github.com/jrincayc/ucblogo-code/commit/50f2ee98d0e228a4be17789b47599f5f657d367c) with green [CI run 47872337453](https://github.com/jrincayc/ucblogo-code/actions/runs/47872337453) (25/25 grader unit tests, 94/94 UnitTests). **Waiting for upstream review and the Python-policy decision.**
  - Review question: can native wx/Unix CI retain individual-result grading with Python 3 and no third-party package?
  - Merge gate: positive/negative grader tests pass, native builds remain green, and upstream disposition records whether Python is accepted.
- [ ] **PR 3.5 - POSIX termios portability fix**: restore `HAVE_TERMIOS_H`/`HAVE_TERMIO_H` terminal-state branches in `term.c`, correcting the no-wx regression introduced by merged [PR 213](https://github.com/jrincayc/ucblogo-code/pull/213). — **3 pts**
  - Live status: [upstream PR 293](https://github.com/jrincayc/ucblogo-code/pull/293) is open and marked ready for review, standalone on master at head [`ee9b4a3`](https://github.com/jrincayc/ucblogo-code/commit/ee9b4a3871e3f8847ebca15a9f18fa46df938f15) with green [CI run 47982119223](https://github.com/jrincayc/ucblogo-code/actions/runs/47982119223) and an independent QA PASS (2026-12-08). Tracked by [NCR 39](https://github.com/n1ywb-1/ucblogo-copilot/issues/39). **Waiting for upstream review.**
  - Review question: can the no-wx terminal backend compile and operate with POSIX termios where available while retaining the legacy `termio.h` fallback and preserving the Win32/`sgtty` cleanup?
  - Merge gate: the diff stays `term.c`-only; Ubuntu no-wx and wx builds are green with 94/94 individually graded results; [PR 292](https://github.com/jrincayc/ucblogo-code/pull/292) is unblocked.
- [ ] **PR 4 - Terminal objects CI**: add an objects-enabled Unix terminal unit-test job. — **5 pts**
  - Live status: [upstream PR 292](https://github.com/jrincayc/ucblogo-code/pull/292) is open and marked ready for review at restacked head [`4a0aaf7`](https://github.com/jrincayc/ucblogo-code/commit/4a0aaf72f5690cb278fc5119cdba4d700e4ea28d) (stacked on PR 291 plus the PR 3.5 fix, with Ubuntu `HAVE_TERMIOS_H`/`HAVE_TERMIO_H` configure assertions) and green [CI run 47978177986](https://github.com/jrincayc/ucblogo-code/actions/runs/47978177986); independent QA PASS (2026-12-08). **Waiting for upstream review.**
  - Review question: can terminal objects CI grade the complete suite individually?
  - Merge gate: fresh build, individual report, literal `<&>` output, and existing wx CI are green.
- [ ] **PR 5 - Terminal no-objects CI**: add setup-valid no-objects suite invocation. — **5 pts**
  - Live status: [upstream PR 295](https://github.com/jrincayc/ucblogo-code/pull/295) opened as a draft 2026-12-08 at head [`be98c21`](https://github.com/jrincayc/ucblogo-code/commit/be98c211b55f0cef3528439a21560ae93527d615); QA, live CI assessment, and restack pending.
  - Review question: can no-objects CI skip OOP by capability and distinguish setup failure from test failure?
  - Merge gate: no `unknown kindof`, all loaded tests are `Ok`, and earlier jobs remain green.
- [ ] **PR 6 - Native PTY smoke CI**: add Python PTY charmode, termios, prompt, Ctrl-C, and redirected-stdio coverage. — **8 pts**
  - Live status: [upstream PR 296](https://github.com/jrincayc/ucblogo-code/pull/296) opened as a draft 2026-12-08 at head [`3295a46`](https://github.com/jrincayc/ucblogo-code/commit/3295a46c2acb9bc0c416a5ea2e1f3252fcc38019); QA, live CI assessment, and restack pending.
  - Review question: can PTY smoke prove behavior independently of aggregate process success?
  - Merge gate: the approved setup-valid checks pass and setup/report failures cannot be graded as passes.
- [ ] **PR 7 - ASAN terminal CI**: add objects/no-objects terminal ASAN jobs. — **8 pts**
  - Live status: [upstream PR 297](https://github.com/jrincayc/ucblogo-code/pull/297) opened as a draft 2026-12-08 at head [`4b7d8ae`](https://github.com/jrincayc/ucblogo-code/commit/4b7d8aec63ef4efe985e2ba534bf999e9b35902a); its ASAN gate is intentionally red on the documented `mem.c:614` defect; QA and restack pending.
  - Review question: can terminal ASAN jobs catch sanitizer/crash failures and grade units individually?
  - Merge gate: target/status assertions pass and sanitizer/crash failures remain nonzero.
- [ ] **PR 8 - ASAN wx CI**: add wx ASAN unit/smoke coverage. — **8 pts**
  - Live status: [upstream PR 298](https://github.com/jrincayc/ucblogo-code/pull/298) opened as a draft 2026-12-08 at head [`2148479`](https://github.com/jrincayc/ucblogo-code/commit/21484790119bb78ef5ed65765e302f9a31945298); same expected-red `mem.c:614` gate; QA and restack pending.
  - Review question: can wx ASAN smoke fail on sanitizer/crash evidence while preserving normal wx CI?
  - Merge gate: ASAN unit/smoke reports are green and normal native CI remains green.
- [ ] **PR 9 - Expanded native suite tranche**: add a setup-valid native unit suite tranche without implementation behavior. — **13 pts**
  - Live status: [upstream PR 299](https://github.com/jrincayc/ucblogo-code/pull/299) opened as a draft 2026-12-08 at head [`3900f12`](https://github.com/jrincayc/ucblogo-code/commit/3900f1228b7eb5e982f0734e9b74f22c8c8efefb); QA, live CI assessment, and restack pending.
  - Review question: which native cases can be added as one green, reviewable suite tranche?
  - Merge gate: every candidate is individually green on approved native terminal/wx targets and implementation defects are moved to later Phase 2 PRs.

### Phase 2 - Legacy bug fixes

- [x] **PR 2 - Makehelp ASAN red/green fix**: record failing/normal-build evidence and merge the narrow fixed-help-index correction upstream. — **5 pts**
  - Completion evidence: [upstream PR 290](https://github.com/jrincayc/ucblogo-code/pull/290) merged at 2026-12-07 01:08:53 UTC as [merge commit `24cb7201928635cebcec4aee1833e1f5212e83a0`](https://github.com/jrincayc/ucblogo-code/commit/24cb7201928635cebcec4aee1833e1f5212e83a0); required CI passed.
  - Revision note: the upstream owner changed the live patch after the retained 2026-12-06 local QA snapshot. The merged PR is the authoritative upstream scope; the original 1024-byte plan was not merged unchanged.
  - Scope note: the merged PR does not contain the planned ASAN fixture. The 100/100 ASAN red and normal-build green evidence remains in the host [release retrospective](../reports/wasm-pr2-release-retrospective-2026-12-06.md); any separately committed fixture requires a new approved PR.
  - Review question: can the fixed-buffer overflow be proven under ASAN and fixed by changing only the bounds?
  - Merge gate reached: the upstream merge changed only `makehelp.c`, and the retained external evidence records the red/green comparison. No unrelated suite/CI/GC/cleanup hunk was merged.
- [ ] **Conditional native null-reader-prompt fix**: establish a complete null-safe reader contract only if current master has a native crashing caller. — **Deferred**
  - Snapshot evidence: [`e71059a65cad8ae21d62926ce1c6838a1c0e537f`](https://github.com/jrincayc/ucblogo-code/commit/e71059a65cad8ae21d62926ce1c6838a1c0e537f) changes one prompt-print dereference, but leaves earlier `strcmp(prompt, "RW")`/`strcmp(prompt, "RAW")` and later `*prompt` use unguarded. The demonstrated null caller is snapshot Web code.
  - Status: not a mergeable Phase 2 fix. A setup-valid current-master native red case can keep it in Phase 2; otherwise the complete contract belongs to PR 4.8.
- [ ] **Additional bug-fix PRs**: add none until another candidate has setup-valid red evidence and an independent review question. — **Deferred**

### Phase 3 - General legacy improvements

- [ ] **PR 3.1 - unused member-predicate state**: remove unused `val` state from `memberp_help`. — **3 pts**
- [ ] **PR 3.2 - native `srandom` ABI**: align seed conversion and function-result handling. — **3 pts**
- [ ] **PR 3.3 - native parser prompt handling**: superseded by the conditional Phase 2/PR 4.8 reader-contract decision; it is not a Phase 3 improvement. — **Deferred**
- [ ] **PR 3.4 - POSIX terminal state calls**: preserve cooked/CBREAK restoration with `termios`. — **5 pts**
  - Supersession note: the corrective Phase 1 [PR 3.5 / upstream PR 293](https://github.com/jrincayc/ucblogo-code/pull/293) restores the termios/termio split in `term.c`. Reassess this item's remaining scope against the merged PR 293 before implementation; points are unchanged until upstream disposition.
- [ ] **PR 3.5 - silent native build rules**: enable quiet recipes with `V=1` fallback. — **3 pts**

### Phase 4 - Shared C, build, and native/Web compatibility

- [ ] **PR 4.1 - master/native overlap**: reconcile only actual master/native conflict hunks. — **5 pts**
- [ ] **PR 4.2 - native-safe Autotools/source selection**: isolate native build-object selection. — **5 pts**
- [ ] **PR 4.3 - shared target/backend guards**: add native no-op target guard declarations. — **5 pts**
- [ ] **PR 4.4 - minimum Emscripten skeleton**: compile/link a pinned 4.0.5 browser/Node foundation. — **8 pts**
- [ ] **PR 4.5 - NODE/HTML data contract**: represent HTML-string identity without native output changes. — **8 pts**
- [ ] **PR 4.6 - GC stack/lifetime compatibility**: stabilize native/Wasm stack roots and reserve-tank behavior. — **13 pts**
- [ ] **PR 4.7 - evaluator/control-flow guard**: preserve native evaluator behavior with a narrow guard. — **8 pts**
- [ ] **PR 4.8 - parser/input contract**: share complete prompt/EOF reader behavior without async browser input, including every nullable-prompt dereference only when the nullable contract is approved. — **5 pts**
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

The forecast remains sequential: one week per phase and no overlap. Actual work
has one recorded exception: [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290)
completed Phase 2 before [PR 289](https://github.com/jrincayc/ucblogo-code/pull/289)
completed Phase 1. Later phases still require maintainer approval and a
confirmed start date.

```mermaid
gantt
  title WASM Upstream Integration - PR-Estimated Sequential Phases
  dateFormat YYYY-MM-DD
  axisFormat %b %d

  section Completed
  Phase 0 - Audit (79 pts) :done, p0, 2026-11-30, 7d
  Phase 2 - Legacy bug fixes (5 pts) :done, p2actual, 2026-12-07, 1d

  section Proposed
  Phase 1 - Test/CI/CD (71 pts) :p1, 2026-12-07, 7d
  Phase 3 - General improvements (19 pts) :p3, 2026-12-21, 7d
  Phase 4 - Shared C/build compatibility (83 pts) :p4, 2026-12-28, 7d
  Phase 5 - WASM skeleton (79 pts) :p5, 2027-01-04, 7d
  Phase 6 - Browser experience (86 pts) :p6, 2027-01-11, 7d
  Phase 7 - Tooling/PWA/deployment (78 pts) :p7, 2027-01-18, 7d
  Phase 8 - Docs/cleanup (44 pts) :p8, 2027-01-25, 7d
```

## Burndown Chart

The baseline is 544 estimated Fibonacci points, including the corrective
Phase 1 PR 3.5 insertion. Phase 0 reduced that to 465, and the out-of-order
PR 290 merge reduced the current actual remaining work to 460. Later values
are projections after the named milestone.

```mermaid
xychart-beta
  title "WASM upstream integration PR burndown"
  x-axis ["Baseline", "P0", "Current", "P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
  y-axis "Points remaining" 0 --> 544
  line [544, 465, 460, 389, 389, 370, 287, 208, 122, 44, 0]
```

| Milestone | Points remaining | Points completed |
| --- | ---: | ---: |
| Baseline | 544 | 0 |
| End of Phase 0 | 465 | 79 |
| Current: PR 290 merged | 460 | 84 |
| Projected end of Phase 1 | 389 | 155 |
| End of Phase 2 | 389 | 155 |
| End of Phase 3 | 370 | 174 |
| End of Phase 4 | 287 | 257 |
| End of Phase 5 | 208 | 336 |
| End of Phase 6 | 122 | 422 |
| End of Phase 7 | 44 | 500 |
| End of Phase 8 | 0 | 544 |

## Approval Gates

Do not advance past a gate until the maintainer records explicit approval.

1. Review and merge [PR 289](https://github.com/jrincayc/ucblogo-code/pull/289) to resolve the PR 1 wx/Pillow scope, CI-owned baselines, and native Python/Pillow decision.
2. **Completed:** [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290) merged as the upstream PR 2 makehelp scope. Its merged head is the authority; the original 1024-byte plan was not merged unchanged.
3. Approve PR 3 Python native-result grader scope and standard-library-only policy ([upstream PR 291](https://github.com/jrincayc/ucblogo-code/pull/291), ready for review).
4. Approve PR 3.5 and PR 4–9 continuation, ASAN scope, PTY scope, and expanded native suite scope. The PRs are open upstream ([#293](https://github.com/jrincayc/ucblogo-code/pull/293) and [#292](https://github.com/jrincayc/ucblogo-code/pull/292) ready for review; [#295](https://github.com/jrincayc/ucblogo-code/pull/295)–[#299](https://github.com/jrincayc/ucblogo-code/pull/299) drafts) as an owner-directed deviation; none is merge-ready before this gate and gate 3 resolve.
5. Approve repository move and generated-artifact policy.
6. Approve later shared C, WASM, browser, PWA, service-worker, deployment, and release scope.
7. Approve every push, PR, rebase, force-push, and integration-branch history operation separately.

## Stop Conditions

- Stop after planned PR 1, represented by [upstream PR 289](https://github.com/jrincayc/ucblogo-code/pull/289), until upstream records acceptance or rejection of native Python/Pillow tooling.
- Planned PR 2 is complete through merged [upstream PR 290](https://github.com/jrincayc/ucblogo-code/pull/290). Any subsequent makehelp fixture or scope change requires a separately approved PR.
- Stop after PR 3 for Python grader policy review if upstream approval is unresolved. The later PRs opened on 2026-12-07/08 (now partly marked ready for review) are a recorded owner-directed deviation from this stop; none is merge-ready pending that review.
- Stop for stale, ambiguous, or unverifiable refs and test artifacts.
- Stop for setup failures that cannot be distinguished from behavioral failures.
- Stop for bug-fix, test, or build PR scope containing an unrelated substantive semantic set.
- Stop for stale build, generated, browser, service-worker, or runtime state.
- Stop for unexplained raw-diff hunks or commits in the stated scope.

## Progress Update Rules

- Add repository evidence before checking a PR task.
- Use hyperlinks for every GitHub-hosted reference: repositories, PRs, issues,
  commits, workflow runs, artifacts, and exact source/report locations.
- Before publishing generated content, search for and link verified related PRs,
  issues, commits, CI runs, predecessor/successor PRs, and fork/upstream copies.
  Do not infer a relationship that the evidence does not establish.
- Cross-link in both directions when the platform permits: PR descriptions
  should name related issues and commits, issues should name related PRs and
  commits, and tracker entries should link all of them.
- Link the exact PR, commit, command, report, or baseline that completed a task.
- Recalculate phase totals whenever a PR is added, removed, split, or merged.
- Record planned merge-order deviations explicitly and do not mark a PR merged
  until fresh GitHub evidence confirms it.
- Record every open implementation PR in the live upstream queue and label it
  **waiting for upstream merge** when that description is accurate.
- Keep an open PR unchecked; submission and passing CI do not complete points.
- Keep the frozen snapshot immutable and do not reconcile ongoing commits on `wasm`.

<!-- Co-authored by GitHub Copilot. Scope: WASM upstream integration PR-based tracker, including the 2026-12-08 Phase 1 PR 3.5 reconciliation and upstream PR-stack status update. Model: Claude Fable 5; reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs. -->
