# Specification: Shellback Native wx Logo Agent

**Status:** Draft future-state specification
**Scope:** native wx UCBLogo on Windows, Linux, and macOS
**Plan source:** `plan.md`, Shellback wx Logo Agent Feature-Parity Roadmap
**Implementation authority:** none

## 1. Goal

The product name is **Shellback**. A Shellback is a sailor belonging to the
Order of Neptune, initiated in an Equator line-crossing ceremony; the names
Trusty Shellback, Honorable Shellback, and Son of Neptune describe the
tradition. This is naming rationale, not runtime behavior or an instruction
to imitate a personality.

Shellback SHALL let a UCBLogo user ask a local open-weight
model for general text, UCBLogo source, and source repair from inside the live
Logo environment.

The product SHALL work on older computers without a paid model API, a cloud
account, or a requirement to own a high-end GPU. Ollama or a compatible local
chat service is the model runtime.

Every agent interaction SHALL become durable local evidence for later
UCBLogo post-training. The wx binary SHALL not know about Git or the
`ucblogo-copilot` host repository. An optional project launcher SHALL own
repository paths, archival, and local auto-commits.

## 2. Scope

### In scope

- native wx UCBLogo;
- direct Logo procedures;
- loopback-local model service;
- wx-native source proposal, validation, retry, and execution policy;
- optional host launcher in `ucblogo-copilot`;
- durable run capture for future post-training.

### Out of scope

- Web Edition;
- terminal-edition changes;
- modification or retirement of the Python terminal agent;
- paid cloud APIs;
- automatic upload, training, or publication;
- Git behavior in wx C++ or the Logo library;
- arbitrary remote model endpoints without separate security review.

## 3. Public Logo Interface

### 3.1 Non-executing request words

```logo
ASKTEXT prompt
(ASKTEXT prompt system-text)

ASKLOGO prompt
(ASKLOGO prompt system-text)

ASKLOGOMIXED prompt
(ASKLOGOMIXED prompt system-text)

(MODELREQUEST prompt system-text history timeout)
```

`ASKTEXT` outputs general text. `ASKLOGO` outputs source only.
`ASKLOGOMIXED` outputs prose and clearly separated source.

These words SHALL NOT call `RUN`, `RUNRESULT`, `LOAD`, or `SHELL`
implicitly. `MODELREQUEST` SHALL return:

```logo
[status text updated-history]
```

On 2xx success, history gains the user and assistant messages. On failure,
history is unchanged. HTTP/model errors raise catchable Logo errors.

### 3.2 Source repair

```logo
ASKLOGOFIX goal
(ASKLOGOFIX goal attempts)
```

`ASKLOGOFIX` MUST request, validate, record, and repair bounded proposals
without executing model output.

### 3.3 Explicit execution

```logo
ASKLOGORUN goal
(ASKLOGORUN goal attempts confirmation-policy)
```

`ASKLOGORUN` SHALL:

- show the exact candidate source;
- validate structure and policy before execution;
- require confirmation by default;
- enforce a dangerous-operation policy;
- enforce an independent execution deadline when the timeout feature is
  available; before that feature exists, clearly mark execution as
  experimental and allow the user to stop a hung run manually;
- record and return source, result, error, attempts, history, and timing;
- never silently rerun a side-effecting proposal.

### 3.4 Snapshot execution

The finished agent SHALL expose an isolated snapshot-execution policy:

1. save the current parent workspace;
2. start a fresh Logo process;
3. load the snapshot;
4. run the candidate once;
5. capture structured result and error;
6. never merge child state back automatically.

This one model SHALL be used on Windows, Linux, and macOS. Fork optimization
is out of the MVP and may be studied later.

### 3.5 Configuration

The effective configuration SHALL include:

```logo
agenturl
agentmodel
agenttimeout
agentattempts
agentthink
agenttemperature
agenttopp
agentnumctx
agentnumpredict
agentsourcenumpredict
agentpolicy
agentconfirmed
agentcapturepath
```

`AGENTCONFIG` SHALL return read-only effective settings and their provenance.
Invalid values SHALL fail locally before HTTP.

## 4. Model Request Contract

Requests SHALL use `/api/chat` and MAY include:

- `model`;
- `messages`;
- `stream`;
- `think`;
- `tools`;
- `options.temperature`;
- `options.top_p`;
- `options.num_ctx`;
- `options.num_predict`.

Initial defaults:

- `stream:false`;
- `think:false`;
- temperature `0.05`;
- `top_p` `0.9`;
- `num_ctx` `8192`;
- `num_predict` `512`.

Endpoint policy remains loopback-local unless separately reviewed.

## 5. UCBLogo Prompt and Validation

Source mode SHALL include a reviewed UCBLogo dialect contract covering:

- words, vertical bars, and lists;
- `PRINT`, `SHOW`, `OUTPUT`, and `STOP`;
- `TO` and `END`;
- arithmetic, `MODULO`, `<>`, and unsupported `%`/`!=`;
- local variables and dynamic scope;
- recursion and loop termination;
- no implicit execution;
- source-only response formatting.

