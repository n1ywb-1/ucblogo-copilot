# Plan: Audit the Frozen WASM Snapshot for Upstream Backports

> **Status:** Approved audit procedure, revised 2026-12-02 for host-wrapper operation. It does not authorize branch rewrites, pushes, pull requests, implementation, builds beyond the explicitly authorized baseline campaign, deployment, or Phase 1 work.
>
> **Priority revision:** 2026-12-01. The `wasm` branch is frozen. This plan inventories its immutable snapshot; it does not track or reconcile ongoing commits.

## Objective

Establish a reproducible, maintainer-auditable baseline for incrementally backporting the frozen `wasm` snapshot into `jrincayc/ucblogo-code:master`.

Phase 0 is complete when master and snapshot refs, the complete hunk inventory, dependency graph, baseline evidence, convergence ledger, and approval gates are documented.

## Scope and non-goals

Phase 0 may create planning reports, structured inventories, temporary worktrees, and explicitly authorized baseline evidence.

Phase 0 must not:

- modify master, `wasm`, tests, build recipes, workflows, or Web artifacts;
- create commits, branches, pull requests, pushes, rebases, merges, or cherry-picks;
- start implementation backports;
- repair baseline failures;
- imply coverage outside wx, Unix terminal, and explicitly approved audit targets;
- create or maintain an ongoing `wasm` commit interval.

The integration target is `jrincayc/ucblogo-code:master`. Master is the healthy native baseline, not a branch being restored.

Repository roles:

- `/home/jeff/ucblogo-copilot` is the host wrapper where this audit plan and its planning reports are maintained.
- `~/ucblogo-copilot/ucblogo-code` is the UCBLogo submodule used to inspect `upstream/master`, the frozen local `wasm` snapshot, and integration work.
- A separate `~/ucblogo-code` checkout shall not be used for UCBLogo source work.
- `n1ywb-1/ucblogo-copilot:master` is a pristine mirror of upstream master. It is neither the integration target nor evidence for the frozen snapshot.
- No Phase 0 branch or commit is created in the host wrapper. Work in the upstream clone remains read-only unless a separately authorized baseline campaign explicitly permits isolated worktrees.

Phase 0 shall not yet pull snapshot changes into an integration branch. That operation begins only after the audit, dependency ledger, and approval gates are complete. Later implementation phases shall use the integration branch to stage and reconcile approved snapshot-derived changes, while individual upstream PRs remain small and independently reviewable.

## Deliverables

1. Immutable master and frozen snapshot SHAs.
2. Exact PR #283 and PR #268 state/SHA evidence.
3. Complete path/hunk inventory by capability category.
4. Dependency graph for compile/link, ABI, tests, CI/CD, packaging, and docs.
5. Fresh master/snapshot baseline evidence.
6. Convergence ledger: already on master, Phase 1 test/infra, Phase 2 legacy bug fix, Phase 3 general legacy improvement, later Phase 4–8 shared/Web/tooling/deployment/docs work, deferred, or excluded.
7. Maintainer-readable tracker and approval gates.
8. Phase 0 evidence report: [WASM Phase 0 report](wasm-upstream-phase-0-report.md).
9. Semantic-set ledger: organize every snapshot commit, path, hunk, and capability into coherent review sets for incremental upstream PR planning.

## Audit work sequence

### 1. Lock the audit frame

- Verify upstream and local remotes.
- Record master SHA, frozen `wasm` snapshot SHA, merge base, and PR #283/PR #268 state.
- Record toolchain and host information needed to reproduce evidence.
- Preserve immutable snapshot anchors. No later commit refresh creates an ongoing-delta interval.
- Use the host-wrapper checkout only for planning documents and audit reports. Resolve upstream refs and capture baseline evidence in `~/ucblogo-copilot/ucblogo-code`.

At the 2026-12-02 review point:

| Ref/evidence | State |
| --- | --- |
| Integration master | `9759803a0c0af198a1937c04014b0ee2339ffab5` |
| Frozen `wasm` snapshot | `7bb80bbda33063ef69383e5d5e4bff5957c72b7f` |
| Master/snapshot merge base | `f0ca245e5215f39de7e24252fd2b1946c321c772` |
| PR #283 | Closed, unmerged; head `2e1ca7f731d4942d3edc1deff5cbd481975696e9`; ASAN fake-stack GC work |
| PR #268 | Closed, unmerged; head `9fd9f6f6d5fdc5cde2d4522b8488063644011ec1`; Web Edition/WASM targets |

