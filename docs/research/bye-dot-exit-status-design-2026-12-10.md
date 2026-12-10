# Research Findings: BYE Optional Status and `.EXIT` Status Primitive

**Status:** Partial
**Researched:** 2026-12-10 (UTC)
**Question:** What concrete, native-terminal-compatible Logo/C designs can provide process exit status, and which alternative is ready for a design gate?

**Scope and assumptions:** Read-only source research at submodule revision
`24cb7201928635cebcec4aee1833e1f5212e83a0`, branch
`experiment/pure-logo-test-grader`. Inspected `coms.c`, `init.c`, `main.c`,
`error.c`, WX adapter files, `helpfiles/bye`, `docs/ucblogo.texi`,
optional-arity patterns, load-stream code, and `get_help.py`. No source, test,
documentation, build, branch, commit, push, or PR operation was performed.
Pre-existing submodule dirty/generated files were not modified.

## Key Findings

1. **BYE is fixed zero-arity and exits 0 today.** `init.c:125` registers
   `{"bye", 0, 0, 0, ...}`; `lbye(NODE *)` ignores `args` [E1][E2]. Help and
   Texinfo document bare `BYE` only [E3][E4].
2. **Optional arity is already supported.** `PRIMTYPE` stores min/default/max;
   unparenthesized calls gather `defargs`, parenthesized calls gather `maxargs`
   [E5][E6][E7]. `HELP`/`SAVE` use `OK_NO_ARG,1,1`; `PRINT` uses `0,1,-1`
   [E8][E9].
3. **The smallest native API is optional status on BYE.** Candidate:
   `{"bye", 0, 1, 1, PREFIX_PRIORITY, lbye}`. Bare `BYE` is 0; `BYE 7` is 7;
   `(BYE)` and `(BYE 7)` are valid.
4. **A separate `.EXIT` is absent.** It would need a table entry, C function,
   globals prototype, and help/docs entry [E10]. The clean design is exact
   one-argument syntax: `{".exit",1,1,1,...,lexit}`.
5. **BYE status must cover procedure, load, and top-level contexts.**
   `lbye` immediately exits 0 if `ufun != NIL || loadstream != stdin`;
   otherwise it clears/prints and exits 0 on native terminal [E11].
   Startup and `LOAD` change `loadstream` [E12][E13].
6. **WX status propagation is absent.** `prepare_to_exit()` calls
   `wxLogoExit(0)`, but `wxLogoExit(int)` is empty [E14][E15].
   `start()` and `LogoApplication::OnRun()`/`OnExit()` return 0; frame close
   only increments `wx_leave_mainloop` [E16][E17][E18]. Neither API is
   implementation-ready for WX process status yet.