Before execution, candidate source MUST pass:

- balanced `[]`, `()`, `{}`, and vertical bars;
- matched `TO` and `END`;
- prose-in-source detection;
- `!=` and `%` rejection;
- common ambiguous `PRINT "phrase` normalization;
- Markdown fence normalization or rejection;
- non-empty source check;
- source byte/token cap;
- dangerous-word policy;
- parser check.

Validation SHALL return stable reason codes.

## 6. Execution Policies

### Policy A: Parse-only

- MUST NOT call `RUN`, `RUNRESULT`, `LOAD`, or `SHELL`;
- MUST NOT mutate procedures, files, or workspace state;
- MAY request, validate, record, and repair.

### Policy B: Explicit in-process

- user calls an execution word or approved tool;
- confirmation is required by default;
- dangerous operations require a visible policy result;
- execution deadline is required for the finished product; if the timeout
  feature is not available in an experimental build, the UI SHALL warn that
  a run may hang and defer timeout rather than disable execution;
- stdout/output and structured errors are both captured;
- side-effecting retries require fresh approval unless a reviewed
  non-interactive mode is explicit.

### Policy C: Isolated snapshot

- save the live workspace;
- start one fresh process per speculative execution;
- load the snapshot;
- run exactly once;
- never merge child state back automatically;
- report incomplete snapshot state explicitly.

The Phase 3 MVP target is useful replay for at least 80% of ordinary Logo
tasks, measured by a named fixture set. Known unsupported state MUST produce
`snapshot-incomplete`.

## 7. Dangerous-Operation Policy

The default denylist SHALL initially match the Python baseline:

```text
close, closeall, dribble, editfile, ed, edall, edit, epspict,
erasefile, load, loadpict, nodribble, openappend, openread,
openupdate, openwrite, po, poall, prefix, reader, save, savepict,
savel, setlibloc, setprefix, setread, seteditor, setwrite, shell,
writer
```

A quoted word or prose mention SHALL not be treated identically to an actual
operation where the parser can distinguish them. Ambiguous cases are
rejected.

An unsafe override MUST be explicit for one call or one session, recorded in
the run manifest, and never become the persistent default.

## 8. Retry and Agent Loop

The default maximum is five attempts.

Each retry SHALL retain:

- original goal;
- fixed mode prompt;
- previous candidate;
- exact validation/tool/runtime result;
- policy context;
- bounded relevant history.

Retry categories:

- source validation;
- unknown word/procedure;
- arity/no-value error;
- parser or structural error;
- `OUTPUT`/`STOP` misuse;
- runtime error;
- execution timeout;
- policy rejection;
- HTTP/model failure;
- ambiguous or no-output result only where the selected policy permits.

Printed text containing `error` or `failed` SHALL NOT itself trigger a
retry. Retry classification SHALL use structured interpreter evidence.

## 9. Structured Interpreter Evidence

The wx bridge SHALL instrument interpreter behavior directly and distinguish:

- success with output;
- success with no output;
- printed error-looking text;
- caught interpreter error;
- uncaught interpreter error;
- user `THROW` with a non-error tag;
- parser/evaluator abort;
- timeout;
- cancellation;
- transport/model failure;
- policy rejection.

Where available, events SHALL include stable error code, procedure, offending
operation, evaluator depth, catch state, and printable diagnostic.

Instrumentation SHALL be opt-in, bounded, non-recursive, and unable to
corrupt evaluator state.

## 10. Native Model Tools

The native C++ bridge MAY expose:

1. `run_logo`
2. `lookup_logo_word`
3. `get_logo_help`
4. `validate_logo_source`
5. `get_agent_source`
6. `list_agent_history`
7. `get_logo_value`
8. `get_logo_procedure`
9. `list_logo_names`
10. `get_last_error`

Later read-only tools MAY expose turtle state, workspace summary, version,
arity, last output, and names of open files.

`lookup_logo_word` SHALL inspect the live symbol table.
`get_logo_help` SHALL open the configured help source directly. Neither
shall launch Python or a helper process.

Tool calls MUST be bounded, malformed-safe, recorded, and restricted by the
selected execution policy. Arbitrary shell, filesystem, environment, editor,
or network tools are prohibited.

## 11. Structured Results

Execution and tool words SHOULD return a versioned richer result equivalent to:

```logo
[
  ok-or-failed
  phase
  policy
  source
  output
  error
  attempts
  history
  timing
]
```

`MODELREQUEST` retains its smaller legacy result shape.

## 12. Canonical Capture Archive

For this owner-only project, the canonical permanent archive SHALL be:

```text
ucblogo-copilot/data/agent-runs/
  YYYY/
    MM/
      DD/
        <UTC-timestamp>-<run-id>/
```

