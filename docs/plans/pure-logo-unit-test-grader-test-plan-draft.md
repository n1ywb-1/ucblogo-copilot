# Test Plan: Pure-Logo Unit-Test Runner and Timeout Event

> **Status:** Test Planning draft. It authorizes no implementation, test edit,
> build, source edit, branch, commit, push, pull request, or CI change.

## Canonical Task Preflight Card

```text
Task Preflight Card
- Repository identity: n1ywb-1/ucblogo-copilot
- Repository path: /home/jeff/ucblogo-copilot
- Worktree path: /home/jeff/ucblogo-copilot
- Branch: main
- Exact base SHA: 03061976b73cfae49fac359922d373c3166449f9
- Dirty state: host Plan/research/workflow files are task-owned; ucblogo-code is clean on its experiment branch
- Target artifacts:
  - docs/plans/pure-logo-unit-test-grader-test-plan-draft.md
  - docs/workflow-runs/PURE-LOGO-GRADER-2026-12-09.md
- Allowed files: host Test Plan and workflow artifacts only
- Excluded/protected files: ucblogo-code source, tests, C, Makefiles, workflows, generated artifacts, implementation changes
- Edit permission: host Test Plan/workflow artifacts only
- Commit permission: none
- Push permission: none
- PR permission: none
- Required skills/instructions: Logo test coverage, Markdown formatting, development orchestration
- Current task/stage/revision: Test Plan / 24cb7201928635cebcec4aee1833e1f5212e83a0
- Verification evidence: approved Plan, four bounded research reports, and exact source file references
```

## Canonical Scope Guard Card

```text
Scope Guard Card
- Active scope: define Test Plan cases, setup, commands, evidence, and regression boundaries
- Active/historical evidence: approved Plan SHA-256 e7e6772d488ec7c88dc325fe983af4ecc741aa030015140b3ac27548bf3961b7 and current research
- Allowed files:
  - docs/plans/pure-logo-unit-test-grader-test-plan-draft.md
  - docs/workflow-runs/PURE-LOGO-GRADER-2026-12-09.md
- Excluded files: ucblogo-code source/test/C/Makefile/workflow/build artifacts
- Protected files/hunks: approved implementation Plan, existing UnitTests, CI grader, unrelated host/submodule work
- Stop conditions: scope drift, protected-hunk change, identity mismatch, missing evidence, or implementation edit
- Human approval boundaries: this stage requires separate Test Plan approval; implementation remains separately gated
- Expected staged-diff shape: host Test Plan/workflow artifacts only
```

## Canonical Evidence Identity Card

```text
Evidence Identity Card
- Repository identity (exact owner/name): n1ywb-1/ucblogo-copilot
- Worktree path (exact): /home/jeff/ucblogo-copilot
- Branch (exact): main
- Exact artifact or commit/hash: docs/plans/pure-logo-unit-test-grader-test-plan-draft.md with exact live SHA-256 maintained in docs/workflow-runs/PURE-LOGO-GRADER-2026-12-09.md
- Target scope (exact files/hunks/stage): host Test Plan-stage artifacts
- Target revision (exact SHA or hash): 24cb7201928635cebcec4aee1833e1f5212e83a0
- Commands/results: source inspection, whitespace formatting, hash capture, and independent QA
- Checker/role: Development QA
- Verdict: pending Test Plan QA
- Approval state: Pending
- Linked NCR or N/A: https://github.com/n1ywb-1/ucblogo-copilot/issues/43
- Timestamp (UTC or named timezone): 2026-12-09 UTC
```

## Objective

Specify the smallest credible test set that proves:

1. The Logo runner records complete pass/fail/error/timeout outcomes.
2. A C timer/signal event arrives at the evaluator action boundary and throws
   `TIMEOUT`.
3. Cancelling `TIMEOUTACT` prevents stale timeout delivery.
4. C timer disarm does not depend on Logo `CATCH` cleanup.
5. Optional `BYE` status or the selected exit primitive preserves status zero
   for existing no-argument use and returns failure for a test-runner failure.
6. The host launches and watchdogs native tests without reimplementing result
   grading.
7. Existing UnitTests and native terminal behavior remain compatible.

## Approved Plan Link

