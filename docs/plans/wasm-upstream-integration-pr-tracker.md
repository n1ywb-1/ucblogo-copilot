# WASM Upstream Integration PR Tracker

> **Status:** Phase 0 and Phase 2 are complete. Phase 1 PR 0 is merged as [upstream PR 212](https://github.com/jrincayc/ucblogo-code/pull/212), planned PR 2 is merged as [upstream PR 290](https://github.com/jrincayc/ucblogo-code/pull/290), and the frozen-snapshot audit found no additional legacy bug-fix PR. Phase 1 PR 3.5 is complete in master through [upstream PR 301](https://github.com/jrincayc/ucblogo-code/pull/301). PR 1.5 is now planned as the `.gitignore`-only repository-hygiene PR immediately after PR 1. The remaining Phase 1 stack uses the bottom-up draft workflow: upstream [PR 289](https://github.com/jrincayc/ucblogo-code/pull/289) is currently ready for upstream review and is the active bottom PR; higher PRs stay in draft or otherwise unpromoted until they become the next bottom PR after restacking. Phases 3–8 are replanned below against those exact as-built dependencies.
>
> **Python disposition and stack workflow:** PR 1 is the forgiveness-first native Python/Pillow wx smoke pilot. Upstream [PR 289](https://github.com/jrincayc/ucblogo-code/pull/289) is the decision gate. Merged [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290) does not demonstrate approval of native Python/Pillow. Later native PRs remain behind the bottom-PR merge and restack cycle; none is merge-ready until the upstream Python/Pillow disposition and its predecessor merge gates resolve. Wasm-only tooling may use JavaScript/Node.

**As of:** 2026-12-11 14:59 UTC

| Field | Value |
| --- | --- |
| Integration target | [jrincayc/ucblogo-code:master](https://github.com/jrincayc/ucblogo-code) |
| Frozen source snapshot | [`7bb80bbda33063ef69383e5d5e4bff5957c72b7f`](https://github.com/jrincayc/ucblogo-code/commit/7bb80bbda33063ef69383e5d5e4bff5957c72b7f) |
| Phase 0 master baseline | [`9759803a0c0af198a1937c04014b0ee2339ffab5`](https://github.com/jrincayc/ucblogo-code/commit/9759803a0c0af198a1937c04014b0ee2339ffab5) |
| Current master baseline | [`003cc461d29195cf6b529d4a68e34ee171c25830`](https://github.com/jrincayc/ucblogo-code/commit/003cc461d29195cf6b529d4a68e34ee171c25830) (includes merged [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290), [PR 301](https://github.com/jrincayc/ucblogo-code/pull/301), and [PR 212](https://github.com/jrincayc/ucblogo-code/pull/212)) |
| Merge base | [`f0ca245e5215f39de7e24252fd2b1946c321c772`](https://github.com/jrincayc/ucblogo-code/commit/f0ca245e5215f39de7e24252fd2b1946c321c772) |
| Overall progress | 100 of 548 estimated Fibonacci points complete |
| Remaining | 448 estimated Fibonacci points |
| Open upstream queue | 8 live PRs in the ordered stack: [#289](https://github.com/jrincayc/ucblogo-code/pull/289) is the active bottom PR ready for upstream review; higher PRs remain behind the restack cycle and [#295](https://github.com/jrincayc/ucblogo-code/pull/295)–[#299](https://github.com/jrincayc/ucblogo-code/pull/299) remain drafts. Planned PR 1.5 is not yet a live upstream PR. |
| Authorization boundary | This tracker does not authorize any further branch operation, implementation, rebase, commit, PR, push, release, or deployment |

## PR sequence

PR numbers are implementation order, not upstream PR numbers.

| Order | Phase | PR | Estimate |
| ---: | --- | --- | ---: |
| ~~0~~ | ~~1~~ | ~~Address Sanitizer integration~~ | ~~13~~ |
| 1 | 1 | wx smoke and CI-owned visual baselines | 13 |
| 1.5 | 1 | Python cache/temp `.gitignore` hygiene | 1 |
| ~~2~~ | ~~2~~ | ~~makehelp ASAN red/green fix~~ | ~~5~~ |
| 3 | 1 | Python native-result grader pilot | 8 |
| ~~3.5~~ | ~~1~~ | ~~POSIX termios portability fix~~ | ~~3~~ |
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
| [jrincayc/ucblogo-code#289](https://github.com/jrincayc/ucblogo-code/pull/289) | Phase 1 PR 1: native wx smoke and CI-owned visual baselines. | **READY FOR UPSTREAM REVIEW — ACTIVE BOTTOM PR** | Open, mergeable/`CLEAN`, head [`ab28a828b491668970bf53669329fab63dcc7d88`](https://github.com/jrincayc/ucblogo-code/commit/ab28a828b491668970bf53669329fab63dcc7d88); review must decide the native Python/Pillow policy. | [Reviewed fork PR 2](https://github.com/n1ywb-1/ucblogo-code/pull/2); [resolved body-omission NCR](../quality/non-conformance-register.md#ncr-2026-12-06-001--upstream-pr-289-omitted-reviewed-fork-pr-2-screenshots-and-maintainer-prose). |
| [jrincayc/ucblogo-code#291](https://github.com/jrincayc/ucblogo-code/pull/291) | Phase 1 PR 3: Python native-result grader and grader tests. | **DRAFT POLICY — HIGHER STACK PR** | Open; the prior live snapshot recorded this PR as ready for review. Under the revised workflow it remains unpromoted while it waits behind PR 289 and upstream restacking. Current head [`5b44384736808dd365d162671dca2384b31922d4`](https://github.com/jrincayc/ucblogo-code/commit/5b44384736808dd365d162671dca2384b31922d4); upstream Python policy remains unresolved. This tracker does not mutate PR state. | [Fork PR 4](https://github.com/n1ywb-1/ucblogo-code/pull/4); [PR 289 policy gate](https://github.com/jrincayc/ucblogo-code/pull/289). |
| [jrincayc/ucblogo-code#292](https://github.com/jrincayc/ucblogo-code/pull/292) | Phase 1 PR 4: terminal objects CI. | **DRAFT POLICY — HIGHER STACK PR** | Open; the prior live snapshot recorded this PR as ready for review. Under the revised workflow it remains unpromoted while it waits behind PR 291 and upstream restacking. Restacked head [`1bdeb3013d0b514fb9ab9ce50ab6408b4dd9bc9a`](https://github.com/jrincayc/ucblogo-code/commit/1bdeb3013d0b514fb9ab9ce50ab6408b4dd9bc9a), stacked on PR 291; no termios commit or PR 293 dependency remains. This tracker does not mutate PR state. | [Fork PR 5](https://github.com/n1ywb-1/ucblogo-code/pull/5); [merged PR 301](https://github.com/jrincayc/ucblogo-code/pull/301); [NCR 39](https://github.com/n1ywb-1/ucblogo-copilot/issues/39). |
| [jrincayc/ucblogo-code#295](https://github.com/jrincayc/ucblogo-code/pull/295) | Phase 1 PR 5: terminal no-objects CI. | **DRAFT — WAITING FOR UPSTREAM REVIEW** | Open draft, mergeable/`CLEAN`, current head [`eee0de0dcc1599d379d3d5090a4ac10afc53d629`](https://github.com/jrincayc/ucblogo-code/commit/eee0de0dcc1599d379d3d5090a4ac10afc53d629). | [Fork PR 6](https://github.com/n1ywb-1/ucblogo-code/pull/6). |
| [jrincayc/ucblogo-code#296](https://github.com/jrincayc/ucblogo-code/pull/296) | Phase 1 PR 6: native PTY smoke. | **DRAFT — WAITING FOR UPSTREAM REVIEW** | Open draft, mergeable/`CLEAN`, current head [`66d4d5a557dea340eb6d05f65a695db941442a3f`](https://github.com/jrincayc/ucblogo-code/commit/66d4d5a557dea340eb6d05f65a695db941442a3f). | [Fork PR 7](https://github.com/n1ywb-1/ucblogo-code/pull/7). |
| [jrincayc/ucblogo-code#297](https://github.com/jrincayc/ucblogo-code/pull/297) | Phase 1 PR 7: terminal objects/no-objects ASAN CI. | **DRAFT — WAITING FOR UPSTREAM REVIEW** | Open draft, mergeable/`CLEAN`, restacked head [`2a4ae00686b6af2987c49db4b5de6af4036a1e1c`](https://github.com/jrincayc/ucblogo-code/commit/2a4ae00686b6af2987c49db4b5de6af4036a1e1c) on corrected PR 212; live [CI run 48460329820](https://github.com/jrincayc/ucblogo-code/actions/runs/48460329820) passed. | [Fork PR 8](https://github.com/n1ywb-1/ucblogo-code/pull/8); [ASAN restack plan](./asan-pr212-pointer-fix-restack.md). |
| [jrincayc/ucblogo-code#298](https://github.com/jrincayc/ucblogo-code/pull/298) | Phase 1 PR 8: wx ASAN unit-test CI. | **DRAFT — WAITING FOR UPSTREAM REVIEW** | Open draft, mergeable/`CLEAN`, restacked head [`1a5d1f77dfb409d1033a7ea46b8b2884a5b1254`](https://github.com/jrincayc/ucblogo-code/commit/1a5d1f77dfb409d1033a7ea46b8b2884a5b1254) after corrected PR 297; live [CI run 48460331811](https://github.com/jrincayc/ucblogo-code/actions/runs/48460331811) passed. | [Fork PR 9](https://github.com/n1ywb-1/ucblogo-code/pull/9); [ASAN restack plan](./asan-pr212-pointer-fix-restack.md). |
| [jrincayc/ucblogo-code#299](https://github.com/jrincayc/ucblogo-code/pull/299) | Phase 1 PR 9: expanded native literal I/O suite. | **DRAFT — WAITING FOR UPSTREAM REVIEW** | Open draft, mergeable/`CLEAN`, restacked head [`d625986bf36863f1151f0d9b0533f8d54bea8687`](https://github.com/jrincayc/ucblogo-code/commit/d625986bf36863f1151f0d9b0533f8d54bea8687) after corrected PR 298; live [CI run 48460336868](https://github.com/jrincayc/ucblogo-code/actions/runs/48460336868) passed. | [Fork PR 10](https://github.com/n1ywb-1/ucblogo-code/pull/10); [ASAN restack plan](./asan-pr212-pointer-fix-restack.md). |

### Merged integration PRs

| Upstream PR | Short summary | Workflow status | Merge evidence | Related links |
| --- | --- | --- | --- | --- |
| [jrincayc/ucblogo-code#212](https://github.com/jrincayc/ucblogo-code/pull/212) | Phase 1 PR 0: Address Sanitizer integration; incorporates closed [PR 283](https://github.com/jrincayc/ucblogo-code/pull/283). | **MERGED** | Merged at 2026-12-11 03:56:24 UTC as [`003cc461d29195cf6b529d4a68e34ee171c25830`](https://github.com/jrincayc/ucblogo-code/commit/003cc461d29195cf6b529d4a68e34ee171c25830); the required CI check passed. | [Merged head](https://github.com/jrincayc/ucblogo-code/commit/3457b5864c5dbb90a2e46bbeee138ae3487af50b); [upstream CI job](https://github.com/jrincayc/ucblogo-code/actions/runs/48697830439/job/149689494819); [incorporated PR 283](https://github.com/jrincayc/ucblogo-code/pull/283); [pointer-restack plan](./asan-pr212-pointer-fix-restack.md). |
| [jrincayc/ucblogo-code#290](https://github.com/jrincayc/ucblogo-code/pull/290) | Phase 2 PR 2: fixes makehelp fixed-buffer overflow with a narrow `makehelp.c` change. | **MERGED** | Merged at 2026-12-07 01:08:53 UTC as [`24cb7201928635cebcec4aee1833e1f5212e83a0`](https://github.com/jrincayc/ucblogo-code/commit/24cb7201928635cebcec4aee1833e1f5212e83a0); required CI passed. | [Merged head](https://github.com/jrincayc/ucblogo-code/commit/eef2553c0d75bcc3cca07b8594b463b6255122f3); [upstream CI run](https://github.com/jrincayc/ucblogo-code/actions/runs/47720526536); [NCR #20](https://github.com/n1ywb-1/ucblogo-copilot/issues/20); [NCR #21](https://github.com/n1ywb-1/ucblogo-copilot/issues/21); [release retrospective](../reports/wasm-pr2-release-retrospective-2026-12-06.md). |
| [jrincayc/ucblogo-code#301](https://github.com/jrincayc/ucblogo-code/pull/301) | Phase 1 PR 3.5: restores the POSIX termios terminal-state split. | **MERGED** | Merged at 2026-12-10 03:51 UTC as [`46691a10f38a7598a6df77ed00c0b1a89c6eea76`](https://github.com/jrincayc/ucblogo-code/commit/46691a10f38a7598a6df77ed00c0b1a89c6eea76); merge CI passed. | [Merged head](https://github.com/jrincayc/ucblogo-code/commit/7eae8df4c5fcf71bbd28df9329d7ea175b0eb258); [NCR 39](https://github.com/n1ywb-1/ucblogo-copilot/issues/39). |

### Historical integration PRs

| Upstream PR | Short summary | Workflow status | Disposition | Related links |
| --- | --- | --- | --- | --- |
| [jrincayc/ucblogo-code#268](https://github.com/jrincayc/ucblogo-code/pull/268) | Original broad Web Edition/WASM-target submission. | **CLOSED — REJECTED, UNMERGED** | Not an active merge target; the frozen `wasm` snapshot is instead reconciled through the numbered incremental PR plan. | [Frozen snapshot](https://github.com/jrincayc/ucblogo-code/commit/7bb80bbda33063ef69383e5d5e4bff5957c72b7f); [integration plan](./wasm-upstream-integration.md). |
| [jrincayc/ucblogo-code#269](https://github.com/jrincayc/ucblogo-code/pull/269) | Review artifact for legacy-file changes from the Web Edition work. | **CLOSED — UNMERGED REVIEW ARTIFACT** | Historical comparison only; not waiting for merge and not in the implementation sequence. | [Original Web PR 268](https://github.com/jrincayc/ucblogo-code/pull/268); [Phase 0 report](./wasm-upstream-phase-0-report.md). |
| [jrincayc/ucblogo-code#283](https://github.com/jrincayc/ucblogo-code/pull/283) | Focused ASAN fake-stack GC-root marking fix. | **CLOSED — INCORPORATED INTO PR 212** | Not waiting to merge separately; its work is carried by [PR 212](https://github.com/jrincayc/ucblogo-code/pull/212). | [Incorporating PR 212](https://github.com/jrincayc/ucblogo-code/pull/212); [closed head](https://github.com/jrincayc/ucblogo-code/commit/2e1ca7f731d4942d3edc1deff5cbd481975696e9). |
| [jrincayc/ucblogo-code#293](https://github.com/jrincayc/ucblogo-code/pull/293) | Closed Phase 1 PR 3.5 implementation PR. | **CLOSED — CHERRY-PICKED/EFFECTIVELY MERGED** | Upstream cherry-picked the `term.c` fix into master, so the closed PR contributes the implementation without a PR merge commit. [PR 301](https://github.com/jrincayc/ucblogo-code/pull/301) supplies the master merge-commit record. | [Master merge commit](https://github.com/jrincayc/ucblogo-code/commit/46691a10f38a7598a6df77ed00c0b1a89c6eea76); [restacked PR 292](https://github.com/jrincayc/ucblogo-code/pull/292). |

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
| 0 - Audit | Complete | 11 | 79 | 469 | None; the audit is complete |
| 1 - Test/CI/CD | Awaiting bottom-up upstream review | 11 | 85 | 384 | [PR 289](https://github.com/jrincayc/ucblogo-code/pull/289) is the active bottom PR and upstream Python/Pillow gate; PR 0 and PR 3.5 are complete, planned PR 1.5 follows PR 1, PR 291 and higher PRs remain behind the bottom-up restack cycle, and PR 5–9 remain drafts |
| 2 - Legacy bug fixes | Complete | 1 | 5 | 379 | [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290) merged upstream; the final frozen-snapshot audit found no additional Phase 2 PR |
| 3 - General legacy improvements | Blocked | 3 | 9 | 370 | Backward-compatibility and scope approval; merged PR 301 supplied the former terminal PR, and PR 4.8 owns parser/prompt work |
| 4 - Shared C/build compatibility | Blocked | 12 | 83 | 287 | Master overlap and build foundation approval |
| 5 - WebAssembly skeleton | Blocked | 11 | 79 | 208 | Shared/runtime prerequisites and Web scope |
| 6 - Browser experience | Blocked | 13 | 86 | 122 | Runtime/UI prerequisite and feature scope |
| 7 - Tooling/PWA/deployment | Blocked | 12 | 78 | 44 | Toolchain, PWA, deployment, and release policy |
| 8 - Docs/cleanup | Blocked | 9 | 44 | 0 | Final scope and convergence approval |
| **Total** | 100 complete, 448 remaining | **83** | **548** | 0 |  |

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

- [x] **PR 0 - Address Sanitizer integration**: integrate ASAN stack discovery, fake-stack GC-root marking, poisoned freed `NODE`s, debug diagnostics, and fake-stack coverage. — **13 pts**
  - Completion evidence: [upstream PR 212](https://github.com/jrincayc/ucblogo-code/pull/212) merged at 2026-12-11 03:56:24 UTC as [`003cc461`](https://github.com/jrincayc/ucblogo-code/commit/003cc461d29195cf6b529d4a68e34ee171c25830); the required [CI job](https://github.com/jrincayc/ucblogo-code/actions/runs/48697830439/job/149689494819) passed.
  - Scope: the merge adds ASAN instructions and GDB support, guarded ASAN/GC integration in eight upstream files, and fake-stack unit coverage. Normal builds retain the ASAN-only guards.
  - Related work: [PR 283](https://github.com/jrincayc/ucblogo-code/pull/283) is closed and incorporated, so it is not counted as a separate PR.
- [ ] **PR 1 - wx smoke and CI-owned visual baselines**: add the three-scene/five-stage Python/Pillow smoke and CI-owned PNG baselines. HTML-string/literal-markup coverage remains deferred. — **13 pts**
  - Live status: [upstream PR 289](https://github.com/jrincayc/ucblogo-code/pull/289) is open and mergeable at [`ab28a828`](https://github.com/jrincayc/ucblogo-code/commit/ab28a828b491668970bf53669329fab63dcc7d88). **Waiting for upstream review and merge.**
  - Completion rule: retain the unchecked state and 13 points until upstream records the merge.
  - Review question: can wx smoke run reproducibly on CI with reviewable images and approved baselines?
  - Merge gate: all stages and baselines pass; generated stage PNGs/mismatch diagnostics are uploaded as stable artifacts; startup, acknowledgement, capture, completion, and process exit remain distinguishable.
- [ ] **PR 1.5 - Python cache/temp `.gitignore` hygiene**: add only the standard Python bytecode, cache, test/coverage, local-environment, Jupyter, and PEP 582 ignore entries. — **1 pt**
  - Live status: **PLANNED — NO LIVE UPSTREAM PR**. It follows PR 1 in implementation order and is not a native Python/Pillow policy decision.
  - Scope: `.gitignore` only. Exclude generic framework, distribution/build, IDE, secret, and host-policy patterns unless separately approved.
  - Review question: do standard ignore patterns cover bytecode and local tool output without hiding Logo source or build artifacts?
  - Merge gate: representative Python commands leave no untracked bytecode/cache/coverage/environment paths; source and UCBLogo build outputs remain visible.
- [ ] **PR 3 - Python native-result grader pilot**: replace weak native result grading with a Python 3 standard-library grader. — **8 pts**
  - Live status: [upstream PR 291](https://github.com/jrincayc/ucblogo-code/pull/291) is open at [`5b443847`](https://github.com/jrincayc/ucblogo-code/commit/5b44384736808dd365d162671dca2384b31922d4). The prior live snapshot recorded it ready for review; under the revised workflow it remains higher in the stack and is unpromoted until PR 289 merges and restacking makes PR 291 the bottom PR. **Waiting for upstream Python-policy disposition and restacking.**
  - Review question: can native wx/Unix CI retain individual-result grading with Python 3 and no third-party package?
  - Merge gate: positive/negative grader tests pass, native builds remain green, and upstream disposition records whether Python is accepted.
- [x] **PR 3.5 - POSIX termios portability fix**: restore `HAVE_TERMIOS_H`/`HAVE_TERMIO_H` terminal-state branches in `term.c`, correcting the no-wx regression introduced by merged [PR 213](https://github.com/jrincayc/ucblogo-code/pull/213). — **3 pts**
  - Live status: complete in master. Upstream [PR 293](https://github.com/jrincayc/ucblogo-code/pull/293) was closed after the `term.c` fix was cherry-picked/effectively merged, while [PR 301](https://github.com/jrincayc/ucblogo-code/pull/301) supplies the master merge commit [`46691a10`](https://github.com/jrincayc/ucblogo-code/commit/46691a10f38a7598a6df77ed00c0b1a89c6eea76).
  - Review question: can the no-wx terminal backend compile and operate with POSIX termios where available while retaining the legacy `termio.h` fallback and preserving the Win32/`sgtty` cleanup?
  - Merge gate: the diff stays `term.c`-only; Ubuntu no-wx and wx builds are green with 94/94 individually graded results; [PR 292](https://github.com/jrincayc/ucblogo-code/pull/292) is unblocked.
- [ ] **PR 4 - Terminal objects CI**: add an objects-enabled Unix terminal unit-test job. — **5 pts**
  - Live status: [upstream PR 292](https://github.com/jrincayc/ucblogo-code/pull/292) is open at restacked head [`1bdeb30`](https://github.com/jrincayc/ucblogo-code/commit/1bdeb3013d0b514fb9ab9ce50ab6408b4dd9bc9a), based on PR 291 with no termios commit or PR 293 dependency. The prior live snapshot recorded it ready for review; under the revised workflow it remains higher in the stack until PR 289 and PR 291 merge and restacking make it the bottom PR. **Waiting for predecessor merges and restacking.**
  - Review question: can terminal objects CI grade the complete suite individually?
  - Merge gate: fresh build, individual report, literal `<&>` output, and existing wx CI are green.
- [ ] **PR 5 - Terminal no-objects CI**: add setup-valid no-objects suite invocation. — **5 pts**
  - Live status: [upstream PR 295](https://github.com/jrincayc/ucblogo-code/pull/295) is an open draft at head [`eee0de0`](https://github.com/jrincayc/ucblogo-code/commit/eee0de0dcc1599d379d3d5090a4ac10afc53d629). **Waiting for upstream review.**
  - Review question: can no-objects CI skip OOP by capability and distinguish setup failure from test failure?
  - Merge gate: no `unknown kindof`, all loaded tests are `Ok`, and earlier jobs remain green.
- [ ] **PR 6 - Native PTY smoke CI**: add Python PTY charmode, termios, prompt, Ctrl-C, and redirected-stdio coverage. — **8 pts**
  - Live status: [upstream PR 296](https://github.com/jrincayc/ucblogo-code/pull/296) is an open draft at head [`66d4d5a`](https://github.com/jrincayc/ucblogo-code/commit/66d4d5a557dea340eb6d05f65a695db941442a3f). **Waiting for upstream review.**
  - Review question: can PTY smoke prove behavior independently of aggregate process success?
  - Merge gate: the approved setup-valid checks pass and setup/report failures cannot be graded as passes.
- [ ] **PR 7 - ASAN terminal CI**: add objects/no-objects terminal ASAN jobs. — **8 pts**
  - Live status: [upstream PR 297](https://github.com/jrincayc/ucblogo-code/pull/297) is an open draft at corrected head [`2a4ae00`](https://github.com/jrincayc/ucblogo-code/commit/2a4ae00686b6af2987c49db4b5de6af4036a1e1c); [CI run 48460329820](https://github.com/jrincayc/ucblogo-code/actions/runs/48460329820) passed. **Waiting for upstream review.**
  - Review question: can terminal ASAN jobs catch sanitizer/crash failures and grade units individually?
  - Merge gate: target/status assertions pass and sanitizer/crash failures remain nonzero.
- [ ] **PR 8 - ASAN wx CI**: add wx ASAN unit/smoke coverage. — **8 pts**
  - Live status: [upstream PR 298](https://github.com/jrincayc/ucblogo-code/pull/298) is an open draft at corrected head [`1a5d1f7`](https://github.com/jrincayc/ucblogo-code/commit/1a5d1f77dfb409d1033a7ea46b8b2884a5b1254); [CI run 48460331811](https://github.com/jrincayc/ucblogo-code/actions/runs/48460331811) passed. **Waiting for upstream review.**
  - Review question: can wx ASAN smoke fail on sanitizer/crash evidence while preserving normal wx CI?
  - Merge gate: ASAN unit/smoke reports are green and normal native CI remains green.
- [ ] **PR 9 - Expanded native suite tranche**: add a setup-valid native unit suite tranche without implementation behavior. — **13 pts**
  - Live status: [upstream PR 299](https://github.com/jrincayc/ucblogo-code/pull/299) is an open draft at corrected head [`d625986`](https://github.com/jrincayc/ucblogo-code/commit/d625986bf36863f1151f0d9b0533f8d54bea8687); [CI run 48460336868](https://github.com/jrincayc/ucblogo-code/actions/runs/48460336868) passed. **Waiting for upstream review.**
  - Review question: which native cases can be added as one green, reviewable suite tranche?
  - Merge gate: every candidate is individually green on approved native terminal/wx targets and implementation defects are moved to later Phase 2 PRs.

### Phase 2 - Legacy bug fixes

- [x] **PR 2 - Makehelp ASAN red/green fix**: record failing/normal-build evidence and merge the narrow fixed-help-index correction upstream. — **5 pts**
  - Completion evidence: [upstream PR 290](https://github.com/jrincayc/ucblogo-code/pull/290) merged at 2026-12-07 01:08:53 UTC as [merge commit `24cb7201928635cebcec4aee1833e1f5212e83a0`](https://github.com/jrincayc/ucblogo-code/commit/24cb7201928635cebcec4aee1833e1f5212e83a0); required CI passed.
  - Revision note: the upstream owner changed the live patch after the retained 2026-12-06 local QA snapshot. The merged PR is the authoritative upstream scope; the original 1024-byte plan was not merged unchanged.
  - Scope note: the merged PR does not contain the planned ASAN fixture. The 100/100 ASAN red and normal-build green evidence remains in the host [release retrospective](../reports/wasm-pr2-release-retrospective-2026-12-06.md); any separately committed fixture requires a new approved PR.
  - Review question: can the fixed-buffer overflow be proven under ASAN and fixed by changing only the bounds?
  - Merge gate reached: the upstream merge changed only `makehelp.c`, and the retained external evidence records the red/green comparison. No unrelated suite/CI/GC/cleanup hunk was merged.
  - **Phase 2 closure audit:** completed 2026-12-10. All fix-shaped snapshot C hunks were compared with current upstream master. No additional setup-valid legacy-native bug-fix PR remains. ASAN/GC work belongs to completed Phase 1 PR 0/[PR 212](https://github.com/jrincayc/ucblogo-code/pull/212), Web-origin reader fixes belong to PR 4.8, and a newly discovered non-inventory defect requires explicit Phase 2 reopening.

### Phase 3 - General legacy improvements

- [ ] **PR 3.1 - unused member-predicate state**: remove unused `val` state from `memberp_help`. — **3 pts**
- [ ] **PR 3.2 - native `srandom` ABI**: align seed conversion and function-result handling. — **3 pts**
- [ ] **PR 3.3 - silent native build rules**: enable quiet recipes with `V=1` fallback. — **3 pts**

As-built disposition: the planned POSIX terminal-header split is complete in master.
[PR 293](https://github.com/jrincayc/ucblogo-code/pull/293) was closed after upstream cherry-picked/effectively merged
the fix, and [PR 301](https://github.com/jrincayc/ucblogo-code/pull/301) supplies the master merge-commit record.
Former PR 3.4 is removed and its 5 points are no longer in
the remaining baseline. The original parser/prompt candidate remains owned by
PR 4.8 rather than being recounted.

### Phase 4 - Shared C, build, and native/Web compatibility

- [ ] **PR 4.1 - master/native overlap**: reconcile only actual master/native conflict hunks. — **5 pts**
- [ ] **PR 4.2 - native-safe Autotools/source selection**: isolate native build-object selection and add only `.gitignore` paths owned by this build foundation. — **5 pts**
- [ ] **PR 4.3 - shared target/backend guards**: add native no-op target guard declarations. — **5 pts**
- [ ] **PR 4.4 - minimum Emscripten skeleton**: compile/link the established 4.0.5 browser/Node foundation. — **8 pts**
- [ ] **PR 4.5 - NODE/HTML data contract**: represent HTML-string identity without native output changes. — **8 pts**
- [ ] **PR 4.6 - remaining GC stack/lifetime compatibility**: after [PR 212](https://github.com/jrincayc/ucblogo-code/pull/212), carry only the nonduplicated GC/reserve-tank delta. — **13 pts**
- [ ] **PR 4.7 - evaluator/control-flow guard**: preserve native evaluator behavior with a narrow guard. — **8 pts**
- [ ] **PR 4.8 - parser/input contract**: share complete prompt/EOF reader behavior without async browser input, including every nullable-prompt dereference only when the nullable contract is approved. — **5 pts**
- [ ] **PR 4.9 - file/line-key I/O**: preserve native/wx stream precedence and `keyp` behavior. — **5 pts**
- [ ] **PR 4.10 - terminal-neutral printing**: preserve literal native/wx printing contracts. — **5 pts**
- [ ] **PR 4.11 - terminal/no-graphics backend**: preserve terminal state and no-graphics builds. — **8 pts**
- [ ] **PR 4.12 - shared graphics contract**: add a platform-neutral graphics contract without SVG/DOM behavior. — **8 pts**

### Phase 5 - Minimal WebAssembly skeleton

- [ ] **PR 5.1 - browser/Node build profiles**: compile browser and Node Wasm separately on the established 4.0.5 baseline. — **8 pts**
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
- [ ] **PR 7.2 - Emscripten SDK pin review**: revalidate 4.0.5; upgrade only with separately approved evidence. — **8 pts**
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
- [ ] **PR 8.8 - generated-artifact policy**: reconcile owned rebuildable outputs without importing host-only `.gitignore` exclusions. — **5 pts**
- [ ] **PR 8.9 - final convergence audit**: compare stated scope with the full cumulative diff and ledger. — **8 pts**

## Gantt Chart

The forecast is condensed: completed audit and PR work is shown as one stream,
with no separate Phase 2 execution lane. [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290)
is one completed out-of-phase PR within the combined Phase 1/2 work. Later
phases still require maintainer approval and a confirmed start date.

```mermaid
gantt
  title WASM Upstream Integration - PR-Estimated Sequential Phases
  dateFormat YYYY-MM-DD
  axisFormat %b %d

  section Completed
  Phase 0 - Audit (79 pts) :done, p0, 2026-11-30, 7d
  Phase 1/2 completed PRs (21 pts) :done, p1p2actual, 2026-12-07, 5d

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

The baseline is 548 estimated Fibonacci points, including the completed
Phase 1 PR 0 insertion, the corrective
Phase 1 PR 3.5 insertion and excluding both the withdrawn parser PR 3.3 and the
superseded terminal PR 3.4. Phase 0 reduced that to 469, and the merged PR 212,
PR 290, and PR 301 reduced the current actual remaining work to 448. A separate
Phase 2 milestone is not used in the condensed burndown. Later values
are projections after the named milestone.

```mermaid
xychart-beta
  title "WASM upstream integration PR burndown"
  x-axis ["Baseline", "P0", "Current", "P1", "P3", "P4", "P5", "P6", "P7", "P8"]
  y-axis "Points remaining" 0 --> 548
  line [548, 469, 448, 379, 370, 287, 208, 122, 44, 0]
```

| Milestone | Points remaining | Points completed |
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

1. The maintainer reviews the stack, gives final review and approval to bottom [PR 289](https://github.com/jrincayc/ucblogo-code/pull/289), and asks for upstream review. Upstream merge resolves the PR 1 wx/Pillow scope, CI-owned baselines, and native Python/Pillow decision.
2. **Completed:** [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290) merged as the upstream PR 2 makehelp scope. Its merged head is the authority; the original 1024-byte plan was not merged unchanged.
3. After PR 289 merges, restack the remaining PRs. Review the restacked stack and approve [upstream PR 291](https://github.com/jrincayc/ucblogo-code/pull/291) for the PR 3 Python native-result grader scope before it is marked ready and sent for upstream review.
   Planned PR 1.5 remains `.gitignore`-only and may be submitted/restacked independently without changing the native Python/Pillow policy decision.
4. Record PR 0 complete through merged [PR 212](https://github.com/jrincayc/ucblogo-code/pull/212) and PR 3.5 complete through merged [PR 301](https://github.com/jrincayc/ucblogo-code/pull/301). After each predecessor merge, restack and approve one new bottom PR at a time for PR 4–9, ASAN CI scope, PTY scope, and expanded native suite scope. No higher PR becomes ready before it reaches the bottom position.
5. Approve repository move and generated-artifact policy.
6. Approve later shared C, WASM, browser, PWA, service-worker, deployment, and release scope.
7. Approve every push, PR, rebase, force-push, and integration-branch history operation separately.

## Stop Conditions

- Stop a higher PR from becoming ready or merge-ready until the lower PR(s) merge and the higher PR is restacked to the bottom position.
- Stop after planned PR 1, represented by [upstream PR 289](https://github.com/jrincayc/ucblogo-code/pull/289), until upstream records acceptance or rejection of native Python/Pillow tooling.
- Stop a planned or live PR 1.5 if its diff leaves `.gitignore`, hides tracked source/UCBLogo build output, or imports generic framework, distribution/build, IDE, secret, or host-only policy exclusions without separate approval.
- Planned PR 2 is complete through merged [upstream PR 290](https://github.com/jrincayc/ucblogo-code/pull/290). Any subsequent makehelp fixture or scope change requires a separately approved PR.
- Stop after PR 3 for Python grader policy review if upstream approval is unresolved. Later PRs remain drafted or unpromoted pending the bottom-up restack cycle and upstream disposition.
- Stop for stale, ambiguous, or unverifiable refs and test artifacts.
- Stop for setup failures that cannot be distinguished from behavioral failures.
- Stop for bug-fix, test, or build PR scope containing an unrelated substantive semantic set.
- Stop for stale build, generated, browser, service-worker, or runtime state.
- Stop for unexplained raw-diff hunks or commits in the stated scope.

## Progress Update Rules

- Whenever this PR tracker document is committed and pushed to GitHub, also
  update the GitHub tracker issue with the corresponding committed tracker
  state. Local commits alone or unpushed work shall not trigger the issue
  update. The issue update shall preserve the same evidence, totals, PR states,
  merge evidence, and progress status as the pushed tracker document.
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
- Keep all PRs draft or unpromoted above the active bottom PR. Record only
  the bottom PR as ready for upstream review after maintainer final approval.
- After a bottom PR merges, record merge evidence before restacking the higher
  PRs. Review the restacked stack and promote only the new bottom PR.
- Keep an open PR unchecked; submission and passing CI do not complete points.
- Keep the frozen snapshot immutable and do not reconcile ongoing commits on `wasm`.

<!-- Co-authored by GitHub Copilot. Scope: Phase 1 PR 0 tracker reconciliation. Model and reasoning-effort setting unavailable. Partial task elapsed: 3 minutes, measured from 2026-12-11T12:53:45Z through 2026-12-11T12:56:44Z. Energy (kWh) and CO2: unavailable. -->