7. **Use 0..255 for the native contract.** POSIX exposes only status & 0377;
   0 means success and 1..255 are failures or reserved suite codes [E19][E20].

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | BYE tuple is 0/0/0 and calls `lbye`. | Documented fact; exact source | High | `ucblogo-code/init.c:125` | Compatibility baseline. |
| E2 | `lbye` ignores args, exits 0 in procedure/load contexts, and 0 in native top-level context. | Documented fact | High | `ucblogo-code/coms.c:316-350` | Status must replace all exit calls. |
| E3 | `get_help.py bye` and `helpfiles/bye` document bare BYE only. | Direct observation | High | `ucblogo-code/helpfiles/bye:1-3`; helper script | Help syntax needs updating. |
| E4 | Texinfo documents bare BYE. | Documented fact | High | `ucblogo-code/docs/ucblogo.texi:6488-6492` | Docs update is needed for status syntax. |
| E5 | Primitive metadata stores name/min/default/max/priority/function. | Documented fact | High | `ucblogo-code/init.c:34-40` | Concrete table changes. |
| E6 | Outside parentheses gather default args; inside gather max. | Documented fact | High | `ucblogo-code/paren.c:398-406`; `eval.c:1493-1504` | Bare vs parenthesized syntax. |
| E7 | `OK_NO_ARG` permits no argument for default-one primitives. | Documented fact | High | `ucblogo-code/logo.h:336-337` | Optional pattern, but normal 0/min is enough. |
| E8 | HELP/SAVE use optional-argument tables and handle `args == NIL`. | Documented fact | High | `init.c:206,369`; `wrksp.c:1854-1858`; `files.c:396-402` | Existing implementation pattern. |
| E9 | PRINT uses 0/1/-1 and accepts an empty argument list. | Documented fact | High | `init.c:320`; `print.c:376-379` | Variable arity pattern, not exact fixed status arity. |
| E10 | No `.EXIT`, `exitstatus`, or `errorlevel` primitive exists in the exact source. | Direct observation | High | Repository-wide source search | `.EXIT` is a new API. |
| E11 | BYE exits immediately for procedure/load; top-level native clears/prints/exits. | Documented fact | High | `coms.c:336-350` | Early-exit cases. |
| E12 | Startup and command-line file loading temporarily set `loadstream`. | Documented fact | High | `files.c:428-494`; `main.c:256-273` | Startup/file context. |
| E13 | `LOAD` temporarily changes `loadstream`, executes, restores it. | Documented fact | High | `files.c:507-526` | Explicit-load context. |
| E14 | `prepare_to_exit()` calls `wxLogoExit(0)`. | Documented fact | High | `coms.c:316-322` | Status hook currently hardcodes 0. |
| E15 | WX `wxLogoExit(int)` is empty. | Documented fact | High | `wxMain.cpp:68-69` | Status is discarded. |
| E16 | WX `start()` and `OnRun()` return 0; `OnExit()` returns 0. | Documented fact | High | `main.c:187-192,310-320`; `wxTerminal.cpp:211-264` | WX status propagation missing. |
| E17 | Frame close increments `wx_leave_mainloop` and destroys the frame. | Documented fact | High | `wxTerminal.cpp:412-418,2718-2723` | Close/loop and status are separate concerns. |
| E18 | wxWidgets normally shuts down on top-level-frame close. | Documented fact | Medium | wxWidgets Application Shutdown: https://docs.wxwidgets.org/3.3.0/overview_app.html | WX guard must preserve frame lifecycle. |
| E19 | POSIX exit exposes only status & 0377 to wait/waitpid. | Documented fact | High | Open Group POSIX exit: https://pubs.opengroup.org/onlinepubs/9699919799/functions/exit.html | 0..255 contract avoids modulo surprises. |
| E20 | GNU libc documents 0..255 and reserves 128+ conventionally. | Documented fact | High | https://sourceware.org/glibc/manual/2.44/html_node/Exit-Status.html | 128+ should not be assumed portable signal semantics. |
| E21 | Primitive dispatch occurs only under `NOT_THROWING`; args are gathered/validated first. | Documented fact | High | `eval.c:620-653,1493-1504` | Invalid status enters Logo error machinery. |
| E22 | `pos_int_arg`/`integer_arg` provide integer conversion and `BAD_DATA`; negative status is rejected. | Documented fact | High | `lists.c:496-528`; `coms.c:237-259` | Reuse existing validation helpers. |
| E23 | `BAD_DATA` is recoverable; fatal/out-of-memory are separate paths. | Documented fact | High | `error.c:108-116,136-151` | Valid exit is terminal; invalid status is catchable. |

## Options and Trade-offs

The alternatives differ mainly in API compatibility and handling surface, not
in the underlying status range or native `exit(status)` mechanism.

## Option A: `BYE` Optional Status

Logo syntax:

```logo
BYE
BYE status
```

Candidate table:

```c
{"bye", 0, 1, 1, PREFIX_PRIORITY, lbye},
```

Candidate C shape:

```c
NODE *lbye(NODE *args) {
    FIXNUM status = 0;

    if (args != NIL) {
        NODE *value = pos_int_arg(args);
        if (!NOT_THROWING) return UNBOUND;
        status = getint(value);
        if (status > 255) {
            err_logo(BAD_DATA, make_intnode(status));
            return UNBOUND;
        }
    }
    if (!NOT_THROWING) return UNBOUND;

    prepare_to_exit(TRUE);
    if (ufun != NIL || loadstream != stdin)
        exit((int)status);

#ifndef WIN32
    if (isatty(0) && isatty(1))
#endif
        lcleartext(NIL);
    ndprintf(stdout, "%t\n", message_texts[THANK_YOU]);
    ndprintf(stdout, "%t\n", message_texts[NICE_DAY]);

#ifdef HAVE_WX
    wx_leave_mainloop++;
    return UNBOUND;
#else
    exit((int)status);
    return UNBOUND;
#endif
}
```

- **Arity:** `{0,1,1}` means min 0, default 1, max 1.
- **Syntax:** bare `BYE`, `BYE 7`, `(BYE)`, `(BYE 7)`.
- **Native readiness:** statically ready for non-WX terminal.
- **WX readiness:** blocked until status storage and `start`/`OnRun` propagation
  replace the empty/hardcoded adapters.

## Option B: Separate `.EXIT status`

Logo syntax:

```logo
.EXIT status
```

Candidate table:

```c
{".exit", 1, 1, 1, PREFIX_PRIORITY, lexit},
```

Candidate C shape:

```c
NODE *lexit(NODE *args) {
    NODE *value;
    FIXNUM status;

    if (!NOT_THROWING) return UNBOUND;
    value = pos_int_arg(args);
    if (!NOT_THROWING) return UNBOUND;

    status = getint(value);
    if (status > 255) {
        err_logo(BAD_DATA, make_intnode(status));
        return UNBOUND;
    }

#ifdef HAVE_WX
    wxLogoExit((int)status); /* candidate: store status */
    doClose();
    wx_leave_mainloop++;
    return UNBOUND;
#else
    exit((int)status);
    return UNBOUND;
#endif
}
```

- **Arity:** exactly one status: `{1,1,1}`.
- **No argument:** existing `NOT_ENOUGH`.
- **Too many:** existing `TOO_MUCH`.
- **Invalid status:** `BAD_DATA`, no process exit.
- **Behavior:** terminal; no goodbye text or catchable valid exit.
- **Implementation readiness:** blocked for native and WX until the
  table/prototype/help guard and WX return path are all defined.

## Arity Table

| Primitive | `(min, def, max)` | Behavior |
| --- | --- | --- |
| BYE today | `(0,0,0)` | No arguments; status 0 |
| Candidate BYE status | `(0,1,1)` | Bare 0 or one integer |
| Candidate `.EXIT status` | `(1,1,1)` | Exactly one integer |
| HELP | `(OK_NO_ARG,1,1)` | Existing optional form |
| SAVE | `(OK_NO_ARG,1,1)` | Existing optional form |
| PRINT | `(0,1,-1)` | Variable optional arguments |

`OK_NO_ARG` is not needed for the BYE status proposal; normal minimum 0 expresses
the bare-or-one form directly [E5-E9].

## Return and Throw Behavior

| Case | `BYE status` | `.EXIT status` |
| --- | --- | --- |
| Valid status while `NOT_THROWING` | Native `exit(status)`; WX store/leave | Native `exit(status)`; WX store/leave |
| Throw/catch already active | Primitive dispatch does not run [E21] | Same; valid exit is not catchable |
| Negative/noninteger/>255 | Existing integer conversion/range check emits `BAD_DATA` | Same |
| Too few | Existing `NOT_ENOUGH` only for `.EXIT`; bare BYE is valid | `NOT_ENOUGH` |
| Too much | `TOO_MUCH` | `TOO_MUCH` |
| Normal C return | `UNBOUND` only in WX/error fallthrough | `UNBOUND` only in WX/error fallthrough |

`BAD_DATA` is recoverable [E23]. Invalid status should not call `exit`. Valid
status is terminal and cannot be caught after successful primitive dispatch.

## Status Range

| Status | Meaning |
| --- | --- |
| 0 | Success |
| 1..255 | Failure or suite-defined code |
| Negative | Reject as `BAD_DATA` |
| >255 | Reject as `BAD_DATA` |

