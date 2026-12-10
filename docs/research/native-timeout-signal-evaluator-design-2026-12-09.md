# Research Findings: Native Timeout/Signal/Evaluator Design

**Status:** Partial
**Researched:** 2026-12-09 (UTC)
**Question:** What reviewable native C design would add a POSIX one-shot timeout, a catchable `TIMEOUTACT` runlist, and safe cleanup to UCBLogo at revision `24cb7201928635cebcec4aee1833e1f5212e83a0`?
**Scope and assumptions:** Read-only static and source-history research only. The exact submodule revision is `24cb7201928635cebcec4aee1833e1f5212e83a0` on `experiment/pure-logo-test-grader`. The design is for native POSIX builds only; wxWidgets, Windows/MSYS, and WebAssembly are compatibility boundaries rather than proposed implementations. No source, test, docs, branch, build, or runtime edit was performed.

## Key Findings

1. **The evaluator already has a sequence-boundary deferred-action mechanism, but it is specialized.** `eval_buttonact` is a GC-rooted `NODE *`, and `eval_sequence` prepends a treeified button/key runlist before the next expression (`ucblogo-code/eval.c:35,883-895`; GC root at `ucblogo-code/mem.c:538-547`). Button/key delivery reads `Buttonact`/`Keyact` and assigns `eval_buttonact` only when `inside_evaluator` is true (`ucblogo-code/main.c:107-164`). This is a viable pattern to generalize, not proof of timeout safety.

2. **No native timer or timeout primitive exists at this revision.** The bounded source search found no `SIGALRM`, `setitimer`, `alarm()`, `timer_create`, `timer_settime`, or `timer_delete` use in the C/C++/header/build sources. Existing configure work checks `signal()` and `usleep`, but has no POSIX timer feature checks (`ucblogo-code/configure.ac:117-135`). `WAIT` is a blocking/yielding 60ths sleep, not a deadline primitive (`ucblogo-code/coms.c:355-396`; help in `ucblogo-code/helpfiles/wait`).

3. **A timeout can be modeled as signal-generated pending state plus evaluator consumption.** The signal handler or callback should only set a `volatile sig_atomic_t` pending flag and save `errno`; it must not call Logo allocators, evaluator code, `make_tree`, `valnode__caseobj`, `intern`, `timer_settime`, GC, or `printf`. Normal C code consumes the flag at `eval_sequence` and snapshots/appends `TIMEOUTACT`.

4. **The concrete state model should own an arm generation and one active timer.** It needs: one initialized timer, one armed/idle state, one pending flag, a monotonically increasing arm generation, an absolute monotonic deadline, and an arm-time snapshot of the `TIMEOUTACT` runlist. Arm/disarm/disposal should block delivery of the timer signal, disarm/rearm under that mask, and invalidate old generations. Repeated arms and stale callbacks must be rejected as normal control flow, not as Logo errors.

5. **A POSIX `timer_create`/`timer_settime` timer is the stronger primary proposal.** It provides a per-process timer ID and single-shot/monotonic clock support. `timer_create(CLOCK_MONOTONIC, SIGEV_SIGNAL, ...)` is a POSIX timers API. `SIGEV_THREAD` must not be used: the callback can create threads and must not directly manipulate Logo/GC state. A dedicated realtime signal should be preferred over `SIGALRM`; signal support is a configure/build guard.

6. **`setitimer` is a bounded fallback, not the primary API.** Linux and BSD-style implementations provide one `ITIMER_REAL` timer and deliver `SIGALRM`; Linux documents setitimer as obsolete in modern POSIX. Its interactions with `alarm()`, `sleep()`, and `usleep()` are unspecified, and it provides no timer ID. It should be rejected for a general native implementation unless the compatibility matrix explicitly limits it to a tested environment.

7. **`TIMEOUTACT` can be an ordinary interned Logo variable; an arm-time snapshot is predictable.** Interned permanent names are initialized in `init.c:770-775`, variable access uses `valnode__caseobj`/`setvalnode__caseobj` (`ucblogo-code/logo.h:402-407`), and the binding is reachable through the intern/hash/GC machinery (`ucblogo-code/mem.c:502-506,650-670`). The proposed primitive should read the binding while in evaluator context, copy the pointer into a GC root, and not read or allocate in the signal handler.

8. **GC needs both a pending action slot and the arm-time action root.** `eval_timeoutact` should be separate from `eval_buttonact`, or the existing slot should be generalized after owner review. It must be marked in `mem.c`, as `eval_buttonact` is. The arm-time snapshot `timeout_action` is a C `NODE *` and must also be marked until it is consumed or canceled. `Timeoutact` itself should be permanently interned; local/global binding behavior remains ordinary Logo behavior.

