# Plan: Shellback wx Logo Agent Feature-Parity Roadmap

## Specification: ucblogo-copilot/docs/specs/shellback-wx-logo-agent.md

## Name

The wx Logo agent is named **Shellback**.

Shellback means a sailor who belongs to the Order of Neptune, initiated in
a line-crossing ceremony. Such sailors are also called Trusty Shellbacks,
Honorable Shellbacks, or Sons of Neptune. The name is a product identity
for a capable, cross-platform local Logo agent; the maritime terminology
does not change the safety, execution, or product requirements below.

## Purpose

Bring Shellback, the native wx Logo agent, from its current primitive-and-Logo-library
MVP to full parity with the Python Logo agent, then add capabilities the
Python implementation does not have:

1. direct in-Logo procedures;
2. trustworthy capture of every agent interaction as future open-weight
   UCBLogo post-training data;
3. an explicit, reviewed execution path;
4. a non-executing repair path;
5. an isolated execution path;
6. persistent, structured conversation and check evidence.

The strategic priority is to demonstrate practical local inference for
UCBLogo on older computers without paid APIs, paid cloud models, or powerful
GPUs. Future open-weight model quality depends on real UCBLogo interaction
data, so capture is a correctness and product requirement, not optional
telemetry.

The current roadmap is wx-only. The existing Python terminal agent remains a
requirements and comparison reference; it is not an implementation target
in these phases. After the wx agent is complete and accepted, a separate
follow-up Plan will review the terminal agent and decide what to retain,
replace, or retire.

This is a Plan-stage document only. It does not authorize source edits,
implementation, commits, pushes, or publication.

## Current Baseline

Relevant implementation and evidence:

- Python baseline: `scripts/logo-agent.py`
- Python behavioral suite: `scripts/testlogoagent.py`
- wx C++ transport: `ucblogo-code/http.cpp`
- wx request layer:
  - `ucblogo-code/logolib/agent.post`
  - `ucblogo-code/logolib/jsonstring`
  - `ucblogo-code/logolib/jsonfield`
  - `ucblogo-code/logolib/modelrequest`
- wx response-mode words:
  - `ucblogo-code/logolib/asklogo`
  - `ucblogo-code/logolib/asklogomixed`
  - `ucblogo-code/logolib/asktext`
- retry prototype:
  - `ucblogo-code/contrib/agent-retry.lg`
  - `ucblogo-code/contrib/agent-retry-test.lg`
- current packaged comparison artifact:
  - `/home/jeff/ucblogo-copilot/dist/wx-agent-8045f7a/`

The exact implementation commit, source worktree, and dirty state must be
reverified at the start of each execution phase. A Plan SHA is not source
implementation authority.

## Scope and Guard

### Active scope

- Produce and review the phased implementation roadmap.
- Cover all feature gaps found in the Python-versus-wx comparison.
- Define phase boundaries, acceptance criteria, tests, and stop conditions.
- Preserve `ASKTEXT`, `ASKLOGO`, `ASKLOGOMIXED`, and `MODELREQUEST`.

### In scope across the full roadmap

- full request-configuration parity;
- complete, durable agent-event capture for future post-training;
- exact interpreter-level success/error classification;
- optional host-repository launcher behavior for capture and local commits;
- source and response validation;
- bounded retry;
- all three execution policies:
  1. explicit in-process execution with confirmation and a denylist;
  2. parse-only/non-executing repair;
  3. isolated sandbox execution;
- Ollama tool calls;
- direct symbol-table and help-file lookup from the native runtime;
- model-visible run results;
- streaming and cancellation;
- session history and transcript/statistics logging;
- wx usability improvements;
- test and regression parity with the Python implementation.

### Explicitly excluded for now

- deleting or replacing the Python agent;
- modifying the Python terminal agent;
- implementing terminal-agent parity in the terminal edition;
- deciding terminal-agent retirement;
- implementing every phase in one branch;
- automatic execution from `ASKLOGO`;
- silent disabling of safety controls;
- remote/non-loopback Ollama endpoints without a separate security review.
- Git commands, repository paths, or host-repository commits in the wx
  binary or Logo library.

### Human approval boundaries

Each phase requires separate:

1. Plan approval;
2. Test Plan approval;
3. implementation authorization;
4. independent review and QA;
5. exact push/PR authority.

Passing one phase does not authorize the next phase.

## Target Product Model

The wx agent should expose three execution policies, not one overloaded
behavior:

### Policy 1: Explicit reviewed execution

The user explicitly calls an execution word, confirms the proposed source,
and receives a bounded result. It is the first implementation policy, but
capture is the first cross-cutting requirement: every request, proposal,
confirmation, run, result, retry, and interpreter event is recorded before
the policy is considered complete.

Proposed surface:

```logo
ASKLOGOFIX goal attempts
ASKLOGORUN goal attempts confirmation-policy
```

`ASKLOGORUN` must:

- print the exact proposed source before execution;
- require explicit confirmation by default;
- reject denied words before `RUN`;
- have an independent Logo execution deadline;
- record every attempt and result;
- stop on a bounded retry count.

### Policy 2: Parse-only repair

`ASKLOGOFIX` and related procedures may ask, parse, validate, and repair
source but never execute it.

### Policy 3: Isolated execution

Generated source runs in a dedicated fresh Logo process. Before launching,
the current Logo workspace is saved to a task-owned snapshot file. The child
Logo process loads that snapshot, then runs only the proposed source. It has
controlled files, environment, time, and output, and never writes its
post-execution workspace back to the parent's live environment.

Only a structured result returns to the user's session:

- source;
- snapshot identity/hash;
- parsed/normalized source;
- stdout and stderr captures;
- interpreter error classification;
- exit status;
- timeout/cancellation state;
- turtle or graphics export, if requested;
- elapsed time.

This is the cross-platform MVP isolation model for Windows, Linux, and
macOS. It starts a fresh Logo process for each speculative execution. It is
slower than in-process or forked execution, but it is simple, portable, and
keeps the parent GUI and live Logo workspace unchanged.

Fork/clone-on-write execution may be considered later for macOS/Linux, but
it is not Phase 3 scope because it forks a GUI process and would introduce
platform-specific behavior. Do not add Unix-only fork optimization and a
separate Windows path for this phase.

## Phased Plan

## Phase 0: Baseline and Parity Contract — compatibility matrix complete

**Goal:** Freeze what “parity+” means before changing code.

### Tasks

1. ~~Convert the Python behavior into a capability matrix:~~ **Complete**
   - request construction;
   - tool calls;
   - source validation;
   - execution validation;
   - retries;
   - safety;
   - persistence;
   - streaming;
   - configuration;
   - diagnostics.