No modulo behavior should be exposed. POSIX shell status is 0..255 [E19][E20].
Values 126, 127, and 128+ have shell/signal conventions and may be reserved by
suite policy, but should not be silently normalized.

## Early Exit, Load, Procedure, and EOF Cases

| Context | Existing BYE | Candidate BYE status | Candidate `.EXIT` |
| --- | --- | --- | --- |
| Top level, stdin, native terminal | Clear/print, exit 0 | Clear/print, exit status | Direct exit status |
| Inside Logo procedure | Immediate exit 0 | Immediate exit status | Direct exit status |
| Startup/load stream | Immediate exit 0 | Immediate exit status | Direct exit status |
| Explicit `LOAD "file` | Temporary loadstream causes immediate exit | Same with status | Direct exit |
| stdin EOF | Existing `lbye(NIL)` exits 0 | Existing fallback remains status 0 | No `.EXIT` fallback |
| WX | Close/leave; no status | Store status and return through app | Store status and return through app |

Startup, command-line file loading, and `LOAD` paths are visible in
`main.c:256-273` and `files.c:428-526`. A status primitive must not depend on
returning through these loops.

## WX/Native Guard Behavior

Native non-WX code can call `exit((int)status)`. WX is different:

1. `doClose()` closes the frame.
2. Frame close increments `wx_leave_mainloop`.
3. `start()` reaches the loop guard and returns.
4. `OnRun()` discards `start()` status and returns 0.
5. `wxLogoExit(int)` discards its code.

Therefore both APIs need a stored status and propagation through `start`/
`OnRun` before WX shell status can be claimed. `OnExit()` is cleanup and should
not be treated as a status channel without lifecycle verification.

## Shell Examples

Not executed under the read-only stop:

```bash
printf 'BYE\n' | ./ucblogo
echo $? # 0

printf 'BYE 7\n' | ./ucblogo
echo $? # 7

printf '.EXIT 7\n' | ./ucblogo
echo $? # 7

./ucblogo Suite.lg
echo $? # 0..255 selected by the primitive
```

Invalid status example:

```bash
printf 'BYE 256\n' | ./ucblogo
# BAD_DATA/no exit from the status check; EOF fallback must not be reported
# as preservation of 256.
```

## Conflicts and Counterevidence

- **BYE compatibility vs clarity:** optional status preserves bare BYE but
  overloads an old command.
- **`.EXIT` separation vs duplication:** explicit and stable-BYE-friendly, but
  a new API requiring shared cleanup/status logic.
- **Invalid status shell result:** rejecting 256 does not itself guarantee a
  shell failure code 1 if evaluation reaches EOF and bare BYE fallback exits 0.
- **Non-POSIX:** 0..255 is explicit on POSIX-like native terminals but not a
  universal C/WX contract [E20].

## Constraints and Dependencies

- Native status is meaningful only when the host launches a process and reads
  `$?`/`%ERRORLEVEL%`.
- Status must be validated before `exit`.
- WX needs status storage and `start`/`OnRun` propagation.
- `prepare_to_exit()` currently accepts no status and calls `wxLogoExit(0)`.
- `.EXIT` needs `globals.h`, `init.c`, and help/docs entries.
- Bare BYE must remain status 0.
- Live build/test, shell, catch, load, and WX behavior remain unverified.

## Unknowns and Unverified Items

1. Live shell `$?` for bare BYE, status BYE, `.EXIT`, procedure/load/EOF.
2. WX status propagation and close-event lifecycle.
3. Whether upstream chooses enhanced BYE or dedicated `.EXIT`.
4. Whether invalid status is catchable-only `BAD_DATA` or guaranteed shell
   failure.
5. Windows/MinGW status conventions beyond 0..255.
6. Whether native cleanup should use `exit`, `_exit`, or `_Exit`.

## Search Coverage and Limitations

