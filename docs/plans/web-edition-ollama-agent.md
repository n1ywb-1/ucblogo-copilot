# Project Plan: Web Edition Ollama Agent

Status: Proposed; planning only. This document does not authorize source
implementation, publishing, or deployment.
Date: 2026-12-14

## Purpose

Build a first-class Ollama-backed agent inside UCBLogo Web Edition. The agent
shall be usable from the browser interface and from Logo, understand the live
UCBLogo workspace, and help propose, validate, and deliberately execute Logo
source.

The Web Edition is the product target. Python terminal and native wx work are
research inputs, not requirements to reproduce or finish. Native or terminal
reuse is optional follow-up work after the browser agent proves useful.

## Decisions

1. Do not use generic `runjs` as the production transport. It may be used for
   a narrow proof of concept, but the agent shall have a dedicated typed
   C/JavaScript boundary with no JavaScript source evaluation.
2. Add a dedicated asynchronous Ollama client for Web Edition rather than a
   generic unrestricted HTTP primitive.
3. Keep browser networking policy visible. Direct LAN access requires Ollama
   CORS configuration. The recommended local development topology is a
   fixed-target, same-origin development proxy.
4. Start with complete non-streaming responses for request/reply correctness.
   Add streaming only after cancellation and state transitions are stable.
5. Model output shall not execute implicitly.
6. Browser agent orchestration may live in JavaScript. Logo remains
   authoritative for source validation, workspace inspection, evaluator
   errors, and execution.
7. Do not call back into the active C evaluator from an asynchronous browser
   callback. Route Logo work through the existing evaluator-safe event or
   queued-input boundary.
8. Web-first implementation shall not wait for Python, terminal, or wx feature
   parity.
9. Preserve native reuse opportunities through stable data contracts, not by
   creating a premature cross-platform agent framework.

## Current Evidence

The following work informs this plan:

- [Python Logo agent](../../scripts/logo-agent.py) demonstrates Ollama chat
  and generate requests, streaming, help lookup, UCBLogo execution, source
  validation, dangerous-operation filtering, retries, statistics, and
  conversation logging.
- [Python Logo agent manual](../logo-agent-user-manual.md) records the current
  request/tool/runtime flow.
- [Shell and HTTP research](../research/ucblogo-shell-ollama-http-2026-12-12.md)
  establishes why `SHELL` is unsuitable for a browser or reliable HTTP
  transport.
- [Native wx MVP plan](native-wx-logo-agent-mvp.md) is a superseded but still
  useful record of explicit history, result, HTTP, and safety contracts.
- [Native wx MVP test plan](native-wx-logo-agent-mvp-test-plan.md) records
  deterministic fixtures and behavior-level acceptance cases from the original
  MVP.
- [Native wx MVP plan v2](native-wx-logo-agent-mvp-v2.md) records the later
  blocking `HTTPPOST` experiment and freezes useful public semantics,
  including `MODELREQUEST` and the non-executing `ASK` words.
- [Shellback future-state specification](../specs/shellback-wx-logo-agent.md)
  records the broader proposed request, tool, safety, capture, and execution
  surface.
- [Shellback feature-parity plan](shellback-feature-parity-plan.md) provides
  research on validation, tool calls, safety, capture, isolation, and retry
  classification.
- [Shellback small-model training plan](shellback-small-model-training-phase-0.md)
  records the local-model bootstrap, calibration, trajectory, and evaluation
  work that may inform future Web Edition model quality.
- [Logo timeout-actions draft](logo-timeout-actions-draft.md) is the dependency
  reference for the evaluator-safe timeout concern raised by the independent
  review.
- Draft post
  [“I Can Talk to the Turtle: A Local AI for UCB Logo”](../../logoturtlestuff/talking-to-the-turtle-blog.md)
  documents the Python/wx demonstration and its user-facing product story.
  Its generated Blogger fragment is
  [talking-to-the-turtle-blog.html](../../logoturtlestuff/talking-to-the-turtle-blog.html).
- Draft post
  [“Talking to the Turtle: A Text and Speech Accessibility Workflow”](../../logoturtlestuff/talking-to-the-turtle-accessibility-blog.md)
  records accessibility use cases and constraints. Its generated Blogger
  fragment is
  [talking-to-the-turtle-accessibility-blog.html](../../logoturtlestuff/talking-to-the-turtle-accessibility-blog.html).
