# Plan: Implement Backport Phase 1 — Tests, CI/CD, and Repository Hygiene

> **Status:** Historical implementation plan, revised 2026-12-03 to put wx/Pillow visual smoke first, makehelp TDD second, and the Python result-grader pilot third. Revised 2026-12-11 to add Phase 1 PR 1.5 for Python cache/temp `.gitignore` hygiene. As built, upstream [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290) merged the Phase 2 makehelp fix out of the planned order; Phase 2 is now complete with no additional frozen-snapshot bug-fix PR. This document authorizes no further implementation, branch creation, commits, rebases, pushes, pull requests, builds, package installation, or deployment.
>
> **PR stack workflow:** 2026-12-11. Every upstream PR starts in draft. The maintainer reviews the complete stack, performs the final review and approval on the PR at the bottom of the stack, marks that PR ready, and asks for upstream review. Upstream approves and merges the bottom PR, after which the remaining PRs are restacked/rebased and the cycle repeats. This document-only update does not change or mark any live PR.
>
> **Scope revision:** 2026-12-01, with Phase 0 findings incorporated 2026-12-03. Phase 1 contains tests and necessary toolchain/CI/CD infrastructure only. C and Web implementation backports are later phases. The `wasm` branch is frozen.

## Objective

Establish upstream test/CI/CD insurance after the PR dispositions and test-surface approvals are recorded, using only test files and the minimum build/toolchain plumbing needed to run and grade them.

Phase 1 is complete when approved test coverage and CI/CD gates pass on master or an explicitly named predecessor and no implementation behavior has been added. The `.gitignore`-only PR 1.5 is repository-hygiene infrastructure, not implementation behavior.

Native wx and Unix terminal tooling shall use Python 3 and system packages as proposed build/CI scripting. PR 1 introduces the wx smoke harness and `python3-pil`/Pillow, making that upstream PR the first forgiveness-first Python/Pillow acceptance pilot.

The original plan required no PR 2 or later implementation until upstream disposition of PR 1. That gate did not remain operative for the makehelp PR: owner direction and upstream review allowed [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290) to merge first. The remaining Phase 1 sequence is PR 1.5, PR 3, PR 3.5, and PR 4–9. PR 1.5 is repository-hygiene work and does not depend on the native Python/Pillow disposition; PR 3 and later native work remain subject to that disposition and exact predecessor identities.

Wasm-only tooling may continue to use JavaScript/Node; Python/Pillow policy applies only to native wx and Unix terminal builds.

If upstream rejects Python/Pillow for native tooling, rework PR 1 and later native scripts to the maintainer-approved alternative before continuing.

The upstream hardening work is intentionally separated from the makehelp bug-fix PR and from the historical PR #268/PR #283 work. The planned stack originally began with PR 1 wx smoke, then PR 2 makehelp, then PR 3. As built, PR 2 merged independently and Phase 2 is closed. PR 1.5 now precedes the remaining native implementation stack and is deliberately limited to Python `.gitignore` entries. Phase 1 PR 3.5 is complete in master: upstream [PR 293](https://github.com/jrincayc/ucblogo-code/pull/293) was closed after the `term.c` fix was cherry-picked/effectively merged, and [PR 301](https://github.com/jrincayc/ucblogo-code/pull/301) supplies the merge-commit record. The remaining native Phase 1 PRs are PR 3 and PR 4–9.

## Ordered Phase 1 PR stack

Phase 1 shall be submitted as a short sequence of master-based PRs. The sequence is strict: every PR starts from the immediately preceding merged master state and adds one reviewable test/CI/CD capability. PR numbers below are Phase 1 numbers, not upstream PR numbers.

