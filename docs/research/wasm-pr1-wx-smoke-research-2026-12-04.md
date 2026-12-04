# Research Findings: PR 1 wx smoke and CI-owned visual baselines

**Status:** Partial
**Researched:** 2026-12-04 (UTC)
**Question:** What verified evidence, reusable behavior, constraints, gaps, and risks should inform the Plan stage for upstream WASM integration Phase 1 PR 1?
**Scope and assumptions:** Read-only research only. The source repository is
`/home/jeff/ucblogo-copilot/ucblogo-code`; no separate checkout was used. The
current upstream source baseline is evaluated at local/public
`upstream/master`, and the frozen `wasm` ref is treated as source inventory, not
as an upstream-approved implementation. No build, test, package installation,
CI mutation, generated-artifact mutation, branch operation, or remote-history
mutation was performed. The report is Partial because corrected-driver
execution and the required negative-path evidence are unavailable on current
upstream master within the approved read-only scope.

Scope correction: active PR 1 uses Text, Graphics, and File I/O with five
captures. The HTML-string/literal-markup capture is deferred. References to a
four-scene/six-stage suite below describe frozen-snapshot history only.

## Key Findings

1. **[direct observation, High]** The required source root resolves to
   `/home/jeff/ucblogo-copilot/ucblogo-code`. Its worktree is clean on local
   branch `integration` at
   `1141c2101d9a0a6ecc86eba258a444bdb0eaaaf2`; local
   `upstream/master`, local `origin/master`, and the public upstream master
   resolved at research time to
   `9759803a0c0af198a1937c04014b0ee2339ffab5`. The integration branch is
   23 commits ahead and zero behind that upstream master. [E01-E03]

2. **[direct observation, High]** The host wrapper's gitlink points to the same
   `integration` commit. The frozen `wasm` branch is
   `7bb80bbda33063ef69383e5d5e4bff5957c72b7f`, with common base
   `f0ca245e5215f39de7e24252fd2b1946c321c772`. Relative to that common base,
   `integration` is 25 commits to the right and `wasm` is 512 commits to the
   right; the branches are materially divergent. PR-1-relevant upstream files
   (`ci.yaml`, `configure.ac`, `Makefile.am`, `.gitignore`) are identical
   between the integration worktree and upstream master. [E02-E05]

3. **[documented fact, High]** Upstream master currently has one wx job:
   `Build and Test (libwxgtk3.2-dev)`. It installs the existing dependencies,
   runs `autoreconf --install`,
   `./configure --enable-objects --enable-gitid --disable-docs`, then `make`;
   “objects” is a configure profile, not a separate Make target. The job runs
   `UnitTests.lg` under `xvfb-run`, grades with `awk`, and always archives the
   result file. The exact public run at the researched master SHA succeeded on
   2026-11-22. [E06-E08]

4. **[direct observation, High]** A four-scene/six-stage wx smoke implementation
   exists only on the frozen `wasm` ref, not on upstream master or the current
   integration worktree. It contains the six planned names and 1024x768x24
   Xvfb geometry, uses Pillow for conversion/comparison, launches its own
   Xvfb, coordinates Logo stages with marker/acknowledgement files, and
   emits/compares six captures. [E09-E12]

5. **[documented fact, Medium-High]** Historical evidence on the frozen branch
   includes a successful CI smoke run at commit `85aa4cf…`: all four scenes
   completed, the committed README records `0.000%` change for all six stages,
   and the public run/job metadata records successful installation, wx build,
   unit, smoke, and archive steps. The ratio values are recorded in the
   repository, not independently re-read from raw logs in this pass. [E13-E14]

6. **[documented fact, High]** The immediately preceding frozen-branch CI run
   failed specifically at “Run wx Smoke Tests” after the build and 105-unit
   wx step succeeded, while “Archive Test Results” also succeeded. Repository
   records identify the failure as two deliberate/known visual mismatches and
   show that later stages were captured. This is usable historical mismatch
   and failure-artifact evidence, but not a current-master run. [E15]

7. **[direct observation, High]** The reusable driver is not yet the full PR-1
   contract. It has no structured per-stage report or `artifact-index.md`,
   no explicit script-completion marker, no Xvfb log, no baseline copies in the
   artifact path, no artifact retention or `if-no-files-found` setting, and no
   persisted negative-path tests. A process still alive after the 10-second
   post-capture wait is treated as success and then force-stopped. [E11,
   E16-E18]

