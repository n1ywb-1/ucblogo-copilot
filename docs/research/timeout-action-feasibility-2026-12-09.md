# Research Findings: Timeout Delivery Through Existing Logo Actions

**Status:** Partial
**Researched:** 2026-12-09 (UTC)
**Question:** At exact revision `24cb7201928635cebcec4aee1833e1f5212e83a0`, can a timeout be delivered through an existing Logo action/event mechanism, and what C surface would be required?

**Scope and assumptions:** Read-only static and Git-history research only. The inspected repository is
`/home/jeff/ucblogo-copilot/ucblogo-code`, on
`experiment/pure-logo-test-grader`, with exact HEAD
`24cb7201928635cebcec4aee1833e1f5212e83a0`. Allowed evidence is the C/Logo sources, init/action tables,
evaluator, signal code, main/exit code, existing unit tests, and the already-tied host draft/research
documents. No source/test edit, build, test, branch/worktree mutation, network operation, push, or PR
was performed.

## Key Findings

1. **The existing action mechanism can prepend a Logo runlist at evaluator sequence boundaries.** The
   action variables `BUTTONACT` and `KEYACT` are interned in
   `/home/jeff/ucblogo-copilot/ucblogo-code/init.c:772-774`. Mouse and key handlers read those
   variables: when the evaluator is active they save the runlist in `eval_buttonact`;
   `/home/jeff/ucblogo-copilot/ucblogo-code/main.c:107-164`. `eval_buttonact` is then prepended to
   `unev` in `eval_sequence` and cleared after the runlist is treeified;
   `/home/jeff/ucblogo-copilot/ucblogo-code/eval.c:883-895`. The sequence loop returns to
   `eval_sequence` before the next expression
   (`/home/jeff/ucblogo-copilot/ucblogo-code/eval.c:1157-1160`).
2. **The slot is a one-item deferred action, not a general event queue.** Repeated mouse/key events
   overwrite the same `NODE *eval_buttonact` pointer, and the pointer is marked only for GC;
   `/home/jeff/ucblogo-copilot/ucblogo-code/eval.c:35`,
   `/home/jeff/ucblogo-copilot/ucblogo-code/mem.c:542-547`. There is no timeout event structure or
   named generic action dispatcher at this revision.
3. **`TIMEOUTACT` is feasible as an ordinary Logo variable, but this revision does not implement it.**
   `MAKE` interns a variable name and writes its value
   (`/home/jeff/ucblogo-copilot/ucblogo-code/wrksp.c:601-612`);
   `valnode__caseobj` and `setvalnode__caseobj` access that binding
   (`/home/jeff/ucblogo-copilot/ucblogo-code/logo.h:403-407`). However, no `TIMEOUTACT`,
   `Timeoutact`, or timeout primitive was found in the C/Logo/test sources. A safe C design would mark
   a pending timeout and have the evaluator read or validate `TIMEOUTACT`; a signal handler should not
   allocate, intern, or manipulate Logo objects directly.
4. **There is limited asynchronous deferral, but no reusable general event queue.** `SIGINT`,
   `SIGQUIT`, mouse, and key paths are separate mechanisms:
   `/home/jeff/ucblogo-copilot/ucblogo-code/main.c:64-164`. `inside_gc`/`in_eval_save` are set so
   interruptions can be remembered in `int_during_gc`, then replayed by `delayed_int`;
   `/home/jeff/ucblogo-copilot/ucblogo-code/eval.c:291-318`,
   `/home/jeff/ucblogo-copilot/ucblogo-code/main.c:170-184`,
   `/home/jeff/ucblogo-copilot/ucblogo-code/mem.c:228-242`. That mechanism supports only stop/pause
   and mouse/key codes (array entries 1-4), not timeout.
5. **WX has a UI event pump, not a timer/action queue.** `LogoEventManager::ProcessEvents` drains
   `Pending()` events and yields for UI processing
   (`/home/jeff/ucblogo-copilot/ucblogo-code/wxTerminal.cpp:270-300`), while key and mouse callbacks
   separately invoke `do_keyact` or `mouse_down`
   (`/home/jeff/ucblogo-copilot/ucblogo-code/wxTerminal.cpp:1152-1198`,
   `/home/jeff/ucblogo-copilot/ucblogo-code/wxTurtleGraphics.cpp:474-509`). This is a separate event
   transport and does not establish a one-shot timeout primitive.
