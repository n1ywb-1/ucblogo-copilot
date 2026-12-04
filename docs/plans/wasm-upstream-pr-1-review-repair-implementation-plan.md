# Implementation Plan: WASM Phase 1 PR 1 Review Repairs

> **Status:** Plan-stage draft; independent Plan QA and explicit human approval
> pending. It authorizes no source edit, test edit, build, commit, push, PR
> mutation, thread resolution, baseline refresh, or upstream PR action.

**Task ID:** `WASM-PR1-RR-2026-12-04`
**Workstream:** WASM upstream integration Phase 1 PR 1
**Fork PR:** `n1ywb-1/ucblogo-code#2`
**Source checkout:** `/home/jeff/ucblogo-copilot/ucblogo-code`
**Source branch:** `pr1-wx-smoke`
**Reviewed head:** `e8329c40d0c8e289525ea37805a4c1b9f90b6d97`
**Base SHA:** `9759803a0c0af198a1937c04014b0ee2339ffab5`
**Approved Research:** `docs/research/wasm-pr1-review-repair-research-2026-12-04.md`
**Research SHA-256:** `e4694b5a890098fe1cdd0b5481475cb78c00c43cf57351243dbbc5504db9ac7d`
**Research QA:** PASS, exact package verified at 2026-12-04

## Objective

Repair all required review findings and the confirmed adjacent defects while
preserving the original PR 1 scope: native wx smoke and CI-owned visual-baseline
test infrastructure.

The repaired PR shall:

- keep the three scenes and five approved baseline stages;
- preserve the existing UnitTests invocation and both awk Grade Tests lines
  byte-for-byte;
- remove unsafe absolute temporary paths from generated Logo source;
- define and test the marker/acknowledgement protocol;
- use private Xauthority authentication for Xvfb;
- clean up Xvfb, UCBLogo, and task-owned temporary roots on normal failure and
  catchable termination;
- replace the custom XWD parser with Pillow XCB only if a live repaired-head
  capability and exact-capture gate passes;
- keep visual comparison, reports, and artifact behavior deterministic;
- refactor CI shell ownership into Python;
- add useful Python docstrings, focused protocol/security/lifecycle comments,
  complete practical type annotations, and strict mypy validation;
- keep mypy as optional development/CI-tooling validation, never as a UCBLogo
  runtime, Autotools, package, or build dependency.

## Resolved implementation choices

1. **Logo paths:** Run UCBLogo from an explicit isolated `cwd` and generate only
   fixed relative marker and data filenames. `pathlib.Path` fixes Python path
   construction, but path correctness does not depend on escaping arbitrary
   absolute values into Logo source.
2. **Acknowledgement:** Preserve the marker/ack handshake. The Python driver
   owns the marker and pending/ready acknowledgement paths; Logo owns the
   marker contents. `ready` is atomically replaced; the report-directory copy
   is diagnostics only.
3. **Xauthority:** Create a random MIT cookie in a private temporary workspace,
   restrict the authority file to `0600`, start Xvfb with `-auth`, and propagate
   the same `XAUTHORITY` to Xvfb, UCBLogo, capture, and the negative live
   check.
4. **Capture:** Prefer Pillow XCB. A bounded child/helper invocation shall
   preserve a Python-level capture timeout. If the live CI capability or
   exact-capture gate fails, the Plan implementation returns to the Plan gate
   to choose a justified XWD fallback rather than refreshing a baseline.
5. **Lifecycle:** Track every started process and task-owned temporary root.
   Handle TERM/INT with cleanup, terminate owned process groups with bounded
   TERM/wait/KILL, and verify no task-owned child remains. A subshell is not
   treated as sufficient process ownership.
6. **CI ownership:** One Python smoke invocation owns runtime directories,
   baseline existence/copy, console capture, structured report generation, and
   exit status. The workflow retains artifact upload as its only post-run
   ownership.