9. **CATCH can catch `THROW "TIMEOUT`, but no FINALLY cleanup exists.** `lthrow` sets `stopping_flag=THROWING` and `throw_node` (`ucblogo-code/coms.c:97-107`). `CATCH` and `catch_followup` match and restore throw state (`ucblogo-code/coms.c:116-118`; `ucblogo-code/eval.c:1297-1336`). The help text says CATCH terminates the matching instruction and restores state (`ucblogo-code/helpfiles/catch`, `ucblogo-code/helpfiles/throw`). This proves catch/recovery is compatible; it does not prove cleanup after mismatched THROW, STOP, OUTPUT, SYSTEM, or process exit.

10. **The timer should be disarmed by C-owned scope ownership, not by Logo cleanup alone.** The proposed `runwithtimeout` special form owns an arm handle and calls `timeout_disarm(handle)` after `evaluator(...)` returns for normal, THROW, STOP, or OUTPUT control flow. Standalone arm/disarm primitives are still useful, but a test wrapper should keep the disarm call in C and cannot rely on CATCH. Host/watchdog fallback remains necessary for blocking C primitives that never return to `eval_sequence`.

11. **The delivery boundary is sequence-based and is not preemptive.** `eval_sequence` is reached as the evaluator unwinds expression sequences (`ucblogo-code/eval.c:883-895,1142-1160`). Native `WAIT` blocks in C (`ucblogo-code/coms.c:355-396`), and host stalling I/O may not reach this boundary. A timer can mark an elapsed event, but only the evaluator can append the Logo action safely.