2. ~~Mark every capability:~~ **Complete**
   - present;
   - partially present;
   - missing;
   - intentionally different;
   - out of scope.
3. ~~Import the Python test corpus into requirement-level cases.~~
   **Initial matrix complete; exact test-case mapping remains Phase 0
   evidence work.**
4. ~~Freeze a compatibility note for Python CLI behavior and wx behavior.~~
   **Complete in the matrix.**
5. ~~Freeze which Python features are requirements and which are reference
   behavior only.~~ **Initial status complete in the matrix; human review
   may change individual rows before implementation.** Human review
   completed on 2026-12-13. The disposition section records each decision.
6. Verify the current wx branch with a clean build and current tests before
   changing it.

### Required evidence

- exact base revision and worktree;
- feature matrix;
- current test inventory;
- current source diff;
- baseline wx build and focused test report;
- explicit scope choices for any Python behavior not being reproduced.

### Exit criteria

- ~~Zero ambiguous “present/missing” entries.~~ **Complete:** all 68 rows
  have a status and a proposed target phase.
- The exact current implementation is reproducible.
- Implementation Phase 1 has a worker-ready packet map.
- The active packet map touches only wx agent surfaces; terminal-agent work
  is deferred to a later Plan.

### Capability matrix

**Completed 2026-12-13.** This matrix is evidence for Plan review and is no
longer an active Phase 0 research todo. Later edits refine the rows after
human review; they do not reopen the comparison as a missing task.

Status vocabulary:

- **Full**: materially equivalent behavior exists.
- **Partial**: some behavior exists, but important semantics or controls
  are missing.
- **Missing**: no wx equivalent exists.
- **Different**: an intentional wx-native replacement exists; parity means
  an equivalent outcome, not the same implementation.
- **Ahead**: wx offers a capability or abstraction that the Python CLI does
  not expose as directly.

Code-surface vocabulary:

- **Logo**: implementation is primarily in Logo procedures or the Logo library.
- **C/C++**: implementation is primarily in native interpreter or wx code.
- **Both**: implementation requires coordinated Logo wrappers and C/C++ APIs.

Fibonacci-point estimates include implementation and focused validation:

- **0**: no implementation change or explicitly out of scope.
- **1–3**: small, isolated change.
- **5**: moderate implementation or cross-area validation.
- **8**: substantial change with several moving parts.
- **13**: large coordinated change or significant uncertainty.
- **21**: major cross-phase feature likely needing decomposition.

The comparison uses the current PR #14 wx implementation plus the tested,
local `contrib/agent-retry.lg` prototype. The retry prototype is not yet part
of the supported `logolib` API.