7. **Static typing:** Apply annotations and docstrings to all changed/new Python
   functions, classes, shared result shapes, and test helpers. Pass
   `python3 -m mypy --strict` on the two PR Python files. Mypy may be installed
   only as a separate CI/tooling step and shall not be added to `configure.ac`,
   `Makefile.am`, package manifests, or UCBLogo runtime/build requirements.

### Executable live XCB gate

XWD removal is conditional on this evidence from the exact repaired fork-PR
head:

1. A focused Python/CI preflight verifies `PIL.Image.core.HAVE_XCB` is true for
   the OS-provided Pillow and records its package version.
2. The bounded capture helper completes each requested capture within the
   Test-Plan threshold, initially 30 seconds, and returns RGB 1024x768.
3. The live wx smoke completes all five named stages using XCB.
4. Every capture compares exactly to its approved baseline:
   `0.000000%` mismatch, unchanged SHA-256, and no generated diff file.
5. The artifact contains the capability result, XCB/helper process result,
   capture dimensions/mode, five result rows, `console.log`, scripts, and the
   Xauthority-denial check.

If any condition fails, the worker records the exact stage, package capability,
timeout/process state, and artifact evidence. It does not remove XWD, refresh a
baseline, or select a fallback. The Plan returns for a documented fallback
decision.

## Scope

### Source files owned by the repair

- `ucblogo-code/.github/workflows/ci.yaml`
- `ucblogo-code/tests/native/wx_smoke.py`
- `ucblogo-code/tests/native/test_wx_smoke.py`
- `ucblogo-code/tests/native/wx-smoke-baseline/README.md`, only if
  Xauthority/capture provenance must be documented

No Python dependency manifest, `configure.ac`, `Makefile.am`, C source, Logo
suite, Web/PWA, deployment, or generated-artifact file shall change.

### Non-goals

- no HTML-string or sixth-stage implementation;
- no replacement of the awk UnitTests grader;
- no broad scene-registration/decorator refactor solely for style;
- no npm, pip, Node.js, or third-party runtime addition;
- no local or repaired-run baseline refresh;
- no host-wrapper workflow/process-policy change;
- no upstream PR, push, PR comment, or thread resolution from this Plan.

## Acceptance criteria

### Review behavior

- D-PR-01: the smoke workflow step is one readable Python invocation; setup,
  copy, console log, and failure propagation live in Python.
- D-PR-02: marker/ack ownership, `pending`/`ready`, atomic transition, polling,
  diagnostic mirror, timeout, and cleanup are documented and tested.
- D-PR-03: `<&>` remains as literal-output coverage, with a narrow comment that
  it is not HTML-string coverage.
- D-PR-04/07/09: generated Logo scripts contain no absolute temporary path and
  complete with spaces/metacharacters/newline-like hostile temporary roots.
- D-PR-05: Pillow XCB is capability-tested and exact on live repaired CI before
  XWD removal; unsupported XCB returns an explicit capture failure and leaves
  baselines unchanged.
- D-PR-06: Xvfb start, screen capture, protocol, and process/timeout failures
  remain distinguishable.
- D-PR-08: polling uses `time.monotonic()`, a named interval, and a sleep bounded
  by the remaining deadline.
- D-PR-10: `results.txt` and `artifact-index.md` have exact documented fields,
  failure rows, relative-link rules, and artifact completeness tests.
- D-PR-11: scene organization changes only where it improves an owned test
  packet; no framework is introduced solely for style.
- D-PR-12: 0600 Xauthority, Xvfb `-auth`, propagated `XAUTHORITY`, cleanup, and a
  live unauthenticated-client failure are demonstrated.
- D-PR-13: catchable external termination cleans owned process groups and temp
  roots; no task-owned Xvfb/UCBLogo process remains.
- D-PR-14: the Pillow deprecation is removed with equivalent differing-pixel
  counting.
- D-PR-15: changed/new Python code is documented and typed; strict mypy passes.

### Preservation and evidence

