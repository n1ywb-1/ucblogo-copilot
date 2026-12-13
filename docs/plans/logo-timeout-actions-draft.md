# Draft Plan: Logo Timeout Actions After the Internal Event Port

**Status:** Draft; blocked on the wasm internal event-system port
**Stage:** Planning only
**Target repository:** `n1ywb-1/ucblogo-code`
**Host planning repository:** `n1ywb-1/ucblogo-copilot`

## Purpose

Add a core Logo timeout facility based on the Logo action mechanism. A
Logo program can arm a timeout, set a `TIMEOUTACT` run-list, and rely on the
evaluator to run that list when the deadline expires.

The first users are:

1. pure-Logo per-test timeouts;
2. a later Shellback execution deadline;
3. Logo programs that need a cancelable one-shot action.

This work is not part of the current Shellback implementation. It starts only
after the wasm branch's internal event system is ported to the current native
source and verified.

## Dependency

The wasm branch contains the event-system work in commit
`c2f327b1ff26ad9e498aebb4e2c8f2ebea453acc`, followed by fixes. That change:

- queues UI events;
- lets C expose `get_uievent`;
- returns a Logo run-list from `dispatch_uievent`;
- consumes an event at the evaluator sequence boundary;
- reuses the existing deferred-action boundary in `eval.c`.

This proposal SHALL NOT implement a separate POSIX-signal-to-Logo shortcut.
It waits for a port that makes event enqueue and evaluator delivery shared,
bounded, and testable across native targets.

The timeout plan consumes these event-system invariants:

1. event producers may only mark or enqueue state;
2. no Logo call, `NODE` allocation, evaluator entry, or GC work happens in
   a callback/signal/timer handler;
3. the evaluator consumes events at a documented safe boundary;
4. pending events are GC-safe;
5. event delivery and cancellation are testable;
6. stale events cannot be delivered after cancellation.

If the port does not establish these invariants, this task remains blocked.

## Design Goal

The minimum public behavior is:

```logo
make "timeoutact [throw "timeout]
settimeout 5000
; ...
canceltimeout
```

`SETTIMEOUT` SHALL arm one one-shot timeout measured in milliseconds.
`CANCELTIMEOUT` SHALL disarm it. When the deadline expires:

1. the event backend marks one timeout event;
2. the evaluator consumes it at its next safe event boundary;
3. it reads the current value of `TIMEOUTACT`;
4. it runs that action as a normal deferred action;
5. it does not re-arm.

Changing `TIMEOUTACT` after arming changes the action delivered at expiry.
Changing it to `[]` cancels delivery of an action for the already-expiring
event, but it does not replace `CANCELTIMEOUT`; C timer state remains
C-owned and MUST be disarmed explicitly.

## Proposed Logo Interface

### Required MVP words

```logo
SETTIMEOUT milliseconds
CANCELTIMEOUT
```

`SETTIMEOUT`:

- accepts a positive integer;
- replaces any current timeout with a new one;
- returns a timeout ID or the literal `true` until an ID contract is approved;
- arms C/platform timer ownership;
- is a command, not an operation.

`CANCELTIMEOUT`:

- cancels the currently armed timeout;
- cancels a pending-but-not-yet-delivered timeout event;
- does not run `TIMEOUTACT`;
- is safe to call when no timeout is active;
- is a command.

### Timeout action variable

```logo
MAKE "TIMEOUTACT [THROW "TIMEOUT]
```

`TIMEOUTACT`:

- is an ordinary Logo run-list;
- may be empty;
- is read only at delivery time;
- is not modified by timer expiry;
- may be local or global according to normal Logo binding lookup;
- is not the timer-cancellation mechanism.

### Optional ID-capable expansion

The internal API SHOULD use an integer timeout generation or timer ID even
if the first public API exposes only one active timeout. That makes these
later shapes possible without reworking the backend:

```logo
make "id settimeout 1000
canceltimeout :id
```

or:

```logo
settimeout :id 1000
cleartimeout :id
```

Multiple simultaneous public timers are deferred. The initial model has
one current timeout per interpreter.

## Timeout Action Semantics

The action SHALL be run through the same evaluator-safe action mechanism as
existing button/key actions, generalized by the event-system port.

The preferred default for test execution is:

```logo
make "timeoutact [throw "timeout]
settimeout 5000
catch "timeout [run :test]
canceltimeout
```

This lets the runner classify the timeout without terminating the process.

### Cancellation

