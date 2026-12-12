# Handoff: Native wx Logo Ollama Words

**Written:** 2026-12-12T23:10Z
**For:** a fresh agent with no memory of the earlier session
**Next step owner:** the human decides the Logo design with you before any
Logo code is written

## The Goal In One Paragraph

In the wx build of UCBLogo, a user can ask a local Ollama model for Logo
source, mixed prose and source, or plain text, from the prompt or from a
procedure. Model output is never run automatically. The work has two layers:
a C++ primitive `HTTPPOST` (done) and Logo library words built on it (not
started).

## Read These First, In This Order

1. [Plan v2](../plans/native-wx-logo-agent-mvp-v2.md). This is the current
   plan. Its "Decisions Already Made" and "Layer 1 Status" sections are the
   facts to trust.
2. [The workflow-run record](./native-wx-logo-agent-mvp.md), entries
   QA-2026-12-12-028 through QA-2026-12-12-036 and the last retrospective.
3. [NCR #72](https://github.com/n1ywb-1/ucblogo-copilot/issues/72), process
   findings only. Add to it when you find a process problem.

Do not work from
[the original Plan](../plans/native-wx-logo-agent-mvp.md) or
[its Test Plan](../plans/native-wx-logo-agent-mvp-test-plan.md). They are
superseded. The original Plan is kept only for three sections that Plan v2
points to: "Worker stop rules", the TDD route, and "Worker step-by-step".

## Where Things Are

| Thing | Location | State |
| --- | --- | --- |
| Host repository | `/home/jeff/ucblogo-copilot`, branch `plan/ollama-wx-agent-2026-12-12` | Plans, record, and this handoff committed locally; not pushed |
| Source worktree with the C++ work | `/home/jeff/ucblogo-copilot/.worktrees/wx-httppost`, branch `copilot/wx-httppost`, HEAD `cbb557c818a64fdc07153ae4b1822721e6b16607` | Six local commits on top of `experimental/wx-stdio` at `1d0ca6560afc996b029f034e56f6d60271e30744`; not pushed; built for wx |
| Main source checkout | `/home/jeff/ucblogo-copilot/ucblogo-code`, branch `experimental/wx-stdio` | Has one uncommitted line in `Makefile.am` that is not ours. Leave it alone |
| Earlier proof | branch `investigate/http-2026-12-12` (`bdd1bdd`, `db946d1`), worktree `/tmp/ucblogo-http-investigation` | Already cherry-picked into `copilot/wx-httppost`. Nothing more to take from it |

Two changes in the host repository are not part of this task and were left
uncommitted on purpose: `.github/skills/ucb-logo-build-deploy/references/build-system.md`
and the `ucblogo-code` submodule pointer.

## What Is Done

`HTTPPOST url body` and `(HTTPPOST url body timeout)` return `[status body]`.

* It blocks until the reply arrives or the timeout expires. The human
  accepted that for the MVP.
* It accepts only host `127.0.0.1`. Every other host raises
  `HTTPPOST: only host 127.0.0.1 is supported`.
* A reply over 1048576 bytes raises `HTTP response is too large`.
* Transport problems raise a Logo error, for example
  `HTTP server returned no response`.
* It exists only in the wx build.

Verified on `cbb557c`: 8 of 8 tests in `tests/UnitTests-Http.lg`, a canned
reply, the size cap at the exact boundary, no debug output, one real Ollama
`/api/chat` request, and a terminal build. Details are in Plan v2 under
"Layer 1 Status".

## What Is Not Done

1. **The Logo layer**, packets B1 to B4 in Plan v2: a JSON-string helper, a
   JSON-field helper, `MODELREQUEST`, and `ASKLOGO`, `ASKLOGOMIXED`,
   `ASKTEXT`. The human wants to talk the design through before you start.
   Do not start it on your own.
2. **Help files and manual text** for the new words, packet C1.
3. **End-to-end check**, packet E1.
4. **Checks never run on the C++:** AddressSanitizer, a server that accepts
   the connection and then stalls, and the other unit suites in the wx
   build.
5. **Independent review and QA** of the six source commits and of Plan v2.
   Everything so far has only the author's own checks.
6. **The shared-contract change** drafted in NCR #72. Nothing in
   `.github/` has been edited for it.

## Questions To Settle With The Human First

* Should `MODELREQUEST` let transport errors through as Logo errors (what
  Plan v2 says), or catch them and return status `-1`?
* A real reply looks like
  `{"model":"...","message":{"role":"assistant","content":"print \"hello world"},"done":true,...}`.
  The field helper has to find `content` inside `message` and undo `\"`,
  `\\`, `\n`, `\t`, and `\uXXXX`. How much of that does the MVP need?
* Is non-ASCII text in scope? Nobody has tested it in either direction.
* Is folding the test handoff into Plan v2, with no separate Test Plan,
  acceptable?
* Should the debug trace in `http.cpp` be deleted rather than compiled out?
* What should happen to
  [NCR #67](https://github.com/n1ywb-1/ucblogo-copilot/issues/67)? It
  blocked a `wxWebRequest` packet that Plan v2 no longer has.
* `tests/UnitTests.lg` stops loading at the OOP suite in a
  `--disable-objects` build. Who fixes the loader?

## How To Build And Test

Run everything from the source worktree. Build in the source directory; an
out-of-tree build crashes in `makehelp`.

```sh
cd "/home/jeff/ucblogo-copilot/.worktrees/wx-httppost"
./configure --enable-wx --disable-objects --disable-docs --disable-x11
make -j"$(nproc)"
```

A rebuild after an edit takes about 15 seconds. Before switching the same
directory to the terminal build, run `make clean` first, then
`./configure --disable-wx --disable-x11 --disable-objects --disable-docs`.

To run Logo code in the wx build without a screen, put the code in a file
and name the file on the command line. Have the code write its results to
a file and end with `bye`. Do not pipe commands to standard input; the
stdio bridge dropped the first line when that was tried.

```sh
cd "/home/jeff/ucblogo-copilot/.worktrees/wx-httppost/tests"
LOGOLIB="/home/jeff/ucblogo-copilot/.worktrees/wx-httppost/logolib" \
  timeout 120s xvfb-run -a ../ucblogo "/tmp/your-driver.lg" < /dev/null
```

A driver that runs the HTTP unit suite:

```logo
openwrite "/tmp/unit.txt
setwrite "/tmp/unit.txt
catch "error [load "UnitTests.lg]
show error
catch "error [Tests.Http.Setup]
show error
setwrite []
close "/tmp/unit.txt
bye
```

The first `show error` prints `I don't know how to kindof`. That is the OOP
suite failing to load and is expected in this build. Every test line after
it should end in `Ok`.

A one-shot server that returns a fixed reply, for checks that need one:

```sh
printf 'HTTP/1.1 200 OK\r\nContent-Length: 17\r\nConnection: close\r\n\r\n{"response":"OK"}' > "/tmp/ok.http"
nc -l -N 127.0.0.1 18431 < "/tmp/ok.http" > "/tmp/request.txt" &
```

`xvfb-run` sends the program's standard error to standard output. Test
names in the unit framework must be 45 characters or fewer.

## Rules That Bit Us

* Check what already works before designing. The first plan spent about
  thirty packets on an asynchronous design while a working blocking proof
  sat on another branch.
* Logo is single-threaded and the human wants it kept that way. Add no
  thread, mutex, or queue. Do not change the evaluator, reader, or parser.
* Do not hand-write patches. Edit files with the edit tool and let git
  record the change.
* Keep packets small: 10 minutes each. If one runs over, split it.
* Stage files by name. The in-tree build leaves many untracked files in the
  source worktree.
* Nothing is pushed without the human approving the exact remote, branch,
  and commits.
* Run a command before writing it into a plan.

## Handoff Register

* **QA result:** none independent. Owner checks only: QA-2026-12-12-031
  through QA-2026-12-12-036 in the workflow-run record.
* **Exact revision:** source `copilot/wx-httppost` at
  `cbb557c818a64fdc07153ae4b1822721e6b16607`; host branch
  `plan/ollama-wx-agent-2026-12-12`, the commit that adds this file.
* **Test report:** Plan v2, "Layer 1 Status".
* **Retrospective:** the last "Session Retrospective" in the workflow-run
  record.
* **Unresolved NCRs:**
  [#72](https://github.com/n1ywb-1/ucblogo-copilot/issues/72) (open,
  non-blocking, process);
  [#67](https://github.com/n1ywb-1/ucblogo-copilot/issues/67) (open; its
  subject was removed by Plan v2; needs the human's decision);
  [#66](https://github.com/n1ywb-1/ucblogo-copilot/issues/66),
  [#68](https://github.com/n1ywb-1/ucblogo-copilot/issues/68),
  [#69](https://github.com/n1ywb-1/ucblogo-copilot/issues/69),
  [#70](https://github.com/n1ywb-1/ucblogo-copilot/issues/70) (open, filed
  against the superseded Plan).
* **Residual risks:** unreviewed C++; untested timeout and non-ASCII
  behavior; a frozen window for up to the timeout on a slow model.
* **Andon:** none raised in this session. #67 was recorded earlier as
  blocking and has not been closed.
* **Task-owned processes:** none running. Temporary files under `/tmp` were
  removed. The source worktree is left in place, built for wx.

<!-- Co-authored by GitHub Copilot (model per session notice: claude-fable-5.2; reasoning effort unavailable). Scope: this handoff. Session wall-clock to this file: about 82 minutes (21:48 to 23:10 UTC), including four subagent QA calls. Energy (kWh) and CO2: unavailable; no measured data. -->
