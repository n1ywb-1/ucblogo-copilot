# Plan v2: Native wx Logo Ollama Words on Blocking HTTPPOST

**Status:** Proposed; not yet reviewed by QA or approved
**Planned:** 2026-12-12 UTC
**Stage:** Plan
**Supersedes:** [native-wx-logo-agent-mvp.md](./native-wx-logo-agent-mvp.md)
and [its Test Plan](./native-wx-logo-agent-mvp-test-plan.md)
**Target repository:** `n1ywb-1/ucblogo-code`, branch `experimental/wx-stdio`
**Host plan repository:** `n1ywb-1/ucblogo-copilot`, branch
`plan/ollama-wx-agent-2026-12-12`

## Goal

Let a UCBLogo user in the wx build ask a local Ollama model for Logo source,
mixed prose and source, or plain text, from the prompt or from inside a
procedure. Nothing the model returns is ever run automatically.

## Decisions Already Made

The human decided these on 2026-12-12. Packets do not reopen them.

* The request may block. The window does not repaint and Stop does not
  respond until the reply arrives or the timeout expires. This is accepted
  for the MVP.
* Logo stays single-threaded. No thread, mutex, or queue is added.
* The evaluator, reader, and parser are not changed.
* On failure the ASK words raise an ordinary Logo error, catchable with
  `CATCH "ERROR`.
* The ASK words take their timeout from a global, `AGENTTIMEOUT`, default 120.

## What Already Exists

A working transport is already written on branch
`investigate/http-2026-12-12` in the source repository:

* `bdd1bdd` "wx: add httppost primitive": `http.cpp` (259 lines), plus
  registration in `init.c`, `globals.h`, `Makefile.am`, and
  `helpfiles/httppost`.
* `db946d1` "wx: strip Logo parity from HTTP arguments".

It provides `HTTPPOST url body` and `(HTTPPOST url body timeout)`, returning
`[status body]`. It uses the blocking `wxHTTP` class, sends the body as
`application/json`, and raises a Logo error on a bad URL or transport
failure.

Recorded evidence, from
[the earlier research note](../research/ucblogo-shell-ollama-http-2026-12-12.md)
(items E15 to E17): a dummy server received the exact JSON and returned
HTTP 200, and real Ollama `/api/generate` returned HTTP 200 with
`print hello world` in the reply. That evidence was not re-run for this Plan.

Checked for this Plan: `git merge-tree` reports that `db946d1` merges onto
`experimental/wx-stdio` at `1d0ca65` with no conflict. The source worktree
has one uncommitted line in `Makefile.am`, so the commits are applied in a
separate worktree, not on top of that change.

## Layer 1 Status

Done on 2026-12-12, test-first, on local branch `copilot/wx-httppost` at
`cbb557c818a64fdc07153ae4b1822721e6b16607` in worktree
`.worktrees/wx-httppost`. Not pushed, not reviewed, no independent QA.

The branch is `experimental/wx-stdio` at `1d0ca65` plus six commits: the two
proof commits, a red test commit, and one commit each for the host check,
the size cap, and silencing debug output.

Checks run on that revision, wx build configured with
`--enable-wx --disable-objects --disable-docs --disable-x11`, run headless
with `xvfb-run`:

* `tests/UnitTests-Http.lg`: 8 of 8 pass. Six of them failed before the host
  check was added.
* A canned reply returns `[200 {"response":"OK"}]` and the listener received
  the exact POST.
* A reply of exactly 1048576 bytes is returned; one byte more raises
  `HTTP response is too large`. Before the cap, the larger reply was
  returned in full.
* No debug line is printed. Before the change, the same runs printed 542.
* Real Ollama `/api/chat` returned status 200 with content
  `print "hello world`.
* The terminal build compiles and has no `HTTPPOST`.

Not run: AddressSanitizer, a stalled-server timeout, and the rest of the
existing unit suites in the wx build.

Things learned that change this Plan:

* `wxHTTP` cannot reach IPv6 addresses, so `[::1]` never worked. The
  primitive now accepts only host `127.0.0.1`.
* The build must be in-tree. An out-of-tree build crashes in `makehelp`.
* Drive wx test runs by loading a Logo file named on the command line and
  writing results to a file. Piping commands to the stdio bridge dropped the
  first line.
* `tests/UnitTests.lg` stops loading at the OOP suite in a
  `--disable-objects` build, so every suite listed after it is silently
  skipped. The HTTP suite is loaded before it for that reason.