- The Web Edition
  [`wasm` branch](https://github.com/n1ywb-1/ucblogo-code/tree/wasm) already
  provides `runjs` Promise completion, Asyncify-based yielding, a UI event
  queue, and browser/non-browser guards. These are runtime evidence, not the
  final agent API.
- [bootstrap_ollama.py](../../scripts/bootstrap_ollama.py) can provision
  models and check a local or LAN Ollama daemon. It is host-side development
  infrastructure, not browser runtime code.

No current plan or implementation makes the Web Edition agent operational.

## Product Goal

The first useful Web Edition agent shall let a user:

1. configure an Ollama endpoint and model;
2. verify that the endpoint is reachable;
3. ask for general text, UCBLogo source, or mixed prose and source;
4. see a structured result without automatic execution;
5. validate or inspect proposed Logo source;
6. approve an execution request explicitly;
7. see exact output, structured errors, and retry status;
8. cancel a pending model request; and
9. continue a conversation without losing unrelated Logo workspace state.

## Non-Goals

The following work shall not block the Web Edition:

- Python-agent parity;
- wx agent completion;
- terminal-agent completion or retirement;
- a portable native HTTP implementation;
- API-key authentication or paid cloud model APIs;
- arbitrary remote model proxying;
- native subprocess sandboxing;
- automatic Git, upload, training, or publication behavior;
- automatic execution of model output;
- a general-purpose `HTTPPOST` browser primitive; and
- a cross-platform agent framework before Web Edition proves the contracts.

## Architecture

```text
Browser UI / Settings
        |
        v
Web Agent Controller
  - conversation state
  - request lifecycle
  - streaming/cancellation
  - tool loop
  - approval workflow
        |
        +---------------------------+
        |                           |
        v                           v
Dedicated Ollama Client       Queued Logo Tool Adapter
  - fixed JSON schema           - validation
  - fetch/stream                - symbol/help lookup
  - timeout/abort               - workspace inspection
  - typed errors                - approved execution
        |                           |
        v                           v
Ollama / local proxy       UCBLogo C/Wasm evaluator
```

### Component Ownership

| Component | Owner | Responsibility |
| --- | --- | --- |
| Agent UI | JavaScript/HTML/CSS | Prompt entry, response display, cancellation, approval, status |
| Agent controller | JavaScript | State machine, history, retry bounds, tool loop |
| Ollama client | JavaScript plus dedicated C bridge | Typed request, parse, stream, cancellation, timeout |
| Logo bridge | C/Wasm plus a narrow JS adapter | Safe values and completion crossing into Logo |
| Source validator | C/Logo/Web shared logic as proven | Stable validation results; no execution |
| Workspace tools | C/Wasm | Exact symbols, procedures, values, help, errors, turtle state |
| Execution adapter | C/Wasm event boundary | Explicit in-process run or later isolated worker run |
| Local development proxy | Node development server | Same-origin forwarding to one configured Ollama host |

### Expected Source Surfaces

Phase 0 shall verify the current owners and exact diffs on the `wasm` branch.
The expected first implementation surfaces are:

- `weblib.c` or a narrowly scoped sibling: dedicated async bridge primitive;
- `liblogo.js`: the typed Asyncify/Promise boundary, if the C-side owner needs
  a JS library function;
- `pre.js`: Ollama client, agent state integration, and runtime-safe event
  delivery;
- `shell.html`: settings and later assistant UI;
- `webstartup.lg`: Logo-level wrappers after the C bridge exists;
- `webedition.md`: user and networking documentation;
- `webserver.js`: development-only fixed-target proxy;
- browser acceptance fixtures and focused Node/Logo tests: protocol, bridge,
  UI, cancellation, and runtime regression coverage.

Generated `ucblogo.html`, `ucblogo.js`, `ucblogo.wasm`, and service-worker
artifacts are outputs. Do not edit them directly.

## Browser Networking

Two supported development modes shall be documented.

### Recommended: same-origin development proxy

```text
http://localhost:8080/ucblogo.html
        |
        | same-origin /ollama/api/chat
        v
Web Edition development server
        |
        v
fixed configured LAN Ollama endpoint
```

The proxy shall:

- accept only configured Ollama API paths;
- use a configured upstream base URL, never a URL supplied by a request;
- allow only methods required by the Ollama API;
- reject path traversal and unexpected query strings;
- enforce a request-body cap;
- preserve streaming responses;
- return transport errors explicitly;
- bind to loopback by default; LAN exposure requires explicit action;
- never become a general-purpose open proxy.

### Optional: direct LAN fetch

Direct access may be used when:

- the browser can reach the Ollama host;
- the Ollama server binds to the LAN;
- Ollama allows the exact Web Edition origin through `OLLAMA_ORIGINS`;
- mixed-content rules permit the connection; and
- the browser permits the relevant private-network request.

Plain HTTP on a LAN will not work reliably from an HTTPS-hosted Web Edition.
Direct access is therefore a local-development option, not the deployment
baseline.

## Public Agent Contract

### Initial Logo Words

Preserve these composable names:

```logo
ASKTEXT prompt
(ASKTEXT prompt system-text)

ASKLOGO prompt
(ASKLOGO prompt system-text)

ASKLOGOMIXED prompt
(ASKLOGOMIXED prompt system-text)

(MODELREQUEST prompt system-text history timeout)
```

`MODELREQUEST` returns:

```logo
[status text updated-history]
```

Rules:

- successful history gains exactly the user and assistant messages;
- failed local, transport, timeout, or model requests do not change history;
- `ASKTEXT`, `ASKLOGO`, and `ASKLOGOMIXED` return text and do not execute it;
- errors are catchable by ordinary Logo error handling;
- caller data is passed as values, never interpolated into JavaScript source;
- size limits and invalid history are checked before sending a request.

The final casing and user help shall follow existing UCBLogo primitive
conventions.

### Later Execution Words

Only after validation, policy, and UI approval are stable:

```logo
ASKLOGOFIX goal
(ASKLOGOFIX goal attempts)

ASKLOGORUN goal
(ASKLOGORUN goal attempts confirmation-policy)
```

`ASKLOGOFIX` shall only propose and validate source. `ASKLOGORUN` shall display
the exact candidate, show the policy decision, require explicit confirmation by
default, and return a structured result.

## Request And Result Types

The Web Edition shall define versioned JavaScript-level data types, even if
they are initially ordinary objects rather than TypeScript:

```text
AgentRequest
  endpoint
  model
  messages
  system
  options
  tools
  stream
  timeoutMs

AgentTransportResult
  ok
  status
  message
  errorCode
  usage
  rawResponseId

AgentHistoryEntry
  role
  content
  optional tool call/result data

LogoToolResult
  ok
  tool
  value
  errorCode
  diagnostic
  durationMs
```

Stable string error codes are required. User-visible prose shall be derived
from those codes rather than parsed from terminal output.

Initial error categories:

- configuration error;
- connection failure;
- request timeout;
- request canceled;
- HTTP failure;
- malformed JSON;
- invalid Ollama response;
- response too large;
- invalid history;
- tool argument error;
- unknown tool;
- tool limit reached;
- source validation failure;
- policy rejection;
- interpreter error;
- execution timeout.

## Tool Policy

The initial read-only tools are:

1. `get_logo_help`
2. `validate_logo_source`
3. `lookup_logo_word`
4. `get_logo_procedure`
5. `get_logo_value`
6. `list_logo_names`
7. `get_last_error`
8. `get_turtle_state`
9. `get_logo_version`

Every tool shall enforce:

- exact argument shape;
- string and result-size caps;
- bounded counts and pagination;
- no arbitrary file or environment reads;
- no shell, network, editor, or file mutation;
- redaction of values explicitly marked secret;
- structured errors;
- evaluator-safe dispatch.

`run_logo` is a separate later tool with explicit modes:

1. parse and validate only;
2. explicit in-process execution;
3. isolated worker/Wasm execution.

## Safety And Approval

### Non-executing baseline

The default request flow shall never call `RUN`, `RUNRESULT`, `LOAD`, or
`SHELL`. Returning syntactically plausible source is not approval to execute.

### Dangerous operations

Reuse the researched Python denylist initially:

```text
close, closeall, dribble, editfile, ed, edall, edit, epspict,
erasefile, load, loadpict, nodribble, openappend, openread,
openupdate, openwrite, po, poall, prefix, reader, save, savepict,
savel, setlibloc, setprefix, setread, seteditor, setwrite, shell,
writer
```

The implementation shall distinguish quoted words and actual executable use
where the parser can do so. Ambiguous cases are rejected. Any override shall be
explicit for one request or one session and shall appear in the run result.

### Approval UX

Before in-process execution, the UI shall show:

- exact proposed source;
- validation result;
- dangerous-operation decision;
- requested execution mode;
- bounded timeout; and
- an explicit Run and Cancel action.

Side-effecting retries require new approval unless a reviewed, visible
non-interactive mode is deliberately enabled.

## Execution Isolation

In-process execution is the first implementation because it reuses the live
runtime. It is a deliberately limited policy.

The eventual safe execution target is a separate Web Worker containing a second
WebAssembly UCBLogo runtime. The worker shall:

1. receive a bounded workspace snapshot;
2. load only required procedures, variables, and supported turtle state;
3. run the candidate once;
4. enforce a hard deadline;
5. return output, structured errors, and optional SVG;
6. report unsupported snapshot state; and
7. never merge state back into the live interpreter automatically.

A fresh Worker runtime is required for isolated runs. A shared worker that
retains state does not satisfy the isolation policy.

## Phased Delivery

Each phase is independently reviewable and has an exit gate. Passing one phase
does not authorize the next phase.

### Phase 0: Freeze Web Contracts

Tasks:

- [ ] Reverify the active `wasm` branch, source revision, build recipe, and
      current dirty/untracked state before implementation.
- [ ] Freeze the initial Ollama request/response shape and error-code table.
- [ ] Freeze `MODELREQUEST` result and history semantics.
- [ ] Freeze the typed JavaScript transport interface.
- [ ] Define the dev-proxy configuration and allowed upstream/path policy.
- [ ] Define endpoint, request, response, prompt, history, and model size
      limits.
- [ ] Select deterministic fixtures for 2xx, HTTP error, malformed JSON,
      invalid Ollama shape, timeout, cancellation, and oversized response.
- [ ] Decide whether the first POC is disposable `runjs` or goes directly to
      the dedicated bridge. The default is the dedicated bridge.
- [ ] Turn the expected source-surface list into an exact file/hunk inventory
      for the current revision.

Exit evidence:

- a reviewed protocol document or this plan's completed contract appendix;
- fixtures accepted by the test owner;
- exact ownership of source files on the current `wasm` branch;
- no unresolved transport or result-shape ambiguity.

### Phase 1: Dedicated Non-Streaming Transport

Tasks:

- [ ] Add a Web Edition Ollama client with `fetch`, `AbortController`, body
      limits, timeout, and explicit response validation.
- [ ] Add a dedicated C-to-JS bridge that does not use `eval`, `runjs`, Logo
      stdin serialization, or JavaScript source construction.
- [ ] Add configuration for endpoint and model with safe defaults and visible
      effective values.
- [ ] Add one same-origin LAN development proxy path with one configured
      upstream.
- [ ] Return complete `/api/chat` responses with `stream:false`.
- [ ] Add transport diagnostics for connection, CORS/mixed-content, timeout,
      HTTP status, and malformed response.
- [ ] Update Web Edition user/developer documentation.

Required checks:

- browser unit tests for request construction, abort, timeout, response shape,
  and body limits;
- dummy-server browser integration;
- direct-loopback development smoke test;
- LAN proxy smoke test against a real Ollama daemon;
- cancellation leaves the agent and evaluator usable;
- no C/Logo callback reentry and no `runjs` production dependency.

Exit:

One model request can be made from a local Web Edition build, returns a
structured result, and fails safely across the required fixtures.

### Phase 2: Logo Words And Conversation History

Tasks:

- [ ] Implement `MODELREQUEST`.
- [ ] Implement `ASKTEXT`, `ASKLOGO`, and `ASKLOGOMIXED`.
- [ ] Add caller-owned explicit history and system-text behavior.
- [ ] Add source-only and mixed-mode prompts in one maintained source.
- [ ] Add catchable Logo errors for transport and response failures.
- [ ] Add help and manual documentation.
- [ ] Add Logo tests that do not require a live Ollama server.

Required checks:

- exact request body from fixed arguments;
- valid and malformed history;
- 2xx and non-2xx status behavior;
- unchanged history on failure;
- no implicit source execution;
- ASCII and one representative non-ASCII round trip.

Exit:

The four words work in a browser build against fixtures and a real local
model. Plain text and Logo source are only returned, never run.

### Phase 3: Web Agent UI And Session State

Tasks:

- [ ] Add an accessible agent panel without replacing the existing Logo
      command terminal.
- [ ] Add prompt, response, busy, cancel, error, and copy controls.
- [ ] Add endpoint/model status and a connection check.
- [ ] Add explicit conversation state and a New conversation action.
- [ ] Persist user-approved settings, not raw conversations by default.
- [ ] Route agent tool work and source approval through visible state.
- [ ] Add desktop and mobile responsive acceptance coverage.

Required checks:

- keyboard and screen-reader names/states;
- focus restoration after dialogs;
- visible busy and cancel behavior;
- no lost terminal input;
- mobile portrait and landscape;
- storage failure and disabled localStorage;
- cancellation and reconnect from an interrupted request.

Exit:

A person can hold one visible conversation, switch back to the ordinary Logo
terminal, and cancel or recover without reloading Web Edition.

### Phase 4: Read-Only Model Tools

Tasks:

- [ ] Add the initial read-only tool registry.
- [ ] Add live symbol/help/procedure/value lookup through the C/Wasm runtime.
- [ ] Add `get_last_error` from structured interpreter evidence, not terminal
      text.
- [ ] Add bounded tool calls and exact tool-result messages.
- [ ] Parse one or multiple Ollama tool calls and reject malformed calls.
- [ ] Add a tool-round limit and unknown-tool result.
- [ ] Keep all tool work evaluator-safe and non-reentrant.

Required checks:

- symbol and arity agree with the live interpreter;
- help lookup rejects path traversal and malformed words;
- values, procedures, and name lists respect caps/redaction;
- one and multiple tool rounds;
- unknown and malformed tool errors;
- no hidden source execution or workspace mutation.

Exit:

The model can inspect the current Logo environment and repair its answer from
tool feedback without executing proposed source.

### Phase 5: Source Validation, Repair, And Explicit Run

Tasks:

- [ ] Port and improve structural validation.
- [ ] Add stable reason codes and UCBLogo-specific diagnostics.
- [ ] Add dangerous-operation classification.
- [ ] Add bounded parse-only repair.
- [ ] Add `ASKLOGOFIX`.
- [ ] Add the explicit execution approval UI.
- [ ] Add a Logo execution deadline.
- [ ] Return source, output, structured error, attempts, and timing.
- [ ] Retry only failure classes approved for repair; never blind-retry
      ambiguous side effects.

Required checks:

- balanced delimiters and vertical bars;
- `TO`/`END`, common dialect errors, and source caps;
- exact dangerous-word decisions;
- source never executes through repair-only paths;
- execution requires approval;
- infinite loop reaches a structured timeout;
- a printed string containing `error` is not classified as failure.

Exit:

A user can ask for a program, inspect the proposal and validation result, and
run it only after an explicit approval.

### Phase 6: Streaming And Cancellation

Tasks:

- [ ] Parse Ollama NDJSON streaming responses.
- [ ] Display thinking and content as explicitly separate optional streams.
- [ ] Preserve tool calls that arrive across chunks.
- [ ] Abort fetch and ignore late chunks safely.
- [ ] Show connection, interrupted-stream, and final-completion states.
- [ ] Commit final assistant history only once per completed message.

Required checks:

- partial content before completion;
- disconnect before `done=true`;
- cancellation followed by a new request;
- tool call assembled across chunks;
- `done_reason` failures;
- no duplicate assistant history or stale UI update.

Exit:

The browser remains responsive during a streamed request and cancellation
always returns to a usable, unambiguous state.

### Phase 7: Isolated Worker Execution

Tasks:

- [ ] Define and version a bounded workspace snapshot format.
- [ ] Run a second WebAssembly Logo runtime in a Web Worker.
- [ ] Enforce one fresh worker per isolated run.
- [ ] Transfer only declared procedures, variables, and supported graphics
      state.
- [ ] Enforce wall-clock deadline and output caps.
- [ ] Return output, error, timing, snapshot status, and optional SVG.
- [ ] Report unsupported state as `snapshot-incomplete`; do not guess.

Required checks:

- child state cannot mutate parent state;
- infinite loop and oversized output are terminated;
- replay of a supported snapshot is deterministic;
- incomplete or incompatible snapshot is rejected;
- worker exits cleanly after every run;
- no shell, network, or arbitrary host filesystem capability.

Exit:

An approved source proposal can run without mutating the live workspace, with
an explicit structured result.

### Phase 8: Optional Capture And Export

This phase requires a separate privacy and product review.

Tasks:

- [ ] Decide whether local capture is off, opt-in, or session-only by default.
- [ ] Define append-only event and export formats.
- [ ] Capture requests, responses, validation, tools, approvals, execution
      results, revisions, and timings.
- [ ] Provide visible recording state plus delete/export controls.
- [ ] Keep upload, sharing, training, and publication outside the runtime.
- [ ] Avoid storing secrets, credentials, or arbitrary source by default.

Exit:

Capture behavior is explicit, local, controllable, and separately approved.

### Phase 9: Opportunistic Reuse Review

After Web Edition acceptance:

- [ ] Compare web protocol contracts with Python and native behavior.
- [ ] Extract only already-proven prompt, validation, and result definitions.
- [ ] Decide whether each native transport remains independent.
- [ ] Do not regress Web Edition to accommodate a native process model.
- [ ] Require separate user approval and budget for native or terminal work.

This phase is not an implementation dependency.

## Testing Strategy

### Contract Tests

Use deterministic fixtures for:

- valid complete response;
- Ollama HTTP error;
- CORS/network failure;
- timeout;
- cancellation;
- malformed JSON;
- invalid response shape;
- oversized response;
- multiple tool calls;
- malformed tool arguments;
- tool limit;
- valid and invalid Logo source;
- evaluator error versus successful output containing the word `error`;
- interrupted stream.

### Runtime Tests

- JavaScript unit tests own client and state-machine behavior.
- Logo unit tests own primitive argument, history, and result semantics.
- Browser acceptance tests own UI, focus, accessibility, cancellation, mobile,
  and ordinary terminal coexistence.
- A dummy HTTP server owns deterministic transport evidence.
- One explicit real-Ollama smoke test owns LAN integration per relevant phase.
- Node-only tests do not substitute for browser networking or DOM checks.

### Browser Coverage

Use focused desktop Chrome first. Before a release-significant change:

1. desktop Chrome;
2. mobile Chrome emulation or an actual mobile browser;
3. Firefox; and
4. mobile iPad Safari with human coordination.

Report each combination and any unavailable coverage. Do not describe emulated
mobile coverage as physical-device evidence.

## Security Review Gates

A focused security review is required before:

1. exposing a development proxy outside loopback;
2. accepting configurable non-loopback upstreams;
3. adding model-callable tools;
4. enabling any filesystem, editor, or network tool;
5. enabling same-process source execution;
6. implementing a Worker/Wasm sandbox;
7. adding persisted conversation capture or export.

The reviews shall cover request smuggling and path traversal, arbitrary host
proxying, cross-origin behavior, mixed content, prompt injection, tool argument
validation, output caps, evaluator reentry, denial of service, secrets, storage,
and worker capability boundaries.

## Documentation

Update as phases land:

- Web Edition user documentation;
- `HELP` entries for new Logo words;
- a local Ollama/LAN setup guide;
- endpoint and proxy diagnostics;
- agent safety and confirmation semantics;
- known browser networking limitations;
- supported model and browser matrix;
- capture and privacy behavior, if Phase 8 is approved.

Do not describe a planned capability as present before its phase passes.

## Acceptance Of The First Shipped Slice

The first shipped slice is complete when:

1. a local Web Edition build can reach one fixed Ollama endpoint directly or
   through the development proxy;
2. `MODELREQUEST`, `ASKTEXT`, `ASKLOGO`, and `ASKLOGOMIXED` pass deterministic
   and real-Ollama tests;
3. model output is returned but never run implicitly;
4. invalid, stalled, canceled, oversized, and malformed requests fail without
   wedging the evaluator;
5. browser settings show and validate the effective endpoint/model;
6. production code does not depend on generic `runjs`;
7. desktop Chrome and the selected affected mobile-browser checks pass;
8. wx, Python, and terminal behavior remain unchanged;
9. documentation states the supported network topology and limitations; and
10. an independent review finds no unresolved high-risk correctness, safety,
    or evaluator-reentry defect.

## Independent Review Notes

Independent design/code review requested on 2026-12-14. These findings are
recorded as unresolved planning risks; no implementation is authorized or
claimed as complete.

### High: In-process timeout prerequisite is missing

Phase 5 currently requires a bounded in-process Logo execution deadline and
accepts an infinite loop only if it reaches a structured timeout. Cooperative
yielding and the current UI event queue do not by themselves provide a timeout
event, arm/disarm contract, stale-event cancellation, or a way to interrupt a
blocking primitive.

Before Phase 5 is approved for implementation:

- define the browser timer and evaluator-safe timeout event path;
- verify stale timeout cancellation and request identity;
- define structured timeout result ownership;
- verify whether blocking C primitives can be interrupted; and
- provide an outer watchdog/termination design for operations that cannot
  consume evaluator events.

If a safe in-process deadline cannot be proven, defer `ASKLOGORUN` execution
until the isolated Worker runtime exists. Merely setting a JavaScript timer
or HTTP timeout does not satisfy this requirement.

### Medium: Worker isolation needs a proof phase

Phase 7 requires a fresh WebAssembly UCBLogo runtime in a Worker, snapshot
replay, graphics transfer, hard termination, and capability isolation. The
current Web Edition has Web and Node profiles, not a verified headless Worker
profile, and the existing UI-oriented initialization cannot yet be assumed to
instantiate there.

Before Phase 7 is approved for implementation, prove:

- the headless Worker build/entrypoint;
- Worker initialization without terminal or DOM dependencies;
- a versioned workspace snapshot schema;
- supported and `snapshot-incomplete` state rules;
- graphics/SVG result transfer;
- Worker CSP and asset-loading behavior;
- one fresh worker per run and hard termination;
- output and memory limits; and
- network and virtual-filesystem capability boundaries.

This proof should be a separate reviewed gate rather than an assumption hidden
inside the Phase 7 implementation.

### Medium: Tool-loop history representation is ambiguous

The initial `MODELREQUEST` contract says successful history gains exactly the
user and assistant messages. The later tool loop requires assistant tool-call
messages and tool-result messages to be sent back to Ollama. `updated-history`
therefore cannot currently represent both contracts unambiguously.

Before Phase 0 is complete, choose one explicitly documented model:

1. keep caller-visible conversation history separate from the internal
   Ollama/tool-loop message list; or
2. include tool-call and tool-result records in `updated-history`, update the
   exact-append rule, and define their Logo representation.

The request, fixture, result, and test schemas shall use that one choice
consistently. The first option is the current recommendation because it keeps
the simple `MODELREQUEST` contract while allowing the agent controller to own
transient tool rounds.

## Open Decisions

The implementation stages shall resolve these before the affected exit gate:

1. Dedicated C-to-JS bridge return mechanism and memory ownership.
2. Exact browser setting names and localStorage schema version.
3. Default model name versus no selected model.
4. Whether source-only mode uses `/api/generate` or always `/api/chat`.
5. Initial history cap and token/message representation.
6. Whether the assistant UI supports multiple sessions in the first release.
7. Which live workspace state can be represented in the worker snapshot.
8. How much thinking output is displayed or retained.
9. Whether local capture is deferred beyond Phase 8.
10. Whether in-process execution is deferred until the independent Worker
    runtime, based on the timeout prerequisite above.
11. Which public/internal history split is adopted for tool loops.

## Execution Guard

This plan authorizes only the saved plan and its later local commit. Every
implementation phase requires its own explicit authorization, focused test
plan, independent review, and exact source scope.

<!-- Co-authored by GitHub Copilot. Active model and reasoning-effort setting unavailable. Scope: Web Edition Ollama agent plan. Wall-clock time: 3m 44s measured from 2026-12-14 13:52:23 UTC to 13:56:07 UTC. Energy (kWh) and CO2: unavailable. -->
<!-- Co-authored by GitHub Copilot. Active model and reasoning-effort setting unavailable. Scope: independent-review notes. Partial wall-clock time: 30s measured from 2026-12-14 03:12:05 UTC to 03:12:35 UTC. Energy (kWh) and CO2: unavailable. -->
<!-- Co-authored by GitHub Copilot. Active model and reasoning-effort setting unavailable. Scope: Shellback and drafted-blog reference links. Partial wall-clock time: 14s measured from 2026-12-14 03:15:50 UTC to 03:16:04 UTC. Energy (kWh) and CO2: unavailable. -->
