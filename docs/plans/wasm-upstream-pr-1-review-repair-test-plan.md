# Test Plan: WASM Phase 1 PR 1 Review Repairs

**Status:** Test Plan draft; independent QA and human approval pending
**Task ID:** `WASM-PR1-RR-TP-2026-12-04`
**Approved Plan:** [PR 1 review-repair implementation plan](./wasm-upstream-pr-1-review-repair-implementation-plan.md)
**Plan commit:** `cbd838f6f921f3f6ae6052179ba0a47ca2dacbd2`
**Approved Research:** [PR 1 review-repair findings](../research/wasm-pr1-review-repair-research-2026-12-04.md)
**Reviewed PR head:** `e8329c40d0c8e289525ea37805a4c1b9f90b6d97`

## Purpose

Specify the discriminating cases, fixtures, environments, commands, and
expected results needed to implement the PR 1 review repairs in parallel TDD
packets. This Test Plan does not implement tests or production changes.

The QA cadence is deliberately lean: each packet owner runs its focused checks;
the independent Development Reviewer reviews the exact packet; no repeated QA
gate is inserted after every minor edit or checkpoint. One aggregate QA covers
the completed Implement Tests stage, and one aggregate QA covers Implement
Changes.

## Review finding map

| Finding | Test packet | Required result or explicit answer |
| --- | --- | --- |
| D-PR-01 | IT4 | One Python smoke invocation; Python-owned setup/copy/console and artifact completeness |
| D-PR-02 | IT1 | Explicit pending/ready/mirror/atomic/timeout/cleanup contract |
| D-PR-03 | IT1 | `<&>` remains in a literal-output assertion; no HTML-string stage or baseline is added |
| D-PR-04/07/09 | IT1 | Fixed relative Logo paths, hostile-root completion, no absolute temp value in source, argument arrays/no shell |
| D-PR-05 | IT3 | Exact XCB live gate; unsupported/timeout cases; XWD removed only after live evidence |
| D-PR-06 | IT2/IT3 | Distinct Xvfb, capture, protocol, process, and timeout failure classes |
| D-PR-08 | IT1 | Named monotonic interval and bounded remaining-deadline sleep |
| D-PR-10 | IT4 | Exact result/index/artifact schema and failure rows |
| D-PR-11 | Plan answer, no new test | No broad scene refactor; existing exact inventory test is preserved |
| D-PR-12 | IT2 | 0600 Xauthority, Xvfb `-auth`, propagated env, denied unauthenticated client |
| D-PR-13 | IT2 | TERM/INT cleanup, bounded TERM/KILL, no surviving PID/temp root |
| D-PR-14 | IT3 | Exact pixel-ratio behavior without deprecated Pillow pixel enumeration |
| D-PR-15 | IT5 | Strict mypy passes; useful docs/types; mypy is not a UCBLogo dependency |

## Scope

Owned source paths in `/home/jeff/ucblogo-copilot/ucblogo-code`:

- `tests/native/test_wx_smoke.py`
- `tests/native/wx_smoke.py`
- `.github/workflows/ci.yaml`
- `tests/native/wx-smoke-baseline/README.md`, only if provenance documentation
  is required

Runtime output remains under a task-owned output directory and is never
committed. The five PNG baselines are read-only evidence:

| Baseline | SHA-256 |
| --- | --- |
| `text-before-clear.png` | `8e70779628258b4988888d351ef890f50de637ab508d48ed81efdc54fde880df` |
| `text-after-clear.png` | `44bae855a5cd8cd763f4584e84f31e1b43dbfd07ae1a4341c745b2471718ef53` |
| `graphics-shapes.png` | `99a5fad8eb73bcb30411530cee88d6ba776b871f1d66154ac8cfea2b20c42db0` |
| `graphics-background.png` | `e75f305ea8e366e32080e684a6cc4450cc89afe33965b26a1f51ed8d74efc814` |
| `fileio-roundtrip.png` | `2c97a3117569136d3a9ffd654b95c1e7a4fc0aa713a0539a769fea3b99ffef8f` |

Excluded: C behavior, Logo suites, Web/PWA, generated Web files, deployment,
baseline replacement, upstream PR creation, push, thread resolution, and
host-wrapper workflow changes.

## Environment

Every worker starts from the exact reviewed source commit in an isolated worktree
under `/tmp/copilot/WASM-PR1-RR-2026-12-04/`.

Required local tool surface:

- Python 3 and system `python3-pil`
- mypy as optional host/development validation, never a UCBLogo build/runtime
  dependency
- Xvfb, xauth, and available X11 clients for focused lifecycle probes
- native wx build prerequisites already used by CI

No worker installs dependencies. If a required tool is unavailable, the worker
reports BLOCKED with the exact command and does not substitute packages.