| PR | Review question | Scope | Main inputs | Merge gate |
| --- | --- | --- | --- | --- |
| **1. Add wx smoke and CI-owned visual baselines** | Can the wx three-scene/five-stage smoke run reproducibly on CI with Pillow and approved CI-owned baselines, with generated images easy for humans to review? | Add the approved wx smoke harness, Xvfb and system `python3-pil`/Pillow dependency, five-stage visual-diff coverage for Text, Graphics, and File I/O, stable screenshot names, and GitHub Actions artifact upload. Defer HTML-string/literal-markup coverage until it is explicitly restored after the Phase 4 NODE/HTML and printing contracts. Copy approved snapshots only from a fresh CI run and preserve smoke diagnostics on failure. | `tests/native/wx_smoke.py`, `tests/native/wx-smoke-baseline/README.md`, five approved PNG baselines, `.github/workflows/ci.yaml`, Python 3 and `python3-pil`/Pillow | Three scenes and all five approved stages run successfully; every CI-owned baseline comparison passes; generated stage PNGs and mismatch diagnostics are uploaded under stable names; startup, acknowledgement, capture, script completion, and process exit remain distinguishable; existing wx unit tests remain green. |
| **1.5. Add Python cache/temp ignore policy** | Can the repository ignore standard Python bytecode and local cache/test environment output without hiding Logo source or build artifacts? | Change `.gitignore` only. Add `__pycache__/`, `*.py[codz]`, `*$py.class`, pytest/mypy/ruff/Pyre/pytype/hypothesis/coverage/cache entries, Jupyter and PEP 582 local directories, and standard local virtual-environment directories. Do not copy the framework, distribution/build, IDE, secret, or host-policy sections of a generic Python template into the upstream repository unless that exact pattern is separately approved. | `.gitignore` | No `.pyc`, `__pycache__`, or standard local Python cache/coverage/environment paths appear as untracked files after representative Python commands; `git check-ignore --no-index` confirms the intended paths; source, tracked files, and UCBLogo build outputs remain visible and are not hidden by the new patterns. |
| **2. Makehelp ASAN red/green fix — complete** | Can an overlong help title be proven to overflow the fixed `makehelp.c` arrays and fixed by changing only those bounds? | Completed as upstream [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290); the merged source scope is authoritative. | `makehelp.c`, retained red/green evidence and generated help-index checks | Setup-valid ASAN red and narrow green validation were recorded; the upstream merge is complete, and Phase 2 has no additional frozen-snapshot PR. |
| **3. Python native-result grader pilot** | Can native wx/Unix CI replace JavaScript/Node result grading with a Python 3 standard-library tool without weakening individual-result grading? | Replace weak native result grading with a focused Python implementation and unit tests. Add only the native Python setup needed to run it in existing native jobs. | `scripts/grade-logo-test-results.py`, `scripts/test-grade-logo-test-results.py`, `.github/workflows/ci.yaml`, Python 3 standard library only | Grader positive/negative tests pass; wx and terminal native builds remain green; every individual native unit result is `Ok`; missing, empty, malformed, unknown, failed, error, and timed-out reports fail CI; upstream disposition accepts or rejects the Python native-toolchain pilot. |
| **3.5. POSIX termios portability fix — complete** | Can the native no-wx terminal backend compile with POSIX termios while retaining a legacy fallback? | Completed in master. [PR 293](https://github.com/jrincayc/ucblogo-code/pull/293) was closed after the `term.c` fix was cherry-picked/effectively merged, and [PR 301](https://github.com/jrincayc/ucblogo-code/pull/301) supplies merge commit [`46691a10f38a7598a6df77ed00c0b1a89c6eea76`](https://github.com/jrincayc/ucblogo-code/commit/46691a10f38a7598a6df77ed00c0b1a89c6eea76). | `term.c` only | Live `master` builds with the POSIX branches; no second implementation PR remains. |
| **4. Add terminal objects CI** | Can a native terminal objects build run and individually grade the complete Logo suite with Python? | Add a native terminal objects build and unit-test job. Verify target macros, run `make regenerate-help-index`, run `tests/UnitTests.lg`, grade with Python, check literal `<&>` output, and retain the report. | `.github/workflows/ci.yaml`, Python grader, minimum terminal build plumbing | Fresh terminal objects build is green; individual unit report is green; literal terminal output is `<&>`; wx CI remains green. |
| **5. Add setup-valid terminal no-objects CI** | Can terminal no-objects builds load only applicable suites and distinguish setup validity from test failure? | Make suite loading conditional on `kindof` and add a native terminal no-objects job. Grade with Python. | `tests/UnitTests.lg`, `.github/workflows/ci.yaml`, Python grader | OOP tests are visibly skipped; no `unknown kindof` setup failure occurs; every loaded test is `Ok`; earlier native jobs remain green. |
| **6. Add native PTY smoke CI** | Can a Python PTY harness prove charmode, termios, prompt, Ctrl-C, and redirected-stdio behavior independently of aggregate process success? | Use Python for the approved Unix PTY smoke coverage and preserve individual reports. | `tests/native/pty_terminal.py`, `.github/workflows/ci.yaml` | Exact Gate C scope passes, including setup-valid PTY checks; harness/report setup failures cannot be graded as passes. |
| **7. Add ASAN terminal CI** | Can native terminal objects/no-objects ASAN jobs catch sanitizer/crash failures and grade unit results individually? | Add ASAN terminal objects and no-objects builds and grade individual reports with Python. | `.github/workflows/ci.yaml`, ASAN flags/commands, Python grader | ASAN status/target selection are asserted and sanitizer/crash failures are retained as CI failures. |
| **8. Add ASAN wx CI** | Can wx ASAN unit/smoke jobs fail on sanitizer/crash evidence while preserving normal wx CI? | Add the ASAN wx objects build/smoke job and use Python for result and smoke reporting. | `.github/workflows/ci.yaml`, ASAN flags/commands, Xvfb, Python grader | ASAN wx unit/smoke results are individually green and normal native CI remains green. |
| **9. Add the approved expanded native suite tranche** | Which setup-valid native cases can be added as one green, reviewable suite tranche without changing implementation behavior? | Add setup-valid native unit cases already green on master. A first candidate tranche is the native file/literal-I/O cases: `LiteralPrintReadWord`, `LiteralPrintReadList`, `LiteralMultilineReadChars`, `LiteralPrintToBuffer`, `LiteralMultilineToBuffer`, `LiteralConstructors`, `LiteralSaveLoad`, and `LiteralMultilineProcSaveLoad`. Keep HTML-string, Web-only, `LiteralDribble` XFAIL, and any behavior-dependent cases outside this PR unless a separate phase explicitly approves them. | `tests/UnitTests-Files.lg`, suite loader/distribution entries only if needed, CI result paths | Every candidate case is setup-valid and individually green on the approved native terminal and wx targets; a case that fails due a real implementation defect is removed or blocked and moved to a Phase 2 fix PR rather than hidden or bundled here; the complete Phase 1 CI matrix remains green. |

The list is exhaustive for the initial implementation boundary, but PR 9 may be split only after setup evidence identifies independent reviewable suites. PR 2 was a cross-phase bug fix, not a Phase 1 test PR; it is complete and is not an additional open Phase 1 task.

### Per-PR merge invariant

PR 2 has a separate bug-fix invariant:

- Add the overlong-help-name TDD case first and run it against the original `makehelp.c`.
- The original implementation shall fail with a setup-valid ASAN global-buffer-overflow.
- The fix shall replace only the fixed help-index/name buffers with a reasonably large bound, preferably `BUFSIZE=1024`, and shall not alter help parsing or generated text semantics.
- Run the identical fixture after the fix and require an exit of 0, no ASAN report, and exact `HELPCONTENTS`/`ALL_NAMES` output behavior.
- Run clean native terminal and wx builds after the fix; do not combine the fix with suite, CI, ASAN/GC, or general cleanup work.

Every Phase 1 PR SHALL satisfy all of the following before merge:

- It starts from a recorded upstream master SHA or an explicitly named predecessor that is itself merged or approved in the stack.
- It contains test, runner, build/toolchain, CI/CD, or `.gitignore`-only repository-hygiene scope.
- PR 1.5 changes only `.gitignore`; it adds no source, build rule, Python script, framework exclusion, distribution pattern, or host-policy cleanup.
- It adds one reviewable capability and has no unrelated implementation or cleanup hunk.
- It builds a working native program in every target claimed by the PR and verifies the selected macros/sources.
- Native wx and Unix terminal jobs shall use Python 3 and approved system packages for build/CI scripting.
- PR 1 is the upstream acceptance pilot for native Python/Pillow tooling; it shall include Xvfb, Pillow from `python3-pil`, stable screenshot names, and reviewable artifact uploads.
- The original Phase 1 stop rule applied to PR 2 and later, but PR 2 makehelp merged first as an owner-directed exception; Phase 2 is complete.
- PR 3 and the remaining native Phase 1 PRs remain subject to the upstream Python/Pillow disposition and to the bottom-up draft-stack landing workflow.
- PR 3 replaces weak native result grading with a Python standard-library grader after the Python policy is accepted.
- No later PR adds pip-installed Pillow or other third-party Python packages.
- If upstream rejects Python, native tooling shall be reworked to the maintainer-approved alternative before another native PR is submitted.
- Standalone Node/JavaScript grading may remain in Wasm tooling, but shall not be used as a native wx/terminal dependency.
- Its new and existing required jobs complete with green CI on a fresh merge candidate.
- It grades individual passed, failed, error, skipped, missing, empty, malformed, timed-out, and setup-failed conditions explicitly.
- It retains logs and reports on failure and does not declare success from process exit or aggregate text alone.
- It includes exact base SHA, commands, toolchain, configuration, individual counts, known upstream exceptions, and limitations.
- It preserves the frozen `wasm` snapshot as an immutable source inventory.

## Phase 1 includes

- wx smoke, stable screenshot capture, Pillow visual diffs, and GitHub Actions image artifacts.
- PR 1.5 `.gitignore` entries for Python bytecode, local caches, test/coverage output, Jupyter/PEP 582 state, and standard local virtual environments.
- Native CI result grading implemented in Python 3 with no third-party packages and no Node runtime in PR 3.
- The PR 1 native Python/Pillow acceptance pilot explicitly documenting native wx/terminal Python policy.
- Setup-valid Logo unit-suite invocation for objects and no-objects configurations.
- Individual unit-report grading for passed, failed, skipped, missing, empty, timed-out, and unexplained conditions.
- Expanded Logo unit coverage for wx and Unix console.
- Memory/GC/ASAN and allocation-heavy regressions where useful and approved.
- Approved Unix PTY coverage.
- Approved wx smoke coverage and deterministic CI-owned baselines.
- Minimum build/toolchain changes required to compile or execute test targets.
- CI/CD individual-result grading, artifact retention, and skipped/missing report handling.
- Test comments and directly necessary test documentation.

## Phase 1 excludes

- Node.js, npm, and JavaScript/Node result graders in wx or Unix terminal build jobs.
- PR 2 and later native PR implementation until upstream approves continuation with Python/Pillow.
- Generic Python framework, distribution/build, IDE, secret, or host-policy ignores in PR 1.5; those require separate approved scope.
- Pip-installed Python packages; PR 1 uses OS `python3-pil` and PR 3 uses only the Python standard library.
- C feature fixes or general UCBLogo implementation changes.
- Shared evaluator, GC, parser, I/O, terminal, or graphics backports.
- Web runtime, UI, filesystem, PWA, packaging, deployment, or generated-artifact changes.
- Optional build modernization that is not needed to run or grade tests.
- Branch, rebase, or development work on the frozen `wasm` snapshot.

## Preconditions

1. Phase 0 audit is complete.
2. PR #283 disposition is accepted: it was incorporated into an earlier upstream ASAN PR, has upstream approval, and is expected to merge. Do not reopen or submit it as a separate implementation package.
3. PR #268 disposition is accepted: it was rejected by upstream. It is excluded, and the incremental backport plan is the replacement approach.
4. PR 1 wx smoke/Pillow is the first Phase 1 native PR and the Python/Pillow acceptance pilot.
5. PR 1.5 is the next planned `.gitignore`-only repository-hygiene PR after PR 1. It requires no Python/Pillow runtime-policy acceptance and may proceed independently of native-tooling disposition.
6. PR 2 makehelp was a cross-phase bug fix, not Phase 1 test infrastructure. It merged first as an owner-directed exception, and Phase 2 is complete.
7. PR 3 Python native-result grading remains a Phase 1 item using the accepted native Python policy and no third-party package; its disposition does not reopen Phase 2.
8. Exact test surfaces, new paths, baselines, ASAN scope, and CI scope are approved.
9. Current upstream master is verified in `/home/jeff/ucblogo-copilot/ucblogo-code` from `upstream/master`; no separate `/home/jeff/ucblogo-code` source checkout is used.
10. Planning stays in `/home/jeff/ucblogo-copilot`; no branch or commit is created there as test infrastructure.
11. Test commands and result formats are reproducible in fresh isolated upstream worktrees.
12. The integration branch or isolated predecessor is identified for staging approved snapshot-derived work. The frozen `wasm` branch remains immutable and receives no implementation commit.

### Phase 0 evidence carried forward

The audit record remains the baseline for Phase 1 planning:

| Evidence | Phase 1 consequence |
| --- | --- |
| Master `9759803a0c0af198a1937c04014b0ee2339ffab5` and frozen snapshot `7bb80bbda33063ef69383e5d5e4bff5957c72b7f`, with merge base `f0ca245e5215f39de7e24252fd2b1946c321c772` | Refresh and state exact refs for every PR; do not invent a continuing `wasm` interval. |
| Master objects units: terminal 94/94, wx 94/94 | Preserve these passing object-build baselines and make result parsing verify their individual cases. |
| Master no-objects units: terminal suite loaded OOP tests and reported unknown `kindof`; wx run timed out without a usable report | A setup-valid suite invocation is required before this build is used as a baseline or ASAN target. |
| Frozen snapshot units: terminal/wx default 76/76 and objects 105/105 | Snapshot tests inform but do not replace fresh master-based setup evidence or define upstream behavior. |
| Frozen snapshot PTY: 13/13 | PTY remains a separate approval gate; the Phase 0 run is not blanket approval. |
| Frozen snapshot wx smoke: four scene groups and six screenshots ran; local mismatch ratios were `2.494%`-`10.225%` | CI-owned baselines only; do not accept or refresh baselines from local geometry. |
| Master standalone ASAN: makehelp global-buffer-overflow; snapshot standalone ASAN: passed | Makehelp is setup-valid red/green evidence for Phase 2, not an implementation hunk in Phase 1. |

The master no-objects mismatch is `P0-OOP-1`: a test-infrastructure setup defect, not evidence that the OOP tests themselves pass or fail correctly in that configuration. The suite-setup and runner work shall reproduce the objects/no-objects matrix explicitly and shall not hide a C implementation change inside the test PR.

## Execution sequence

### 1. Create master-based test PRs

- Start from current master or an explicitly named predecessor PR.
- Prefer existing suite files and CI jobs.
- Add only tests and minimum build/CI plumbing necessary to run them.
- Keep each PR focused on one reviewable test objective.
- The original execution rule was PR 1 first, then PR 2. As built, PR 2 merged first as an owner-directed exception and Phase 2 is now complete.
- Plan PR 1.5 immediately after PR 1 in implementation order. Keep it `.gitignore`-only and do not tie it to native Python/Pillow package acceptance.
- Do not reopen PR 2 or invent another Phase 2 task from the frozen snapshot.
- Continue remaining Phase 1 work with PR 3 as the Python native-result grader pilot.
- Continue PR 4–9 as the native test/CI stack.
- Keep new and restacked PRs in draft until the maintainer completes the full-stack and bottom-PR final review.
- After upstream merges the bottom PR, restack the remaining PRs onto updated master and review the stack again before marking the new bottom PR ready.
- If suite setup is discovered to block valid grading, submit setup and runner repair as the first test-infrastructure PR rather than folding it into ASAN or implementation work.

### 2. Add and document tests

- Explain invariant, setup, controls, expected result, setup failure versus behavioral failure, rerun command, and platform scope.
- Comment C fixtures and Logo test cases so a maintainer can understand them fresh.
- Preserve DOS/Unix line endings and avoid whitespace normalization unless the test file itself requires a format conversion that is explicitly reviewed.
- Reproduce objects and no-objects invocations separately and record every individual passed, failed, skipped, missing, timed-out, or setup-mismatch result.
- Do not use snapshot unit success as a substitute for setup-valid master evidence.

### 3. Add minimum CI/CD support

- Grade individual reports rather than process exit or aggregate completion text alone.
- Reject missing, empty, timed-out, failed, or unexplained report conditions.
- Retain logs and approved baselines on failure.
- Show skipped/unavailable coverage explicitly.
- Keep Web jobs outside this phase unless test coverage or build prerequisites require a separately approved gate.

### 4. Approval gates

#### Gate A — Test-package boundary

Approve the exact Phase 1 PR boundary and confirm that makehelp, the accepted ASAN/GC work, and all rejected-PR/268 Web implementation remain outside this package. PR #283 is not a prerequisite for a separate approval decision; the test package remains independent of that implementation merge.

PR 1 is the forgiveness-first native Python/Pillow pilot. It shall add wx smoke, Pillow visual diffs, CI-owned baselines, and reviewable screenshot artifacts. It does not ask for permission before implementation; acceptance or rejection is decided from PR 1's upstream disposition.

After PR 1 closes, remaining native PR implementation requires upstream disposition of Python/Pillow tooling. PR 2 is already complete as merged upstream PR 290; it is not a pending gate item. If Python or Pillow is rejected, rework remaining native tooling to the approved alternative before resuming.

When PR 1 is the bottom PR, the maintainer shall perform the final review and approval, mark [upstream PR 289](https://github.com/jrincayc/ucblogo-code/pull/289) ready if not already ready, and ask for upstream review. PR 289 is currently recorded that way. Higher PRs, including PR 3 and PR 4–9, remain drafts or otherwise unpromoted while waiting on this bottom-PR disposition.

#### Gate B — Unit-suite setup

Approve the exact `tests/UnitTests.lg`/`tests/UnitTests-*.lg` invocation paths and result parsing for objects and no-objects builds, plus the conditions that distinguish setup failure from behavioral failure.

#### Gate C — Unix PTY

Approve exact Unix PTY scope and environment assumptions. This gate opens as PR 6 after upstream approval to continue with Python. PR 6 shall use Python for the smoke harness.

#### Gate D — wx smoke

Approve exact wx smoke scope and every PNG baseline as PR 1. The PR shall use Python 3 with the OS `python3-pil` package and shall upload generated stage screenshots and mismatch diagnostics as reviewable CI artifacts.

#### Gate E — CI/CD build plumbing

Approve the minimum workflow/build changes needed to compile and execute tests. Separate optional modernization from required support.

#### Gate F — ASAN scope

Approve normal and ASAN CI scope, the target matrix, and Python report/grading requirements. These gates open only after upstream approval to continue with Python. A test that exposes a defect must stop at the test and evidence rather than entering C behavior in the same PR.

## Defect boundary

A test may reveal a defect, but a defect fix is not permitted inside a Phase 1 test PR. Document the defect and open a separate Phase 2 implementation PR with setup-valid red evidence, a focused regression, legacy-native green evidence, and validation scope.

General improvements discovered while tests are added are not defect fixes and belong in Phase 3 unless they are a minimum necessary test prerequisite.

PR 2 carried the makehelp buffer overflow fix and is complete. Phase 0 established the setup-valid ASAN red evidence; upstream PR 290 merged the narrow correction. Phase 2 now has no additional frozen-snapshot bug-fix item. Any future Phase 2 work requires a separately evidenced native defect and an explicit plan reopen.

P0-OOP-1 is distinct from an implementation defect: it is a suite/setup mismatch that Phase 1 may repair as test infrastructure. The repair shall establish setup validity and explicit objects/no-objects result behavior, with no C behavior change.

## PR requirements

Every Phase 1 PR must:

- target master or a named predecessor;
- contain test/CI/test-toolchain scope only;
- include exact base SHA, frozen-snapshot source when used, commands, toolchain, and configuration;
- run on fresh clean source/build state;
- report individual results and known upstream exceptions;
- include commented fixtures/tests;
- contain no C behavior, runtime, UI, PWA, deployment, or generated-artifact implementation.
- explain any snapshot-derived test hunk and why it is needed on master rather than merely copying a snapshot change.

## Scope-integrity QA

Before submission:

1. Compare PR text with the complete raw diff.
2. Map every hunk to test coverage or required test plumbing.
3. Warn if the PR appears to contain multiple substantive semantic sets.
4. Remove or explicitly approve unrelated build modernization or general bug fixes.
5. Do not mark the PR ready until the maintainer has reviewed the full stack, completed the bottom-PR final review, and determined that the PR is actually the next bottom PR.
6. Compare the PR with the Phase 0 raw hunk/semantic-set ledger and warn on any hunk outside test or minimum test-build scope.
7. Keep the accepted ASAN/GC implementation from PR #283 and the rejected PR #268 Web implementation separate even where the test PR requires compatible build plumbing.

Semantic sets are subjective. Technically necessary test/build plumbing may remain together, but unrelated implementation behavior must move to a later phase.

## Reconciliation and completion

Maintain the immutable Phase 0 ledger, the accepted/rejected PR dispositions, PR-stack tracker, base/predecessor list, and validation evidence.

Before Phase 1 closes:

- refresh upstream refs and PR states;
- record PR #283 as incorporated and approved for merge and PR #268 as rejected;
- record upstream disposition of PR 1's Python/Pillow native-toolchain pilot;
- record PR 1.5 as `.gitignore`-only and verify that no source/build/framework/host-policy hunk is present;
- record the owner-directed PR 2 merge exception and do not infer Python continuation approval from it;
- record PR 2 makehelp as complete and retain the merged narrow source scope as authoritative;
- confirm test/CI disposition;
- keep every PR in draft until its stack position is the bottom position and the maintainer completes final approval;
- restack the remaining PRs after each bottom-PR upstream merge and repeat stack review;
- confirm every PR is merged or explicitly deferred;
- verify no implementation behavior or unrelated modernization is hidden in a test PR.
- verify that all baseline exceptions, skips, missing reports, and environment differences are still reproducible or explicitly closed.

`wasm` is not reconciled as an ongoing branch. It remains a frozen source snapshot and is accounted for by the static convergence ledger.

## Stop conditions

Stop and report an andon for:

- a requirement that changes implementation behavior rather than test infrastructure;
- ambiguous upstream refs/SHA state;
- stale or unverifiable test artifacts;
- an approval-gated new path or baseline without approval;
- a test setup that cannot distinguish setup failure from behavior failure;
- an unexplained unrelated hunk.
- additional native Phase 1 implementation without upstream disposition of Python/Pillow;
- any PR 1.5 hunk outside `.gitignore`, or a cache/build/environment pattern that hides tracked source or UCBLogo build output;
- promotion of a higher PR before the bottom PR receives upstream approval and merge;
- restacking or marking a PR ready without maintainer stack review and bottom-PR final approval;
- makehelp fixture or fix scope that includes parser, suite, ASAN/GC, CI, or general cleanup changes;
- replacement of the Python pilot with a Node/npm native dependency;
- an implementation hunk in the makehelp, ASAN/GC, Web, or other later-phase semantic set;
- local wx geometry being treated as a replacement for CI-owned baselines;
- refresh of master or `wasm` refs that loses the immutable snapshot identity.

## Relevant files

- `docs/plans/wasm-upstream-integration.md` — source of truth;
- `docs/plans/wasm-upstream-phase-0.md` — frozen-snapshot audit procedure;
- `docs/plans/wasm-upstream-phase-0-report.md` — locked refs and baseline evidence;
- `docs/plans/wasm-upstream-integration-summary.md` — maintainer-facing summary;
- `.github/workflows/ci.yaml` — CI/CD result grading;
- `tests/UnitTests.lg`, `tests/UnitTests-*.lg` — Logo test suites;
- `tests/native/pty_terminal.py`, `tests/native/wx_smoke.py`, approved wx baselines — approval-gated smoke coverage;
- `Makefile.am`, `configure.ac` — only minimum test/build plumbing unless separately authorized.
- `.gitignore` — PR 1.5 repository-hygiene scope only.

<!-- Co-authored by GitHub Copilot. Scope: WASM upstream Phase 1 plan as-built reconciliation with completed Phase 2. Model: MAI Code 2; reasoning-effort setting unavailable. Elapsed: approximately 8 minutes from 2026-12-10T02:49:34Z. Energy (kWh) and CO2: unavailable. -->
