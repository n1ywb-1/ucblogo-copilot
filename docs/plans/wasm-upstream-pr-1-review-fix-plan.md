# Implementation Plan: Address PR 2 wx Smoke Review Findings

**Status:** Handoff plan; no implementation performed
**PR:** `n1ywb-1/ucblogo-code#2`
**Source checkout:** `/home/jeff/ucblogo-copilot/ucblogo-code`
**Branch:** `pr1-wx-smoke`
**Current PR head:** `e8329c40d0c8e289525ea37805a4c1b9f90b6d97`
**Base:** upstream master at `9759803a0c0af198a1937c04014b0ee2339ffab5`

## Objective

Repair all required PR review concerns and the Xvfb authentication finding
without changing PR scope. Keep the PR as wx smoke/test infrastructure, preserve
the existing UnitTests and awk grader, retain the five CI-owned baselines, and
produce reviewable security/lifecycle evidence.

## Non-goals

- Do not add HTML-string implementation or a sixth smoke stage.
- Do not replace the existing awk UnitTests grader.
- Do not reorganize declarative scenes solely for style.
- Do not add npm, pip dependencies, Node.js, or PWA/Web behavior.
- Do not create or push an upstream PR.
- Do not resolve GitHub threads from this plan artifact alone.

## Work boundaries

Allowed source changes:

- `.github/workflows/ci.yaml`
- `tests/native/wx_smoke.py`
- `tests/native/test_wx_smoke.py`
- `tests/native/wx-smoke-baseline/README.md` only if capture/Xauthority
  provenance must be documented

No C, Logo suite, Web, PWA, deployment, generated artifact, or unrelated
configuration file may change.

## Ordered work

### R1. Establish the repaired revision

1. Verify the local source root is the declared submodule.
2. Verify the branch and remote PR head.
3. Confirm the worktree is clean.
4. Do not amend pushed commits; make a new local semantic commit for the
   review repairs.

### R2. Add focused tests before implementation

Extend `tests/native/test_wx_smoke.py` with discriminating tests for:

- exact scene-to-stage inventory and no HTML-string stage;
- `Path`/temporary-directory construction with spaces and metacharacters;
- explicit acknowledgement contract (`pending`, `ready`, atomic replacement);
- Xauthority file path, `0600` mode, Xvfb `-auth`, and `XAUTHORITY` propagation;
- unauthenticated X11 connection failure in the live validation environment;
- `ImageGrab` XCB capability and exact 1024x768 RGB capture, if supported;
- unsupported screenshot backend failure and no baseline refresh;
- specific capture/Xvfb exception types;
- one-second or otherwise documented polling interval;
- `results.txt` and artifact-index exact fields and failure status;
- generated Logo script containing no absolute temporary path;
- subprocess calls using argument arrays and no `shell=True`.

Focused command:

```sh
python3 -m unittest tests/native/test_wx_smoke.py
```

### R3. Refactor CI ownership into Python

Move these concerns out of `.github/workflows/ci.yaml`:

- report directory creation;
- five baseline existence checks;
- baseline copy into the runtime directory;
- smoke console log capture;
- report completeness failure.

The workflow smoke step should reduce to one readable Python invocation with a
separate artifact-upload step. Existing UnitTests and both original awk Grade
Tests lines must remain byte-for-byte unchanged.

### R4. Implement the acknowledgement contract

- Write a module docstring or narrow protocol comment at `PRELUDE`.
- Define marker ownership, ack path, values, transition, timeout, atomic write,
  mirror purpose, and cleanup.
- Construct ack suffix paths with `pathlib.Path`.
- Keep report-directory acknowledgement copies as diagnostics, not the runtime
  source of truth.

### R5. Secure the Xvfb lifecycle

- Generate a private random Xauthority cookie in the temporary workspace.
- Restrict the file to owner read/write.
- Start Xvfb with `-auth`.
- Set `XAUTHORITY` for Xvfb, UCBLogo, capture, and optional `xwininfo`.
- Remove the authority file and temporary workspace during success and failure.
- Add a live negative check that a client without the cookie cannot connect.

