# Plan: Implement Backport Phase 1 — Tests and CI/CD

> **Status:** Proposed implementation plan, revised 2026-12-03 to use Python as the native-build tooling pilot in PR 1. It authorizes no implementation, branch creation, commits, rebases, pushes, pull requests, builds, package installation, or deployment. PR 1 begins only after upstream approval of implementation work, but Python approval is intentionally deferred to PR 1's upstream disposition.
>
> **Scope revision:** 2026-12-01, with Phase 0 findings incorporated 2026-12-03. Phase 1 contains tests and necessary toolchain/CI/CD infrastructure only. C and Web implementation backports are later phases. The `wasm` branch is frozen.

## Objective

Establish upstream test/CI/CD insurance after the PR dispositions and test-surface approvals are recorded, using only test files and the minimum build/toolchain plumbing needed to run and grade them.

Phase 1 is complete when approved test coverage and CI/CD gates pass on master or an explicitly named predecessor and no implementation behavior has been added.

Native wx and Unix terminal builds shall use Python as the proposed build and CI scripting language. PR 1 is the Python acceptance pilot: replace the JavaScript Logo-result grader with a Python grader and use it in native CI. This deliberately uses a forgiveness-first approach; upstream approval or rejection of Python is obtained from PR 1's review and merge disposition rather than as a prerequisite to opening PR 1.

No PR 2 or later shall be implemented or submitted until upstream approval to continue using Python for native build tooling is recorded. Before approval, the implementation stack stops after PR 1.

Wasm-only tooling may continue to use JavaScript/Node; Python policy applies only to native wx and Unix terminal builds.

If upstream rejects Python for native tooling, rework native result grading and later native smoke/build scripts to the maintainer-approved alternative and do not add further native implementation until the alternative is approved.

The upstream hardening work is intentionally separated from the makehelp bug-fix PR and from the historical PR #268/PR #283 work. The overall ordered stack begins with PR 1, the Python native-grader pilot, then PR 2, the makehelp TDD fix. PR 2 is a Phase 2 bug fix that occurs after the PR 1 Python disposition. PR 3 is wx smoke and CI-owned visual baselines because wx has higher upstream/native coverage priority than the terminal jobs. The remaining native PRs follow as PRs 4–9.

## Ordered Phase 1 PR stack

Phase 1 shall be submitted as a short sequence of master-based PRs. The sequence is strict: every PR starts from the immediately preceding merged master state and adds one reviewable test/CI/CD capability. PR numbers below are Phase 1 numbers, not upstream PR numbers.