- [Implementation Plan](pure-logo-unit-test-grader-draft.md)
- Plan SHA-256: `e7e6772d488ec7c88dc325fe983af4ecc741aa030015140b3ac27548bf3961b7`
- Plan gate: independently QA PASS; approved by the human on
  `2026-12-09`.

## Plan Packet Crosswalk

| Plan packet | Test coverage |
| --- | --- |
| `PL01` | TC-01, TC-10, TC-15 |
| `PL02` | TC-01 through TC-04, TC-10 through TC-13 |
| `PL03` | TC-05, TC-06, TC-08 |
| `PL04` | TC-05 through TC-07, TC-09 |
| `PL05` | TC-05, TC-07, TC-08 |
| `PL06` | TC-14 |
| `PL07` | TC-09, TC-11 through TC-14 |
| `PL08` | TC-15 |
| `PL09` | TC-01 through TC-15, plus aggregate native build and report evidence |
| `PL10` | Re-review of the exact staged diff and aggregate QA against the final revision |

The critical path `PL01 -> PL02 -> PL03 -> PL07 -> PL09 -> PL10` is covered
by TC-01–TC-04, TC-05–TC-09, TC-11–TC-13, and the aggregate PL09/PL10
checks. The C path `PL04 -> PL05 -> PL03` is covered by TC-05–TC-08.

## Environment

The primary runtime is a native Unix terminal build on Linux. A separate isolated
build directory is required for timeout implementation and testing.

Existing source/setup anchors:

- Unit-test entry:
  [UnitTests.lg](../../ucblogo-code/tests/UnitTests.lg)
- BYE implementation:
  [coms.c](../../ucblogo-code/coms.c)
- Evaluator action boundary:
  [eval.c](../../ucblogo-code/eval.c)
- Native signals:
  [main.c](../../ucblogo-code/main.c)
- Native suite package:
  [Makefile.am](../../ucblogo-code/tests/Makefile.am)
- Native CI:
  [ci.yaml](../../ucblogo-code/.github/workflows/ci.yaml)

Setup:

1. Create an isolated native terminal build for the exact approved source revision.
2. Preserve the existing objects build as a baseline in a separate build directory.
3. Set `LOGOLIB` to the repository `logolib` directory.
4. Run timeout tests with direct `ucblogo` stdin, a dedicated report file, and
   a known 1-second or 2-second test duration.
5. Keep the outer host watchdog longer than the intentional timeout test but
   short enough to catch evaluator stalls.
6. Record stdout, stderr, report file, process exit status, signal, and elapsed
   wall time for every timeout scenario.

Before each build and runtime check, record:

```sh
git -C "/home/jeff/ucblogo-copilot" branch --show-current
git -C "/home/jeff/ucblogo-copilot" rev-parse HEAD
git -C "/home/jeff/ucblogo-copilot" status --porcelain=v1
git -C "/home/jeff/ucblogo-copilot" ls-tree HEAD -- ucblogo-code
git -C "/home/jeff/ucblogo-copilot" diff --submodule=log -- ucblogo-code
git -C "/home/jeff/ucblogo-copilot/ucblogo-code" rev-parse HEAD
git -C "/home/jeff/ucblogo-copilot/ucblogo-code" branch --show-current
git -C "/home/jeff/ucblogo-copilot/ucblogo-code" status --porcelain=v1
git -C "/home/jeff/ucblogo-copilot/ucblogo-code" diff --stat
printf '%s\n' "isolated-build-dir=/home/jeff/ucblogo-copilot/.build-native-pure-logo"
printf '%s\n' "./configure --enable-objects --enable-gitid --disable-docs"
sha256sum "./ucblogo"
printf '%s\n' "report-source=/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests.lg"
sha256sum "/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests.lg"
printf '%s\n' "report=/home/jeff/ucblogo-copilot/.build-native-pure-logo/logo-unit-test-results.txt"
sha256sum "/home/jeff/ucblogo-copilot/.build-native-pure-logo/logo-unit-test-results.txt"
printf '%s\n' "report=/home/jeff/ucblogo-copilot/.build-native-pure-logo/logo-pure-runner-report.txt"
sha256sum "/home/jeff/ucblogo-copilot/.build-native-pure-logo/logo-pure-runner-report.txt"
```

