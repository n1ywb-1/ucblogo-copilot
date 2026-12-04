# Research Findings: WASM Upstream Integration Phase 1 PR 1

**Status:** Partial
**Researched:** 2026-12-04 (UTC)
**Question:** What evidence establishes the scope and implementation boundary for PR 1, and what decisions remain before an implementation-ready Plan?
**Scope and assumptions:** Read-only research of the verified `ucblogo-code` submodule, the PR 1 and Phase 1 plans, upstream master and integration refs, existing wx CI, the frozen `wasm` smoke implementation, and public package/CI documentation. No build, test, package installation, live GitHub run, branch/ref mutation, source edit, or CI edit was performed. The frozen `wasm` snapshot is evidence for historical implementation only, not a current-master result.

## Key Findings

1. The upstream master baseline is `9759803a0c0af198a1937c04014b0ee2339ffab5`. The active submodule branch is `integration` at `1141c2101d9a0a6ecc86eba258a444bdb0eaaaf2`. Integration is 23 commits ahead of master and zero commits behind it, with upstream master as the merge base. [E1][E2]
2. The submodule status was clean and its build/CI files had no diff between upstream master and integration. PR 1 therefore has a known upstream baseline, but upstream has not recorded approval or rejection of the native Python/Pillow policy. [E2][E3]
3. The existing CI has one `build_and_test` wx objects job. It runs `autoreconf --install`, `./configure --enable-objects --enable-gitid --disable-docs`, and `make`, then runs UnitTests through `xvfb-run` with a 5-minute job timeout and 2-minute test step timeout. [E4]
4. The existing workflow does not explicitly install Xvfb or Pillow and no Python smoke harness, baseline directory, `reports/wx-smoke` directory, or artifact index exists on `integration`. [E5]
5. The historical frozen-`wasm` implementation has text, graphics, file-I/O, and HTML-string scenes, with six stage names. That frozen HTML-string/literal-markup stage is deferred from PR 1. The current PR 1 scope is Text, Graphics, and File I/O only, producing five baseline/capture names. The five baselines need a fresh CI-run owner and are not current-master CI evidence. [E6][E7]
6. The historical implementation has launch, acknowledgement, capture, mismatch, and process-cleanup branches, but integration lacks that implementation and the plan's negative-path preflight suite. Matching, mismatching, missing baseline, withheld acknowledgement, early exit, polling exhaustion, stale-state, and GUI-remains-open behavior have not been demonstrated on current master. [E8][E9]
7. `python3-pil`, Xvfb, X11 utilities, `x11-apps`, and `xauth` exist in Ubuntu 24.04 and 26.04 package catalogs. `ubuntu-latest` migrated to Ubuntu 26.04 in late 2026, so runner pinning and package/image policy materially affect reproducibility. [E10][E11]
8. The existing UnitTests output and shell grading can remain as a separate gate. It does not prove acknowledgement, process cleanup, visual mismatch, or CI artifact completeness. PR 1 needs independent stage and negative-path results rather than aggregate process success. [E12][E13]
9. The scope is confined to a wx smoke harness, CI-owned baselines, direct CI/Pillow/Xvfb setup, and generated review artifacts. It excludes makehelp, the Python native grader, terminal, PTY, ASAN, suite expansion, HTML-string/literal-markup smoke coverage, Node/npm, PWA, Web, deployment, and generated product work. [E14]
10. The HTML-string/literal-markup smoke stage is not restored in PR 1. The planned restoration point is Phase 4 PR 4.5 for the shared NODE/HTML data contract, followed by PR 4.10 for target-neutral ordinary/HTML-string printing, with a separate fresh-CI baseline approval.

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | Live upstream master is `9759803a0c0af198a1937c04014b0ee2339ffab5`; integration HEAD is `1141c2101d9a0a6ecc86eba258a444bdb0eaaaf2`. | Documented fact/direct observation | High; local refs and GitHub master API agreed. | GitHub API fetched 2026-12-04 UTC; local Git reads 2026-12-04 UTC. | Exact PR 1 predecessor decision and upstream baseline. |
| E2 | Integration is 23 commits ahead and zero commits behind master; master is the merge base. The submodule root is verified and status/diff are clean. | Direct observation | High; exact merge-base, rev-list, status, and top-level checks. | `/home/jeff/ucblogo-copilot/ucblogo-code`, observed 2026-12-04 UTC. | Establishes worktree state and absence of pre-existing task edits. |
| E3 | Upstream master and integration contain no scoped diff in `.github/workflows/ci.yaml`, `configure.ac`, or `Makefile.am`. | Direct observation | High; exact scoped Git diff was empty. | Local Git diff, 2026-12-04 UTC. | Existing build/CI behavior is unchanged across integration-only commits. |
| E4 | Existing CI builds wx objects and runs UnitTests under Xvfb. | Documented fact | High; direct workflow view. | `/home/jeff/ucblogo-copilot/ucblogo-code/.github/workflows/ci.yaml:7-70` | Reuse the existing build/UnitTests job only if timeout and artifact ownership remain compatible. |
| E5 | No explicit Pillow/Xvfb package setup or smoke/report implementation exists on integration. | Direct observation | High; scoped source/workflow searches found no `.py` smoke or report directory. | Integration CI and tests, 2026-12-04 UTC. | Defines PR 1 additions and package/setup dependency. |
| E6 | Frozen `wasm` contains a `wx_smoke.py` implementation with text, graphics, file-I/O, and HTML-string scenes plus six stage names. | Documented fact | High; direct source read on the frozen snapshot. | Frozen `wasm:tests/native/wx_smoke.py:75-123,234-313` | Provides historical implementation reference only; HTML-string is excluded from the current PR 1 scope. |
| E7 | Frozen `wasm` contains six 1024 x 768 RGB baseline PNGs. The current PR 1 plan uses five baselines and no HTML-string baseline. | Documented fact | High; direct file inventory and dimensions. | Frozen `wasm:tests/native/wx-smoke-baseline/*.png`, 2026-12-04 UTC. | Baseline names and dimensions inform migration, but only CI-generated replacements are approval evidence. |
| E8 | Historical smoke lifecycle includes marker/acknowledge/capture and cleanup/open-process branches. | Documented fact | High; direct source read on frozen `wasm`. | Frozen `wasm:tests/native/wx_smoke.py:149-175,234-313` | Separates script completion from process cleanup and visual mismatch. |
| E9 | No current-master automated negative-path suite proves stale state, withheld acknowledgement, early exit, polling exhaustion, or a GUI process remaining open. | Direct observation | High; scoped harness and process/acknowledge searches found no reusable implementation. | Integration tests/scripts/CI, 2026-12-04 UTC. | PR 1 needs explicit negative-path tests and independent nonzero exits. |
| E10 | `python3-pil`, Xvfb, x11 utilities, x11 apps, and xauth are available in Ubuntu 24.04 and 26.04 catalogs. | Documented fact | High; primary package catalogs agree. | Ubuntu Launchpad package URLs, fetched 2026-12-04 UTC. | Supports the OS-package approach, but live runner and apt success remain unverified. |
| E11 | Ubuntu runner migration to 26.04 creates package, font, rendering, and geometry reproducibility risk. | Documented fact | High; official GitHub runner migration evidence plus package catalog. | GitHub changelog and Ubuntu runner image readme, 2026-09-17 and 2026-12-04. | Runner pinning and exact baseline environment require a Plan/Test Plan decision. |
| E12 | UnitTests emits fixed-width `TestName...` lines ending in `Ok`, `Failed`, or `Error`; CI grades non-`Ok` lines nonzero. | Documented fact | High; direct source/workflow view. | `ucblogo-code/tests/UnitTests.lg:24-39,124-154`; `.github/workflows/ci.yaml:46-64` | Existing result convention can remain, but no smoke verdict may be hidden inside it. |
| E13 | Existing Logo negative cases cover language error behavior, not GUI process, acknowledgement, timeout, stale-file, or visual negative paths. | Direct observation | High; exact scoped test files inspected. | `ucblogo-code/tests/UnitTests-Random.lg:52-81`, `UnitTests-Files.lg:116-130`, `UnitTests-Macros.lg:73-92` | Confirms that missing GUI negative tests are not solved by the existing suite. |
| E14 | PR 1 scope, baselines, artifact rules, merge gate, and exclusions are explicit in the approved planning documents. | Proposal/documented fact | High for plan text; implementation status absent. | [PR 1 plan](../plans/wasm-upstream-pr-1-wx-smoke.md), [Phase 1 plan](../plans/wasm-upstream-phase-1.md), [roadmap](../../.github/skills/ucb-logo-build-deploy/references/upstream-roadmap.md) | Defines planning boundary and stop-the-line policy. |

