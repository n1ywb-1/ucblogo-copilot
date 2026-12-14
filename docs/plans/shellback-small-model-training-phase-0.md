# Shellback Small-Model Training: Phase 0

## Purpose

Build the data-capture foundation for a small local UCBLogo model with separate
teacher, student, and interactive-agent roles sharing one Python support
library. The interactive `scripts/logo-agent.py` remains unchanged while
`scripts/logo-teacher.py` and `scripts/logo-student.py` use
`scripts/logo_roles.py` for reviewed manifests, direct Ollama generation,
structured execution, trajectory capture, and executable oracles.

This phase does **not** implement the wx agent, alter interpreter internals,
train a model, or authorize a push or release. The wx agent remains deferred.

The primary teacher is the locally installed
`hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL`. The 9B local variants may be
used for calibrated bulk generation if the 35B-A3B teacher remains too slow.
The 4B local model is the initial student and pre/post-training baseline.
Its operational Phase 0 host is now local Ollama at
`127.0.0.1:11434`. The backup laptop may no longer be used for student runs
because it freezes during sustained calibration.

The teacher role requires a versioned `full` system-prompt artifact and always
runs with Ollama thinking disabled. The student role requires `none` or
`minimal` and cannot load the teacher prompt. This separation keeps prompt
tuning for the 35B teacher from becoming a hidden dependency in student
evaluation.

GitHub Copilot and MAI models may assist a human in authoring a small,
high-value core curriculum that is reviewed, verified, and committed as
project-authored material. This includes a RTFM mode in which Copilot reads
referenced help, manuals, implementation, and tests, then authors prompts,
solutions, and executable checks from that evidence. It also includes direct
human/Copilot curriculum authoring. They must not be used as bulk teachers,
and chat transcripts must not be exported mechanically into the SFT corpus.
The committed source examples, tests, citations, and rationales—not Copilot
conversation history—are the proposed training-data artifacts.

## Goals

1. Capture verified UCBLogo trajectories in JSONL.
2. Support direct/source-oriented examples and tool-enabled trajectories.
3. Isolate independent batch prompts from persistent Logo state.
4. Preserve exact chat and tool shapes needed for later conversion.
5. Record execution metadata without relying only on result-text heuristics.
6. Provide a held-out prompt suite with executable correctness oracles.
7. Keep interactive chat unchanged unless capture is explicitly enabled.
8. Measure behavior with no, minimal, and full system prompts so post-training
   success does not depend on the existing dialect cheat sheet.
9. Record enough model, prompt, and source provenance to reproduce and audit
   every accepted training example.

## Teacher-Model Risk Retirement

Retire the teacher-model risk before bulk capture with a reproducible,
oracle-checked role smoke run. A short run on 2026-12-14 met this gate:

- `scripts/bootstrap_ollama.py --role teacher` owns installation of the
  35B-A3B teacher, and `--role all` includes the same artifact.
- `config/teacher-smoke.json` selects the self-hosted 35B model, the checked-in
  teacher prompt, `/api/generate`, thinking off, and a native UCBLogo oracle.
- `scripts/logo-teacher.py --run-config config/teacher-smoke.json` generated
  valid source, executed it in UCBLogo, and matched expected stdout `4`.
- The run records `prompt_profile: full`,
  `prompt_profile_version: logo-role-v1`, the exact prompt SHA-256, the
  manifest SHA-256, the Ollama model/show payload, sampling values, raw
  messages, and the structured execution result.
- The verified cold run completed in about 44 seconds. This retires
  availability and basic correctness as Phase 0 blockers; throughput remains
  a measured capacity metric rather than an unqualified assumption.
  After warm model loading, the final role run completed in about 11 seconds.
- The frozen 40-prompt suite, SHA-256
  `339358cc4f1d154d5ad81f680bd9bcddb986c79144305d7a529b7f87dc646cdb`,
  passed 40/40 with the 35B teacher: 16/16 seed, 12/12 validation, and
  12/12 held-out. Every prompt had a successful structured execution and
  matched stdout oracle.
- The local 4B student baseline passed 6/40: 2/16 seed, 2/12 validation,
  and 2/12 held-out. It had 18 oracle mismatches, 16 malformed-source
  responses, and one execution timeout. This is the pre-training no-prompt
  baseline and confirms that the student run does not inherit the teacher
  system prompt.