8. **[inference, High]** Enough evidence exists to produce a bounded Plan, but
   not to claim implementation readiness or current-master reproducibility.
   The Plan must account for fresh-current-master baseline provenance and the
   explicitly unresolved lifecycle/negative-path semantics. [E14-E18]

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E01 | Source repository root, branch, commit, and cleanliness were verified before source/Git inspection. `integration` was at `1141c2101d9a0a6ecc86eba258a444bdb0eaaaf2` with no porcelain changes. | direct observation | High; direct `git rev-parse` and `git status --porcelain=v2` | Read-only Git commands, 2026-12-04 01:28 UTC; `/home/jeff/ucblogo-copilot/ucblogo-code` | Establishes the exact research worktree and avoids using an unrelated checkout. |
| E02 | Host `main` was clean at `00c1f0b192ea86529a0581641c732409d53df537`, was 6 ahead of its configured `origin/main`, and its `ucblogo-code` gitlink was exactly `1141c210…`. | direct observation | High; direct host status and `ls-tree`/`submodule status` | Host wrapper Git commands, 2026-12-04 01:28 UTC | Confirms the source snapshot pinned by the wrapper. |
| E03 | Local `upstream/master` and `origin/master` were both `9759803a0c0af198a1937c04014b0ee2339ffab5`; `git ls-remote` of the public upstream returned the same SHA. | direct observation | High; local and public read-only refs agree | `git rev-parse`, `git ls-remote`, 2026-12-04 01:30 UTC; public URL `https://github.com/jrincayc/ucblogo-code.git` | Exact base identity; should be refreshed at later stage boundaries. |
| E04 | `integration` is 23 ahead and 0 behind `upstream/master`. Its merge base with `wasm` is `f0ca245…`; `HEAD...wasm` is 25/512 and `upstream/master...wasm` is 2/512. | direct observation | High; direct merge-base and rev-list counts | Read-only Git commands, 2026-12-04 01:28-01:29 UTC | Frozen smoke evidence is divergent source inventory, not a current-master patch set. |
| E05 | The integration-only diff contains ASAN/GC/makehelp/test changes, while `git diff upstream/master -- ci.yaml configure.ac Makefile.am .gitignore` was empty. | direct observation | High; exact diff command exited 0 for the PR-1-relevant files | Read-only Git diff, 2026-12-04 01:33 UTC | Current job/build evidence can be attributed to upstream master rather than integration-only behavior. |
| E06 | Current upstream `ci.yaml` defines one wx build-and-test matrix job with a 5-minute timeout, existing package install, the exact configure/make commands, `xvfb-run`, `awk`, and an always-run artifact upload. | documented fact | High; exact checked-in workflow and public successful run | [`ucblogo-code/.github/workflows/ci.yaml`, lines 13-70](../../ucblogo-code/.github/workflows/ci.yaml#L13-L70), at `9759803…`; upstream run `45046328395`, 2026-11-22 | Defines the job and YAML region PR 1 would couple to. |
| E07 | Public upstream run `45046328395` at `9759803…` completed successfully; the sole job was `Build and Test (libwxgtk3.2-dev)` and its install/build/unit/grade/archive steps succeeded. | documented fact | High for step status; GitHub run metadata | [GitHub run metadata](https://api.github.com/repos/jrincayc/ucblogo-code/actions/runs/45046328395), [job metadata](https://api.github.com/repos/jrincayc/ucblogo-code/actions/runs/45046328395/jobs), published 2026-11-22 | Confirms the existing job is currently operational without proving the proposed smoke driver. |
| E08 | `--enable-objects` defines `OBJECTS=1` and adds `obj.c`; default-enabled wx defines `HAVE_WX` and selects wx C++ sources plus `wxterm.c`. `GITID` selects `git.c`; `--disable-docs` disables docs. There is no standalone objects Make target. | documented fact | High; exact Autoconf/Automake source | [`configure.ac`, lines 17-66](../../ucblogo-code/configure.ac#L17-L66); [`Makefile.am`, lines 19-58](../../ucblogo-code/Makefile.am#L19-L58), at `9759803…` | Identifies the effective target profile and the missing explicit wx assertion in the current job. |
| E09 | Current master/integration contain no `tests/native/wx_smoke.py`, baseline directory, or `tests/native/` tree. The frozen `wasm` ref contains `wx_smoke.py`, README, six baselines, and two diagnostic PNGs. | direct observation | High; current tree glob and `git ls-tree` of frozen ref | `git ls-tree -r -l wasm tests/native`, 2026-12-04 01:30 UTC; source ref `7bb80bb…` | The PR source is a transplant from snapshot evidence, not an existing upstream file edit. |
| E10 | The frozen smoke defines exactly four scenes and six stages: text before/after clear; graphics shapes/background; file-I/O roundtrip; HTML-string markup. Stable filenames are derived from scene/stage names. | documented fact | High; exact script definitions | [`wasm:tests/native/wx_smoke.py`, lines 34-123](https://github.com/n1ywb-1/ucblogo-code/blob/7bb80bbda33063ef69383e5d5e4bff5957c72b7f/tests/native/wx_smoke.py#L34-L123) | Historical frozen inventory only; active PR 1 uses five names and defers HTML-string. |
| E11 | Driver lifecycle: own 1024x768x24 Xvfb on displays 90-189; 30s first/stage waits, 1s settle, `xwd` root capture, Pillow decode, 10s post-capture exit wait; launched processes use new process groups and are terminated in `finally`. The generated script writes `wait 60` then `bye`. | direct observation | High; exact script control flow | [`wasm:wx_smoke.py`, lines 126-255 and 256-357](https://github.com/n1ywb-1/ucblogo-code/blob/7bb80bbda33063ef69383e5d5e4bff5957c72b7f/tests/native/wx_smoke.py#L126-L357) | Defines startup/capture/process behavior and its failure boundaries. |
| E12 | Comparison treats a channel delta >16 as changed and fails above 0.25% of baseline bounding-box pixels; it emits an amplified diff only for a failed size-compatible comparison. Missing baselines, mismatches, and size mismatches accumulate while acknowledgement continues; a single-color capture returns immediately. | direct observation | High; exact code | [`wasm:wx_smoke.py`, lines 149-175 and 274-310](https://github.com/n1ywb-1/ucblogo-code/blob/7bb80bbda33063ef69383e5d5e4bff5957c72b7f/tests/native/wx_smoke.py#L149-L310) | Exposes continuation and artifact behavior for visual failures versus other capture failures. |
| E13 | The six frozen baselines are historical 1024x768 RGB PNGs. The byte sizes, Git blob IDs, and SHA-256 identities are listed below. Two nested `diagnostics/` PNGs are explicitly not baselines. | direct observation | High; `git ls-tree`, `file -`, and SHA-256 over Git blobs | `tests/native/wx-smoke-baseline/*` at `wasm@7bb80bb…`; [baseline README, lines 1-40](https://github.com/n1ywb-1/ucblogo-code/blob/7bb80bbda33063ef69383e5d5e4bff5957c72b7f/tests/native/wx-smoke-baseline/README.md#L1-L40) | Confirms frozen geometry/name history only; active PR 1 uses five baselines and defers HTML-string. |
| E14 | Historical frozen-branch run `43967048973` at `85aa4cf…` was successful, including “Run wx Smoke Tests” and artifact upload. The committed README states all six ratios were `0.000%` and the wx unit count was 105. | documented fact + direct metadata observation | High for job/step status; Medium-High for ratios because raw logs were not parsed in this pass | Frozen [baseline README, lines 27-35](https://github.com/n1ywb-1/ucblogo-code/blob/7bb80bbda33063ef69383e5d5e4bff5957c72b7f/tests/native/wx-smoke-baseline/README.md#L27-L35); [run metadata](https://api.github.com/repos/n1ywb-1/ucblogo-code/actions/runs/43967048973), [jobs](https://api.github.com/repos/n1ywb-1/ucblogo-code/actions/runs/43967048973/jobs), [artifacts](https://api.github.com/repos/n1ywb-1/ucblogo-code/actions/runs/43967048973/artifacts), 2026-11-16 | Positive-path provenance available for the snapshot implementation. |
| E15 | Frozen run `43966352257` at `7ad7bec…` failed at “Run wx Smoke Tests,” and its subsequent artifact upload succeeded. The run artifact was `Logo Unit Test Results with libwxgtk3.2-dev` and included `reports/wx-smoke/`. | direct metadata observation + documented explanation | High for step and archive status; Medium for exact mismatch explanation | [Run/jobs](https://api.github.com/repos/n1ywb-1/ucblogo-code/actions/runs/43966352257/jobs), [artifacts](https://api.github.com/repos/n1ywb-1/ucblogo-code/actions/runs/43966352257/artifacts); [`docs/plans/wx-smoke-ci.md`, lines 10-18 and 53-57](../plans/wx-smoke-ci.md#L10-L18), 2026-11-16 | Existing evidence that visual mismatch makes CI fail and diagnostics still upload. |
| E16 | Frozen workflow installed `python3-pil`, `x11-apps`, `x11-utils`, `xauth`, and `xvfb`; ran the driver with `LOGOLIB`, `TMPDIR=reports/wx-smoke`, `pipefail`, and tee to `results.txt`; uploaded the directory on `always()`. Its wx job timeout was increased to 10 minutes. | documented fact | High; checked-in workflow plus successful historical install/smoke steps | [`wasm:.github/workflows/ci.yaml`, lines 70-139](https://github.com/n1ywb-1/ucblogo-code/blob/7bb80bbda33063ef69383e5d5e4bff5957c72b7f/.github/workflows/ci.yaml#L70-L139) | Reusable setup and paths; not a wholesale current-master workflow transplant because snapshot adds WASM-only build flags. |
| E17 | No persisted automated negative-path test file exists around `wx_smoke.py`; wrapper planning explicitly marks withheld acknowledgement, early exit, polling exhaustion, completion/correct cleanup, and process ownership as pending. The code covers several branches but that is not executed test evidence. | direct observation + documented fact | High that evidence is absent; local search found no negative-path harness | [`wx-smoke-ci.md`, lines 68-85 and 103-113](../plans/wx-smoke-ci.md#L68-L113); frozen `tests/native` tree contains only `wx_smoke.py` and `pty_terminal.py` | Major Plan-stage uncertainty and QA evidence gap. |
| E18 | Existing snapshot automation lacks `artifact-index.md`, structured per-stage results, Xvfb logs, tracked-baseline copies in the artifact, `retention-days`, and `if-no-files-found: error`; these are all required or contemplated by the PR-1 plan. It has no explicit completion marker, and a still-open GUI after the exit timeout returns success if no earlier errors exist. | direct observation + documented constraint | High; code/workflow compared with the approved-input plan | `wx_smoke.py` lines 301-313; frozen `ci.yaml` lines 123-139; [`wasm-upstream-pr-1-wx-smoke.md`, lines 31-68 and 100-113](../plans/wasm-upstream-pr-1-wx-smoke.md#L31-L113) | Separates reusable plumbing from missing PR-1 requirements. |
| E19 | The upstream checkout's `.gitignore` has no `reports/` rule. The frozen ref's broad `reports/` ignore belongs to the much larger Web/snapshot diff. Running the planned output path directly on upstream master would therefore create unignored local output unless another scoped mechanism is selected. | direct observation | High; exact ignore-file diff | [`ucblogo-code/.gitignore`, lines 1-38](../../ucblogo-code/.gitignore#L1-L38); `git diff upstream/master..wasm -- .gitignore`, 2026-12-04 01:32 UTC | Coupling that the Plan must explicitly resolve within scope. |
| E20 | Historical native evidence says a wx process remaining open after `bye` is observed behavior and that expecting process exit is not a valid success criterion; the PR-1 plan still lists “GUI remains open” and script-completion/process-cleanup separation as validation items. | documented conflict | High that records conflict; causation/desired policy remains unknown | [`historical-native-build-evidence.md`, lines 614-620 and 674-681](../plans/historical-native-build-evidence.md#L614-L681); [`wasm-upstream-pr-1-wx-smoke.md`, lines 100-113](../plans/wasm-upstream-pr-1-wx-smoke.md#L100-L113) | Requires an explicit semantic decision, not an inferred implementation choice. |

### Baseline inventory at `wasm@7bb80bb…`

All six are 1024 x 768, 8-bit/color RGB, non-interlaced PNGs.

| Stable name | Bytes | Git blob | SHA-256 |
| --- | ---: | --- | --- |
| `text-before-clear.png` | 13,857 | `2f7eeea6cdc2f4d2d1d73c8ef9d1e0033451ecd1` | `8e70779628258b4988888d351ef890f50de637ab508d48ed81efdc54fde880df` |
| `text-after-clear.png` | 7,806 | `59e142185c52b2383fa3b956eb13b62f009bdb25` | `44bae855a5cd8cd763f4584e84f31e1b43dbfd07ae1a4341c745b2471718ef53` |
| `graphics-shapes.png` | 7,598 | `aa3b4730de503832480e9cd6c7c53aa8c88d9811` | `99a5fad8eb73bcb30411530cee88d6ba776b871f1d66154ac8cfea2b20c42db0` |
| `graphics-background.png` | 8,506 | `7d5e0ec5158080df2749149ddbf2d0a4cfff48f4` | `e75f305ea8e366e32080e684a6cc4450cc89afe33965b26a1f51ed8d74efc814` |
| `fileio-roundtrip.png` | 7,191 | `29c55fbc07b9f926aaf04cdb1aa5d86cab3fb5a4` | `2c97a3117569136d3a9ffd654b95c1e7a4fc0aa713a0539a769fea3b99ffef8f` |
| `htmlstring-markup.png` | 12,537 | `d90ef3c41a4be8a6bffb9d6541c39cb94f265ea0` | `d28a2509a4f8de7b224720fde8f369d3079bfe9dca0a4be7ef627c0a8b8b9f8b` |

The two nested diagnostics are `diagnostics/text-after-clear-timeout.png`
(13,538 bytes, blob `ab2fd1f…`) and
`diagnostics/graphics-background-timeout.png` (7,902 bytes, blob
`43b78ca…`). The baseline README labels them historical, not expected output;
the active PR 1 plan calls for only five root baselines: Text, Graphics, and
File I/O. HTML-string is restored only at a later approved Phase 4 gate. [E13]

### Read-only command evidence

| UTC time/result class | Command(s) | Result |
| --- | --- | --- |
| 2026-12-04 01:28Z | `git -C /home/jeff/ucblogo-copilot/ucblogo-code rev-parse --show-toplevel` | Exact approved source path. |
| 2026-12-04 01:28Z | Source/host `git status --porcelain=v2 --branch`, `rev-parse`, `ls-tree`, `submodule status` | Both worktrees clean; source `integration@1141c210…`; host gitlink identical. |
| 2026-12-04 01:28-01:30Z | `merge-base`, `rev-list --left-right --count`, `for-each-ref`, `git ls-remote` | Upstream/public master `9759803…`; integration 23/0; frozen relationships as recorded in E04. |
| 2026-12-04 01:30-01:33Z | `git ls-tree`, `git grep`, `git show`, and `git diff` on current/frozen refs | No current smoke files; frozen implementation inventory and exact PR-relevant file identity established. |
| 2026-12-04 01:30Z | `git cat-file blob ... | file -` and `sha256sum` for six baselines | All 1024x768 RGB; hashes in the baseline table. |

## Options and Trade-offs

The following are decision alternatives for planning, not implementation
recommendations.

| Decision | Option A and trade-off | Option B and trade-off | Evidence |
| --- | --- | --- | --- |
| Baseline ancestry | Use the frozen PNG bytes as starting candidates. Benefit: known six-name inventory and historical `0.000%` CI comparison. Cost: they came from the divergent fork snapshot, not current upstream master. | Generate/review candidates in a fresh CI run of corrected current-master wiring, as the approved PR plan requires. Benefit: correct provenance/geometry for the PR. Cost: baseline refresh and visual approval become part of PR preparation. | E04, E13-E14; PR plan lines 29-53 and 91-98 |
| Existing-driver reuse | Port the frozen 357-line driver and harden in place. Benefit: preserves proven scenes, thresholds, and command format. Cost: lifecycle and reporting limitations remain coupled to an old implementation. | Reconstruct the same narrowly bounded behavior with explicit lifecycle/reporting boundaries. Benefit: avoids inheriting conflated behavior. Cost: loses direct byte-for-byte relationship to the only successful historical driver and increases review surface. | E10-E18 |
| GUI remains open after capture | Treat confirmed `bye` completion followed by a live GUI as pass plus forced cleanup. Consistent with historical maintainer evidence and current driver. Risk: without a completion marker, a hung script can look equivalent. | Treat the live process as failure even after a completion marker. Stronger leak detection, but conflicts with the historical statement that wx exit is not a valid success criterion. | E11, E18, E20 |
| Artifact organization | Extend the existing mixed unit/smoke artifact and its established name. Minimum YAML change, but baseline/index discovery is less clear. | Create a distinct smoke artifact. Better review identity, but introduces another action/path/name convention. | E06, E15-E18 |
| Report output hygiene | Add a narrow ignore rule for the mandated `reports/wx-smoke` output. Keeps local runs from dirtying the tree, but changes an additional shared file. | Keep `.gitignore` unchanged and require another output/cleanup convention. Avoids shared-file scope, but may create stale local artifacts or make the documented path dirty. | E19; PR plan scope lines 16-26 |
| Negative-path proof | Preserve one-off/mock probes as CI-only or script-internal checks. Benefit: keeps a single executable. Cost: test mechanics are embedded and can be harder to review. | Persist focused tests or fixtures around driver functions/process control. Benefit: repeatability and auditable discrimination. Cost: additional test file(s) beyond the named frozen implementation. | E17-E18 |

## Conflicts and Counterevidence

1. **Snapshot success is not current-master evidence.** The only six-stage
   `0.000%` run was on `n1ywb-1/ucblogo-code` frozen-branch commit `85aa4cf…`,
   while current upstream `9759803…` is the intended base. The plan itself says
   the corrected driver and baselines must be fresh and CI-owned. [E03, E04,
   E14]

2. **A remaining GUI process has two interpretations.** Historical evidence
   says expecting wx to exit after `bye` is invalid; the current driver treats a
   timeout as success and cleans up. The PR-1 validation list nevertheless
   places “GUI remains open” among cases to exercise. A pass/fail disposition
   requires a confirmed script-completion channel and a human semantic decision.
   [E11, E18, E20]

3. **Existing historical artifacts satisfy only part of the new artifact
   contract.** The frozen workflow retained captures, scripts, logs,
   acknowledgements, and `results.txt`, but did not archive tracked baselines or
   create `artifact-index.md`; it also omitted explicit retention and missing
   file policy. [E16, E18]

4. **The frozen CI build flags are not directly reusable as a block.**
   `--disable-wasm` exists in the snapshot build system but not in upstream
   `configure.ac`; snapshot `all` behavior also differs, so its explicit
   `make regenerate-help-index` should not be copied without a master-specific
   review. Reusable wx/Pillow setup is the package/smoke/archive portion, not
   the entire build step. [E08, E16]

5. **The current upstream job does not assert wx selection.** It relies on
   wx's default-enable configuration and installed package, while the frozen
   workflow added `grep -Eq '^#define HAVE_WX 1$' config.h`. The public current
   job succeeded, but that status alone does not establish macro selection
   from inspectable unit output. [E06-E08, E16]

## Constraints and Dependencies

- **Source/topology:** Work from the upstream source submodule, with exact
  `upstream/master` rechecked at later boundaries. Do not treat the frozen
  `wasm` branch as a continuing implementation branch. [E01-E05]
- **Scope policy:** PR 1 is the first native Python/Pillow acceptance pilot.
  Later PRs remain outside this research and are governed by upstream
  disposition of PR 1. No upstream approval/disposition was found. See
  [`wasm-upstream-pr-1-wx-smoke.md`](../plans/wasm-upstream-pr-1-wx-smoke.md)
  and [`wasm-upstream-phase-1.md`, lines 21-31](../plans/wasm-upstream-phase-1.md#L21-L31).
- **Build profile:** Existing upstream objects/wx job; `--enable-objects`,
  `--enable-gitid`, `--disable-docs`, and default wx. Product C/Autotools
  changes are not part of the PR-1 plan. [E06-E08]
- **CI-only visual ownership:** Six baselines must be derived from a fresh CI
  run for the corrected driver. Historical local captures differed by
  2.494%-10.225%; they are not replacement baselines. Baseline README and
  [`wasm-upstream-phase-0-report.md`, lines 127-154](../plans/wasm-upstream-phase-0-report.md#L127-L154).
- **Platform:** Existing and historical evidence is Linux
  `ubuntu-latest`/GTK wx/Xvfb at 1024x768. Windows/macOS parity is not
  established and is outside this PR's evidenced platform scope.
- **System packages:** Historical GitHub Ubuntu installation of `python3-pil`,
  `x11-apps`, `x11-utils`, `xauth`, and `xvfb` succeeded on 2026-11-16.
  Availability against a future rolling `ubuntu-latest` is a dependency, not
  a current guarantee. [E14-E16]
- **Artifact contract:** Stable PNG names, baselines, fresh captures, mismatch
  PNGs, `results.txt`, generated scripts/acks, logs, and `artifact-index.md`
  are all planning inputs. Historical workflow coverage is incomplete.
  [E10, E16, E18]
- **Process/output stability:** The script hardcodes screen depth/geometry,
  display range, timing, threshold, root-window capture, and path coupling.
  It suppresses Xvfb stderr and uses no output-dir purge. [E11-E12]
- **Visual classification:** The intended PR does not change product rendering;
  it introduces regression artifacts for existing UI. The five active baseline images
  still require the human maintainer's explicit visual approval under the
  approved PR policy. This is evidence for planning, not a design/QA verdict.

## Unknowns and Unverified Items

- **Current-master smoke execution:** The corrected frozen driver was not
  rechecked against upstream master; the no-build scope prohibited doing so.
- **Fresh approved baselines:** The six existing PNGs have historical CI
  provenance, but no fresh CI run at `9759803…` or an implementation
  candidate. Their continued visual suitability is unknown.
- **Raw log values/tool versions:** Public run status, steps, and committed
  ratios were inspected, but the raw action logs were not downloaded or parsed.
  Exact wx, Xvfb, Pillow, Python, font, GTK, and theme versions for the
  historical run are therefore unverified here.
- **Negative paths:** Matching and visual mismatch have historical CI
  evidence. Missing baseline, withheld acknowledgement, early process exit,
  acknowledgement-poll exhaustion, completion-marker behavior, and stale
  process/acknowledgement failure remain unexercised or unrecorded. [E17]
- **Post-`bye` semantics:** No explicit completion marker exists, and the
  desired pass/fail rule for a live GUI is unresolved. [E20]
- **Process cleanup strength:** `SIGTERM` then `SIGKILL` is implemented for
  launched process groups, but no current evidence proves no descendant leak
  for negative paths; the final wait result is not asserted.
- **Artifact discoverability:** Exact Markdown link semantics inside a v4
  artifact download, and the expected distinction between separate and mixed
  artifacts, are not established.
- **Apt/rolling-runner stability:** Historical package installation succeeded,
  but package/version availability and rendering stability on a later
  `ubuntu-latest` are not verified.
- **Model/cloud setting:** “MAI Code 2 Flash, maximum effort” was requested by
  the parent contract but is not independently observable from this local
  response environment. It is unverified, not claimed.
- **Upstream disposition:** No maintainer approval, PR outcome, or acceptance of
  Python/Pillow for upstream native tooling is established.

## Search Coverage and Limitations

- **Workspace/local Git categories searched:** approved wrapper plans,
  orchestration contract, build/research skills, upstream workflow,
  `configure.ac`, `Makefile.am`, `.gitignore`, `tests/native` inventories,
  frozen-ref source/history, PNG Git blobs, and relevant wrapper reports.
- **Search terms/cases:** `wx_smoke`, `wx smoke`, `Xvfb`, `xvfb-run`, `Pillow`,
  `ImageChops`, `python3-pil`, `artifact-index`, `upload-artifact`,
  acknowledgement/early-exit/polling/stale-process terms, screenshot names,
  and the historical frozen-baseline inventory versus the active five names.
- **Public sources:** read-only `git ls-remote`, GitHub Actions run/job/artifact
  APIs for upstream and frozen-branch runs. No authentication or live-service
  testing was performed.
- **Stopping point:** Focused follow-up searches for persisted smoke negative
  tests, artifact indexing, and lifecycle evidence added no new material
  after the cited plan/code/history records. This was a bounded search, not an
  exhaustive repository or maintainer-history audit.
- **Prohibited work not performed:** no build, tests, package installation,
  branch operation, commit, remote fetch/mutation, push/PR, CI run, or
  generated-artifact change.
- **Progress record:** 20:28 EST source-root/topology verification; 20:31 EST
  baseline/driver inventory; 20:34 EST historical CI and gap separation;
  20:36 EST report synthesis. Work remained read-only and no network
  interruption was observed.

## Planning Handoff

### Concrete goal and ownership

- Goal: inform a plan that can make the existing upstream wx objects job run a
  three-scene/five-stage Linux wx smoke, compare against CI-owned baselines, and
  retain reviewable diagnostics without changing UCB Logo behavior.
  HTML-string/literal-markup coverage is deferred.
- Affected product ownership: wx smoke/test infrastructure and existing CI
  workflow only. No intended C, evaluator, graphics, test-suite, build-profile,
  terminal, PTY, ASAN, Node, Web, deployment, or generated-product behavior
  change.
- The visual baseline/appearance decision remains a maintainer-owned approval;
  this research does not grant it.

### Verified constraints

1. Current upstream master is `9759803…`; PR-1 smoke files are absent there.
2. The current wx job's successful public baseline is run `45046328395`, and
   its exact current commands are in `ci.yaml` lines 37-70.
3. Six frozen baseline names and 1024x768 geometry are historical frozen-snapshot
   inventory only. Active PR 1 has five baselines and no HTML-string PNG.
4. Historical successful and mismatching smoke runs exist on a divergent
   frozen ref, not on current upstream master.
5. Python/Pillow/Xvfb package installation, root capture, and report-directory
   retention have historical CI precedent.
6. Required structured stage/index/retention/negative-path evidence is not
   already present.

### Scope boundary

**Likely PR-1 source changes**

- `tests/native/wx_smoke.py` (new upstream file or its hardened equivalent).
- `tests/native/wx-smoke-baseline/README.md`.
- Exactly five root PNG baselines:
  `text-before-clear.png`, `text-after-clear.png`, `graphics-shapes.png`,
  `graphics-background.png`, and `fileio-roundtrip.png`.
- `.github/workflows/ci.yaml` in the existing wx job.
- A generated `reports/wx-smoke/artifact-index.md` (or equivalent output
  produced by an in-scope source file) and `results.txt`; the plan does not
  authorize committing these generated run products.

**Potential shared coupling requiring an explicit boundary decision**

- `.gitignore`: current master does not ignore `reports/`; the approved plan
  mandates a report path. The Plan stage should decide whether a narrow
  report ignore is directly necessary or whether another scoped convention
  avoids modifying this shared file.
- Artifact step naming: existing unit result upload can be extended, or a
  separate smoke artifact can be introduced. Neither is established.

**Do not include**

- `tests/native/pty_terminal.py`; terminal jobs; Logo suite grading expansion;
  `configure.ac`; `Makefile.am`; C source; `UnitTests*.lg`; docs/manuals;
  historical `diagnostics/` PNGs; Node/npm; Web/WASM/runtime/browser work;
  deployment; or host planning files.
- The frozen workflow's WASM-specific build options, terminal jobs, Web jobs,
  and broad `.gitignore` additions.

### Risks and uncertainties for the planner

- High: baseline freshness/current-master relevance and rolling-runner visual
  drift.
- High: no completion marker; “hung before `bye`,” “completed `bye` but GUI
  remains,” and “forced cleanup” can collapse into one external state.
- High: new artifact contract is only partially represented by historical
  workflow/output.
- Medium: Xvfb startup is judged by socket existence and has no retained
  server log; `xwd`/driver failures have platform/dependency coupling.
- Medium: output directory is not purged and current master does not ignore it;
  local/self-hosted reruns can retain stale files.
- Medium: job duration rises from a 5-minute wx job to a historical 10-minute
  profile with a 3-minute smoke step; timing budget is coupled to four process
  launches plus negative-path validation.
- Medium: explicit target identity (`HAVE_WX`, `OBJECTS`, and GITID behavior)
  is easier to assert than current unit success alone.
- Governance: no upstream disposition, maintainer baseline approval for a new
  run, or Python/Pillow acceptance is established.

### Recommended Plan inputs

- Treat frozen `wasm` smoke code/baselines as evidence and candidate source,
  not as an already merged or current-master implementation.
- Carry the current master SHA, current workflow commands, source macro mapping,
  stable filename/hash inventory, and historical run IDs into the Plan.
- Include distinct Plan decisions for fresh baseline provenance, stage-level
  result schema/index, artifact identity/content, lifecycle/completion
  semantics, Xvfb/app logging, stale-output/process handling, and negative
  path discrimination.
- Keep target verification, visual baseline comparison, unit preservation, and
  artifact inspection independently observable rather than inferred from one
  aggregate exit status.
- **Readiness recommendation:** Proceed to the Plan stage. The evidence is
  sufficient to bound files, reuse proven workflow primitives, and enumerate
  implementation-independent decisions. The report remains Partial because
  runtime/current-master and negative-path validation cannot be supplied by
  this read-only Research task; those are not reasons to invent a result.

### Open questions for the human

1. After a positively verified completion marker, should a wx GUI that remains
   open be a pass followed by cleanup (historical behavior) or a failed
   lifecycle test (the PR wording's negative-path interpretation)?
2. Does the approved PR-1 scope permit a narrow `.gitignore` rule for
   `reports/wx-smoke`, or should the plan avoid a shared-file change?
3. Should smoke diagnostics be a separate `wx-smoke` artifact or remain in the
   existing `Logo Unit Test Results with <wx>` artifact?
4. Who/what constitutes explicit maintainer approval for the fresh
   CI-generated six-baseline set on the upstream PR revision?
5. Should artifact retention be exactly 14 days (the proposed example) or a
   different explicit repository-approved value?
6. Is a separate persisted negative-path test file within scope, or must the
   PR achieve that proof through the driver and CI fixture inputs only?

### QA checklist inputs

These are evidence checks the Plan/QA stages can instantiate, not a QA verdict:

- Exact source SHA, host gitlink identity, branch relationship, and clean state.
- Current job's `OBJECTS`/`HAVE_WX` profile, not merely process exit.
- Six exact stable names, dimensions, and approved fresh-CI identities.
- Matching, deliberate mismatch, missing baseline, and size-mismatch behavior.
- Withheld acknowledgement and exhausted polling as nonzero, diagnostic
  outcomes.
- Early app exit, startup/Xvfb failure, `xwd` failure, and no false pass.
- Confirmed script completion separated from process exit and forced cleanup.
- Live-process cleanup and stale prior process/output/acknowledgement isolation.
- All later stages captured after a normal visual mismatch.
- Presence, readability, relative-link resolution, and identity of
  `artifact-index.md`, `results.txt`, baselines, fresh captures, diff PNGs,
  scripts, acknowledgements, app logs, and Xvfb logs.
- `if-no-files-found`/retention policy and upload behavior on both failure and
  success.
- Complete diff limited to the named smoke/baseline/workflow scope plus any
  explicitly approved shared-file exception.

### Git status/diff summary

- **Initial source status (2026-12-04 01:28 UTC):** clean
  `integration@1141c210…`; no source/workflow/generated-artifact diff.
- **Initial host status (same time):** clean `main@00c1f0…`, 6 commits ahead
  of its configured remote; no staged/unstaged/untracked report change.
- **Final host status (2026-12-04 01:45 UTC):** host `main` advanced
  concurrently to `3c71c048f8db69617ce71ca9104f3c29ae608709` (7 ahead)
  through commit `Document Logo language improvement ideas`, adding only
  `docs/plans/logo-language-improvement-ideas.md`. That file and commit were
  not created or modified by this research task. The report remains the only
  untracked task-owned path.
- **Final source status (same time):** clean
  `integration@1141c2101d9a0a6ecc86eba258a444bdb0eaaaf2`; no source
  diff.
- No source, test, build, workflow, CI, baseline, or generated artifact was
  modified during research.

## Sources

1. UCB Logo upstream source at `9759803a0c0af198a1937c04014b0ee2339ffab5`:
   `.github/workflows/ci.yaml`, `configure.ac`, `Makefile.am`, `.gitignore`,
   `/home/jeff/ucblogo-copilot/ucblogo-code`; inspected 2026-12-04 UTC.
2. Frozen source ref `wasm@7bb80bbda33063ef69383e5d5e4bff5957c72b7f`:
   `tests/native/wx_smoke.py`,
   `tests/native/wx-smoke-baseline/README.md`, six historical baseline PNGs, and
   `.github/workflows/ci.yaml`; inspected with read-only Git, 2026-12-04 UTC.
3. GitHub Actions, “CI” upstream run 45046328395 and job 137281634345, GitHub
   (public run metadata), 2026-11-22:
   [run](https://api.github.com/repos/jrincayc/ucblogo-code/actions/runs/45046328395),
   [jobs](https://api.github.com/repos/jrincayc/ucblogo-code/actions/runs/45046328395/jobs).
4. GitHub Actions, frozen-branch runs 43967048973 and 43966352257 plus their
   jobs/artifacts, GitHub public metadata, 2026-11-16:
   [passing run](https://api.github.com/repos/n1ywb-1/ucblogo-code/actions/runs/43967048973),
   [mismatch run](https://api.github.com/repos/n1ywb-1/ucblogo-code/actions/runs/43966352257).
5. [`wasm-upstream-pr-1-wx-smoke.md`](../plans/wasm-upstream-pr-1-wx-smoke.md),
   proposed implementation plan, wrapper repository, current approved input.
6. [`wasm-upstream-phase-1.md`](../plans/wasm-upstream-phase-1.md),
   [`wasm-upstream-integration-pr-tracker.md`](../plans/wasm-upstream-integration-pr-tracker.md),
   [`wasm-upstream-integration-progress-plan.md`](../plans/wasm-upstream-integration-progress-plan.md),
   and
   [`upstream-roadmap.md`](../../.github/skills/ucb-logo-build-deploy/references/upstream-roadmap.md),
   planning evidence, 2026-12-03.
7. [`wx-smoke-ci.md`](../plans/wx-smoke-ci.md) and
   [`historical-native-build-evidence.md`](../plans/historical-native-build-evidence.md),
   historical implementation/evidence records, wrapper repository.