The optional host launcher owns this path. The wx binary and Logo library
SHALL NOT know about Git or the repository.

Each run MUST include:

- `manifest.json`;
- `events.jsonl`;
- a derived conversation view;
- raw request and response files;
- proposed and normalized source;
- exact commands/instruction lists;
- output bytes;
- structured errors;
- tool inputs/results;
- confirmations and retries;
- model and request settings;
- timing/statistics;
- source, host, binary, and package identity.

The manifest SHALL bind every artifact to its hash and every event to a run,
turn, parent event, timestamp, and monotonic sequence.

Completed runs:

- are never rotated, truncated, overwritten, or auto-deleted;
- produce one local host-repository commit per run;
- are not pushed, uploaded, released, or published automatically;
- remain intact and visible if the commit fails.

Temporary, cache, package, or dribble files may be transport intermediates
but MUST be copied into the canonical run before normal exit.

## 13. Training-Data Truth and Curation

Dataset labels SHALL derive from structured validator/interpreter evidence:

- `success`;
- `syntax_repair`;
- `runtime_repair`;
- `policy_reject`;
- `transport_failure`;
- `user_cancel`;
- `ambiguous`.

A printed error-looking string is a success. A real interpreter error is an
error even if output looks normal. Ambiguous cases remain ambiguous.

Later curation SHALL produce reviewable exports with:

- source hashes;
- duplicate detection;
- human accept/reject;
- schema version;
- exact source revision;
- manifest of all contributing events;
- no automatic upload or training.

Consent, redaction, PII UI, and multi-user privacy controls are deferred
until the first additional user or external-sharing path. Current owner-only
capture is on by default and local.

## 14. Streaming and Cancellation

Streaming is deferred to Phase 5. If implemented, it SHALL:

- process one stream at a time;
- assemble tool calls across chunks;
- keep thinking and content separate;
- support cancellation;
- prevent stale callbacks;
- archive partial and cancelled streams.

Hidden reasoning SHALL NOT become final assistant content.

## 15. Statistics and Future CO2 Work

The agent SHALL capture and expose when available:

- wall time;
- prompt/output token counts;
- prompt/eval/total duration;
- load duration;
- model/settings;
- execution policy and attempt count.

Missing stats MUST NOT invalidate a valid content response.

Local energy and CO2 estimation is a future research todo. Until defensible
hardware telemetry and grid-carbon inputs exist, reports SHALL say
`unavailable`. They MUST NOT derive emissions from elapsed time alone or
invent wattage.

## 16. Packaging

The distributable wx binary SHALL work without the host repository and
without Git.

A packaged launcher MAY set `LOGOLIB`, `LOGOHELP`, model settings, and a
capture sink. The `ucblogo-copilot` project launcher MAY additionally create
and commit canonical run directories.

Basic `HTTPPOST`, `MODELREQUEST`, and ASK words SHALL not require either
launcher.

## 17. Acceptance

### Transport and model

- exact request option tests;
- local Ollama smoke test;
- malformed response tests;
- timeout and cancellation tests;
- no forbidden remote endpoint behavior.

### Source and execution

- structural/dialect validators pass;
- dangerous-word coverage passes;
- confirmation precedes execution;
- when the timeout feature exists, the execution deadline restores the
  interpreter; before then, the experimental no-timeout state is explicitly
  warned and recorded;
- retry count is bounded;
- ASK words remain non-executing;
- snapshot fixture set covers representative procedures, values, and turtle
  state;
- same snapshot-process model is used on all platforms.

### Capture

- every run has one canonical archive;
- raw and normalized evidence link by IDs;
- actual interpreter status is not inferred from printed text;
- every artifact is hashed;
- one local commit contains only one completed run;
- no Git command occurs in wx C++ or Logo code;
- interrupted runs retain completed events and a recoverable manifest.

### Quality

- focused tests;
- wx no-regression build;
- terminal no-regression build where shared APIs require it, but no terminal
  agent implementation work;
- ASAN/UBSAN for relevant C/C++ paths;
- package/source parity;
- exact revision/build/model/fixture identity;
- independent review and QA.

## 18. Open Decisions

1. Confirmation UI: prompt, wx dialog, or both.
2. Fresh confirmation after every runtime retry or once per accepted run.
3. Exact warning and user acknowledgment for experimental runs without a
   timeout while the core timeout feature is deferred.
4. Which read-only native tools move into Phase 1.
5. JSONL schema and manifest field versions.
6. Commit failure behavior: warn-and-continue or stop launcher exit.
7. The named fixture set for the 80% snapshot target.

## 19. Non-Goals

The finished wx agent does not promise to:

- replace code review;
- execute arbitrary generated source without review;
- serialize every possible live GUI/resource state;
- fork a GUI process on Unix;
- make in-process execution side-effect-free;
- upload or train automatically;
- infer errors from printed text;
- replace the terminal agent in this roadmap;
- add cloud model support without separate policy and security review.
