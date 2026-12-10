# Draft Plan: Pure-Logo Unit-Test Runner and Timeout Event

> **Status:** Planning-stage repair. Planning-stage QA returned FAIL for incomplete
> implementation-map ownership; the revised map remains unapproved and authorizes
> no implementation, branch, commit, push, pull request, build, or CI change.

## Canonical Task Preflight Card

```text
Task Preflight Card
- Repository identity: n1ywb-1/ucblogo-copilot
- Repository path: /home/jeff/ucblogo-copilot
- Worktree path: /home/jeff/ucblogo-copilot
- Branch: main
- Exact base SHA: 03061976b73cfae49fac359922d373c3166449f9
- Dirty state: host draft/research files are task-owned; ucblogo-code is on the experiment branch
- Target artifacts:
  - docs/plans/pure-logo-unit-test-grader-draft.md
  - docs/workflow-runs/PURE-LOGO-GRADER-2026-12-09.md
- Allowed files: host Plan and workflow-run artifacts only
- Excluded/protected files: ucblogo-code source, tests, C, Makefiles, workflows, generated artifacts, commits, branches, implementation work
- Edit permission: host Plan/workflow artifacts only
- Commit permission: none
- Push permission: none
- PR permission: none
- Required skills/instructions: research handoff, Markdown formatting, development orchestration
- Current task/stage/revision: Planning / 24cb7201928635cebcec4aee1833e1f5212e83a0
- Verification evidence: bounded research reports, Planning-stage QA, and exact revision checks
```

## Canonical Scope Guard Card

```text
Scope Guard Card
- Active scope: formalize Plan-stage tasks, dependencies, acceptance criteria, and implementation boundaries
- Active/historical evidence: active draft, four bounded research reports, and existing Python grader plan
- Allowed files:
  - docs/plans/pure-logo-unit-test-grader-draft.md
  - docs/workflow-runs/PURE-LOGO-GRADER-2026-12-09.md
- Excluded files: ucblogo-code source/test/C/Makefile/workflow/build artifacts
- Protected files/hunks: existing Python grader plan, all unrelated host and submodule changes
- Stop conditions: scope drift, protected-hunk change, revision mismatch, missing QA, or implementation edit
- Human approval boundaries: only Plan-stage review is in gate; implementation remains separately gated
- Expected staged-diff shape: host Plan/workflow artifacts only
```

## Canonical Evidence Identity Card

```text
Evidence Identity Card
- Repository identity (exact owner/name): n1ywb-1/ucblogo-copilot
- Worktree path (exact): /home/jeff/ucblogo-copilot
- Branch (exact): main
- Exact artifact or commit/hash: docs/plans/pure-logo-unit-test-grader-draft.md
- Target scope (exact files/hunks/stage): host Plan-stage artifacts only
- Target revision (exact SHA or hash): 24cb7201928635cebcec4aee1833e1f5212e83a0
- Commands/results: research, formatting, revision/status checks, and independent QA
- Checker/role: Development QA
- Verdict: pending revised-Plan QA
- Approval state: Pending
- Linked NCR or N/A: N/A
- Timestamp (UTC or named timezone): 2026-12-09 UTC
```

## Objective

Eliminate the Python or JavaScript test grading script by making the Logo unit-test
runner responsible for test execution, result classification, aggregation, timeout
classification, and final pass/fail state.

The proposed implementation may include narrowly justified C changes, but only as
runtime support. The grading and test-runner logic itself shall be implemented in
the Logo language.

This plan uses "pure Logo" to mean that suite execution, assertion classification,
aggregation, timeout classification, and result reporting are pure-Logo logic.
It does not mean that the OS or interpreter runtime is eliminated: C timer and
exit support may be required, and the host remains responsible for launch,
watchdog, process status, crash detection, and artifacts.

This is an experimental upstream alternative to the existing native Python grader
proposal.

## Review Questions

1. Can the existing Logo unit-test framework emit complete, machine-reliable suite
   and test results?
2. Can a timeout event be delivered safely from C through the evaluator and
   executed as `TIMEOUTACT` before the next Logo instruction?
3. Can `BYE` optionally accept a nonzero exit code without breaking existing calls?
4. Can a Logo runner script provide the complete test contract while a thin host
   process supplies only launch, outer watchdog, and OS lifecycle behavior?
5. Can native wx and terminal builds remain conservative and preserve legacy
   behavior?

## Scope

