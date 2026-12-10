# Research Findings: Pure-Logo Unit Runner Contract and Code Samples

**Status:** Partial
**Researched:** 2026-12-10 (UTC)
**Question:** What concrete pure-Logo runner contract can preserve the existing UnitTests.lg convention while reporting suite/test inventory, pass/fail/error/timeout/partial/duplicate/missing outcomes and a final completion state?

**Scope and assumptions:** Read-only static research at submodule
`experiment/pure-logo-test-grader`, exact revision
`24cb7201928635cebcec4aee1833e1f5212e83a0`. Inspected the unit-suite
convention, suite inventory, Logo primitive help, C `CATCH`/`THROW`/`WAIT`/
`TIME`/`BYE` implementations, and exact repository status. No source, test,
documentation, build, runtime, branch, commit, push, or PR operation was
performed. Logo syntax was checked against repository definitions and
`get_help.py`; it was not executed.

**Evidence Identity Card**

- Repository identity: `n1ywb-1/ucblogo-copilot`
- Worktree path: `/home/jeff/ucblogo-copilot`
- Submodule branch/revision: `experiment/pure-logo-test-grader`
  / `24cb7201928635cebcec4aee1833e1f5212e83a0`
- Host HEAD at report time: `5f109b1fa74d83b018d54183320f064b32ae36df`
- Target scope: read-only unit runner and Logo-control research;
  report artifact only
- Artifact: `docs/research/pure-logo-unit-runner-design-2026-12-10.md`
- UTC timestamp: `2026-12-10T00:17:15Z`
- Approval state: N/A for Research stage; no implementation approval
- Linked NCR: N/A; no real source/test defect was found

## Key Findings

1. The existing framework has a suite registry, a test-list convention,
   `CATCH "Error`, individual pass/fail/error classification, and an
   end-of-run text marker.
2. The existing framework does **not** have pass/fail/error/timeout counters,
   duplicate/missing detection, a machine-unique completion sentinel,
   partial-suite detection, or a numeric final failure state.
3. `RUNRESULT`, `PROCEDUREP`, `NAMEP`, `CATCH`, `THROW`, `ERROR`, `TIME`, and
   `WAIT` provide enough current Logo surface to express the runner contract
   in a Logo-only sample.
4. A named timeout catch is expressible as `CATCH "Runner.Timeout` plus
   `THROW "Runner.Timeout "timeout`, but this revision has no timer primitive
   or `FINALLY` primitive that delivers or disarms such a timeout.
5. `BYE` remains zero-argument and exits with status 0 in native C. It cannot
   presently express suite failure to a shell or CI host.
