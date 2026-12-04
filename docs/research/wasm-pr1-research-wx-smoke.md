# Research Findings: PR 1 wx Smoke and Screenshot Implementation

**Status:** Partial
**Researched:** 2026-12-04 (UTC)
**Question:** What wx smoke/screenshot implementation, scene coverage, lifecycle, baselines, and stable artifacts already exist for PR 1, and which evidence is missing or only historical?

**Scope and assumptions**
- Read-only research was limited to the verified submodule at
  `/home/jeff/ucblogo-copilot/ucblogo-code`. Relevant inspection covered
  `tests/native`, `tests`, `scripts`, build/test conventions, and wx-specific CI
  configuration. No build, test, source edit, branch change, commit, or process
  operation was performed.
- The `integration` branch at submodule HEAD
  `1141c2101d9a0a6ecc86eba258a444bdb0eaaaf2` is the current workspace state.
- The `wasm` branch at `7bb80bbda33063ef69383e5d5e4bff5957c72b7f` contains
  historical/native implementation evidence. It was inspected as a Git
  object snapshot, not checked out.
- The proposal in
  `/home/jeff/ucblogo-copilot/docs/plans/wasm-upstream-pr-1-wx-smoke.md`
  states that it proposes implementation and authorizes no stage change
  ([plan lines 1-6](../../docs/plans/wasm-upstream-pr-1-wx-smoke.md)). The
  historical `wasm` implementation is therefore not treated as already
  integrated on `integration`.

## Key Findings

1. **No smoke implementation is present on the current submodule branch.**
   `integration` has no `tests/native` directory, no `scripts/` directory, no
   Python smoke driver, no five PNG baselines, and no wx smoke CI step.
   `upstream/master` and `origin/master` return the same negative result.
   The current test convention is Logo suite files under `tests/`, distributed
   by `tests/Makefile.am:1-4`, run under Xvfb by the current CI
   (`.github/workflows/ci.yaml:38-55`).

2. **A complete historical implementation exists on the `wasm` ref.**
   It is in `tests/native/wx_smoke.py`, with six PNGs and a README in
   `tests/native/wx-smoke-baseline/`, and with CI in
   `.github/workflows/ci.yaml`. The relevant implementation was introduced in
   commits `4188a11` through `1a2f38a`, with baselines replaced by CI captures
   in `85aa4cf` and an independent pass recorded in `ef1efab`.
   The four-scene/six-stage inventory below is frozen-snapshot evidence only;
   active PR 1 uses Text, Graphics, and File I/O with five captures and defers
   HTML-string/literal-markup.

3. **The four scene groups and six stages are explicit in the historical
   driver.**
   - Text: `before-clear`, `after-clear`
   - Graphics: `shapes`, `background`
   - File I/O: `roundtrip`
   - HTML string/literal markup: `markup`

4. **Stable stage capture names are the six historical frozen-snapshot names.**
   The names are `text-before-clear.png`, `text-after-clear.png`,
   `graphics-shapes.png`, `graphics-background.png`,
   `fileio-roundtrip.png`, and `htmlstring-markup.png`
   The active PR 1 baseline set excludes `htmlstring-markup.png`.
   ([historical driver lines 41-48](../../ucblogo-code/tests/native/wx_smoke.py);
   exact source snapshot: `wasm:tests/native/wx_smoke.py:41-48`).

5. **The historical lifecycle is marker/acknowledgement gated.**
   The generated Logo prelude writes a marker, polls `.ack` for `ready`, and
   waits three ticks between polls. The Python driver starts Xvfb, launches the
   Logo executable with a DISPLAY environment, waits for each marker, captures
   and compares, writes an atomic ready acknowledgement, and waits for `bye`
   before cleaning up
   (`wasm:tests/native/wx_smoke.py:52-72`,
   `wasm:tests/native/wx_smoke.py:234-313`).

6. **Capture and cleanup are explicit, but stale-process preflight is absent.**
   Xvfb uses display numbers 90-189 and a 1024x768x24 screen. Application and
   Xvfb processes use separate process groups, and cleanup sends SIGTERM then
   SIGKILL and waits
   (`wasm:tests/native/wx_smoke.py:178-211`,
   `wasm:tests/native/wx_smoke.py:311-313`,
   `wasm:tests/native/wx_smoke.py:349-350`).
   There is no `pgrep`, `pkill`, stale-acknowledgement preflight, or
   stale-application-process check in the focused implementation search.
   Display locks/sockets are skipped during Xvfb selection, but stale application
   processes are not checked.

