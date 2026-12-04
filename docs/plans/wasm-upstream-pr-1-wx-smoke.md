# Implementation Plan: PR 1 - wx Smoke and CI-Owned Visual Baselines

> **Status:** Plan-stage draft approved for bounded planning; implementation remains gated. It authorizes no branch, commit, push, PR, build, package installation, or CI change.

## Objective

Add a reproducible wx GUI smoke test and five-stage visual-diff coverage to the existing wx objects CI job.

PR 1 is the first native Python/Pillow acceptance pilot. It shall use the operating-system `python3-pil` package, not `pip`, and shall upload all captures, mismatches, and diagnostics as easy-to-review GitHub Actions artifacts.

Terminology: `python3-pil` is the Ubuntu/Debian system package, Pillow is the Python imaging library it provides, and PR 1 imports the library as `PIL`.

## Review Question

Can the wx three-scene/five-stage smoke run reproducibly on CI with approved CI-owned baselines and generated images that a human can review easily?

## Resolved Trade-offs

- **CI ownership:** extend the existing `build_and_test` wx objects job rather than adding a separate job.
- **Runner policy:** preserve upstream master's existing `ubuntu-latest` runner choice; do not add a runner pin or runner matrix in PR 1.
- **Dependency policy:** install `x11-apps`, `x11-utils`, `xauth`, `xvfb`, and `python3-pil` explicitly. The smoke driver shall import Pillow through `PIL`; no `pip` package installation is allowed.
- **Artifact layout:** upload one `reports/wx-smoke/**` artifact containing all baselines, fresh captures, mismatch images, logs, scripts, `results.txt`, and `artifact-index.md`.
- **Visual comparison:** pass only at `0.000%` changed pixels. Baseline or comparison changes require a separate intentional approval.

## Scope

### Files

- `tests/native/wx_smoke.py`
- `tests/native/test_wx_smoke.py`
- `tests/native/wx-smoke-baseline/README.md`
- `tests/native/wx-smoke-baseline/*.png`
- `.github/workflows/ci.yaml`
- Directly necessary test-result or artifact summary file

### Excludes

- Makehelp implementation
- Python native Logo-result grader
- Terminal objects/no-objects CI
- PTY smoke
- ASAN CI
- Logo suite expansion
- Node/npm dependencies
- PWA, Web, deployment, or generated-artifact implementation
- HTML-string or literal-markup smoke coverage, until it is explicitly restored at the Phase 4 integration point

## Implementation-Ready Parallel Implementation Map

### Base and isolation

- **Base:** recheck upstream master and record the exact SHA. The approved planning baseline is `9759803a0c0af198a1937c04014b0ee2339ffab5`; implementation may start only from that SHA or an explicitly named predecessor approved at implementation approval.
- **Worktree:** use `/home/jeff/ucblogo-copilot/ucblogo-code`, not a separate `/home/jeff/ucblogo-code` checkout.
- **Branch:** a short upstream master-based integration branch will be named at implementation start. The frozen `wasm` branch is immutable.
- **Write boundaries:** CI and test/native files are the only implementation-write areas. No C, Makefile, suite, Web, PWA, deployment, or generated-artifact file is owned by PR 1.

### Task graph