6. The most defensible boundary is: Logo owns suite/test inventory and
   classification; C or the host owns deadline delivery, process watchdog,
   crash/signal capture, timeout disarm, report capture, final exit status,
   and CI verdict. This does not assume C changes are available.

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | Exact submodule branch and revision are `experiment/pure-logo-test-grader` / `24cb7201928635cebcec4aee1833e1f5212e83a0`; submodule and host are dirty with generated/untracked artifacts. | Direct observation | High; `git status` and `git rev-parse HEAD` at 2026-12-10 UTC. | `/home/jeff/ucblogo-copilot/ucblogo-code`; `/home/jeff/ucblogo-copilot` | Pins all static findings and prevents ref drift. |
| E2 | `Tests.All` is initialized empty and `InstallSuite` appends a pair; `RunTests` recursively executes test names and distinguishes success, error, and failure; `RunAll` executes every setup and prints “All tests completed.” | Documented fact | High; direct source trace. | `ucblogo-code/tests/UnitTests.lg:16-23,26-46,49-62` | Reuse the existing suite registry and setup convention, but replace the text-only completion behavior. |
| E3 | `PrepTest` sets `Success`/`Err`, catches `"Error`, evaluates test code, and maps true, false, and crashed/no-output behavior. | Documented fact | High; direct source trace. | `ucblogo-code/tests/UnitTests.lg:65-71` | The new runner can retain the same pass/fail/error categories with explicit counters and machine-readable records. |
| E4 | `InstallSuite` signature is `:SetupProc :SuiteName`, while calls pass the title first and setup second; storage deliberately places setup first and title last in the pair. | Documented fact | High; signature and call/load trace agree. | `UnitTests.lg:18-19,110-119`; suite calls at `UnitTests-Arithmetic.lg:9`, `UnitTests-Control.lg:9` | `Runner.RunAll` must read `FIRST ?` as setup and `LAST ?` as title. |
| E5 | Ten suites are loaded; active inventory is Arithmetic 18, Bitwise 6, Constructors 10, Files 5, Macros 3, Memory Manager 2, OOP 29, Predicates 8, Random 5, and Control 8, for 94 active tests. Arithmetic also has commented incomplete tests. | Direct observation | High for active list membership. | `UnitTests.lg:110-119`; suite `MAKE "Tests.*` lists in `ucblogo-code/tests/UnitTests-*.lg` | Gives a concrete inventory-size baseline and duplicate/missing test examples. |
| E6 | Suite setup procedures call `RunTests :Tests.<suite>` and the suite template codifies the convention. | Documented fact | High. | `UnitTests-Control.lg:16-32`; `_suite-template.lg:16-23,32-34` | A revised `RunTests` can add accounting without requiring suite setup procedure changes. |
| E7 | `CATCH` runs a list and terminates it on an equal tag `THROW`; with tag `ERROR`, interpreter errors become `THROW "ERROR`. | Documented fact | High. | `helpfiles/catch:1-18`; `coms.c:97-118`; `eval.c:1297-1333`; get_help evidence via [get_help.py](../../.github/skills/ucb-logo-help/scripts/get_help.py) | A timeout catch can use an arbitrary tag, but catchability is not evidence that timeout delivery exists. |
| E8 | `THROW` can carry a value; the matching `CATCH` outputs that value. It also exposes `THROW "SYSTEM` as an immediate process exit path. | Documented fact | High. | `helpfiles/throw:1-28`; `coms.c:97-107`; `main.c:301-309` | Timeout should require a dedicated tag and value, not overload `ERROR` or `SYSTEM`. |
| E9 | `RUNRESULT` returns `[]` for no output and a one-member list for one output. `PROCEDUREP` reports whether a name is a procedure. | Documented fact | High. | `helpfiles/runresult:1-10`; `helpfiles/procedurep:1-4`; `init.c:331-332,367` | Supports missing-procedure detection, no-output classification, and exactly-one-TRUE/FALSE validation. |
| E10 | `ERROR` returns a four-member description after a caught error and `[]` if no error was caught. | Documented fact | High. | `helpfiles/error:1-10`; `init.c:170-172` | The runner can separate ordinary result falsehood from caught interpreter errors. |
| E11 | `WAIT` only delays 60ths of a second or yields in WX; native implementation blocks/sleeps. `TIME` is elapsed wall time, not a deadline primitive. | Documented fact | High; no runtime needed for this negative capability statement. | `helpfiles/wait:1-6`; `coms.c:355-396,448-460`; `init.c:452,469` | Neither primitive is a per-test timeout or cancellation mechanism. |
| E12 | No `FINALLY`, `TIMEOUTACT`, `SIGALRM`, `setitimer`, or `alarm` implementation was found in the bounded C/Logo/test search. | Direct observation / negative evidence | High for the searched source scope, not exhaustive beyond that scope. | Bounded search of `ucblogo-code/**/*.{c,h,lg,texi}` at 24cb720 | Logo cannot disarm or guarantee cleanup of an absent C timer. |
| E13 | Native `BYE` is registered with zero inputs and `lbye` calls `exit(0)`; fatal C paths and `THROW "SYSTEM` are separate from test failure status. | Documented fact | High. | `init.c:125`; `coms.c:336-352`; `main.c:301-320` | A suite-failure exit code cannot be implemented as ordinary existing `BYE` behavior. |
| E14 | CATCH restores its continuation and matching THROW state, but there is no cleanup continuation equivalent to FINALLY. | Documented fact | High. | `eval.c:1297-1333`; `helpfiles/catch:1-18` | Cleanup must be explicit after caught timeout/error paths and may need C-owned timer disarm. |
| E15 | The repository-local `get_help.py` resolves helpfiles and returned syntax evidence for CATCH, THROW, RUNRESULT, PROCEDUREP, ERROR, WAIT, BYE, and result predicates. | Direct observation | High. | `.github/skills/ucb-logo-help/scripts/get_help.py:1-50`; matching `ucblogo-code/helpfiles/*` | Used as the syntax-help source for code samples. |

## Concrete Logo Runner Contract

### Inventory identity

