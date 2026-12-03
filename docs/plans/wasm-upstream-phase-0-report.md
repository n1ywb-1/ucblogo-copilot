# Phase 0 Report: Frozen WASM Snapshot Audit

> **Status:** Phase 0 evidence report. This report records audit evidence and approval gaps; it does not authorize implementation, a push, a pull request, or deployment.

## Refs

| Ref | SHA | Evidence |
| --- | --- | --- |
| Upstream master | `9759803a0c0af198a1937c04014b0ee2339ffab5` | `upstream/master` and `origin/master` matched at 2026-12-02 |
| Frozen snapshot | `7bb80bbda33063ef69383e5d5e4bff5957c72b7f` | `origin/wasm` matched at 2026-12-02 |
| Merge base | `f0ca245e5215f39de7e24252fd2b1946c321c772` | Common master/snapshot base |
| PR #283 | Closed by upstream; work incorporated into earlier approved ASAN upstream work and expected to merge | Head `2e1ca7f731d4942d3edc1deff5cbd481975696e9` |
| PR #268 | Rejected by upstream | Head `9fd9f6f6d5fdc5cde2d4522b8488063644011ec1` |

The integration source is `~/ucblogo-copilot/ucblogo-code`, not a separate `~/ucblogo-code` checkout. Master and snapshot audit work used detached worktrees derived from the submodule repository.

## Raw hunk inventory

Measured against `f0ca245e5215f39de7e24252fd2b1946c321c772..origin/wasm`:

- 512 snapshot commits
- 260 changed paths
- 230 added paths
- 30 modified paths
- 439 snapshot hunks
- 50,140 added lines and 164 deleted lines

Measured directly against `upstream/master..origin/wasm`:

- 265 changed paths
- 453 hunks

The master branch has seven changed paths since the merge base: `.github/workflows/cd.yaml`, `LogoFrame.h`, `README.md`, `inno/ucblogo.iss`, `makefile.msys`, `winbuild.sh`, and `wxTerminal.cpp`.

The raw inventories are retained outside the source tree:

- `/home/jeff/.copilot/session-state/d22ba92a-4805-4bbc-b69e-daa01230eeaa/files/wasm-phase0-submodule/snapshot-name-status.txt`
- `/home/jeff/.copilot/session-state/d22ba92a-4805-4bbc-b69e-daa01230eeaa/files/wasm-phase0-submodule/snapshot-numstat.txt`
- `/home/jeff/.copilot/session-state/d22ba92a-4805-4bbc-b69e-daa01230eeaa/files/wasm-phase0-submodule/snapshot.patch`
- `/home/jeff/.copilot/session-state/d22ba92a-4805-4bbc-b69e-daa01230eeaa/files/wasm-phase0-submodule/snapshot-hunk-index.txt`
- `/home/jeff/.copilot/session-state/d22ba92a-4805-4bbc-b69e-daa01230eeaa/files/wasm-phase0-submodule/direct.patch`
- `/home/jeff/.copilot/session-state/d22ba92a-4805-4bbc-b69e-daa01230eeaa/files/wasm-phase0-submodule/snapshot-log.txt`

The complete raw patch and hunk index account for every meaningful snapshot hunk. The category table below accounts for every snapshot path once.

## Path categories

| Category | Snapshot paths |
| --- | ---: |
| Host-wrapper tooling and Copilot/planning/docs | 141 |
| Tests | 50 |
| CI/CD, build, toolchain, and packaging | 17 |
| Shared/native C implementation | 20 |
| Web runtime, UI, bridge, graphics, and persistence | 16 |
| Graphics, assets, and demos | 13 |
| Documentation and help | 3 |

## Semantic-set ledger

The 260 changed paths and 439 hunk headers are now organized into primary semantic sets in [the semantic-set ledger](./wasm-upstream-semantic-sets.md).

Machine-readable coverage:

- [Path/hunk primary-set ledger](./wasm-upstream-semantic-sets/path-hunk-ledger.tsv): 260 path rows
- [Hunk header ledger](./wasm-upstream-semantic-sets/hunk-semantic-ledger.tsv): 439 hunk rows
- [Commit primary-set ledger](./wasm-upstream-semantic-sets/commit-semantic-ledger.tsv): 512 commit rows

