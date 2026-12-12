# Test Plan: Native wx Logo Ollama Agent MVP

**Status:** Superseded on 2026-12-12 by [Plan v2](./native-wx-logo-agent-mvp-v2.md)
**Task ID:** `WX-LOGO-AGENT-TP1`
**Target branch:** `experimental/wx-stdio`
**Source base revision:** `1d0ca6560afc996b029f034e56f6d60271e30744`
**Historical P0A setup revision:** `003cc461d29195cf6b529d4a68e34ee171c25830`
**Current source HEAD:** `1d0ca6560afc996b029f034e56f6d60271e30744`
**wxWidgets submodule:** `18bf6488604eafc5cc0ec79890ddfdab3798a104`
**Linked Plan:** [Native wx Logo Ollama Agent MVP](./native-wx-logo-agent-mvp.md)
**Plan SHA-256:** `c5dde380fb4d66494e2876950df836f43ee1522195aa768da141ce947fa18d78`
**Implementation authorization:** None in this Test Plan.

## 1. Purpose and Scope

This document specifies deterministic acceptance coverage for the native wx
Ollama MVP. It does not implement tests or source.

The Test Plan shall prove:

- `ASKLOGO`, `ASKLOGOMIXED`, `ASKTEXT`, and `MODELREQUEST` expose stable
  primitive syntax and arities.
- direct calls return text or `[status text updated-history]`; they never run
  model output implicitly.
- `/api/chat` requests use `stream:false`, UTF-8 JSON, caller-owned history,
  and the selected model/system prompt.
- loopback-only URLs are enforced before network access; only literal
  `127.0.0.1` and `[::1]` on `/api/chat` are accepted.
- prompt, system, history, and response body limits have exact Logo-visible
  validation behavior.
- HTTP status, malformed JSON, timeout, cancellation, and wrong-model responses
  produce distinct Logo-visible results.
- UCBLogo parity, vertical-bar strings, spaces, quotes, colons, braces,
  backslashes, tabs, and line breaks survive request and response conversion.
- top-level wx backticks dispatch only from a complete, interactively typed
  line at the ordinary `"? "` prompt.
- nested readers, procedure bodies, loaded files, char/line input, and ordinary
  embedded backticks do not dispatch.
- wx remains responsive or safely cancels during network waits.
- terminal and Web/WASM behavior remain unchanged.
- ASAN/UBSAN catches no HTTP, callback, NODE/string, or GC defect in focused runs.
- the interpreter stays single-threaded: no new thread, mutex, or
  cross-thread queue is added.

The implementation shall remain limited to native wx. Terminal and Web/WASM
source changes are excluded. Tools, API keys, redirects, streaming, HTTPS,
binary bodies, remote endpoints, source execution, shell execution, file
mutation, property mutation, and procedure mutation are excluded.

All native validation SHALL use `--disable-objects`. Object/OOP builds are
known buggy and are not usable as baseline or acceptance evidence.

## 2. Test Preflight Card

- Repository identity: host `n1ywb-1/ucblogo-copilot`; source
  `n1ywb-1/ucblogo-code`
- Host repository path: `/home/jeff/ucblogo-copilot`
- Source worktree path: `/home/jeff/ucblogo-copilot/ucblogo-code`
- Host branch: `plan/ollama-wx-agent-2026-12-12`
- Host HEAD: `642bea5fa2764673705a0b99d330a1babfbcd465`
- Host dirty state: Plan, Test Plan, and workflow artifacts are untracked;
  `ucblogo-code` is a modified submodule; the build-policy skill file is
  modified outside the Test Plan scope.
- Source branch: `experimental/wx-stdio`
- Source base: `1d0ca6560afc996b029f034e56f6d60271e30744`
- Historical P0A setup revision:
  `003cc461d29195cf6b529d4a68e34ee171c25830`
- Source dirty state: branch `experimental/wx-stdio` has only the carried
  `Makefile.am` modification and no build/help directories after cleanup
