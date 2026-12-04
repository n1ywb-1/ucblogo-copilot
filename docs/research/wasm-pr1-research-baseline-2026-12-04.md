# Research Findings: PR 1 read-only upstream baseline and wx CI/build ownership

**Status:** Partial
**Researched:** 2026-12-04 (UTC)
**Question:** What exact upstream/master and integration refs establish the PR 1 baseline, and what existing wx build, Xvfb, and UnitTests CI ownership will PR 1 extend?

**Scope and assumptions:** Research was limited to the upstream worktree at `/home/jeff/ucblogo-copilot/ucblogo-code`, read-only Git/ref/status inspection, public upstream-master verification, and the existing `.github/workflows/ci.yaml`, `configure.ac`, and `Makefile.am`. No build, test, source edit, remote/ref mutation, branch/worktree/history mutation, package installation, or wx smoke/baseline inspection was performed. The local `upstream/master` and public GitHub master were treated as independent evidence for the upstream baseline.

## Key Findings

- The read-only upstream master baseline is **`9759803a0c0af198a1937c04014b0ee2339ffab5`**. This SHA was present both as local `refs/remotes/upstream/master` and `refs/remotes/origin/master`, and was independently confirmed by the public GitHub master commit API; it is the merge base of the integration branch. [E1]
- The active submodule branch is **`integration`** at exact HEAD **`1141c2101d9a0a6ecc86eba258a444bdb0eaaaf2`**. The submodule root resolves correctly to `/home/jeff/ucblogo-copilot/ucblogo-code`. Final status is clean: `## integration`, with no unstaged or staged diff. [E2]
- Integration is **23 commits ahead** of upstream/master and **0 commits behind** it; merge base: `9759803a0c0af198a1937c04014b0ee2339ffab5`. The integration-tip subject is `Fix bufferoverrun in makehelp.c` at 2026-12-02. [E3]
- CI-owned wx ownership is a single `build_and_test` job, triggered on pushes and pull requests targeting `master`, with one matrix entry: `libwxgtk3.2-dev`. It installs `autoconf-archive`, GTK 3, wxGTK 3.2, and libnotify, then runs `autoreconf --install`, `./configure --enable-objects --enable-gitid --disable-docs`, and `make`. [E4]
- The build configuration makes wx the default backend and objects opt-in. CI explicitly enables objects and git ID, and disables docs. `configure.ac` defines `OBJECTS` and `WX` Automake conditionals and, for wx, obtains flags/libs through `WX_CONFIG_CHECK([3.0.0])`; `Makefile.am` adds `obj.c` under `OBJECTS` and the wx C++/C sources under `WX`. [E5][E6]
- UnitTests currently run in the existing job under `xvfb-run --auto-servernum`, with `LOGOLIB` pointed at the workspace `logolib`, working directory `tests`, and output at `$GITHUB_WORKSPACE/logo-unit-test-results.txt`. The job has an overall 5-minute timeout and a 2-minute test step timeout. [E7]
- The test step invokes `ucblogo UnitTests.lg - -f ... -x`, grades lines containing `...` by requiring `Ok`, emits GitHub error annotations for failures, exits nonzero on failure, and uploads the result file `always()`. [E7]
- The integration branch and upstream/master currently have no diff in the three scoped build/CI files (`.github/workflows/ci.yaml`, `configure.ac`, `Makefile.am`). Thus the current CI/build evidence is unchanged across the 23 integration-only commits. [E8]
- This task did not determine live GitHub run status, runner package inventory, smoke script behavior, baseline PNG status, or actual build/test pass/fail. It also did not inspect or duplicate the sibling-owned wx smoke script/baselines. [E9]

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | Live upstream master is `9759803a0c0af198a1937c04014b0ee2339ffab5`; local upstream/master and origin/master have the same SHA. | Documented fact | High; public API and two local refs agree. | GitHub API `https://api.github.com/repos/jrincayc/ucblogo-code/commits/master`, fetched 2026-12-04 UTC; local Git ref, read 2026-12-04 UTC. | Exact upstream baseline for PR 1 and merge-base comparison. |
| E2 | Submodule top-level is verified; active branch is `integration`; HEAD is `1141c2101d9a0a6ecc86eba258a444bdb0eaaaf2`; status/diff are clean. | Direct observation | High; exact `git rev-parse`, `symbolic-ref`, `status`, and `diff` results. | `/home/jeff/ucblogo-copilot/ucblogo-code`, observed 2026-12-04 UTC. | Establishes active integration baseline and absence of pre-existing submodule edits. |
| E3 | Merge base is upstream/master; integration is 23 commits ahead and zero behind; tip subject and timestamp are as stated. | Direct observation | High; exact `merge-base` and `rev-list --left-right --count` output. | Local Git graph/log, read 2026-12-04 UTC. | Shows PR 1 must account for 23 cumulative integration commits if integration HEAD, rather than master, is the named predecessor. |
| E4 | The CI job is named `build_and_test`, runs on `ubuntu-latest`, triggers for master push/PR, and matrix-builds only `libwxgtk3.2-dev`. Dependency and build commands are explicitly listed. | Documented fact | High; direct file view and rg anchors. | `/home/jeff/ucblogo-copilot/ucblogo-code/.github/workflows/ci.yaml:7-45`. | Defines the existing wx objects build owner and build-command boundary. |
| E5 | `--enable-objects` maps to `OBJECTS`; wx defaults to enabled, requires a usable wx configuration at wx 3.0+, and sets `CC`, `CXX`, flags, and libs through wx config. X11 defaults off. | Documented fact | High; direct source lines. | `configure.ac:17-25`, `37-66`, `69-77`, `115-126`. | Identifies target macros and compiler/link dependency inputs. |
| E6 | `Makefile.am` adds `obj.c` for `OBJECTS` and wx C++/C GUI sources for `WX`: `wxMain.cpp`, `wxTerminal.cpp`, `wxCommandHistory.cpp`, `wxTurtleGraphics.cpp`, `TextEditor.cpp`, and `wxterm.c`. | Documented fact | High; direct source lines. | `Makefile.am:17-25`, `46-56`. | Identifies the wx/objects source ownership for the build target. |
| E7 | Existing UnitTests use Xvfb, set the Logo library path, write a result file, fail on non-`Ok` result lines, archive on success/failure, and run under a 2-minute test timeout inside a 5-minute job. | Documented fact | High; direct workflow lines. | `/home/jeff/ucblogo-copilot/ucblogo-code/.github/workflows/ci.yaml:46-70`. | Separates existing UnitTests job behavior from proposed wx smoke ownership. |
| E8 | No diff exists in the three scoped build/CI files between upstream/master and integration. | Direct observation | High; exact `git diff upstream/master...integration -- ...` produced no output. | Local Git diff, read 2026-12-04 UTC. | CI/build baseline can be traced to the upstream tree unchanged by the integration-only commits. |
| E9 | The Xvfb package is invoked but not listed in the dependency install step; no live run or runner-package proof was consulted, and no actual build/test was run. | Direct observation and unknown | Medium; absence is explicit in the workflow, while runner-package availability is external and unverified. | `ci.yaml:34-40`, `46-58`; scope boundary. | Planning must decide whether to add explicit Xvfb setup instead of relying on runner contents. |