7. **One negative lifecycle branch is a likely planning risk.**
   After all markers are acknowledged, the driver waits up to 10 seconds for
   process exit. An `TimeoutExpired` branch returns no error and the `finally`
   block terminates the process
   (`wasm:tests/native/wx_smoke.py:301-312`). Therefore a GUI that remains open
   after capture appears to be cleaned up rather than reported as a failed
   smoke scene. This conclusion follows directly from the code; it was not
   runtime-validated.

8. **The baselines are CI-provenance claims, not local runtime proof.**
   The baseline README says all six came from GitHub Actions run
   `43966352257`, Xvfb 1024x768, and `ubuntu-latest` with
   `libwxgtk3.2-dev` (`wasm:tests/native/wx-smoke-baseline/README.md:3-16`).
   Commit `ef1efab` records an independent pass on commit `85aa4cf` and run
   `43967048973` as `0.000%` for all four scenes
   ([baseline README lines 27-30](../../ucblogo-code/tests/native/wx-smoke-baseline/README.md);
   exact source snapshot: `wasm:tests/native/wx-smoke-baseline/README.md:27-30`).
   This is documented repository evidence, but it was not independently rerun.

9. **Existing CI archives are less complete than the current PR proposal.**
   The historical CI installs `python3-pil`, X11/Xvfb packages, runs the driver
   with `TMPDIR=$GITHUB_WORKSPACE/reports/wx-smoke`, writes `results.txt`, and
   archives `logo-unit-test-results.txt` plus `reports/wx-smoke/`
   (`wasm:.github/workflows/ci.yaml:85-139`). It does not create an
   `artifact-index.md`, explicitly archive the tracked baseline directory, or
   set an explicit artifact retention period in the inspected step.

10. **The screenshot helper script found in `scripts/` does not belong to wx
    smoke.** `wasm:scripts/ci-screenshots.sh:2-22` downloads the
    “WebAssembly Test Reports” artifact, not wx smoke captures.

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | Submodule resolves and `integration` HEAD is `1141c2101d9a0a6ecc86eba258a444bdb0eaaaf2`; submodule status/diff are clean. | Direct observation | High; direct `git rev-parse`, `git status`, and `git diff` checks on 2026-12-04 UTC. | Submodule root and HEAD | Establishes that implementation evidence is not on the current branch unless applied later. |
| E2 | Current `integration` lacks `tests/native`, `scripts/wx smoke`, smoke-named files, and baseline PNGs. | Direct observation | High; directory and tracked-file inventory. | `/home/jeff/ucblogo-copilot/ucblogo-code`, checked 2026-12-04 UTC | Confirms no implementation in the worktree that can be cited as PR 1 existing code. |
| E3 | Current CI and test Makefile cover wx builds and Logo UnitTests only; no smoke or baseline step exists. | Direct observation | High; exact wx and Xvfb matches. | `Makefile.am:46-50`; `configure.ac:37-66`; `tests/Makefile.am:1-4`; `.github/workflows/ci.yaml:38-55` | Gives existing build/test conventions; no pre-existing smoke artifact convention exists on this branch. |
| E4 | The local `wasm` ref contains `tests/native/wx_smoke.py`, baseline PNGs/README, and a CI smoke step at snapshot `7bb80bb`. | Direct Git observation | High; `git ls-tree` and `git show wasm:` checks. | `wasm` ref, snapshot 2026-12-01 commit `7bb80bb` | Identifies the only relevant existing implementation found. |
| E5 | The four scene dictionaries contain two text stages, two graphics stages, one file-I/O stage, and one HTML-string stage. | Direct observation | High; source values and file body are explicit. | `wasm:tests/native/wx_smoke.py:34-123` | Reconciles exact scenes and stage names for planning. |
| E6 | Each stage waits for a marker and a ready acknowledgement; first-stage timeout is 30 seconds and later-stage timeout is 30 seconds. | Direct observation | High; constants and loops are explicit. | `wasm:tests/native/wx_smoke.py:36-39`; `52-72`; `234-300` | Defines launch/acknowledge/capture timing and timeout dependencies. |
| E7 | Capture is `xwd -root -silent -display ...`, decoded as RGB, saved as each `name-label.png`, and compared against Pillow. | Direct observation | High; implementation is explicit. | `wasm:tests/native/wx_smoke.py:126-175`; `257-297` | Establishes stable capture and mismatch behavior. |
| E8 | Mismatches/missing baselines append scene errors while still acknowledging and continuing to later stages; timeout/early exit/single-color branches stop the affected scene. | Direct/inferred from control flow | High for source flow; no runtime validation. | `wasm:tests/native/wx_smoke.py:257-313`; `335-348` | Important coverage and failure-continuation behavior. |
| E9 | Cleanup terminates process groups with SIGTERM/SIGKILL and waits; Xvfb is stopped in `main`’s `finally`. | Direct observation | High; no runtime validation. | `wasm:tests/native/wx_smoke.py:196-211`; `311-313`; `349-350` | Defines process cleanup boundaries. |
| E10 | No stale application-process or stale acknowledgement preflight was found; displays are selected by skipping occupied lock/socket paths. | Direct observation | High; exact focused search found no stale/process-cleanup preflight. | `wasm:tests/native/wx_smoke.py:178-193`; `234-242` | Stale-process requirement remains unimplemented or unverified. |
| E11 | All six tracked baselines are 1024x768 RGB PNGs; the byte hashes below are stable snapshots in `wasm`. | Direct observation | High; SHA-256 and PNG dimensions read from Git blobs. | `wasm:tests/native/wx-smoke-baseline/*.png`, checked 2026-12-04 UTC | Provides matching/missing-baseline and review evidence. |
| E12 | Baseline README documents CI run provenance and 0.000% independent verification claim. | Documented fact with independent-source gap | Medium; repository documentation and commit stat, but external run pages and captures were not fetched. | `wasm:tests/native/wx-smoke-baseline/README.md:3-30`; commit `ef1efab` | Evidence of intended CI-owned baselines; external verification remains unconfirmed locally. |
| E13 | Historical CI archives unit results and `reports/wx-smoke/` on every outcome and writes `results.txt`. | Direct observation | High; CI step is explicit. | `wasm:.github/workflows/ci.yaml:123-139` | Defines existing stable artifact roots and CI retention gap. |
| E14 | The historical screenshot helper is for web screenshots and not wx smoke. | Direct observation | High; script contents and artifact name are explicit. | `wasm:scripts/ci-screenshots.sh:2-22` | Avoids misidentifying an unrelated retrieval script as wx smoke support. |
| E15 | No automated negative-path test file for withheld acknowledgement, exhausted acknowledgement, early exit, or open-after-capture was found in `tests/native` or focused CI/config searches. | Direct observation | High for repository snapshot; runtime negative testing was explicitly excluded. | `wasm:tests/native/` and focused `git grep`, checked 2026-12-04 UTC | Planning/dependency gap for negative validation. |