| PR | Review question | Scope | Main inputs | Merge gate |
| --- | --- | --- | --- | --- |
| **1. Python native-result grader pilot** | Can native wx/Unix CI replace JavaScript/Node result grading with a Python 3 standard-library tool without weakening individual-result grading? | Replace the JavaScript Logo-result grader with a focused Python implementation and unit tests. Add only the native Python setup needed to run it in the existing wx objects CI job and native terminal CI jobs. | `scripts/grade-logo-test-results.py`, `scripts/test-grade-logo-test-results.py`, `.github/workflows/ci.yaml`, Python 3 standard library only | PR 1 grader positive/negative tests pass; wx and terminal native builds remain green; every individual native unit result is `Ok`; missing, empty, malformed, unknown, failed, error, and timed-out reports fail CI; upstream disposition accepts or rejects the Python native-toolchain pilot. |
| **2. Makehelp ASAN red/green fix** | Can an overlong help title be proven to overflow the fixed `makehelp.c` arrays and fixed by extending only those bounds? | Phase 2 bug fix after PR 1. Add a TDD fixture that forces an overlong help title through `makehelp.c` and demonstrates `tocname`/`tocname2` overflow under ASAN, then extend only the fixed help-index buffers to a reasonably large bound and rerun the identical fixture. | `makehelp.c`, narrow ASAN test target/fixture, generated help-index output checks | Before the fix, the fixture fails setup-valid with a global-buffer-overflow. After the fix, it exits 0 with no sanitizer report and still regenerates `HELPCONTENTS`/`ALL_NAMES` correctly; no parser, suite, CI, ASAN/GC, or general cleanup hunk is included. |
| **3. Add wx smoke and CI-owned visual baselines** | Can the wx four-scene/six-stage smoke run reproducibly on CI with Pillow and approved CI-owned baselines? | Build on the PR 1 Python native-toolchain policy. Add the approved wx smoke harness, Xvfb and the system `python3-pil`/Pillow dependency, and six-stage visual-diff coverage to the existing wx objects CI job. Copy approved snapshots only from a fresh CI run and preserve smoke diagnostics on failure. | `tests/native/wx_smoke.py`, `tests/native/wx-smoke-baseline/README.md`, six approved PNG baselines, `.github/workflows/ci.yaml`, Python 3 and `python3-pil`/Pillow | Four scenes and all six approved stages run successfully; every CI-owned baseline comparison passes; startup, acknowledgement, capture, script completion, and process exit remain distinguishable; existing wx unit tests remain green. |
| **4. Add terminal objects CI** | Can a native terminal objects build run and individually grade the complete Logo suite with Python? | Add a native terminal objects build and unit-test job. Verify target macros, run `make regenerate-help-index`, run `tests/UnitTests.lg`, grade with Python, check literal `<&>` output, and retain the report. | `.github/workflows/ci.yaml`, Python grader, minimum terminal build plumbing | Fresh terminal objects build is green; individual unit report is green; literal terminal output is `<&>`; wx CI remains green. |
| **5. Add setup-valid terminal no-objects CI** | Can terminal no-objects builds load only applicable suites and distinguish setup validity from test failure? | Make suite loading conditional on `kindof` and add a native terminal no-objects job. Grade with Python. | `tests/UnitTests.lg`, `.github/workflows/ci.yaml`, Python grader | OOP tests are visibly skipped; no `unknown kindof` setup failure occurs; every loaded test is `Ok`; earlier native jobs remain green. |
| **6. Add native PTY smoke CI** | Can a Python PTY harness prove charmode, termios, prompt, Ctrl-C, and redirected-stdio behavior independently of aggregate process success? | Use Python for the approved Unix PTY smoke coverage and preserve individual reports. | `tests/native/pty_terminal.py`, `.github/workflows/ci.yaml` | Exact Gate C scope passes, including setup-valid PTY checks; harness/report setup failures cannot be graded as passes. |
| **7. Add ASAN terminal CI** | Can native terminal objects/no-objects ASAN jobs catch sanitizer/crash failures and grade unit results individually? | Add ASAN terminal objects and no-objects builds and grade individual reports with Python. | `.github/workflows/ci.yaml`, ASAN flags/commands, Python grader | ASAN status/target selection are asserted and sanitizer/crash failures are retained as CI failures. |
| **8. Add ASAN wx CI** | Can wx ASAN unit/smoke jobs fail on sanitizer/crash evidence while preserving normal wx CI? | Add the ASAN wx objects build/smoke job and use Python for result and smoke reporting. | `.github/workflows/ci.yaml`, ASAN flags/commands, Xvfb, Python grader | ASAN wx unit/smoke results are individually green and normal native CI remains green. |
| **9. Add the approved expanded native suite tranche** | Which setup-valid native cases can be added as one green, reviewable suite tranche without changing implementation behavior? | Add setup-valid native unit cases already green on master. A first candidate tranche is the native file/literal-I/O cases: `LiteralPrintReadWord`, `LiteralPrintReadList`, `LiteralMultilineReadChars`, `LiteralPrintToBuffer`, `LiteralMultilineToBuffer`, `LiteralConstructors`, `LiteralSaveLoad`, and `LiteralMultilineProcSaveLoad`. Keep HTML-string, Web-only, `LiteralDribble` XFAIL, and any behavior-dependent cases outside this PR unless a separate phase explicitly approves them. | `tests/UnitTests-Files.lg`, suite loader/distribution entries only if needed, CI result paths | Every candidate case is setup-valid and individually green on the approved native terminal and wx targets; a case that fails due a real implementation defect is removed or blocked and moved to a Phase 2 fix PR rather than hidden or bundled here; the complete Phase 1 CI matrix remains green. |

The list is exhaustive for the initial implementation boundary, but PR 9 may be split only after setup evidence identifies independent reviewable suites. PR 2 is a cross-phase bug fix and not a Phase 1 test PR. It shall use TDD and contain no suite, CI, ASAN/GC, or general cleanup work outside the narrow makehelp fix.

