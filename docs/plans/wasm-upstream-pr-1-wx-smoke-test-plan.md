# Test Plan: PR 1 - wx Smoke and CI-Owned Visual Baselines

**Status:** Candidate Test Plan; independent QA and human approval pending.
**Task ID:** `WASM-PR1-TP-2026-12-04`
**Date:** 2026-12-04 (UTC)
**Approved Plan:** [PR 1 implementation plan](./wasm-upstream-pr-1-wx-smoke.md)
**Plan SHA-256:** `cb4e1a9eb9e9dce48955f6acbf28ff67571221d0dad85b5b8e0c786a16b1f75a`
**Approved consolidated Research:** [PR 1 research handoff](../research/wasm-pr1-research-2026-12-04.md)
**Implementation authorization:** None in this Test Plan.

## Purpose, Scope, and Exclusions

Specify deterministic acceptance coverage for the first upstream native PR:

- A wx objects build runs under Xvfb on the existing GitHub Actions wx job.
- The smoke driver proves three scene groups and five stages:
  Text before-clear, Text after-clear, Graphics shapes, Graphics background,
  and File I/O roundtrip.
- Every baseline is CI-owned and compared with exact pixel equality.
- Match, mismatch, missing-baseline, process, acknowledgement, timeout,
  stale-state, and artifact failures remain distinguishable.
- Existing wx UnitTests stay individually green.
- Reviewable logs and image artifacts survive success and failure.

This is test and CI infrastructure only. It does not change UCB Logo C behavior,
Wasm behavior, product UI, PWA/deployment, or generated Web artifacts.

HTML-string/literal-markup coverage is excluded from PR 1. The five active
baselines are:

- `text-before-clear.png`
- `text-after-clear.png`
- `graphics-shapes.png`
- `graphics-background.png`
- `fileio-roundtrip.png`

Restore `htmlstring-markup.png` only after Phase 4 PR 4.5 and PR 4.10 land,
with a separate fresh-CI baseline approval and merge gate.

The Test Plan also excludes:

- makehelp implementation
- native Python Logo-result grader
- terminal objects/no-objects CI
- native PTY smoke
- ASAN CI
- Logo suite expansion
- Node/npm setup or native JavaScript grading
- runner pinning or runner matrices
- baseline refresh from a workstation
- silent or aggregate-only visual failure

## Test Artifacts and Fixtures

Persistent source artifacts owned by the Implement Tests stage are:

- `ucblogo-code/tests/native/wx_smoke.py`
- `ucblogo-code/tests/native/test_wx_smoke.py`
- `ucblogo-code/tests/native/wx-smoke-baseline/README.md`
- Five `ucblogo-code/tests/native/wx-smoke-baseline/*.png` files
- `ucblogo-code/.github/workflows/ci.yaml`

The runtime artifact directory is:

- `reports/wx-smoke/baselines/`
- `reports/wx-smoke/captures/`
- `reports/wx-smoke/diffs/`
- `reports/wx-smoke/scripts/`
- `reports/wx-smoke/logs/`
- `reports/wx-smoke/results.txt`
- `reports/wx-smoke/artifact-index.md`

Runtime output is generated, not source. It shall not be committed.

### Unit-Test Fixtures

`tests/native/test_wx_smoke.py` shall use Python's standard library and temporary
directories. It shall create no live GUI process unless the test is explicitly
running the real integration smoke.

Use compact synthetic RGB PNG fixtures to test:

- Byte-identical images
- Same-size pixel mismatch
- Size mismatch
- Missing baseline
- Missing or malformed image

Use temporary marker and acknowledgement files to test:

- Marker timeout
- Withheld acknowledgement
- Exhausted polling
- Early process exit
- Script-completion versus post-`bye` process cleanup
- GUI process remaining open
- Stale marker or acknowledgement state

Subprocess mocks and temporary process wrappers shall expose independent pass,
failure, timeout, and exit statuses. No mock result may be converted into a
passing aggregate.

### Live wx Fixture

The live fixture shall use the freshly built wx objects executable and one fresh
Xvfb display. It shall:

- Set `LOGOLIB` to the workspace `logolib` directory.
- Start with an empty, task-owned report directory.
- Remove stale task-owned marker and acknowledgement files before launch.
- Run Text, Graphics, and File I/O in a stable order.
- Capture each of the five stage PNGs.
- Continue later stages after a visual mismatch.
- Terminate an open GUI process in cleanup.
- Stop Xvfb and close application logs in cleanup.

No workstation PNG is a baseline fixture. Baselines shall come only from a
fresh CI run using the final smoke driver, then receive explicit human approval.