### Experimental branch

Create or preserve:

```text
experiment/pure-logo-test-grader
```

The branch should be based on the upstream master revision approved for this
experiment.

### Logo implementation scope

- Harden the existing suite registry and test inventory.
- Add pass, fail, error, timeout, and suite-completion counters.
- Add an explicit run-completion sentinel or summary.
- Add a final runner procedure that determines whether the run passed.
- Emit individual `Ok`, `Failed`, `Error`, and `Timeout` result records.
- Distinguish setup failure, missing suites, missing tests, malformed records,
  partial completion, and timeout.
- Catch timeout exceptions around test execution.
- Set `TIMEOUTACT` before a timed test and clear it after the test.
- Provide or revise a Logo runner script that can launch suites and write a report.
- Preserve existing `... Ok`, `... Failed`, and `... Error` result forms for
  compatibility unless a migration is explicitly approved.
- Fix suite packaging omissions only if tests confirm they are directly required.

### C implementation scope

Only the following C changes are proposed:

1. Add a statically or globally allocated Logo event structure for one timeout
   event, reused rather than dynamically allocated by the signal handler.
2. Make the signal or timer callback touch only async-signal-safe state and reuse
   or mark the preallocated event.
3. Add C-owned one-shot arm/disarm ownership so timer cancellation is independent
   of Logo `CATCH` cleanup.
4. Ensure the evaluator consumes the pending timeout event between Logo
   instructions and runs a timeout-specific dispatch of `TIMEOUTACT`.
5. Add an optional exit-code argument to `BYE`, or add a separately named exit
   primitive if compatibility review determines this is preferable.

Additional C changes require a separate approval request.

### Host runner scope

A Logo runner script may be launched by shell or CI as the test process. The host
is allowed to provide only OS-level services:

- Interpreter invocation.
- Report-file capture.
- A global watchdog timeout.
- Process status propagation.
- Signal/crash detection.
- CI artifact retention.

The host may decide whether the Logo runner passed only by the process exit status
and report contract. It shall not reimplement individual test grading in Python,
JavaScript, AWK, or another language.

For native integration, the host could invoke:

```sh
timeout 300s ./ucblogo tests/run-unit-tests.lg
```

The final timeout and exit behavior are implementation details subject to testing.
The example does not authorize or prescribe a new shell script in this draft.

## Explicit exclusions

- Web Edition implementation or browser acceptance work.
- Conversion or redesign of existing action mechanisms beyond timeout support.
- A new general-purpose event API unless it is required by the timeout
  implementation and independently approved.
- Node-specific stdin, EOF, or LiteralDribble changes.
- PWA, service worker, SVG, DOM, IndexedDB, or TestCafe changes.
- Python, JavaScript, AWK, or external-language result grading.
- Terminal objects/no-objects behavior changes not directly required to run the
  unit-test runner.
- ASAN, makehelp, wx smoke, and unrelated interpreter work.
- `-x` behavior redesign beyond obtaining a test-runner exit code.

## Timeout Design

The timeout should use the existing Logo actions mechanism.

The C signal handler shall not run Logo code or allocate GC-managed objects. It
shall mark or enqueue the preallocated timeout event for delivery by the
evaluator.

At the evaluator boundary, the timeout event shall execute:

```logo
make "TIMEOUTACT [throw "TIMEOUT]
```

The `THROW "TIMEOUT` exception shall fire before the next Logo instruction
evaluates. This is intentional: it lets the test runner catch the timeout in the
same control flow as ordinary test errors.

Static source research verifies that the existing action slot can prepend a
runlist at `eval_sequence` boundaries and that named Logo `THROW`/`CATCH`
recovery is implemented. It does not verify a live timer or signal, nested
evaluator behavior, GC/evaluator-save interactions, or platform timer safety.
Those items remain runtime-validation blockers.

A timeout can be cancelled by clearing the action:

```logo
make "TIMEOUTACT []
```

An empty runlist shall mean no timeout action. `NIL` shall not be treated as
special unless that spelling is independently specified and tested.

The test runner should follow this pattern:

```logo
make "TIMEOUTACT [throw "TIMEOUT]
catch "TIMEOUT [run :test]
make "TIMEOUTACT []
```

Every test should clear timeout state in a `CATCH`/`FINALLY`-equivalent safe
unwind path supported by the dialect. A test's timeout action must not remain
active while later suites or cleanup are running.