Refresh these refs and PR states before accepting a later checkpoint. The disposition of PR #283 and PR #268—superseded, rejected, retired, or reopened for superseding work—requires an explicit maintainer decision; closed/unmerged state alone is not a disposition.

### 2. Inventory every hunk

Classify each meaningful hunk:

- already present on master;
- shared C/build implementation;
- native general UBCLogo improvement;
- Web runtime;
- browser UI;
- bridge/primitives;
- graphics;
- persistence;
- tests;
- CI/CD/toolchain;
- packaging/deployment;
- documentation/help/examples;
- generated output;
- deletion/move;
- obsolete or accidental work.

For each hunk, record file/range, intent, dependency, target, inseparability, candidate phase/PR, approval need, and confidence.

### 2.5. Organize hunks into semantic sets

Consolidate the raw hunk inventory into maintainer-readable semantic sets. A semantic set is a coherent upstream review question, not merely a directory, commit, author, or line count.

For each semantic set, record:

- a stable set ID and short title;
- review question and observable intent;
- bug-fix, general-improvement, shared, test/CI/CD, Web, packaging/deployment, docs, cleanup, or excluded classification;
- every affected path and relevant hunk/range or commit;
- target editions and invariants;
- dependencies, prerequisites, and inseparable hunks;
- existing upstream master overlap;
- candidate phase and PR shape;
- required evidence and validation scope;
- approval need;
- confidence and unresolved questions.

Apply these grouping rules:

- account for every snapshot commit and changed path exactly once in the ledger;
- assign every meaningful hunk to exactly one primary semantic set and list shared dependencies separately;
- do not invent an ongoing snapshot interval or ongoing commit reconciliation;
- do not combine unrelated bug fixes, general improvements, Web UI, packaging, cleanup, or test infrastructure merely because they touch the same file;
- keep mechanically required test/build/CI prerequisites with their primary review question only when they are technically inseparable;
- split or defer a set when the hunks cannot be independently reviewed or independently built and tested;
- mark host-wrapper-only planning, agent, hook, Copilot, and workflow content as excluded from upstream UCBLogo source scope;
- mark generated HTML, Wasm, workers, manifests, screenshots, or other build outputs as evidence or generated policy, not as primary source PR content.

The semantic-set ledger is complete only when the raw inventory has no unassigned path or hunk, every set has a candidate disposition and evidence requirement, and the dependency graph identifies serial and parallel PR candidates.

### 3. Build the dependency graph

Trace compile/link, C/JS/ABI boundaries, target guards, tests, CI/CD, persistence, packaging, docs, and generated artifacts.

Do not label a mechanically small hunk or semantic set as independently backportable if it is technically inseparable from another change or requires unpublished prerequisites.

### 4. Capture baseline evidence

Build/test master and the frozen snapshot in separate worktrees when authorized:

- wx objects/default as supported;
- Unix terminal objects/default as supported;
- browser/Node frozen snapshot targets;
- exact result reports and toolchain provenance.

A passing aggregate command is insufficient. Missing reports, zero results, unexplained skips, stale executables, and stale browser artifacts block confidence.

#### Baseline defect P0-MAKEHELP-1

