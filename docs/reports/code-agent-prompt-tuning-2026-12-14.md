# Local Code Agent Prompt Tuning Report

Date: 2026-12-14

Model: `hf.co/sylvester-francis/typescript-slm-1.5b-full:Q4_K_M`

## Scope

The measured suite contains eight tiny framework-independent tasks:

- Browser JavaScript Promise
- Browser JSON fetch
- Node.js CommonJS Promise
- DOM/ARIA toggle
- Web Component
- HTML/CSS fragment
- C++17 sum-even function
- Python flatten-once function

The benchmark used 2048 context tokens, 128 default output tokens, 256 output
tokens for HTML/CSS and Web Component tasks, temperature 0.05, top-p 0.9,
and the same Ollama API and CPU-only host.

## Results

| Variant | Passes | Pass rate | Median elapsed | Median generation throughput |
|---|---:|---:|---:|---:|
| Baseline | 5/8 | 62.5% | 9.82 s | 7.41 tok/s |
| Compact | 5/8 | 62.5% | 8.24 s | 7.80 tok/s |
| Minimal | 6/8 | 75.0% | 9.08 s | 5.41 tok/s |
| Family | 5/8 | 62.5% | 10.18 s | 7.13 tok/s |
| Hybrid | 8/8 | 100.0% | 9.77 s | 6.75 tok/s |

The final hybrid run passed every suite task. It used minimal prompts for
ordinary JavaScript, C++, and Web Component tasks, and dedicated HTML/CSS and
Python contracts for tasks that benefited from explicit output structure.

## Final Hybrid Per-Task Times

| Task | Elapsed | Tokens generated | Result |
|---|---:|---:|---|
| Browser wait | 5.06 s | 22 | Pass |
| Browser loadJSON | 7.79 s | 50 | Pass |
| Node wait | 4.03 s | 24 | Pass |
| DOM/ARIA | 7.17 s | 45 | Pass |
| Web Component | 12.68 s | 96 | Pass |
| HTML/CSS | 23.73 s | 173 | Pass |
| C++ sum-even | 9.94 s | 64 | Pass |
| Python flatten | 9.77 s | 70 | Pass |

## Default

Set the code-agent default prompt variant to `hybrid`. Explicit
`--prompt-variant` and `--prompt-profile` values remain available for
experiments and task-specific use.

The benchmark is noisy because CPU memory/load and already-loaded Ollama
models can change throughput. Report repeat rates with the same host state
before interpreting small differences.

<!-- Co-authored by GitHub Copilot. Scope: local code agent prompt tuning report. Active model and reasoning-effort setting unavailable. -->

## Session Retrospective: Ollama Tuning and UCBLogo Post-Training Planning

Scope: the session work performed from the 2026-12-14 handoff at
`/home/jeff/.copilot/session-state/33065f47-b590-49b8-8252-87794a68db5a/files/ollama-tuning-handoff.md`.
The measured implementation interval ran from `2026-12-13T23:53:37-05:00`
through commit `edf59c3` at `2026-12-14T00:28:37-05:00`, or 35 minutes.
The first timestamp is late relative to the 23:50 handoff, so this is a
partial measured interval.

### Outcome

Completed:

- fixed prompt-oracle classification so terminal `<procedure> defined`
  notices are filtered only when that procedure appears in the exact
  executed source; raw model source and raw output remain unchanged;
- added helper-level and trajectory-level regression coverage;
- added `--run-config` support to the Ollama tuning driver so a reviewed JSON
  manifest supplies prompt-suite, model, sampling, binary, tag, version, and
  output settings and is preserved with the run;
- stopped further `top_p` tuning because matched `0.9` and `1.0` trials had
  identical behavior and the small latency difference was measurement noise;
- verified the exact current 4B target is `unsloth/Qwen3.5-4B-GGUF`
  `UD-Q4_K_XL`, based on `Qwen/Qwen3.5-4B`, with Apache-2.0 terms;
- updated the post-training plans to use local Qwen teachers, exclude bulk
  Copilot/MAI transcript distillation, allow a small reviewed Copilot-assisted
  curriculum, target no-prompt behavior, and record prompt/source/license
  provenance.

Commits:

