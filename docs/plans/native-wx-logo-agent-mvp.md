# Plan: Native wx Logo Ollama Agent MVP

**Status:** Superseded on 2026-12-12 by [Plan v2](./native-wx-logo-agent-mvp-v2.md); kept for its worker-process sections and history
**Planned:** 2026-12-12 UTC
**Stage:** Plan
**Target repository:** `n1ywb-1/ucblogo-code`
**Host plan repository:** `n1ywb-1/ucblogo-copilot`
**Base source revision:** `1d0ca6560afc996b029f034e56f6d60271e30744`
**Historical P0A setup revision:** `003cc461d29195cf6b529d4a68e34ee171c25830`
**Base host revision:** `642bea5fa2764673705a0b99d330a1babfbcd465`
**Current source worktree:** `experimental/wx-stdio`
**Current source HEAD:** `1d0ca6560afc996b029f034e56f6d60271e30744`
**wxWidgets submodule:** `18bf6488604eafc5cc0ec79890ddfdab3798a104`

## Goal

Add a small native wx agent interface that lets UCBLogo users ask a local
Ollama model for:

* pure UCBLogo source;
* mixed prose and UCBLogo source;
* general non-Logo text.

The same interface should be usable inside Logo procedures, not only from a
Python/JavaScript harness. Keep the implementation as a few composable
primitives rather than a fixed agent personality or tool framework.

## MVP User Interface

### Words

The initial public names are:

```logo
ASKLOGO prompt
(ASKLOGO prompt system-prompt)

ASKLOGOMIXED prompt
(ASKLOGOMIXED prompt system-prompt)

ASKTEXT prompt
(ASKTEXT prompt system-prompt)
```

The exact primitive arities are:

| Word | Minimum args | Default args | Maximum args |
| --- | ---: | --- | ---: |
| `ASKLOGO` | 1 | 1 prompt; optional 2nd system text | 2 |
| `ASKLOGOMIXED` | 1 | 1 prompt; optional 2nd system text | 2 |
| `ASKTEXT` | 1 | 1 prompt; optional 2nd system text | 2 |
| `MODELREQUEST` | 4 | none | 4 |

The ASK words return a Logo string containing the response text. They never
execute model output automatically.

`ASKLOGO` uses a system instruction that requests UCBLogo source only.
`ASKLOGOMIXED` requests prose plus clearly separated UCBLogo source.
`ASKTEXT` requests a general response and does not add Logo-source instructions.

The fixed mode-specific system text is:

* `ASKLOGO`: `Respond with UCBLogo source only. Do not include prose, Markdown fences, explanation, or instructions to execute the source.`
* `ASKLOGOMIXED`: `Respond with concise prose and clearly separated UCBLogo source. Label the source section clearly. Do not execute or instruct execution of the source.`
* `ASKTEXT`: `Respond with general text. Do not use or add UCBLogo source instructions unless they are necessary to answer the prompt.`

Optional caller system text is append-only. It is placed on a separate line
after the fixed mode-specific text; it never replaces or removes that text.
The fixed mode-specific text always remains in the request.

Each ASK word is a thin wrapper over `MODELREQUEST`: it sends the prompt, the
effective system text, empty history `[]`, and the `AGENTTIMEOUT` value, then
inspects the `[status text updated-history]` result.

* On a `200`-`299` status it outputs the `text` field.
* On any other status, including every `-1` local, transport, timeout,
  cancellation, or parse failure, it raises an ordinary Logo error whose
  message is the `text` diagnostic, exactly as `(THROW "ERROR text)` would.
  The error is catchable with `CATCH "ERROR`. No text is output and nothing
  is printed or executed by the word itself.

The ASK words keep no history. Multi-turn use goes through `MODELREQUEST`.

### General lower-level word

The MVP also needs a mode-neutral operation:

```logo
(MODELREQUEST prompt system-prompt history timeout)
```

Result:

```logo
[status text updated-history]
```

`MODELREQUEST` adds no system text of its own. A non-empty `system-prompt` is
sent verbatim as the single leading `system` message; the empty word `||`
sends no `system` message at all. The no-implicit-execution boundary is
enforced by the code path, which never evaluates model output, not by prompt
wording.

`status` is a number:

* `200`-`299`: successful model response;
* `-1`: local validation, transport/request failure, timeout, cancellation,
  window close, evaluator stop, malformed JSON, wrong 2xx shape, or response
  body too large;
* another HTTP status: Ollama HTTP failure.

`text` is a Logo string. On success it is the exact `message.content` string.
The fixed local and parse diagnostics are:

* `timeout must be an integer from 1 through 3600`;
* `agenturl must be loopback HTTP`;
* `invalid history`;
* `invalid prompt or system text`;
* `malformed Ollama JSON`;
* `invalid Ollama chat response`;
* `transport failure`;
* `request timed out`;
* `request canceled`;
* `response too large`.

`updated-history` is the caller-owned explicit history plus the latest user and
assistant messages. It is unchanged for every `-1` result and every non-2xx
HTTP result.

`timeout` is in seconds and must be an integer from 1 through 3600. Zero,
negative, fractional, or out-of-range values are rejected locally as status
`-1` with `text == "timeout must be an integer from 1 through 3600"` and no
socket/request attempt or history change.

