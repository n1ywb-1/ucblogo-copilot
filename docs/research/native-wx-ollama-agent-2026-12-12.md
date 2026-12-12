# Research Findings: Native wx Ollama Agent UX and MVP Architecture

**Status:** Partial
**Researched:** 2026-12-12 (UTC)
**Question:** What simple, composable Logo-facing MVP can combine a wx-native
Ollama request path, plain generated-text/Logo-source modes, and explicit
execution boundaries without becoming an agent framework?

**Scope and assumptions:** Read-only research at host HEAD
`97585c7ff80069ad47f3d0708c5f6c234c61de12` on branch
`plan/ollama-wx-agent-2026-12-12`. The pre-write worktree was clean with no
staged diff. This pass considered the existing host shell/HTTP report, the
UCBLogo wx and parser sources, the four explicitly supplied private
worktree evidence files, and public Ollama API documentation. It did not
change source, tests, plans, private worktrees, or existing reports.

The MVP scope is deliberately narrow:

* three user-facing words: one for Logo source only, one for mixed Logo and
  prose, and one for general prose/text;
* one general model-request word, if it is needed for transport and repeated
  calls;
* only local endpoint and model configuration variables;
* explicit prompt, optional system-prompt, and explicit history inputs;
* `stream:false`;
* no tool registry, tool execution, dynamic agent factory, or hidden chat
  personality;
* no automatic execution of model-generated source.

## Key Findings

1. **Three non-ambiguous likely Logo-facing words are recommended for the
   MVP:** `ASKLOGO`, `ASKLOGOMIXED`, and `ASKTEXT`.

   - `ASKLOGO` is for responses intended to be UCBLogo source only.
   - `ASKLOGOMIXED` is for responses containing explanation and Logo source.
   - `ASKTEXT` is a general, non-Logo-specific answer mode.
   - `ASK` is not a safe general name in this repository: an optional
     `OBJECTS` build already registers `ASK` as a two-input object primitive
     ([`ucblogo-code/init.c:103-105`](../../ucblogo-code/init.c)).
   - A focused source search found none of the candidate names
     `ASKLOGO`, `ASKLOGOMIXED`, `ASKTEXT`, or `MODELREQUEST` in the current
     UCBLogo primitive table.

   These are recommendations for a future interface, not names already
   present in UCBLogo.

2. **A general lower-level request word is useful, but it should not own an
   Ollama personality.** A likely spelling is `MODELREQUEST`.

   Candidate syntax:

   ```logo
   asklogo prompt
   (asklogo prompt system-prompt)

   asklogomixed prompt
   (asklogomixed prompt system-prompt)

   asktext prompt
   (asktext prompt system-prompt)

   (modelrequest prompt system-prompt history timeout)
   ```

   The core words may use fixed mode instructions and optional explicit system
   text. `MODELREQUEST` should remain mode-neutral. It should accept a prompt,
   optional system prompt, optional explicit history, and optional timeout,
   while using `AGENTURL` and `AGENTMODEL` for endpoint/model defaults.

3. **The core words should be operations, not a hidden agent personality.**
   On success they should output text/source as a Logo word or string:

   - `ASKLOGO` returns source text only; it must not print or run it silently.
   - `ASKLOGOMIXED` returns mixed text; it must not extract or execute source.
   - `ASKTEXT` returns general text.
   - Transport or response-validation failure should be a Logo error or explicit
     failure value, not an empty or misleading answer.

   `MODELREQUEST` can expose machine-relevant state as
   `[http-status text updated-history]`. That shape is more composable than
   silently mutating a global session.

4. **Only local endpoint and model variables belong in the MVP.** The two likely
   globals are `AGENTURL` and `AGENTMODEL`, for example:

   ```logo
   make "agenturl "http://127.0.0.1:11434/api/chat
   make "agentmodel "llama3.2
   ```

   No API-key, tool, temperature, format, personality, or session variable is
   required. Timeout is an optional request argument, not a configuration
   variable. The MVP should default to loopback and reject non-loopback URLs
   unless that boundary is deliberately widened later.