| ID | Owner | Ready / depends on | Isolated write and build state | Inputs | Writable scope | Output contract | Review / commit owner | Focused validation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PR1-1 | Development Worker: smoke driver | Ready now | Task-owned worktree based on the exact approved base; no build mutation until a wx build is explicitly started. | Frozen `wasm:tests/native/wx_smoke.py`, current master CI/build, approved report contract. | `tests/native/wx_smoke.py` | Adapted driver with stable stages, strict pixel equality, independent scene results, capture paths, and summary generation. | Development Reviewer reviews exact staged file; Development Lead commits integrated content. | Unit-test matching/mismatching/missing-baseline behavior and run a fresh wx build under Xvfb. |
| PR1-2 | Development Worker: negative tests | Ready now after the PR1-1 helper interface is named | Separate patch boundary; no build state; imports only the PR1-1 module interface. | PR1-1 public helper names and frozen lifecycle behavior. | `tests/native/test_wx_smoke.py` | Standard-library tests for match, mismatch, missing baseline, withheld acknowledgement, early exit, polling exhaustion, stale state, and post-`bye` cleanup. | Development Reviewer reviews exact staged file; Development Lead commits integrated content. | Run only the focused Python test file with no pip dependencies. |
| PR1-3 | Development Worker: CI | Ready now | Separate CI patch boundary; no source build state. | Current `build_and_test` job and approved timeout/package/artifact choices. | `.github/workflows/ci.yaml` | Explicit packages, 10-minute job timeout, 2-minute UnitTests timeout, 3-minute smoke timeout, baseline copy, report subdirectories, and always archive. | Development Reviewer reviews exact staged workflow; Development Lead commits integrated content. | Parse YAML and run the wx CI job from a fresh merge candidate. |
| PR1-4 | Development Worker: baselines | Blocked until PR1-1 and PR1-3 have a fresh approved CI run | Baseline PNGs are capture artifacts only; no source or build edits outside the named baseline paths. | Fresh CI captures and human baseline approval. | `tests/native/wx-smoke-baseline/README.md` and five named PNG baselines | Five approved CI-owned PNGs plus an environment/run inventory. | Development Reviewer reviews bytes and staged diff; Development Lead commits integrated content. | Exact repeated capture comparison at `0.000%`. |
| PR1-5 | Development QA: report verification | Depends on PR1-1 and PR1-3; no implementation writes | Read-only validation of the integrated report contract; no build state. | PR1-1 and PR1-3 generated success/mismatch/setup-failure reports. | None | Verify `results.txt`, `artifact-index.md`, baseline/capture/diff/log/script paths, links, and missing-file failure. | Development QA owns verification verdict; Development Lead owns any required repair handoff. | Run the review matrix and confirm the archive is complete. |
| PR1-6 | Development Lead: integration/reduce | Integration/reduce only after PR1-1 through PR1-5 outputs are ready | Shared PR1 worktree and isolated build directory; no concurrent source writes. | Complete staged PR1 patch set and focused evidence. | Complete staged diff | A coherent staged diff, exact commit range, scope QA, review evidence, and an upstream PR only after human Plan/Test Plan/implementation approvals. | Development Lead stages and commits, sends the exact staged diff to Development Reviewer, and creates the upstream PR after aggregate Development QA and human sign-off. | Scope QA plus aggregate regression evidence before human sign-off. |

**Parallel wave 1:** PR1-1 and PR1-2 may run concurrently only after the driver interface is agreed. PR1-3 may run independently, while PR1-4 is blocked until fresh approved CI geometry exists. PR1-5 follows PR1-1 and may be integrated serially with PR1-3 if it changes the same workflow/report contract.

**Serial-only:** baseline capture and approval, CI smoke execution, final artifact review, and upstream PR creation. These steps are serial because baseline bytes and artifact ownership cannot be finalized independently of the fresh CI run.

**Critical path:** exact base -> buildable driver -> explicit CI package setup -> fresh CI run -> baseline approval -> strict CI pass -> artifact review -> PR.

**Integration/reduce:** the stage owner shall produce one coherent staged diff, keep UnitTests and smoke evidence identifiable, and reject any C or Web hunk before code review.

## Rollback

Rollback is limited to reverting or removing the PR 1 test, baseline, report, and CI hunks. No C implementation rollback or frozen-`wasm` branch rewrite is required. If a fresh CI baseline is rejected or a mismatch is environmental, remove no historical source inventory and do not refresh a baseline outside the approved fresh CI run.

## Baseline and Artifact Policy

Approved baselines shall come only from a fresh CI run using the corrected smoke driver.

The CI artifact shall include:

- Every baseline PNG under `baselines/<stage>.png`
- Every fresh stage capture PNG under `captures/<stage>.png`
- Pixel-diff/mismatch PNGs under `diffs/<stage>-diff.png` when a mismatch occurs
- `results.txt` at the report root
- Generated acknowledgement and command scripts under `scripts/`
- Application and Xvfb logs under `logs/`
- A human-readable `artifact-index.md` at the report root

Every PNG shall have a stable, documented name:

- `text-before-clear.png`
- `text-after-clear.png`
- `graphics-shapes.png`
- `graphics-background.png`
- `fileio-roundtrip.png`

The CI step shall copy all five committed baselines into `baselines/` before the smoke run. The driver shall write captures to `captures/`, mismatch diffs to `diffs/`, acknowledgement and generated Logo scripts to `scripts/`, application logs to `logs/`, and the two summary files at the report root.

The deterministic diagnostic names shall be:

- Generated Logo scripts: `scripts/text.lg`, `scripts/graphics.lg`, and `scripts/fileio.lg`.
- Runtime acknowledgement mirrors: `scripts/acknowledgements/text-before-clear.ack`, `scripts/acknowledgements/text-after-clear.ack`, `scripts/acknowledgements/graphics-shapes.ack`, `scripts/acknowledgements/graphics-background.ack`, and `scripts/acknowledgements/fileio-roundtrip.ack`.
- Application logs: `logs/text.log`, `logs/graphics.log`, and `logs/fileio.log`.
- Xvfb startup/runtime log: `logs/xvfb.log`.

The artifact summary shall list:

- Scene and stage name
- Baseline path under `baselines/`
- Fresh capture path under `captures/`
- Pixel mismatch ratio, for example `0.000%`
- Pixel-diff path under `diffs/` when mismatching
- Pass/fail state
- Direct links to the PNG names inside the artifact

Comparison shall require an exact RGB size, mode, and pixel match. It shall use no channel-tolerance or changed-pixel-ratio threshold. A size mismatch or any differing pixel is a failure and shall produce the named diff PNG.

GitHub Actions shall archive on success and failure with:

```yaml
uses: actions/upload-artifact@v4
with:
  name: wx-smoke-and-unit-test-results
  if-no-files-found: error
  retention-days: 14
  path: |
    reports/wx-smoke/**
```

The exact retention period may vary, but it shall be explicit and reviewable.

## Existing Smoke Coverage

The smoke run shall cover all three scene groups:

- Text
- Graphics
- File I/O

The five approved stage baselines shall remain unchanged unless a maintainer intentionally approves an appearance change.

### HTML-string restoration point

The HTML-string/literal-markup stage is deferred from PR 1. Restore `htmlstring-markup.png`, the `htmlstring` scene, and its acknowledgement/log/script coverage after Phase 4 PR 4.5 adds the shared NODE/HTML data contract and PR 4.10 establishes target-neutral ordinary/HTML-string printing while preserving native literal output and wx markup behavior. The restoration requires a separately approved fresh-CI baseline and merge gate; it shall not be silently added back to PR 1.

## Preflight

1. Recheck upstream master and the exact source SHA.
2. Confirm the existing wx objects build succeeds under Xvfb.
3. Confirm `python3-pil` is available in the GitHub Ubuntu environment.
4. Confirm five baseline PNGs exist and match CI geometry.
5. Confirm no stale prior smoke process or acknowledgement file exists.

## TDD and Negative-Path Checks

Before adding CI, validate the driver against:

- A matching baseline
- A deliberately mismatching baseline
- A missing baseline
- A withheld acknowledgement
- Early process exit
- Exhausted acknowledgement polling
- Script-completion versus post-`bye` process-cleanup separation
- A GUI process that remains open after capture

Negative-path checks shall fail the smoke job and retain diagnostics. They shall not be converted into passing aggregate text.

## CI Implementation

Add to the existing wx objects job:

1. Set an explicit 10-minute job timeout and preserve a 2-minute UnitTests step timeout.
2. Install Xvfb and the approved Python dependencies:
   - `x11-apps`
   - `x11-utils`
   - `xauth`
   - `xvfb`
   - `python3-pil`
3. Create `TMPDIR="$GITHUB_WORKSPACE/reports/wx-smoke"` and the `baselines/`, `captures/`, `diffs/`, `scripts/`, and `logs/` subdirectories.
4. Copy each of the five committed baselines explicitly into `baselines/`.
5. Run the smoke driver with a 3-minute step timeout against the freshly built wx executable.
6. Run all stages even after a visual mismatch.
7. Write `results.txt` and `artifact-index.md` at the report root.
8. Archive the directory in every success/failure state with a missing-artifact failure.

The existing wx UnitTests job shall remain unchanged except for directly necessary Python/Xvfb setup.

Do not add Node/npm setup, the JavaScript Logo grader, terminal CI, PTY harnesses, ASAN, or makehelp changes.

## Merge Gate

PR 1 may merge only if:

- The three scenes run on a fresh wx objects build
- All five stages produce named capture PNGs
- CI-owned baselines pass at `0.000%` or an explicitly approved replacement
- Negative-path tests demonstrate nonzero failure
- `results.txt` and `artifact-index.md` are retained
- The GitHub artifact contains every capture/mismatch/log/script needed for human review
- Existing wx UnitTests remain individually green
- The staged diff contains only smoke, Pillow, baseline, artifact, and directly necessary CI files

Approval or rejection of this PR is the upstream disposition for native Python/Pillow tooling.

## Attribution

Co-authored-by: GitHub Copilot <223556219+Copilot@users.noreply.github.com>