6. **No signal timer or preemptive per-test timer exists in the C/Logo sources.** Searches found no
   `SIGALRM`, `setitimer`, `alarm()`, `timer_settime`, or poll/select timer implementation. `WAIT`
   sleeps for a Logo 60th-second count and only flushes/yields; it does not arm or cancel a deadline
   (`/home/jeff/ucblogo-copilot/ucblogo-code/coms.c:355-396`,
   `/home/jeff/ucblogo-copilot/ucblogo-code/docs/ucblogo.texi:6468-6478`). WX `WAIT` yields through
   `wxLogoSleep`, but breaks on UI stop or `eval_buttonact`; it is not a deadline primitive
   (`/home/jeff/ucblogo-copilot/ucblogo-code/wxMain.cpp:88-104`). The native implementation uses
   blocking `sleep`/`usleep`, so it cannot itself deliver a timeout action.
7. **CATCH can catch the timeout THROW exactly, but there is no FINALLY equivalent.** `THROW` sets
   `stopping_flag=THROWING` and `throw_node` for named tags
   (`/home/jeff/ucblogo-copilot/ucblogo-code/coms.c:97-107`), and `CATCH` establishes a continuation
   (`/home/jeff/ucblogo-copilot/ucblogo-code/coms.c:116-118`). `catch_followup` restores saved evaluator
   state and, for a matching tag, clears `throw_node` and resets `stopping_flag` to running
   (`/home/jeff/ucblogo-copilot/ucblogo-code/eval.c:1297-1336`). The Logo manual states that CATCH
   terminates a runlist on a matching throw
   (`/home/jeff/ucblogo-copilot/ucblogo-code/helpfiles/catch`,
   `/home/jeff/ucblogo-copilot/ucblogo-code/docs/ucblogo.texi:6348-6365`). No FINALLY primitive or
   FINALLY/CATCH cleanup test was found. Existing unit tests use CATCH for ordinary `Error` cases, but
   have no explicit `THROW "TIMEOUT`, action, or action-cancellation test
   (`/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests.lg:65-71`,
   `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests-Macros.lg:73-91`).