| # | Capability | Python baseline | wx baseline | Status | Parity target | Disposition | Code surface | Fibonacci points |
| ---: | --- | --- | --- | --- | --- | --- | --- | ---: |
| 1 | General/model response modes | `terse` and `verbose` | `ASKTEXT`; fixed mode prompt | Partial | configurable text mode | Requirement | Both | 3 |
| 2 | Logo-source response mode | `source` | `ASKLOGO` | Full | preserve | Requirement | Both | 2 |
| 3 | Mixed prose and Logo mode | prose modes may contain source | `ASKLOGOMIXED` | Different | verify concise mixed contract | Requirement | Both | 3 |
| 4 | Optional extra system text | CLI/system prompt fixed | ASK words append extra system text | Ahead | preserve | Requirement | Both | 2 |
| 5 | Ollama endpoint | `--ollama-url` | `AGENTURL` | Full | preserve with loopback policy | Requirement — name `OLLAMA.HOST`, not `AGENTURL` | Both | 3 |
| 6 | Model selection | `--model` | `AGENTMODEL` | Full | preserve | Requirement — use dotted compound Logo words | Both | 3 |
| 7 | HTTP JSON POST | urllib request to `/api/chat` | `HTTPPOST` via `wxHTTP` | Full | preserve | Requirement | C/C++ | 5 |
| 8 | HTTP status handling | raises `OllamaError` | `MODELREQUEST` returns `[status text history]` | Different | keep structured status, document error mapping | Requirement | Both | 5 |
| 9 | HTTP/network timeout | 300s, `--ollama-timeout` | 120s, `AGENTTIMEOUT` or argument | Partial | expose exact numeric range and default | Requirement | Both | 3 |
| 10 | Connection error detail | URL/HTTP/timeout diagnostics | `HTTPPOST` Logo errors | Partial | normalize transport result category | Requirement | Both | 3 |
| 11 | `temperature` | 0.05, CLI option | absent | Missing | Phase 1 request options | Requirement | Both | 3 |
| 12 | `top_p` | 0.9, CLI option | absent | Missing | Phase 1 request options | Requirement | Both | 3 |
| 13 | `num_ctx` | 8192, CLI option | absent | Missing | Phase 1 request options | Requirement | Both | 3 |
| 14 | `num_predict` | 512, CLI option | absent | Missing | Phase 1 request options | Requirement | Both | 3 |
| 15 | Source-specific token budget | 512 | absent | Missing | Phase 1 source budget | Requirement | Both | 5 |
| 16 | Thinking/reasoning toggle | `--think`; off by default | absent | Missing | Phase 1 `think:false` exact | Requirement | Both | 3 |
| 17 | Streaming response | `stream:true`, chunk-by-chunk | `stream:false`, one body | Missing | Phase 5 | Defer | C/C++ | 13 |
| 18 | Streaming cancellation | Ctrl-C during response | no request cancellation path | Missing | Phase 5 | Requirement | C/C++ | 8 |
| 19 | Thinking/content display | separate streamed fields | neither exposed | Missing | Phase 5 | Requirement | Both | 8 |
| 20 | Ollama tool declarations | two function tools | no tools in request | Missing | Phase 4 | Requirement | C/C++ | 8 |
| 21 | Tool-call decoding | parses one or many calls/args | no tool-call JSON handling | Missing | Phase 4 | Requirement | C/C++ | 8 |
| 22 | `run_logo` model tool | present | only local `ASKLOGORUN`, not model-callable | Missing | Phase 4 tool adapter | Defer | Both | 13 |
| 23 | `get_logo_help` model tool | present, strict word lookup | no model-callable help | Missing | Phase 4 | Requirement | Both | 8 |
| 24 | Tool-loop history | assistant + tool + retry messages | user/assistant only | Missing | Phase 4 | Requirement | C/C++ | 8 |
| 25 | Unknown/malformed tool handling | structured tool errors | absent | Missing | Phase 4 | Requirement | C/C++ | 5 |
| 26 | Dialect-aware model prompt | 31-rule UCBLogo cheat sheet | short mode-specific prompt | Partial | Phase 1 shared prompt | Requirement | Both | 5 |
| 27 | Markdown fence removal | strips optional source fences | `RUNPARSE` sees fence text | Missing | Phase 1 normalizer | Requirement | Both | 3 |
| 28 | Prose-in-source rejection | rejects common prose openings | absent | Missing | Phase 1 validator | Requirement | Both | 5 |
| 29 | Balanced delimiter validation | `[]`, `()`, `{}`, vertical bars | absent in supported API | Missing | Phase 1 validator | Requirement | Both | 5 |
| 30 | `TO`/`END` validation | counts `TO`/`END` | absent | Missing | Phase 1 validator | Requirement | Both | 3 |
| 31 | Invalid operator detection | rejects `!=` and `%` | absent | Missing | Phase 1 validator | Requirement | Both | 3 |
| 32 | Ambiguous PRINT/SHOW normalization | normalizes quoted multiword phrase | absent | Missing | Phase 1 normalizer | Requirement | Both | 3 |
| 33 | `RUNPARSE` lexical check | not the Python pre-validator | `ASKLOGOFIX` uses it in contrib | Partial | retain only after structural validator | Requirement | Both | 5 |
| 34 | Dangerous-word detection | 30-word denylist | none | Missing | Phase 1 safety policy | Requirement | Both | 5 |
| 35 | Safe-process execution prelude | shadows 30 host-facing words | none | Missing | Phase 1 in-process guard / Phase 3 prelude | Requirement | Both | 8 |
| 36 | Explicit unsafe opt-in | `--allow-dangerous-logo` | none | Missing | Phase 1 session/call override | Defer | Both | 5 |
| 37 | Isolated fresh-process execution | `run_logo` with temp `HOME`/`TMPDIR` | none | Missing | Phase 3 | Requirement | C/C++ | 13 |
| 38 | Persistent execution process | persistent terminal Logo | same live wx session | Different | Phase 3 explicit isolated session mode | Intentional difference | C/C++ | 0 |
| 39 | Generated-code process timeout | 10s, CLI option | no execution deadline | Missing | Phase 1 critical path | Requirement | C/C++ | 5 |
| 40 | Bounded retry count | 5 | 2 in contrib, configurable | Partial | raise to reviewed default and expose | Requirement | Both | 5 |
| 41 | Runtime-error retry | broad result classifier | `CATCH "ERROR` only | Partial | classifier parity | Requirement | Both | 5 |
| 42 | Timeout retry evidence | explicit timeout result | no execution timeout | Missing | Phase 1 / Phase 3 | Requirement | Both | 5 |
| 43 | Wrong-output retry judgment | model sees output/tool result | no semantic output judgment | Missing | Phase 4 tool loop | Requirement | Both | 8 |
| 44 | Repair prompt quality | exact failure plus repair guidance | source + one error string | Partial | shared retry guidance | Requirement | Both | 5 |
| 45 | Confirmation before execution | Python tool selection is model-driven | absent; `ASKLOGORUN` executes immediately | Missing | Phase 1 explicit confirmation | Defer | Both | 5 |
| 46 | Runtime output capture | stdout/stderr/process result | `RUNRESULT` only captures one value, no normal writer output | Partial | structured writer/output capture | Defer | C/C++ | 8 |
| 47 | Execution side-effect isolation | fresh-mode option and denylist | mutates user's live workspace | Missing | Phase 3 | Intentional difference | C/C++ | 0 |
| 48 | Caller-owned message history | append per interactive turn | `MODELREQUEST` supports exact history | Full | preserve | Requirement | Both | 3 |
| 49 | Automatic conversation history | Python session `messages` | ASK words reset; contrib retry carries only the attempt loop | Partial | Phase 2 | Intentional difference | Both | 0 |
| 50 | Reset/show/save session state | not a single formal API, but persistent process and files | none | Missing | Phase 2 | Requirement | Both | 8 |
| 51 | Prompt/readline history | persisted 1000-line readline file | ordinary wx shell only | Missing | Phase 6 or intentional difference | Intentional difference | C/C++ | 0 |
| 52 | Chat transcript | timestamped Markdown log | none | Missing | Phase 6 | Requirement | Both | 5 |
| 53 | Retry/tool transcript | detailed entries | structured in-memory result only | Missing | Phase 6 | Requirement | Both | 5 |
| 54 | Turn statistics | latency and token counts | not extracted | Missing | Phase 6 | Requirement | Both | 5 |
| 55 | Ollama load/model stats | `/api/ps` status and VRAM details | none | Missing | Phase 6 | Defer | Both | 5 |
| 56 | Help lookup validation | rejects whitespace/path-like names | absent | Missing | Phase 4 | Requirement | Both | 3 |
| 57 | Binary/process discovery | resolves wx/terminal binaries | direct in-process use | Different | no discovery for embedded API; sandbox later | Intentional difference | C/C++ | 0 |
| 58 | wx X11/dribble integration | starts/focuses window and captures dribble | direct inside current wx process | Different | remove as an architecture requirement | Intentional difference | C/C++ | 0 |
| 59 | wx stdio bridge | experimental external backend | not used by native API | Different | keep experimental | Out of scope | C/C++ | 0 |
| 60 | One-shot CLI prompt | `--prompt` then exit | direct procedure call in current session | Different | procedure equivalent exists | Intentional difference | Both | 1 |
| 61 | Configuration summary | prints model/options/backend/safety | no `AGENTCONFIG` summary | Missing | Phase 6 | Requirement | Both | 5 |
| 62 | No-chat/no-history options | CLI switches | none | Missing | Phase 6 | Requirement | Both | 5 |
| 63 | C++ response size cap | not a Python feature (urllib reads bounded by caller) | 1 MiB | Ahead | preserve | Intentional difference | C/C++ | 0 |
| 64 | In-Logo request/composition API | unavailable without Python process | `MODELREQUEST` and ASK procedures | Ahead | preserve | Intentional difference | Both | 0 |
| 65 | Print-only basic API | Python agent may execute source by mode | ASK words never auto-run | Ahead | preserve and advertise | Intentional difference | Both | 1 |
| 66 | Loopback-only C++ enforcement | Python default local, configurable URL | rejects every HTTP host except `127.0.0.1` | Different | security review before widening | Requirement | C/C++ | 5 |
| 67 | Help for agent words | CLI `--help` is different | 5 help files and manual docs | Full | preserve/synchronize | Intentional difference | Logo | 3 |
| 68 | Focused deterministic tests | 68 Python tests | 20 Agent tests + 4 retry prototype checks | Partial | Phase 0/1 parity matrix | Requirement | Both | 8 |