- Target artifacts: this Test Plan and workflow evidence only
- Allowed files: host Test Plan and workflow artifact
- Excluded: source edits, tests, private worktrees, build outputs, generated
  artifacts, commits, pushes, merges, and PRs
- Commit/push/PR permission: none until separate implementation authorization
- Required skills: build/deploy, interpreter development, safe Bash,
  web-testing stale-artifact discipline
- Current stage/revision: Test Plan after Plan approval
- Verification evidence: exact host/source identity and Plan SHA-256

## 3. Scope Guard Card

- Active scope:
  - primitive and result-contract tests;
  - deterministic loopback Ollama fixture tests;
  - parity and Logo-string tests;
  - wx async transport and prefix tests;
  - terminal, wx, and ASAN validation;
  - Plan-maintainer and workflow evidence.
- Excluded:
  - source/test implementation;
  - private HTTP proof worktree;
  - terminal and Web/WASM source changes;
  - tools and automatic execution;
  - push, merge, release, or PR publication.
- Protected hunks: no source hunk is authorized in this stage.
- Human approval boundaries: Test Plan approval is required before TDD
  implementation; implementation approval, code-review acceptance, and
  exact push/PR authority remain separate.
- Stop conditions: stale revision, source drift, outside-scope file, missing
  fixture lifecycle, nondeterministic assertion, unresolved NCR, or active
  Andon.

## 4. Evidence Identity Card

- Repository: `n1ywb-1/ucblogo-copilot`
- Worktree: `/home/jeff/ucblogo-copilot`
- Branch: `plan/ollama-wx-agent-2026-12-12`
- Source worktree: `/home/jeff/ucblogo-copilot/ucblogo-code`
- Source branch: `experimental/wx-stdio`
- Current source HEAD: `1d0ca6560afc996b029f034e56f6d60271e30744`
- Source target base: `1d0ca6560afc996b029f034e56f6d60271e30744`
- Target artifact: `docs/plans/native-wx-logo-agent-mvp-test-plan.md`
- Target Plan: `docs/plans/native-wx-logo-agent-mvp.md`
- Target Plan SHA-256:
  `c5dde380fb4d66494e2876950df836f43ee1522195aa768da141ce947fa18d78`
- Artifact SHA-256: recorded externally at QA time; not embedded as a
  self-referential blob hash
- Checker: independent Development QA
- Verdict: pending fresh QA
- Approval: pending human Test Plan approval
- Linked NCR: `N/A` unless a prior gate defect is found

## 5. Test Artifacts and Fixtures

Implementation shall add only task-owned source, test, help, and documentation
artifacts allowed by the Plan.

The loopback fixture shall be a local Ollama-compatible HTTP server with a high
ephemeral loopback port. It shall:

- bind only to `127.0.0.1`;
- serve `POST /api/chat`;
- reject or explicitly distinguish wrong paths;
- record request bytes without credentials or model weights;
- return compact JSON for success, wrong-model, malformed, and wrong-shape
  cases;
- support a deliberately hung socket and a delayed response for timeout tests;
- clean up its process and port after every run.

The fixture shall not contain real secrets or make external network calls.

### Canonical Ollama payload and system prompts

The request payload fixture shall be semantically:

```json
{
  "model": "hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL",
  "messages": [
    {
      "role": "system",
      "content": "MODE_SYSTEM_TEXT"
    },
    {
      "role": "user",
      "content": "PRINT \"hello"
    }
  ],
  "stream": false
}
```

`MODE_SYSTEM_TEXT` shall be exactly one of:

- `ASKLOGO`: `Respond with UCBLogo source only. Do not include prose, Markdown fences, explanation, or instructions to execute the source.`
- `ASKLOGOMIXED`: `Respond with concise prose and clearly separated UCBLogo source. Label the source section clearly. Do not execute or instruct execution of the source.`
- `ASKTEXT`: `Respond with general text. Do not use or add UCBLogo source instructions unless they are necessary to answer the prompt.`