### Per-PR merge invariant

PR 2 has a separate bug-fix invariant:

- Add the overlong-help-name TDD case first and run it against the original `makehelp.c`.
- The original implementation shall fail with a setup-valid ASAN global-buffer-overflow.
- The fix shall replace only the fixed help-index/name buffers with a reasonably large bound, preferably `BUFSIZE=1024`, and shall not alter help parsing or generated text semantics.
- Run the identical fixture after the fix and require an exit of 0, no ASAN report, and exact `HELPCONTENTS`/`ALL_NAMES` output behavior.
- Run clean native terminal and wx builds after the fix; do not combine the fix with suite, CI, ASAN/GC, or general cleanup work.

Every Phase 1 PR SHALL satisfy all of the following before merge:

- It starts from a recorded upstream master SHA or an explicitly named predecessor that is itself merged or approved in the stack.
- It contains test, runner, build/toolchain, or CI/CD scope only.
- It adds one reviewable capability and has no unrelated implementation or cleanup hunk.
- It builds a working native program in every target claimed by the PR and verifies the selected macros/sources.
- Native wx and Unix terminal jobs shall use Python 3 and the Python standard library for build/CI scripting introduced after approval.
- PR 1 is the upstream acceptance pilot and shall replace JavaScript/Node result grading in native CI with Python without introducing Node/npm dependencies.
- PR 2 and later are not implemented or submitted until upstream records approval to continue with Python. PR 1 itself must identify exactly what Python policy it is seeking acceptance for.
- PR 3 adds Pillow only through the approved operating-system `python3-pil` package for wx pixel comparison; PR 1 itself shall remain standard-library-only.
- If upstream rejects Python, native tooling shall be reworked to the maintainer-approved alternative before another native PR is submitted.
- Standalone Node/JavaScript grading may remain in Wasm tooling, but shall not be used as a native wx/terminal dependency.
- Its new and existing required jobs complete with green CI on a fresh merge candidate.
- It grades individual passed, failed, error, skipped, missing, empty, malformed, timed-out, and setup-failed conditions explicitly.
- It retains logs and reports on failure and does not declare success from process exit or aggregate text alone.
- It includes exact base SHA, commands, toolchain, configuration, individual counts, known upstream exceptions, and limitations.
- It preserves the frozen `wasm` snapshot as an immutable source inventory.

## Phase 1 includes

- Native CI result grading implemented in Python 3 with no third-party packages and no Node runtime.
- The PR 1 Python acceptance pilot explicitly documenting native wx/terminal Python policy.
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
- PR 2 and later native PR implementation until upstream approves continuation with Python.
- Python package installation or third-party Python dependencies in PR 1.
- C feature fixes or general UCBLogo implementation changes.
- Shared evaluator, GC, parser, I/O, terminal, or graphics backports.
- Web runtime, UI, filesystem, PWA, packaging, deployment, or generated-artifact changes.
- Optional build modernization that is not needed to run or grade tests.
- Branch, rebase, or development work on the frozen `wasm` snapshot.

## Preconditions

1. Phase 0 audit is complete.
2. PR #283 disposition is accepted: it was incorporated into an earlier upstream ASAN PR, has upstream approval, and is expected to merge. Do not reopen or submit it as a separate implementation package.
3. PR #268 disposition is accepted: it was rejected by upstream. It is excluded, and the incremental backport plan is the replacement approach.
4. PR 2 makehelp TDD is the first cross-phase bug-fix PR. It is not Phase 1 test infrastructure and requires setup-valid red and identical-fixture green evidence.
5. The makehelp fix is attempted only after PR 1's Python-native disposition; its narrow scope is not a reason to resume PR 3 or later before Python approval is recorded.
6. Exact test surfaces, new paths, baselines, ASAN scope, and CI scope are approved.
7. Current upstream master is verified in `/home/jeff/ucblogo-copilot/ucblogo-code` from `upstream/master`; no separate `/home/jeff/ucblogo-code` source checkout is used.
8. Planning stays in `/home/jeff/ucblogo-copilot`; no branch or commit is created there as test infrastructure.
9. Test commands and result formats are reproducible in fresh isolated upstream worktrees.
10. The integration branch or isolated predecessor is identified for staging approved snapshot-derived work. The frozen `wasm` branch remains immutable and receives no implementation commit.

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
- Implement PR 1 first and stop. Submit it as the Python native-tooling pilot. Record upstream acceptance or rejection before starting PR 2.
- After Python approval, implement PR 2 as a separate makehelp TDD PR, starting red against the original source and finishing with the narrow 1024-buffer fix.
- After PR 2 is merged or dispositioned, continue PR 3–9 as the native test/CI stack.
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