Cancellation MUST be owned by C/platform state and not by Logo `CATCH`
cleanup. The backend MUST:

- disarm/delete the OS or platform timer;
- invalidate the current timeout generation;
- remove or invalidate any queued event;
- prevent a stale callback from affecting a later timer.

`MAKE "TIMEOUTACT []` only masks action delivery. It does not satisfy
timer cleanup.

### Event ordering

At the evaluator boundary, pending stop/pause, key/mouse, HTTP, and timeout
events need a documented priority. The proposed order is:

1. stop/pause/cancellation;
2. expired timeout;
3. UI/input events;
4. other internal events.

The final priority MUST be approved in the event-port plan. Timeout SHALL
not overtake an already-processed stop request.

### Reentrancy

The timer callback or platform timer event SHALL:

- touch no `NODE`;
- allocate no Logo or C++ object requiring GC;
- never call `eval_driver`;
- only mark a generation-safe pending event.

The evaluator SHALL consume and run `TIMEOUTACT` once outside the callback.

## Platform Strategy

### wx

Use a native wx timer/event integration that feeds the shared internal event
queue. The wx GUI event loop and the evaluator remain single-threaded.

The timer callback enqueues a timeout event; evaluator sequence code dispatches
the Logo action when execution yields to event processing.

### Native POSIX terminal

Research and select one monotonic timer source after the event port:

- preferred: `timer_create(CLOCK_MONOTONIC, SIGEV_SIGNAL)` plus an
  async-signal-safe pending mark;
- rejected as primary: `alarm` because of one-second granularity;
- rejected as primary: `setitimer` because it is obsolete.

The signal handler SHALL never inspect or mutate Logo `NODE` state.

### Windows

Use the event/timer mechanism selected by the event port. Do not copy a
POSIX signal design onto Windows. The shared Logo semantics must remain the
same, including cancellation and generation invalidation.

### Web/WASM

Use a browser timer to enqueue an internal event. It SHALL not call the
evaluator directly from `setTimeout`. The existing Web event queue shall own
the callback, and the evaluator shall consume the event through the shared
event boundary.

## Stop-Like and Catch Semantics

Recommended delivery behavior:

```logo
make "timeoutact [throw "timeout]
```

This is a normal named Logo throw, so a matching `CATCH "TIMEOUT` can
recover. The timer feature does not add `FINALLY`.

The backend SHALL not rely on Logo catch success to disarm itself. Expiry is
a one-shot event and invalidates the timer before dispatch. The test runner
still calls `CANCELTIMEOUT` after ordinary completion and recovery.

The timeout event MUST be delivered before the next expression at the event
boundary. It does not promise preemption inside:

- an OS/network call;
- a blocking C primitive;
- native I/O;
- a graphics or GUI operation that does not return to the evaluator.

Those cases require an outer host/process watchdog.

## Pure-Logo Test Runner Use

The timeout API enables:

```logo
to run.one.test :test
  localmake "result []
  make "timeoutact [throw "timeout]
  settimeout 5000
  catch "timeout [
    make "result runresult :test
  ]
  canceltimeout
  if not emptyp error [output (list "error error)]
  output :result
end
```

The final runner implementation must account for ordinary errors and
preserve `CANCELTIMEOUT` on every post-run path. If Logo later gains a
`FINALLY`-equivalent, the runner may migrate to it.

## Shellback Use

The timeout API may replace or back the future Shellback execution deadline
after Shellback Phase 1. Shellback requirements remain:

- the deadline must return a structured timeout;
- the agent must distinguish timeout from printed error-like text;
- timeout must restore the evaluator and event queue;
- the event must be recorded in `events.jsonl`;
- a snapshot/process watchdog remains available for blocking native work.

This dependency is one reason Shellback's execution deadline remains a
critical-path research item.

## Implementation Packets

### Packet 0: event-port verification

- Port the wasm internal event system.
- Keep exact event queue API, capacity, ordering, cancellation, and GC
  behavior.
- Add native smoke coverage for enqueue, consume, overflow, stale cancellation,
  evaluator dispatch, and no reentrant evaluation.

No timer work starts until this packet passes.

### Packet 1: shared timeout event

- Add timeout event type and generation/ID.
- Add arm/disarm ownership to shared event core.
- Add one pending timeout event.
- Add cancellation invalidation.
- Unit-test cancellation and stale callbacks without a real timer.

### Packet 2: platform timer adapters

- Native POSIX adapter.
- wx adapter.
- Windows adapter.
- Web/WASM adapter.