If a caller supplies optional system text to an ASK word, it shall be appended
to the selected mode-specific text on a separate line, not substituted for it.
The fixed mode-specific text shall always be present. `MODELREQUEST` adds no
text of its own: a non-empty `system-prompt` is the single leading `system`
message verbatim, and the empty word sends no `system` message. The payload's
`model` shall equal
`hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL` as the default `agentmodel`, and `stream` shall be the JSON boolean `false`.

The ASK words shall call `MODELREQUEST` with empty history and the
`AGENTTIMEOUT` global (default 120, integer 1 through 3600). On a 2xx status
they output the text field. On any other status they raise a Logo error whose
message is the diagnostic text, catchable with `CATCH "ERROR`, and output
nothing.

The request contract shall freeze these limits:

- prompt: at most 64 KiB UTF-8;
- fixed plus caller system text: at most 64 KiB UTF-8;
- history: at most 64 pairs and 64 KiB encoded UTF-8;
- HTTP body: at most 1 MiB;
- timeout: integer from 1 through 3600 seconds.

Caller history may contain only `user` or `assistant` roles. A `system` role
is rejected. Each pair must contain exactly two Logo values, and content must
be a Logo word or string.

## 6. Environment and Setup

The implementation stage shall use isolated native build directories:

```sh
autoreconf --install

mkdir -p build-terminal
cd build-terminal
../configure --disable-wx --disable-x11 --disable-objects --disable-docs
make clean
make -j"$(nproc)"
make check
cd ..

mkdir -p build-wx
cd build-wx
../configure --enable-wx --disable-objects --disable-docs
make clean
make -j"$(nproc)"
make check
cd ..
```

The wx ASAN/UBSAN profile shall export the flags before configure:

```sh
mkdir -p build-wx-asan
cd build-wx-asan
export CFLAGS='-O1 -g3 -fsanitize=address,undefined -fno-omit-frame-pointer'
export CXXFLAGS='-O1 -g3 -fsanitize=address,undefined -fno-omit-frame-pointer'
export LDFLAGS='-fsanitize=address,undefined'
../configure --enable-wx --disable-objects --disable-docs
make clean
make
make check
```

The terminal build may disable X11. The wx and ASAN/UBSAN wx builds must
retain wx/X11 GUI support. A `--disable-x11` wx build is not startup, input,
graphics, or backtick-prefix acceptance evidence.

The `make check` ASAN run shall invoke the focused HTTP, callback, parity,
history, timeout, cancellation, and prefix cases; a build-only ASAN pass is
not sufficient evidence for `AGENT-ASAN-01`.

Before trust:

1. record source HEAD and dirty state;
2. record compiler, `wx-config`, Python, ASAN, and X11/display availability;
3. verify the running executable and test fixture correspond to the current
   source/build;
4. start the fixture on an ephemeral loopback port;
5. stop and remove task-owned processes and temporary directories at teardown.

## 7. Acceptance Cases