PR 1 is the forgiveness-first Python pilot. It shall propose Python 3 plus the Python standard library for native wx and Unix terminal build tooling and replace JavaScript/Node native grading. It does not ask for permission before implementation; acceptance or rejection is decided from PR 1's upstream disposition.

After PR 1 closes, no PR 2 or later PR may be implemented or submitted until the upstream explicitly approves continuation with Python. PR 2 is the makehelp TDD fix and follows immediately after Python approval. PR 3 then demonstrates the same Python toolchain in the wx smoke harness, using the system `python3-pil`/Pillow package for pixel and baseline comparison. If Python or the Pillow package is rejected, rework native tooling to the approved alternative before resuming.

#### Gate B — Unit-suite setup

Approve the exact `tests/UnitTests.lg`/`tests/UnitTests-*.lg` invocation paths and result parsing for objects and no-objects builds, plus the conditions that distinguish setup failure from behavioral failure.

#### Gate C — Unix PTY

Approve exact Unix PTY scope and environment assumptions. This gate opens only after upstream approval to continue with Python. PR 4 shall use Python for the smoke harness if approved.

#### Gate D — wx smoke

Approve exact wx smoke scope and every PNG baseline. This gate opens only after upstream approval to continue with Python. PR 5 shall use Python for the smoke harness and shall use CI captures rather than workstation baselines.

#### Gate E — CI/CD build plumbing

Approve the minimum workflow/build changes needed to compile and execute tests. Separate optional modernization from required support.

#### Gate F — ASAN scope

Approve normal and ASAN CI scope, the target matrix, and Python report/grading requirements. These gates open only after upstream approval to continue with Python. A test that exposes a defect must stop at the test and evidence rather than entering C behavior in the same PR.

## Defect boundary

A test may reveal a defect, but a defect fix is not permitted inside a Phase 1 test PR. Document the defect and open a separate Phase 2 implementation PR with setup-valid red evidence, a focused regression, legacy-native green evidence, and validation scope.

General improvements discovered while tests are added are not defect fixes and belong in Phase 3 unless they are a minimum necessary test prerequisite.

PR 2 carries the makehelp buffer overflow fix. Phase 0 established setup-valid ASAN red evidence and a staged narrow candidate. PR 2 is a red-first TDD PR: add a fixture that forces the overlong title through `tocname` and `tocname2`, prove the bugged version fails under ASAN, then extend only the fixed help-index buffers to a reasonably large bound such as 1024 and rerun the identical fixture. It may not include suite, CI, ASAN/GC, or general cleanup changes.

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
5. Do not declare the PR ready until setup validity and individual test evidence are verified.
6. Compare the PR with the Phase 0 raw hunk/semantic-set ledger and warn on any hunk outside test or minimum test-build scope.
7. Keep the accepted ASAN/GC implementation from PR #283 and the rejected PR #268 Web implementation separate even where the test PR requires compatible build plumbing.

Semantic sets are subjective. Technically necessary test/build plumbing may remain together, but unrelated implementation behavior must move to a later phase.

## Reconciliation and completion

Maintain the immutable Phase 0 ledger, the accepted/rejected PR dispositions, PR-stack tracker, base/predecessor list, and validation evidence.

Before Phase 1 closes:

- refresh upstream refs and PR states;
- record PR #283 as incorporated and approved for merge and PR #268 as rejected;
- record upstream disposition of PR 1's Python native-toolchain pilot;
- do not count PR 2 or later as started until Python continuation approval is recorded;
- record PR 2 makehelp red/green evidence and confirm its diff contains only the narrow fixed-buffer correction;
- confirm test/CI disposition;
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
- PR 2 or later implementation without upstream approval to continue with Python;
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

<!-- Co-authored by GitHub Copilot. Scope: WASM upstream backport Phase 1 test/CI/CD plan. Model: MAI Code 2 Flash; reasoning-effort setting unavailable. -->