12. **Platform scope must be explicit.** Configure currently detects wxWidgets, X11, Windows, and an Emscripten build (`ucblogo-code/configure.ac:35-77,112-135`; `ucblogo-code/config.h: generated `HAVE_WX`/`__EMSCRIPTEN__` fields). The native POSIX timer must be excluded under `HAVE_WX`, `WIN32`, and `__EMSCRIPTEN__`. wxWidgets needs its event-loop timer path; Windows and MSYS need its own timer API; POSIX native can share a source file with compile-time stubs.

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | Exact target is submodule `experiment/pure-logo-test-grader`, HEAD `24cb7201928635cebcec4aee1833e1f5212e83a0`. | Direct observation | High; `git rev-parse`, `git status`, and HEAD log on 2026-12-09 UTC. | `ucblogo-code` Git HEAD; 2026-12-09 | Binds all findings to a revision; later refs invalidate static comparison. |
| E2 | Configure checks signal and usleep but no timer APIs or POSIX timer feature. | Documented fact | High; direct source. | `ucblogo-code/configure.ac:117-135`; `ucblogo-code/config.h` generated fields | Configure checks and a new build macro are required. |
| E3 | Automake builds C sources explicitly and lists WX sources separately; MSYS has separate source/object lists. | Documented fact | High. | `ucblogo-code/Makefile.am:1-52`; `ucblogo-code/makefile.msys:34-43` | A timeout module and guard need both build surfaces considered. |
| E4 | Existing SIGINT/SIGQUIT handlers defer action during GC/evaluator save; mouse/key defer Logo lines. | Documented fact | High. | `ucblogo-code/main.c:62-184`; `ucblogo-code/mem.c:228-242` | Reuse the deferral principle, but do not route timer handling through the existing mouse/key callback surface. |
| E5 | `eval_sequence` is the existing action append boundary and `eval_buttonact` is GC-rooted. | Documented fact | High. | `ucblogo-code/eval.c:35,883-895`; `ucblogo-code/mem.c:538-547` | A timeout pending flag can be consumed only there, not in a signal handler. |
| E6 | `eval_save`/`eval_restore` copy `struct registers` and can defer existing interrupt callbacks. | Documented fact | High. | `ucblogo-code/eval.c:291-318,336-357` | A timer handler must not mutate evaluator registers or assume it can interrupt save/restore. |
| E7 | CATCH/THROW recovers named matching throws but not FINALLY cleanup. | Documented fact | High. | `ucblogo-code/coms.c:97-118`; `ucblogo-code/eval.c:1297-1336`; helpfiles | Catchability is separate from C timer disarm/normal-stop cleanup. |
| E8 | GC marks interned objects twice and explicit global/evaluator roots. | Documented fact | High. | `ucblogo-code/mem.c:502-506,530-575,650-670` | `TIMEOUTACT`, `timeout_action`, and `eval_timeoutact` need explicit GC ownership review. |
| E9 | Built-in action names are interned permanently and ordinary case-object bindings hold values. | Documented fact | High. | `ucblogo-code/init.c:770-775,846-848`; `ucblogo-code/logo.h:402-407` | `TIMEOUTACT` fits ordinary binding intern/GC rules. |
| E10 | CATCH/THROW/WAIT semantics are documented in upstream helpfiles. | Documented fact | High. | `ucblogo-code/helpfiles/catch`, `ucblogo-code/helpfiles/throw`, `ucblogo-code/helpfiles/wait` | Confirms catch tags and WAIT's 60ths-unit behavior. |
| E11 | POSIX timers provide per-process IDs, one-shot/periodic controls, monotonic clocks, and unspecified pending-notification behavior on disarm/reset. | Documented fact | High. | [Open Group `timer_create`](https://pubs.opengroup.org/onlinepubs/9799919799.2024edition/functions/timer_create.html), 2024 edition; [Open Group `timer_settime`](https://pubs.opengroup.org/onlinepubs/9799919799.2024edition/functions/timer_settime.html), 2024 edition | Supports a timer_create design and makes stale-pending tests mandatory. |
| E12 | Linux timer_create requires `_POSIX_C_SOURCE >= 199309L`, supports `CLOCK_MONOTONIC`, and uses signal or thread notification modes. | Documented fact | High for Linux. | [Linux timer_create manual](https://man7.org/linux/man-pages/man2/timer_create.2.html), Linux man-pages 6.19, page 2026-02-08 | Configure feature macros and dedicated-signal choice are dependencies. |
| E13 | setitimer is obsolete in modern POSIX and was removed in POSIX.1-2024; it has process-wide real timers and unspecified sleep/usleep interaction. | Documented fact | High for Linux. | [Linux setitimer manual](https://man7.org/linux/man-pages/man2/setitimer.2.html), Linux man-pages 6.19, page 2026-02-08 | Reject setitimer for the primary native interface. |
| E14 | Signal handlers should call only async-signal-safe operations and may share only reentrant/atomic state. | Documented fact | High. | [Linux `signal-safety(7)`](https://man7.org/linux/man-pages/man7/signal-safety.7.html), Linux man-pages, no publication date found | Directly defines the pending-mark-only handler constraint. |
| E15 | `sigprocmask` blocks delivery in the calling thread; POSIX behavior is unspecified in multithreaded processes. | Documented fact | High for POSIX/Linux. | [Linux `sigprocmask(2)`](https://man7.org/linux/man-pages/man2/sigprocmask.2.html), Linux man-pages 6.19, page 2026-09-09 tarball | Arm/disarm and stale draining require a single-thread/native ownership rule or `pthread_sigmask` design. |

## Timer API Decision

| Option | Deadlines/identity | Stale-signal handling | Platform fit | Counterevidence |
| --- | --- | --- | --- | --- |
| **A. `timer_create` + `SIGEV_SIGNAL`** | One timer ID, `CLOCK_MONOTONIC`, nanosecond input, single-shot by zero interval. | Block timer signal and drain pending notifications around arm/disarm; generation check at evaluator consume. | POSIX-only native; feature/configure guards required. | Real-time signal availability, pending notification semantics, resource limits, and threads need runtime proof. |
| **B. `setitimer` + `SIGALRM`** | BSD-derived process timer; microsecond input and at most one real timer. | One shared signal, no timer ID, generation plus disarm/drain. | Likely Linux/BSD/MSYS, but not a clean POSIX scope. | POSIX interactions with alarm/sleep/usleep are unspecified; modern POSIX removed setitimer. |
| **C. `alarm()`** | Integer seconds only and no timer identity. | Reuse alarm state and disarm as generationless; no stale signal identity. | Most Unix-like shells. | Coarse deadline, process-wide conflicts, and no nanosecond/one-shot control make it unsuitable. |
| **D. Host watchdog only** | OS process/task supervisor, outside the Logo evaluator. | No stale in-process signal; host kills/returns status. | All launch environments if the host controls process lifetime. | No catchable Logo `THROW` or sequence-level action for ordinary in-process timeouts. |

The C-owned design below uses Option A for native POSIX. Option D remains required for a blocked primitive or host-level stall. Option B is not the primary design.

## Proposed C Interfaces

The following names are proposal-only and are not present in the source tree.

```c
/* timeout.h - review sketch */
#include "logo.h"

typedef unsigned long long TimeoutGeneration;

typedef struct {
    TimeoutGeneration generation;
    unsigned long long deadline_ns; /* CLOCK_MONOTONIC */
} TimeoutHandle;

typedef enum {
    TIMEOUT_ARMED,
    TIMEOUT_ALREADY_ARMED,
    TIMEOUT_INVALID_DELAY,
    TIMEOUT_UNAVAILABLE,
    TIMEOUT_OS_ERROR
} TimeoutArmStatus;

TimeoutArmStatus timeout_init_native(void);
TimeoutHandle timeout_arm_ticks(FIXNUM ticks, NODE *action);
void timeout_disarm(TimeoutHandle handle);
NODE *timeout_take_pending_action(void); /* returns NO action when no valid expiry */
void timeout_shutdown_native(void);
```

`timeout_init_native()` must be called once after platform and signal setup. It creates/displays no Logo state. `timeout_arm_ticks()` validates a nonnegative Logo integer and snapshots `action` while in evaluator context. `timeout_disarm()` is owner/handle checked. `timeout_take_pending_action()` is callable only in normal C/evaluator control, never from the signal handler.

### Static state and signal handler

```c
/* timeout.c - review sketch */
#include "logo.h"
#include "globals.h"
#include <signal.h>
#include <time.h>

static volatile sig_atomic_t timeout_pending;
static volatile sig_atomic_t timeout_armed;
static timer_t timeout_timer;
static sigset_t timeout_mask;
static int timeout_initialized;
static int timeout_signal_number;
static TimeoutGeneration timeout_generation;
static TimeoutHandle timeout_active_handle;
static NODE *timeout_action = NIL; /* must be marked by mem.c */

static void timeout_handler(int signo, siginfo_t *si, void *ucontext)
{
    int saved_errno = errno;
    (void)ucontext;
    if (si != 0 && si->si_code == SI_TIMER &&
        signo == timeout_signal_number && timeout_armed) {
        timeout_pending = 1;
    }
    errno = saved_errno;
}
```

The handler reads/writes only `volatile sig_atomic_t` state and preserves `errno`. It does not compare or dereference `timer_t`, allocate, call Logo/GC code, or call `clock_gettime`/`timer_settime`.

### Arm, disarm, stale-pending drain

```c
static void timeout_drain_pending_locked(void)
{
    sigset_t pending;

    if (sigpending(&pending) == 0 &&
        sigismember(&pending, timeout_signal_number) == 1) {
        int got;
        while (sigpending(&pending) == 0 &&
               sigismember(&pending, timeout_signal_number) == 1) {
            (void)sigwait(&timeout_mask, &got);
        }
    }
    timeout_pending = 0;
}

static TimeoutArmStatus timeout_arm_locked(
    FIXNUM ticks, NODE *action, TimeoutHandle *handle)
{
    struct timespec now, deadline;
    struct itimerspec one_shot;
    FIXNUM sec, rem;

    if (ticks < 0)
        return TIMEOUT_INVALID_DELAY;
    if (timeout_armed)
        return TIMEOUT_ALREADY_ARMED;

    timeout_drain_pending_locked();
    if (clock_gettime(CLOCK_MONOTONIC, &now) != 0)
        return TIMEOUT_OS_ERROR;

    sec = ticks / 60;
    rem = ticks % 60;
    deadline.tv_sec = now.tv_sec + sec;
    deadline.tv_nsec = now.tv_nsec + (rem * 1000000000LL) / 60;
    if (deadline.tv_nsec >= 1000000000L) {
        deadline.tv_sec++;
        deadline.tv_nsec -= 1000000000L;
    }

    one_shot.it_value = deadline;
    one_shot.it_interval.tv_sec = 0;
    one_shot.it_interval.tv_nsec = 0;
    /* Use TIMER_ABSTIME if storing absolute deadline_ns. */
    if (timer_settime(timeout_timer, TIMER_ABSTIME,
                      &one_shot, NULL) != 0)
        return TIMEOUT_OS_ERROR;

    timeout_generation++;
    timeout_active_handle.generation = timeout_generation;
    timeout_active_handle.deadline_ns =
        (unsigned long long)deadline.tv_sec * 1000000000ULL +
        (unsigned long long)deadline.tv_nsec;
    timeout_action = action;
    timeout_pending = 0;
    timeout_armed = 1;
    *handle = timeout_active_handle;
    return TIMEOUT_ARMED;
}

TimeoutHandle timeout_arm_ticks(FIXNUM ticks, NODE *action)
{
    sigset_t previous;
    TimeoutHandle result = {0, 0};

    if (!timeout_initialized)
        return result;
    if (sigprocmask(SIG_BLOCK, &timeout_mask, &previous) != 0)
        return result;

    /* timeout_arm_locked returns status in a real implementation. */
    TimeoutArmStatus ignored = timeout_arm_locked(ticks, action, &result);
    (void)ignored;

    sigprocmask(SIG_SETMASK, &previous, NULL);
    return result;
}

void timeout_disarm(TimeoutHandle handle)
{
    sigset_t previous;
    struct itimerspec zero = {{0, 0}, {0, 0}};

    if (!timeout_initialized)
        return;
    if (sigprocmask(SIG_BLOCK, &timeout_mask, &previous) != 0)
        return;

    if (handle.generation == timeout_active_handle.generation) {
        (void)timer_settime(timeout_timer, 0, &zero, NULL);
        timeout_armed = 0;
        timeout_pending = 0;
        timeout_action = NIL;
        timeout_generation++;
        timeout_active_handle.generation = 0;
        timeout_active_handle.deadline_ns = 0;
    }
    timeout_drain_pending_locked();
    sigprocmask(SIG_SETMASK, &previous, NULL);
}

NODE *timeout_take_pending_action(void)
{
    sigset_t previous;
    struct timespec now;
    struct itimerspec zero = {{0, 0}, {0, 0}};
    NODE *action = NIL;

    if (!timeout_initialized)
        return NIL;
    if (sigprocmask(SIG_BLOCK, &timeout_mask, &previous) != 0)
        return NIL;

    if (timeout_pending && timeout_armed &&
        clock_gettime(CLOCK_MONOTONIC, &now) == 0) {
        unsigned long long now_ns =
            (unsigned long long)now.tv_sec * 1000000000ULL +
            (unsigned long long)now.tv_nsec;
        if (now_ns >= timeout_active_handle.deadline_ns) {
            action = timeout_action;
            (void)timer_settime(timeout_timer, 0, &zero, NULL);
            timeout_action = NIL;
            timeout_pending = 0;
            timeout_armed = 0;
            timeout_generation++;
            timeout_active_handle.generation = 0;
            timeout_active_handle.deadline_ns = 0;
            timeout_drain_pending_locked();
        } else {
            timeout_pending = 0; /* stale/early delivery */
        }
    }

    sigprocmask(SIG_SETMASK, &previous, NULL);
    return action;
}
```

The signal mask must cover timer arm/disarm/consume. Before rearming, stale pending delivery is removed where supported. This is a proposed stale-rejection mechanism; the exact pending-signal drain behavior and cross-thread mask behavior need live POSIX runtime evidence.

### `timer_create` initialization

```c
TimeoutArmStatus timeout_init_native(void)
{
#if !defined(HAVE_NATIVE_POSIX_TIMEOUT) || \
    defined(HAVE_WX) || defined(WIN32) || defined(__EMSCRIPTEN__)
    return TIMEOUT_UNAVAILABLE;
#else
    struct sigaction sa;
    struct sigevent event;

    timeout_signal_number = SIGRTMIN;
    sigemptyset(&timeout_mask);
    sigaddset(&timeout_mask, timeout_signal_number);

    sa.sa_sigaction = timeout_handler;
    sa.sa_flags = SA_SIGINFO;
    sigemptyset(&sa.sa_mask);
    if (sigaction(timeout_signal_number, &sa, NULL) != 0)
        return TIMEOUT_OS_ERROR;

    event.sigev_notify = SIGEV_SIGNAL;
    event.sigev_signo = timeout_signal_number;
    event.sigev_value.sival_ptr = NULL;
    if (timer_create(CLOCK_MONOTONIC, &event, &timeout_timer) != 0)
        return TIMEOUT_OS_ERROR;

    timeout_initialized = 1;
    return TIMEOUT_ARMED; /* means initialized/available in a real API */
#endif
}
```

The compile guard is illustrative. `SA_RESTART` is intentionally not specified in this sketch: whether timer delivery interrupts or restarts a blocked C primitive is platform/primitive-dependent and must not be assumed. `SIGRTMIN` and timer support must be compile-time verified; `SIGALRM` should not be used merely as a fallback.

## Evaluator Consumption

At `eval_sequence`, timer pending state is checked before normal expression dispatch:

```c
/* eval.c - review sketch, at eval_sequence */
NODE *timeout_action_for_evaluator;

timeout_action_for_evaluator = timeout_take_pending_action();
if (timeout_action_for_evaluator != NIL) {
    eval_timeoutact = timeout_action_for_evaluator;
    make_tree(eval_timeoutact);
    if (NOT_THROWING && is_tree(eval_timeoutact)) {
        unev = append(tree__tree(eval_timeoutact), unev);
        eval_timeoutact = NIL;
    }
}

/* existing eval_buttonact block remains next */
```

This call is in evaluator context. It can disarm and invalidate the arm before appending the runlist. If `make_tree` throws or fails, `eval_timeoutact` remains a GC root. The existing `if (!RUNNING) goto fetch_cont` and sequence tail logic remain unchanged, so timeout action does not bypass STOP/OUTPUT.

Add roots in `mem.c`:

```c
mark(timeout_action);   /* arm-time snapshot */
mark(eval_timeoutact);  /* evaluator-injected runlist */
```

And declarations:

```c
extern NODE *timeout_action;
extern NODE *eval_timeoutact;
```

`Timeoutact` should be initialized as a permanent interned case object and defaulted to `NIL`:

```c
/* init.c - review sketch */
Timeoutact = intern_p(make_static_strnode("timeoutact"));
setvalnode__caseobj(Timeoutact, NIL);
setflag__caseobj(Timeoutact, VAL_BURIED);
```

The intern/hash marking pass in `mem.c:502-506,650-670` is the binding root; `timeout_action` and `eval_timeoutact` are explicit C roots.

## Timer Primitives and C Cleanup Scope

A complete C-owned wrapper should have normal, STOP, OUTPUT, THROW, and mismatched THROW cleanup:

```c
/* coms.c - review sketch */
NODE *lrunwithtimeout(NODE *args)
{
    NODE *num = pos_int_arg(args);
    NODE *body = cadr(args);
    NODE *action = valnode__caseobj(Timeoutact);
    TimeoutHandle handle;
    NODE *ret = UNBOUND;

    if (NOT_THROWING) {
        handle = timeout_arm_ticks(getint(num), action);
        ret = evaluator(body, begin_seq);
        timeout_disarm(handle);
    }
    return ret;
}
```

The C call to `timeout_disarm(handle)` occurs after `evaluator(...)` returns. It covers normal return and evaluator-observed STOP/OUTPUT/THROW control. It does not execute Logo cleanup for `BYE` or `exit`; process exit/timer deletion remains a separate process-lifecycle concern.

Two smaller primitives are a compatible split:

```c
/* Arm an active test and return true/false in a real implementation. */
NODE *larmtimeout(NODE *args)
{
    NODE *num = pos_int_arg(args);
    NODE *action = valnode__caseobj(Timeoutact);
    (void)timeout_arm_ticks(getint(num), action);
    return NOT_THROWING ? TrueName() : UNBOUND;
}

NODE *lcleartimeout(NODE *args)
{
    timeout_disarm(timeout_active_handle);
    return UNBOUND;
}
```

`timeout_active_handle` must not be part of the public Logo API and must be handle-checked. The standalone primitives require every Logo caller to invoke disarm on every normal/throw/stop path; therefore `runwithtimeout` is the safer owner for test-runner use.

Add primitive-table entries in `init.c` and prototypes in `globals.h`:

```c
{"armtimeout",     1, 1, 1, PREFIX_PRIORITY, larmtimeout},
{"cleartimeout",   0, 0, 0, PREFIX_PRIORITY, lcleartimeout},
{"runwithtimeout", 2, 2, 2, MACRO_PRIORITY, lrunwithtimeout},
```

The exact names and priority are design suggestions, not upstream names.

## Logo Usage Example

```logo
make "timeoutact [throw "timeout]