The dialect has no verified FINALLY primitive. Therefore Logo `CATCH` alone shall
not be the sole timer-disarm mechanism. C timer ownership shall arm, expire, and
disarm independently of Logo unwind paths. The runner may clear `TIMEOUTACT` and
request disarm after ordinary completion, but C ownership must remain authoritative.

The outer host timeout remains necessary as a watchdog. It catches pathological
cases where the evaluator never reaches the event boundary.

## Process Exit Design

The runner shall classify the full run and call for a nonzero process status on
failure.

Preferred initial design:

- `BYE` without arguments continues to exit with status zero.
- `BYE 0` exits zero.
- `BYE n` exits with an explicit nonzero status.
- Invalid exit codes are rejected by the interpreter with an ordinary Logo error.

Alternative design:

- Add a separate `.EXIT n` word.

The alternative should be selected only if compatibility or naming review shows
that changing `BYE` is unsafe. Both designs require independent C and test review
before implementation.

## Runner Contract

The Logo runner should define one explicit result model:

| Result | Meaning |
| --- | --- |
| `Ok` | Test returned true. |
| `Failed` | Test returned false or otherwise failed an assertion. |
| `Error` | Test raised an unexpected caught Logo error. |
| `Timeout` | The test exceeded the active timeout. |

The runner should also emit enough summary information to prove completeness:

- Suite count.
- Named test count.
- Executed test count.
- Pass count.
- Fail count.
- Error count.
- Timeout count.
- Completion sentinel.

The runner shall fail if:

- A suite or test cannot be found.
- A suite setup exits without starting its tests.
- A test list is incomplete or duplicated.
- A report has no result records.
- A result line is malformed or has an unknown status.
- A run ends with an absent completion sentinel.
- A timeout or unexpected error aborts suite traversal.
- The report cannot be opened or closed safely.

The compatibility format should remain recognizable by existing tools:

```text
Tests.Name... Ok
Tests.Name... Failed
Tests.Name... Error
Tests.Name... Timeout
```

`Timeout` is additive and should not be inferred from ordinary error text.

## Action-Mechanism Boundary

Existing action words shall not be converted or redesigned in this implementation.

The first implementation should demonstrate only the timeout path:

- Preallocated event delivery.
- Signal marking.
- Evaluator dispatch.
- `TIMEOUTACT` execution.
- Timeout catch and classification.
- Cancellation by setting `TIMEOUTACT` to `[]`.

Existing action behavior shall remain unchanged unless a timeout test reveals a
shared defect that requires a separately approved C change.

## Parallel Implementation Map

No implementation work starts from this Plan. The following map is the
implementation-ready decomposition for later explicit human approval and a
separate runtime-validation gate.

