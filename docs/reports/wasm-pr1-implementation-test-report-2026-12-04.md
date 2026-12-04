# Test Report: WASM Upstream Integration Phase 1 PR 1

**Status:** Local implementation validation complete
**Tested:** 2026-12-04 (UTC)
**Submodule:** `/home/jeff/ucblogo-copilot/ucblogo-code`
**Branch:** `pr1-wx-smoke`
**Base:** `9759803a0c0af198a1937c04014b0ee2339ffab5`
**Implementation commit:** `b2bbeb21a60bb4ea72cb44be26311e3b5aec43c9`

## Scope

Validated the PR 1 wx smoke implementation and CI wiring only:

- Text: before-clear and after-clear
- Graphics: shapes and background
- File I/O: roundtrip
- OS `python3-pil`/PIL package policy
- Existing `build_and_test` CI job
- Strict zero-pixel-difference baseline comparison
- Individual unit and wx UnitTest reporting

No HTML-string/literal-markup smoke stage is in PR 1. HTML-string restoration
is deferred to Phase 4 PR 4.5 and PR 4.10.

## Results

| Check | Result | Evidence |
| --- | --- | --- |
| wx objects build | PASS | Fresh `autoreconf`, `./configure --enable-objects --enable-gitid --disable-docs`, `grep HAVE_WX`, and `make` completed successfully |
| Focused smoke unit suite | PASS | 19 tests passed |
| wx UnitTests | PASS | 94 individual result lines were `Ok`; 0 non-Ok lines |
| Missing-baseline probe | PASS for negative behavior | All five stages captured 1024x768 RGB PNGs; smoke exited 1 and retained missing-baseline results/index |
| Independent code review | PASS | Final staged review found no significant issues |
| Aggregate implementation QA | PASS | Exact commit QA passed with no findings |

## Artifact Evidence

The local missing-baseline probe produced:

- `captures/text-before-clear.png`
- `captures/text-after-clear.png`
- `captures/graphics-shapes.png`
- `captures/graphics-background.png`
- `captures/fileio-roundtrip.png`
- `results.txt`
- `artifact-index.md`
- Scene and Xvfb logs

Those probe artifacts were task-generated and cleaned after evidence review.
No local capture or diagnostic PNG was committed as a baseline.

## Not Run or Pending

- No live GitHub Actions run was started.
- No fresh CI-owned baseline PNG set was approved or committed.
- No push or pull request was created.
- Upstream disposition of native Python/Pillow tooling remains pending.
- The CI artifact and live runner geometry require a later human/CI gate.

## Limits

The local wx build and UnitTests prove the implementation on the current
host/worktree. They do not prove live GitHub runner package availability,
Ubuntu runner geometry, or CI artifact behavior. Those checks require the
approved live-CI stage and human baseline approval.

<!-- Co-authored by GitHub Copilot. Scope: PR 1 implementation test report. -->