## Options and Trade-offs

- **Extend `build_and_test` versus add a separate smoke job:** Extending the existing job reuses the wx build, checkout, matrix, and Xvfb context. A separate job isolates smoke output and timeout behavior but repeats build/setup work and may introduce a second checkout/build artifact boundary. This report does not select one.
- **Explicit Xvfb/X11 package setup versus runner-provided assumptions:** Adding explicit packages can make setup reproducible but changes the dependency surface and is the type of CI change PR 1 may own. Relying on current `ubuntu-latest` contents avoids a package step but leaves package availability and geometry of the runner unverified.
- **Use master or integration HEAD as PR 1 named predecessor:** Master is the documented upstream integration baseline and public/current SHA; integration HEAD is the cumulative local branch containing 23 later commits. The merge-base result exposes the choice but does not establish upstream disposition of the 23 commits.
- **Separate visual baselines from the existing UnitTests artifact versus shared artifact directory:** PR 1's proposal expects reviewable PNG captures and mismatch diagnostics. The existing UnitTests artifact only uploads `logo-unit-test-results.txt`; mixing scopes may complicate artifact ownership but is neutral until the planning agent maps file and job boundaries.

## Conflicts and Counterevidence

- The roadmap and PR plan describe adding smoke coverage to the existing wx objects job, while `ci.yaml` names only `build_and_test`; there is no conflicting source evidence, but PR 1 planning must decide whether the existing job is the intended owner or requires renaming/splitting.
- The PR plan lists `x11-apps`, `x11-utils`, `xauth`, `xvfb`, and `python3-pil` as future setup, whereas the current workflow does not install Xvfb or Pillow packages. This is a dependency gap, not evidence that the runner currently fails or succeeds.
- The public master and local upstream/master agree exactly. No contradiction was found in the read-only baseline evidence.
- The report contains no evidence that the current CI has passed or failed on this baseline. Absence of a recorded run result is not a green CI claim.