## Baseline and Artifact Inventory

| Artifact | Scene/stage | Dimensions | SHA-256 in `wasm` snapshot |
| --- | --- | --- | --- |
| `text-before-clear.png` | Text / before-clear | 1024x768 RGB | `8e70779628258b4988888d351ef890f50de637ab508d48ed81efdc54fde880df` |
| `text-after-clear.png` | Text / after-clear | 1024x768 RGB | `44bae855a5cd8cd763f4584e84f31e1b43dbfd07ae1a4341c745b2471718ef53` |
| `graphics-shapes.png` | Graphics / shapes | 1024x768 RGB | `99a5fad8eb73bcb30411530cee88d6ba776b871f1d66154ac8cfea2b20c42db0` |
| `graphics-background.png` | Graphics / background | 1024x768 RGB | `e75f305ea8e366e32080e684a6cc4450cc89afe33965b26a1f51ed8d74efc814` |
| `fileio-roundtrip.png` | File I/O / roundtrip | 1024x768 RGB | `2c97a3117569136d3a9ffd654b95c1e7a4fc0aa713a0539a769fea3b99ffef8f` |
| `htmlstring-markup.png` | HTML-string / markup | 1024x768 RGB | `d28a2509a4f8de7b224720fde8f369d3079bfe9dca0a4be7ef627c0a8b8b9f8b` |

The `diagnostics/` files are historical timeout captures, not baselines:

- `diagnostics/text-after-clear-timeout.png`: 1024x768 RGB, SHA-256
  `dd0579d7c692b96eb395b118e8df5be39f1e8063b6784990fbb1db934fe92a39`
- `diagnostics/graphics-background-timeout.png`: 1024x768 RGB, SHA-256
  `63ca61ed541d5caf06393ccec43ac9e80b8bd0cd3e8b0a9b835e3133718303ce`