5. **History should be explicit and caller-owned.** A simple Logo representation
   is a list of `[role content]` pairs:

   ```logo
   make "history []
   make "r (modelrequest |My question| || :history)
   make "history item 3 :r
   show item 2 :r
   ```

   The lower-level request can prepend a system message, append the user
   message, and append the assistant response. Clearing history is
   `make "history []`; no `CLEAR-AGENT-HISTORY` primitive is needed. This
   avoids hidden state and permits separate sessions in separate Logo
   variables or procedures.

6. **There is no tool framework in the MVP.** `MODELREQUEST` should send
   system/user/assistant history only. Ollama `tool_calls`, file access,
   shell access, and network actions must not be interpreted or executed.
   Tool definitions and tool-result protocol are outside the MVP.

7. **Users can compose repeatable named procedures without a factory primitive.**
   For example:

   ```logo
   to tutor :goal
     output (asklogomixed :goal |Be concise and identify Logo source separately|)
   end

   to logohelper :goal
     output asklogo :goal
   end
   ```

   Repeated sessions can be wrappers around `MODELREQUEST` and their caller-owned
   `history` list. Dynamic procedure generation is not required for the MVP.

8. **No model response should execute implicitly.** The safest prototype
   behavior is print-only for all text and source modes:

   - `ASKLOGO` asks for source and returns source for a later explicit user
     action.
   - `ASKLOGOMIXED` and `ASKTEXT` never call Logo parsers or runners.
   - Existing `RUNPARSE` may be called explicitly to inspect an instruction
     list.
   - Existing `RUN` is a separate, explicit, and potentially unsafe action.

   `RUNPARSE` validates Logo syntax only to the extent of the parser; it does
   not prove that generated procedures or primitives are safe.

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | `shell` is unsuitable as the preferred wx Ollama integration: its `popen`/line capture path timed out in wx and lost stdout/exit/error fidelity. | Direct observation + documented source | High; replicated in existing report and source | [`ucblogo-shell-ollama-http-2026-12-12.md`](ucblogo-shell-ollama-http-2026-12-12.md), 2026-12-12 UTC | HTTP/request wrapper should not route through `shell`. |
| E2 | Private `HTTPPOST` evidence defines a wx-only generic POST primitive returning `[status body]`. | Documented implementation + direct observation | High; supplied private files are explicit evidence | [`http.cpp:195-267`](/tmp/ucblogo-http-investigation/http.cpp), [`helpfiles/httppost`](/tmp/ucblogo-http-investigation/helpfiles/httppost), 2026-12-12 UTC | Reuse transport and status shape, but extend chat/async/error semantics. |
| E3 | Private HTTP evidence converts Logo strings with `noparity_strnzcpy` before JSON transfer and copies results with `make_strnode`. | Documented implementation | High; direct source observation | [`http.cpp:97-104`](/tmp/ucblogo-http-investigation/http.cpp), [`http.cpp:230-267`](/tmp/ucblogo-http-investigation/http.cpp) | Prompt/history/response parity and GC ownership need explicit handling. |
| E4 | `RUNPARSE` is syntax transformation, while `RUN`/`evaluator` executes. | Documented fact | High; in-source implementation and help | [`parse.c:556-605`](../../ucblogo-code/parse.c), [`RUNPARSE help`](../../ucblogo-code/helpfiles/runparse) | Source generation must stop before execution. |
| E5 | `READRAWLINE` returns exact input as a word and disables special quoting/continuation semantics. | Documented fact | High | [`ucblogo-code/docs/ucblogo.texi:2107-2124`](../../ucblogo-code/docs/ucblogo.texi), [`files.c:550-558`](../../ucblogo-code/files.c), 2026-12-12 UTC | Strongest existing mechanism for a custom exact-text line loop. |
| E6 | `READLIST`/`READWORD`/`READCHAR` have materially different parsing and echo behavior. | Documented fact | High | [`READLIST help`](../../ucblogo-code/helpfiles/readlist), [`READWORD help`](../../ucblogo-code/helpfiles/readword), [`READCHAR help`](../../ucblogo-code/helpfiles/readchar) | Prefix interception should not use them as a default global parser. |
| E7 | `KEYACT` is a per-character callback that evaluates instruction lists and has wx lookahead behavior. | Documented fact | High | [`main.c:136-172`](../../ucblogo-code/main.c), [`wxTerminal.cpp:1180-1203`](../../ucblogo-code/wxTerminal.cpp) | Not reliable as a complete-line magic prefix. |
| E8 | The central wx terminal input path has normal instruction-line and character-input branches. | Documented fact | High | [`wxTerminal.cpp:1180-1245`](../../ucblogo-code/wxTerminal.cpp) | Prefix dispatch belongs in a bounded REPL branch, not every char callback. |
| E9 | `@` is not in UCBLogo's `special_chars`; `RUNPARSE` reserves other punctuation differently. | Documented fact | High | [`logodata.c:27-31`](../../ucblogo-code/logodata.c), [`parse.c:287-289`](../../ucblogo-code/parse.c) | `@ ` is a plausible interactive-only alias with low parser collision. |
| E10 | `ASK` is already registered as an object primitive only in `OBJECTS` builds. | Documented fact | High | [`init.c:103-105`](../../ucblogo-code/init.c), 2026-12-12 UTC | Candidate general word should avoid `ASK`; `ASKTEXT` is safer. |
| E11 | None of `ASKLOGO`, `ASKLOGOMIXED`, `ASKTEXT`, or `MODELREQUEST` is registered in the current primitive table. | Direct observation | High; focused source search | [`ucblogo-code/init.c`](../../ucblogo-code/init.c), 2026-12-12 UTC | Names are future recommendations, not compatibility claims. |
| E12 | Ollama `/api/chat` has system/user/assistant history, `message.content`, `done`, and optional non-streaming mode. | Public primary source | High | [Ollama API chat docs](https://github.com/ollama/ollama/blob/main/docs/api.md#generate-a-chat-completion), 2026-12-12 UTC | Supports explicit history and `stream:false` MVP. |
| E13 | Ollama `/api/generate` supports a prompt, system text, `format`, options, and a response/context result. | Public primary source | High | [Ollama API generate docs](https://github.com/ollama/ollama/blob/main/docs/api.md#generate-a-completion), 2026-12-12 UTC | Alternative one-shot backend; chat is preferable for explicit history. |
| E14 | No native or wasm `BLON`, JSON parser, or JSON primitive matched the in-scope source search. | Direct observation | High for absence in searched source; no exhaustive claim | UCBLogo source/help plus private HTTP files, 2026-12-12 UTC | JSON parsing or a dependency remains an explicit MVP decision. |
| E15 | Private wx HTTP uses `wxHTTP::Connect` and `GetInputStream` synchronously. | Documented implementation | High | [`http.cpp:107-181`](/tmp/ucblogo-http-investigation/http.cpp) | GUI responsiveness, cancellation, and worker integration remain risks. |
| E16 | The private HTTP proof is wx-only and supports plain HTTP, optional timeout, and exact JSON transport. | Documented implementation | High | [`init.c:423-425`](/tmp/ucblogo-http-investigation/init.c), [`helpfiles/httppost`](/tmp/ucblogo-http-investigation/helpfiles/httppost) | Terminal and HTTPS parity are not established. |
| E17 | No matching wasm/Emscripten implementation was found in the relevant UCBLogo source search. | Direct observation | Medium; source search limited to relevant in-scope tree | UCBLogo source tree, 2026-12-12 UTC | Web scope remains unverified. |

## Prefix and Interactive Input

### Recommended prefix

For an interactive REPL-only shortcut, a very-short prefix is more practical
than key callbacks:

* `@ ` — general prose; maps to `ASKTEXT`.
* `@l ` — source-only Logo; maps to `ASKLOGO`.
* `@m ` — mixed prose/source; maps to `ASKLOGOMIXED`.

The rest of the line is passed as prompt text. The prefix should be recognized
only by `stdin` interactive line input. `@l` or `@m` text in loaded files,
procedure bodies, or ordinary instruction lines must remain ordinary Logo.
Requiring a trailing space means a bare word beginning with `@` remains
ordinary input.

`@` is not in UCBLogo's `special_chars` table
([`ucblogo-code/logodata.c:27-31`](../../ucblogo-code/logodata.c), and therefore
is not treated as an arithmetic, bracket, quote, vertical-bar, colon, tilde,
semicolon, or whitespace separator by the parser. This makes `@ ` a better
candidate than `/`, `?`, `:`, `>`, `#`, or `;` for an interactive alias. It is
still a reserved UX convention, not a language-wide character escape.

### Interception mechanism comparison

| Mechanism | Pros | Risks and fit |
| --- | --- | --- |
| Central `reader`/REPL check | Sees a complete line at the exact prompt boundary; can dispatch once and leave ordinary parsing intact | Requires line-prefix recognition in shared reader or wx terminal, and must be limited to interactive stdin |
| `READRAWLINE` | No backslash, vertical-bar, tilde, or continuation processing; returns a single exact line word | Suitable for a custom prompt loop, not a global intercept on the normal REPL |
| `READWORD` | Line-oriented and easy to use | Preserves or transforms tilde/vertical-bar/backslash semantics; less exact for arbitrary prompts |
| `READLIST` | Splits line like bracketed input | Parses quoting/brackets and semicolon differs from ordinary file parsing; poor for exact natural-language prompts |
| `READCHAR` | Exact character-by-character input | Requires a custom char loop and can block or alter echo/line mode; difficult to compose a whole prompt |
| `KEYACT` | wx and terminal character callback support | Fires per character outside normal instruction reads, can re-enter evaluator, steal or duplicate input, and does not own a complete line |

`READRAWLINE` is documented as returning the exact line with no special
meaning for backslash, vertical bar, tilde, or formatting characters
([`ucblogo-code/docs/ucblogo.texi:2107-2124`](../../ucblogo-code/docs/ucblogo.texi)).
The implementation is registered and uses `reader(..., "RAW")`
([`ucblogo-code/init.c:352-355`](../../ucblogo-code/init.c),
[`ucblogo-code/files.c:550-558`](../../ucblogo-code/files.c)). It is a stronger
building block for a custom line loop than `READWORD` or `READLIST`.

`KEYACT` is a character callback, not a line dispatcher. UCBLogo's wx
`OnChar` calls `do_keyact` for characters only when it is not already reading
a normal instruction or character
([`ucblogo-code/wxTerminal.cpp:1180-1203`](../../ucblogo-code/wxTerminal.cpp)).
The callback can evaluate Logo instructions and stores a character in a
lookahead buffer ([`ucblogo-code/main.c:136-172`](../../ucblogo-code/main.c)).
This mechanism is too broad to serve reliably as an ordinary-prompt prefix.

## Ollama Request and Response Representation

`/api/chat` is the preferable MVP protocol if explicit conversation history is
the default. Ollama documents a non-streaming chat request with `model`,
`messages`, and `"stream": false`; each message has `role` and `content`.
The final response contains `message.content` and `done`
([Ollama API docs, Generate a chat completion](https://github.com/ollama/ollama/blob/main/docs/api.md#generate-a-chat-completion),
accessed 2026-12-12).

`/api/generate` is usable for one-shot prompts and has a deprecated `context`
field for conversation memory. It is less suitable for a simple explicit
history model. It returns `response` and `context`
([Ollama API docs, Generate a completion](https://github.com/ollama/ollama/blob/main/docs/api.md#generate-a-completion),
accessed 2026-12-12).

The lower-level result should distinguish transport failure from model failure:

```logo
[http-status text updated-history]
```

For example, status `200` is a successful HTTP exchange, `text` is the
`message.content`, and `history` is the caller-owned history plus the latest
user/assistant pair. Status `0` or a negative/transport status may represent
connection failure; an HTTP non-2xx status remains a separate failure field
with Ollama's error text where available.

The MVP should send no streaming chunks and no tool definitions. The private
`HTTPPOST` prototype already returns `[status body]`, so a model wrapper can
parse the body and preserve HTTP status
([`/tmp/ucblogo-http-investigation/http.cpp:195-267`](/tmp/ucblogo-http-investigation/http.cpp),
[`/tmp/ucblogo-http-investigation/helpfiles/httppost`](/tmp/ucblogo-http-investigation/helpfiles/httppost)).

### JSON response parsing

There was no in-source `BLON`, JSON primitive, or JSON parser symbol found in
the UCBLogo native or wasm search. The private HTTP prototype also contains
only an HTTP transport and does not implement JSON parsing
([`/tmp/ucblogo-http-investigation/http.cpp`](/tmp/ucblogo-http-investigation/http.cpp)).
No matching wasm or Emscripten implementation was found in the relevant
UCBLogo source tree.

The viable MVP parsing options are:

* a small C parser that validates the top-level chat object and extracts
  `message.role`, `message.content`, and `done`; this is small for the chat
  contract but needs complete JSON-string escape handling;
* a vetted JSON library added as a build dependency; it would support general
  JSON and errors but create native/terminal/wx/build-policy tradeoffs;
* for a wasm adapter later, `JSON.parse` via a JS bridge, while retaining a
  native parser or a shared C parser for parity.

A custom parser must decode JSON escapes including `\"`, `\\`, `\n`, `\r`,
`\t`, `\b`, `\f`, `\/`, and `\uXXXX`/surrogate pairs. It must reject malformed
top-level JSON, a missing `message.content`, a non-string content field,
and, in normal chat mode, a result that does not finish (`done:false`) or
does not identify an assistant message. Unrelated fields such as timing and
token counts need not be represented in the Logo result.

The extracted text is a Logo word/string value. UCBLogo's `make_strnode` copies
its input into a Logo string block and participates in Logo allocation
([`ucblogo-code/logodata.c:283-306`](../../ucblogo-code/logodata.c)).
Special characters in generated text need Logo display/transport parity
handling rather than direct shell construction. The private HTTP experiment
shows that Logo parity bytes must be removed with `noparity_strnzcpy` before
wire/JSON transfer
([`/tmp/ucblogo-http-investigation/http.cpp:97-104`](/tmp/ucblogo-http-investigation/http.cpp)).

Ollama's `format:"json"` is not a substitute for the pure-Logo source contract.
It requests a JSON object from the model; `ASKLOGO` needs plain source text.
The system prompt can request no prose/fences, but that instruction is not a
security boundary. `RUNPARSE` is for Logo syntax only and must not execute.

Before an explicit source run, the caller can preserve and inspect the output:

```logo
make "source asklogo |Draw a square|
show runparse :source
```

Only a subsequent, deliberate invocation of `RUN` or an equivalent explicit
action should execute a parsed result. No MVP core word should combine
generation and execution.

## Safe UX and Execution Boundary

### Recommended MVP behavior

The print-only prototype is the lowest-risk default:

| Action | MVP behavior | Why |
| --- | --- | --- |
| `ASKLOGO` | Return source text; interactive UX may print it | Keeps model output visible and avoids implicit side effects |
| `ASKLOGOMIXED` | Return mixed text | It is explanatory text, not an instruction block |
| `ASKTEXT` | Return prose/text | No Logo parsing or execution |
| `MODELREQUEST` | Return status/text/history | Composable and transport-visible |
| Existing `RUNPARSE` | Optional explicit syntax inspection | No model-generated execution |
| Existing `RUN` | Never called implicitly | Explicit user choice only |

There is no practical "run only safe commands" allowlist in a Logo interpreter
because any UCBLogo primitive or procedure can become the target of a source
string. File, shell, turtle, graphics, network, and editor primitives are not
conceptually isolated. A confirmation prompt that shows source is preferable
to a heuristic run-if-safe mode.

The `ASKLOGO` system instruction can say "return UCBLogo source only, with no
Markdown fences or commentary." `ASKLOGOMIXED` can say "separate short prose
from a Logo source block." `ASKTEXT` can have no Logo-specific system
instruction. Optional system text in the core words should be appended to,
not replace, the mode's source-safety instruction.

## Reusable Logo Composition

The MVP toolkit should have no personality registry or agent object. A user
can compose repeatable procedures directly:

```logo
to ask_with_history :question :history
  make "result (modelrequest :question || :history)
  make "answer item 2 :result
  make "newhistory item 3 :result
  output (list :answer :newhistory)
end

to tutor :goal
  output (asklogomixed :goal |Act as a concise Logo tutor|)
end
```

This pattern is illustrative, not a framework: state is a normal Logo list,
wrappers are normal Logo procedures, and the caller decides whether to print,
save, parse, or execute.

There is no need for a factory primitive, tool registry, session object, or
special global chat personality. The lower-level word supplies model-request
composition; ordinary Logo supplies procedures and local variables.

## Options and Trade-offs

### A. Prefix/UI integration

**Recommendation:** central `reader` recognition for `@l `, `@m `, and `@ `,
with rejection outside interactive stdin.

* Pros: complete-line dispatch, no per-character callback, ordinary parser
  remains the default.
* Costs: modifies the shared REPL, wx and terminal input must agree, and an
  interactive-only prefix needs a clear escape/disable policy.

Alternatives: a custom `READRAWLINE` prompt loop or per-character `KEYACT`.
The former preserves exact text but replaces normal REPL behavior; the latter
is fragile for multi-character prefixes and can interfere with normal input.

### B. Ollama endpoint shape

**Recommendation:** `/api/chat` with explicit history and `stream:false`.

* Pros: system/user/assistant history is direct, independent of Ollama's
  deprecated generate `context`, and the response text is easy to identify.
* Costs: chat JSON construction and escaping are more complex than a simple
  generate request.
* Alternative: `/api/generate` for one-shot prompts. It is simpler but history
  depends on Ollama context or caller-built prompt text.

### C. JSON parsing

**Recommendation:** a narrowly scoped native parser for `message.content`,
with a later reusable JSON option only if another JSON primitive is justified.

* Pros: small MVP and one response contract.
* Costs: escape/Unicode correctness and maintenance are significant.
* Alternative: add a JSON library or JS bridge. This is more general but creates
  dependency/build and native/wasm parity decisions.

### D. Generated-source execution

**Recommendation:** print-only and explicit `RUNPARSE`/`RUN`.

* Pros: visible source, no hidden side effects, and no false sense of safety
  from a regex or primitive allowlist.
* Costs: more steps for interactive use.
* Alternatives: explicit confirmation after preview or a future allowlist.
  Both require a human and policy decision; neither is an MVP default.

### E. wx HTTP integration

**Recommendation for a prototype:** keep `wxHTTP` transport behind
`MODELREQUEST`, not behind a shell command.

* Pros: existing wx network component, JSON body support, and status/body
  separation.
* Costs: private evidence shows synchronous `Connect`/`GetInputStream` calls;
  a responsive UI requires worker-thread/event-loop integration.

## Conflicts and Counterevidence

* The existing shell/HTTP report concluded that `shell` is not the preferred
  Ollama API and that a generic HTTP primitive is stronger
  ([`ucblogo-shell-ollama-http-2026-12-12.md`](ucblogo-shell-ollama-http-2026-12-12.md)).
* Private HTTP evidence proves a wx `/api/generate` path, while this report
  recommends `/api/chat` for explicit history. The proof-of-concept transport
  is reusable, but its request construction must be general enough for chat
  messages.
* `READRAWLINE` and central `reader` can preserve exact text, but using one
  does not by itself ensure a responsive wx UI or a safe source executor.
* Ollama may generate plain text outside strict source prompt mode. No system
  prompt or JSON format alone proves source safety.
* No native JSON library or BLON implementation was found, so a custom parser
  or dependency decision remains open.
* No wasm implementation was found in the in-scope source, so wasm findings
  are an architectural gap rather than a tested result.

## Constraints and Dependencies

* Existing private HTTP code is wx-only:
  [`http.cpp`](/tmp/ucblogo-http-investigation/http.cpp),
  [`init.c`](/tmp/ucblogo-http-investigation/init.c),
  [`globals.h`](/tmp/ucblogo-http-investigation/globals.h), and
  [`helpfiles/httppost`](/tmp/ucblogo-http-investigation/helpfiles/httppost).
* The private HTTP primitive accepts plain HTTP URLs and an optional timeout,
  but it does not implement HTTPS, JSON parsing, chat history, worker-thread
  cancellation, or terminal parity.
* UCBLogo `special_chars`, `RUNPARSE`, `READRAWLINE`, `KEYACT`, and the wx
  terminal input code are part of the relevant native implementation.
* Ollama's chat API expects a model name and JSON message array and supports
  `stream:false`; the MVP can rely on a non-streaming local response.
* Public web sources were reviewed; no live network or Ollama service test was
  performed in this pass.
* There is no in-scope source, test, plan, or private-worktree edit
  authorization.

## Merge Risks and Residual Concerns

* **Synchronous wxHTTP blocking:** private evidence uses synchronous
  `Connect`/`GetInputStream`. The UCBLogo evaluator or wx event loop may freeze
  until the request completes.
* **Worker-thread/event-loop integration:** a worker callback must preserve
  Logo GC/evaluator ownership and return on an event-safe boundary.
* **Local-only endpoint:** loopback restrictions can prevent accidental remote
  requests and SSRF; URL validation and DNS behavior remain merge questions.
* **HTTP security:** MVP plaintext HTTP is for loopback only. HTTPS, API keys,
  redirects, credentials, proxies, and certificate policy are separate scope.
* **Parity conversion:** URL/body/history/text data can contain UCBLogo parity
  bytes or Logo vertical-bar encodings. `noparity_strnzcpy`/`make_strnode`
  boundaries need explicit validation.
* **ASAN:** JSON and history-memory handling needs address-sanitizer coverage,
  particularly large responses and UTF-8/escape conversion.
* **Terminal scope:** the private proof is wx-only. Terminal plain HTTP,
  socket/curl dependency, and timeout behavior are not implemented or tested
  in this pass.
* **Web scope:** no wasm fetch/JSON implementation was found. Browser CORS,
  mixed-content, and JS-to-C bridging remain unverified.
* **API key/TLS:** excluded from the MVP and must not be introduced implicitly.
* **Prompt size:** chat history and source responses can exceed Logo buffers or
  HTTP limits; response and request-size bounds remain open.
* **Timeout/cancellation:** HTTP timeout must be bounded and cancellation must
  stop both network I/O and pending UI work.
* **Streaming:** disabled in MVP; no incremental text or cancellation stream
  contract is defined.
* **JSON/Unicode:** malformed JSON, escaped control characters, invalid UTF-8,
  and surrogate pairs can cause wrong text or crashes if not validated.
* **Session size:** history is caller-owned and can grow indefinitely until
  explicitly reset.
* **Model availability:** model names are external state; missing models,
  load delays, and Ollama startup failures are possible.

## Unknowns and Unverified Items

* Final spelling of the three core words and `MODELREQUEST`.
* Whether core operations should always return text or a status/history record
  for repeatable use.
* Whether `/api/chat` or `/api/generate` should be the sole MVP backend.
* Whether history is an explicit list argument, a result from
  `MODELREQUEST`, or both.
* Exact JSON parser/dependency choice and native/wasm shared implementation.
* Whether prefix recognition belongs in central `reader`, a separate wx
  terminal adapter, or an explicit `READRAWLINE` loop.
* Whether loopback-only is a code rule or a user warning.
* Exact timeout/cancellation behavior for wx and terminal.
* UTF-8 and very-large response limits.
* Source confirmation UX, including whether it belongs in Logo words or a wx
  dialog.
* Terminal and web implementation availability and compatibility.

## Search Coverage and Limitations

* Searched UCBLogo source/help for `KEYACT`, `READCHAR`, `READWORD`,
  `READLIST`, `READRAWLINE`, `RUNPARSE`, `PARSE`, `RUN`, `ASK`, `ASKLOGO`,
  `MODELREQUEST`, `JSON`, `BLON`, and wasm/Emscripten terms.
* Inspected the relevant parser, reader, primitive table, wx input, and
  string-construction code.
* Inspected only the four explicitly supplied private worktree evidence files
  and the existing host shell/HTTP report.
* Reviewed public Ollama `/api/generate` and `/api/chat` API documentation.
* Did not perform live Ollama, HTTP, wx, terminal, wasm, ASAN, or build tests
  in this pass.
* No further material in-scope source or public documentation was identified
  after focused searches. Search coverage is bounded and not claimed to be
  exhaustive.

## Planning Handoff

The planning agent should treat the MVP as four semantics, not as an agent
framework:

1. three fixed response modes (`ASKLOGO`, `ASKLOGOMIXED`, `ASKTEXT`);
2. one general, mode-neutral model request (`MODELREQUEST`);
3. two local configuration variables (`AGENTURL`, `AGENTMODEL`);
4. explicit caller-owned history and explicit source execution.

Verified constraints for planning:

* ordinary `reader` and parser behavior must remain unchanged outside interactive
  prefix dispatch;
* `ASK` may collide with optional object-oriented UCBLogo behavior;
* `SHELL` is unsuitable as the core response or HTTP mechanism;
* Ollama history should use chat messages, not hidden state;
* model text must not execute automatically;
* the private HTTP proof is synchronous and wx-only;
* native and wasm JSON/HTTP implementations are not both verified.

Decision questions to leave open for the plan:

* exact candidate name spellings and final core return shape;
* `/api/chat` versus `/api/generate`;
* custom JSON parsing versus a dependency;
* central reader versus a custom prompt loop for `@` prefixes;
* loopback URL policy;
* worker-thread boundary and cancellation contract;
* source preview/confirmation UX;
* terminal, wx, and wasm implementation scope.

## Candidate Upstream Maintainer Brief

* **Logo need:** add a small, reusable model-request toolkit rather than a
  hard-coded chat personality.
* **Why upstream may welcome it:** three clear words cover Logo-source,
  mixed-text/source, and general text answers, while ordinary Logo remains in
  control of state and execution.
* **Exact MVP scope:** one generic model-request operation, two loopback/model
  configuration variables, explicit prompt/system/history inputs, non-streaming
  responses, and no tools or auto-execution.
* **Compatibility position:** ordinary input and scripts remain unchanged,
  `@` prefixes stay REPL-only, and existing `RUNPARSE`/`RUN` semantics remain
  separate.
* **Residual merge risks:** synchronous wx I/O, thread/event ownership,
  native JSON and terminal adapters, loopback security, Unicode/parity, and
  cancellation need focused upstream validation.

## Sources

* [`ucblogo-shell-ollama-http-2026-12-12.md`](ucblogo-shell-ollama-http-2026-12-12.md)
* [`ucblogo-code/init.c:103-105`](../../ucblogo-code/init.c)
* [`ucblogo-code/init.c:352-355`](../../ucblogo-code/init.c)
* [`ucblogo-code/main.c:136-172`](../../ucblogo-code/main.c)
* [`ucblogo-code/files.c:531-600`](../../ucblogo-code/files.c)
* [`ucblogo-code/parse.c:287-310`](../../ucblogo-code/parse.c)
* [`ucblogo-code/parse.c:556-605`](../../ucblogo-code/parse.c)
* [`ucblogo-code/logodata.c:27-31`](../../ucblogo-code/logodata.c)
* [`ucblogo-code/logodata.c:283-306`](../../ucblogo-code/logodata.c)
* [`ucblogo-code/wxTerminal.cpp:1180-1203`](../../ucblogo-code/wxTerminal.cpp)
* [`ucblogo-code/docs/ucblogo.texi:2107-2124`](../../ucblogo-code/docs/ucblogo.texi)
* [`/tmp/ucblogo-http-investigation/http.cpp`](/tmp/ucblogo-http-investigation/http.cpp)
* [`/tmp/ucblogo-http-investigation/init.c`](/tmp/ucblogo-http-investigation/init.c)
* [`/tmp/ucblogo-http-investigation/globals.h`](/tmp/ucblogo-http-investigation/globals.h)
* [`/tmp/ucblogo-http-investigation/helpfiles/httppost`](/tmp/ucblogo-http-investigation/helpfiles/httppost)
* [Ollama API: Generate a completion](https://github.com/ollama/ollama/blob/main/docs/api.md#generate-a-completion), Ollama, GitHub, accessed 2026-12-12 UTC
* [Ollama API: Generate a chat completion](https://github.com/ollama/ollama/blob/main/docs/api.md#generate-a-chat-completion), Ollama, GitHub, accessed 2026-12-12 UTC