The Test Plan owner shall provide compact standard-library fixtures:

- temporary directories, including a hostile-name path helper;
- synthetic 1024x768 or smaller RGB PNGs as the test permits;
- fake process objects with explicit PID, `poll()`, `wait()`, and status;
- marker/ack files and malformed/truncated content;
- synthetic environment mappings;
- fixed report trees and stale files;
- a lightweight workflow text fixture for byte-preserving assertions.

Fixture ownership:

- `WxSmokePathProtocolTests` owns `make_hostile_root()`, `stage_marker_tree()`,
  and `ack_fixture()` in `IT1`.
- `WxSmokeLifecycleTests` owns `FakeOwnedProcess`, `xauth_environment()`, and
  `temporary_authority_tree()` in `IT2`.
- `WxSmokeCaptureTests` owns synthetic RGB images, `FakeCaptureResult`, and
  `unsupported_xcb_environment()` in `IT3`.
- `WxSmokeReportTests` owns `SceneResult` fixtures, `report_tree()`, and the
  exact CI workflow fixture in `IT4`.
- `WxSmokeTypingTests` owns the strict-mypy subprocess fixture in `IT5`.

## TDD packets

### IT1 — Path and acknowledgement protocol

Tests to add:

1. Exact five-stage scene/baseline inventory.
2. Generated scripts contain no absolute temporary directory for marker or data
   paths.
3. Hostile roots containing spaces, brackets, semicolons, quotes, dollar signs,
   and newline-like text complete without placing those values in Logo source.
4. File-I/O uses fixed relative `data.txt` under the explicit child `cwd`.
5. Pending acknowledgement is created before each marker wait.
6. Ready acknowledgement is atomically replaced and readable as `ready`.
7. Diagnostic acknowledgement mirror is separate from runtime protocol state.
8. Missing, malformed, withheld, and stale acknowledgements are distinguishable.
9. Polling uses bounded monotonic time and never sleeps past the remaining
   deadline.
10. Early process exit marks later stages unattempted while preserving the
    first failing state.

Expected red: the reviewed implementation fails hostile-path and contract
cases. Existing scene-inventory cases remain green.

Focused check:

```sh
python3 -m unittest \
  tests.native.test_wx_smoke.WxSmokePathProtocolTests
```

### IT2 — Xauthority and process lifecycle

Tests to add:

1. Authority path is inside the isolated temporary root.
2. Authority creation yields mode `0600`.
3. Xauthority setup is random and the cookie is never written to results/logs.
4. Xvfb receives `-auth`, the same authority path, display, and
   `-nolisten tcp`.
5. UCBLogo and capture receive the same `XAUTHORITY`.
6. Missing/failed `xauth` produces `XvfbStartError`, not a generic failure.
7. Start timeout and process exit are distinguishable.
8. TERM/INT conversion initiates cleanup.
9. Process-group termination attempts TERM, bounded wait, then KILL.
10. Cleanup removes the owned authority/temp root and registry entries.
11. Later stages remain visible as unattempted after lifecycle failure.

Live integration fixture:

- start authenticated Xvfb;
- `xdpyinfo` with cookie succeeds;
- `xdpyinfo` without `XAUTHORITY` fails;
- no task-owned Xvfb/UCBLogo remains after normal and TERM-driven exit.

Expected red: exact reviewed driver has no authority and does not track cleanup
consistently.

Focused check:

```sh
python3 -m unittest \
  tests.native.test_wx_smoke.WxSmokeLifecycleTests
```

### IT3 — Capture and comparison

Tests to add:

1. XCB-capability result is explicit.
2. XCB capture returns RGB 1024x768.
3. XCB backend failure becomes `ScreenCaptureError`.
4. Capture timeout produces a discriminated timeout, not a hung driver.
5. Wrong mode and wrong size fail.
6. Exact images produce ratio `0.0` and no diff.
7. Same-size mismatch produces an exact changed-pixel ratio and amplified diff.
8. Missing and malformed images produce explicit failures.
9. Missing/stale baseline never triggers refresh.
10. Pixel enumeration avoids the Pillow `getdata()` deprecation while preserving
    semantics.
11. Unsupported XCB is testable independently of live CI.

Expected red: reviewed driver depends on custom XWD conversion, has generic
capture failure, and lacks capability/timeout fixtures.

Focused check:

```sh
python3 -m unittest \
  tests.native.test_wx_smoke.WxSmokeCaptureTests
```

### IT4 — Reports and CI ownership

Tests to add:

1. Python prepares all required runtime subdirectories.
2. Python copies all five baselines and reports an exact missing set.
3. Console stdout/stderr are mirrored into `console.log`.
4. `results.txt` has exact scene/stage status and PNG rows.
5. Setup failure still produces `results.txt` and `artifact-index.md`.
6. Index uses relative baseline/capture/diff links.
7. Missing output fails artifact completeness.
8. Absolute runtime paths, if retained, are diagnostics rather than command
   input or external artifact authority.