- all five baseline SHA-256 values remain unchanged;
- exact local/source checkout and branch/head are recorded;
- Python syntax and focused unit suite pass;
- strict mypy passes for both Python files;
- fresh wx objects build confirms `HAVE_WX=1`;
- existing wx UnitTests report 94/94 `Ok`;
- the existing UnitTests invocation and both awk Grade Tests lines are
  byte-for-byte unchanged;
- local missing-baseline, mismatch, stale-state, capture-failure, hostile-path,
  Xauthority-denial, and termination probes produce intentional outcomes;
- live repaired fork CI passes the Python static/unit steps, 94/94 UnitTests,
  five `0.000000%` stages, artifact/index completeness, and Xauthority-negative
  check;
- no local visual drift is used as baseline-refresh evidence;
- independent Review and aggregate QA pass against the exact final commit
  range.

## Validation commands

The next Test Plan shall bind exact setup and output to these candidate commands:

```sh
python3 -m py_compile tests/native/wx_smoke.py tests/native/test_wx_smoke.py
python3 -m mypy --strict tests/native/wx_smoke.py tests/native/test_wx_smoke.py
python3 -m unittest tests/native/test_wx_smoke.py
```

Focused negative paths shall be implemented as named tests rather than manual
ad hoc checks wherever practical. The native build/run commands are:

```sh
autoreconf --install
./configure --enable-objects --enable-gitid --disable-docs
grep -Fx '#define HAVE_WX 1' config.h
make
```

The existing wx UnitTests invocation and awk grading lines remain the command
source of truth from `.github/workflows/ci.yaml`.

## Worktree and integration strategy

All implementation begins from exact head
`e8329c40d0c8e289525ea37805a4c1b9f90b6d97`.

- Use isolated worktrees under `/tmp/copilot/WASM-PR1-RR-2026-12-04/`.
- Each worker receives one coherent packet and cannot stage or integrate into
  another worker's checkout.
- Multiple packets may edit the same Python file only in separate detached
  worktrees with explicit patch boundaries.
- One Development Lead owns the PR repair integration worktree, conflict
  resolution, local commit stream, and exact final diff.
- Mechanical patch conflicts may be integrated by the Lead after reviewing the
  semantics. A behavioral, scope, or dependency conflict returns to Plan.
- Workers return patches/commits, focused checks, changed paths, assumptions,
  and residual risks. They do not push or resolve threads.
- The Research sample commits `72f8d60` and `0fb3a86` are references only; they
  are not to be cherry-picked without independent review and fresh tests.

### Exact same-file patch boundaries

Because several packets touch `tests/native/wx_smoke.py`, each worker owns only
the semantic blocks below in its isolated worktree:

| Packet | Owned production/test blocks | Prohibited overlap |
| --- | --- | --- |
| Path | `PRELUDE`, file-I/O scene command block, `marker_ready()`, `wait_for_stage_marker()`, `write_acknowledgement()`, and the script/marker construction plus acknowledgement calls inside `run_scene()`; path/protocol test methods whose names begin `test_path_`, `test_ack_`, or `test_marker_` | Xauthority/process registry, capture backend, report formatting, CI |
| Lifecycle | Xauthority/Xvfb/error imports and constants, `create_xauthority()`, `start_xvfb()`, `stop()`, signal/temp registries, process launch and terminal cleanup inside `run_scene()`/`run_main()`; lifecycle test methods whose names begin `test_xvfb_`, `test_xauth_`, `test_process_`, or `test_termination_` | Logo script contents, capture backend, report formatting, CI |
| Capture | `capture()`, comparison/XCB helpers, `ScreenCaptureError`, the screenshot and comparison blocks inside `run_scene()`, removal of `struct`/XWD parser; capture/comparison test methods whose names begin `test_capture_`, `test_xcb_`, `test_compare_`, or `test_pillow_` | process lifecycle, acknowledgement protocol, report formatting, CI |
| Reports/CI | `prepare_report_directory()`, `copy_baselines()`, `build_artifact_index()`, `write_results()`, `write_preflight_report()`, console redirection and exit ownership in `run_main()`/`main()`, plus `.github/workflows/ci.yaml`; report/test/CI methods whose names begin `test_report_`, `test_artifact_`, or `test_console_` | acknowledgement/Xauthority/capture algorithms |
| Python | cross-cutting type aliases/`TypedDict`/`Protocol`, imports, annotations, docstrings, comments, and focused mypy checks after behavioral packets are integrated | semantic behavior changes; behavior corrections return to the owning packet |