### R6. Replace unsafe/inconvenient path interpolation

- Use `pathlib.Path` for temporary directories, scripts, markers, ack files,
  captures, diffs, baselines, logs, and Xauthority.
- Do not insert absolute temporary paths into Logo scene strings.
- Run the Logo script from an explicit `cwd` and use fixed relative names.
- Retain `<&>` as test data with a comment that it is literal output coverage,
  not HTML-string implementation coverage.

### R7. Replace the XWD parser if CI supports it

1. In live-capable local or CI setup, assert Pillow XCB support.
2. Try `ImageGrab.grab(xdisplay=display)`.
3. Compare captures from this method to all five approved baselines.
4. If all five are exact, remove:
   - `struct`;
   - `xwd`;
   - `xwd_to_image()`;
   - unnecessary `x11-utils`/`x11-apps` dependencies only if live evidence shows
     they are no longer needed.
5. If a live capture differs or XCB support is absent, retain the parser but
   document the reason and add parser-format tests.

This task must not silently refresh baselines.

### R8. Tighten failure semantics

- Add `XvfbStartError`, `ScreenCaptureError`, and `SmokeProtocolError`.
- Preserve structured stage states for setup, timeout, early exit, visual
  mismatch, and process cleanup.
- Use `time.monotonic()` and a named polling constant.
- Keep all unattempted later stages visible after an early-stage failure.

### R9. Re-run local verification

Required:

1. Python syntax compile.
2. Focused unit suite: all tests pass.
3. Fresh wx objects build with exact selected macros.
4. Existing wx UnitTests: 94/94 individual `Ok`.
5. Intentional missing-baseline negative path.
6. Intentional mismatch path.
7. Xauthority negative connection path.
8. Approved-baseline local smoke result is recorded but local pixel drift may
   differ from CI geometry and is not baseline-refresh evidence.

### R10. Push and rerun live CI

1. Review and stage only the allowed source files.
2. Inspect the complete staged diff.
3. Run independent code review.
4. Commit with a new commit; do not amend already pushed commits.
5. Push only `pr1-wx-smoke` to `origin`.
6. Re-run draft fork PR CI.
7. Require 94/94 UnitTests, focused Python tests, five `0.000000%` stages, all
   required artifacts, and no baseline hash changes.

### R11. Thread-by-thread response

After the exact revised head is green:

- D-PR-01/D-PR-02/D-PR-04/D-PR-05/D-PR-06/D-PR-07/D-PR-08:
  reply with the exact commit and focused evidence, then resolve if authorized.
- D-PR-03: reply that `<&>` remains as literal text coverage and no change is
  needed.
- D-PR-09: reply with argument-array and hostile-path tests.
- D-PR-11: reply that function/decorator organization is recorded as a
  case-by-case future preference and is intentionally not a PR #2 refactor.
- D-PR-12: reply with the live unauthenticated-X11 failure evidence.
- D-PR-10: reply with the documented result/index format and exact tests.

Do not close a thread from a plan or stale commit.

## Required QA package

Aggregate QA must receive:

- exact pre/post SHAs;
- complete commit range;
- full staged diff and file ownership;
- focused unit results;
- build and wx UnitTest evidence;
- local negative/security checks;
- live CI run, job, artifact, and stage ratios;
- baseline SHA-256 verification;
- independent code-review verdict;
- unresolved/resolved thread mapping;
- confirmation that the awk Grade Tests block and `<&>` behavior are unchanged.

## Exit conditions

The review-repair line is complete only when:

- all required review items are addressed or explicitly answered;
- the Xauthority finding is fixed and live-tested;
- local and live evidence is green;
- independent code review and aggregate QA pass;
- no unrelated source or host-wrapper file is committed;
- the fork draft PR remains the only PR target.

<!-- Co-authored by GitHub Copilot. Scope: PR #2 review repair handoff plan. -->