The implementation packet shall preserve these fields in one atomic evidence
record: host branch and HEAD, submodule branch and HEAD, host gitlink, worktree
clean/dirty state, isolated build directory, exact `./configure` invocation,
configure flags, binary SHA-256, report paths, and report SHA-256. A mismatch
in submodule HEAD, host gitlink, clean state, configure flags, binary hash,
report source, or report hash invalidates runtime evidence.

## Fixture Inventory

Use a compact fixture file under the native test tree:

- `ucblogo-code/tests/PureLogoRunnerTimeoutFixture.lg`

The fixture shall contain only named, deterministic probes:

| Fixture | Behavior | Used by |
| --- | --- | --- |
| `TrueFixture` | Returns true | TC-02 |
| `FalseFixture` | Returns false | TC-03 |
| `ErrorFixture` | Raises a caught ordinary Logo error | TC-04 |
| `TimeoutFixture` | Waits beyond the active one-second timeout | TC-05 |
| `CancelFixture` | Arms and cancels timeout before expiry | TC-06 |
| `NestedFixture` | Exercises timeout catch plus nested/mismatched throw | TC-08 |
| `StallFixture` | Remains outside evaluator sequence dispatch long enough for watchdog detection | TC-09 |
| `MissingFixture` | Removes or renames one inventory entry | TC-10 |

Setup for timeout fixtures:

1. Clear `TIMEOUTACT`.
2. Disarm any C timer state.
3. Open `logo-pure-runner-report.txt` for the scenario.
4. Install the named fixture inventory.

Teardown:

1. Set `TIMEOUTACT` to `[]`.
2. Request C timer disarm.
3. Close the report stream.
4. Restore the existing UnitTests definitions where practical.
5. Archive stdout, stderr, process status, report, elapsed time, and source/build identity.

## Direct Run Specifications

Baseline suite:

```sh
env LOGOLIB="/home/jeff/ucblogo-copilot/ucblogo-code/logolib" timeout 300s "./ucblogo" "tests/UnitTests.lg" "-" "-f" "logo-unit-test-results.txt" "-x"
```

Timeout fixture:

```sh
env LOGOLIB="/home/jeff/ucblogo-copilot/ucblogo-code/logolib" timeout 10s "./ucblogo" "tests/PureLogoRunnerTimeoutFixture.lg" "-" "-f" "logo-pure-runner-report.txt" "-x"
```

Host-liveness watchdogs:

- Intentional per-test timeout: 1 second.
- Fixture shell watchdog: 10 seconds.
- Host CI/global watchdog: 300 seconds.

Report paths:

- Baseline: `logo-unit-test-results.txt`
- Timeout fixture: `logo-pure-runner-report.txt`
- Stall fixture: `logo-pure-runner-stall.txt`
- Missing/partial/malformed fixtures: exact per-scenario fixture report path
  recorded by the implementation packet.

No fixture may derive pass/fail by host parsing. Host shell/CI may capture,
watchdog, and map process status only.

No browser, wx GUI, ASAN, Web Edition, or Node runtime is required for the first
implementation gate.

## Test IDs and Cases

### TC-01: Existing suite baseline

**Input:** Existing `UnitTests.lg - -f <report> -x`.

**Expected:**

- The run loads the ten existing suites.
- Individual existing `Ok`, `Failed`, and `Error` records remain readable.
- The final completion sentinel is present.
- A fully passing run returns process status zero.
- Existing suite setup and objects behavior remain unchanged.

**Regression scope:** Existing UnitTests.

**Validation:** Existing native terminal test invocation and raw report archive.

### TC-02: Logo runner true result

**Input:** A focused fixture test that returns true.

**Expected:**

- Exactly one pass count increment.
- One `Ok` result record.
- No timeout action remains active.
- Completion sentinel is present.

**Red check:** The runner lacks counters or completion sentinel.

**Green check:** The fixture records one pass and no failure status.

### TC-03: Logo runner false result

**Input:** A fixture test that returns false.

**Expected:**

- Exactly one fail count increment.
- One `Failed` result record.
- No timeout action remains active.
- The run exits nonzero after completion.

### TC-04: Logo runner caught Error

**Input:** A fixture test that raises an ordinary caught Logo error.

**Expected:**

