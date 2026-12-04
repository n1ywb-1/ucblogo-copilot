# Test Report: WASM Upstream Integration Phase 1 PR 1

**Status:** Local implementation validation and live fork-CI validation complete
**Tested:** 2026-12-04 (UTC)
**Submodule:** `/home/jeff/ucblogo-copilot/ucblogo-code`
**Branch:** `pr1-wx-smoke`
**Base:** `9759803a0c0af198a1937c04014b0ee2339ffab5`
**Implementation source commit:** `03e9260b032fa723f7866234a7b4aa9a5a3f405b`
**Approved-baseline commit:** `3d6ad69054561ef89f275b5936eeb33123356009`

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
| Live fork CI run | PASS | Run `47337958926`, job `145058080103`; build, 94/94 UnitTests, 19 smoke unit tests, and all five smoke stages passed |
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
No local workstation capture was committed as a baseline.

The passing live artifact `15843505006` from run `47337958926` contains:

- Five CI-owned baseline PNGs
- Five matching 1024x768 RGB captures
- `results.txt`
- `artifact-index.md`
- Application/Xvfb logs
- Generated scripts and acknowledgement states
- The 94-result wx UnitTest report

Baseline/capture SHA-256 pairs were identical:

- `text-before-clear.png`: `8e70779628258b4988888d351ef890f50de637ab508d48ed81efdc54fde880df`
- `text-after-clear.png`: `44bae855a5cd8cd763f4584e84f31e1b43dbfd07ae1a4341c745b2471718ef53`
- `graphics-shapes.png`: `99a5fad8eb73bcb30411530cee88d6ba776b871f1d66154ac8cfea2b20c42db0`
- `graphics-background.png`: `e75f305ea8e366e32080e684a6cc4450cc89afe33965b26a1f51ed8d74efc814`
- `fileio-roundtrip.png`: `2c97a3117569136d3a9ffd654b95c1e7a4fc0aa713a0539a769fea3b99ffef8f`

## Live Evidence and Pending Gate

- Draft fork PR: `https://github.com/n1ywb-1/ucblogo-code/pull/2`
- Live run: `https://github.com/n1ywb-1/ucblogo-code/actions/runs/47337958926`
- Live job: `145058080103`
- Live artifact: `15843505006`
- Runner: Ubuntu `26.04.1`, image `ubuntu-26.04` version `20261129.15.1`
- Package evidence: `python3-pil 12.1.1-2ubuntu1.6`, Xvfb
  `2:21.1.22-1ubuntu1.3`, xauth `1:1.1.2-1.1build1`,
  x11-apps `7.7+11build4`, x11-utils `7.7+7build1`
- No upstream PR was created.
- Upstream disposition of native Python/Pillow tooling remains pending.

## Limits

The local and fork-CI checks prove this implementation on Ubuntu 26.04.1 and
the approved CI-owned baselines. They do not prove upstream acceptance,
future runner-image drift, or upstream PR merge.

<!-- Co-authored by GitHub Copilot. Scope: PR 1 implementation test report. -->