| Task ID | Owned semantic change | Expected files/worktree | Prerequisites | Ready state | Focused check/output | Integration and review owner |
| --- | --- | --- | --- | --- | --- | --- |
| `PL01` | Define the portable runner contract and exact suite inventory | `ucblogo-code/tests/UnitTests.lg` plus the ten suite files already loaded there | Scope and evidence approved | Ready after implementation gate | Named tests have one status and suite completion is unambiguous | Logo integration owner; independent reviewer |
| `PL02` | Harden result emission, counters, and completion sentinel | `ucblogo-code/tests/UnitTests.lg`; no suite implementation edit unless a test exposes a defect | `PL01` | Blocked by `PL01` | Complete, malformed, partial, duplicate, and missing-inventory reports | Logo runner owner; independent reviewer |
| `PL03` | Add timeout exception catch and `TIMEOUTACT` setup/clear | `ucblogo-code/tests/UnitTests.lg` plus a focused native suite fixture under `ucblogo-code/tests/` | `PL01`, live C timeout design approved | Blocked by C prerequisite | Catch reaches timeout count; clear prevents stale delivery | Logo runner owner; independent reviewer |
| `PL04` | Arm/disarm a C-owned one-shot timeout and preallocated pending event | `ucblogo-code/main.c` for timer/signal registration and pending mark; `ucblogo-code/logo.h` for the preallocated event declaration | Platform timer decision, isolated native terminal build, and runtime-validation approval | Blocked; not serial implementation until design gate | Timer callback marks pending state; no Logo call or GC allocation in callback | C lead; independent C reviewer |
| `PL05` | Dispatch pending timeout through an evaluator sequence boundary | `ucblogo-code/eval.c` in `eval_sequence` and the pending-event state defined by `PL04` | `PL04`, GC/evaluator-save analysis | Serial-only after `PL04` | Pending timeout becomes `THROW "TIMEOUT` at a sequence boundary | C lead; independent C reviewer |
| `PL06` | Select and implement optional numeric `BYE` or separate exit primitive | `ucblogo-code/coms.c` for `lbye`/exit status, `ucblogo-code/init.c` for primitive arity, and `ucblogo-code/helpfiles/bye` if `BYE` remains the interface | Exit compatibility decision and runtime evidence | Blocked by separate exit gate | No argument remains status 0; numeric status behaves on native terminal | C integration owner; independent reviewer |
| `PL07` | Add the host launch/watchdog boundary | `.github/workflows/ci.yaml` and a new `scripts/run-pure-logo-tests.sh` host runner; no external grader script | `PL02`, `PL03`, `PL06` | Blocked by integration dependencies | All-Ok, failed, timeout, missing, partial, and crash cases; host only launches/captures/watchdogs | Host integration owner; independent reviewer |
| `PL08` | Package all suites loaded by the root runner | `ucblogo-code/tests/Makefile.am` and generated distribution inputs only if confirmed necessary | `PL01` inventory evidence | Ready after implementation gate | Distribution contains every loaded suite | Native packaging owner; independent reviewer |
| `PL09` | Aggregate integration and preserve exact revision evidence | Submodule integration branch and directly coupled host artifacts | `PL02` through `PL08` as applicable | Serial-only integration | Focused native suite, timeout, exit, packaging, and host checks | Integration owner; fresh reviewer |
| `PL10` | Independent code review and staged-diff gate | Exact completed diff | `PL09` | Serial-only final review | Severity-ordered findings resolved or documented; no scope drift | Fresh code reviewer and QA |

### Execution Waves

**Wave 0 - prerequisites:**

- Verify the exact upstream master revision and native terminal build state.
- Record the submodule/host gitlink mismatch and do not silently normalize it.
- Use an isolated native terminal worktree/build directory for C timeout packets;
  it must not share object, configuration, or generated artifacts with wx or Web
  builds.
- Choose native Linux as the first runtime-validation platform.
- Approve timer ownership and decide between optional numeric `BYE` or a separate
  `.EXIT` primitive.
- Preserve the outer host watchdog for evaluator stalls.

**Wave 1 - independently reviewable packets:**

- `PL01` and `PL02` define the Logo runner contract.
- `PL04` defines and validates C timer/pending-event support only after the
  runtime-validation gate.
- `PL06` can proceed independently only after exit-status compatibility is
  approved.
- `PL08` proceeds only if distribution evidence proves missing suite files.

**Wave 2 - coupled integration packets:**

- `PL03` follows `PL01` and the live C timeout design.
- `PL05` follows `PL04` and GC/evaluator-save analysis.
- `PL07` follows result, timeout, and exit behavior.

**Wave 3 - serial integration and review:**

- `PL09` integrates completed packets and runs the aggregate native regression set.
- `PL10` performs independent staged-diff review and aggregate QA.

### Critical Path and Serial-Only Justification

The critical path is `PL01 -> PL02 -> PL03 -> PL07 -> PL09 -> PL10`, with C
delivery `PL04 -> PL05 -> PL03`. C timer support is serial-only because the
pending event, evaluator dispatch, GC roots, and timeout catch are tightly
coupled and cannot safely be split across concurrent writers.

`PL06` is separate from timer support and can be scheduled independently after
exit compatibility approval. `PL08` is conditional and should be skipped if
distribution evidence shows no omission.

### Integration and Commit Ownership

- One submodule integration owner owns `ucblogo-code` changes.
- One host integration owner owns host runner or CI changes.
- Development Reviewer remains the sole tracked-file edit gateway for TDD worker
  proposals.
- The commit owner stages only task-owned files and inspects the staged diff.
- No push or PR authority is granted by this Plan.

## TDD Sequence

Implementation shall begin only after the plan is approved.

### Stage 1: Timeout event C tests

Add focused native terminal tests for:

- Timeout event delivery to the evaluator.
- `TIMEOUTACT` runlist execution.
- `TIMEOUTACT []` cancellation.
- No timeout action before the next evaluator instruction.
- Timeout catch from Logo.
- Repeated timeout setup and cancellation.
- No dynamic allocation in the signal handler.
- Preallocated event reuse.