The Lead owns any overlapping call-site reconciliation and shall reject a patch
that modifies a block outside its packet. If two packets require the same
call-site line, the Lead records that line as a serial integration hunk and
applies it only after both worker results are reviewed.

For every packet:

- one fresh Development Reviewer reviews the exact worker patch/worktree;
- the worker or Lead reruns the packet's focused check after any material repair;
- the Development Lead is the only commit owner;
- a local checkpoint commit may contain several reviewed packets only when each
  packet's review evidence identifies the exact included hunks;
- aggregate Implement Tests or Implement Changes QA reviews the cumulative
  commit range, as required by the shared workflow.

## Parallel Implementation Map

The Plan is organized for parallel TDD. Every implementation packet follows its
approved Test Plan, writes the smallest red test, reaches green with the
smallest production change, refactors under green checks, and returns exact
evidence. Packets may run concurrently only in isolated worktrees.

### Stage A — Test Plan

| ID | Exact deliverable | Input/dependency | Owner/output |
| --- | --- | --- | --- |
| TP1 | Create `docs/plans/wasm-upstream-pr-1-review-repair-test-plan.md` with mapped positive/negative cases, fixtures, exact commands, expected outputs, environment, cleanup, live-CI gates, typing policy, and regression scope | This Plan after Plan QA/human approval | Test Plan owner; QA and human approval required before Implement Tests |

TP1 is a separate stage. It is not implementation authorization by itself.

### Stage B — Implement Tests: parallel red-test packets

| ID | Exact packet | Inputs/readiness | Isolation and focused check | Output/owner |
| --- | --- | --- | --- | --- |
| IT1 | Path-owned `test_path_*`, `test_ack_*`, and `test_marker_*` methods: exact inventory, hostile cwd, no absolute path in Logo, pending/ready/malformed/withheld ack, atomic ready, mirror, bounded polling, early exit | TP1 approved | Independent worktree; focused named methods, then full file | Worker Path; fresh Development Reviewer; Lead commit owner |
| IT2 | Lifecycle-owned `test_xvfb_*`, `test_xauth_*`, `test_process_*`, and `test_termination_*` methods: mode/cookie/auth/env, unauthenticated failure, exceptions, cleanup, no survivor | TP1 approved; IT1 excludes lifecycle blocks | Independent worktree; focused named methods plus process fixtures | Worker Lifecycle; fresh Development Reviewer; Lead commit owner |
| IT3 | Capture-owned `test_capture_*`, `test_xcb_*`, `test_compare_*`, and `test_pillow_*` methods: capability/timeout, unsupported backend, RGB/size, stale/missing baseline, ratio, deprecation-safe count | TP1 approved | Independent worktree; focused named methods | Worker Capture; fresh Development Reviewer; Lead commit owner |
| IT4 | Reports-owned `test_report_*`, `test_artifact_*`, and `test_console_*` methods: dirs/copy, console, rows/links, setup failure, completeness, argument arrays/no shell | TP1 approved | Independent worktree; focused named methods | Worker Reports; fresh Development Reviewer; Lead commit owner |
| IT5 | Python-owned typed fixtures/helpers and static contract; strict mypy invocation; useful-docstring checks only if TP1 makes them automatable; no dependency change | TP1 approved; IT1–IT4 definitions available | Independent worktree; `python3 -m mypy --strict ...` expected red | Worker Python; fresh Development Reviewer; Lead commit owner |