- Exactly one error count increment.
- One `Error` result record.
- Caught error details do not leak into an incorrect timeout classification.
- The run exits nonzero after completion.

### TC-05: Logo timeout THROW

**Input:** A fixture test that blocks or waits beyond the active timeout.

**Setup:**

```logo
make "TIMEOUTACT [throw "TIMEOUT]
catch "TIMEOUT [run :test]
make "TIMEOUTACT []
```

**Expected:**

- C timer/signal marks pending timeout state.
- The evaluator consumes it at a sequence boundary.
- `THROW "TIMEOUT` is caught in Logo.
- Exactly one timeout count increments.
- One `Timeout` result record is emitted.
- C timer state is disarmed independently of Logo catch success.

**Red check:** No timeout event, no catch, or no timeout record.

**Green check:** The fixture exits the timed test and reaches suite cleanup.

### TC-06: Cancel timeout action

**Input:** Set `TIMEOUTACT` to `[]` before the timer expires.

**Expected:**

- C timer disarm prevents later timeout delivery.
- No timeout runlist is executed.
- The test completes normally.
- No stale timeout count or status is retained.

**Repeated check:** Arm, cancel, and re-arm five times in sequence.

### TC-07: C timer callback safety

**Input:** Timeout callback under normal evaluator progress and at a GC/evaluator
save boundary if each is reachable by the test.

**Expected:**

- Callback/signal handler changes only the preallocated pending state.
- It does not intern Logo names, allocate NODE values, run Logo code, or call
  the evaluator.
- Pending state remains a single reusable event.
- GC/evaluator-save state does not corrupt or lose pending timeout evidence.

**Required evidence:** Source review plus focused runtime traces or tests.
**Residual risk:** The static Plan marks live callback safety as unverified.

### TC-08: Nested and mismatched THROW

**Input:** A fixture catches `TIMEOUT`, then another nested throw or ordinary
error occurs.

**Expected:**

- Matching timeout catch restores evaluator state.
- C timer disarm is independent of Logo catch completion.
- A mismatched throw is not classified as timeout.
- No stale `TIMEOUTACT` or pending event survives cleanup.

### TC-09: Host outer watchdog

**Input:** A fixture that blocks the evaluator at a boundary where the timeout
event cannot be consumed.

**Expected:**

- The host watchdog terminates or reports the run.
- A timeout/crash/blocked report is emitted or clearly identified.
- The run exits nonzero.
- Raw output and elapsed wall time are retained.

The watchdog is mandatory fallback evidence, not a substitute for Logo timeout
classification.

### TC-10: Missing suite or test

**Input:** Remove or rename a suite/test in a focused fixture inventory.

**Expected:**

- The runner reports missing or duplicate inventory.
- It does not emit a passing completion sentinel.
- The run exits nonzero.

### TC-11: Missing or empty report

**Input:** Run launcher with no report produced or an empty report file.

**Expected:**

- Host/report validation identifies missing or empty evidence.
- The run exits nonzero.
- Raw launcher stdout/stderr and host status are retained.

### TC-12: Partial report

**Input:** Stop a run after a known subset of tests.

**Expected:**

- Executed count is lower than named test count.
- No completion sentinel is present.
- The run exits nonzero.
- The partial report is distinguishable from ordinary all-Ok completion.

### TC-13: Malformed or unknown status

**Input:** A report containing a malformed name/status record or `Unknown`.

**Expected:**

- The runner or host test fixture identifies malformed/unknown status.
- The run exits nonzero.
- The existing `Ok`/`Failed`/`Error` forms remain parseable for compatibility.

### TC-14: Exit status baseline

**Input:** No-argument `BYE`, `BYE 0`, and an approved numeric failure code.

**Expected:**

- Existing no-argument `BYE` remains status zero on native terminal builds.
- `BYE 0` remains status zero.
- Approved nonzero status is returned on native terminal builds.
- Invalid status argument raises a Logo error rather than silently mapping.
- WX/non-WX behavior is explicitly tested before this interface is approved.

The Test Plan does not select `BYE n` versus `.EXIT n`. That is a blocked
implementation decision requiring compatibility evidence.

### TC-15: Suite distribution

**Input:** Built source distribution and root UnitTests load list.

**Expected:**