### Matrix statistics

- **Rows:** 68
- **Full:** 6 (8.8%)
- **Partial:** 11 (16.2%)
- **Missing:** 39 (57.4%)
- **Different:** 8 (11.8%)
- **Ahead:** 4 (5.9%)
- **Estimated Fibonacci points:** 302

These are 68 feature rows counted from the matrix, not percentages of
implementation difficulty. A **Different** row may still need
documentation, tests, or a compatibility adapter; **Ahead** does not erase
the missing Python behavior.

### Interpretation

- **Core transport parity is close:** endpoint/model selection, HTTP POST,
  status handling, request/response JSON, and caller-owned history already
  exist, with several intentionally different error and safety semantics.
- **Agent-loop parity is not close:** roughly two thirds of the Python
  request/run/retry control loop is absent or partial, concentrated in
  validation, safety, tool calls, process isolation, timeout, history, and
  model feedback.
- **The largest strategic gap is trustworthy interaction capture for future
  post-training.**
- **The largest correctness gap is exact error classification plus source
  safety and execution timeout.**
- **The largest capability gap is the model tool loop.**
- **The likely fastest request improvement is request options**, especially
  `think:false`, `num_predict`, `temperature`, `top_p`, and `num_ctx`.
- **The largest architecture decision is in-process versus isolated
  execution.**
- **The supported wx feature count is lower than the source line count
  suggests:** much of the 818 lines is C++ transport, JSON parsing, and
  focused helpers; the prototype retry is still in `contrib/`.

---

## Phase 1: Capture First, Then Safe Explicit Execution and Request Parity

**Goal:** Capture complete training-grade evidence for every agent action,
then make the explicit ask/inspect/run/repair workflow safe and dependable.

This is the first implementation phase and the minimum replacement for the
Python agent's `run_logo` path.

### 1. Capture the complete interaction

Add an append-only event record before adding or changing execution behavior.
Every stage writes to the same run ID and ordered event sequence:

- request started and finished;
- exact normalized and raw request body;
- exact model reply bytes and decoded assistant content;
- system, user, assistant, tool, retry, and confirmation messages;
- proposed Logo source;
- source validation result;
- denied-word decisions;
- exact command or instruction list sent to Logo;
- exact output bytes;
- interpreter error code and error object;
- outcome class: success, user output, parse error, runtime error, timeout,
  cancellation, transport error, or policy rejection;
- retry cause and attempt number;
- model tag and all generation options;
- timing, token, and context information when Ollama supplies it;
- interpreter, host, build, and package revision identity.

Use JSON Lines for the append-only stream because one event can be written
atomically without rewriting prior turns. Define a stable schema version,
event version, run ID, turn ID, parent event ID, monotonic sequence number,
and UTC timestamp. Store the raw event and derived normalized fields;
normalization must never replace the raw evidence.

The default capture location is local and user-owned. No upload, sharing,
or background synchronization occurs in the MVP. Add explicit export and
delete operations for later dataset preparation.

The wx code exposes a capture sink/path and structured event API only; it
does not discover the repository, invoke Git, or assume the host project
exists. The project launcher selects the host repository path, creates the
run directory, configures the sink, watches shutdown, validates the
manifest, and performs the optional one-run local commit.

For this project, the canonical local archive is repository-owned in the
host repository:

```text
ucblogo-copilot/data/agent-runs/
```

Every invocation of Shellback creates one run directory under that
root. The agent must never scatter chat logs, dribbles, retry records,
request bodies, model replies, or execution results across cache,
home-directory, temporary, and package-specific locations. Each of those
artifacts is copied or directly written into the run directory.

The run directory is append-only for the duration of the run and retained
forever in the repository by default:

```text
data/agent-runs/
  YYYY/
    MM/
      DD/
        <UTC-timestamp>-<run-id>/
          manifest.json
          events.jsonl
          conversation.md
          request/
          response/
          logo/
          tools/
          stats/
          terminal/
          exports/
```

“Saved forever” means the agent never rotates, truncates, garbage-collects,
overwrites, or deletes a completed run. Deletion, redaction, export, or
dataset preparation is a separate explicit human-reviewed operation.

The wx build does not know about Git and does not contain repository
maintenance behavior. Completed run data is committed by an optional
project launcher in `ucblogo-copilot`, one commit per completed run. The
launcher commit contains only that run's `data/agent-runs/...` directory and
references the exact manifest. Other users can run the wx binary without
Git, without the host repository, and without any capture feature.

Auto-commit does not imply push, PR, upload, release, or dataset
publication. Every remote operation remains separately authorized.

Commit failures leave the completed run directory intact and visible as
uncommitted evidence. The launcher reports the failure explicitly and does
not delete or retry by overwriting the run.

`manifest.json` binds the run to:

- source and host repository revision;
- source and host dirty state;
- executable/package path and hash;
- model name;
- model/server versions if available;
- exact generation options;
- execution policy;
- user/consent mode;
- schema version;
- start/end time;
- ordered artifact list and hashes.

`events.jsonl` is the normalized event index. Raw request, response, Logo
source, output, and error artifacts stay byte-for-byte in their own files.
The conversation view is derived from events and may be regenerated.

Legacy locations under `~/.cache`, temporary directories, Dribble paths, or
package directories remain transport inputs only. The agent copies any
surviving evidence into the canonical run before the process exits. A
successful agent exit without a complete manifest is an error.

### 2. Capture error truth from the interpreter

Do not classify errors by searching printed output. A user may print text
that looks like an error, and an error may appear without a familiar phrase.
The interpreter must provide a structured callback/result to the recorder:

- `err_logo` code/category;
- argument or offending NODE identity as safely stringified data;
- procedure and call-stack depth where available;
- throwing versus printed/stopped state;
- whether `CATCH "ERROR` handled the condition;
- whether the top-level parser/evaluator completed or aborted.

Add an instrumentation point inside the C/C++ error path, not a Python or
Logo output-text parser. The callback must be opt-in, bounded, and unable
to recurse into agent capture.

The recorder must also distinguish:

- no output;
- successful output that contains words such as `error` or `failed`;
- a caught error;
- an uncaught interpreter error;
- user `THROW` not tagged as an error;
- a process/transport timeout;
- a policy rejection.

### 3. Deferred privacy and consent hardening