- Existing suite identity is the setup procedure; human-readable suite title is
  also present in `Tests.All`.
- Existing test identity is the procedure name stored in each suite's
  `MAKE "Tests.<suite> [...]` list.
- A suite registration is duplicated if the setup procedure or title has
  appeared before.
- A test entry is duplicated if the same test name appears more than once,
  within one suite or across suites.
- A test entry is missing if `PROCEDUREP :TestName` is false.
- A suite setup is missing if `PROCEDUREP :SetupName` is false.
- A suite list is missing/partial if the setup throws before `RunTests`,
  or if `RunTests` cannot establish or complete its expected test count.

### Status and counter contract

Each inventory entry should be classified exactly once:

| Status | Rule |
| --- | --- |
| `PASS` | Exactly one result is returned and it is `TRUE`. |
| `FAIL` | Exactly one result is returned and it is `FALSE`. |
| `ERROR` | No result, multiple/malformed results, caught `ERROR`, missing procedure, or suite setup failure. |
| `TIMEOUT` | A timeout mechanism has delivered the dedicated `Runner.Timeout` throw before test completion. |
| `MISSING` | Suite setup or test procedure is absent from the workspace. |
| `DUPLICATE` | Suite registration or test inventory entry is repeated. |
| `PARTIAL` | Suite setup ends or throws before all expected test entries are attempted. |

Keep separate counters for `PASS`, `FAIL`, `ERROR`, `TIMEOUT`, `MISSING`,
`DUPLICATE`, `PARTIAL`, and optionally `CLEANUP`. `TOTAL` is the number of
test inventory entries seen, so duplicate/missing entries are included once
for every list entry. `FinalStatus` is `PASS` only when every counter except
`PASS` and `TOTAL` is zero and no suite/setup partial state exists.

### Result text and sentinel

Use one stable machine-readable line per test and suite anomaly:

```text
TEST-RESULT <suite-setup-procedure> <test-procedure> PASS
SUITE-MISSING <suite-setup-procedure> <suite-title>
SUITE-DUPLICATE <suite-setup-procedure> <suite-title>
SUITE-PARTIAL <suite-setup-procedure> <title> SEEN=<n> EXPECTED=<n>
TEST-RUN-COMPLETE STATUS=<PASS|FAIL> PASS=<n> FAIL=<n> ERROR=<n> TIMEOUT=<n> MISSING=<n> DUPLICATE=<n> PARTIAL=<n> CLEANUP=<n> TOTAL=<n>
```

The final sentinel is the only authoritative Logo completion marker. A host
must also detect process death, timeout, malformed report, missing sentinel,
and any log that ends before the sentinel. `PRINT` output is not itself an exit
status.

### Representative Logo procedures

```logo
to Tests.Sample.Pass
  OUTPUT "TRUE
end

to Tests.Sample.Fail
  OUTPUT "FALSE
end

to Tests.Sample.Timeout
  MAKE "Tests.Sample.Resource "open
  THROW "Runner.Timeout "timeout
end

to Tests.Sample.Timeout.Cleanup
  MAKE "Tests.Sample.Resource "closed
end
```

`Tests.Sample.Timeout` is a delivery-fixture representative, not a proof that
a wall-clock timer exists: a future C/host mechanism would need to execute
the equivalent named THROW. Cleanup remains explicit because CATCH/THROW does
not provide FINALLY.

### Proposed runner implementation shape

The following sample uses only primitives present in the current source:

```logo
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;; Pure-Logo runner contract sample
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

to Runner.Reset
  MAKE "Runner.PassCount 0
  MAKE "Runner.FailCount 0
  MAKE "Runner.ErrorCount 0
  MAKE "Runner.TimeoutCount 0
  MAKE "Runner.MissingCount 0
  MAKE "Runner.DuplicateCount 0
  MAKE "Runner.PartialCount 0
  MAKE "Runner.CleanupCount 0
  MAKE "Runner.TotalCount 0
  MAKE "Runner.FinalStatus "PASS
  MAKE "Runner.SeenSuites []
  MAKE "Runner.SeenSetups []
  MAKE "Runner.SeenTests []
end

to Runner.SetFailed
  MAKE "Runner.FinalStatus "FAIL
end

to Runner.RecordStatus :Status
  IF EQUALP :Status "PASS [MAKE "Runner.PassCount :Runner.PassCount + 1]
  IF EQUALP :Status "FAIL [MAKE "Runner.FailCount :Runner.FailCount + 1]
  IF EQUALP :Status "ERROR [MAKE "Runner.ErrorCount :Runner.ErrorCount + 1]
  IF EQUALP :Status "TIMEOUT [MAKE "Runner.TimeoutCount :Runner.TimeoutCount + 1]
  IF EQUALP :Status "MISSING [MAKE "Runner.MissingCount :Runner.MissingCount + 1]
  IF EQUALP :Status "DUPLICATE [MAKE "Runner.DuplicateCount :Runner.DuplicateCount + 1]
  IFELSE EQUALP :Status "PASS [] [Runner.SetFailed]
  PRINT (SENTENCE [TEST-RESULT] :Runner.SuiteSetupName :Runner.TestName :Status)
end

to Runner.CleanupTest :TestName
  MAKE "Runner.CleanupName (WORD :TestName ".Cleanup)
  MAKE "Runner.CleanupFailed "FALSE

  IFELSE PROCEDUREP :Runner.CleanupName
    [CATCH "ERROR [RUN (LIST :Runner.CleanupName)]
     MAKE "Runner.CleanupError ERROR
     IFELSE EMPTYP :Runner.CleanupError [] [
       MAKE "Runner.CleanupFailed "TRUE
       MAKE "Runner.CleanupCount :Runner.CleanupCount + 1
       MAKE "Runner.ErrorCount :Runner.ErrorCount + 1
       Runner.SetFailed
       PRINT (SENTENCE [CLEANUP-ERROR] :Runner.SuiteSetupName :TestName)]]
    []
end

to Runner.ExecuteOne :TestName
  MAKE "Runner.Results []
  MAKE "Runner.TimeoutResults ~
    RUNRESULT [
      CATCH "Runner.Timeout [
        CATCH "ERROR [
          MAKE "Runner.Results RUNRESULT (LIST :TestName)
        ]
      ]
    ]

  MAKE "Runner.TestError ERROR
  Runner.CleanupTest :TestName
  MAKE "Runner.Status "ERROR

  IF NOT EMPTYP :Runner.TimeoutResults [IF EQUALP (FIRST :Runner.TimeoutResults) "timeout [MAKE "Runner.Status "TIMEOUT]]
  IF AND [EMPTYP :Runner.TimeoutResults] [NOT EMPTYP :Runner.TestError] [MAKE "Runner.Status "ERROR]
  IF AND [EMPTYP :Runner.TimeoutResults] [EMPTYP :Runner.TestError] [NOT EMPTYP :Runner.Results] [(EQUALP (COUNT :Runner.Results) 1)]
    [IF EQUALP (FIRST :Runner.Results) "TRUE [MAKE "Runner.Status "PASS]
     IF EQUALP (FIRST :Runner.Results) "FALSE [MAKE "Runner.Status "FAIL]]
  Runner.RecordStatus :Runner.Status
end

to Runner.RunOne :TestName
  MAKE "Runner.TestName :TestName
  MAKE "Runner.TotalCount :Runner.TotalCount + 1
  MAKE "Runner.SuiteSeen :Runner.SuiteSeen + 1

  IFELSE MEMBERP :TestName :Runner.SeenTests
    [MAKE "Runner.DuplicateCount :Runner.DuplicateCount + 1
     Runner.SetFailed
     Runner.RecordStatus "DUPLICATE]
    [MAKE "Runner.SeenTests ~
       LPUT :TestName :Runner.SeenTests
     IFELSE PROCEDUREP :TestName
       [Runner.ExecuteOne :TestName]
       [MAKE "Runner.MissingCount :Runner.MissingCount + 1
        Runner.SetFailed
        Runner.RecordStatus "MISSING]]
end

;; Replace the existing RunTests body with this function.
to RunTests :Tests
  MAKE "Runner.SuiteExpected COUNT :Tests
  MAKE "Runner.SuiteSeen 0
  MAKE "Runner.SuiteCompleted "FALSE
  FOREACH :Tests [Runner.RunOne ?]
  MAKE "Runner.SuiteCompleted "TRUE
end

to Runner.FinishSuite
  IFELSE EQUALP :Runner.SuiteCompleted "TRUE
    [IF NOT (EQUALP :Runner.SuiteSeen :Runner.SuiteExpected)
      [MAKE "Runner.PartialCount :Runner.PartialCount + 1
       Runner.SetFailed
       PRINT (SENTENCE [SUITE-PARTIAL] :Runner.SuiteSetupName :Runner.SuiteTitle
                       (WORD "SEEN= :Runner.SuiteSeen)
                       (WORD "EXPECTED= :Runner.SuiteExpected))]]
    [MAKE "Runner.PartialCount :Runner.PartialCount + 1
     Runner.SetFailed
     PRINT (SENTENCE [SUITE-PARTIAL] :Runner.SuiteSetupName :Runner.SuiteTitle [SETUP-DID-NOT-COMPLETE])]
end

to Runner.RunSuite :SuitePair
  LOCALMAKE "SuiteSetupProc FIRST :SuitePair
  LOCALMAKE "SuiteTitle LAST :SuitePair
  LOCALMAKE "SetupName FIRST :SuiteSetupProc

  MAKE "Runner.SuiteTitle :SuiteTitle
  MAKE "Runner.SuiteSetupName :SetupName
  MAKE "Runner.SuiteExpected -1
  MAKE "Runner.SuiteSeen 0
  MAKE "Runner.SuiteCompleted "FALSE

  IFELSE PROCEDUREP :SetupName
    [CATCH "ERROR [RUN :SuiteSetupProc]
     MAKE "Runner.SuiteError ERROR
     IFELSE EMPTYP :Runner.SuiteError
       [Runner.FinishSuite]
       [MAKE "Runner.ErrorCount :Runner.ErrorCount + 1
        MAKE "Runner.PartialCount :Runner.PartialCount + 1
        Runner.SetFailed
        PRINT (SENTENCE [SUITE-ERROR]
                        :SetupName
                        :SuiteTitle)
        Runner.FinishSuite]]
    [MAKE "Runner.MissingCount :Runner.MissingCount + 1
     Runner.SetFailed
     PRINT (SENTENCE [SUITE-MISSING]
                     :SetupName
                     :SuiteTitle)]
end

to Runner.RunAll
  Runner.Reset
  PRINT [--------------------------]
  PRINT [ Berkeley Logo Unit Tests]
  PRINT [--------------------------]

  IFELSE NAMEP "Tests.All
    [FOREACH :Tests.All [
       LOCALMAKE "SuitePair ?
       LOCALMAKE "SuiteSetupProc FIRST :SuitePair
       LOCALMAKE "SuiteTitle LAST :SuitePair
       LOCALMAKE "SetupName FIRST :SuiteSetupProc

       MAKE "SuiteDuplicate "FALSE
       IF MEMBERP :SuiteTitle :Runner.SeenSuites [MAKE "SuiteDuplicate "TRUE]
       IF MEMBERP :SetupName :Runner.SeenSetups [MAKE "SuiteDuplicate "TRUE]

       MAKE "Runner.SeenSuites ~
         LPUT :SuiteTitle :Runner.SeenSuites
       MAKE "Runner.SeenSetups ~
         LPUT :SetupName :Runner.SeenSetups

       IFELSE :SuiteDuplicate
         [MAKE "Runner.DuplicateCount
           :Runner.DuplicateCount + 1
          Runner.SetFailed
          PRINT (SENTENCE [SUITE-DUPLICATE]
                          :SetupName
                          :SuiteTitle)]
         [Runner.RunSuite :SuitePair]
     ]]
    [MAKE "Runner.MissingCount :Runner.MissingCount + 1
     Runner.SetFailed
     PRINT [SUITE-INVENTORY-MISSING Tests.All]]

  Runner.Finish
end

to Runner.Finish
  PRINT (SENTENCE [TEST-RUN-COMPLETE]
                  (WORD "STATUS= :Runner.FinalStatus)
                  (WORD "PASS= :Runner.PassCount)
                  (WORD "FAIL= :Runner.FailCount)
                  (WORD "ERROR= :Runner.ErrorCount)
                  (WORD "TIMEOUT= :Runner.TimeoutCount)
                  (WORD "MISSING= :Runner.MissingCount)
                  (WORD "DUPLICATE= :Runner.DuplicateCount)
                  (WORD "PARTIAL= :Runner.PartialCount)
                  (WORD "CLEANUP= :Runner.CleanupCount)
                  (WORD "TOTAL= :Runner.TotalCount))
end
```