Malformed JSON or wrong 2xx response shape is status `-1`: `text` describes
the parse failure and `updated-history` remains unchanged. A response body
larger than 1 MiB is rejected as status `-1` with `text ==
"response too large"` before Logo NODE construction. For every non-2xx HTTP
status, the returned status is the HTTP status and `updated-history` remains
unchanged. If the body is JSON with a string `error` field, `text` is that
error string; if it is malformed or has no `error` field, `text` is the raw
body or `HTTP <status>` for an empty body. Any 2xx status with valid
`message.content` is successful. An expired timeout uses status `-1`, text
`request timed out`, and unchanged history. Request cancellation, window
close, and evaluator stop use status `-1`, text `request canceled`, and
unchanged history. A prompt or system text that is not a Logo word or string,
or that exceeds its byte limit, uses status `-1`, text
`invalid prompt or system text`, and unchanged history.

The MVP freezes these byte limits:

* one prompt or caller system-text argument: at most 64 KiB UTF-8;
* fixed mode text plus caller system text: at most 64 KiB UTF-8;
* explicit history: at most 64 KiB encoded history and at most 64 pairs;
* success/error HTTP body: at most 1 MiB.

`MODELREQUEST` does not send Ollama tools, expose tool calls, execute functions,
or mutate hidden session state.

### Configuration

Use three global variables:

```logo
make "agenturl "http://127.0.0.1:11434/api/chat
make "agentmodel "hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL
make "agenttimeout 120
```

`AGENTTIMEOUT` is the timeout in seconds used by the ASK words and the
interactive prefixes. It defaults to 120 and follows the same integer
1-through-3600 rule as the `MODELREQUEST` timeout argument; an invalid value
makes the ASK word raise
`timeout must be an integer from 1 through 3600` without a request.
`MODELREQUEST` ignores `AGENTTIMEOUT` and uses only its own argument.

The MVP should:

* default to `127.0.0.1`;
* accept only an HTTP URL on literal host `127.0.0.1` or `[::1]`, with a
  numeric port from 1 through 65535 and path `/api/chat`;
* reject hostnames, DNS names, non-loopback IPv4/IPv6 literals, URL userinfo,
  query strings, fragments, schemes other than `http`, and redirects;
* perform no hostname resolution or DNS rebinding lookup in the MVP;
* widen this exact loopback table only through a later separately approved
  security change;
* use `stream:false`;
* use the `MODELREQUEST` timeout argument or `AGENTTIMEOUT` and return
  transport failures.

The P0B request contract is compact JSON in this key and message order:
`model`, `messages`, `stream`, with each message ordered `role`, `content`.
The `messages` array contains the system message first when one exists, then valid
caller-history pairs in their original order, then one `user` pair for the
current prompt. It is followed by JSON boolean `stream:false`. No tools, tool
calls, API key, temperature field, hidden state, or extra session protocol is
included.

No API key, personality, tool registry, temperature framework, or hidden
session variable is in scope.

### History

History is explicit:

```logo
make "history []
make "r (modelrequest |Question| || :history 60)
make "history item 3 :r
show item 2 :r
```

The Logo representation is a list of `[role content]` pairs. Clearing history
is `make "history []`. Named procedures can compose the model words directly:

```logo
to logohelper :goal
  output asklogo :goal
end

to tutor :goal
  output asklogomixed :goal
end
```

Only a Logo list of exactly two-element pairs is valid. `role` must be the
word `user` or `assistant`; `content` must be a Logo word or string. The
`system` role is prohibited in caller history so the request carries at most
one `system` message, the one from the `system-prompt` argument. Valid history is limited to 64
pairs and 64 KiB of encoded UTF-8 history; malformed or oversized history
returns status `-1`, text `invalid history`, and unchanged history.

### Interactive prefixes

The wx MVP should recognize complete-line prefixes at the ordinary prompt:

* `` ` ``: general text;
* `` `l ``: pure Logo source;
* `` `m ``: mixed Logo and prose.

Prefix recognition belongs in a bounded interactive-line path, not `KEYACT`.
Loaded files and procedure bodies must not activate these prefixes.
The prefixes are accepted only from the wx top-level evaluator prompt
(`"? "`), in the ordinary complete-line state, where a complete line is
available and the backtick is the first character the user typed. The adapter
must use all of these predicates together: exact prompt text `"? "`, top-level
evaluator state, no active `READLIST`/`READWORD`/`READRAWLINE`/`PAUSE`,
normal complete-line input, and no char-input or nested line-input state.
It does not pass the sigil itself to Logo syntax.

The check must not run for `READLIST`, `READWORD`, `READRAWLINE`, `PAUSE`, char
input mode, line input mode, procedure bodies, or loaded files. Backticks later
on a line remain ordinary Logo text. Backtick outside this complete,
top-level-interactive context remains ordinary Logo text unless the parser
later receives a separate explicit user-approved meaning.

After the bounded gate accepts a prefix, the adapter constructs and invokes
the matching word with parity-safe Logo string conversion:

* `` ` remaining ``: `(ASKTEXT |remaining|)`;
* `` `l remaining ``: `(ASKLOGO |remaining|)`;
* `` `m remaining ``: `(ASKLOGOMIXED |remaining|)`.