## Environment and Setup

### Repository and Build

Work shall use:

- `/home/jeff/ucblogo-copilot/ucblogo-code`
- The upstream integration branch or an explicitly named master-based predecessor
- A current upstream master or predecessor SHA recorded in the staged diff

Do not use a separate `/home/jeff/ucblogo-code` checkout, develop on the frozen
`wasm` branch, or create a PR from a stale or unrecorded base.

Before switching build targets, use the active generated Makefile to clean the
previous target. Configure and validate the wx objects target:

```sh
autoreconf --install
./configure --enable-objects --enable-gitid --disable-docs
grep -Fx '#define HAVE_WX 1' config.h
make
```

The live CI run shall keep `ubuntu-latest`, matching upstream master's existing
runner policy. PR 1 shall not add a runner pin or runner matrix.

### Packages

The existing `build_and_test` job shall explicitly install:

- `x11-apps`
- `x11-utils`
- `xauth`
- `xvfb`
- `python3-pil`

The smoke driver shall import Pillow as `PIL`. No `pip` installation or
third-party native Python package is allowed.

### Timeouts

- Existing job timeout: 10 minutes.
- Existing UnitTests step timeout: 2 minutes.
- Smoke step timeout: 3 minutes.
- No stage-specific timeout change is implicit. The smoke driver shall retain
  independent first-stage, later-stage, process-exit, and cleanup bounds.

## Acceptance Cases

| ID | Input or Procedure | Expected Result | Exit/Grade |
| --- | --- | --- | --- |
| TP-01 Repository preflight | Inspect the submodule, exact base SHA, branch, dirty state, and CI/build files. | Submodule is the approved checkout; exact base is recorded; no stale implementation or untracked source change is included. | Setup check |
| TP-02 Wx objects build | Fresh configure/build with objects, git ID, docs disabled, and `HAVE_WX`. | Build succeeds and wx sources are selected; no terminal or Web target substitution occurs. | Nonzero setup failure |
| TP-03 UnitTests baseline | Run existing `tests/UnitTests.lg` with the wx objects executable under Xvfb. | Existing individual wx UnitTests remain green; report contains individual results and no setup-only failure. | CI fail on non-`Ok` |
| TP-04 Text before-clear | Run the Text scene first state. | `text-before-clear.png` exists, is 1024x768 RGB, is decodable, and is not a single solid color. | Scene pass/fail |
| TP-05 Text after-clear | Continue Text to `cleartext` and `setcursor` state. | `text-after-clear.png` exists and reflects the distinct post-clear stage. | Scene pass/fail |
| TP-06 Graphics shapes | Run turtle shapes and label scene. | `graphics-shapes.png` exists and is decodable. | Scene pass/fail |
| TP-07 Graphics background | Run background change after shapes. | `graphics-background.png` exists and differs as an intentional new stage. | Scene pass/fail |
| TP-08 File I/O roundtrip | Write `<&>`, read back, and print the result. | `fileio-roundtrip.png` exists and the scene log contains no setup failure. | Scene pass/fail |
| TP-09 Exact matching baseline | Compare a synthetic or live capture against a byte-identifying equal baseline. | RGB size and mode match; changed-pixel ratio is `0.000%`; no diff PNG is required. | Scene pass |
| TP-10 Pixel mismatch | Compare a synthetic or live capture with any differing pixel. | Scene fails; mismatch ratio is reported exactly; `<stage>-diff.png` is written. | Scene fail |
| TP-11 Size mismatch | Baseline and capture dimensions differ. | Scene fails immediately with size mismatch; no tolerance or fallback pass. | Scene fail |
| TP-12 Missing baseline | A stage baseline file is absent. | Scene fails explicitly as missing visual baseline; capture and diagnostics remain retained. | Scene fail |
| TP-13 Withheld acknowledgement | Marker is emitted but acknowledgement never becomes ready. | Polling exhausts, stage is marked failed, log/capture remain, and CI exits nonzero. | Harness fail |
| TP-14 Early process exit | wx process exits before a stage marker or after script-completion state. | Exit is distinguished from a stage timeout or visual mismatch; CI fails and retains the log. | Harness fail |
| TP-15 Exhausted polling | All stage polling waits exhaust. | Timeout failure is explicit and not converted to pass or aggregate success. | Harness fail |
| TP-16 Script completion versus process cleanup | Script exits `bye` but GUI process remains during cleanup. | Script-completion and process-cleanup states are reported separately; no open-process success is claimed. | Harness pass/fail |
| TP-17 GUI remains open | Capture succeeds but GUI process fails to exit after `bye`. | Cleanup terminates the process group or reports the required open-process failure; CI exits nonzero. | Harness fail |
| TP-18 Stale marker or acknowledgement | Run after stale task-owned marker/acknowledgement files exist. | Preflight removes or rejects stale state; stale state cannot make a stage pass. | Harness fail |
| TP-19 Single-color capture | A capture decodes but every pixel is identical. | Scene fails as a single-color capture rather than visual success. | Scene fail |
| TP-20 Continue after mismatch | Deliberately mismatch one stage. | Remaining stages run and are independently graded; aggregate CI result is nonzero. | CI fail |
| TP-21 Missing report file | `results.txt` or `artifact-index.md` is absent. | Artifact validation fails with `if-no-files-found: error` behavior or an equivalent explicit setup failure. | CI fail |
| TP-22 Results report | Run success, mismatch, missing-baseline, and setup-failure cases. | `results.txt` includes scene/stage and pass/fail status; setup failures are not represented as `Ok`. | Report check |
| TP-23 Artifact index | Inspect `artifact-index.md` after success and mismatch. | It lists scene/stage, baseline, capture, mismatch ratio, diff path when present, pass/fail, and direct PNG links. | Report check |
| TP-24 Artifact upload | Run success and visual/setup failure states. | `reports/wx-smoke/**` is archived with 14-day retention and an explicit artifact name on success and failure. | CI check |
| TP-25 Baseline provenance | Inspect `wx-smoke-baseline/README.md` and staged PNG bytes. | README records the approved fresh CI run/environment; no workstation, mismatch-derived, or diagnostic PNG is copied as a baseline. | Scope check |
| TP-26 Baseline refresh | Attempt to refresh a baseline outside an approved CI run. | Normal test runs cannot auto-refresh baselines; no refresh occurs without explicit intentional approval. | Scope check |
| TP-27 OS package policy | Inspect CI package setup and Python imports. | `x11-apps`, `x11-utils`, `xauth`, `xvfb`, and `python3-pil` are explicit; imports use `PIL`; no pip/npm dependency is added. | Scope check |
| TP-28 HTML-string exclusion | Inspect scenes, PNG inventory, CI, and staged diff. | No `htmlstring-markup.png`, `htmlstring` scene, HTML acknowledgement, or HTML log/script is required by PR 1. Restoration note is deferred to Phase 4. | Scope check |
| TP-29 Scoped diff | Inspect the complete staged diff and commit range. | Only smoke, unit-test, baseline, report, artifact, and directly necessary CI files appear. No C, suite, PWA, Web, deployment, or generated artifact hunk appears. | Scope check |