The sample intentionally does not call `BYE`: native `BYE` has no failure status
path and the final sentinel is owned by Logo while process/result transport
remains with the host.

## Timeout, Cleanup, and Partial-Suite Semantics

- A real timeout implementation should deliver exactly one named THROW in
  evaluator context or by an existing safe deferred-action mechanism.
- The catch should carry a value (`"timeout`) so `RUNRESULT` can distinguish
  timeout delivery from a normal empty catch.
- C or the host should own arm/disarm/cancel. Logo cleanup cannot guarantee
  timer cancellation after an unmatched throw or process interruption.
- Timeout cleanup code should run after the matching CATCH. Nested CATCH is
  shown in the sample, but no FINALLY primitive means cleanup is not
  universally guaranteed for `THROW "SYSTEM`, process death, or C-level
  stalls.
- `WAIT` is unsuitable for a deadline: it is delay/yield behavior and native
  implementations block. `TIME` can measure elapsed wall time but cannot
  preempt a test or deliver an action.
- A suite setup that throws before `RunTests`, returns without it, or returns
  before an expected test count is reached is `PARTIAL`; it is not silently
  accepted as a passing suite.
- Duplicate suite/test entries are reported and, in the sample, not executed
  again. The exact handling of duplicate setup entries versus duplicate test
  procedures should remain an explicit contract decision.