The adapter prints the returned Logo text once to the ordinary wx terminal.
If the word raises a Logo error, the ordinary top-level error message is
shown once and the prompt returns. The adapter never invokes `RUN`, `RUNPARSE`, `SHELL`, file operations, or property,
procedure, or workspace mutation. A later backtick, or a backtick after
whitespace or another character, remains ordinary line text and is not a
second prefix.

## Safety Boundary

The MVP is print-only and source-preview-only.

* `ASKLOGO` returns text for explicit `RUNPARSE` or `RUN`.
* `ASKLOGOMIXED` and `ASKTEXT` return text only.
* No model output is passed to `RUN`, `RUNPARSE`, `SHELL`, file operations, or
  property/procedure mutation implicitly.
* `RUNPARSE` may validate syntax shape but does not prove source safety.
* If source execution is later offered, it requires a separate explicit word
  and a separate reviewed allow/deny policy.

## Implementation Scope

The implementation is source-targeted at `ucblogo-code`, with host-plan
documentation in `ucblogo-copilot`.

Source changes are likely limited to:

* one C++ async HTTP adapter using `wxWebRequest`;
* primitive registration and prototypes;
* minimal chat JSON construction and response parsing;
* Logo string parity conversion;
* explicit result/history representation;
* interactive backtick-prefix dispatch in the wx line-input path;
* help and manual text;
* focused tests and ASAN validation.

Expected source/hunk ownership:

* `http.cpp`: HTTP POST, URL validation, single-threaded callback integration
  with the existing wx event loop,
  response result copying, and parity-safe string conversion;
* `init.c` and `globals.h`: primitive registration and C++/C declarations;
* `wxTerminal.cpp` or a narrowly equivalent wx line-input adapter:
  interactive backtick, backtick-`l`, and backtick-`m` complete-line dispatch;
* `tests/UnitTests-*.lg` or a focused HTTP test fixture:
  primitive syntax, history/result, malformed response, loopback, and
  print-only execution boundaries;
* `helpfiles/httppost`, `helpfiles/asklogo`, `helpfiles/asklogomixed`,
  `helpfiles/asktext`, `helpfiles/modelrequest`, and
  `docs/ucblogo.texi`: user syntax and safety documentation.

Terminal and wasm implementations are excluded from the MVP.

Native MVP validation SHALL use `--disable-objects`. Object/OOP builds are
known buggy and are not usable as baseline or acceptance evidence.

HTTPS, API keys, redirects, streaming, tool calls, binary bodies, and
non-loopback endpoints are excluded.

## Parallel Implementation Map

The implementation will use a maximum of eight concurrent subagents. A packet
is a single, independently reviewable semantic change with one deterministic
check. Estimates use a 1/2/3 point scale:

* `1`: one small hunk or fixture; one focused check.
* `2`: one bounded function plus one fixture/check.
* `3`: one coupled unit with a short implementation and one focused check.

No implementation packet may score above `3`. Every `3` point packet SHALL
be decomposed at Plan revision if an exact change, test, file ownership, or
review boundary is not unambiguous. Five-point, 8-point, 13-point, or
monolithic patches are prohibited. Each packet gets a 10-minute timebox and
a 5-minute checkpoint. A packet that needs longer is too large: it stops and
is decomposed further rather than extended. Unfinished work returns to Plan; it is not silently
expanded or retried as the same packet.

### Worker stop rules

Workers run at a lower effort tier than the supervising lead and reviewer, so
a worker never resolves scope questions itself. Every packet handoff states
the allowed files, the one deterministic check, and these limits. A worker
SHALL stop immediately, without attempting a fix, when any trigger fires:

* the change needs a file or hunk outside the packet's named ownership;
* the change needs a different arity, diagnostic text, limit, or result shape
  than this Plan freezes;
* a named dependency packet is missing, unapplied, or behaves differently
  than its check claims;
* the check needs a fixture, harness, or build change the packet does not own;
* `git diff --stat` against the integration HEAD passes 60 changed lines for
  a 1- or 2-point packet, or 120 changed lines for a 3-point packet;
* `git diff --name-only` lists any file outside the packet's ownership;
* three attempts at the same step have been rejected or failed their check;
* the 5-minute checkpoint arrives without a committed red test;
* the 10-minute timebox expires.

On a stop the worker returns one short escalation and retires: the trigger,
the evidence, the scratch branch and its last commit, and the smallest split or
Plan change it can see. It does not continue in parallel, retry with reworded
output, or widen the change to make the check pass.

The supervising lead owns the response and makes it at the higher tier:

* split the packet into smaller packets with their own ownership and check,
  and assign each to a fresh worker;
* return the question to Plan when it changes frozen behavior, ownership, or
  the dependency map;
* reject the escalation with a specific correction and assign a fresh worker.

The supervisor checks each active packet at its 5-minute checkpoint rather
than waiting for the worker to report. A packet may be split at most three
times; a fourth split is an Andon. Time spent after a trigger fired counts as
a process defect, not as progress.