8. **CATCH cannot by itself guarantee cleanup of a pending timeout timer or action.** Matching
   `THROW "TIMEOUT` recovers the evaluator throw state, but it does not disarm a C timer or clear
   `TIMEOUTACT` in the catch implementation. If a test throws another tag, exits through `THROW
   "SYSTEM", or falls through a mismatched STOP/OUTPUT path, subsequent cleanup code is not guaranteed
   to run. The C timer/action owner would therefore need disarm and cancellation ownership
   independent of Logo `CATCH` success.
9. **BYE currently has no numeric argument and always exits status 0 on native paths.** Primitive
   registration is `{0,0,0}`, and `lbye` ignores `args` and calls `exit(0)`
   (`/home/jeff/ucblogo-copilot/ucblogo-code/init.c:125`,
   `/home/jeff/ucblogo-copilot/ucblogo-code/coms.c:336-352`). A numeric exit-code argument is
   compatible in shape with existing optional primitives such as `CONTINUE`, `SAVE`, `HELP`, and
   `CO`, whose min/def/max fields use `OK_NO_ARG`
   (`/home/jeff/ucblogo-copilot/ucblogo-code/init.c:135-137,206,369`). Existing `pos_int_arg`
   validates a nonnegative integer and Logo reports bad data for invalid input
   (`/home/jeff/ucblogo-copilot/ucblogo-code/coms.c:237-263`).
10. **The BYE surface requires a status carrier and has WX-specific incompatibility.** Native
    `prepare_to_exit`/`lbye` and the terminal main loop are hard-coded to status 0
    (`/home/jeff/ucblogo-copilot/ucblogo-code/coms.c:316-352`,
    `/home/jeff/ucblogo-copilot/ucblogo-code/main.c:317-320`). Unrecoverable/fatal C errors exit 1
    (`/home/jeff/ucblogo-copilot/ucblogo-code/error.c:108-116`), while `THROW "SYSTEM"` leaves the
    main loop and also reaches the status-0 terminal exit
    (`/home/jeff/ucblogo-copilot/ucblogo-code/main.c:300-320`).
    In WX, `prepare_to_exit` calls `wxLogoExit(0)`, and `wxLogoExit` is currently a no-op
    (`/home/jeff/ucblogo-copilot/ucblogo-code/coms.c:316-322`,
    `/home/jeff/ucblogo-copilot/ucblogo-code/wxMain.cpp:68-69`); `lbye` closes the GUI main loop
    instead of exiting a process through `lbye` itself
    (`/home/jeff/ucblogo-copilot/ucblogo-code/coms.c:346-352`,
    `/home/jeff/ucblogo-copilot/ucblogo-code/main.c:296-299,317-320`).
11. **Static evidence supports a narrowly scoped C integration, but not runtime safety.** The smallest
    justified C surface is:
    - a C-owned one-shot timer arm/disarm API;
    - an async-signal-safe pending/marked event state;
    - evaluator consumption of the pending state and dispatch of `TIMEOUTACT`;
    - and, separately, an optional numeric exit-code path for `BYE`.

    No implementation is established by this report. The event must not call Logo code or GC allocation
    in the signal/callback context.

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | Exact revision/branch/worktree are `24cb7201928635cebcec4aee1833e1f5212e83a0`, `experiment/pure-logo-test-grader`, no worktree changes. | Direct observation | High; `git rev-parse`, `git status`, and HEAD log on 2026-12-09 UTC. | `/home/jeff/ucblogo-copilot/ucblogo-code`; Git HEAD and status | Binds all findings to the card; later refs/revisions invalidate comparisons. |
| E2 | Existing action names are interned and mouse/key handlers defer runlists to `eval_buttonact`. | Documented fact | High; source and line traces agree. | `init.c:772-774`; `main.c:107-164`; `eval.c:35,883-895`; `mem.c:542-547` | Existing mechanism is reusable only by small generalization/timeout-specific dispatch, not a ready-made timeout API. |
| E3 | `eval_sequence` prepends and clears a deferred action before expression evaluation. | Documented fact | High; direct control-flow trace. | `eval.c:883-895,1157-1160` | Timeout delivery can occur at an evaluator sequence boundary, but not inside a blocking C primitive or instruction. |
| E4 | `MAKE` interns and writes ordinary Logo variables; `valnode__caseobj` reads bindings. | Documented fact | High. | `wrksp.c:601-612`; `logo.h:403-407` | `TIMEOUTACT` can be a normal Logo variable if explicitly interned or looked up safely in evaluator context. |
| E5 | Existing `SIGINT`/`SIGQUIT` and GC/evaluator deferral structures do not provide a timeout event. | Direct observation | High for source coverage; no live runtime. | `main.c:64-104,170-184`; `eval.c:291-318`; `mem.c:228-242` | Reuse the deferral principle only with async-signal-safe marking; do not call existing stop/pause handlers from SIGALRM. |
| E6 | WX has an application event pump and mouse/key callbacks, but no timer queue or timer primitive. | Documented fact | High. | `wxTerminal.cpp:270-300,1152-1198`; `wxTurtleGraphics.cpp:474-509` | A WX implementation may need a backend adapter; existing WX UI events cannot prove timer safety. |
| E7 | No SIGALRM/setitimer/alarm/timer queue or timeout primitive exists at the exact revision. | Direct observation / negative evidence | High for bounded source search, Medium for runtime portability. | Bounded search of `ucblogo-code/**/*.{c,h,cpp,lg,texi,txt}` terms for timer/signal names; no match for a reusable timeout. | Per-test timer ownership must be added or remain host-owned. |
| E8 | `WAIT` is delay/yield behavior, not preemption or arming. Native builds block; WX yields and breaks on action. | Documented fact | High. | `coms.c:355-396`; `wxMain.cpp:88-104`; `ucblogo.texi:6468-6478` | `WAIT/TIME` is not sufficient evidence for a per-test timeout. |
| E9 | Named THROW and CATCH set/restore throw state through catch continuation. | Documented fact | High. | `coms.c:97-118`; `eval.c:1297-1336`; `helpfiles/catch` | Matching `THROW "TIMEOUT` can be caught, but it is not cleanup/finally. |
| E10 | No FINALLY primitive, TIMEOUTACT, timeout catch test, or action-cancellation test exists. | Direct observation / negative evidence | High for exact source/test tree; no runtime. | Bounded grep of `ucblogo-code` C/Logo/tests for FINALLY/TIMEOUTACT/THROW; unit tests `UnitTests.lg:65-71`, `UnitTests-Macros.lg:73-91` | A Logo-only wrapper cannot be guaranteed to clear C state on every THROW/control path. |
| E11 | BYE is registered with zero inputs and native implementation calls `exit(0)`; fatal C paths use 1. | Documented fact | High. | `init.c:125`; `coms.c:336-352`; `main.c:317-320`; `error.c:108-116` | Optional status needs an exit-status carrier and WX/non-WX handling; status 1 for a fatal error is distinct from a test runner. |
| E12 | `pos_int_arg` validates nonnegative integers, and optional primitive arity uses `OK_NO_ARG`. | Documented fact | High. | `coms.c:237-263`; `init.c:135-137,206,369` | A BYE numeric argument is technically compatible in input shape, but OS status range and WX behavior remain unresolved. |
| E13 | WX `wxLogoExit` is a no-op and `lbye` only increments the WX main-loop exit flag. | Documented fact | High. | `wxMain.cpp:68-69`; `coms.c:316-322,346-352`; `main.c:296-299,317-320` | Terminal status and GUI status cannot be assumed equivalent. |
| E14 | The tied host draft identifies an outer host watchdog as necessary and host-only for launch/watchdog/status. | Documented fact | High for draft text, not runtime evidence. | `docs/plans/pure-logo-unit-test-grader-draft.md` Timeout and Host Runner sections | The C timeout should be discriminating, but the host watchdog remains the fallback for blocked/long C primitives. |