- The local 4B minimal-prompt baseline passed 8/40: 2/16 seed, 1/12
  validation, and 5/12 held-out. It had 28 oracle mismatches and 4
  malformed-source responses. Relative to `none`, minimal improved total
  matches from 6 to 8 and held-out matches from 2 to 5, but it also converted
  12 not-evaluated responses into 10 mismatches and 2 matches.
- The teacher, `none`, and `minimal` counts are frozen in
  `config/phase0-baseline-comparison.json`. It identifies the exact suite SHA
  and local run directories for audit and replay.

The 35B run also established the operational rule: never enable model thinking
for bulk teacher or smoke runs. Thinking is not a quality requirement and its
latency would make the capture loop substantially less predictable.

## Cloud Post-Training Gate

Hugging Face Jobs and Unsloth cloud training are chargeable operations, not
ordinary validation commands. Before any paid submit or scheduled activation:

1. freeze the script, launch manifest, dataset, base model, and output repo;
2. prove the exact package with an HF Jobs dry run;
3. obtain independent Development QA PASS for the exact script, manifest,
   dataset, hardware, timeout, failure evidence, and account/repo namespace;
4. obtain explicit human approval naming the exact Job and maximum chargeable
   duration;
5. submit once, monitor logs and terminal status, verify the output artifact,
   and record the cost and runtime evidence.

No prior Job success, account subscription, or dry run replaces the QA PASS.
After an actual failure, diagnose it, change the smallest package block, rerun
dry-run and QA, obtain fresh approval, and only then retry. A `FAIL` or
`BLOCKED` QA result stops affected paid work.

## Training Target Formats

Capture both formats:

- **Tool-enabled trajectories:** teach `get_logo_help`, `run_logo`, tool result
  interpretation, bounded retries, and UCBLogo error recovery.
- **Direct/source-oriented examples:** teach clean source-only, terse, and
  conceptual UCBLogo answers while avoiding unnecessary tool calls.

The raw JSONL format is the source of truth. Conversion to Unsloth, chat
templates, SFT, or DPO happens only after capture and filtering.

Model `"thinking"` content is excluded from SFT messages by default.

The primary training distribution uses the `none` prompt profile. A bounded
`minimal` profile may state only the output envelope and API limitations needed
to make a stateless request parseable. The existing long `full` prompt is
teacher-only and must be tagged separately. Do not admit a full-prompt
trajectory to SFT without also testing its task under the no-prompt profile.

The success criterion for post-training is no-prompt UCBLogo behavior, not
prompt-conditioned imitation. Inference prompt length, prompt tokens, wall
latency, and memory use are first-class evaluation metrics.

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
- `--prompt-profile <none|minimal|full>`: record and select the exact system
  prompt policy. `none` is the default for dataset-generation jobs.
- `--generate-stop <text>`: repeatable stop text for `/api/generate`.
- `--agent-version <version>`: record the agent revision or release identity
  in trajectory metadata.
- `--run-config <path>`: load one reviewed JSON manifest and preserve that
  exact manifest and its SHA-256 with the run artifacts.

For Phase 0 role execution:

- `scripts/logo-teacher.py --run-config <path>` requires the teacher role,
  `prompt_profile: full`, an external system-prompt file, and
  `teacher.backend: ollama`.
- `scripts/logo-student.py --run-config <path>` requires the student role and
  either `prompt_profile: none` or `prompt_profile: minimal`; it rejects the
  teacher prompt file.