- **Initial observation:** An out-of-tree native terminal configure/build stopped at `make regenerate-help-index` with `Segmentation fault (core dumped)` on both master `9759803a0c0af198a1937c04014b0ee2339ffab5` and frozen snapshot `7bb80bbda33063ef69383e5d5e4bff5957c72b7f`.
- **Setup correction:** Fresh in-source builds completed `make regenerate-help-index`, built the terminal binary, and showed normal build success on master, snapshot, and integration. The earlier crash is therefore not setup-valid evidence for the buffer-overrun defect.
- **Source defect:** `makehelp.c` uses fixed 100-, 30-, and 20-byte character arrays for help-generation lines and paths. The candidate fix commit `5a8bec158f0378d7932e4b81c8d9792e31b9f74c` replaces those arrays with `BUFSIZE`-bounded 1024-byte arrays.
- **Current disposition:** This is a demonstrated legacy bug-fix candidate for Phase 2, not Phase 1 test infrastructure. It is the first approved upstream-PR candidate.
- **Evidence status:** Setup-valid ASAN testing used a standalone 52-character entry and 1024-byte fixture input. Master `9759803a0c0af198a1937c04014b0ee2339ffab5` reported `global-buffer-overflow` at `makehelp.c:40` writing `tocname`; integration commit `8c0e62233ecb5bed336e46b923bda28006a9e4c5` exited successfully.
- **Snapshot equivalence:** Frozen snapshot `7bb80bbda33063ef69383e5d5e4bff5957c72b7f` already uses the same `BUFSIZE` and 1024-byte arrays in `makehelp.c`, and the standalone ASAN reproducer exited successfully. Commit `5a8bec1` itself is not an ancestor of the snapshot, so the snapshot contains an equivalent hunk reached independently.
- **Test-infrastructure disposition:** Cross-target suite invocation is a separate upcoming upstream PR. It is deferred because master and snapshot use different suite layouts and command-line assumptions; improving that infrastructure must not be hidden inside the makehelp bug-fix PR.
- **Commit status:** Commit `5a8bec1` is not an ancestor of master or the frozen `wasm` snapshot.

#### Baseline defect P0-OOP-1

- **Observed mismatch:** The legacy master UnitTests suite loads OOP tests in a no-objects terminal build and reports unknown `kindof`. The master wx no-objects run also produced no usable result before the 120-second watchdog.
- **Valid baselines:** Master objects builds passed 94 unit cases in terminal and wx targets. Snapshot default and objects builds passed 76 and 105 unit cases, respectively, in both terminal and wx targets.
- **Disposition:** This is a test-infrastructure/setup mismatch for a separate upcoming suite-infrastructure PR. It shall not be folded into the makehelp fix or hidden in a C behavior PR.

#### Baseline defect P0-WXVIS-1

- **Observed mismatch:** Frozen-snapshot wx smoke ran all four scene groups and six screenshots in local Xvfb, but differed from CI-owned baselines by `2.494%` to `10.225%` of pixels.
- **Disposition:** Local workstation screenshots are not replacement baselines. Keep CI-owned PNG baselines unchanged; visual policy remains a separate approval-gated CI/screenshot PR.

### 5. Create the convergence ledger

Account for every frozen-snapshot capability once:

- already on master;
  - Phase 1 test/CI/CD/toolchain;
  - Phase 2 legacy bug fix;
  - Phase 3 general legacy improvement;
  - later Phase 4–8 shared/Web/tooling/deployment/docs work;
  - deferred; or
  - intentionally excluded.

The ledger is static because `wasm` is frozen. Refresh PR/master state explicitly at checkpoints, but do not invent ongoing snapshot commits.

### 6. Publish approval gates

Request separate approval for material new paths or policy decisions, especially PTY, wx smoke baselines, CI matrix expansion, build/toolchain changes, repository moves, and generated-artifact policy.

Phase 0 may propose Phase 1 boundaries but must not create branches or claim they are approved.

The preferred upstream hardening sequence is a theme, not a permanent lock:

1. submit severe narrow fixes such as the makehelp fix promptly;
2. add ASAN CI/unit runs with normal and ASAN coverage, preferably for wx and Unix terminal;
3. merge wx smoke and turtle-graphics visual-diff baselines;
4. expand the Logo test suite;
5. continue other bug fixes, general improvements, and later Web backports in separate PRs.

## Completion criteria

Phase 0 is complete when master/snapshot refs are reproducible, every hunk and capability is accounted for, every hunk is assigned to a semantic set, dependencies and tests are traced, fresh evidence is valid, PR states are recorded, and approval gaps are visible.

<!-- Co-authored by GitHub Copilot. Scope: frozen-WASM Phase 0 audit plan. Model: MAI Code 2 Flash; reasoning-effort setting unavailable. Elapsed wall-clock time and emissions: unavailable. -->