## Options and Trade-offs

| Option | Logo-side behavior | C/host behavior | Main trade-off |
| --- | --- | --- | --- |
| **A. C-owned one-shot timeout plus evaluator dispatch** | `TIMEOUTACT` runlist can `THROW "TIMEOUT`; CATCH catches it; runner clears/disables action. | C arm/disarm, pending mark, evaluator dispatch; host watchdog remains fallback. | Most direct per-test timeout, but requires cross-platform signal/timer and reentrancy validation. |
| **B. Host/shell watchdog only** | Existing `CATCH "TIMEOUT"` mechanism is unavailable for a per-test deadline; suite logic remains unchanged. | Shell/CI supervisor launches, detects global timeout/crash, and maps status externally. | Lowest interpreter change and robust OS-level stop, but no individual Logo catch or partial-test timeout classification. |
| **C. Logo `WAIT` or elapsed-time checks** | Logo code may yield or inspect elapsed wall time. | No C timer arm or signal action. | Smallest C surface but cannot preempt a blocking test or evaluator stall; not a defensible per-test timeout by itself. |
| **D. C timer plus an explicit separate exit primitive** | Existing `BYE` stays unchanged; a separate exit primitive can carry status. | C timer/event support plus exit/status path. | Preserves `BYE` compatibility but adds two C interfaces and WX/status design questions. |
| **E. Optional numeric `BYE n` plus C timer** | `BYE` no input remains status 0 by convention; `BYE n` can request a code. | Optional arity, exit-status carrier, timer/event support. | One familiar interface but arity, OS range, and WX return semantics require explicit compatibility rules. |

## Conflicts and Counterevidence

- The evaluator action slot is evidence of a viable injection boundary, but only button/key currently
  populate it. Renaming or repurposing `eval_buttonact` as a generic timeout event could preserve this
  mechanism but would require scope and ownership changes that are not present now.
- CATCH has strong matching-throw recovery and local catch state, so timeout catchability is plausible.
  It is counterevidence to saying `THROW "TIMEOUT` cannot work. It is not counterevidence to the
  absence of `FINALLY` or automatic timer cancellation.