The current project is owner-only and the archive is intentional. Capture
is on by default for this project and remains local in the host repository.
Multi-user consent, redaction, and privacy UX is deferred until another user
or a sharing/publication path exists. The deferred controls are:

- capture on/off, with `on` as the project default;
- directory selection;
- explicit delete/export;
- a visible record indicator in the wx UI;
- redaction controls;
- a warning not to include secrets or private source before sharing data.

Post-training dataset export and publication remain separate reviewed
operations. Missing future privacy UX does not defer current local capture.

### 4. Request controls

Add configurable Logo globals and exact request fields:

```logo
agentthink
agenttemperature
agenttopp
agentnumctx
agentnumpredict
agentsourcenumpredict
agenttimeout
```

Add:

- `think:false` by default;
- `temperature`;
- `top_p`;
- `num_ctx`;
- `num_predict`;
- a source-specific token default;
- validation for every numeric field;
- exact help/manual text.

### 5. Dialect-aware prompt

Replace the short fixed `ASKLOGO` prompt with a reviewed UCBLogo prompt
contract covering:

- quoting and vertical bars;
- `PRINT` versus `SHOW`;
- list literals;
- procedure definitions and `END`;
- `OUTPUT` versus `STOP`;
- `MODULO`, `<>`, and unsupported operator forms;
- local variables and dynamic scope;
- recursion and loops;
- no implicit execution;
- source-only and mixed-mode boundaries.

Keep long prompt text in a dedicated Logo library word or packaged data file
rather than duplicating it across wrappers.

### 6. Source pre-validation

Port the Python validator's behavior into a reusable Logo validator:

- balanced square, round, and curly delimiters;
- balanced vertical bars;
- matched `TO` and `END`;
- prose-in-source detection;
- `!=` rejection;
- `%` rejection;
- common ambiguous `PRINT "phrase with spaces` normalization;
- optional Markdown fence removal;
- model reply must be non-empty;
- no source mutation before the validator returns success.

**Alternative direction: live-workspace Logo static analysis.** Instead of
making `run_logo` the only safety and diagnostics path, consider adding a
separate Logo static-analysis tool with access to the live interpreter symbol
table and procedure metadata. It could report unknown procedure references,
procedure arity mismatches, primitive/procedure classification, unbounded or
shadowed names, and workspace-dependent symbol resolution without executing
the proposed source.

The tool could use the current workspace's canonical symbol names, primitive
and procedure arities, defaults, and buried/unburied state. This direction
may offer a safer and more testable alternative for parts of source
validation and repair, but it should complement rather than replace execution
timeouts and process isolation. It is a future alternative and not part of
the Phase 1 minimum.

### 7. Safe execution boundary

Define one shared dangerous-word policy. The default denylist starts with
the Python agent's 30 words:

- `close`, `closeall`;
- `dribble`, `nodribble`;
- `edit`, `ed`, `edall`, `editfile`;
- `epspict`;
- `erasefile`;
- `load`, `loadpict`;
- `openappend`, `openread`, `openupdate`, `openwrite`;
- `po`, `poall`;
- `prefix`;
- `reader`;
- `save`, `savel`, `savepict`;
- `seteditor`, `setlibloc`, `setprefix`, `setread`, `setwrite`;
- `shell`;
- `writer`.

The validator must reject a denied token before execution. Approval to allow
dangerous words must be explicit for one call or one session and must never
become the persistent default.

### 8. Execution confirmation

Default `ASKLOGORUN` behavior:

1. fetch and validate source;
2. print the exact source;
3. print the policy decision:
   - allowed;
   - rejected word;
   - confirmation required;
4. ask for confirmation;
5. execute only on explicit `yes`;
6. preserve the exact source and result in the returned structure.

Add a non-interactive mode only for tests or an explicitly enabled caller.

### 9. Execution deadline

Add a real Logo execution deadline. The HTTP timeout is not sufficient.

Preferred approach:

- use the planned core timeout-action mechanism if it becomes available in
  time, after the wasm internal event system is ported;
- otherwise use a wx-compatible watchdog timer or existing event-loop
  integration for the bounded Phase 1 prototype;
- it sets a stop flag at the deadline;
- the evaluator's existing `check_wx_stop` path stops execution;
- the result is classified as timeout.

The dependency is defined in
[the draft Logo timeout-action Plan](./logo-timeout-actions-draft.md). It
proposes an ordinary `TIMEOUTACT` run-list, `SETTIMEOUT`, `CANCELTIMEOUT`,
and an evaluator-safe internal timeout event.

Pull that plan forward as a prerequisite only when one of these triggers:

1. Shellback Phase 1 cannot produce a safe same-process deadline with a
   bounded wx-only adapter;
2. the pure-Logo test-runner timeout work becomes blocked on a core timeout;
3. another implementation needs the same action at evaluator boundaries and
   duplicating platform timers would create incompatible behavior.

Pulling it forward still does not bypass its gate: the wasm internal event
system must be ported and verified first. The timeout work SHALL NOT create
a separate signal callback path that calls Logo directly.

If a same-process deadline cannot be made safe, the timeout requirement is
deferred. `ASKLOGORUN` may still run in this experimental Phase 1 build,
with the user accepting that generated code can hang until manually stopped
or until a later timeout mechanism is added. Phase 3 snapshot execution
remains the independent long-term isolation path.

### 10. Retry classification

Replace the prototype's single thrown-error check with a repair classifier
derived from the Python implementation:

- parser/structure error;
- unknown procedure;
- arity error;
- no value;
- output/stop misuse;
- recursion or stack failure;
- timeout;
- caught user error;
- no output;
- wrong-shape result;
- request/transport failure.

Retry only source/parse/runtime failures that can be represented safely.
Do not blindly retry side-effecting output without a new confirmation.

### 11. Result model

Standardize a result:

```logo
[
  ok-or-failed
  phase
  source
  output
  error
  attempts
  history
  timing
]
```

Do not silently collapse failure and no-output into one value.

### Phase 1 tests

- running the wx binary directly, outside `ucblogo-copilot`, neither finds
  nor invokes Git and has no required repository dependency;
- the project launcher alone creates the repository run directory and
  performs any commit;
- every invocation creates exactly one canonical run directory below
  `ucblogo-copilot/data/agent-runs/`;
- all request, response, Logo, tool, error, retry, confirmation, and terminal
  artifacts are present in that run directory before exit;
- no agent output is written only to `~/.cache`, a temporary directory, a
  package directory, or a standalone dribble file;