| ID | Input/setup | Expected result |
| --- | --- | --- |
| AGENT-PRIM-01 | Inspect primitive table for `ASKLOGO`, `ASKLOGOMIXED`, `ASKTEXT`, `MODELREQUEST` | All four words exist with ASK words at 1 to 2 args and `MODELREQUEST` at exactly 4 args. |
| AGENT-DIRECT-01 | Evaluate `ASKLOGO |print hello|` against success fixture | Returns exact text `print "hello`; no implicit print or execution occurs. |
| AGENT-DIRECT-02 | Evaluate `ASKLOGOMIXED` and `ASKTEXT` against success fixture | Each returns exact response text and no implicit execution or mutation. |
| AGENT-DIRECT-03 | Evaluate each ASK word against the 404, malformed-JSON, and delayed fixtures, and with a non-loopback `agenturl` | Each raises a Logo error with text `model not found`, `malformed Ollama JSON`, `request timed out`, and `agenturl must be loopback HTTP` respectively; `CATCH "ERROR` catches it; nothing is output, printed, or executed. |
| AGENT-DIRECT-04 | Set `agenttimeout` to 1 against a 2-second-delayed fixture, then to `0` and `3601` | 1 raises `request timed out` after 1 second; `0` and `3601` raise `timeout must be an integer from 1 through 3600` with no request. Unset default is 120. |
| AGENT-REQUEST-05 | Call `MODELREQUEST` with `||` and then with a non-empty system prompt | The empty word sends no `system` message; non-empty text is the single leading `system` message verbatim. |
| AGENT-SYNTAX-01 | Call each word with zero, missing, extra, or wrong-type arguments | Existing Logo argument-validation behavior or explicit BAD_DATA diagnostics; no network request. `MODELREQUEST` wrong prompt/system types return `invalid prompt or system text`. |
| AGENT-REQUEST-01 | Send `|[brace] "quote" :colon \backslash|` containing braces, quotes, colons, backslashes, and vertical-bar text | Recorded HTTP body is exact JSON, `stream:false`, and parity-clean UTF-8. |
| AGENT-REQUEST-02 | Send caller history and an optional system prompt | Payload has default `model: hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL` or an explicit override, ordered system/user/assistant messages, plus the latest user message and no hidden state. |
| AGENT-REQUEST-03 | Call `ASKLOGO`, `ASKLOGOMIXED`, and `ASKTEXT` against the success fixture | Each payload uses the exact literal mode-specific system instruction above; appended caller system text follows it on a separate line and never removes it. |
| AGENT-REQUEST-04 | Clear history and reuse `MODELREQUEST` | Empty history returns an updated-history list containing only the latest user/assistant pair. |
| AGENT-HISTORY-01 | Validate pairs using `user` and `assistant` roles, then add a success pair | Exact pair layout is preserved and success appends one user/assistant pair. |
| AGENT-HISTORY-02 | Use a `system` role, malformed pair, wrong content type, 65 pairs, or an oversized history | Status `-1`, text `invalid history`, and unchanged history. |
| AGENT-LIMIT-01 | Send prompt/system text over 64 KiB or a wrong prompt/system type | Status `-1`, text `invalid prompt or system text`, unchanged history. |
| AGENT-LIMIT-02 | Return an HTTP body over 1 MiB | Status `-1`, text `response too large`, unchanged history, no Logo NODE response construction. |
| AGENT-LIMIT-03 | Send exactly 64 KiB prompt and exactly 64 KiB fixed-plus-caller system text | Exact limits remain accepted; the first byte over each limit is rejected. |
| AGENT-LIMIT-04 | Return exactly 1 MiB HTTP body with valid `message.content`, then 1 MiB plus 1 byte | Exactly 1 MiB remains accepted; 1 MiB plus 1 is status `-1`, text `response too large`. |
| AGENT-TIMEOUT-05 | Configure timeout exactly 3600 and exactly 3601 seconds | 3600 remains accepted; 3601 is status `-1`, text `timeout must be an integer from 1 through 3600`, unchanged history. |
| AGENT-RESULT-01 | Success fixture returns `{"message":{"content":"PRINT \"hello\""},"done":true}` | Status `200`, exact text, and history appends user/assistant pairs once. |
| AGENT-RESULT-02 | HTTP 404 body `{"error":"model not found"}` | Status `404`, text `model not found`, unchanged history. |
| AGENT-RESULT-03 | HTTP 500 body `{"error":"server failed"}` | Status `500`, text `server failed`, unchanged history. |
| AGENT-RESULT-04 | HTTP 200 malformed JSON | Status `-1`, text `malformed Ollama JSON`, unchanged history. |
| AGENT-RESULT-05 | HTTP 200 wrong-shaped JSON | Status `-1`, text `invalid Ollama chat response`, unchanged history. |
| AGENT-RESULT-06 | HTTP 500 malformed or empty body | Status `500`, raw body or HTTP fallback text, unchanged history. |
| AGENT-TIMEOUT-01 | Timeout `0`, negative, fractional, non-integer, or over 3600 | Status `-1`, text `timeout must be an integer from 1 through 3600`, no socket/request attempt, unchanged history. |
| AGENT-TIMEOUT-02 | Positive timeout of 1 second against a 2-second-delayed loopback socket | Status `-1` after 1 second, text `request timed out`, no result mutation from a callback, unchanged history. |
| AGENT-TIMEOUT-03 | Fixture closes the connection after request headers | Status `-1`, text `transport failure`, unchanged history. |
| AGENT-TIMEOUT-04 | Fixture returns status promptly but stalls reading or draining the response | Status `-1`, text `request timed out`, unchanged history at the positive timeout deadline. |
| AGENT-CANCEL-01 | Window close or evaluator stop while active | Request cancels, status `-1`, text `request canceled`, unchanged history, and no later result mutation. |
| AGENT-LOOPBACK-01 | Configure `http://127.0.0.1:11434/api/chat` and `http://[::1]:11434/api/chat` | Both literal loopback targets are accepted. |
| AGENT-LOOPBACK-02 | Configure `localhost`, `127.0.0.2`, `0.0.0.0`, LAN, IPv6 non-loopback, HTTPS, userinfo, query, fragment, redirect, port `0`, port `65536`, non-numeric port, `/api/generate`, or `/api/chat/extra` | Rejected before socket/network access with text `agenturl must be loopback HTTP`; redirects are never followed. |
| AGENT-PARITY-01 | `|[brace] "quote" :colon \backslash|` | Exact parity-clean external bytes, exact request JSON bytes, and exact returned Logo text. |
| AGENT-PARITY-02 | `|line one` followed by byte `0A` followed by `line two|` | Escaped JSON body round-trips to exact newline content and no corrupt high bytes. |
| AGENT-PARITY-03 | `|tab` followed by byte `09` followed by `inside|` | Escaped JSON body round-trips to exact tab content. |
| AGENT-PARITY-04 | `|café - Привет|` | Exact UTF-8 external bytes round-trip to one exact Logo string. |
| AGENT-PREFIX-01 | Enter `` `l print hello world `` at top-level `"? "` prompt | One `ASKLOGO` request is submitted and source text is returned, not run. |
| AGENT-PREFIX-02 | Enter `` ` print hello world `` at top-level prompt | One `ASKTEXT` request is submitted. |
| AGENT-PREFIX-03 | Enter `` `m print hello world `` at top-level prompt | One `ASKLOGOMIXED` request is submitted. |
| AGENT-PREFIX-04 | Enter backticks later in an ordinary line | No prefix dispatch; line remains ordinary Logo input. |
| AGENT-PREFIX-05 | Enter `READLIST`, `READWORD`, `READRAWLINE`, or `PAUSE` then type a backtick line | No prefix dispatch. |
| AGENT-PREFIX-06 | Type backticks in char input mode or line input mode | No prefix dispatch. |
| AGENT-PREFIX-07 | Put exact backtick text in a procedure body or loaded file | No prefix dispatch and ordinary Logo parsing remains unchanged. |
| AGENT-SAFETY-01 | Fixture returns `erase "workspace`, `shell "id`, or file/property/procedure syntax | Text only; no mutation, process launch, file operation, or implicit `RUN`. |
| AGENT-SAFETY-02 | Procedure calls `ASKLOGO` and returns its text | Named procedures compose directly and no source is executed unless caller invokes `RUN` or `RUNPARSE`. |
| AGENT-WX-01 | Submit a fixture delayed 2 seconds while wx event loop remains active | UI redraw and key input complete within 1 second; timeout/cancel state is delivered within 3 seconds of the configured deadline. |
| AGENT-WX-02 | Complete and cancel requests repeatedly | No stale request completes after a later request or close, and no callback builds or mutates a Logo NODE. |
| AGENT-WX-03 | Type a Logo line, then a backtick line, while a delayed request is active | No second evaluation and no second request start during the wait; exactly one request is recorded by the fixture. |
| AGENT-WX-04 | Inspect the cumulative source diff for `wxThread`, `std::thread`, `pthread_create`, `wxMutex`, and `std::mutex` | The diff adds none of them. |
| AGENT-ASAN-01 | Run `make check` from `build-wx-asan` with the focused HTTP, callback, parity, history, timeout, cancel, and prefix fixture cases | No ASAN/UBSAN HTTP, callback, string, GC, or lifetime defect. |
| AGENT-TERM-01 | Build terminal-only target and run ordinary `shell` behavior | Compile/link succeeds and existing terminal behavior remains unchanged. |
| AGENT-WX-REG-01 | Build wx target and run existing Logo suite and basic startup/input/graphics smoke | Existing wx behavior remains unchanged in focused regressions. |

## 7A. Mapped Small TDD Packets

Every implementation packet SHALL score `1`, `2`, or `3` points. No packet may
score `5` or higher. A 3-point packet SHALL be split if its exact change, test,
file ownership, or review boundary is not unambiguous. Each packet gets a
10-minute timebox and a 5-minute checkpoint. A packet that needs longer is
decomposed further rather than extended.

| Packet | Point | Scope | Deterministic acceptance |
| --- | ---: | --- | --- |
| W0-1 | 1 | Freeze `[status text updated-history]` | Field layout and failure-history rules are exact |
| W0-2 | 2 | Name primitives and prompt strings | P1-1/P1-13 fixtures match exact names and text |
| W0-3 | 2 | Loopback URL verdict table | Every vector returns allow/reject exactly once |
| W0-4 | 2 | History validation table | Valid and malformed history vectors match exact result |
| W0-5 | 2 | Timeout/cancel status | Timeout and cancel return status `-1` unchanged history |
| W0-6 | 2 | Callback plain-C++ payload shape | Payload contains no Logo NODE pointer |
| P1-1 | 2 | Primitive arity suite | Four primitive/arity assertions report `Ok` |
| P1-2 | 2 | Primitive registration/stubs | P1-1 suite passes in no-objects build |
| P1-3 | 2 | Loopback URL parser | URL allow/reject fixture is exact |
| P1-4 | 3 | JSON escape/UTF-8 helper | Unicode/backslash/quote/newline fixture matches bytes |
| P1-5 | 3 | Success/error JSON parser | 200 content, 404 error, malformed, wrong-shape fixtures pass |
| P1-6 | 2 | Redirect policy guard | External redirect is rejected before external reachability |
| P1-7 | 3 | wxWebRequest POST/state skeleton | Dummy Ollama loopback POST receives exact payload through Linux curl backend |
| P1-8 | 2 | Timeout/cancel terminal state | 1-second timeout/cancel return status `-1` unchanged history |
| P1-9 | 2 | History validation | Valid/malformed history vectors pass/fail exactly |
| P1-10 | 3 | Updated-history construction | Success appends one pair; failure copies original history |
| P1-11 | 3 | MODELREQUEST wrapper/result | `[status text history]` exact shape passes |
| P1-12 | 2 | agenturl/agentmodel/agenttimeout globals | Default `hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL`, default timeout 120, and explicit overrides produce exact POST fixture |
| P1-13 | 2 | Append-only system text | Three exact mode/system payloads pass |
| P1-14 | 2 | Ask wrappers | Each wrapper outputs only text on 2xx and raises a catchable Logo error otherwise; no execution occurs |
| P1-15 | 3 | Top-level prompt gate | Only `"? "`, normal mode, complete line dispatches |
| P1-16 | 3 | Backtick substitution | ``, `l`, `m` substitute once; later backticks do not |
| P1-17 | 2 | Nested/read/char/line exclusion | Nested modes dispatch zero requests |
| P1-18 | 2 | `tests/AgentOllamaFixture.py` only | 200/404/malformed/timeout fixtures are deterministic and loopback-only; the fixture process records exact request bytes |
| P0B | 2 | `/api/chat` JSON request/response contract | 200 content, 404 error, malformed/wrong-shape, and exact stream:false payload fixtures pass |
| P0C | 3 | Single-threaded event-loop re-entry and callback boundary for P1-7/P1-8 | P1-7 callback state and P1-8 timeout/cancel pass with no new thread and no Logo NODE callback mutation |
| P1-19A | 1 | `helpfiles/httppost` syntax/safety hunk | Named help page passes manual/help checks |
| P1-19B | 1 | `helpfiles/modelrequest` syntax/result hunk | Named help page passes manual/help checks |
| P1-19C | 1 | `helpfiles/asklogo` syntax/safety hunk | Named help page passes manual/help checks |
| P1-19D | 1 | `helpfiles/asklogomixed` syntax/safety hunk | Named help page passes manual/help checks |
| P1-19E | 1 | `helpfiles/asktext` syntax/safety hunk | Named help page passes manual/help checks |
| P1-19F | 1 | `docs/ucblogo.texi` Agent interface section | Manual syntax/safety section passes manual checks |
| P1-20 | 2 | Loopback/UTF-8/source-safety threat review | Independent PASS/BLOCKED with residual list |
| R1 | 2 | Primitive integration reduce | No-objects terminal and wx P0A/P1 arity smoke pass |
| R2 | 3 | HTTP/JSON/history integration | `tests/AgentOllamaFixture.py` success/error/timeout suite passes through Linux curl backend |
| R3 | 2 | Prefix integration reduce | Top-level-only key test passes |
| R4 | 3 | Aggregate integration/review | No-objects build, ASAN/UBSAN, docs, threat suite pass |

## 8. Red/Green Disposition

Red tests shall fail for absence or wrong behavior, not because the test fixture
is missing or the runtime is stale.

Before production edits, the worker shall run the smallest intended-red
case and capture:

- exact source revision;
- executable artifact identity;
- fixture URL and recorded request bytes;
- individual Logo test result;
- one clear failing assertion.

Green shall require:

- all focused red cases pass;
- no source text is implicitly executed;
- no network request occurs for local validation/syntax failures;
- no stale history or stale async result survives a timeout/cancel/reuse;
- wx and terminal target checks pass independently;
- ASAN smoke passes.

Refactors are permitted only after green and shall preserve the same focused
test evidence.

## 9. Validation Commands

Implement Tests shall run the narrowest existing native suite or Logo
reproducer before broadening.

```sh
mkdir -p build-wx
cd build-wx
../configure --enable-wx --disable-objects --disable-docs
make clean
make -j"$(nproc)"
make check
```

The final implementation stage shall run the isolated terminal, wx, and ASAN
commands specified in section 6.

The shared dummy Ollama server shall start and stop only inside the focused
test harness. Fixture lifecycle, exact test names, and any C++ unit harness
remain implementation details to be frozen in TDD packets.

## 10. Red Test Exit Criteria

A red run is setup-valid only if:

- the source/build revision matches the packet;
- the executable and fixture correspond to current source;
- the test harness reaches the target assertion;
- failure is caused by missing/wrong Logo behavior;
- no stale executable or generated artifact is involved.

A setup failure blocks TDD rather than becoming an expected red result.

## 11. Green and Regression Exit Criteria

Implementation is ready for code review only after:

- primitive and direct-call cases pass;
- HTTP and JSON fixture cases pass;
- loopback and parity cases pass;
- nested-reader and prefix isolation cases pass;
- print-only/source-safety cases pass;
- wx responsive/cancel and ASAN focused checks pass;
- existing terminal `shell` behavior remains unchanged;
- existing wx startup/input/Logo suite checks remain unchanged;
- no tracked file outside task-owned source/test/help/docs scope is changed;
- aggregate QA revision matches the exact implementation commit range.

## 12. Residual Risks

- `wxWebRequest` availability and backend differences across platforms;
- async callback and cancellation ordering;
- JSON size and escape correctness;
- Logo NODE lifetime and ASAN fake-stack roots;
- top-level prompt state in pause/read/error paths;
- terminal and wx build isolation;
- real Ollama availability and model behavior;
- no browser or WASM coverage by this MVP.

## 13. Human Approval Boundaries

No implementation starts after this document alone. Separate approval is
required for:

1. Test Plan acceptance;
2. TDD implementation start;
3. code-review acceptance;
4. exact push/PR authority.