- `WAIT` is not evidence of timeout support. WX `WAIT` may yield and stop on `eval_buttonact`, while
  native `WAIT` blocks; neither supplies an expiry callback.
- Native fatal `exit(1)` proves that process exit status exists in C, but it does not prove that
  test outcomes can select a status or that WX can expose it.

## Constraints and Dependencies

- `TIMEOUTACT` must be a list or no action; `[]` is `NIL` and should remain equivalent to disabled.
- Event delivery must occur in evaluator context after signal/timer marking, never inside a signal
  handler. The existing event slot is GC-rooted, but a generic pending event must also account for GC
  roots and state while GC or evaluator-save is active.
- The one-shot timer must be armable and disarmable independently of the Logo catch. A timer can
  expire once and coalesce repeats; pending state must not leave stale delivery after disarm.
- The evaluator dispatch boundary cannot preempt an arbitrary C primitive or native blocking call.
  Host/watchdog fallback is required for stalls that never return to evaluator sequence code.
- Platform differences are part of the compatibility boundary: POSIX signal/timer APIs, WX event
  processing, Windows process status, and GUI loop shutdown need separate evidence.
- Existing no-argument `BYE`, `THROW "SYSTEM"`, and fatal exit behavior should remain distinguishable
  until a compatibility migration is explicitly approved.
- No existing unit test at this revision covers action variables, timeout delivery, timer cancellation,
  or numeric `BYE`.

## Unknowns and Unverified Items

1. Can `SIGALRM`/`setitimer` or an equivalent be delivered safely at the exact revision on native
   Linux, Windows, and WX builds? No live runtime evidence is permitted or available.
2. Does delivery at `eval_sequence` cover all test forms, including tail calls, primitives that block,
   I/O waits, and native `WAIT`? Static control flow says it is not a preemptive boundary.
3. How will a pending timeout interact with GC and `eval_save`/`eval_restore`, and can the
   preallocated event remain GC-safe and single-slot?
4. Will repeated timeout marks coalesce without stale delivery or overwrite a still-active action?
5. Which Logo action receives a timeout if `TIMEOUTACT` changes or becomes local/unbound during test
   execution?
6. Does CATCH `TIMEOUT` reliably restore every evaluator register in nested tail-call/STOP/OUTPUT
   cases, or only ordinary named THROW paths? The static catch followup is specific; runtime proof is
   missing.
7. For numeric `BYE`, which status range and invalid-input behavior are acceptable across native/WX,
   and can GUI `wxLogoExit` ever expose a process status?

## Search Coverage and Limitations

Searched exact workspace C/Logo sources for action variables, `eval_buttonact`, evaluator dispatch,
`CATCH`/`THROW`/`FINALLY`, signal and GC deferral structures, timers, `WAIT`, `BYE`, exit calls,
`wxLogoExit`, and existing unit tests. Git status, HEAD, log, and blame were inspected for exact
revision provenance and relevant source age. Searched the already-tied host draft/research for host
watchdog and exit expectations.

The second and third focused searches found no additional timeout primitive, FINALLY primitive,
SIGALRM/setitimer use, or timeout unit-test coverage. Live signal delivery, timer behavior, blocking
I/O, WX event-loop behavior, Windows behavior, and actual exit statuses were not observed because the
task explicitly prohibited builds and runtime execution. This makes the report **Partial**, not a
runtime feasibility verdict.

## Planning Handoff

**Decision questions for planning**
- Is timeout catchability required inside Logo, or is a host-only watchdog sufficient for the
  approved contract?
- Is C timer ownership and evaluator dispatch acceptable, or is the scope to remain a host-level
  watchdog plus the existing Logo suite?
- If C timer support is approved, should it use a single timeout event or a general event queue?
- Does `BYE` remain status 0-only, accept an optional numeric code, or receive a separate exit
  primitive?
- Which platform is in scope for runtime validation: native Linux, WX, Windows, or browser/Node?

**Verified planning constraints**
- The existing action slot can dispatch a runlist at `eval_sequence` boundaries.
- `TIMEOUTACT` can be represented by an ordinary Logo binding.
- CATCH named THROW recovers matching throws, but there is no FINALLY.
- Timer and disarm ownership must not rely on Logo cleanup.
- `BYE` 0/no argument is currently status 0 in native terminal code; numeric status and WX behavior
  require a defined compatibility layer.