Searched exact submodule source for `lbye`, `BYE`, `.EXIT`, `exitstatus`,
`errorlevel`, `_exit`, `_Exit`, arity fields, `OK_NO_ARG`, `pos_int_arg`,
`NOT_THROWING`, `loadstream`, `ufun`, `prepare_to_exit`, `wxLogoExit`,
`wx_leave_mainloop`, `OnRun`, `OnExit`, startup/loading, and existing suite
BYE. Used `get_help.py bye`. Consulted POSIX exit, GNU libc exit status,
wxWidgets application shutdown, and Microsoft exit constants.

This is static/source evidence plus public primary documentation, not runtime
validation.

## Planning Handoff

**Decision questions**

1. Enhance BYE or add separate `.EXIT`?
2. Is native-terminal status a gate without WX status in the same gate?
3. What shell policy governs invalid status?

**Recommendation**

Use **BYE optional status** as the native-terminal design gate unless upstream
explicitly requests a dedicated primitive:

- Bare BYE remains status 0.
- It uses the existing exit/load/procedure branches.
- It needs only one primitive-arity change and status validation.
- `.EXIT` remains a clean alternative but adds API and duplicate exit handling
  unless shared.

Approve native only with a `0..255` range and negative/>255 `BAD_DATA`.
Keep WX status propagation as a separate implementation gate. Choose `.EXIT`
only if upstream explicitly prefers exact-one-argument separation.

## Upstream Maintainer Brief Candidate

- **Logo need:** let native Logo scripts request process success/failure through
  `BYE status` or dedicated `.EXIT status`.
- **Why upstream may welcome it:** bare BYE remains unchanged and shell scripts
  gain a small 0..255 status contract.
- **Compatibility boundary:** native status 0..255; WX needs verified status
  propagation and frame close is not currently a status channel.
- **Evidence still needed:** live native `$?`, procedure/load/EOF behavior,
  invalid-status catch behavior, and WX app exit propagation.
- **Recommended gate:** optional status on BYE; `.EXIT` is the explicit API
  alternative.

## Sources

- `/home/jeff/ucblogo-copilot/ucblogo-code/coms.c:316-350`
- `/home/jeff/ucblogo-copilot/ucblogo-code/init.c:34-40,125,206,320,369`
- `/home/jeff/ucblogo-copilot/ucblogo-code/main.c:187-192,256-273,288-320`
- `/home/jeff/ucblogo-copilot/ucblogo-code/error.c:108-116,136-151`
- `/home/jeff/ucblogo-copilot/ucblogo-code/paren.c:398-406`
- `/home/jeff/ucblogo-copilot/ucblogo-code/eval.c:620-653,1493-1504`
- `/home/jeff/ucblogo-copilot/ucblogo-code/lists.c:496-528`
- `/home/jeff/ucblogo-copilot/ucblogo-code/print.c:376-379`
- `/home/jeff/ucblogo-copilot/ucblogo-code/files.c:396-402,428-526`
- `/home/jeff/ucblogo-copilot/ucblogo-code/wrksp.c:1854-1858`
- `/home/jeff/ucblogo-copilot/ucblogo-code/wxMain.cpp:68-69`
- `/home/jeff/ucblogo-copilot/ucblogo-code/wxTerminal.cpp:211-264,412-418,2718-2723`
- `/home/jeff/ucblogo-copilot/ucblogo-code/helpfiles/bye`
- `/home/jeff/ucblogo-copilot/ucblogo-code/docs/ucblogo.texi:6488-6492`
- `/home/jeff/ucblogo-copilot/.github/skills/ucb-logo-help/scripts/get_help.py`
- Open Group, “exit - terminate a process,” POSIX.1-2017/Issue 7, 2018 edition:
  https://pubs.opengroup.org/onlinepubs/9699919799/functions/exit.html
- GNU C Library, “Exit Status,” The GNU C Library manual:
  https://sourceware.org/glibc/manual/2.44/html_node/Exit-Status.html
- wxWidgets, “Application Shutdown”:
  https://docs.wxwidgets.org/3.3.0/overview_app.html
- Microsoft Learn, “EXIT_SUCCESS, EXIT_FAILURE,” updated 2022-10-26:
  https://learn.microsoft.com/en-us/cpp/c-runtime-library/exit-success-exit-failure?view=msvc-180