## Design

Two layers. The C++ layer is the existing proof with three small changes.
Everything else is Logo.

### Layer 1: `HTTPPOST` (C++, wx only)

Keep the proof as written, then:

1. Accept only host `127.0.0.1`. Any other host, including `localhost` and
   `[::1]`, raises a Logo error with the message
   `HTTPPOST: only host 127.0.0.1 is supported`. This check lives in C++
   because a check written in Logo could be bypassed by calling the
   primitive directly.
2. Stop reading and raise `HTTP response is too large` once the body passes
   1 MiB.
3. Turn off the `HTTP_DEBUG` output to stderr.

### Layer 2: Logo library procedures

Added under `logolib/`, one file per procedure, as the library already does.

| Word | Inputs | Output |
| --- | --- | --- |
| `MODELREQUEST` | prompt, system text, history, timeout | `[status text updated-history]` |
| `ASKLOGO` | prompt, optional extra system text | text |
| `ASKLOGOMIXED` | prompt, optional extra system text | text |
| `ASKTEXT` | prompt, optional extra system text | text |

Globals, each with a default set on first use:

```logo
make "agenturl "http://127.0.0.1:11434/api/chat
make "agentmodel "hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL
make "agenttimeout 120
```

`MODELREQUEST` behavior:

* Builds one JSON body: `model`, `messages`, `stream` set to `false`.
  `messages` is the system text if it is not empty, then the history pairs
  in order, then the prompt as a `user` message.
* History is a list of `[role content]` pairs. `role` is `user` or
  `assistant`. Anything else raises the Logo error `invalid history`.
* Calls `HTTPPOST` through a one-line Logo wrapper, `AGENT.POST`, so tests
  can replace the wrapper and run with no network.
* On a 2xx status, `text` is the reply's `message.content` and
  `updated-history` is the history plus the new `user` and `assistant`
  pairs.
* On any other status, `text` is the reply's `error` string if there is one,
  otherwise the raw body, and the history is returned unchanged.
* A transport failure is whatever Logo error `HTTPPOST` raised. It is not
  caught.
* A 2xx reply without a `message.content` string raises the Logo error
  `invalid Ollama chat response`.

ASK word behavior:

* Each calls `MODELREQUEST` with its fixed system text, empty history, and
  `:agenttimeout`. Extra system text from the caller is added on a new line
  after the fixed text and never replaces it.
* On a 2xx status it outputs the text. On any other status it raises a Logo
  error whose message is the text.
* Fixed system text:
  * `ASKLOGO`: `Respond with UCBLogo source only. Do not include prose, Markdown fences, explanation, or instructions to execute the source.`
  * `ASKLOGOMIXED`: `Respond with concise prose and clearly separated UCBLogo source. Label the source section clearly. Do not execute or instruct execution of the source.`
  * `ASKTEXT`: `Respond with general text. Do not use or add UCBLogo source instructions unless they are necessary to answer the prompt.`

Helper procedures, also in Logo: one that turns a Logo string into a JSON
string literal, and one that pulls a named string field out of a JSON reply
and undoes its escapes.

## Not In The MVP

* Backtick prefixes at the prompt. They are the only part that would touch
  the line-input path. Typing `print asktext "|...|` works without them.
* `wxWebRequest`, a responsive window during a request, and cancelling a
  request.
* HTTPS, redirects, API keys, streaming, tool calls, non-loopback hosts.
* The terminal and Web builds.
* Byte limits on the prompt, system text, and history.

## Packets

Nine packets. Each has one owner file set and one check. A1, A2, and A3 are
done; see Layer 1 Status. Tracks A and B do
not depend on each other until E1.