- the run directory is not truncated or overwritten by the next run;
- two runs with the same second receive different run IDs;
- the manifest hashes every stored artifact;
- a process interrupted after model output but before normal exit retains a
  recoverable partial manifest and all completed events;
- a completed run exits unsuccessfully if its manifest is incomplete;
- capture begins before the first model request;
- every raw request and response byte is recoverable from the event log;
- a printed line containing the word `error` is classified by interpreter
  evidence as success;
- an actual interpreter error is classified as error even if output looks
  normal;
- event IDs and sequence numbers survive retries;
- logging failure produces an explicit stop or a reviewed continue-without
  capture result; it never silently loses a training example;
- request body contains every selected option;
- invalid options never send a request;
- `think:false` is exact;
- every dangerous word is detected;
- dangerous-word detection ignores quoted/prose text where appropriate;
- malformed delimiters and missing `END` are rejected;
- valid multi-line `TO` source passes;
- `ASKLOGORUN` never runs before confirmation;
- one denied word produces no execution;
- one runtime failure produces one bounded retry;
- one timeout returns a structured timeout and restores the session;
- an ordinary success returns source, output, attempt count, and history;
- Python validator and wx validator fixtures produce the same dispositions.

### Exit criteria

- with the project launcher, every agent action has a complete ordered
  capture or the launcher reports the incomplete run explicitly;
- error labels come from interpreter state, not terminal text;
- raw capture remains local and there is an explicit export/delete path;
- the wx binary has zero Git coupling and remains usable as a standalone
  distribution;
- project-specific capture/commit behavior is implemented in the launcher;
- explicit in-process execution works and is demonstrably bounded;
- safe mode is the default;
- unsafe enabling is explicit and reviewable;
- no evaluator/GC/GUI regression;
- core Python execution behavior is covered or deliberately documented as
  different.

---

## Phase 2: First-Class Parse-Only Repair and Conversation State

**Goal:** Make source generation useful without executing any model output.

### Tasks

1. Promote `ASKLOGOFIX` out of `contrib/` into the supported Logo library.
2. Retry structure and parse failures only.
3. Return a source proposal plus exact validation findings.
4. Never call `RUN`, `RUNRESULT`, `LOAD`, or `SHELL`.
5. Preserve model history across repeated calls.
6. Add named session variables:
   - current conversation;
   - last request;
   - last proposal;
   - last validation result;
   - last execution result.
7. Add reset, show, and save/load of the explicit agent session.
8. Support a user-provided initial history.
9. Add clear semantics for starting a fresh conversation.

### Output model

```logo
[
  proposed
  source
  validation
  attempts
  history
]
```

### Tests

- no parser, validator, or request hook executes model source;
- malformed source is sent back for correction;
- valid source returns immediately;
- the old conversation is unchanged on failure;
- reset clears only agent state;
- session save/load round-trips exact content.

---

## Phase 3: Isolated Sandbox Execution

**Goal:** Execute generated source without mutating the user's live Logo
workspace.

### Architecture

Serialize the live environment, then run generated code in a dedicated fresh
Logo process:

- a portable snapshot saved from the parent's current workspace;
- a fresh child interpreter loading that exact snapshot;
- its own working directory and temporary files;
- an isolated HOME/TMPDIR;
- no shell/filesystem capability by default;
- a fresh process for every speculative run;
- a hard process deadline;
- structured stdout/stderr capture;
- a maximum stdout/stderr byte limit.

The parent wx interpreter receives only a structured result and never
merges the child's resulting workspace back automatically.

The Phase 3 MVP target is useful replay for at least 80% of ordinary
Logo-agent tasks: procedures, variables, arithmetic/control flow, and common
turtle state. This is a product coverage target, not a guarantee that every
live-environment feature can be serialized.

The snapshot is an input artifact, not a resume mechanism. A user-defined
procedure, variable, turtle state, library state, or loaded file needed by
the proposed code must either be represented in the snapshot or be explicitly
declared unavailable before execution.

Known edge cases include transient GUI state, open files, in-progress
streams, timers, external processes, editor state, OS resources, and values
that cannot be serialized safely. These cases are recorded as
`snapshot-incomplete`; they are never guessed or silently omitted.

### Snapshot contract

Define a native snapshot operation that records the minimum state needed to
make a new interpreter behaviorally equivalent for the proposed run:

- procedures and their definitions;
- user variables selected or currently present in the workspace;
- turtle state, pen state, palette, and graphics state as supported;
- relevant properties/lists;
- loaded library and source-file identity;
- save version and interpreter revision.

If a piece of live state cannot be saved safely, the run result reports it
as `snapshot-incomplete`; execution does not silently continue from a
different state. For the first MVP, unsupported state is allowed to narrow
the snapshot if it is reported in the manifest and shown to the user.

The child launch script:

1. creates an isolated run directory;
2. writes or copies the parent snapshot;
3. starts the same wx-compatible Logo executable in a child/headless mode;
4. loads the snapshot;
5. verifies snapshot version and revision;
6. runs the proposed source once;
7. captures exact output and interpreter error data;
8. terminates at the deadline;
9. writes a result manifest;
10. exits without opening a second visible wx window unless explicitly
    approved for a graphics-specific test.

### Tasks

1. Reuse or share the Python agent's safe-prelude policy.
2. Implement and audit the portable workspace snapshot operation.
3. Define a binary-discovery and launch contract that is valid on Windows,
   Linux, and macOS.
4. Add one cross-platform fresh-process adapter rather than platform-specific
   fork paths.
5. Capture:
   - output;
   - interpreter error;
   - exit code;
   - timeout;
   - elapsed time.
6. Verify snapshot load failure, incomplete snapshot, and incompatible
   interpreter revision produce explicit errors.
7. Define how turtle graphics, if requested, are isolated or exported.
8. Verify the child process cannot read the parent session's secrets or
   files.

### Tests

- infinite loop is terminated at the deadline;
- the child starts from a snapshot and produces the same variable and
  procedure values as the parent before running the proposal;
- the child modifies a variable/procedure without changing the parent;
- an incomplete snapshot is reported and does not run;
- snapshot load and proposed execution are separate recorded phases;
- the same snapshot can be replayed later for reproducibility;
- a generated file cannot escape the sandbox;
- `SHELL` is denied by default;
- ordinary computation and printing work;
- persistent sandbox state works only when explicitly requested;
- repeated calls use one fresh process per run and leave no live child
  process behind;
- the behavior is covered on Windows, Linux, and macOS without a fork path.
- the 80% use-case target is supported by a named fixture set and measured,
  not inferred from a small demo.

### Security gate

