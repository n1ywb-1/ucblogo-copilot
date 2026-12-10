# Design Proposal Gate: Pure-Logo Unit-Test Runner

> **Status:** Research/design review. This gate proposes no implementation,
> source edit, branch, commit, push, pull request, build, or runtime change.
> **Independent disposition:** HOLD. The timeout, catch-all, sentinel,
> process-status, and cleanup findings below are unresolved.

Canonical correction: [NCR #50](https://github.com/n1ywb-1/ucblogo-copilot/issues/50)

## Review Question

Should the experimental alternative replace external result grading with:

- A Logo-owned unit-test runner and machine-readable completion contract.
- A native POSIX timeout primitive and evaluator-dispatched timeout action.
- An explicit process exit-status interface.
- A host-owned launch/watchdog/report boundary.

This document provides concrete interfaces and examples for human review.

## Design Identity

- Repository: `n1ywb-1/ucblogo-copilot`
- Host worktree: `/home/jeff/ucblogo-copilot`
- Host branch: `main`
- Host HEAD: `5f109b1fa74d83b018d54183320f064b32ae36df`
- Submodule: `/home/jeff/ucblogo-copilot/ucblogo-code`
- Submodule branch: `experiment/pure-logo-test-grader`
- Submodule revision:
  `24cb7201928635cebcec4aee1833e1f5212e83a0`
- Host/submodule relationship:
  host HEAD is separate from submodule HEAD; submodule is currently at the
  approved experiment revision and dirty work is unrelated to this gate
- Approval state: Design review only

## Research Reports

- [Pure-Logo runner contract](../research/pure-logo-unit-runner-design-2026-12-10.md)
- [Native timeout/signal/evaluator design](../research/native-timeout-signal-evaluator-design-2026-12-09.md)
- [BYE/.EXIT status design](../research/bye-dot-exit-status-design-2026-12-10.md)
- [Original implementation plan](pure-logo-unit-test-grader-draft.md)
- [Original Test Plan](pure-logo-unit-test-grader-test-plan-draft.md)

## Scope Boundaries

### Logo owns

- Suite registration and test inventory.
- One result per named test.
- Pass, fail, error, timeout, missing, duplicate, partial, and cleanup classes.
- Named result records and a final machine-readable sentinel.
- Timeout catch classification once C timeout delivery is available.

### C owns

- Native POSIX timer lifecycle.
- Async-signal-safe pending-state marking.
- Arm/disarm identity and stale-generation rejection.
- GC-safe timeout action snapshots and evaluator dispatch.
- Optional process exit status.
- Platform guards and compatibility behavior.

### Host owns

- Interpreter launch.
- Outer global watchdog.
- Raw stdout/stderr/report capture.
- Signal/crash/EOF detection.
- Artifact retention.
- Mapping final process status and report completeness to CI.

The host does not grade individual test status lines.

### Explicitly excluded

- Web Edition implementation.
- WX GUI status or timer implementation unless separately requested.
- Windows/MSYS timer implementation.
- Browser/Node lifecycle changes.
- Existing `Buttonact`/`Keyact` redesign.
- External Python, JavaScript, AWK, or shell individual-result grading.
- ASAN or unrelated GC work.

## Part 1: Pure-Logo Runner Contract

### Inventory rules

1. Suite identity is `:SuiteSetup`.
2. Suite title is `:SuiteTitle`.
3. Test identity is the procedure name in `Tests.<suite>`.
4. Duplicate suite/setup/title entries are defects.
5. Missing suite setup or test procedure is a defect.
6. A suite setup that throws or ends without executing its complete test list
   is partial.
7. A test that returns exactly one `TRUE` is PASS.
8. A test that returns exactly one `FALSE` is FAIL.
9. No, multiple, malformed, or missing test output is ERROR.
10. Dedicated timeout catch delivery is TIMEOUT.
11. Duplicate test names are DUPLICATE.

### Counter proposal

```logo
MAKE "Runner.PassCount 0
MAKE "Runner.FailCount 0
MAKE "Runner.ErrorCount 0
MAKE "Runner.TimeoutCount 0
MAKE "Runner.MissingCount 0
MAKE "Runner.DuplicateCount 0
MAKE "Runner.PartialCount 0
MAKE "Runner.CleanupCount 0
MAKE "Runner.TotalCount 0
MAKE "Runner.RunNamed 0
MAKE "Runner.RunDuplicate 0
MAKE "Runner.InventoryDefect 0
MAKE "Runner.FinalStatus "PASS
```

State names in the proposal are reserved. A final implementation should use
procedure-local `LOCALMAKE` state where Logo syntax supports it and document
the remaining runner-owned globals.

### Status line proposal

```text
TEST-RESULT <suite-setup> <test-name> PASS
TEST-RESULT <suite-setup> <test-name> FAIL
TEST-RESULT <suite-setup> <test-name> ERROR
TEST-RESULT <suite-setup> <test-name> TIMEOUT
TEST-RESULT <suite-setup> <test-name> MISSING
TEST-RESULT <suite-setup> <test-name> DUPLICATE

TEST-RUN-COMPLETE STATUS=PASS PASS=94 FAIL=0 ERROR=0 TIMEOUT=0 MISSING=0 DUPLICATE=0 PARTIAL=0 CLEANUP=0 TOTAL=94
TEST-RUN-COMPLETE STATUS=FAIL PASS=93 FAIL=1 ERROR=0 TIMEOUT=0 MISSING=0 DUPLICATE=0 PARTIAL=0 CLEANUP=0 TOTAL=94
```

The final line is authoritative. A host must reject missing reports, empty
reports, missing final lines, process crashes, and timeout/watchdog state
even if a text report contains some passing records.

### Representative test procedures

```logo
TO Runner.Sample.Pass
  OUTPUT "TRUE
END

TO Runner.Sample.Fail
  OUTPUT "FALSE
END

TO Runner.Sample.Error
  THROW "Runner.TestError [unexpected error]
END

TO Runner.Sample.Timeout
  THROW "Runner.Timeout "timeout
END
```

These procedures demonstrate the runner contract. They do not prove that a
wall-clock timeout is delivered.

### Representative one-test runner

```logo
TO Runner.ExecuteOne :SuiteSetup :TestName
  LOCALMAKE "Result []
  LOCALMAKE "Status "ERROR
  MAKE "Runner.TimeoutSeen 0

  IF NOT PROCEDUREP :TestName [
    MAKE "Runner.MissingCount :Runner.MissingCount + 1
    MAKE "Runner.InventoryDefect 1
    PRINT (SENTENCE [TEST-RESULT] :SuiteSetup :TestName "MISSING)
    STOP
  ]

  CATCH "Runner.Timeout [
    MAKE "Runner.TimeoutSeen 1
    CATCH "Runner.TestError [
      CATCH "ERROR [
        MAKE "Result RUNRESULT (LIST :TestName)
      ]
    ]
  ]

  IF EQUALP :Runner.TimeoutSeen 1 [
    MAKE "Status "TIMEOUT
  ]

  IFELSE EQUALP :Status "TIMEOUT [
  ] [
    IFELSE EQUALP :Result [TRUE] [
      MAKE "Status "PASS
    ] [
      IFELSE EQUALP :Result [FALSE] [
        MAKE "Status "FAIL
      ] [
        MAKE "Status "ERROR
      ]
    ]
  ]

  Runner.RecordStatus :SuiteSetup :TestName :Status
END
```

This sample is intentionally incomplete as a timeout implementation. Its
purpose is to show the result normalization surface. The final implementation
must execute only a review-approved C timer/handoff boundary or host fallback.

### Inventory and completion sample

```logo
TO Runner.RecordStatus :SuiteSetup :TestName :Status
  IF EQUALP :Status "PASS [
    MAKE "Runner.PassCount :Runner.PassCount + 1
  ]
  IF EQUALP :Status "FAIL [
    MAKE "Runner.FailCount :Runner.FailCount + 1
  ]
  IF EQUALP :Status "ERROR [
    MAKE "Runner.ErrorCount :Runner.ErrorCount + 1
  ]
  IF EQUALP :Status "TIMEOUT [
    MAKE "Runner.TimeoutCount :Runner.TimeoutCount + 1
  ]
  IF EQUALP :Status "MISSING [
    MAKE "Runner.MissingCount :Runner.MissingCount + 1
  ]
  IF EQUALP :Status "DUPLICATE [
    MAKE "Runner.DuplicateCount :Runner.DuplicateCount + 1
  ]
  IF EQUALP :Status "PARTIAL [
    MAKE "Runner.PartialCount :Runner.PartialCount + 1
  ]

  IFELSE MEMBERP :Status [FAIL ERROR TIMEOUT MISSING DUPLICATE PARTIAL] [
    MAKE "Runner.InventoryDefect 1
  ] []

  PRINT (SENTENCE [TEST-RESULT] :SuiteSetup :TestName :Status)
END

TO Runner.Finish
  IFELSE EQUALP :Runner.InventoryDefect 0 [
    MAKE "Runner.FinalStatus "PASS
    PRINT (SENTENCE [TEST-RUN-COMPLETE]
      (WORD "STATUS= "PASS)
      (WORD "PASS= :Runner.PassCount)
      (WORD "FAIL= :Runner.FailCount)
      (WORD "ERROR= :Runner.ErrorCount)
      (WORD "TIMEOUT= :Runner.TimeoutCount)
      (WORD "MISSING= :Runner.MissingCount)
      (WORD "DUPLICATE= :Runner.DuplicateCount)
      (WORD "PARTIAL= :Runner.PartialCount)
      (WORD "CLEANUP= :Runner.CleanupCount)
      (WORD "TOTAL= :Runner.TotalCount))
  ] [
    MAKE "Runner.FinalStatus "FAIL
    PRINT (SENTENCE [TEST-RUN-COMPLETE]
      (WORD "STATUS= "FAIL)
      (WORD "PASS= :Runner.PassCount)
      (WORD "FAIL= :Runner.FailCount)
      (WORD "ERROR= :Runner.ErrorCount)
      (WORD "TIMEOUT= :Runner.TimeoutCount)
      (WORD "MISSING= :Runner.MissingCount)
      (WORD "DUPLICATE= :Runner.DuplicateCount)
      (WORD "PARTIAL= :Runner.PartialCount)
      (WORD "CLEANUP= :Runner.CleanupCount)
      (WORD "TOTAL= :Runner.TotalCount))
  ]
END
```

This sample is not implementation-ready until the exact Logo parser syntax
for `AND`, `SENTENCE`, `WORD`, `LOCALMAKE`, and `RUNRESULT` is runtime-tested.

## Part 2: Native Timeout Design

### Decision

Use a native POSIX `timer_create(CLOCK_MONOTONIC, SIGEV_SIGNAL)` design only
for the native terminal build.

Reject `setitimer` and `alarm()` as the primary API:

- `setitimer` is obsolete in modern POSIX.
- `alarm` has one-second granularity and no timer identity.
- Both have weaker stale-generation and interaction boundaries.

### C interface sample

```c
typedef unsigned long long TimeoutGeneration;

typedef struct {
    TimeoutGeneration generation;
} TimeoutHandle;

TimeoutHandle timeout_arm(FIXNUM milliseconds, NODE *action);
void timeout_disarm(TimeoutHandle handle);
NODE *timeout_take_pending_action(void);
void timeout_shutdown(void);
```

`NODE *action` is a snapshot of `TIMEOUTACT`; it must be GC-rooted between
arm and consume.

### Signal handler sample

```c
static volatile sig_atomic_t timeout_pending;
static volatile sig_atomic_t timeout_armed;
static volatile sig_atomic_t timeout_generation;
static volatile sig_atomic_t timeout_pending_generation;

static void timeout_handler(int signo, siginfo_t *info, void *context)
{
    int saved_errno = errno;

    (void)signo;
    (void)context;

    if (info != NULL &&
        info->si_code == SI_TIMER &&
        timeout_armed) {
        if (info->si_value.sival_int ==
            (int)timeout_generation) {
            timeout_pending = 1;
            timeout_pending_generation =
                (volatile sig_atomic_t)timeout_generation;
        }
    }

    errno = saved_errno;
}
```

The signal handler must not call Logo allocators, `make_tree`, `valnode`,
`intern`, GC, `printf`, or `timer_settime`.

### Arm/disarm sample

```c
TimeoutHandle timeout_arm(FIXNUM milliseconds, NODE *action)
{
    TimeoutHandle handle = {0};

    /* Block timer delivery.
       Disarm/delete stale timer.
       Advance generation.
       Snapshot action in a GC root.
       Configure one-shot timer_settime.
       Arm and return handle. */

    return handle;
}

void timeout_disarm(TimeoutHandle handle)
{
    /* Block timer delivery.
       Match handle.generation.
       Delete timer.
       Clear pending/action.
       Advance generation if needed.
       Restore signal mask. */
}
```

Pseudo-comment sections are intentional: the exact timer-create and
signal-mask implementation requires runtime and source review.

### Evaluator sample

```c
NODE *eval_timeoutact = NIL;

/* In eval_sequence: */
if (RUNNING && timeout_pending) {
    eval_timeoutact = timeout_take_pending_action();

    if (eval_timeoutact != NIL) {
        make_tree(eval_timeoutact);
        if (NOT_THROWING && is_tree(eval_timeoutact)) {
            unev = append(tree__tree(eval_timeoutact), unev);
        }
    }
    eval_timeoutact = NIL;
}
```

`eval_timeoutact` must be marked in the GC root table.
`Timeoutact` must be interned once and read only in evaluator context.

### C-owned timeout wrapper proposal

```c
NODE *runwithtimeout(NODE *args)
{
    NODE *milliseconds_node = pos_int_arg(car(args));
    NODE *instructions = cadr(args);
    TimeoutHandle handle;

    if (!NOT_THROWING)
        return UNBOUND;

    handle = timeout_arm(getint(milliseconds_node),
                        runnable_arg(instructions));
    if (handle.generation == 0)
        return UNBOUND;

    /* Evaluate instructions through the existing evaluator continuation.
       Normal return, THROW, STOP, OUTPUT, and evaluator unwind must
       all call timeout_disarm(handle). */

    return UNBOUND;
}
```

This wrapper is preferable to standalone arm primitives because C owns cleanup
for normal and exceptional evaluator return.

### Logo usage

```logo
MAKE "TIMEOUTACT [THROW "Runner.Timeout]

RUNWITHTIMEOUT 1000 [RUN :OneTest]

CATCH "Runner.Timeout [
  RUNWITHTIMEOUT 1000 [RUN :OneTest]
]

MAKE "TIMEOUTACT []
```

Expected timeout semantics:

- Timeout marks pending state.
- `eval_sequence` reads one valid pending expiry.
- It prepends `THROW "Runner.Timeout`.
- `CATCH "Runner.Timeout` receives control.
- C scope cleanup disarms the timer independently of Logo catch.
- `TIMEOUTACT []` masks an unarmed action or removes the future action
  snapshot. It is not a timer-disarm primitive. An active
  `RUNWITHTIMEOUT` scope is canceled only by C-owned
  `timeout_disarm(handle)` cleanup.

### Platform guard

The native POSIX implementation should compile only under:

```c
#if !defined(HAVE_WX) && !defined(WIN32) && !defined(__EMSCRIPTEN__)
#if defined(HAVE_TIMER_CREATE) && defined(HAVE_TIMER_SETTIME) && \
    defined(HAVE_SIGACTION)
#define NATIVE_POSIX_TIMEOUT 1
#endif
#endif
```

Unsupported builds should not register the primitive.

## Part 3: Exit-Status Design

### Recommended design gate choice: optional status on `BYE`

```logo
BYE
BYE 7
BYE 255
```

Candidate primitive table:

```c
{"bye", 0, 1, 1, PREFIX_PRIORITY, lbye},
```

Native C candidate:

```c
NODE *lbye(NODE *args)
{
    FIXNUM status = 0;

    if (args != NIL) {
        NODE *value = pos_int_arg(args);

        if (!NOT_THROWING)
            return UNBOUND;

        status = getint(value);
        if (status < 0 || status > 255) {
            err_logo(BAD_DATA, value);
            return UNBOUND;
        }
    }

    prepare_to_exit(TRUE);
    if (ufun != NIL || loadstream != stdin)
        exit((int)status);

#ifdef HAVE_WX
    wx_leave_mainloop++;
    return UNBOUND;
#else
    exit((int)status);
    return UNBOUND;
#endif
}
```

### Status shell examples

```sh
printf 'BYE\n' | ./ucblogo -
printf 'status=%d\n' "$?"
```

```sh
printf 'BYE 7\n' | ./ucblogo -
printf 'status=%d\n' "$?"
```

Expected native status:

- `BYE`: 0
- `BYE 0`: 0
- `BYE 7`: 7
- `BYE 255`: 255
- negative, fraction, noninteger, or >255: Logo error, not process exit

Invalid status handling must be a design gate, not an implied shell
success/failure rule. Existing EOF calls `lbye(NIL)`, and an ordinary
top-level loop may then reach status 0 unless a separate process-failure
state is set. The implementation shall choose one of these explicit rules:

1. Invalid status is catchable as a Logo error and does not change process
   status by itself.
2. Invalid status sets a separate native process-failure status before
   falling through the existing EOF/main loop.
3. Invalid status is host-detected and returns failure without relying on
   Logo `BYE`.

The native runner should not infer success when a status argument is invalid
and no report sentinel is produced.

Design recommendation: choose Option 2. An invalid status or an uncaught
fatal test-runner error shall set a native failure state before EOF or main-loop
return. Bare EOF/BYE behavior remains status 0 only when no invalid status or
runner defect occurred. This requires a runtime gate and must not be inferred
from Logo error text alone.

### Alternative: `.EXIT status`

```logo
.EXIT 7
```

Candidate C registration:

```c
{".exit", 1, 1, 1, PREFIX_PRIORITY, lexit},
```

This has a cleaner one-purpose API but changes user-visible syntax and is not
needed for backward-compatible existing `BYE` calls.

### Recommendation

Prefer optional status on `BYE` for native terminal:

- Bare `BYE` remains status 0.
- Existing scripts remain source-compatible.
- The primitive table is one-optional-argument metadata.
- Invalid status can use existing `BAD_DATA`.
- It avoids introducing a second exit word.

Defer WX status propagation unless that behavior is separately approved.

## Part 4: Proposed ECR and Gate Choices

### Gate choice 1: Timeout primitive

Approve or reject:

- POSIX `RUNWITHTIMEOUT` special form.
- Standalone arm/disarm primitives.
- Pure-Logo `TIMEOUTACT []` cancellation.
- Native-only and outer watchdog fallback.

### Gate choice 2: Timeout ownership

Approve or reject:

- C-owned cleanup for normal/throw/stop/output paths.
- Host watchdog for blocking primitives.
- Signal and pending state in C.
- Logo catch of named `Runner.Timeout`.

### Gate choice 3: Exit API

Approve or reject:

- `BYE` optional status.
- `.EXIT status`.
- Status range 0..255.
- No WX status propagation in the first gate.

### Gate choice 4: Runner scope

Approve or reject:

- Machine-readable `TEST-RESULT` lines.
- Final `TEST-RUN-COMPLETE STATUS=...` sentinel.
- Host report-capture and process status only.
- Inventory and partial-run diagnostics in Logo.

## Implementation-Ready Acceptance for a Later Gate

No implementation begins until all choices are approved:

1. A focused native POSIX build and fixture proves delivery and cancellation.
2. GC/evaluator roots and catch/throw control are proven.
3. `BYE` status or `.EXIT` has native shell evidence.
4. Missing/empty/partial/malformed reports fail host validation.
5. Existing UnitTests remain runnable.
6. WX/Node/WASM behavior is unchanged.

## Residual Risks

- Live POSIX signal and timer behavior is unverified.
- `eval_sequence` delivery is not preemptive.
- GC and nested-CATCH behavior is unverified.
- `TIMEOUTACT []` and C cleanup both need exact C ownership.
- Native `BYE status` is not proof of WX or browser status.
- Proposed Logo syntax and string sentinel need runtime syntax validation.
- Host/CI remains the fallback for process crash and evaluator stall.

## Independent Review Corrections

The proposal was revised against the following findings:

1. Custom test throws are caught by an explicit `Runner.TestError` catch
   before normal `ERROR` normalization. Arbitrary unmatched throws require
   an evaluator-level catch-all or C-owned outer unwind; either form shall
   record ERROR and still reach cleanup and the final sentinel.
2. Timer generation is compared with `siginfo->si_value.sival_int` before
   setting pending state.
3. The consumed action is assigned to GC-rooted `eval_timeoutact` before
   `make_tree`; `timeout_action` remains rooted until consume/cancel.
4. `TIMEOUTACT []` masks future action delivery only. Active timer cleanup
   belongs to C-owned `RUNWITHTIMEOUT` scope or a separately approved handle API.
5. Invalid status, process EOF, and shell status are separately defined:
   invalid status cannot silently normalize to shell success.
6. Final Logo sentinel fields use `WORD "PASS= :count`-style word/number
   construction rather than passing list arguments to `WORD`.

## Independent Review HOLD Findings

The design remains unapproved for implementation because:

1. A timeout catch is not enough to classify a test correctly; catch-all
   behavior for arbitrary THROW tags is unspecified.
2. The counter example does not increment every status or cleanup state, and
   `Runner.TotalCount`/`Runner.RunNamed`/`Runner.RunDuplicate` are not fully
   maintained.
3. The final PASS/FAIL sentinel does not yet imply a process status.
4. Timer signal generation, active handle identity, stale-signal draining,
   nested scopes, and C-owned unwind ownership require a concrete runtime
   design and fixture.
5. Invalid status and EOF behavior need a selected native failure-state policy.
6. The proposed Logo, C, GC, and shell behavior all remain runtime-unverified.

No implementation shall proceed until these findings are resolved and a fresh
review explicitly approves the revised design.

## Upstream Maintainer Brief

- **Change:** add a Logo-owned unit-test runner with explicit test inventory,
  status records, counters, and completion sentinel.
- **Welcome:** reuse existing suite conventions and named-result behavior instead
  of maintaining an external Python/JS/AWK grader.
- **Scope:** native POSIX timeout/event support, optional exit status, and a
  host launch/watchdog boundary; preserve existing action and suite behavior.
- **Compatibility:** no browser, WX, Node, Windows/MSYS, external-language,
  or existing-action redesign is included in this gate.
- **Residual risk:** live timer, GC/evaluator, catch-all, nested unwind,
  invalid EOF/status, shell exit, and host watchdog behavior remain unverified.

## Requested Human Decisions

Please review and approve, revise, or reject:

1. Timeout mechanism: `RUNWITHTIMEOUT` versus standalone primitives.
2. Timeout platform scope: native POSIX now or host-only now.
3. Exit API: `BYE status` versus `.EXIT status`.
4. WX status: exclude now or require same gate.
5. Runner sentinel/status format.
6. Whether the 94-test inventory should be frozen as an expected run count.