| ID | Pts | Files | Depends on | Check |
| --- | ---: | --- | --- | --- |
| A1 | 1 | none new; cherry-pick `bdd1bdd` and `db946d1` | none | wx build with `--disable-objects` succeeds and `HELP "HTTPPOST` prints the help text |
| A2 | 2 | `http.cpp`, `helpfiles/httppost` | A1 | A non-loopback URL raises the loopback error with no connection attempt; a loopback URL still returns `[200 ...]` from the dummy server |
| A3 | 2 | `http.cpp` | A2 | A reply over 1 MiB raises `HTTP response is too large`; nothing is written to stderr on a normal request |
| B1 | 2 | `logolib/` JSON-string helper, `tests/UnitTests-Agent.lg` | none | Quote, backslash, newline, tab, and brackets encode to the exact expected text |
| B2 | 3 | `logolib/` JSON-field helper, `tests/UnitTests-Agent.lg` | none | `message.content` and `error` are extracted and unescaped from fixed sample replies; a reply without the field is reported as missing |
| B3 | 3 | `logolib/modelrequest`, `logolib/agent.post`, `tests/UnitTests-Agent.lg` | B1, B2 | With `AGENT.POST` replaced by a stub: exact request body, 2xx result, 404 result, history appended only on 2xx, `invalid history` error |
| B4 | 2 | `logolib/asklogo`, `logolib/asklogomixed`, `logolib/asktext`, `tests/UnitTests-Agent.lg` | B3 | With the stub: each word sends its fixed system text, outputs text on 2xx, and raises a catchable error on 404 |
| C1 | 2 | `helpfiles/modelrequest`, `helpfiles/asklogo`, `helpfiles/asklogomixed`, `helpfiles/asktext`, `helpfiles/Makefile.am`, `docs/ucblogo.texi` | B4 | Each help page prints; the manual builds |
| E1 | 2 | none | A3, B4 | In the wx build: `print asklogo "|...|` returns text from the dummy server and from real Ollama, and nothing is run |

Order: A1, A2, A3 in sequence, because they share `http.cpp`. B1 and B2 in
parallel. Then B3, then B4, then C1. E1 last. B1 through B4 share
`tests/UnitTests-Agent.lg`, so B1 and B2 each add a separately named section
and are applied one after the other.

B2 is the packet most likely to be too big. If it is, split it into "find
the field" and "undo the escapes".

Worker route, stop rules, the 10-minute timebox, and the step-by-step worker
card are the ones written in the superseded Plan under "Worker stop rules",
the TDD route, and "Worker step-by-step". They stay there until they move
into the shared workflow contract, which is proposed in
[n1ywb-1/ucblogo-copilot#72](https://github.com/n1ywb-1/ucblogo-copilot/issues/72).

## Acceptance

1. `HTTPPOST` works as the proof did and refuses non-loopback hosts.
2. The four words exist, behave as the Design section says, and never run
   model output.
3. The Logo unit tests for B1 through B4 pass with no network.
4. E1 passes against the dummy server and real Ollama.
5. The existing Logo test suite still passes in the terminal and wx builds
   with `--disable-objects`.
6. The source diff adds no thread, no evaluator change, and no change to
   `wxTerminal.cpp`.
7. One wx build with AddressSanitizer runs the B tests and E1 with no
   report.

## Risks And Unknowns

* **Non-ASCII text.** Logo marks some bytes with a parity bit, and the proof
  strips it on the way out. Whether accented or non-Latin text survives the
  round trip in both directions is not known. B1 and E1 each include one
  such case to find out; the MVP only promises ASCII.
* **Reply parsing in Logo.** Walking a reply character by character is
  simple but may be slow on a long reply. Not measured.
* **Blocked window.** A slow model freezes the window for up to
  `AGENTTIMEOUT` seconds. Accepted, and stated in the help text.
* **`wxHTTP` timeout behavior.** The proof sets a timeout, but a stalled
  server has not been tested. A2 or E1 should try one.
* **Redefining `AGENT.POST` in tests.** Assumed to work because it is an
  ordinary Logo procedure; B3 confirms it first.
* **Model name.** The default `agentmodel` is whatever is installed locally
  today. Upstream may want a neutral default.
* **Open source-side NCR.**
  [n1ywb-1/ucblogo-copilot#67](https://github.com/n1ywb-1/ucblogo-copilot/issues/67)
  blocked the old plan's `wxWebRequest` packet. This Plan does not use
  `wxWebRequest`; the human decides whether that closes or retargets it.

## Scope And Approvals

* Allowed now: this Plan and the workflow-run record.
* Not allowed until approved: any source edit, cherry-pick, build, commit,
  push, or pull request.
* This Plan folds the test handoff into the Packets and Acceptance sections
  instead of a separate Test Plan document. That is a deviation from the
  five-stage flow and needs the human's approval.
* Needed next: independent QA of this Plan, then the human's Plan approval.

<!-- Co-authored by GitHub Copilot (model per session notice: claude-fable-5.2; reasoning effort unavailable). Scope: this Plan. Energy (kWh) and CO2: unavailable; no measured data. -->