## Environment-Specific Setup and Teardown

### Unit Setup

Before each unit test:

1. Create a unique temporary directory.
2. Create only synthetic PNG or marker data required by the case.
3. Use a temporary copy or in-memory mock of the helper interface.
4. Never read or refresh repository baseline PNG bytes.
5. Never write to the repository-local report directory.

After each unit test:

1. Assert process cleanup and temporary file cleanup.
2. Remove the task-owned temporary directory.
3. Verify repository baseline, CI, source, and report state is unchanged.

### Live Setup

Before the live smoke:

1. Record Git SHA, branch, dirty state, and wx configuration.
2. Build a fresh wx objects executable.
3. Preserve and run the existing wx UnitTests gate.
4. Install explicit approved OS packages.
5. Create task-owned report subdirectories.
6. Copy exactly five approved committed baselines into `baselines/`.
7. Remove stale marker/acknowledgement state.

After the live smoke:

1. Stop the GUI process and Xvfb.
2. Close and retain application and Xvfb logs.
3. Write independent scene statuses and `results.txt`.
4. Write `artifact-index.md` with exact links.
5. Archive the complete report directory on success and failure.

## Validation Commands

### Unit and Smoke Test Baseline

During Implement Tests, run the focused unit suite:

```sh
python3 -m unittest tests/native/test_wx_smoke.py
```

The unit suite shall pass all deterministic match, mismatch, missing-baseline,
lifecycle, stale-state, and cleanup cases. A missing module or harness syntax
failure is setup failure, not an acceptable intended-red result.

For the live smoke fixture, run only after a fresh wx objects build:

```sh
mkdir -p "$GITHUB_WORKSPACE/reports/wx-smoke"
python3 -u tests/native/wx_smoke.py "$GITHUB_WORKSPACE/ucblogo" \
  "$GITHUB_WORKSPACE/reports/wx-smoke"
```