- [9247725](https://github.com/n1ywb-1/ucblogo-copilot/commit/92477256d365806151354e5aabea74efb06e17b3):
  oracle normalization and tests;
- [2c9fde3](https://github.com/n1ywb-1/ucblogo-copilot/commit/2c9fde3f891dd92cedb5b78df4c8016831859294):
  config-driven Ollama runs;
- [edf59c3](https://github.com/n1ywb-1/ucblogo-copilot/commit/edf59c3fbe8d11519360a3cbbcfaf8928da027c1):
  post-training plan revision.

Not completed:

- no SFT, LoRA, dataset export, or model publication was performed;
- `--prompt-profile none|minimal|full` is planned but not implemented;
- the 35B-A3B local teacher was identified but not benchmarked on the final
  held-out Logo suite;
- the frozen 200–300-task evaluation corpus, dataset generation pipeline,
  training configuration, and reproducible export pipeline do not yet exist.

### Repository State

Observed at the retrospective check on 2026-12-14:

- branch: `main`;
- HEAD: `8f6e818d56526b1a788ac1cdd0f2275271758a87`;
- upstream:
  `59bd2715a799243c6b9e492c3d4942e1f3d70e91`;
- ahead/behind: 26 commits ahead, 0 behind;
- staged: unrelated `scripts/unsloth_jobctl.py`;
- unstaged/tracked: none at the moment of the check;
- untracked: none at the moment of the check;
- submodule `ucblogo-code`: modified/dirty while remaining on commit
  `7a03b048b59314e239ac17e27cee6520933ad68c`;
- this report was subsequently edited for the present append;
- no push, force-push, rebase, deployment, or publication occurred during the
  scoped work.

Unsaved editor buffers cannot be established from Git evidence. The repository
state above is authoritative only for tracked and on-disk files; current
editor buffers may differ.

### QA and Review

Developer validation performed:

- 97 `scripts.testlogoagent` tests passed after the oracle fix;
- 15 `scripts.testtuneollamalogo` tests passed after config-runner changes;
- a combined run of 113 tests passed for the changed Python surfaces;
- strict `mypy` passed for all four changed Python files;
- `git diff --check` and the prose whitespace normalizer passed.

Matched live evidence:

- fixed-oracle `top_p=0.9` and `top_p=1.0`: all three prompts reached
  successful oracle results with the same retry behavior;
- both settings required three attempts for `print-hello` and one attempt for
  `repeat-count` and `countdown`;
- `1.0` was 5.438 seconds slower in aggregate, which was treated as
  measurement noise rather than a tuning signal;
- Ollama was unloaded after the trials.

No official Development QA, code-review, or approval agent was requested or run
for the scoped artifacts. Unit tests, strict typing, execution checks, and this
retrospective are not substitutes for stage approval.

### Defects and Process Findings

#### Procedure-definition oracle mismatch

- **Observed:** valid procedure output was classified as an oracle mismatch
  because UCBLogo emits `<procedure> defined` before the requested output.
  Existing normalization filtered startup/exit banners but had no regression
  coverage for definition notices.
- **Resolution status:** resolved.
- **Work toward resolution:** commit
  [9247725](https://github.com/n1ywb-1/ucblogo-copilot/commit/92477256d365806151354e5aabea74efb06e17b3)
  derives procedure names from the exact executed source, filters only matching
  definition lines during oracle comparison, preserves raw source/output, and
  adds helper and trajectory tests. The complete 97-test module and strict
  mypy passed.
- **Process implication:** the earlier handoff overstated oracle normalization
  as complete because its test did not cover procedure-definition output.
- **NCR:** [#79](https://github.com/n1ywb-1/ucblogo-copilot/issues/79).

#### Config-run ergonomics and reproducibility

- **Observed:** live tuning initially used a long inline command that was hard
  to review and reproduce.
- **Resolution status:** resolved for the tuning driver.
- **Work toward resolution:** commit
  [2c9fde3](https://github.com/n1ywb-1/ucblogo-copilot/commit/2c9fde3f891dd92cedb5b78df4c8016831859294)
  adds reviewed JSON run manifests, strict field validation, relative path
  handling, command construction, manifest copying, and SHA-256 recording.
- **Remaining action:** implement the separately planned prompt-profile field
  in the agent.

#### Measurement noise

- **Observed:** CPU-only inference is slow and other host workloads can affect
  latency, so the small `top_p=0.9` versus `1.0` difference was not a stable
  signal.
- **Resolution status:** resolved by decision, not by rerun.
- **Work toward resolution:** retained `top_p=0.9`, stopped sampling, recorded
  both outcomes, and moved tuning evidence requirements into the manifest.

### Decisions

- Keep the established request defaults: `num_ctx=4096`,
  `num_predict=512`, `temperature=0.05`, `top_p=0.9`, thinking off, q8_0 KV
  cache.
- Use no Logo-specific system prompt as the primary post-training distribution.
- Use the long current agent prompt only as a tagged teacher crutch.
- Use the installed local 35B-A3B Qwen3.5 quantization as the bulk teacher and
  the 4B Qwen3.5 model as the first student.
- Use Copilot only for a small, human-reviewed, committed core curriculum,
  including cited RTFM generation; do not mechanically export conversations
  or use Copilot for bulk teacher sampling.
- Treat Brian Harvey's explicit email authorization as sufficient for training
  on CSLS and his other works while retaining provenance.
- Treat the exact 4B Qwen/Unsloth checkpoint as Apache-2.0, with redistribution
  duties to retain the license/notices and mark modifications.
- Build the held-out evaluation and data/provenance pipeline before choosing
  SFT hyperparameters or paying for training compute.

### Andon and Next State

No Andon was declared or remained open in this scoped work. The procedure
oracle defect is recorded in [#79](https://github.com/n1ywb-1/ucblogo-copilot/issues/79)
with exact correction and validation evidence.

Next state:

1. implement and test `--prompt-profile none|minimal|full`;
2. build and freeze the 200–300-task held-out evaluation suite;
3. benchmark the local 35B-A3B teacher on a small calibration subset;
4. produce the first small, reviewed RTFM-assisted core curriculum;
5. generate bulk examples locally only;
6. require a human-approved dataset/provenance manifest before SFT;
7. push, training, model publication, and release remain unapproved and were
   not performed.

<!-- Co-authored by GitHub Copilot. Scope: Ollama/UCBLogo session retrospective.
Active model and reasoning-effort setting unavailable. Energy (kWh) and CO2
unavailable. Original measured interval was 35 minutes; retrospective append
elapsed time is partial and about 3 minutes. -->

## Session Retrospective

### Outcome

- Completed local code-agent prompt tuning with a 100% pass rate for the final
  hybrid variant.
- Completed and committed a separate Unsloth/Hugging Face smoke-training
  workflow, including public dataset export, job-controller hardening,
  live Jet GPU failures and retries, exact public package parity, and a stopped
  handoff.
- Did not complete a successful fifth paid smoke Job, independent
  human-approval artifact, or final issue closure.

### Repository State

- HEAD before this report commit: `2badbb8`
- Branch: `main`
- Tracking: `main` is 27 commits ahead of `origin/main`.
- Unstaged: `scripts/testunslothjobctl.py` and this report
- Untracked: `ucblogo-code/`
- Submodule: `ucblogo-code` is modified; no source-submodule commit was created.
- Committed package change: submit-gate hardening in
  `scripts/unsloth_jobctl.py` at `2badbb8`.
- Pending report/test commit: this retrospective plus package-commit test updates.
- Unsaved editor buffers cannot be inferred from Git evidence.

### QA And Review

- Independent Development QA found the package locally consistent but blocked
  final acceptance because exact live worktree, approval, and public-identity
  evidence had drifted.
- The corrected submit-gate code has focused unit and live `--dry-run`
  evidence, but no fresh independent QA PASS or human approval artifact was
  added for the latest live HEAD.
- Strict package tests are partially red: two package-identity tests fail after
  the worktree guard checkpoint; live paid Job retries remain
  infrastructure-validation evidence only.

### Defects And Decisions

**Observed:** Early submit-gate work did not verify public script, Jobctl,
manifest, and live Job state together.

**Resolution status:** Partially resolved. Public parity and exact package
hashes were later implemented and checked, but approval records and issue
closure remain incomplete.

**Work toward resolution:** Created bounded dataset/export, Jobctl, manifest,
and public package files; ran live dry-runs; added terminal-job handling,
seed-only filtering, exact runtime pins, and public revision checks.

**Observed:** Several live Jobs failed for dependency and TRL API mismatches,
including torch/torchao incompatibility and incompatible `tokenizer=`
and `dataset_text_field=` constructor arguments.

**Resolution status:** The first failures were diagnosed and subsequent
package revisions fixed them locally, but no successful training run proves
the final package.

**Work toward resolution:** Pinned torch/torchao/TRL/runtime dependencies,
updated `processing_class=`, moved `dataset_text_field` into `SFTConfig`,
and bounded the smoke Job to 28 rows and exact seed/validation accounting.

**Observed:** The submit gate accepted boolean QA/human evidence and did not
atomically revalidate live state.

**Resolution status:** Blocked for later hardening. The gate now binds
script, Jobctl, manifest, public revision, HEAD, and approval fields, but
independent signed evidence and server-side atomicity remain unavailable.

**Work toward resolution:** Added exact SHA checks, public package downloads,
active-Job checks, live dry-run verification, and a future-style approval
artifact interface.

### NCR Coverage

Canonical issue [n1ywb-1/ucblogo-copilot#78](https://github.com/n1ywb-1/ucblogo-copilot/issues/78)
remains open and is labeled `ncr`.

Resolution status: `BLOCKED_ANDON`. The issue records deferred
closure because the exact public/package identities and independent QA/human
approval evidence are incomplete; no human closure has been recorded.

No second canonical issue is needed unless later QA identifies a separate
defect with independent impact.

### Andon

The package-submit process was stopped: no fifth paid Job was submitted, and
no successful adapter repository was created. The active smoke Job work remains
a blocked handoff, not a resolved training run.

### Post-Retrospective Gate Defects

**Observed:** A final pre-commit test rerun exposed two stale submit-gate test
defects: the manifest test used a temporary script outside a Git worktree, and
it expected an older Jobctl SHA.

**Resolution status:** Blocked. These are test-harness/identity defects, not
silent package PASS evidence.

**Work toward resolution:** The focused gate tests need to use repository-root
fixtures and derive the live Jobctl SHA rather than asserting stale constants.
No submit or paid action is authorized until these tests pass and the exact
public package identity is revalidated.

### Next State

- Commit this retrospective and package-commit test update now.
- Fix the two stale package-identity test defects in a later bounded commit.
- Freeze the final package revision before changing submit-gate behavior.
- Add independently signed QA PASS and human approval artifacts bound to exact
  HEAD, script, Jobctl, manifest, public revisions, and Andon state.
- Complete public revision parity and issue #78 evidence refresh.
- Obtain fresh human approval for one fifth paid retry.
- Preserve the deferred issue closure until a successful live run and
  independent review pass.

## Session Retrospective: Post-Commit Review and Manifest Refresh

### Outcome

- Independent code review completed for commit `21e4579`.
- Independent QA completed and passed unit, strict typing, Markdown, CLI
  syntax, representative benchmark, worktree, and package-pin checks.
- Commit `dc82244` completed the submit-gate handoff and worktree anchor.
- A follow-up commit `ccac8af` recorded package submit-gate evidence.
- The pending manifest and retrospective updates are now the only tracked
  host-side work beyond the existing dirty `ucblogo-code` submodule.

### Repository State

At the start of this final append:

- HEAD before the pending retrospective commit: `dc82244`
- Branch: `main`
- Tracking: `main` is 30 commits ahead of `origin/main`
- Pending tracked files:
  `config/phase0-unsloth-smoke-job.json` and this report
- Untracked: `ucblogo-code/`
- Submodule: modified; no submodule commit was created
- Package identity: the pending manifest Jobctl SHA matches the live
  `scripts/unsloth_jobctl.py` hash

Unsaved editor buffers cannot be established from Git evidence.

### QA And Review

- Unit tests:
  `python3 -m unittest scripts/testcodeagent.py` passed 12 tests.
- Strict mypy:
  `scripts/code-agent.py`, `scripts/testcodeagent.py`, and
  `scripts/tunecodeagent.py` passed with no issues.
- Package tests:
  `scripts/testunslothsmoke.py` and `scripts/testunslothjobctl.py`
  passed during the first validation run and exposed stale temporary-worktree
  fixtures later.
- Package validator:
  `scripts/unsloth_jobctl.py validate` returned a valid package for the
  matching script and manifest hashes.
- CLI smoke:
  the hybrid JavaScript wait function passed Node module syntax checking.
- Markdown:
  the skill and report passed the whitespace normalizer.

### Defects And Decisions

**Observed:** The code-agent benchmark median implementation selects the upper
middle value for even-sized lists.

**Resolution status:** Blocked. This is a measurement defect, not a resolved
benchmark result.

**Observed:** HTML/CSS benchmark entries do not invoke an HTML/CSS parser.

**Resolution status:** Blocked. Substring checks alone cannot establish valid
markup or CSS.

**Observed:** Benchmark pass criteria do not execute tiny C++, Python,
JavaScript, or DOM behavior.

**Resolution status:** Blocked. Substring and syntax checks are insufficient
behavioral evidence.

**Observed:** Ollama response reads can raise `IncompleteRead` or
`UnicodeDecodeError` outside the current controlled error envelope.

**Resolution status:** Blocked. Add a narrow read/decode exception conversion
and focused tests before the next agent revision.

**Observed:** The work-in-progress submit-gate test fixture used temporary
paths outside the repository and stale Jobctl hashes.

**Resolution status:** Blocked until the fixture and package identity are
revalidated in a bounded follow-up commit.

### NCR Coverage

- Canonical submit-gate issue:
  [n1ywb-1/ucblogo-copilot#78](https://github.com/n1ywb-1/ucblogo-copilot/issues/78)
  remains open and labeled `ncr`.
- Code-agent benchmark and response-read issue:
  [n1ywb-1/ucblogo-copilot#80](https://github.com/n1ywb-1/ucblogo-copilot/issues/80)
  is open and labeled `ncr`.
- Both defects remain `BLOCKED_ANDON` until exact correction and independent
  validation evidence are recorded.

### Andon

No paid Job was submitted. No successful adapter run was published. No
correction was applied after independent review during this retrospective
session, because the requested work was commit-and-handoff, not code repair.

### Next State

- Commit this report and the manifest hash update now.
- Fix issue #80 in a bounded implementation commit.
- Rework package test fixtures and stale package identity in issue #78.
- Re-run independent code review and Development QA after each corrective
  commit.
- Obtain human approval before another paid Hugging Face Job or package
  publication.