This phase cannot begin without a fresh security review of process launch,
environment isolation, file paths, stderr/stdout parsing, and generated
code exposure.

---

## Phase 4: Native Model Tools

**Goal:** Reach the Python agent's tool-use capability.

### Ollama contract

The native C++ bridge, not a subprocess, owns tool dispatch. Start with
these tools:

1. `run_logo`
2. `lookup_logo_word`
3. `get_logo_help`
4. `get_agent_source`
5. `list_agent_history`
6. `get_logo_value`
7. `get_logo_procedure`
8. `list_logo_names`
9. `get_last_error`
10. `validate_logo_source`

Support:

- one or more tool calls in one assistant message;
- tool argument decoding;
- unknown tool errors;
- malformed tool arguments;
- repeated tool rounds;
- a bounded total tool count;
- assistant, tool, and final messages in history.

### Tool behavior

`run_logo` chooses one execution policy:

- parse-only;
- explicit in-process;
- isolated sandbox.

`lookup_logo_word` reads the live Logo symbol table in-process. It returns:

- exact canonical spelling;
- primitive or procedure;
- arity;
- defaults;
- buried/unburied state;
- primitive C symbol or user-defined procedure;
- short help name if one exists.

`get_logo_help` reads the bundled or installed help file directly from the
configured help directory. It does not launch Python or a separate process.
The word is resolved through `lookup_logo_word` first and normalized before
the file is opened.

`get_agent_source` returns only source named by the model or selected for
the active task, with an explicit size cap. It is not a general filesystem
read tool.

`list_agent_history` returns structured event references, not the entire
raw log.

`get_logo_value` returns a bounded printable representation of one named
variable. It must reject writer-sensitive values and redact values marked
secret.

`get_logo_procedure` returns a bounded representation of one user
procedure, its inputs, and body.

`list_logo_names` lists primitive/procedure/variable names in bounded,
paginated form. It must not dump values by default.

`get_last_error` returns the structured interpreter error captured in Phase
1; it never infers status by reading terminal text.

`validate_logo_source` returns the same structured validator result used by
the run path, with no execution.

Additional low-risk candidate tools for later review:

- `get_turtle_state`;
- `get_workspace_summary`;
- `get_procedure_arity`;
- `get_environment_setting`;
- `list_open_files` with names only;
- `get_logo_version`;
- `get_last_printed_output`.

Do not add shell, arbitrary file read/write, environment mutation, network,
or editor tools.

### Model feedback

Tool output is sent back as a role `tool` message with exact result
classification. A failure message instructs the model to repair and retry
the whole source, not only one line.

### Tests

- correct tool call executes;
- unknown tool returns a tool error;
- malformed args never execute;
- two sequential tool calls work;
- symbol-table lookup agrees with the actual primitive/procedure;
- `get_logo_help` path traversal is rejected;
- help lookup does not launch a process;
- procedure and value tools respect caps and redaction;
- tools read exact live state rather than terminal text;
- a tool result can drive a second model turn;
- tool-loop limits terminate with a structured failure;
- no source executes when the selected policy forbids it.

---

## Phase 5: Streaming, Cancellation, and wx UX

**Goal:** Match the Python agent's responsive interaction without losing
Logo's direct in-process use.

### Tasks

1. Decide whether to remain blocking in a final MVP or add a cancelable
   `wxWebRequest` path.
2. If adding streaming:
   - process only one assistant stream per request;
   - display content and thinking consistently;
   - collect tool calls across chunks;
   - keep final history once complete;
   - cancel cleanly from the wx Stop path or a dialog.
3. Add a concise request status line:
   - model;
   - policy;
   - attempt;
   - timeout;
   - elapsed time.
4. Keep terminal output and GUI dialogs consistent.
5. Never expose hidden thinking as assistant content.

### Tests

- partial stream followed by disconnect;
- malformed NDJSON chunk;
- cancellation at each stage;
- window close;
- request reuse after cancellation;
- no stale result;
- no GUI event-loop deadlock.

---

## Phase 6: Training-Data Curation, History, Logs, and Statistics

**Goal:** Match the Python agent's operational visibility and persistence.

Phase 1 owns raw local capture. Phase 6 turns that capture into a usable
future post-training dataset without making publication implicit.

The Phase 6 input is the canonical
`ucblogo-copilot/data/agent-runs/` archive, not scattered runtime logs.

### History and transcripts

- configurable prompt history;
- append-only raw event log;
- normalized chat transcript derived from the raw event log;
- timestamped user, assistant, tool, retry, and stats entries;
- no-history option;
- explicit file paths;
- bounded rotation or explicit failure on full/unwritable paths.

### Training-data curation

Add an offline, explicit export pipeline that creates reviewable examples:

- prompt and final context;
- model proposal;
- exact normalized Logo source;
- exact Logo command/instruction list;
- exact output bytes;
- exact interpreter error classification;
- tool inputs and results;
- retry cause and repair;
- success/failure label with evidence;
- model and generation settings;
- interpreter/build/package revision;
- execution policy and safety decision.

Do not use terminal-text heuristics as labels. Derive labels from the
Phase 1 structured error callback and validator.

Label candidate quality:

- `success`;
- `syntax_repair`;
- `runtime_repair`;
- `policy_reject`;
- `transport_failure`;
- `user_cancel`;
- `ambiguous`.

Examples marked `ambiguous` are retained for human review, never silently
turned into negative training examples.

Add:

- run-level consent metadata once the feature becomes multi-user;
- redaction and secret-field review;
- duplicate detection;
- prompt/source hashes;
- PII and workspace-path warnings before external sharing;
- per-example human acceptance/rejection;
- an export manifest with schema version and source hashes;
- an offline validation command for every example;
- no automatic upload, training, or model publication.

### Statistics

Extract and display:

- wall latency;
- prompt evaluation tokens;
- output tokens;
- prompt/output durations;
- model load time;
- total duration;
- selected model and current options.

Add an Ollama status word to report:

- loaded model;
- context length;
- VRAM state;
- parameter size.

### Configuration

Add one read-only `AGENTCONFIG` result and one explicit configuration
procedure, rather than relying only on scattered globals.

### Tests

- transcript append is ordered and preserves prior entries;
- a printed error-looking string is labelled success from structured
  interpreter evidence;
- an interpreter error with misleading output is labelled error;
- raw and normalized records link by run/event ID;
- exported examples have an audit manifest;
- no secret or model weight data is logged;
- unwritable directory returns an explicit error;
- stats remain optional and never break content handling;
- history reset cannot affect unrelated Logo state.

---

## Phase 7: Parity+ Hardening and Packaging