The README explicitly says the diagnostics show previous application state and
are not expected baselines (`wasm:tests/native/wx-smoke-baseline/README.md:37-40`).

**Current baseline comparison behavior**
- Actual and baseline must both be 1024x768 or the comparison reports a size
  mismatch.
- A pixel is changed if one RGB channel differs by more than 16.
- More than 0.25% changed pixels in the baseline's nonblack bounding box fails
  the stage.
- A mismatch writes an amplified `*-diff.png` beside the actual capture.
- Missing baseline files append an error rather than silently updating them.

**Stable output behavior**
- Normal actual capture: `<scene>-<stage>.png`.
- Mismatches: same capture plus `<scene>-<stage>-diff.png`.
- Marker timeout: `<scene>-<stage>-timeout.png`.
- Scene results: `results.txt` via CI `tee`.
- Per-scene app log: temporary `<scene>.log`; generated scene scripts and
  marker/acknowledgement files are under the temporary directory.
- Xvfb stderr is discarded, and `window_listing()` is defined but has no call
  in the smoke control flow.

## Options and Trade-offs

1. **Reuse the `wasm` implementation and baselines as a migration candidate.**
   It already provides scenes, stable names, Pillow comparison, process
   cleanup, CI wiring, and CI-derived baseline provenance. Trade-offs:
   stale/open-process negative behavior and artifact completeness require
   verification; Xvfb and baseline geometry remain platform-sensitive.

2. **Use the `wasm` implementation only as specification/evidence and create
   a fresh integration implementation.**
   It avoids inheriting branch-specific WebAssembly/native changes. Trade-offs:
   scenes, baselines, and CI/driver behavior would need independent transfer;
   existing SHA-256 baseline evidence would remain a reference only.

3. **Keep the proposal as a new PR 1 and treat historical implementation as
   absent for merge gates.**
   It preserves a clean baseline for PR scope. Trade-off: the existing
   historical research is not reused as integrated code or accepted test
   evidence.

These options are neutral; no implementation choice is made in this report.

## Conflicts and Counterevidence

- The historical baseline README says all six are byte-for-byte CI captures,
  while the initial historical commits may contain earlier workstation or
  mismatch-derived captures. The README says the later two captures and final
  replacement baselines came from CI and that no workstation captures remain.
- Commit `ef1efab` documents `0.000%` verification for all four scenes; the
  driver itself permits up to 0.25% changed pixels before failure. The observed
  CI result is narrower than the configured pass threshold.
- The proposed PR policy asks for every baseline, fresh capture, mismatch diff,
  acknowledgement/script, app/Xvfb log, and `artifact-index.md`
  ([PR 1 plan lines 29-66](../../docs/plans/wasm-upstream-pr-1-wx-smoke.md)).
  The historical CI archives `reports/wx-smoke/` and unit results, but it does
  not explicitly copy baselines into that artifact or write an index.
- The historical README and CI plan document that negative-path work remained
  pending; no automated negative test file was found in the inspected snapshot.
- The `ci-screenshots.sh` helper has screenshot retrieval behavior, but for
  WebAssembly reports. It is not evidence for wx smoke artifact collection.

## Constraints and Dependencies

- `wx_smoke.py` requires a freshly built executable, Xvfb, `xwd`, `xwininfo`,
  Pillow, and 24-bit 1024x768 geometry.
- The historical CI uses `python3-pil`, `x11-apps`, `x11-utils`, `xauth`,
  `xvfb`, and a `libwxgtk3.2-dev` matrix entry.
- Baseline comparisons depend on native wx/window-manager rendering and may
  differ across host themes or environment changes.
- A single app process is used for a scene's stages; if it exits early or the
  first/later marker times out, that scene stops affected-stage execution.
- Visual mismatch and missing-baseline errors do not stop the main scene loop;
  every acknowledged stage is intended to continue until its own control-flow
  exception.

## Unknowns and Unverified Items

1. Whether the external GitHub Actions runs can be treated as independently
   verifiable today; local workspace evidence did not fetch or inspect those
   artifacts.
2. Whether all baselines remain byte-compatible with the exact current branch
   source and current CI packages after later native/source changes.
3. Whether stale prior `ucblogo`, Xvfb, marker, or acknowledgement state is
   present in an eventual CI runner; no preflight check exists.
4. Whether an app that remains open after `bye` is correctly nonzero in every
   negative test; source control flow suggests the timeout branch is not an
   error.