- The host outer watchdog is necessary for evaluator/C stalls that cannot reach the event boundary.

**Unresolved dependency**
- Platform-specific runtime evidence for signal/timer safety, GC/evaluator context, blocking C calls,
  nested CATCH/THROW, and process status. It cannot be supplied by this static pass.

**Recommendation on draft status**
- The draft can be revised to **Planning-ready** for static architecture, with the following mandatory
  wording: the C timeout is a one-shot pending event plus evaluator dispatch, C owns arm/disarm,
  CATCH provides timeout catch/recovery only, no FINALLY cleanup is assumed, and the host watchdog
  remains mandatory.
- Do not represent that revision as implementation-ready: implementation authorization is a separate
  gate and runtime/signal evidence is a blocked dependency.

**Another research pass**
- No additional static source pass is needed to answer the six required research questions.
- A separate runtime/evidence pass is needed before implementation or a runtime-safety claim. It is
  outside this task's stop guard and should be reported as a blocker, not simulated by static
  inference.

## Upstream Maintainer Brief Candidate

- **Logo need:** allow one test to declare a catchable timeout runlist while preserving ordinary
  CATCH/THROW control flow.
- **Why upstream may welcome it:** it uses the existing evaluator action-slot pattern rather than
  adding a general-purpose event API or moving suite logic out of Logo.
- **Compatibility boundary:** no-argument `BYE` remains status 0; numeric status is separate WX/native
  work; no FINALLY semantics are implied; existing Button/Key actions remain unchanged.
- **Evidence still needed:** safe timer/signal behavior, evaluator/GC boundary coverage, nested
  CATCH/THROW recovery, WX/Windows process-status behavior, and host-watchdog fallback.

## Sources

- `/home/jeff/ucblogo-copilot/ucblogo-code/init.c:125,135-137,206,369,772-774`
- `/home/jeff/ucblogo-copilot/ucblogo-code/main.c:64-164,170-184,296-320`
- `/home/jeff/ucblogo-copilot/ucblogo-code/eval.c:291-318,359-371,883-895,1128-1160,1297-1336`
- `/home/jeff/ucblogo-copilot/ucblogo-code/coms.c:97-118,237-263,316-396`
- `/home/jeff/ucblogo-copilot/ucblogo-code/error.c:108-116,199-234`
- `/home/jeff/ucblogo-copilot/ucblogo-code/mem.c:228-242,542-547`
- `/home/jeff/ucblogo-copilot/ucblogo-code/logo.h:403-407`
- `/home/jeff/ucblogo-copilot/ucblogo-code/wrksp.c:601-612`
- `/home/jeff/ucblogo-copilot/ucblogo-code/wxMain.cpp:68-69,88-104`
- `/home/jeff/ucblogo-copilot/ucblogo-code/wxTerminal.cpp:270-300,1152-1198`
- `/home/jeff/ucblogo-copilot/ucblogo-code/wxTurtleGraphics.cpp:474-509`
- `/home/jeff/ucblogo-copilot/ucblogo-code/helpfiles/catch`
- `/home/jeff/ucblogo-copilot/ucblogo-code/helpfiles/throw`
- `/home/jeff/ucblogo-copilot/ucblogo-code/helpfiles/bye`
- `/home/jeff/ucblogo-copilot/ucblogo-code/helpfiles/wait`
- `/home/jeff/ucblogo-copilot/ucblogo-code/docs/ucblogo.texi:6348-6365,6468-6488`
- `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests.lg:65-71,151-154`
- `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests-Macros.lg:73-91`
- `/home/jeff/ucblogo-copilot/docs/plans/pure-logo-unit-test-grader-draft.md`
- `/home/jeff/ucblogo-copilot/docs/research/pure-logo-test-grader-2026-12-09.md`
- `/home/jeff/ucblogo-copilot/docs/research/logo-unit-test-harness-shortcomings-2026-12-09.md`
- Git: branch and HEAD status verified by read-only `git status`, `git rev-parse`, `git log`, and
  `git blame` on 2026-12-09 UTC.