**Goal:** Finish behavior that is stronger than the Python MVP without
changing the core words.

### Improvements

- one shared configuration and validation module;
- machine-readable result versioning;
- source-policy reason codes;
- a common error catalog shared by model feedback and tests;
- deterministic fixture server;
- packaged launcher verification;
- optional confirmation profiles:
  - always;
  - once per session;
  - tests only;
- explicit audit trail for unsafe-mode decisions.

### Compatibility

- terminal behavior unchanged unless a terminal adapter is explicitly added;
- the Python terminal agent remains unchanged throughout this roadmap;
- no terminal-agent issue is treated as a wx-agent blocker unless it exposes
  a shared API defect;
- Web Edition unchanged unless separately approved;
- existing ASK result behavior remains stable unless a versioned breaking
  change is reviewed.

### Exit criteria

- every Python agent feature is present, intentionally different, or
  deferred with an approved rationale;
- no undocumented execution path;
- package and source behavior match;
- no generated-help or package drift;
- final independent review and QA pass.

## Cross-Phase Test Policy

Each phase must have:

1. a deterministic no-network fixture;
2. intended-red evidence before production changes;
3. focused green evidence;
4. at least one real-Ollama smoke only when the phase touches the request or
   model contract;
5. focused GC/lifetime tests for C++ changes;
6. a terminal no-regression build;
7. a wx no-regression build;
8. ASAN/UBSAN for source changes affecting C++ lifetime or process state.

Tests must state:

- exact build configuration;
- exact executable;
- exact `LOGOLIB` and `LOGOHELP`;
- fixture URL and lifecycle;
- model tag;
- timeout;
- which suites loaded and ran.

## Risks

### Highest risks

1. Same-process generated code has access to the user's full Logo state.
2. A same-process execution timeout may interact with evaluator state,
   `CATCH`, `STOP`, or GC.
3. If Shellback and the pure-Logo runner each invent a different timeout
   mechanism, they may duplicate or conflict with the shared event path.
4. Tool calling adds a new model-controlled execution path.
5. Streaming introduces wx event-loop reentrancy.
6. Process isolation may be difficult to make portable across Windows,
   Linux, and macOS.
7. A large Logo-side JSON implementation may duplicate a parser badly.
8. Blocking HTTP and UI cancellation are UX tradeoffs, not transport
   correctness issues.

### Stop conditions

Stop the affected phase when:

- a packet needs a new thread or evaluator change;
- a denylist change cannot be justified;
- a request body or safety policy becomes ambiguous;
- a source result mutates state before validation;
- a test passes without proving its intended behavior;
- the exact package differs from the reviewed source;
- an execution timeout does not restore the interpreter;
- implementation scope expands beyond the approved phase.
- an agent run exits without recording all emitted agent output in the
  canonical `data/agent-runs/` location;
- any code path writes the only copy of an agent artifact outside the
  canonical archive;
- raw or normalized run data is deleted or overwritten automatically.
- Git or host-repository behavior appears in the wx C++ code or Logo
  library.
- a packet modifies `scripts/logo-agent.py`, terminal-agent tests, or the
  terminal launch path.

## Recommended Parallel Map

### Phase 0

- source inventory;
- Python test-to-requirement matrix;
- current wx baseline;
- packaging audit.

### Phase 1

- request-option packets;
- validator packets;
- denylist packet;
- confirmation/result packet;
- evaluator-deadline research/prototype;
- fixture tests;
- docs/help.

The evaluator-deadline work is the critical path. If it cannot be proven
in a bounded prototype, Phase 1 drops auto-execution and Phase 3 owns
isolated execution.

### Later phases

No phase beyond Phase 1 starts until Phase 1 has final independent QA and
human acceptance.

## Upstream Maintainer Brief

The work adds small, explicit Logo words for local-model interaction and a
reviewable execution wrapper, while the existing request and ASK words remain
non-executing. The first phase brings model controls, source validation,
dangerous-word blocking, confirmation, retry evidence, and an execution
deadline. Later phases add opt-in history, sandbox execution, and model tools
only behind separate reviewed gates.

The upstream-facing case is:

- useful local-model assistance inside native wx UCBLogo;
- no automatic execution in the basic API;
- a bounded and inspectable opt-in execution path;
- native and test-fixture evidence for transport, safety, and cancellation;
- no terminal or Web Edition behavior change unless separately approved.

## Todo Summary

These are mirrored in the session SQL ledger:

1. ~~`baseline-matrix` — record Python versus wx parity matrix.~~ **Done**
2. `phase0-evidence` — verify current build, package, source, and tests.
3. `phase1-test-plan` — define acceptance for options, validator, safety,
   confirmation, deadline, and retry.
4. `phase1-implementation` — implement approved Phase 1 packets.
5. `phase1-review-qa` — independent review and aggregate QA.
6. `phase2-plan` — plan parse-only repair and explicit session history.
7. `phase3-plan` — plan isolated execution and security review.
8. `phase4-plan` — plan tool protocol and help loop.
9. `phase5-plan` — plan streaming/cancellation and wx UX.
10. `phase6-plan` — plan persistent logs, histories, and stats.
11. `phase7-plan` — plan parity+ hardening and release.

## Review Questions for the Human

1. Is Phase 1's explicit execution result shape acceptable?
2. Should confirmation happen in the terminal prompt, a wx dialog, or
   support both?
3. Is the Python 30-word denylist the initial safety contract, or should it
   be smaller/larger?
4. Should `ASKLOGORUN` retry runtime failures automatically after first
   approval, or ask for approval again after each failed attempt?
5. Is the same-process execution deadline allowed to depend on evaluator
   work, or must it be process-isolated before any automatic execution?
6. Should model tools remain later than sandbox execution, as this Plan
   proposes, or should read-only tools such as symbol/help/procedure lookup
   move into Phase 1?
7. Which Python features are “reference only” rather than required
   compatibility behavior?
8. Is raw agent capture on by default for local use acceptable, with an
   explicit off switch and no upload?
9. Deferred until the first multi-user or external-sharing use case:
   which event fields need redaction in addition to raw owner capture?
10. For the first post-training dataset, which tasks matter most:
    arithmetic/control flow, turtle drawing, syntax repair, help lookup,
    procedure repair, or general tutoring?
11. **Resolved:** `ucblogo-copilot/data/agent-runs/` is the canonical
    permanent local source of truth.
12. **Resolved:** completed run data is auto-committed, one run per local
    commit, with no automatic push or publication.
13. Terminal-agent follow-up scope is deferred until after wx agent final
    acceptance.