5. Whether withheld acknowledgement, exhausted acknowledgement polling, early
   process exit, missing baseline, mismatch, and post-bye process cleanup are
   each automated and asserted in a test harness.
6. Whether Xvfb logs, window listings, generated scripts, acknowledgement files,
   diff PNGs, and baseline copies are retained in every historical or proposed
  artifact.
7. Whether explicit artifact retention and `artifact-index.md` are currently
   implemented anywhere in the relevant ref.

## Search Coverage and Limitations

- Focused terms: `wx_smoke`, `wx-smoke`, `screenshot`, `capture`,
  `acknowledge`, `marker`, `baseline`, `Pillow`, `python3-pil`, `xvfb`,
  `stale`, `timeout`, the historical six PNG names, and exact app/stage names.
- Current workspace searches covered `tests/native`, `tests`, `scripts`,
  relevant Makefiles/configuration, and wx CI lines only. It did not run builds,
  tests, or live CI; it did not search unrelated CI/PR scope.
- Git history was searched across local/all refs for exact smoke/baseline names
  and relevant commits. Local branch history identified `wasm` as the only
  implementation-bearing relevant ref.
- The baseline SHA-256 values, file sizes, and dimensions were read from Git
  blobs; external action run pages were not fetched.
- Timestamped progress: first submodule verification at
  2026-12-04T01:48:32Z; baseline and ref inventory at
  2026-12-04T01:52:59Z; final cleanliness check at
  2026-12-04T01:53:50Z. Approximate elapsed time: 5m36s.
- Focused retry count: 1 initial layout mismatch (`tests/native` absent on
  `integration`) followed by focused Git-ref/history search. No issue required
  three failed attempts, and no escalation occurred.
- **Decomposition count: 0**. No implementation or plan decomposition was
  performed.

## Planning Handoff

- **Integration source-of-truth decision:** the planning agent should determine
  whether PR 1 transfers the `wasm` snapshot or creates new integration-owned
  files. The current branch has no source to patch.
- **Scene/stage constraints:** active PR 1 uses the three scene names Text,
  Graphics, and File I/O plus five exact PNG names. Preserve 1024x768 geometry
  and 24-bit Xvfb assumptions unless a new baseline policy is explicitly chosen.
  The HTML-string/literal-markup stage and its historical PNG remain deferred
  until Phase 4 PR 4.5 and PR 4.10 restoration gates.
- **Lifecycle dependencies:** define stale-process preflight, acknowledgement
  timeout, early process exit, post-`bye` cleanup, and GUI-still-open behavior
  before acceptance planning.
- **Artifact dependencies:** decide baseline inclusion, diff/log/script
  inclusion, `artifact-index.md`, and explicit retention for the artifact
  contract.
- **Evidence gap:** obtain or document independent CI-run evidence before
  approving baseline hashes or `0.000%` disposition.

## Sources

- [Submodule build and test Makefile](../../ucblogo-code/Makefile.am), relevant wx
  source lines 46-50.
- [wx configuration](../../ucblogo-code/configure.ac), relevant lines 37-66.
- [Unit test Makefile](../../ucblogo-code/tests/Makefile.am), relevant lines 1-4.
- [Current CI workflow](../../ucblogo-code/.github/workflows/ci.yaml), relevant
  wx build and UnitTests lines 38-55.
- [PR 1 implementation plan](../../docs/plans/wasm-upstream-pr-1-wx-smoke.md),
  read-only proposal and scope; baseline and artifact requirements.
- [Research format](../../docs/research/README.md).
- [Development orchestration workflow](../../.github/workflows/development-orchestration.md),
  read-only stage and retry constraints.
- Historical Git snapshot `wasm:7bb80bbda33063ef69383e5d5e4bff5957c72b7f`:
  `tests/native/wx_smoke.py`,
  `tests/native/wx-smoke-baseline/README.md`,
  `tests/native/wx-smoke-baseline/*.png`,
  `.github/workflows/ci.yaml`, and
  `scripts/ci-screenshots.sh`.
- Historical commit `4188a11` (baseline/driver), `de94492` (diff), `5f59d17`
  (six-stage coverage), `1a2f38a` (CI), `85aa4cf` (CI baselines), and
  `ef1efab` (passing verification record).
- Baseline README claims:
  [GitHub Actions run 43966352257](https://github.com/n1ywb-1/ucblogo-code/actions/runs/43966352257)
  and
  [independent verification run 43967048973](https://github.com/n1ywb-1/ucblogo-code/actions/runs/43967048973).