The map separates semantic units and build ownership so workers do not edit
the same source file concurrently. Each worker has its own scratch worktree,
but packets that touch the same file, `init.c`, `http.cpp`, or
`wxTerminal.cpp`, still run one at a time: each scratch worktree is cut only
after the previous packet on that file is applied, and one Reviewer applies
that file's packets in the stated order.

The critical chain is:
`W0-1 -> P0B/P0C -> P1-7 -> P1-10 -> P1-11 -> R1/R2 -> R4`.
P1-15-P1-17 is the independent interactive path that joins R3 and R4.
P1-18/P1-19A-P1-19F/P1-20 provide fixture, documentation, and threat evidence
after their named dependencies and do not extend the source critical path.

Every implementation packet SHALL follow this TDD route. Nobody writes a
patch by hand; git produces every change that moves between worktrees.

1. The lead creates one scratch worktree and branch per packet,
   `scratch/<packet-id>`, cut from the current integration HEAD, with its own
   build directory. The worker edits files only there.
2. The worker edits the test with the normal edit tool, runs the intended-red
   check in the scratch worktree, and commits the test alone.
3. The worker edits the production code, runs the green check, and commits.
   Refactors are separate commits made only while green.
4. The worker reports the scratch branch, commit SHAs, check output, and the
   output of `git diff --stat` and `git diff --name-only` against the
   integration HEAD. It does not paste or reconstruct a diff.
5. Development Reviewer reads the commits with `git show`, confirms the
   changed files and line counts fit the packet, and either returns
   `REQUEST REVISION` or cherry-picks the commits onto the integration
   worktree and reruns the packet check there, returning `APPLIED`.
6. If a cherry-pick does not apply cleanly, the reviewer aborts it and the
   lead assigns a fresh worker on a fresh scratch worktree cut from the new
   integration HEAD. Nobody resolves conflicts by hand in the integration
   worktree.
7. A separate fresh reviewer performs the final implementation-stage review.

Workers never edit, stage, or commit in the integration worktree. The
reviewer remains the only role that changes the integration branch.

Giving workers an edit tool previously produced a roughly 1000-line
throwaway C++ change. These gates are mechanical and are checked by the
reviewer and lead, not left to the worker's judgement:

* **Budget gate.** Before reading any code, the reviewer runs
  `git diff --stat` and `git diff --name-only` on the scratch branch against
  the integration HEAD. If the change is over the packet's 60- or 120-line
  budget, or touches or creates any file the packet does not name, the
  reviewer returns `REQUEST REVISION` without review and nothing is
  cherry-picked. An over-budget change is never trimmed and landed; the
  packet is split.
* **No unnamed files.** A packet may create a new file only when the map names
  that exact path. Helpers, harnesses, scaffolding, and experiments are not
  implied by a packet.
* **Test first, in git.** The first commit on a scratch branch is the red
  test alone. A scratch branch whose first commit contains production code
  is rejected at the budget gate.
* **Early check.** At the 5-minute checkpoint the lead runs the same two
  `git diff` commands on the scratch worktree, including uncommitted work
  with `git status --short`. A worker already over budget or outside its
  files is stopped then, not at the end.
* **Nothing survives by default.** Scratch branches are local and are never
  pushed. Only cherry-picked commits reach the integration branch. The lead
  removes the scratch worktree after the packet is applied or abandoned;
  abandoned work is not kept as a starting point for the next worker.

Intermediate commits remain local checkpoints.
The aggregate QA range must match the exact cumulative implementation
revision on the integration branch.

This route is an approved task-specific deviation from the shared workflow
contract, which forbids workers from editing tracked files during TDD. The
human approved it on 2026-12-12 because hand-written patches fail to apply
too often. It is recorded in the workflow-run record.

### Worker step-by-step

Workers are the lowest-tier agents at medium effort. The lead gives each
worker a filled-in packet card and these steps. The worker follows them in
order and makes no decisions the card does not make for it.

The lead fills in every field of the card with literal values before
handoff. The worker never guesses a missing field.

```text
Packet card
- Packet ID:
- Scratch worktree path:
- Scratch branch:
- Integration HEAD SHA:
- Test file you may change:
- Production file you may change:
- Files you may create (exact paths, or "none"):
- What to build (one sentence):
- Check command:
- Why the check must fail before your production change:
- Line budget (60 or 120):
- Start time (UTC):
```

**Step 0. Read the card.** If any field is empty or unclear, stop and send
the stop report with reason `card incomplete`. Do not start.

**Step 1. Confirm where you are.** Run these, replacing the path with the
card's scratch worktree path:

```sh
date; git -C "/path/from/card" rev-parse --show-toplevel
date; git -C "/path/from/card" branch --show-current
date; git -C "/path/from/card" status --short
```

The first must print the card's path. The second must print the card's
scratch branch. The third must print nothing. If any differs, stop.

**Step 2. Write the test only.** Edit only the test file on the card, using
the edit tool. Add the smallest test that checks the one sentence on the
card. Do not touch the production file yet.

**Step 3. Run the check and see it fail.** Run the card's check command
exactly as written. It must fail for the reason the card states. If it
passes, or fails for a different reason such as a build error or a missing
file, stop.