The commit partition is heuristic and subject/touched-path based. All 512 commits now have a primary set. Mixed C/JS files such as `Makefile.am`, `main.c`, `pre.js`, `shell.html`, `graphics.c`, and `wrksp.c` have explicit secondary dependencies rather than unrelated hunk bundling.

Representative inseparable dependency sets include:

- `configure.ac`, `Makefile.am`, `package.json`, and npm scripts for the Web build.
- `shell.html`, `pre.js`, `storage-status.js`, `liblogo.js`, `logo-inspect.js`, and `webmain.c` for browser startup.
- `webterm.c`, `webgraphics.c`, `pre.js`, `shell.html`, and graphics tests for browser rendering.
- `mem.c`, `logo.h`, `globals.h`, `main.c`, and ASAN documentation for memory/GC work.
- `tests/native/wx_smoke.py`, wx baselines, and `tests/native/pty_terminal.py` for native smoke coverage.
- `manifest.json`, `workbox-config.js`, `deploy-web.yaml`, and generated HTML/Wasm/worker outputs for packaging/deployment.

## Dependency graph

The snapshot changes divide into these principal dependency chains:

1. **Native build chain:** `configure.ac` and `Makefile.am` select native or Web objects, C files, platform guards, and link inputs.
2. **C/ABI chain:** shared interpreter, evaluator, GC, parser, I/O, graphics, and terminal changes depend on `logo.h`, `globals.h`, NODE layout, and target guards.
3. **C/JS bridge:** `liblogo.js`, `pre.js`, `logo-inspect.js`, and exported C globals provide browser primitives and runtime access.
4. **Browser runtime:** `webmain.c`, `weblib.c`, `webterm.c`, `webgraphics.c`, and Asyncify lifecycle code depend on the Emscripten build profile.
5. **Browser UI:** `shell.html`, `pre.js`, settings, terminal/editor, persistence, and graphics controls share DOM and browser event contracts.
6. **Persistence:** `storage-status.js`, IDBFS, upload/download, and save/load paths depend on browser lifecycle readiness.
7. **Tests:** Logo suites, Node runner, TestCafe fixtures, native wx/PTy smoke, and CI result grading are separate targets with individual grading.
8. **CI/CD packaging:** npm scripts, GitHub workflows, Workbox/PWA assets, release/deploy scripts, and generated artifacts require clean build/source identity.

## Baseline evidence

Toolchain:

- Linux `7.0.0-31-generic x86_64`
- GCC `13.3.0`, G++ `13.3.0`
- wxWidgets `3.2.4`
- Node `25.7.0`, npm `11.10.1`
- Google Chrome `152.0.7977.82`
- Firefox `155.0`
- Emscripten SDK `4.0.5`

Native build matrix:

| Target | Master | Frozen snapshot |
| --- | --- | --- |
| Terminal default build | Passed | Passed |
| Terminal objects build | Passed | Passed |
| wx default build | Passed | Passed |
| wx objects build | Passed | Passed |

Unit evidence:

| Target | Individual result |
| --- | --- |
| Master terminal objects | 94/94 passed |
| Master wx objects | 94/94 passed |
| Frozen snapshot terminal default | 76/76 passed |
| Frozen snapshot terminal objects | 105/105 passed |
| Frozen snapshot wx default | 76/76 passed |
| Frozen snapshot wx objects | 105/105 passed |
| Master terminal default | Setup mismatch: legacy suite loaded OOP tests in a no-objects build and printed unknown `kindof`; no usable result file |
| Master wx default | Setup mismatch/timeout: no usable result file by 120-second watchdog |

The **master OOP mismatch** is a test-infrastructure defect, not a statement that 94-object tests are insufficient. It is a legacy suite invocation problem: the frozen snapshot suite conditionally skips OOP when objects are unavailable, while the master suite did not produce a setup-valid no-objects run. Improving the suite setup and invocation is an upcoming test-infrastructure PR.

Other baseline evidence:

- Frozen snapshot PTY: 13/13 passed.
- Frozen snapshot and master terminal literal `<&>` output: passed.
- Frozen snapshot wx smoke: all four scene groups and six screenshots ran; local workstation geometry differed from CI-owned baselines. The mismatch ratios ranged from `2.494%` to `10.225%` and were not used to change baselines.
- Makehelp standalone ASAN: master reported a `global-buffer-overflow` at `makehelp.c:40`; snapshot and integration exited successfully.
- Frozen snapshot Web build: passed with Emscripten `4.0.5`.
- Frozen snapshot browser startup smoke: the exact test passed after the run-safe wrapper loaded `emrun`; a direct rerun failed only because `emrun` was absent from the direct shell PATH.
- Frozen snapshot Node Logo suite: 75 passed, 0 failed, 0 errors; OOP skipped; known LiteralDribble XFAIL.
- Frozen snapshot source tests: 115 passed, 4 skipped, 0 failed.

## P0 defects

### P0-MAKEHELP-1

`makehelp.c` has fixed 100-, 30-, and 20-byte arrays on master. ASAN found a global buffer overflow in `tocname`. Frozen snapshot `7bb80bb` already contains equivalent 1024-byte `BUFSIZE` arrays. Commit `5a8bec1` is not an ancestor of master or snapshot.

The integration fix is commit `8c0e62233ecb5bed336e46b923bda28006a9e4c5` in `~/ucblogo-copilot/ucblogo-code` integration branch. It is staged locally and is the first suitable upstream PR candidate.

### P0-OOP-1

The master no-objects suite setup does not establish a setup-valid OOP baseline. Snapshot unit and PTY improvements exist separately from C behavior and belong in the test-infrastructure work package.

### P0-WXVIS-1

Local wx screenshots are not valid replacements for CI-owned baselines. Baselines remain unchanged because the mismatch is workstation/environment-specific and not a demonstrated application regression.

### P0-HOST-1

The host-wrapper topology is now explicit: UCBLogo source work belongs in `~/ucblogo-copilot/ucblogo-code`, not `~/ucblogo-code`. The host policy and submodule gitlink were committed locally in `1b61e2d` and `80194e3`.

## Convergence ledger

Every snapshot capability is assigned as follows:

- **Already on master:** master-side native/CI changes that existed since the merge base are accounted separately; snapshot capabilities overlapping unchanged upstream behavior require file/hunk equivalence review.
- **Phase 1 / test and CI/CD:** tests, native PTY/wx smoke, ASAN/unit infrastructure, CI result grading, baselines, and minimum build plumbing.
- **Phase 2:** demonstrated legacy wrong behavior, including makehelp when promoted through setup-valid ASAN red/green evidence.
- **Phase 3:** backward-compatible native C/general improvements.
- **Later shared/Web:** shared C/build compatibility, WASM runtime, bridge, graphics, persistence, UI, PWA/deployment, docs, and cleanup.
- **Deferred:** approval-gated PTY, wx baseline, CI matrix, build/toolchain, repository move, and generated-artifact decisions.
- **Excluded:** host-wrapper-only Copilot, workflow, planning, and agent content not part of the upstream UCBLogo product.

The 141 host-wrapper/tooling/planning paths are excluded from upstream UCBLogo implementation scope. The 50 test paths and 17 build/CI/packaging paths feed test and infrastructure PRs. Native C, Web/runtime, graphics, and docs paths feed later behavior PRs.

## Approval gates

Separate approval is still required for:

- acceptance of the numbered Phase 1 test/toolchain/CI/CD stack;
- implementation of PR 2 makehelp scope after the exact evidence review;
- normal and ASAN CI coverage for wx and Unix terminal builds;
- wx visual baselines and CI-owned screenshot refresh policy;
- PTY and wx smoke coverage;
- CI matrix/build/toolchain expansion;
- repository moves and generated-artifact policy;
- later Web, PWA, service-worker, deployment, and release work;
- every push, PR, rebase, force-push, and integration-branch history rewrite.

## Completion status

Phase 0 has locked refs, raw path/hunk inventories, dependency chains, baseline evidence, convergence categories, and approval gaps. PR #283 is recorded as incorporated into approved upstream ASAN work; PR #268 is recorded as rejected. The remaining decisions are approval of the numbered Phase 1–8 boundaries.

<!-- Co-authored by GitHub Copilot. Scope: frozen-WASM Phase 0 audit report. Model and reasoning-effort setting unavailable. -->