## Options and Trade-offs

- **Extend `build_and_test` versus add a separate wx smoke job:** Extending reuses the wx objects build and Xvfb context but couples visual setup and timeout to UnitTests; a separate job isolates smoke but duplicates build/setup or introduces an artifact dependency.
- **Pin the runner or validate more than one Ubuntu image:** Pinning improves geometry and package reproducibility but narrows platform coverage; unpinned `ubuntu-latest` follows migration and may invalidate baselines without an intentional appearance change.
- **Explicit Xvfb/Pillow packages versus runner-provided assumptions:** Explicit packages make setup reviewable and align with the plan, while the smaller diff is less explicit and less reproducible.
- **One review artifact directory versus split artifacts:** One `reports/wx-smoke/**` artifact is easy to review and matches the plan, while split artifacts can isolate categories but require unique matrix names and more artifact coordination.
- **Strict zero mismatch versus approved tolerance:** The plan's target is `0.000%` or an approved replacement, but runner, font, and widget drift can require deliberate CI geometry and mismatch policy decisions.

## Conflicts and Counterevidence

- The roadmap calls for adding smoke to the existing wx objects job, but its exact job name and Xvfb/package setup differ from the historical plan text. The existing job is `build_and_test`; no separate wx UnitTests job exists in current CI.
- The plan lists explicit Xvfb and Pillow packages, but current CI does not install them.
- Ubuntu package availability proves package names, not apt success or the actual rendering geometry of a GitHub runner.
- The historical frozen snapshot baselines and smoke run are useful inputs, but they are not fresh CI baselines and must not be presented as current-master approval evidence.
- No upstream disposition of Python/Pillow was established by this research.