**Step 4. Commit the test.** Replace the path, file, and packet ID:

```sh
date; git -C "/path/from/card" add -- "tests/file-from-card"
date; git -C "/path/from/card" commit -m "PACKET-ID: red test" -m "Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"
```

**Step 5. Make the production change.** Edit only the production file on the
card. Write the smallest change that makes the check pass. Do not add helper
files, extra functions the test does not need, cleanup, renames, or
reformatting.

**Step 6. Run the check and see it pass.** Run the same check command. If it
fails, fix and rerun. You get three tries in total. After a third failure,
stop.

**Step 7. Measure your change.** Replace the path and SHA:

```sh
date; git -C "/path/from/card" add -- "file-from-card"
date; git -C "/path/from/card" diff --cached --stat "INTEGRATION-HEAD-SHA"
date; git -C "/path/from/card" diff --cached --name-only "INTEGRATION-HEAD-SHA"
```

Add the insertions and deletions on the last line of the first output. If
the total is more than the card's line budget, stop. If the second output
lists any file that is not on the card, stop. Do not delete code to get under
the budget.

**Step 8. Commit the production change.**

```sh
date; git -C "/path/from/card" commit -m "PACKET-ID: green" -m "Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"
date; git -C "/path/from/card" log --oneline "INTEGRATION-HEAD-SHA..HEAD"
```

**Step 9. Report and finish.** Send exactly this and then stop working:

```text
Packet report
- Packet ID:
- Scratch branch:
- Commit SHAs (from step 8 log):
- Step 3 check output (last 20 lines):
- Step 6 check output (last 20 lines):
- Step 7 --stat output:
- Step 7 --name-only output:
- Finish time (UTC):
```

**Rules that always apply.**

* Work only inside the scratch worktree path on the card.
* Change only the files on the card. Create a file only if the card lists
  its exact path.
* Never type out a diff or patch. Git records your change.
* Never push, merge, rebase, reset, or delete a branch.
* Look at the `date` output on every command. If 10 minutes have passed since
  the card's start time, stop, even mid-step.
* If you are unsure whether something is allowed, it is not. Stop and ask.

**When you stop.** Do not try to fix the problem. Leave the worktree as it
is, send this, and finish:

```text
Stop report
- Packet ID:
- Step you stopped at:
- Reason (one line):
- Last command and its output:
- git status --short output:
- What you think is needed (one or two sentences):
```

### Wave 0: Shared prerequisites

| ID | Est. | Exact packet ownership | Dependency | Deterministic check |
| --- | ---: | --- | --- | --- |
| W0-1 | 1 | Freeze the `[status text updated-history]` result shape in the Plan/Test Plan packet | None | Three named fields and failure-history rules are machine-readable in evidence |
| W0-2 | 2 | Name the four primitive arities and fixed system-prompt strings | W0-1 | Primitive arity/prompt table agrees with Test Plan fixture |
| W0-3 | 2 | Define the loopback URL reject/accept table | W0-1 | Fixture vectors return exactly one allow or reject verdict |
| W0-4 | 2 | Define explicit history list validation | W0-1 | Valid and malformed history vectors have exact pass/fail results |
| W0-5 | 2 | Define timeout/cancel result semantics | W0-1 | 1-second timeout and stop/cancel cases map to status `-1` |
| W0-6 | 2 | Freeze the wx request callback payload | W0-1 | Plain C++ status/body/error payload has no NODE pointer |
| P0B | 2 | Freeze the `/api/chat` JSON request and response contract | W0-1/W0-2/W0-4/W0-6 | P1-4/P1-5 fixtures prove exact model/messages/stream/content/error shape |
| P0C | 3 | Name how the primitive re-enters the existing wx event loop, how input is held off during a request, and the single-threaded callback boundary for P1-7/P1-8 | W0-6/P0B | P1-7 callback state and P1-8 timeout/cancel pass with no new thread and no NODE mutation in a callback |

W0-1 is serial-only: JSON, history, and async ownership depend on the result
shape. W0-2-W0-6 may proceed only after W0-1 and must be reviewed as separate
1-2 point packets.

### Wave 1: Independent implementation packets