## Options and Trade-offs

| Option | Logo-side scope | C/host-side scope | Main trade-off |
| --- | --- | --- | --- |
| A. Logo runner plus host watchdog | Inventory, counters, named catches, result text, sentinel, final Logo state | Process launch, OS timeout/crash/signal detection, capture/parse, CI status | Lowest interpreter change and strongest separation; timeout catch only exists as a result of host/C delivery. |
| B. Logo runner plus C timer/action delivery | Named timeout catch and cleanup conventions; existing suite logic | Timer arm/disarm, safe deferred event, evaluator dispatch, optional status carrier | Enables individual timeout classification, but needs platform/C validation and host fallback for blocking C calls. |
| C. Host-only runner/grader | Minimal suite changes, unchanged text/status emission | Launch/watchdog, all classification, report parsing, crash/signal handling, exit status | Robust process-level control, but no Logo catch or per-test timeout cleanup. |

## Conflicts and Counterevidence

- CATCH/THROW can robustly catch a named timeout at static control-flow level;
  this does not prove there is a timer to deliver one or that cleanup is
  guaranteed after every exit path.
- RUNRESULT is useful for exact-output checks, but it cannot by itself classify
  a process crash, OS signal, host timeout, or no-completion state.
- Existing suite convention already contains `Ok`, `Failed`, `Error`, and a
  completion sentence. Those terms are evidence of a useful runner, not proof
  that external parsing or process exit-status handling can be omitted.
- `TIME` and `WAIT` may support elapsed measurement or cooperative waiting,
  but both are counterexamples to using Logo delay code as a preemptive
  per-test timeout.

## Constraints and Dependencies

- No C primitive change is assumed by this report.
- Existing `BYE` behavior must remain status 0 until separate C/GUI status
  semantics are designed.
- Any timeout mechanism must distinguish normal test result from catch result
  and must be armable/disarmable independently of Logo catch cleanup.
- Host watchdogs remain necessary for blocked C primitives or process death
  that never reach evaluator/CATCH code.
- Suite tests that return more than one value or no value must be `ERROR`
  rather than `PASS` or `FAIL`.
- Duplicate/missing/partial states must fail the final Logo state even if the
  existing pass count is otherwise high.
- Browser/WASM, terminal, and WX behavior are not runtime-validated in this
  pass.

## Unknowns and Unverified Items

1. How and whether a C timer can be delivered safely across native terminal,
   WX, Node/WASM, and browser targets.
2. Whether timeout catch and cleanup behavior can cover blocking C primitives
   or only evaluator sequence boundaries.
3. Whether suite setup can expose an explicit test inventory instead of relying
   on `RunTests` observing a suite list.
4. Whether duplicate suite registration is keyed by setup procedure, title,
   or an explicit suite ID.
5. Whether cleanup failure should keep a timeout status, become `ERROR`, or
   produce both counters and a separate cleanup record.
6. Syntax was statically checked but no Logo procedure was executed because the
   task prohibited builds and tests.

## Search Coverage and Limitations