These adapters may be separate packets and independent build checks.

### Packet 3: Logo primitives

- Intern `TIMEOUTACT`.
- Register `SETTIMEOUT` and `CANCELTIMEOUT`.
- Define arity, units, invalid-input, and no-active-timeout behavior.
- Add help and manual text.

### Packet 4: evaluator delivery

- Consume timeout event at the safe action boundary.
- Convert current `eval_buttonact` into or verify the generalized action
  dispatch path from the event port.
- Run `TIMEOUTACT` once.
- Clear pending event state before action execution.

### Packet 5: pure-Logo timeout harness

- Add deterministic per-test timeout cases.
- Catch `"TIMEOUT`.
- Verify ordinary success, ordinary Logo error, timeout, cancellation, stale
  event, and replacement timer.

### Packet 6: Shellback compatibility probe

- Verify a blocking Logo execution returns a structured timeout when the
  deadline crosses;
- verify the Shellback recorder sees it;
- preserve a process/watchdog fallback.

## Acceptance Tests

### Timer lifecycle

- arm a positive timeout;
- reject zero, negative, non-integer, and oversized values;
- cancel an active timeout;
- cancel with no active timeout;
- re-arm before the old deadline and prove only the new one fires;
- cancel just before expiry and prove no stale delivery;
- expire only once;
- changing `TIMEOUTACT` before expiry changes the delivered action.

### Evaluator and GC

- expire while inside an evaluator procedure;
- expire during collection or evaluator-save state;
- preserve action `NODE` roots;
- do not allocate in timer/signal callback;
- do not enter evaluator recursively.

### Logo control flow

- matching `CATCH "TIMEOUT` catches the action;
- an ordinary error remains distinct;
- `TIMEOUTACT []` prevents action delivery but not timer cancellation;
- a stale action is not delivered in a later evaluation;
- `CANCELTIMEOUT` is effective after a caught timeout.

### Platform

- POSIX monotonic timing;
- wx timer through GUI event pump;
- Windows timer;
- WASM browser timer;
- outer host watchdog catches a blocking primitive that never reaches the
  evaluator.

## Risks

1. A timer event cannot safely preempt blocking native C.
2. A signal callback may run during GC or evaluator save.
3. A timeout action can be overwritten or cleared before delivery.
4. A canceled timer callback can arrive after a later timer starts.
5. `eval_buttonact` currently holds one action and may lose ordering if the
   event port is incomplete.
6. Local `TIMEOUTACT` lookup and dynamic scope may differ from expected.
7. wx GUI event shutdown and process termination need special tests.
8. Web timers can be throttled in the background.
9. Windows and POSIX timer resolution differ.
10. Logo `CATCH` is not `FINALLY`; C cancellation cannot depend on it.

## Open Decisions

1. Does `SETTIMEOUT` output an ID, output `true`, or remain a command?
2. Are the units always milliseconds, or is there a paired `SETTIMEOUT`
   and `SETTIMEOUTMS` API?
3. Is multiple-timeout support required now or only internal generation IDs?
4. Does `TIMEOUTACT []` mask an already-pending event or cancel action
   delivery by explicit policy?
5. What exact event priority is approved?
6. Which targets are required before first merge: POSIX + wx, or also
   Windows + WASM?
7. Does a timeout callback use `THROW "TIMEOUT` by default, or is the
   default action empty and supplied only by the caller?
8. What optional host/process watchdog API is used when the evaluator cannot
   reach an event boundary?

## Upstream Maintainer Brief

UCBLogo gains a small, composable one-shot timeout facility for programs and
test runners. Timeout delivery uses the planned shared internal event system,
so timer callbacks never enter the evaluator or allocate Logo objects.
`TIMEOUTACT` is an ordinary action run-list, while C/platform code owns arm,
cancel, and stale-event invalidation.

This keeps the first implementation small: one timeout event, two Logo
words, one evaluator delivery point, and platform timer adapters. The work
is gated on the wasm event-system port and requires live evidence for
cancellation, GC, nested evaluation, blocking-C limits, and each supported
platform.

## Human Approval Gates

- Approve the event-system port and its exact native behavior first.
- Approve the units and `SETTIMEOUT` result shape.
- Approve one-timeout versus multiple-timeout public scope.
- Approve platform coverage before implementation.
- Approve the Test Plan before source work.
- Approve every push and PR separately.

<!-- Co-authored by GitHub Copilot. Scope: draft timeout-action Plan. Energy (kWh) and CO2: unavailable; no measured data. -->