| ID | Est. | Exact ownership | Dependency | Deterministic check |
| --- | ---: | --- | --- | --- |
| P1-1 | 2 | `tests/UnitTests-Agent.lg`: primitive arity red/green tests | W0-2 | All four primitive/arity assertions report `Ok` |
| P1-2 | 2 | `init.c`: register `ASKLOGO`, `ASKLOGOMIXED`, `ASKTEXT`, `MODELREQUEST`; stubs excluded | W0-2/P1-1 | Exact P1-1 suite is green with no objects |
| P1-3 | 2 | `http.cpp`: loopback URL parser only | W0-3 | Approved/rejected URL table has one exact verdict per line |
| P1-4 | 3 | `http.cpp`: bounded JSON string escape/UTF-8 helper | W0-1/W0-3 | Unicode/backslash/quote/newline fixture matches exact bytes |
| P1-5 | 3 | `http.cpp`: bounded success/error JSON parser | W0-1/P1-4 | 200 content, 404 error, malformed, and wrong-shape fixtures pass |
| P1-6 | 2 | `http.cpp`: redirect policy guard | P1-3/P1-5 | Redirect to LAN/remote host is rejected before request completion |
| P1-7 | 3 | `http.cpp`: wxWebRequest POST/state skeleton | W0-6/P0B/P0C/P1-3/P1-4/P1-5/P1-12 | Dummy Ollama loopback POST receives exact payload through Linux curl backend |
| P1-8 | 2 | `http.cpp`: timeout/cancel terminal state | W0-5/P0C/P1-7 | 1-second timeout and cancel return status `-1` unchanged history |
| P1-9 | 2 | `init.c`: explicit history validation | W0-4 | Valid/invalid history vectors produce exact pass/fail |
| P1-10 | 3 | `init.c`: updated-history list construction | P0B/P1-9/P1-7 | Success appends exactly one user/assistant pair; failure copies original |
| P1-11 | 3 | `init.c`: MODELREQUEST primitive wrapper/result list | P0B/P1-2/P1-7/P1-9/P1-10/P1-12 | `[status text history]` fixture has exact type/layout |
| P1-12 | 2 | `init.c`: agenturl/agentmodel/agenttimeout global defaults | W0-2/P0B | Default `hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL`, default timeout 120, and explicit overrides are exact in POST fixture |
| P1-13 | 2 | `init.c`: fixed + append-only Ask system text | W0-2/P0B/P1-12 | Each of three payloads matches exact system text |
| P1-14 | 2 | `init.c`: ASKLOGO/ASKLOGOMIXED/ASKTEXT wrappers | P1-11/P1-12/P1-13 | Each wrapper outputs only the text field on 2xx and raises a catchable Logo error with the diagnostic text otherwise |
| P1-15 | 3 | `wxTerminal.cpp`: top-level prompt/bounded complete-line gate | W0-1 | `prompt == "? "`, normal mode, complete line is the only dispatch |
| P1-16 | 3 | `wxTerminal.cpp`: backtick first-character substitution | P1-15 | ``, `l`, `m` substitute once; later/middle backticks do not |
| P1-17 | 2 | `wxTerminal.cpp`: reject READLIST/READWORD/READRAWLINE/PAUSE/char/line | P1-15/P1-16 | Each nested mode dispatches zero requests |
| P1-18 | 2 | `tests/AgentOllamaFixture.py`: exactly one `/api/chat` fixture server and request log | W0-1/P0B/P1-4/P1-5 | Fixture has deterministic 200/404/malformed/timeout cases and exact recorded bytes |
| P1-19A | 1 | `helpfiles/httppost`: syntax and safety hunk | P0B/P1-14/P1-16 | Named help page passes help checks |
| P1-19B | 1 | `helpfiles/modelrequest`: syntax and result hunk | P0B/P1-11/P1-14 | Named help page passes help checks |
| P1-19C | 1 | `helpfiles/asklogo`: syntax and safety hunk | P1-14/P1-16 | Named help page passes help checks |
| P1-19D | 1 | `helpfiles/asklogomixed`: syntax and safety hunk | P1-14/P1-16 | Named help page passes help checks |
| P1-19E | 1 | `helpfiles/asktext`: syntax and safety hunk | P1-14/P1-16 | Named help page passes help checks |
| P1-19F | 1 | `docs/ucblogo.texi`: Agent interface section | P0B/P1-14/P1-16/P1-19A-P1-19E | Manual syntax/safety section passes manual checks |
| P1-20 | 2 | `I1H` threat review: loopback, redirect, UTF-8, execution boundary | P0B/P0C/P1-3/P1-5/P1-6/P1-14/P1-16 | Independent PASS/BLOCKED with residual list |

P1-1/P1-2 are serial-only for P0A primitive evidence. P1-3-P1-8 are
independent HTTP packets but edit `http.cpp` serially through one Reviewer
gateway. P1-2/P1-9-P1-14 edit `init.c` serially through one Reviewer gateway
in this order: P1-2, P1-12, P1-9, P1-10, P1-11, P1-13, P1-14. P1-12 moves
ahead because P1-7 depends on it. P1-15-P1-17 edit
`wxTerminal.cpp` serially through one gateway. P1-18/P1-19A-P1-19F/P1-20 may
proceed independently after their dependencies and must not write source hunks.

### Integration/reduce

| ID | Est. | Dependency | Owner | Output | Deterministic check |
| --- | ---: | --- | --- | --- | --- |
| R1 | 2 | P1-1/P1-2/P1-11/P1-12/P1-14 | Integration owner | Primitive package | No-objects terminal and wx P0A/P1 arity smoke pass |
| R2 | 3 | P0B/P0C/P1-3-P1-10/P1-18 | Integration owner | HTTP/JSON/history package | `tests/AgentOllamaFixture.py` success/error/timeout suite passes through Linux curl backend |
| R3 | 2 | P1-15-P1-17 | Integration owner | Interactive prefix package | X11/key test proves top-level-only dispatch |
| R4 | 3 | R1-R3/P1-19A-P1-19F/P1-20 | Integration/review owner | Full cumulative diff | Aggregate no-objects build, ASAN/UBSAN, docs, and threat PASS |