Run the narrowest C or native test target first.

### Stage 2: Logo timeout runner

Add focused Logo tests for:

- Returning true.
- Returning false.
- Raising a caught error.
- Raising `TIMEOUT`.
- Clearing `TIMEOUTACT`.
- Suite and test counts.
- Partial completion.
- Missing suites and tests.
- Duplicate test inventory entries.
- Unknown or malformed status records.

The existing UnitTests framework should be used if it can express these cases
cleanly. Interpreter defects shall receive separate regression coverage instead
of being hidden in Logo.

### Stage 3: Exit status

Test the selected exit interface separately:

- `BYE` remains status zero.
- `BYE 0` returns status zero.
- `BYE n` returns the approved nonzero status.
- Invalid arguments fail as Logo errors.
- wx and terminal behavior remain compatible.

No browser behavior is included in this stage.

### Stage 4: Host integration

Add the smallest host launch and watchdog integration needed for native CI.

Verify:

- All-Ok run exits zero.
- Failed, Error, and Timeout run exits nonzero.
- Missing report exits nonzero.
- Empty or malformed report exits nonzero.
- Partial report exits nonzero.
- Global timeout exits nonzero.
- Raw report and runner summary remain available for artifacts.

The host shall not parse individual tests as a grading implementation.

## Validation Matrix

At minimum, validate:

1. Existing UnitTests remain runnable.
2. One successful test receives no timeout action.
3. One deliberately timed-out test reaches `CATCH "TIMEOUT`.
4. Cancelling the timeout prevents later timeout delivery.
5. Partial suite runs are distinguishable from complete passing runs.
6. Missing suites and tests fail the runner.
7. Existing wx and Unix terminal builds remain setup-valid.
8. `BYE` remains backward compatible.
9. The host watchdog handles evaluator stalls.
10. No unrelated action behavior changes.

The user may add native test or platform coverage before implementation approval.

## Artifact and Report Policy

The CI or host may retain:

- Raw Logo result report.
- Runner summary.
- Individual pass/fail/error/timeout counts.
- Suite/test inventory.
- Completion sentinel or missing-completion status.
- Timeout/watchdog evidence.
- Process exit status.
- Relevant stdout and stderr.

Aggregate pass text is not sufficient evidence for a passing run.

## Rollback

If the timeout event or exit-status implementation proves unsafe:

- Stop C development.
- Keep Logo suite changes isolated where practical.
- Remove or disable only timeout/exit behavior.
- Preserve existing `BYE`, suite result, and host runner behavior.
- Document the C defect and return to the research or approval stage.

No broad interpreter refactor or existing-action migration is authorized as
recovery work.

## Merge Gate

Merge or upstream submission requires:

- Independent review of all C changes.
- Focused timeout and cancellation tests.
- Exit-status compatibility tests.
- Complete Logo runner validation.
- Native wx and terminal regression evidence.
- No unrelated action-system conversion.
- No Web Edition change unless separately approved.
- A staged-diff review confirming the allowed files and hunks.
- Explicit upstream disposition if the work is intended to replace the Python
  grader proposal.

## Human Approval Boundaries

Implementation begins only after explicit human approval of this draft.

Approval of this plan does not authorize any additional C change. A separate
request and approval are required for C scope beyond:

- preallocated timeout event support,
- signal marking,
- evaluator dispatch of `TIMEOUTACT`,
- optional exit status for `BYE` or `.EXIT`.

## Evidence

This draft is grounded in:

- [Logo harness shortcomings research](../research/logo-unit-test-harness-shortcomings-2026-12-09.md)
- [Python grader replacement research](../research/python-grader-logo-replacement-2026-12-09.md)
- [WASM/native applicability research](../research/pure-logo-test-grader-2026-12-09.md)
- [Timeout action feasibility research](../research/timeout-action-feasibility-2026-12-09.md)
- [Existing Python grader implementation plan](wasm-upstream-pr-3-python-grader.md)

The timeout feasibility report is `Partial`: it establishes static dispatch and
CATCH plausibility, but runtime timer delivery, cancellation, nested unwind,
GC/evaluator interaction, WX behavior, and exit-status behavior remain unverified.
Implementation planning may proceed, but C implementation requires an explicit
runtime-validation stage or separately approved evidence.

## Attribution

Co-authored-by: GitHub Copilot <223556219+Copilot@users.noreply.github.com>