- The interactive `scripts/logo-agent.py` remains available for direct human
  use but is not the bulk-capture entry point.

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
  "prompt_profile": "none",
  "prompt_sha256": null,
  "teacher": {
    "model": "hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL",
    "backend": "ollama"
  },
  "provenance": {
    "prompt_suite": "factorial-v1.jsonl",
    "source_ids": ["project-authored"],
    "permissions": ["Brian Harvey email authorization"],
    "accepted_for": ["sft"]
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
- `messages` contains the applicable `system`, `user`, `assistant`, and `tool`
  records. No-prompt records contain no `system` record.
- `prompt_profile`, exact system-message bytes or a hash, and a prompt profile
  version are recorded for every request. A no-prompt run records no system
  message and a null prompt hash.
- `teacher` identifies a local, immutable Ollama/Hugging Face artifact. Record
  repository commit, model and projector SHA-256 values, quantization tag, and
  Ollama identifier.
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

Keep the following labels distinct:

- `clean-first-shot`: no prompt crutch, one model turn, verified result;
- `no-prompt-repaired`: no prompt crutch, verified after bounded retries;
- `minimal-prompt`: protocol-only system prompt;
- `full-prompt-teacher`: the long current agent prompt was present;
- `failed`: no verified final result;
- `rejected-pair`: a failed response paired with a verified correction.

For SFT, prioritize clean no-prompt and no-prompt-repaired examples. Full-prompt
teacher output is bootstrap evidence, not the target distribution.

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

The frozen Phase 0 calibration suite is
`config/phase0-calibration-prompts.jsonl`, identified as
`phase0-calibration-v1` and pinned by the SHA-256 in
`config/phase0-calibration-manifest.json`. It contains 40 unique prompt IDs:
16 seed, 12 validation, and 12 held-out. Every item has `expected_stdout`,
`expected_source_kind`, `difficulty`, `split`, and `suite_id`, so all records
have an executable result oracle and can be split at prompt-ID level.

Run it with the role manifests:

- teacher: `python3 scripts/logo-teacher.py --run-config
  config/teacher-calibration.json`
- student, no-prompt baseline: `python3 scripts/logo-student.py --run-config
  config/student-calibration-none.json`
- student, minimal-prompt diagnostic: `python3 scripts/logo-student.py
  --run-config config/student-calibration-minimal.json`

Materialize a seed corpus only after a successful 35B teacher run:

- `python3 scripts/build_seed_corpus.py --trajectory-file
  ~/ucblogo-pipeline/logo-role-runs/<teacher-run>/trajectories.jsonl`
- The builder accepts only `seed` and `validation` records;
- `held-out` records are excluded unconditionally;
- mismatched or unsuccessful trajectories are excluded;
- source records contain only `user` and `assistant` messages, never the teacher
  system message;
- the corpus manifest records suite SHA-256, source trajectory, split counts,
  corpus SHA-256, target `none` profile, and teacher provenance.

The first materialized seed corpus is
`data/phase0-teacher-seed-v1.jsonl`, frozen with manifest
`data/phase0-teacher-seed-v1-manifest.json`. It contains 28 verified records:
16 seed and 12 validation. No held-out prompt is admitted. Its corpus SHA-256
is `a402de79a3f023fa67e95e307c13bb8375d04ed3c07c4d5e0dbef3994550dfe3`;
it uses no system message and is therefore labeled for the `none` profile.

The 2026-12-14 local host check found no NVIDIA GPU and no installed SFT
toolchain (`unsloth`, `axolotl`, `trl`, `transformers`, `datasets`, `peft`,
or `accelerate`). SFT shall therefore remain deferred until a GPU-backed
training node or the approved fallback plan is available. Do not treat CPU
training or an unprovisioned environment as Phase 0 acceptance evidence.

Before selection:

1. deduplicate exact prompt text;
2. hash normalized source and execution result pairs;
3. reject near-duplicate prompts from held-out and training sets;
4. freeze prompt-suite and schema versions;
5. split the corpus by task family and source lineage;
6. ensure held-out tasks never enter the teacher or replay context.

Evaluate every checkpoint under `none`, `minimal`, and `full` prompt profiles.
The plan's primary metric is `none` pass@1; `full` is a diagnostic ceiling that
must not conceal no-prompt regressions.

## Privacy and Safety

Capture is opt-in and writes only to an explicitly named local file.

Do not collect secrets or send Ollama traffic to a public host. Training roles
may use only loopback or private-network Ollama endpoints explicitly recorded
in their manifests. The configured student endpoint is local Ollama at `127.0.0.1:11434`; private
LAN endpoints remain supported by the shared runner but are opt-in in manifests.
The teacher also remains loopback. Do not enable dangerous primitives for seed
generation. State clearly whether generated JSONL is considered private/local data.

`teacher.backend` must identify a self-hosted local Ollama teacher for bulk
generation. A small manually reviewed corpus may be assisted by GitHub Copilot
and committed to the repository as project-authored curriculum. Record
`copilot-assisted: true`, the human reviewer, and the source commit; do not
claim that a hosted model or its conversation transcript is the dataset
license. Do not send raw training records to another service during capture.

Brian Harvey has explicitly authorized training on CSLS and his other works,
including through written email permission, and the project records that
authorization. Record the permission and provenance per applicable item;
continue to classify unrelated third-party material individually. Authorization
to train does not imply that external material should be copied verbatim into a
public dataset or distributed without its provenance.

The exact base model, `Qwen/Qwen3.5-4B`, and the current Unsloth GGUF are
Apache-2.0. Published derivatives must carry the Apache-2.0 text, mark
modifications, retain applicable notices, and avoid trademark endorsement.
Keep the license URL, model repository commit, layer SHA-256 values, and
retrieval date in every dataset/model release manifest.

## Implementation Plan

### 1. CLI and Prompt Loading

- Add the four capture flags.
- Reject `--prompt` plus `--prompts-file`.
- Load plain text and JSONL prompt items.
- Validate item-level verbosity and required prompt fields.
- Record a stable prompt ID and inherited/overridden tag.
- Add `--prompt-profile none|minimal|full` with `none` as the dataset default.
- Preserve each raw assistant response before source extraction or normalization.

### 2. Execution and Tracking

- Add a typed execution result and a trajectory tracker.
- Add a shared terminal execution helper for source-only and `run_logo`.
- Add tool names to every tool-role message.
- Remove `_stats` from captured assistant messages.
- Record actual stdout, stderr, timeout, validation, and blocked state.
- Normalize terminal banners and procedure-definition notices only for oracle
  comparison, never by rewriting raw source or raw output.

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

After capture is stable, the next post-training phase shall:

- compare each small local Ollama model against its pre/post-training baseline;
- measure pass@1 and pass@k on the frozen held-out suite;
- report pass@1 separately for `none`, `minimal`, and `full` prompt profiles;
- measure prompt bytes, prompt tokens, generation latency, and peak memory;
- measure syntax validity, execution success, expected-result correctness,
  primitive/dialect correctness, help-call correctness, retries, latency, and
  memory use;
- compare the 35B-A3B local teacher as a separate ceiling, not as the student
  baseline; no mechanical hosted Copilot/MAI output export enters the dataset.
- keep RTFM-assisted core examples in a named, reviewed slice with source
  citations and a count fixed in the dataset manifest.

### 6. Phase 1 Full-Corpus SFT Preparation

The completed smoke run proved the paid launcher and the local export path. It
did not prove useful quality: 16 seed rows, one epoch, and the resulting local
benchmark produced only a negligible total gain and no primary held-out gain.
The next paid training experiment shall therefore be a bounded Phase 1 corpus
run, not a repetition or relabeling of the smoke package.

The row target is not fixed at 100. Select the largest accepted corpus that is
verified, provenance-clean, balanced, and likely to fit the approved one-hour
Job envelope. The measured smoke run completed four optimizer steps in about
98 seconds. A 100-row, two-epoch run is therefore a useful planning estimate,
but the final row count shall come from the admitted data and reviewed step
estimate rather than from an arbitrary milestone.

Before the Phase 1 paid-approval checkpoint:

1. expand the prompt inventory across the existing task families while keeping
   the 12 frozen held-out prompts and near-duplicates out of training;
2. generate candidates with the calibrated local 35B teacher, thinking off and
   `none` as the target profile;
3. preserve raw prompts, responses, retry attempts, sampling values, model
   identity, and source or curriculum provenance;
4. execute every candidate in the pinned UCBLogo runtime and admit only
   executable, oracle-verified results; retain failed and repair data only in
   their explicitly labeled slices;
5. deduplicate exact and near-semantic examples, balance families and
   difficulty, and verify any replay data's license and provenance;
6. freeze the accepted corpus, row counts, split counts, manifest, and hashes;
7. upload and verify public dataset parity and held-out absence;
8. create a separate Phase 1 script, launch manifest, Job name, and output
   repository; do not modify or overwrite the smoke identities;
9. train the full accepted corpus at the reviewed epoch count, nominally two
   epochs, with all hyperparameters and the exact `--num-epochs`, row count,
   effective batch size, and estimated steps recorded;
10. run focused tests, strict typing, manifest/hash validation, target
    dependency resolution, and an exact no-submit HF Jobs dry-run;
11. freeze and stage the package, prove public byte parity, verify no active
    Job, and run independent Development QA; and
12. present the exact corpus count, hashes, dataset/public revisions, model,
    hardware, timeout, estimated duration, and maximum charge for fresh human
    approval.

No Phase 1 paid Job shall be submitted before every item above is complete.
The earlier smoke QA and approval records authorize only the smoke Job and
shall not be reused.

The first Phase 1 checkpoint is successful only if the no-prompt candidate
improves held-out pass@1 over the 6/40 stock 4B baseline without material
regression in the reviewed task families. A total-only gain is not promotion
evidence when held-out performance is flat or lower.

### 7. Local GGUF Export And Publication

Future GPU-backed post-training jobs shall keep a narrow responsibility:
train the model and publish the exact reproducible LoRA artifact. Do not add
merge, conversion, quantization, or GGUF publication to the paid training
script. Those extra steps increase failure risk in a touchy paid launcher and
do not require accelerator compute.

The cloud Job shall:

1. publish the raw LoRA adapter, configuration, tokenizer/processor files, and
   exact base-model revision;
2. publish the training command, dependency lock or metadata, dataset
   identities, terminal status, and Job evidence; and
3. finish at the reproducible adapter boundary.

After the cloud Job completes, a separate uncharged local export phase shall:

1. download the adapter by pinned revision and verify its exact model-tensor
   SHA-256;
2. obtain the exact base GGUF and preserve its filename, revision or layer
   identity, and SHA-256;
3. convert the LoRA to the pinned llama.cpp GGUF adapter format;
4. merge the GGUF adapter into the exact base GGUF with a pinned
   `llama-export-lora` build;
5. quantize if the target output differs from the base model's deployment
   quantization;
6. verify final GGUF architecture, context metadata, chat template, tokenizer,
   projector requirements, and parameter shape;
7. perform a no-training inference smoke test, including an executable UCBLogo
   prompt, before publication is marked complete;
8. compute and publish SHA-256 values for the raw adapter, intermediate adapter
   GGUF, final merged GGUF, and conversion metadata; and
9. publish a model card and release manifest identifying the training dataset
   SHA-256, base-model revision, LoRA configuration, quantization, conversion
   tool revisions, commands, licenses, known limitations, and benchmark entry
   point.

The local export plan shall budget disk space and peak memory for adapter
conversion, merge, quantization, validation, and publication. A 4B merged model
is much larger than the raw adapter, but it is handled after the paid Job so
export time does not consume training credits or expand the submission
launcher.

Build and conversion concurrency shall be explicit in the recorded command.
The current local host is observed to be memory-bandwidth bound, so local
preparation shall default to one compiler or conversion worker. Parallel local
work shall require paired evidence that it improves wall time without creating
memory pressure.

Ollama delivery shall consume the final merged GGUF directly. It shall not
depend on an `ADAPTER` Modelfile directive because Ollama support for loading
PEFT adapters is not a stable deployment contract. The raw LoRA remains the
reproducible fine-tuning artifact; the merged quantized GGUF is the local
benchmark and distribution artifact.

The paid training-run success gate shall require:

- exact training package and public staging parity;
- successful training and terminal Job status;
- raw adapter present in its recorded revision;
- independently verified artifact hashes;
- no unresolved training, publication, or model-identity defect; and
- a retained local-export input manifest.

The separate local export-and-benchmark success gate shall require:

- exact base and adapter identities;
- successful adapter conversion and merge;
- final GGUF present in its recorded release;
- final-GGUF load and inference smoke-test evidence;
- no unresolved export, quantization, publication, or model-identity defect;
- a fresh benchmark comparison against the pinned pretraining baseline; and
- human review of the artifact identities before the derivative is promoted.

Skill and operational automation updates for this GGUF export path are
deferred until the next phase is executed and the exact cloud conversion tool
chain has been proven. This plan change authorizes neither a new paid Job nor
a change to existing training or benchmark skills.

### 8. Curriculum Expansion After The General Model

After the general post-training and benchmark gates are stable, admit future
corpora as separate, attributable phases rather than one undifferentiated
training set. Each phase shall begin from a recorded prior checkpoint so that
its benefit and regressions can be measured independently.

The planned expansion order is:

1. foundational, project-authored UCBLogo curriculum and verified local-teacher
   trajectories;
2. broad verified instructional and executable UCBLogo tasks that use the
   existing provenance and held-out protocol;
3. a CSLS phase authorized by Brian Harvey's explicit written permission and
   conducted in collaboration with him;
4. later licensed Logo collections, admitted one major source family at a
   time; and
5. repeated post-training and local-export cycles for other reviewed base
   models or deployment sizes.

For every corpus or model expansion phase:

- verify that the applicable license and permission allow the intended
  training and release;
- preserve source repository or publication identity, commit or edition,
  attribution, license text, and retrieval manifest;
- exclude material with unknown, ambiguous, or incompatible terms;
- classify dialect, portability, historical significance, executable status,
  and relationship to modern UCBLogo;
- deduplicate exact and near-equivalent examples across all admitted phases;
- split held-out examples at whole program, source-family, or concept-family
  level so related material cannot leak into training;
- generate bulk candidate examples with the reviewed local Ollama teacher,
  never by mechanically exporting Copilot conversation content;
- record exact teacher model, prompt, sampling settings, source citation, and
  candidate hashes;
- execute candidates against the pinned UCBLogo runtime when possible and
  require the same structured oracle evidence as earlier phases;
- use human review for accepted curriculum, disputed provenance, and
  collaboration-sensitive material; and
- publish corpus counts, hashes, excluded-row counts, exclusions, and model
  comparison evidence.

CSLS shall receive a dedicated pilot before broad admission. The pilot shall
stratify by program family, preserve Brian Harvey's authorship and
collaboration status, separate code from explanatory prose, and generate
novel questions, debugging tasks, completions, refactorings, explanations, and
execution checks rather than relying on raw-source imitation. Full CSLS
training shall proceed only if the pilot improves novel behavior without
washing out the general UCBLogo checkpoint or creating held-out regressions.

The later licensed-code discovery phases shall not assume that a public
repository or permissive-looking file is training-compatible. Unverified
licensing, source ownership, generated-code provenance, or historical dialect
identity is a blocker for that source until the responsible human resolves it.

For each future base model, repeat the same paid-training boundary, local GGUF
export pipeline, artifact hashes, benchmark profiles, and promotion gate. Do
not compare heterogeneous model sizes or quantizations without recording their
capacity, latency, memory, and quantization differences. A stronger model is
not automatically the new baseline; the previous model remains comparable
evidence until a human approves promotion.

The final-stage goal is a small, honest, reproducible UCBLogo collaborator
measured on frozen and novel tasks. Do not claim human-equivalent rank or
worldwide superiority without an independent evaluation design that establishes
such a claim and a direct human-approved decision to publish it.

### Role Architecture

`scripts/logo_roles.py` owns the shared behavior that must remain identical
between teacher and student runs:

1. strict manifest and prompt-suite loading;
2. relative-path resolution and exact manifest preservation;
3. local Ollama request construction with thinking disabled;
4. prompt-profile and exact-prompt hashing;
5. source validation and the existing native Logo execution path;
6. stdout-oracle evaluation;
7. trajectory, model-identity, and run-result artifacts.

The two role scripts are policy boundaries, not divergent generation
implementations. A new behavior belongs in the shared library unless it is a
role-specific invariant. The interactive agent remains a separate human
interface until it is deliberately migrated onto the same library.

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
   The checked-in `phase0-calibration-v1` suite contains 40 prompts with 16
   seed, 12 validation, and 12 held-out items; every item has expected stdout.
9. Existing `testlogoagent.py` behavior passes plus focused capture tests.
10. Strict type checking passes for every changed Python file.
11. `none`, `minimal`, and `full` prompt profiles emit distinct, auditable
    records.
12. Bulk teacher records are produced by the teacher runner from self-hosted
    models with pinned license and artifact identity.
13. Every accepted example has source/provenance and prompt-mode metadata.
14. Any Copilot-assisted core examples are a small, manually reviewed, committed
    curriculum rather than a mechanical conversation export or bulk teacher
    run.
15. RTFM-assisted records name every help/manual/source/test citation used to
    author them and pass the same execution oracle as local-teacher records.
16. The checked-in teacher smoke manifest can be rerun without command-line
    model, prompt, binary, or sampling overrides and emits a matching oracle.
17. The student runner rejects `full`; the teacher runner rejects `none` and
    `minimal`; and both record the selected profile, profile version, and
    exact system-prompt hash.

<!-- Co-authored by GitHub Copilot. Scope: post-training plan update. Active
model and reasoning-effort setting unavailable. Energy (kWh) and CO2
unavailable. Elapsed wall-clock time for this edit: about 4 minutes. -->