R1-R4 are serial reduce phases: one worktree, one staged diff, and one
integration owner prevent overlapping edits in `init.c`, `http.cpp`, and
`wxTerminal.cpp`.

### Isolated write/build state

Source implementation SHALL use one approved UCBLogo integration worktree/branch:
`/home/jeff/ucblogo-copilot/ucblogo-code`, the host-wrapper submodule, on
`experimental/wx-stdio`, at the current handoff HEAD
`1d0ca6560afc996b029f034e56f6d60271e30744`; the private HTTP proof worktree is
excluded. The historical P0A implementation branch remains an evidence branch,
not the active worktree or integration base. Per-packet scratch worktrees are
separate git worktrees of the same repository, each on its own
`scratch/<packet-id>` branch with its own build directory.

All implementation packets SHALL use `--disable-objects`. No OOP/object build
is allowed as baseline or acceptance evidence. Terminal and wx builds use
separate configuration/build directories or an isolated clean target switch
under the repository artifact-freshness rule.

The commit owner is one integration role. Intermediate source commits use only
task-owned source/test/help hunks and one exact implementation range from the
active worktree HEAD. The host plan/report commit is separate and must not
move the source submodule pointer. The staged file list may contain only the
approved source, test, help, and documentation files. Review/QA evidence binds
staged content and the final commit range to the exact resulting source SHA.

## Test Plan Handoff

### Acceptance criteria

1. The primitive table exposes all three core words and `MODELREQUEST`.
2. `ASKLOGO`, `ASKLOGOMIXED`, and `ASKTEXT` return text and never execute it;
   on any failure they raise a catchable Logo error with the diagnostic text.
3. A Logo vertical-bar JSON request is parity-clean.
   Vertical-bar and other Logo string text must use UCBLogo's parity-aware
   conversion helpers: `noparity_strnzcpy` or `clearparity` for external bytes,
   `strnzcpy` and `make_strnode` for the Logo response node, and no blanket
   high-byte mask. Exact fixture vectors include:
   `|[brace] "quote" :colon \backslash|`,
   `|line one\nline two|`, and `|tab\tinside|`; a vertical-bar request body
   fixture must match the recorded UTF-8 JSON bytes after JSON escaping.
   Add one literal non-ASCII fixture, `|café - Привет|`, and prove exact UTF-8
   request bytes and Logo string round-trip.
4. `/api/chat` returns `message.content` for `stream:false`.
5. History is explicit and correctly adds user/assistant pairs.
6. HTTP 200, non-2xx, timeout, malformed JSON, loopback rejection, and
   wrong-model responses have distinct testable behavior.
7. The wx process remains responsive or closes/cancels safely while a request
   runs.
8. `` ` ``, `` `l ``, and `` `m `` dispatch only when backtick is the first character of an interactively typed complete line at the top-level `"? "` evaluator prompt. They must not dispatch for nested readers or line/char input.
9. Existing ordinary Logo input remains unchanged in files, procedures, and
   command lines.
10. ASAN/UBSAN has no HTTP, callback, string, or GC defect in focused runs.
11. The change adds no thread, mutex, or cross-thread queue.

### Red tests

* A vertical-bar body containing JSON braces, quotes, and colon bytes is sent
  exactly.
* `ASKLOGO |print hello|` returns `print "hello` and does not print or execute
  implicitly.
* `ASKLOGO` against the 404, malformed, and timeout fixtures raises a
  catchable Logo error carrying the diagnostic text and outputs nothing.
* `/api/chat` fixture returns `{"message":{"content":"PRINT \"hello\""},"done":true}`;
  `MODELREQUEST` extracts the content.
* Wrong-model fixture returns HTTP 404 and
  `{"error":"model not found"}`; `MODELREQUEST` returns status 404 and error
  text without a false success result.
* Explicit history fixture validates two caller-owned `[role content]` pairs.
* Prefix `` `l print hello world `` dispatches once.
* The exact text in a procedure or loaded file is not treated as a prefix.
* `READLIST`, `READWORD`, `READRAWLINE`, and `PAUSE` prompts do not dispatch
  backtick prefixes even when stdin is wx interactive input.
* Backticks in the middle of or later in an otherwise ordinary Logo line remain
  ordinary text.
* Non-loopback URL returns an error before socket/network access.
* Timeout and malformed JSON produce explicit Logo failures.
* A hung loopback socket, connection reset, and post-request socket timeout
  produce explicit transport failures and do not mutate Logo NODE objects from
  an HTTP callback.

### Green tests

* Dummy `/api/chat` posts complete JSON and returns 200.
* Real local Ollama returns HTTP 200 and `print hello world`.
* wx plain direct call and mixed/source/general words return text.
* Generated text is not executed unless `RUN` or `RUNPARSE` is called
  separately.
* wx ASAN/UBSAN smoke and timeout/cancellation smoke pass.
* Existing terminal build and terminal `shell` behavior are unchanged.

### Fixture

Use a local Python dummy Ollama server on a high ephemeral loopback port. It
serves compact `/api/chat` JSON and records request bytes. It must not contain
credentials or model weight data.

### Commands

The implementation stage should use separate terminal and wx builds and run:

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
```