All IT packets target different line ranges but the same test file. They shall
not run in one checkout concurrently. The Lead integrates the reviewed patches
once, resolves fixture/type overlaps, reruns the complete focused suite, and
obtains aggregate Implement Tests QA before production changes.

### Stage C — Implement Changes: parallel repair packets

| ID | Exact packet | Inputs/readiness | Isolation and focused check | Output/owner |
| --- | --- | --- | --- | --- |
| IC1 | Implement only Path-owned blocks: fixed relative script/cwd names, marker/ack protocol, monotonic bounded polling, and path-safe file-I/O scene | IT1 integrated and red | Independent worktree; IT1 methods plus scene suite | Worker Path; fresh Development Reviewer; Lead commit owner |
| IC2 | Implement only Lifecycle-owned blocks: Xauthority, Xvfb auth/env, process-group/TERM/INT cleanup, and temp-root registry | IT2 integrated and red | Independent worktree; IT2 methods plus process fixtures | Worker Lifecycle; fresh Development Reviewer; Lead commit owner |
| IC3 | Implement only Capture-owned blocks: bounded Pillow XCB helper, capability/errors, exact comparison, and deprecation-safe counting; XWD removal waits for executable live gate | IT3 integrated and red | Independent worktree; IT3 methods plus capture comparison | Worker Capture; fresh Development Reviewer; Lead commit owner |
| IC4 | Implement only Reports/CI-owned blocks: Python-owned dirs/copy/console/reporting and one workflow invocation plus artifact upload; preserve UnitTests/awk lines | IT4 integrated and red | Independent worktree; IT4 methods plus workflow assertions | Worker Reports; fresh Development Reviewer; Lead commit owner |
| IC5 | After behavioral integration, annotate/document the driver/tests, add typed stage/result/process shapes, and add a separate strict-mypy CI tooling step without build/runtime dependency changes | IC1–IC4 integrated; IT5 red | Lead worktree; strict mypy plus full Python suite | Dedicated Python Worker; fresh Development Reviewer; Lead commit owner |

IC1–IC4 may be developed in parallel in isolated worktrees. IC5 is serial after
the behavioral integration because it touches all changed Python surfaces.
After each packet, the Worker reruns only its discriminating checks, then the
Lead replays/reconciles it against the integration worktree and reruns the
complete Python suite.

### Stage D — Integration and Code Review

| ID | Exact task | Dependency | Owner/check |
| --- | --- | --- | --- |
| INT1 | Integrate reviewed IT/IC patches; resolve exact-file conflicts; inspect complete staged diff and allowed-file boundary | All focused packet checks pass | Development Lead; full Python syntax/mypy/unit suite |
| INT2 | Fresh native wx build, 94/94 UnitTests, local negative/security probes, and baseline-hash verification | INT1 | Validation owner; commands and stale-artifact identity recorded |
| REV1 | Independent code/security review of the exact local commit range | INT2 | Development Reviewer; no implementation by reviewer |
| QA1 | Aggregate Implement Tests/Changes QA over exact cumulative diff, focused reviews, and final local SHA/range | REV1 | Development QA |
| CI1 | Push only after exact remote/branch/commit-range human approval; rerun fork PR CI | QA1 plus push approval | Orchestrator/Lead; live exact-head evidence |
| RR1 | Prepare thread-by-thread replies/resolution evidence | CI1 green plus separate PR-response approval | Orchestrator; no automatic resolution |

INT1 -> INT2 -> REV1 -> QA1 is the local critical path. CI1 is not authorized
by this Plan and remains separately approval-gated. RR1 is also separately
approval-gated.

## Required negative and edge cases

The Test Plan and worker packets shall cover:

- temp roots containing spaces, semicolons, brackets, quotes, dollar signs, and
  newline-like content without putting them in Logo source;
- generated scripts containing no absolute runtime path for markers/data;
- no `shell=True`, `os.system`, shell command strings, or interpolated external
  Logo data;
- pending, ready, malformed, missing, withheld, atomic, and stale acknowledgements;
- marker ready with early process exit, process crash, timeout, and later stages
  remaining visible as unattempted;