- Every suite loaded by `UnitTests.lg` is present in distribution inputs.
- The current omissions for `UnitTests-Control.lg`, `UnitTests-Files.lg`,
  and `UnitTests-Macros.lg` are either confirmed and fixed or documented as
  unrelated to runner behavior.

## Validation Commands

Implementation-stage commands are prohibited until explicit Test Plan approval
and implementation approval. The planned validation surface is:

```sh
autoreconf --install
./configure --enable-objects --enable-gitid --disable-docs
make
```

Run in an isolated native terminal build tree. The exact build directory will be
defined in the implementation packet.

Existing focused suite invocation:

```sh
env LOGOLIB="$PWD/logolib" ./ucblogo tests/UnitTests.lg - -f logo-unit-test-results.txt -x
```

Additional expected fixture commands, report paths, and timeout durations will
be bound to exact implementation packets. Host scripts shall not implement
individual test grading.

## Regression Matrix

| Case | Native terminal | Existing suite | Timeout C | Logo catch | Exit status | Host watchdog |
| --- | --- | --- | --- | --- | --- | --- |
| TC-01 | Required | Required | Baseline | Baseline | Required | Required |
| TC-02 | Required | Fixture only | None | Required | Required | Baseline |
| TC-03 | Required | Fixture only | None | Required | Required | Baseline |
| TC-04 | Required | Fixture only | None | Required | Required | Baseline |
| TC-05 | Required | Fixture only | Required | Required | Required | Required |
| TC-06 | Required | Fixture only | Required | Required | Baseline | Baseline |
| TC-07 | Required | None | Required | Required | None | Baseline |
| TC-08 | Required | Fixture only | Required | Required | Baseline | Baseline |
| TC-09 | Required | Fixture only | None | None | Required | Required |
| TC-10 | Required | Fixture only | None | Required | Required | Baseline |
| TC-11 | Required | Fixture only | None | None | Required | Required |
| TC-12 | Required | Fixture only | None | Required | Required | Required |
| TC-13 | Required | Fixture only | None | Required | Required | Required |
| TC-14 | Required | None | None | None | Required | Required |
| TC-15 | Required | Packaging only | None | None | Baseline | Baseline |

## Artifact Policy

Retain:

- Raw Logo report.
- Report size and final completion sentinel.
- Named, executed, pass, fail, error, timeout, and missing counts.
- Timeout duration and elapsed wall time.
- Process exit status and signal/crash state.
- Host watchdog status.
- Build and source identity.
- Focused stdout/stderr.

Do not retain secrets or unrelated system state.

## Failure and Stop Rules

- A setup/syntax failure is a TDD red result, not a passing timeout or runner
  result.
- A stale artifact or mismatched source/build identity invalidates runtime evidence.
- A live timeout defect or escaped gate defect requires immediate Andon triage.
- Three unsuccessful fixes of the same issue stop the affected line.
- Additional C scope requires separate approval.
- No browser or unrelated action-system migration is authorized.

## Acceptance

The Test Plan is ready only if:

1. Every Plan packet has mapped test cases.
2. Timeout, cancellation, exit, host watchdog, report, and packaging boundaries
   are discriminating.
3. Runtime evidence has exact build/source identity and setup/teardown.
4. Fixture data is compact and reusable.
5. Regression scope is proportional.
6. Independent QA PASS is obtained against the exact Test Plan hash.
7. The human approves this exact Test Plan revision separately from Plan approval.

## Residual Risks

- Live signal/timer delivery and callback safety are unverified.
- Evaluator, GC, nested throw, and tail-call behavior are unverified at runtime.
- WX and browser behavior are out of scope for this native-first gate.
- Numeric `BYE` and `.EXIT` compatibility remain an implementation decision.
- A host watchdog cannot replace individual timeout catch evidence.

## Upstream Maintainer Brief

- Preserve existing native UnitTests and individual result text.
- Test a Logo-owned runner for pass, fail, error, timeout, partial, and malformed
  report states.
- Verify narrowly scoped C timeout-event and optional exit-status support.
- Demonstrate native compatibility and host watchdog behavior with focused
  artifacts.
- Keep Web Edition, Node-specific behavior, external-language grading, and
  unrelated actions outside this change.

## Attribution

Co-authored-by: GitHub Copilot <223556219+Copilot@users.noreply.github.com>
