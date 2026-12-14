# Shellback Small-Model Training: Phase 0

## Purpose

Build the data-capture foundation for a small local UCBLogo model by extending
the existing Python terminal agent in `scripts/logo-agent.py`.

This phase does **not** implement the wx agent, alter interpreter internals,
train a model, or authorize a push or release. The wx agent remains deferred.

The primary teacher is MAI Code 2 Flash through GitHub Copilot Max. MAI Code 2
is used for hard prompts and error-recovery examples. Local Ollama models,
starting with a 1.7B target and considering 3B/4B variants, are baselines for
before-and-after UCBLogo benchmarks.

## Goals

1. Capture verified UCBLogo trajectories in JSONL.
2. Support direct/source-oriented examples and tool-enabled trajectories.
3. Isolate independent batch prompts from persistent Logo state.
4. Preserve exact chat and tool shapes needed for later conversion.
5. Record execution metadata without relying only on result-text heuristics.
6. Provide a held-out prompt suite with executable correctness oracles.
7. Keep interactive chat unchanged unless capture is explicitly enabled.

## Training Target Formats

Capture both formats:

- **Tool-enabled trajectories:** teach `get_logo_help`, `run_logo`, tool result
  interpretation, bounded retries, and UCBLogo error recovery.
- **Direct/source-oriented examples:** teach clean source-only, terse, and
  conceptual UCBLogo answers while avoiding unnecessary tool calls.

The raw JSONL format is the source of truth. Conversion to Unsloth, chat
templates, SFT, or DPO happens only after capture and filtering.

Model `"thinking"` content is excluded from SFT messages by default.

## CLI

Add these options without changing existing defaults:

- `--trajectory-file <path>`: append one record per captured task.
- `--dataset-tag <label>`: apply a default tag to prompt records.
- `--prompts-file <path>`: read a plain-text or JSONL prompt suite.
- `--log-interactive-trajectories`: explicitly enable interactive capture.
- `--teacher-model <name>`: override the model name recorded in trajectories.
- `--teacher-backend <backend>`: record whether capture used Ollama, GitHub
  Copilot, or another generation backend.
- `--include-thinking`: retain raw assistant thinking fields in exported
  trajectory JSONL only when explicitly requested.
- `--ollama-api <mode>`: select `auto`, `chat`, or `generate`; auto uses
  generate for source verbosity and chat for terse/verbose.
- `--generate-stop <text>`: repeatable stop text for `/api/generate`.
- `--agent-version <version>`: record the agent revision or release identity
  in trajectory metadata.

Capture is off unless `--trajectory-file` is present. Interactive capture is
off even when `--trajectory-file` is present. Only `--prompt` and
`--prompts-file` are captured by default.

Ollama `auto` mode uses `/api/generate` for source-only prompts and
`/api/chat` for terse or verbose prompts. `/api/generate` records stateless
source trajectories without tool-call schemas. `/api/chat` remains the
tool-enabled path for `get_logo_help` and `run_logo` trajectories. Record the
selected API in every trajectory.

When an item supplies `expected_stdout`, capture must compare normalized
stdout and record an explicit oracle match, mismatch, or not-evaluated status.
An execution success with mismatched stdout is not an overall trajectory
success.

Raw assistant thinking is stored outside `messages` under
`assistant_thinking` only when `--include-thinking` is enabled. It must never
be placed back into the SFT `messages` array.

`--prompt` and `--prompts-file` are mutually exclusive.

## Prompt Suite Input

### Plain Text

Load one prompt per nonblank line. A line whose first nonwhitespace character
is `#` is a comment.

Plain-text items inherit `--dataset-tag` and `--verbosity`.

### JSONL

Load one JSON object per nonblank line:

```json
{"prompt":"Write a UCBLogo reporter for factorial.","verbosity":"terse","tag":"recursion"}
```

Supported fields:

- `prompt`: required nonempty string;
- `prompt_id`: optional stable identifier;
- `tag`: optional string or list of strings;
- `verbosity`: optional `source`, `terse`, or `verbose`;
- `expected_stdout`: optional expected exact or normalized stdout;
- `expected_source_kind`: optional source category for later validation;
- `difficulty`: optional label.

An item-level `verbosity` or `tag` overrides the CLI defaults.

## Trajectory Schema

Each record represents one completed standalone task:

```json
{
  "schema_version": 1,
  "timestamp": "2026-12-13T18:00:00Z",
  "prompt_id": "factorial-001",
  "tag": ["recursion", "reporter"],
  "teacher": {
    "model": "MAI Code 2 Flash",
    "backend": "github-copilot"
  },
  "backend": "terminal",
  "persistent_logo": false,
  "verbosity": "terse",
  "sampling": {
    "temperature": 0.05,
    "top_p": 0.9,
    "num_ctx": 8192,
    "num_predict": 512
  },
  "tools": [],
  "messages": [],
  "outcome": {
    "status": "success",
    "model_turns": 2,
    "logo_runs": 1,
    "help_calls": 0,
    "retry_attempts": 0,
    "had_intermediate_error": false,
    "final_run_ok": true,
    "blocked_primitive": null,
    "timed_out": false,
    "final_status": "success",
    "final_stdout": "120\n",
    "final_stderr": ""
  }
}
```

Required invariants:

- `tools` is the exact tool schema sent to the teacher backend.
- `messages` contains `system`, `user`, `assistant`, and `tool` records.
- Every tool-role record contains a `name`.
- `_stats` and other runtime-only fields are excluded from `messages`.
- Tool argument names remain actual agent names, especially `code`.
- `"thinking"` is excluded from SFT messages. If retained in raw metadata,
  it remains outside `messages`.