9. Workflow smoke execution is one Python command plus artifact upload.
10. Existing UnitTests invocation and both awk lines remain byte-for-byte.
11. All subprocess calls remain argument arrays with no `shell=True`.

Expected red: reviewed workflow owns baseline setup, directory setup, `tee`,
and console capture.

Focused check:

```sh
python3 -m unittest \
  tests.native.test_wx_smoke.WxSmokeReportTests
```

### IT5 — Python quality and strict mypy

Tests/checks:

1. Every changed/new module-level and class/helper surface has useful type
   annotations and a docstring where it defines a public contract.
2. Typed scene, stage, process, and report data shapes replace ad hoc dict
   ambiguity where practical.
3. Non-obvious comments explain marker/ack, Xauthority, process-group, and
   capture-timeout rationale.
4. Tests avoid untyped fake-process and ambiguous result containers.
5. `mypy --strict` passes on both Python files.
6. Mypy appears only as development/fork-CI tooling.
7. No mypy package is added to Autotools, runtime manifests, or UCBLogo build
   requirements.

Expected red: the reviewed pair is accepted by normal mypy but produces 107
strict errors.

Focused check:

```sh
python3 -m mypy --strict \
  tests/native/wx_smoke.py \
  tests/native/test_wx_smoke.py
```

## Report and artifact contract

`SceneResult` contains:

- `name`: exact scene identifier;
- `error`: `None` or one failure string;
- `stages`: ordered `StageStatus` list;
- `pngs`: ordered paths to timeout/capture PNGs.

`StageStatus` contains:

- `scene`, `stage`, `name`;
- `status`: exactly `Ok` or `Failed`;
- `reason`: `None` for `Ok`, nonempty for `Failed`;
- `baseline`, `capture`, `diff`;
- `mismatch`: float for a completed same-mode/same-size comparison, otherwise
  `None`.

`results.txt` required rows:

```text
scene <scene> ... Ok
stage <scene>-<stage> ... Ok
png: <relative-or-recorded diagnostic path>
```

Failure rows use:

```text
scene <scene> ... Failed: <nonempty reason>
stage <scene>-<stage> ... Failed: <nonempty reason>
```

The report order is scene order then stage order, followed by PNG rows. A
setup/preflight failure is the first scene named `preflight`. An early scene
failure still emits rows for every later unattempted stage.

`artifact-index.md` required columns:

```text
| Scene | Stage | Status | Baseline | Capture | Diff | Mismatch |
```

Existing files use relative Markdown links. Missing links render `-`; completed
exact matches render `0.000000%`; incomplete comparisons render `-`.

Diff files are named `<scene>-<stage>-diff.png`; timeout captures are named
`<scene>-<stage>-timeout.png`. The output root must contain:

- `baselines/`
- `captures/`
- `diffs/`
- `scripts/`
- `scripts/acknowledgements/`
- `logs/`
- `console.log`
- `results.txt`
- `artifact-index.md`

`IT4` fixture `complete_scene_result.json` shall encode one successful stage and
`failed_scene_result.json` shall encode one failed plus one unattempted stage.

## Implement Tests integration

Each worker writes only its named tests in a detached worktree. A Development
Reviewer reviews that packet's exact diff. The Lead integrates reviewed test
patches, resolves fixture/type overlap, and runs:

```sh
python3 -m py_compile tests/native/wx_smoke.py tests/native/test_wx_smoke.py
python3 -m unittest tests/native/test_wx_smoke.py
```

The intended-red package passes this gate when:

- new behavior cases fail for the missing repair;
- no failure is caused by syntax, fixture corruption, or setup error;
- existing scene/baseline/UnitTests contracts stay green where unchanged;
- the expected-red reasons and exact test names are recorded.

One aggregate Development QA covers the complete Implement Tests stage. No
production implementation begins before its human checkpoint.

## Implement Changes checks

After each IC packet, run its owned test subset. After Lead integration, run:

```sh
python3 -m py_compile tests/native/wx_smoke.py tests/native/test_wx_smoke.py
python3 -m mypy --strict tests/native/wx_smoke.py tests/native/test_wx_smoke.py
python3 -m unittest tests/native/test_wx_smoke.py
```

Workflow static checks:

- one smoke Python invocation;
- UnitTests invocation unchanged;
- both awk Grade Tests lines byte-for-byte unchanged;
- artifact upload remains `always()` and retains unit result plus
  `reports/wx-smoke/**`;
- no mypy dependency change in UCBLogo build/runtime configuration.

## Native and live validation

### Exact setup and cleanup

Unit workers run from the assigned detached worktree. Each command starts with
a fresh task-owned output directory:

```sh
TMPDIR="/tmp/copilot/WASM-PR1-RR-2026-12-04/${PACKET_ID}" \
  python3 -m unittest tests/native/test_wx_smoke.py
```

Each worker removes only its own packet directory after the exact result is
recorded. Process tests use `try/finally` or registered cleanup and assert that
all configured PIDs have exited.

Mypy/Pillow preflight:

```sh
python3 --version
python3 -m mypy --version
python3 -m PIL
python3 -m mypy --strict \
  tests/native/wx_smoke.py \
  tests/native/test_wx_smoke.py
```

Baseline identity:

```sh
sha256sum tests/native/wx-smoke-baseline/*.png
```

The output must exactly match the immutable table above.

Fresh isolated build:

```sh
autoreconf --install
./configure --enable-objects --enable-gitid --disable-docs
grep -Fx '#define HAVE_WX 1' config.h
make
```

Existing wx UnitTests:

```sh
LOGOLIB="$PWD/logolib" \
  xvfb-run -e /dev/stdout --auto-servernum \
  "$PWD/ucblogo" UnitTests.lg - \
  -f "$PWD/logo-unit-test-results.txt" -x

awk '/\.\.\./ && ! /Ok$/{bad=1; print} END{exit bad}' \
  "$PWD/logo-unit-test-results.txt"
```

Run the command from the source `tests/` directory with the binary and
`LOGOLIB` paths resolved for the same isolated worktree.

Live smoke:

```sh
LOGOLIB="$PWD/logolib" \
TMPDIR="$PWD/reports/wx-smoke" \
python3 -u tests/native/wx_smoke.py "$PWD/ucblogo" \
  "$PWD/reports/wx-smoke"
```

Live Xauthority/X11 preflight is owned by the driver and test suite, but the
recorded evidence shall show the equivalent authorized and denied calls:

```sh
XAUTHORITY="<private-authority>" DISPLAY="<display>" \
  xdpyinfo

HOME="<empty-home>" DISPLAY="<display>" \
  xdpyinfo
```

Expected outcomes are authorized exit 0 and unauthorized nonzero.

TERM cleanup probe:

```sh
timeout -k 10s 4s python3 -u tests/native/wx_smoke.py \
  "$PWD/ucblogo" "$PWD/reports/wx-smoke-term"
```

The timeout status is expected. After it returns, the worker verifies by exact
recorded PID/process-group and private temp-root paths that no owned child or
authority root remains.

Required local evidence:

- 94 UnitTests individually report `Ok`.
- focused Python suite passes.
- strict mypy passes.
- hostile-path run completes without temp values in Logo source.
- authorized/unauthenticated X11 probe gives success/failure respectively.
- TERM-driven run leaves no owned Xvfb/UCBLogo process or temp root.
- missing-baseline and mismatch cases fail intentionally.
- local visual mismatch, if any, is not baseline-refresh evidence.

Required repaired-head fork CI:

- the exact repaired revision owns the run;
- mypy/static Python step passes;
- 19 or more focused Python tests pass;
- 94/94 UnitTests pass;
- XCB capability is true;
- capture helper completes within 30 seconds;
- all five captures are RGB 1024x768;
- each stage is `0.000000%` and baseline SHA-256 is unchanged;
- unauthenticated X11 connection fails;
- artifact contains all approved PNGs, captures, `console.log`, scripts, logs,
  `results.txt`, and `artifact-index.md`;
- artifact hash/ID, job/run ID, and repaired head are recorded.

If XCB fails, XWD is not removed and no baseline changes. The line returns to
Plan for an evidence-backed fallback decision.

## Stage QA and human gates

- **Implement Tests:** one aggregate QA after all reviewed test packets are
  integrated and the intended-red package is recorded. Then human checkpoint.
- **Implement Changes:** one aggregate QA after implementation, focused packet
  reviews, local validation, and final commit range. Then human checkpoint.
- **Code Review:** independent exact-revision review; repairs return only to the
  affected implementation packet with fresh focused validation.
- **Live CI/push:** separate exact remote, branch, and commit-range human
  approval remains required.
- **PR comments/thread resolution:** separate approval after live exact-revision
  evidence.

## Exit criteria

The Test Plan is ready only when:

- every review finding maps to a discriminating case or a documented no-change
  answer;
- packet fixtures and exact commands are worker-ready;
- same-file ownership and Lead integration are explicit;
- mypy is an optional development/tooling check, not a build dependency;
- all baseline/live-CI gates are exact;
- independent Test Plan QA passes;
- the user approves this exact Test Plan revision.

<!-- Co-authored by GitHub Copilot (MAI Code 2; reasoning-effort setting unavailable). Scope: PR 1 review-repair Test Plan with parallel TDD packets. -->