## Constraints and Dependencies

- PR 1 starts from an exact named predecessor and a fresh CI baseline. Master and integration HEAD are known, but upstream disposition of the integration branch and the correct predecessor remain human decisions.
- The first implementation PR must not proceed to a later native PR until upstream records acceptance or rejection of Python/Pillow.
- Fresh baselines shall come only from a fresh CI run using the corrected smoke driver.
- Every negative path needs an independently failing exit and retained diagnostics.
- The existing wx UnitTests gate must remain green and independently identifiable.
- Generated output belongs under task-owned report directories; source and generated Web outputs remain out of scope.

## Unknowns and Unverified Items

- Whether upstream/master or integration HEAD is the approved immediate PR 1 base.
- Whether upstream has accepted or rejected native Python/Pillow tooling.
- Exact live runner image, apt package versions, Xvfb/Xauthority behavior, display geometry, fonts, and widget rendering.
- Whether the historical frozen-`wasm` baselines match approved CI geometry.
- Exact implementation choice for capture, mismatch ratio, acknowledgement, stale-state cleanup, PID ownership, and process timeout.
- Exact `artifact-index.md` link format and artifact retention decision.
- Live GitHub current-run status and package/build/test pass/fail evidence.

## Search Coverage and Limitations

- Read-only Git verification covered upstream refs, master/integration graph, merge base, status, and scoped CI/build diffs.
- Workspace searches covered CI, configure/Makefile ownership, wx smoke/baseline paths, Python/Pillow, Xvfb, acknowledgement, process, capture, mismatch, artifact, and negative-harness terms.
- Frozen `wasm` was used only as static historical source inventory.
- Public package and CI documentation was checked for package names, runner migration, Pillow difference semantics, and artifact action behavior.
- No build, test, package install, live GitHub run, or external PR/disposition check was performed.
- Partial status is retained because no live CI/run or baseline-approval evidence was obtained.

## Planning Handoff

Plan-stage work may proceed for PR 1 scope only. It should produce an implementation-ready bounded plan that resolves:

1. The exact upstream base SHA and predecessor branch.
2. Whether PR 1 extends `build_and_test` or adds a separate job.
3. Exact runner pinning and OS/Python/Pillow/X11 package policy.
4. Reuse versus migration of the frozen snapshot smoke driver and baselines.
5. The acknowledgement, capture, PID, timeout, stale-state, and script-versus-process lifecycle contract.
6. Exact matching/mismatch/missing-baseline negative tests and independent expected exits.
7. `results.txt`, `artifact-index.md`, stable stage names, mismatch PNG names, logs, no-file behavior, and retention.
8. A preflight/Plan gate for fresh CI baselines and a clear upstream disposition checkpoint.

Implementation must not begin until the affected human approvals are obtained. The recommended first approval checkpoint is the PR 1-only Research summary and its open predecessor/baseline/runner decisions.

## Sources

- `/home/jeff/ucblogo-copilot/docs/research/wasm-pr1-research-baseline-2026-12-04.md`
- `/home/jeff/ucblogo-copilot/docs/research/wasm-pr1-research-wx-smoke.md`
- `/home/jeff/ucblogo-copilot/docs/research/wasm-pr1-research-ci-2026-12-04.md`
- `/home/jeff/ucblogo-copilot/docs/research/wasm-pr1-research-scope-2026-12-04.md`
- `/home/jeff/ucblogo-copilot/docs/plans/wasm-upstream-pr-1-wx-smoke.md`
- `/home/jeff/ucblogo-copilot/docs/plans/wasm-upstream-phase-1.md`
- `/home/jeff/ucblogo-copilot/docs/plans/wasm-upstream-integration-pr-tracker.md`
- `/home/jeff/ucblogo-copilot/.github/skills/ucb-logo-build-deploy/references/upstream-roadmap.md`
- `/home/jeff/ucblogo-copilot/.github/workflows/development-orchestration.md`
- `/home/jeff/ucblogo-copilot/ucblogo-code/.github/workflows/ci.yaml`
- `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests.lg`
- Frozen snapshot source and baselines under `/home/jeff/ucblogo-copilot/ucblogo-code` at `wasm:7bb80bbda33063ef69383e5d5e4bff5957c72b7f`

<!-- Co-authored by GitHub Copilot. Scope: PR 1 research handoff. -->