- Xauthority mode, random entry, missing `xauth`, Xvfb `-auth` failure,
  authorized success, unauthenticated denial, and cleanup;
- XCB unavailable, XCB timeout, zero/incorrect mode/size, and exact 1024x768
  capture;
- exact XWD fallback behavior only if Plan returns from the live XCB gate with
  an approved fallback decision;
- exact RGB pixel comparison, missing baseline, malformed image, mismatch,
  zero mismatch, and Pillow compatibility;
- external TERM/INT cleanup and final absence of task-owned PIDs/work dirs;
- `results.txt`/index fields, relative links, failed rows, setup failure, and
  artifact-completeness failure;
- strict mypy failure on an intentionally untyped fixture only where it tests
  the static gate; production files pass strict mode.

## Baseline policy

The five approved baseline hashes are immutable for this repair:

| Baseline | SHA-256 |
| --- | --- |
| `text-before-clear.png` | `8e70779628258b4988888d351ef890f50de637ab508d48ed81efdc54fde880df` |
| `text-after-clear.png` | `44bae855a5cd8cd763f4584e84f31e1b43dbfd07ae1a4341c745b2471718ef53` |
| `graphics-shapes.png` | `99a5fad8eb73bcb30411530cee88d6ba776b871f1d66154ac8cfea2b20c42db0` |
| `graphics-background.png` | `e75f305ea8e366e32080e684a6cc4450cc89afe33965b26a1f51ed8d74efc814` |
| `fileio-roundtrip.png` | `2c97a3117569136d3a9ffd654b95c1e7a4fc0aa713a0539a769fea3b99ffef8f` |

No command in this Plan may refresh, regenerate, replace, or silently approve a
baseline. Local runner drift is expected and is recorded, not accepted as a new
image. A repaired live CI mismatch blocks advancement and returns to Research
if the cause changes scope or to Plan/Test Plan if capture setup is wrong.

## Rollback and failure policy

- Keep the active `pr1-wx-smoke` checkout unchanged while workers operate in
  isolated worktrees.
- If a packet fails, preserve its worktree, focused evidence, and diagnosis;
  repair within the approved Test/Implement stage up to the three-attempt rule.
- If a behavioral dependency conflicts across packets, stop integration and
  return that issue to Plan; do not improvise a cross-packet architecture.
- If integrated local changes fail, make a new reviewed corrective commit or
  approved forward revert. Do not rewrite already-pushed history.
- If repaired live XCB support is absent, no XWD fallback is silently chosen:
  return to Plan with the live evidence.
- If a baseline changes, stop the line and request the separate baseline
  decision.
- If a pushed commit exists, all push or history decisions require fresh
  exact-scope approval.

## Required QA package

Final local and live QA receives:

- starting and final SHAs plus exact commit range;
- complete integrated diff and allowed-file proof;
- packet-level focused test/mypy/build evidence and independent review results;
- 94/94 UnitTests and exact selected macros;
- local Xauthority, hostile-path, capture, report, and termination evidence;
- live run/job/artifact IDs and all five stage ratios;
- unchanged baseline hashes;
- strict mypy command and version without build/runtime dependency changes;
- review-thread mapping and response/resolution state;
- confirmation that UnitTests/awk grader and `<&>` behavior are unchanged;
- remaining blockers and residual risks.

## Exit conditions

The repair line is complete only after:

- Plan QA and human approval;
- Test Plan QA and human approval;
- Implement Tests aggregate QA and human approval;
- Implement Changes aggregate QA and human approval;
- independent Code Review and final QA;
- exact-revision live fork CI green;
- separate human approval for any push and thread resolution;
- historical handoff/research/workflow records remain unchanged;
- the resulting local/source and fork PR state is reported exactly.

<!-- Co-authored by GitHub Copilot (MAI Code 2; reasoning-effort setting unavailable). Scope: Phase 1 PR 1 review-repair implementation plan. Energy (kWh) and CO2: unavailable. -->