## Constraints and Dependencies

- PR 1 starts only from an explicit named predecessor/approved base; upstream/master and integration HEAD are both known, and the merge base is upstream/master.
- CI must continue to build `--enable-objects --enable-gitid --disable-docs`; wx remains default-enabled and X11 remains off under the existing configure options.
- Existing UnitTests behavior must not be conflated with wx smoke behavior; existing grading and artifact upload must remain an identifiable gate.
- Fresh smoke baselines require a fresh CI run and Pillow/CI-owned artifact behavior, but baseline pixels, smoke script behavior, and six baseline PNGs were outside this task.
- No live build, package install, or CI run was authorized or performed.

## Unknowns and Unverified Items

- Whether the upstream master live SHA changed after the public API check; no later network check was performed.
- Whether GitHub Actions runner images currently provide `xvfb-run`, `xauth`, or X11 utilities without explicit package installation.
- Whether the integration branch is the approved immediate predecessor for PR 1 or whether PR 1 should be based directly on upstream/master.
- Whether the existing CI job is currently green at upstream/master and integration/head on GitHub; no run log was checked.
- wx smoke script, negative-path behavior, baseline PNG geometry, and sibling research findings remain outside this report and were not inspected.

## Search Coverage and Limitations

- Inspected the workflow contract, upstream roadmap, PR 1 baseline-boundary plan, and required findings format before work.
- Used Git read-only commands for top-level verification, branch/HEAD/status, remotes/refs, merge base, graph, ahead/behind count, commit metadata, scoped diff, CI history, and blame.
- Used public GitHub API verification for live upstream master. No remote fetch or mutation was performed.
- Searched only relevant CI wx/objects/Xvfb/UnitTests tokens and relevant configure/Makefile wx/object macros. No project build or test command was run.
- Stop condition: elapsed work remained below 30 minutes, with no unresolved command issue and no failed focused attempt requiring escalation.

## Planning Handoff

Planning should treat `9759803a0c0af198a1937c04014b0ee2339ffab5` as the exact verified upstream-master SHA and `1141c2101d9a0a6ecc86eba258a444bdb0eaaaf2` as the exact active integration HEAD. The merge base is upstream/master, and integration is 23 commits ahead with no build/CI-file diff. The immediate base-predecessor decision remains open.

The existing CI evidence supports a wx objects build and UnitTests run, but not actual green-run evidence or explicit Xvfb/Pillow setup reproducibility. The planning agent should map:

- PR 1 base and predecessor,
- whether smoke extends `build_and_test` or uses separate CI ownership,
- explicit Xvfb and Pillow package/setup requirements,
- preservation of UnitTests grading and artifact behavior,
- and fresh baseline/artifact evidence from a later approved implementation gate.

No implementation ordering or acceptance criterion is chosen here.

## Sources

- Local Git repository: `/home/jeff/ucblogo-copilot/ucblogo-code` (top-level verified 2026-12-04 UTC).
- `/home/jeff/ucblogo-copilot/ucblogo-code/.github/workflows/ci.yaml:7-70`
- `/home/jeff/ucblogo-copilot/ucblogo-code/configure.ac:17-25,37-77,115-126,137-145`
- `/home/jeff/ucblogo-copilot/ucblogo-code/Makefile.am:17-25,46-56,75-79`
- `/home/jeff/ucblogo-copilot/.github/workflows/development-orchestration.md`
- `/home/jeff/ucblogo-copilot/.github/skills/ucb-logo-build-deploy/references/upstream-roadmap.md`
- `/home/jeff/ucblogo-copilot/docs/plans/wasm-upstream-pr-1-wx-smoke.md`
- `/home/jeff/ucblogo-copilot/docs/research/README.md`
- GitHub API: `https://api.github.com/repos/jrincayc/ucblogo-code/commits/master`, publisher GitHub, commit date 2026-11-22 UTC, fetched 2026-12-04 UTC.

**Elapsed:** approximately 5 minutes by 2026-12-04 01:53 UTC. **Retry count:** 0. **Decomposition count:** 0. **Blockers:** live run/package evidence and predecessor disposition remain unavailable or unverified. **Next action:** return this report to the Development Orchestrator for planning; no implementation stage may begin from this report alone.