The live smoke shall run Text, Graphics, and File I/O and shall return nonzero
if any stage, baseline, acknowledgement, process, or report check fails.

### Existing wx UnitTests

Run the existing suite in the CI or isolated worktree:

```sh
cd "$GITHUB_WORKSPACE/tests"
xvfb-run --auto-servernum -e /dev/stdout \
  "$GITHUB_WORKSPACE/ucblogo" UnitTests.lg \
  - -f "$GITHUB_WORKSPACE/logo-unit-test-results.txt" -x
```

Inspect the individual `...` result lines rather than process exit alone.
Every required wx UnitTest case shall end in `Ok`.

### Artifact Integrity

Validate required files without trusting aggregate process text:

```sh
test -s "$GITHUB_WORKSPACE/reports/wx-smoke/results.txt"
test -s "$GITHUB_WORKSPACE/reports/wx-smoke/artifact-index.md"
test -f "$GITHUB_WORKSPACE/reports/wx-smoke/baselines/text-before-clear.png"
test -f "$GITHUB_WORKSPACE/reports/wx-smoke/baselines/text-after-clear.png"
test -f "$GITHUB_WORKSPACE/reports/wx-smoke/baselines/graphics-shapes.png"
test -f "$GITHUB_WORKSPACE/reports/wx-smoke/baselines/graphics-background.png"
test -f "$GITHUB_WORKSPACE/reports/wx-smoke/baselines/fileio-roundtrip.png"
```

The CI upload shall use `if: always()`, `if-no-files-found: error`, the stable
artifact name, and explicit 14-day retention.

### Scoped Diff and Test Plan Validation

At the end of Implement Tests and Implement Changes:

```sh
node scripts/format-whitespace.js --check --changed
git diff --check -- \
  docs/plans/wasm-upstream-pr-1-wx-smoke-test-plan.md \
  tests/native/wx_smoke.py \
  tests/native/test_wx_smoke.py \
  tests/native/wx-smoke-baseline \
  .github/workflows/ci.yaml
```

No build, test, package install, or live-CI validation is authorized by this
Test Plan stage itself.

## Baseline and Regression Scope

The baseline for PR 1 is upstream master or an explicitly approved named
predecessor. It is not:

- The frozen `wasm` baseline PNG set
- A workstation capture
- A mismatch-derived diagnostic PNG
- A historical timeout PNG
- A silent visual tolerance

Existing wx UnitTests are a regression gate. The smoke fixture adds independent
Text, Graphics, and File I/O visual gates plus process/lifecycle gates.

Negative unit tests protect harness correctness. Live CI protects build,
runtime, Xvfb, capture, and artifact behavior. Neither unit success nor process
exit is sufficient alone.

Fresh CI baseline approval is a separate gate after the corrected smoke driver
is green. Any approved baseline replacement or later HTML-string stage requires
a separate explicit scope and merge gate.

## Risks and Limitations

- `ubuntu-latest` package versions and rendering geometry may change; upstream
  master's current runner choice shall be preserved unless intentionally revised.
- Xwd/Xvfb byte order, image mode, display depth, or widget/font rendering may
  differ across runner environments.
- Any pixel difference fails at `0.000%`; the policy has no tolerance or
  changed-pixel threshold.
- A screenshot alone does not prove script completion or GUI cleanup.
- Process exit alone does not prove every stage was reached.
- Aggregate `Ok` text does not prove each result line passed.
- Missing, stale, empty, malformed, or inaccessible artifacts must fail.
- Human review of approved PNG baselines remains required; a CI pass does not
  itself grant appearance approval.
- HTML-string/literal-markup may be restored only after Phase 4 PR 4.5 and
  PR 4.10 and not by a later PR 1 edit.

## Review and QA Handoff

The Test Plan shall pass independent QA if:

- It maps every required positive and negative state to a discriminating case.
- Unit fixtures are isolated and do not mutate repository baselines or reports.
- Live fixtures prove a fresh wx objects build and existing UnitTests.
- Process, acknowledgement, timeout, visual mismatch, stale-state, and artifact
  outcomes remain separately identifiable.
- The active smoke is limited to five Text/Graphics/File-I/O captures.
- HTML-string restoration is limited to a future Phase 4 gate.
- Validation commands report setup failures separately from behavioral failures.
- The plan contains no implementation or source behavior change.

QA shall verify the exact test artifact and hash before human Test Plan approval.
The next stage may implement tests only after explicit approval of the revised
Test Plan and the exact artifact revision.

<!-- Co-authored by GitHub Copilot. Scope: PR 1 wx smoke test plan. -->
