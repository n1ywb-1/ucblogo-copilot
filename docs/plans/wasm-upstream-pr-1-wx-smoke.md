# Implementation Plan: PR 1 - wx Smoke and CI-Owned Visual Baselines

> **Status:** Proposed implementation plan. It authorizes no branch, commit, push, PR, build, package installation, or CI change.

## Objective

Add a reproducible wx GUI smoke test and six-stage visual-diff coverage to the existing wx objects CI job.

PR 1 is the first native Python/Pillow acceptance pilot. It shall use the operating-system `python3-pil` package, not `pip`, and shall upload all captures, mismatches, and diagnostics as easy-to-review GitHub Actions artifacts.

## Review Question

Can the wx four-scene/six-stage smoke run reproducibly on CI with approved CI-owned baselines and generated images that a human can review easily?

## Scope

### Files

- `tests/native/wx_smoke.py`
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

## Baseline and Artifact Policy

Approved baselines shall come only from a fresh CI run using the corrected smoke driver.

The CI artifact shall include:

- Every baseline PNG
- Every fresh stage capture PNG
- Pixel-diff/mismatch PNGs when a mismatch occurs
- `results.txt`
- Generated acknowledgement and command scripts
- Application and Xvfb logs
- A human-readable `artifact-index.md`

Every PNG shall have a stable, documented name:

- `text-before-clear.png`
- `text-after-clear.png`
- `graphics-shapes.png`
- `graphics-background.png`
- `fileio-roundtrip.png`
- `htmlstring-markup.png`

The artifact summary shall list:

- Scene and stage name
- Baseline path
- Fresh capture path
- Pixel mismatch ratio
- Pass/fail state
- Direct links to the PNG names inside the artifact

GitHub Actions shall archive on success and failure with:

```yaml
uses: actions/upload-artifact@v4
with:
  if-no-files-found: error
  retention-days: 14
  path: |
    reports/wx-smoke/**
```

The exact retention period may vary, but it shall be explicit and reviewable.

## Existing Smoke Coverage

The smoke run shall cover all four scene groups:

- Text
- Graphics
- File I/O
- HTML-string or literal markup

The six approved stage baselines shall remain unchanged unless a maintainer intentionally approves an appearance change.

## Preflight

1. Recheck upstream master and the exact source SHA.
2. Confirm the existing wx objects build succeeds under Xvfb.
3. Confirm `python3-pil` is available in the GitHub Ubuntu environment.
4. Confirm six baseline PNGs exist and match CI geometry.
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

1. Install Xvfb and the approved Python dependencies:
   - `x11-apps`
   - `x11-utils`
   - `xauth`
   - `xvfb`
   - `python3-pil`
2. Create `TMPDIR="$GITHUB_WORKSPACE/reports/wx-smoke"`.
3. Run the smoke driver against the freshly built wx executable.
4. Run all stages even after a visual mismatch.
5. Write `artifact-index.md`.
6. Archive the directory in every success/failure state.

The existing wx UnitTests job shall remain unchanged except for directly necessary Python/Xvfb setup.

Do not add Node/npm setup, the JavaScript Logo grader, terminal CI, PTY harnesses, ASAN, or makehelp changes.

## Merge Gate

PR 1 may merge only if:

- The four scenes run on a fresh wx objects build
- All six stages produce named capture PNGs
- CI-owned baselines pass at `0.000%` or an explicitly approved replacement
- Negative-path tests demonstrate nonzero failure
- `results.txt` and `artifact-index.md` are retained
- The GitHub artifact contains every capture/mismatch/log/script needed for human review
- Existing wx UnitTests remain individually green
- The staged diff contains only smoke, Pillow, baseline, artifact, and directly necessary CI files

Approval or rejection of this PR is the upstream disposition for native Python/Pillow tooling.

## Attribution

Co-authored-by: GitHub Copilot <223556219+Copilot@users.noreply.github.com>