catch "timeout [
  runwithtimeout 600 [
    repeat 1000 [print "working wait 60]
  ]
] [
  print "timeout
]

make "timeoutact []
```

This uses Logo's existing 60ths convention (`WAIT 60` is one second). The proposed `runwithtimeout` arms for 600 ticks, runs the body, and disarms in C whether it returns normally or with STOP/OUTPUT/THROW state. `TIMEOUTACT` is snapshotted at arm; when the deadline expires, `eval_sequence` prepends `[throw "timeout]`, and CATCH `"timeout` recovers it.

## Normal, THROW, STOP, and stale cleanup

| Path | Proposed C ownership | Expected evaluator/Logo state |
| --- | --- | --- |
| Normal body return | Wrapper calls `timeout_disarm(handle)`; consume flag is absent. | Ordinary return value/continuation unchanged. |
| Matching `THROW "TIMEOUT` | Timer is already disarmed at consume; CATCH followup resets throw state. | Existing named-throw catch behavior. |
| Mismatched THROW | Wrapper disarms after evaluator returns; throw state remains for outer CATCH or top-level handling. | No FINALLY claim. |
| `THROW "SYSTEM` | Wrapper disarms before return to caller; top-level/main handles system exit. | Process exit remains separate from timer cleanup. |
| STOP | Wrapper disarms after evaluator return; existing STOP state is preserved. | Existing sequence continuation behavior unchanged. |
| OUTPUT | Wrapper disarms after evaluator return; existing OUTPUT state is preserved. | Existing output continuation behavior unchanged. |
| STale/repeated arm | Handle/generation mismatch rejects old consume; signal is blocked/drained during rearm/disarm. | No Logo action for old test. |
| GC/evaluator save | Handler only sets pending; `timeout_take_pending_action()` runs at sequence boundary. | GC/evaluator state may continue; action pointer is marked. |

No claim of live safety follows from this static table.

## Build and Platform Guards

The configure proposal is bounded:

```m4
AC_CHECK_HEADERS([signal.h time.h sys/time.h])
AC_CHECK_FUNCS([timer_create timer_settime timer_delete clock_gettime
                sigaction sigpending sigwait])
AC_SEARCH_LIBS([timer_create],[rt])

AS_IF([test "$ac_cv_func_timer_create" = yes &&
       test "$ac_cv_func_timer_settime" = yes &&
       test "$ac_cv_func_timer_delete" = yes &&
       test "$ac_cv_func_clock_gettime" = yes],
      [AC_DEFINE([HAVE_NATIVE_POSIX_TIMEOUT],[1],
                 [native POSIX timeout support])])
```

The feature macro must also require:

```c
#if defined(HAVE_NATIVE_POSIX_TIMEOUT) && \
    !defined(HAVE_WX) && !defined(WIN32) && !defined(__EMSCRIPTEN__)
#define UCBLOGO_NATIVE_POSIX_TIMEOUT 1
#endif
```

The timeout module should be in `ucblogo_SOURCES` in `Makefile.am` and in `OBJS`/`SRCS` in `makefile.msys`; its implementation returns `TIMEOUT_UNAVAILABLE` under the guard. `Makefile.in`/generated configure files should be derived rather than hand-maintained. WX builds should be compiled with no timer implementation, and Windows/MSYS/WASM should never attempt `timer_create`, `sigaction(SIGRTMIN, ...)`, or `clock_gettime(CLOCK_MONOTONIC)`.

## Conflicts and Counterevidence

- The existing deferred-action slot is strong evidence for an evaluator boundary, but it does not prove a timeout can interrupt a blocking primitive. Native `WAIT` blocks with `sleep`/`usleep`; WX `WAIT` uses `wxLogoSleep`. Neither is a timer primitive.
- CATCH is counterevidence to any claim that `THROW "TIMEOUT` cannot be caught. It is not counterevidence to the absence of FINALLY or to timer cleanup after mismatched THROW/STOP/OUTPUT paths.
- `timer_settime` has an explicitly unspecified effect on pending notifications when a timer is reset or disarmed. A static generation check alone may not reject a signal that was already delivered after rearm. Signal masking/draining and live stale-delivery tests are therefore mandatory.
- `CLOCK_MONOTONIC` is POSIX-supported by the Open Group timer API, but availability and timer resolution vary. `HAVE_NATIVE_POSIX_TIMEOUT` alone does not establish runtime support.
- `SIGEV_THREAD` would avoid a traditional signal handler, but it introduces callback-thread/GC/race complexity and is unsuitable for direct Logo or evaluator action.
- No existing unit test covers timeout arm/disarm, stale signals, GC roots, or CATCH recovery. Static source coverage is not runtime evidence.

## Constraints and Dependencies

- POSIX timer support must be native-only; WX UI timers and Windows process timers are separate adapters.
- Arm/disarm and consume must execute in normal C/evaluator context on the process/thread that owns evaluator state.
- The signal handler must remain async-signal-safe. It must not call Logo, GC, malloc/free, stdio, timer APIs, or the evaluator.
- One active timer and one pending event are the proposed scope. Nested arms or general event queues are separate decisions.
- `TIMEOUTACT` should be a list or `NIL`/UNBOUND. It is ordinary Logo binding; local/global shadowing follows existing MAKE/valnode behavior.
- Arm-time snapshotting is proposed for predictable test scope. Expiry-time binding lookup is an alternative that changes semantics and should not be silently mixed.
- Normal wrapper cleanup must not depend on CATCH. Standalone armtimeout/cleartimeout primitives need a documented owner and mismatch rule.
- The host watchdog remains mandatory for process stalls and primitive/I/O blocks that never reach evaluator consumption.
- BYE/no-argument exit behavior should remain unchanged. Numeric BYE is outside this timeout design.

## Unknowns and Unverified Items

1. Does `timer_create(CLOCK_MONOTONIC, SIGEV_SIGNAL)` work for each supported native POSIX build at this revision, including old glibc, macOS/BSD, and Linux with realtime restrictions?
2. Does blocking and draining `SIGRTMIN` eliminate stale delivery across arm/disarm/rearm on the target kernel and libc?
3. Can the signal arrive during GC/eval-save and remain pending until `eval_sequence` without corrupting Logo state?
4. Do arm-time `timeout_action` and `eval_timeoutact` survive full/generational GC and nested tail-call evaluator saves?
5. Does CATCH `"TIMEOUT` restore `stopping_flag`, `throw_node`, output, tailcall, and current continuation in the nested wrapper form?
6. Does STOP or OUTPUT in the timeout body return through `lrunwithtimeout` cleanly while preserving the active control state?
7. Does any native blocking primitive interrupt, restart, or ignore the realtime timer signal; and can it reach evaluator consumption afterward?
8. How should nested timeout scopes behave: reject/replace/cancel outer handle or prohibit them?
9. Is `SIGRTMIN` free in the target process, or may pthreads/libraries reserve it? The code must not guess.
10. Can `timer_delete` and pending-signal cleanup run in `main`/`exit` lifecycle without affecting existing SIGINT/SIGQUIT behavior?

## Runtime Validation Still Required

- Build the native POSIX target with timer feature checks, and prove `timer_create`, `timer_settime`, `timer_delete`, `CLOCK_MONOTONIC`, `SIGRTMIN`, `sigaction`, and masking APIs at the exact revision.
- Run one-shot timeout, zero delay, invalid delay, repeated arm, disarm, arm/disarm/rearm, expired-but-not-consumed, expired-during-GC, expired-during-eval-save, and stale-signal scenarios.
- Run CATCH matching, mismatched THROW, STOP, OUTPUT, THROW "SYSTEM, nested CATCH, tail calls, and normal wrapper return.
- Run timeout action under GC, local/global `TIMEOUTACT` shadowing, GC after arm, GC at consumption, and nested evaluator saves.
- Run timeout during native `WAIT`, terminal I/O/read, and an arbitrary blocking primitive; record whether the handler is delivered and whether evaluator consumption occurs.
- Test host watchdog kill/exit/status behavior because it remains the fallback even if the native timeout event works.
- Recheck WX, MSYS/Windows, macOS/BSD, and WASM guards; do not assume POSIX source evidence proves WX or Windows behavior.

## Search Coverage and Limitations

Searched exact workspace C/C++/header/build/help/test sources for timer APIs, timeout names, FINALLY, action variables, GC roots, signals, CATCH/THROW, and `WAIT` behavior. Searched Git HEAD/status/blame and the relevant source history. Searched public Open Group POSIX timer/sigaction/signal-safety and Linux timer manual sources. The second and third focused searches found no additional local timeout implementation or FINALLY primitive and no additional authoritative timer alternative for this bounded native scope.

No build, test, live signal, live timer, GC stress, blocking-I/O, WX loop, Windows, or process-status runtime evidence was collected because the task explicitly prohibited runtime/build work. This makes the static design **Partial**, not a live-safety claim.

## Planning Handoff

**Decision questions for planning**

- Should the approved C surface use `runwithtimeout` as the owner primitive, with standalone arm/disarm only for advanced/host use?
- Should an arm snapshot or an expiry-time binding lookup define `TIMEOUTACT` semantics?
- Which POSIX minimum and realtime-signal availability will be supported?
- Is one active timer the approved scope, or is nested/repeated arm explicitly allowed/rejected?
- Does CATCH "TIMEOUT need to be catchable only around the wrapper, or does it also need uncaught top-level behavior?

**Verified planning constraints**

- Existing `eval_sequence` is the only source-proven evaluator action boundary.
- Existing CATCH/THROW can recover matching named throws but has no FINALLY.
- Timer state must be static/C-owned and separate from Logo NODE state in the signal handler.
- `eval_timeoutact`, `timeout_action`, and `Timeoutact` bindings need GC roots/marking.
- Native POSIX support must be guarded separately from WX, Windows/MSYS, and WASM.
- A host watchdog remains necessary.

**Unresolved dependency**

- Live POSIX timer/signal, stale delivery, GC/evaluator, blocking primitive, CATCH, and cleanup evidence.

## Upstream Maintainer Brief Candidate

- **Logo need:** allow a native test or procedure to arm a one-shot timeout and catch `THROW "TIMEOUT` through ordinary CATCH while `TIMEOUTACT` supplies the timeout runlist.
- **Why upstream may welcome it:** the design reuses existing evaluator deferred-action and GC-root patterns instead of adding Logo interpreter callbacks or a general event queue.
- **Compatibility boundary:** POSIX/native-only under configure guards; wxWidgets, Windows/MSYS, and Emscripten excluded; existing BYE, Buttonact, Keyact, CATCH/THROW, and STOP/OUTPUT semantics remain separate; no FINALLY semantics are implied.
- **Evidence still needed:** live timer/signal, stale delivery, GC/evaluator save, CATCH/STOP/OUTPUT, blocking I/O, WX/Windows/WASM behavior, and host-watchdog coverage.

## Sources

### Internal source and repository

- `ucblogo-code/configure.ac:35-77,117-135` — build/platform and library checks.
- `ucblogo-code/Makefile.am:1-52`; `ucblogo-code/makefile.msys:34-43` — source lists and platform build surfaces.
- `ucblogo-code/main.c:62-184,200-320` — signals, deferred mouse/key actions, startup, main loop, and exit.
- `ucblogo-code/eval.c:291-357,883-895,1142-1160,1297-1336` — evaluator save/restore, sequence delivery, and CATCH followup.
- `ucblogo-code/coms.c:97-118,237-262,355-396,448-470` — THROW/CATCH, integer validation, WAIT, and TIME.
- `ucblogo-code/mem.c:228-242,502-506,530-575,650-670` — GC deferral, marking, and permanent intern cleanup.
- `ucblogo-code/init.c:44-66,770-775,846-848` — primitive/action-name intern setup and evaluator register root.
- `ucblogo-code/logo.h:379-407,478-515` — control types, binding access, evaluator labels.
- `ucblogo-code/globals.h:278-296,403-417` — evaluator and control prototypes.
- `ucblogo-code/helpfiles/catch`, `ucblogo-code/helpfiles/throw`, `ucblogo-code/helpfiles/wait` — upstream Logo primitive help.

### Public primary/authoritative sources

- The Open Group, “timer_create — create a per-process timer,” IEEE Std 1003.1-2024/Base Specifications Issue 8, 2024. <https://pubs.opengroup.org/onlinepubs/9799919799.2024edition/functions/timer_create.html>
- The Open Group, “timer_getoverrun, timer_gettime, timer_settime — per-process timers,” IEEE Std 1003.1-2024/Base Specifications Issue 8, 2024. <https://pubs.opengroup.org/onlinepubs/9799919799.2024edition/functions/timer_settime.html>
- Linux man-pages project, “timer_create(2),” Linux man-pages 6.19, page 2026-02-08. <https://man7.org/linux/man-pages/man2/timer_create.2.html>
- Linux man-pages project, “getitimer, setitimer(2),” Linux man-pages 6.19, page 2026-02-08. <https://man7.org/linux/man-pages/man2/setitimer.2.html>
- Linux man-pages project, “signal-safety(7),” Linux man-pages. Publication date not found; accessed 2026-12-09. <https://man7.org/linux/man-pages/man7/signal-safety.7.html>
- Linux man-pages project, “sigprocmask(2),” Linux man-pages 6.19, tarball 2026-09-09. <https://man7.org/linux/man-pages/man2/sigprocmask.2.html>