And wx ASAN/UBSAN with:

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

The terminal build may disable X11 because it is terminal-only. The wx
acceptance build and wx ASAN/UBSAN build must retain X11/wx GUI support; a
`--disable-x11` wx build is not acceptance evidence for startup, input,
graphics, or backtick-prefix behavior.

Exact test commands and fixture lifecycle belong in the Test Plan stage.

## Upstream Maintainer Brief

UCBLogo gains a small native wx interface for asking a local model for general
text or UCBLogo source, while ordinary parsing and execution stay unchanged.
The MVP adds three clear words and a lower-level request operation, explicit
caller-owned history, loopback-only networking, no tool execution, and no
automatic source execution.

The implementation is small and reviewable: `wxWebRequest` with
single-threaded callbacks, one JSON parser, primitive/help registration, and
interactive-prefix dispatch.
The evidence plan covers dummy HTTP/JSON, real local Ollama, parity, timeout,
loopback, source-safety, existing terminal behavior, and ASAN/UBSAN.

Merge-relevant residual risks are wx async-request ownership, response parsing
size/escape correctness, cancellation, terminal/wasm scope, and the
interactive backtick prefix. They should be resolved or explicitly excluded before
upstream PR readiness.

## Risks and Unknowns

* **Async HTTP:** the interpreter stays single-threaded. The primitive
  starts a `wxWebRequest` and then runs the existing wx event loop until a
  completion flag is set. State, data, and timeout-timer events arrive as
  ordinary callbacks on that same thread. A callback only copies status and
  body bytes into a plain C++ result and sets the flag; the primitive builds
  Logo nodes after the loop returns. Request and session objects are created,
  cancelled, and destroyed on that one thread.
* **JSON:** no native parser is present; use a minimal audited parser for the
  Ollama chat response, not general JavaScript evaluation.
* **Execution:** model text must never execute by default.
* **Loopback:** MVP should enforce loopback and document the later HTTPS/remote
  extension.
* **History:** no hidden state or tool protocol.
* **Prefix:** `KEYACT` is too broad; complete-line reader dispatch is safer.
* **Terminal:** not in MVP.
* **Wasm:** not in MVP; Web Edition can later reuse `runjs`/fetch.
* **ASAN/UBSAN:** string/NODE roots held across the event-loop wait need
  focused GC and lifetime review.
* **No new threads:** the MVP adds no thread, worker pool, mutex, or
  cross-thread queue. A packet that needs one stops and returns to Plan. The
  only thread in the current source besides the interpreter is the stdin
  reader in `wxMain.cpp` on `experimental/wx-stdio`; it is not used here.
* **Re-entrancy:** while the event loop runs inside the primitive, the user
  can still type, press stop, or close the window. Input typed during a
  request must not start a second evaluation or a second request; stop and
  close cancel the request and return `request canceled`. P0C must name how
  the existing loop is re-entered and how nested input is held off.

## Rollback

Before implementation approval, there is no source rollback: only the Plan
stage host artifact exists.

During implementation:

* each packet commit is a local checkpoint;
* a failed packet is returned to the worker/reviewer route rather than
  integrated into an unrelated branch;
* the integration owner may stop and abandon a failed integration worktree,
  then create a fresh isolated worktree at the approved source base without
  rewriting shared history or using a destructive reset;
* the private HTTP proof worktree remains outside the source implementation
  scope and is not used as a shared integration branch;
* no push or PR occurs without a fresh, exact remote/branch/commit approval.

## Scope Guard

Allowed in the plan stage:

* this plan document;
* the linked Test Plan document;
* workflow-run evidence and QA entries created later in the host branch.

Excluded:

* source edits;
* tests;
* private worktree edits;
* builds;
* generated artifacts;
* commits other than QA-cleared plan/report commits;
* push or PR publication.

Human approvals required before implementation:

* Plan stage acceptance;
* Test Plan stage acceptance;
* TDD implementation start;
* code-review acceptance;
* exact push/PR authority.

## Evidence Identity

* Repository: `n1ywb-1/ucblogo-copilot`
* Worktree: `/home/jeff/ucblogo-copilot`
* Branch: `plan/ollama-wx-agent-2026-12-12`
* Host HEAD: `642bea5fa2764673705a0b99d330a1babfbcd465`
* Host dirty state: the Plan, Test Plan, and workflow artifact are untracked;
  `ucblogo-code` is a modified submodule; the unrelated build-policy skill file
  is modified.
* Source worktree: `/home/jeff/ucblogo-copilot/ucblogo-code`
* Source branch: `experimental/wx-stdio`
* Source HEAD: `1d0ca6560afc996b029f034e56f6d60271e30744`
* Plan artifact: this file; exact SHA-256 is recorded in workflow evidence
* Research input:
  [`native-wx-ollama-agent-2026-12-12.md`](../research/native-wx-ollama-agent-2026-12-12.md)
* Private implementation evidence: branch
  `investigate/http-2026-12-12`, commit `db946d1`
* Research QA: PASS, `QA-2026-12-12-001`
* Human approval: pending

<!-- Co-authored by GitHub Copilot <223556219+Copilot@users.noreply.github.com> -->