- `model_turns`, `logo_runs`, `help_calls`, and `retry_attempts` are separate
  counters.
- The record identifies the prompt suite and agent versions needed to replay
  or reproduce the capture.

## Structured Execution Results

Do not classify blocked primitives, syntax failures, or timeouts only with
result-text substring matching.

Add a typed execution result with:

- normalized source;
- status;
- stdout;
- stderr;
- validation error;
- blocked primitive;
- timeout flag;
- duration;
- raw return for diagnostic trace.

Suggested statuses are `success`, `error`, `blocked`, `timeout`,
`malformed_source`, `no_binary`, `process_closed`, and `unknown`.

The shared terminal execution path uses the existing source validation,
dangerous-word check, timeout handling, persistent process, and retry
classifier. Source-only and `run_logo` execution must feed the same tracker.

## Trajectory Quality

Classify records as:

- **clean first-shot**: no intermediate error and final execution succeeds;
- **self-correction**: at least one intermediate error and a successful final
  run;
- **failed**: no successful final run;
- **timeout**: final run or an intermediate run timed out;
- **blocked**: the source requested a denied primitive;
- **no-run**: the model provided no source/tool execution.

A useful run also requires prompt-specific verification. When supplied,
`expected_stdout` is compared with normalized stdout. Prompt suites should
add procedure-level or exact-result oracles for prompts where printed output
is insufficient.

Failures remain in raw capture for later rejected-pair work. They are not
automatically admitted to SFT.

## Per-Prompt Isolation

Every standalone task gets a fresh:

- chat message history;
- retry tracker;
- terminal Logo process, for persistent mode;
- transcript counters;
- generation state.

Procedures, variables, graphics state, and workspace state must not leak
between prompts. State can persist across retries within one prompt.

For a batch, close the persistent terminal process before starting the next
prompt. The next prompt restarts it normally.

## Prompt Splits and Deduplication

Split at prompt-ID level, never at individual retry-turn level.

The suite should contain separate seed, validation, and held-out groups:

- arithmetic;
- list and word operations;
- recursion;
- procedures and variables;
- dynamic scope and higher-order operations;
- syntax and arity traps;
- primitive help;
- error recovery;
- intentionally blocked primitives;
- direct tutoring and explanation prompts.

Before selection:

1. deduplicate exact prompt text;
2. hash normalized source and execution result pairs;
3. reject near-duplicate prompts from held-out and training sets;
4. freeze prompt-suite and schema versions.

## Privacy and Safety

Capture is opt-in and writes only to an explicitly named local file.

Do not collect secrets or nonlocal Ollama traffic by default. Do not enable
dangerous primitives for seed generation. State clearly whether generated
JSONL is considered private/local data.

`teacher.backend` identifies whether the source is Ollama or GitHub Copilot.
Do not send raw training records to another service during capture.

## Implementation Plan

### 1. CLI and Prompt Loading

- Add the four capture flags.
- Reject `--prompt` plus `--prompts-file`.
- Load plain text and JSONL prompt items.
- Validate item-level verbosity and required prompt fields.
- Record a stable prompt ID and inherited/overridden tag.

### 2. Execution and Tracking

- Add a typed execution result and a trajectory tracker.
- Add a shared terminal execution helper for source-only and `run_logo`.
- Add tool names to every tool-role message.
- Remove `_stats` from captured assistant messages.
- Record actual stdout, stderr, timeout, validation, and blocked state.

### 3. Batch Loop

- Reset message history, outcome tracking, and terminal state per prompt.
- Append one JSONL record after each standalone task.
- Preserve existing behavior for interactive and one-shot runs.
- Keep interactive capture disabled unless the explicit opt-in flag is used.

### 4. Tests

Add focused unit and integration coverage:

- plain-text and JSONL prompt loading;
- item-level tag and verbosity overrides;
- mutually exclusive CLI modes;
- JSONL schema and Unicode output;
- `_stats` removal;
- tool-role names;
- structured blocked and timeout outcomes;
- source-only and explicit tool execution;
- syntax-error and help recovery;
- malformed and unknown tool calls;
- consecutive-prompt state isolation;
- interrupted append behavior;
- no-binary and Ollama failure cases.

Use the existing `scripts/testlogoagent.py` suite and local terminal UCBLogo.
No model endpoint should be required for unit tests.

### 5. Benchmark Preparation

After capture is stable:

- compare each small local Ollama model against its pre/post-training baseline;
- measure pass@1 and pass@k on the frozen held-out suite;
- measure syntax validity, execution success, expected-result correctness,
  primitive/dialect correctness, help-call correctness, retries, latency, and
  memory use;
- compare against MAI Code 2 as a teacher/ceiling only as a separate
  benchmark, not as the small-model local baseline.

Training and hyperparameter selection are out of scope for this phase.

## Acceptance Gate

Phase 0 is complete only when:

1. A batch run emits valid JSONL for every completed prompt.
2. Consecutive prompts cannot share procedures or variables.
3. Source-only and `run_logo` outcomes use the same structured fields.
4. `_stats` is absent from captured chat messages.
5. Tool-role records include names.
6. Blocked primitives and timeouts come from execution status.
7. Prompt-level splits and deduplication rules are frozen.
8. A representative held-out suite has an executable oracle.
9. Existing `testlogoagent.py` behavior passes plus focused capture tests.
10. Strict type checking passes for every changed Python file.