Searched repository C/Logo/test/help sources for `CATCH`, `THROW`, `RUN`,
`RUNRESULT`, `PROCEDUREP`, `DEFINEDP`, `ERROR`, `WAIT`, `TIME`, `BYE`, timer
APIs, timeout actions, FINALLY, and suite registration/inventory. Used
`get_help.py` for primitive syntax. Searched two focused passes after the first
source trace: both found no existing timeout/FINALLY implementation. The report
does not claim exhaustive source coverage outside the bounded submodule search
and did not use external web sources.

## Planning Handoff

Decision questions:
- Should the first implementation preserve the existing `Tests.All`/suite
  setup convention or add explicit suite/test inventory records?
- Is timeout catchability a requirement, or is host-only global timeout
  sufficient for the approved runner contract?
- Which text format is authoritative for external parsing: the proposed
  stable individual lines plus sentinel, or a suite-specific report?
- How should cleanup failure interact with timeout and error counters?
- Which targets require live syntax/runtime validation?

Verified constraints:
- The existing suite convention has 10 suites and 94 active test names.
- CATCH/THROW/RUNRESULT/PROCEDUREP/ERROR provide the current pure-Logo primitives
  needed for result and inventory classification.
- There is no existing timeout timer or FINALLY behavior.
- Existing `BYE` cannot carry suite failure status.
- The host or C layer remains necessary for process-level watchdog/crash/status
  behavior.

Main risks:
- A machine-readable sentinel can still be mistaken for a pass unless the host
  verifies process completion and the sentinel identity.
- CATCH does not guarantee cleanup after unmatched throws or process death.
- Counting suite setup errors as test errors can distort pass/fail/error ratios
  unless suite-level and test-level counters remain separate.
- Runtime behavior of named timeout THROW and nested CATCH is unverified.

No canonical NCR issue is warranted: no real escaping source defect was found;
the missing counters, sentinel validation, timeout action, and exit-status
surface are proposal gaps rather than established defects.

## Upstream Maintainer Brief Candidate

- **Logo need:** Add a portable runner contract for existing pure-Logo suites,
  with explicit test/suite inventory, individual statuses, pass/fail/error/
  timeout counters, duplicate/missing/partial detection, and a final sentinel.
- **Why upstream may welcome it:** It reuses the suite registry and
  CATCH/RUNRESULT conventions already in the unit framework and makes suite
  results easier to consume on native and WASM targets.
- **Compatibility boundary:** Preserve existing suite setup and test list
  conventions; do not change normal `BYE`, add timeout timers, or assume
  numeric exit status as part of a Logo-only change.
- **Evidence still needed:** Live syntax/result execution, target-specific
  timeout delivery and cleanup behavior, and host/process-status validation.
- **Residual risk:** The Logo runner is not a complete CI grader: process
  crashes, OS signals, launch/deadline detection, report capture, and
  process exit status remain outside Logo.

## Sources

- `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests.lg`
- `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests-Arithmetic.lg`
- `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests-Bitwise.lg`
- `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests-Constructors.lg`
- `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests-Files.lg`
- `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests-Macros.lg`
- `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests-MemMgr.lg`
- `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests-OOP.lg`
- `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests-Predicates.lg`
- `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests-Random.lg`
- `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests-Control.lg`
- `/home/jeff/ucblogo-copilot/ucblogo-code/tests/_suite-template.lg`
- `/home/jeff/ucblogo-copilot/ucblogo-code/coms.c`
- `/home/jeff/ucblogo-copilot/ucblogo-code/eval.c`
- `/home/jeff/ucblogo-copilot/ucblogo-code/init.c`
- `/home/jeff/ucblogo-copilot/ucblogo-code/main.c`
- `/home/jeff/ucblogo-copilot/ucblogo-code/helpfiles/catch`
- `/home/jeff/ucblogo-copilot/ucblogo-code/helpfiles/throw`
- `/home/jeff/ucblogo-copilot/ucblogo-code/helpfiles/runresult`
- `/home/jeff/ucblogo-copilot/ucblogo-code/helpfiles/procedurep`
- `/home/jeff/ucblogo-copilot/ucblogo-code/helpfiles/error`
- `/home/jeff/ucblogo-copilot/ucblogo-code/helpfiles/wait`
- `/home/jeff/ucblogo-copilot/ucblogo-code/helpfiles/bye`
- `/home/jeff/ucblogo-copilot/.github/skills/ucb-logo-help/scripts/get_help.py`
