# Phase 0 Smoke Training Session Retrospective

Date: 2026-12-14

Scope: the Phase 0 UCBLogo smoke-training package, successful paid Job, local
GGUF export, baseline comparison, and preparation for the next larger SFT
experiment.

The measured evidence interval runs from the first final-smoke-package QA
record at `2026-12-14T18:56:17Z` through the end-of-session repository check at
`2026-12-14T20:49Z`, or about 1 hour 53 minutes. Earlier diagnosis and repair
work predates that interval, so this is a partial elapsed interval.

## Outcome

Completed:

- fixed the launcher dependency incompatibility by selecting
  `datasets==4.6.0`, adding target-platform dependency resolution before the HF
  dry-run, and binding package evidence to an immutable `package_commit`;
- fixed the runtime batch failure by extracting the nested text tokenizer so
  TRL 0.22.2 selects `DataCollatorForLanguageModeling` instead of its vision
  collator;
- obtained independent Development QA PASS for package commit
  `363ddfbdcf413ea5a1182eb9a3c58f0bfe3ab4fd`;
- recorded fresh human approval and submitted exactly one paid Job,
  [`6b20451383f78225c4a76103`](https://huggingface.co/jobs/n1ywb-1/6b20451383f78225c4a76103);
- completed 4/4 training steps in 98.47 seconds and published the
  [smoke LoRA adapter](https://huggingface.co/n1ywb-1/ucblogo-4b-phase0-smoke-v1-adapter)
  at revision `509a8da00353423b03db6a5d37313e7d26682255`;
- proved a local, one-worker LoRA-to-GGUF workflow and imported the final
  quantized model into Ollama;
- benchmarked the candidate against the frozen 40-prompt suite using the
  existing `none` and `minimal` baseline evidence;
- added tested local export and benchmark helpers:
  `scripts/phase0export.py` and `scripts/phase0benchmark.py`; and
- revised the post-training plan to keep paid training at the raw-adapter
  boundary, perform GGUF work locally, and admit future corpora as attributable
  phases.

Benchmark result:

| Profile | Pretraining matched | Candidate matched | Delta | Pretraining held-out | Candidate held-out |
|---|---:|---:|---:|---:|---:|
| `none` | 6/40 | 7/40 | +1 | 2/12 | 2/12 |
| `minimal` | 8/40 | 9/40 | +1 | 5/12 | 3/12 |

Promotion result: `REJECT`. The smoke checkpoint showed a negligible total gain,
no primary held-out gain, and a minimal-profile held-out regression.

Not completed:

- no Phase 1 larger corpus was generated or frozen;
- no 200–300-task evaluation harness was completed;
- no full-quality post-trained model was promoted;
- no new paid Job is approved or submitted; and
- no CSLS or other licensed-source corpus was admitted to SFT.

## Repository State

Observed at the final check before this report:

- branch: `copilot/ab-url-normalizer-a-local-gated`;
- HEAD: `0fa3d7c`;
- compared with `origin/main`: 56 commits ahead, 0 behind;
- owned commits ended at `0fa3d7c`, which records the hardened benchmark and
  local GGUF export evidence;
- modified unrelated files:
  - `data/code-agent-gate-telemetry.jsonl`;
  - `scripts/codeagentgate.py`;
  - `scripts/testcodeagentgate.py`;
- unrelated untracked files:
  - `docs/reports/ollama-tuning-session-retrospective-2026-12-14.md`;
  - `scripts/checkollamaurl.py`;
  - `scripts/testcheckollamaurl.py`;
  - `scripts/testollamaurl.py`;
- submodule `ucblogo-code` is modified/dirty and was outside this task's owned
  commit boundary; and
- no push, force-push, rebase, deployment, or model promotion occurred.

Git evidence does not establish editor-buffer state. Unrelated in-memory or
unsaved work may exist outside the tracked and on-disk evidence above.

## QA And Review

Paid-package QA:

- independent agent: Development QA;
- verdict: PACKAGE QA PASS for
  `363ddfbdcf413ea5a1182eb9a3c58f0bfe3ab4fd`;
- evidence: strict mypy, 14 focused tests, 114-package resolution, exact public
  parity, no active Job, and a successful no-submit HF dry-run;
- public package revision:
  `5d4989c3eac9e7615d8e32a5ca69d779033da9fc`;
- QA evidence:
  `data/phase0-unsloth-smoke-qa-pass-363ddfb.json`;
- approval evidence:
  `data/phase0-unsloth-smoke-human-approval-363ddfb.json`.

Post-training tooling QA:

- five focused `phase0benchmark`/`phase0export` tests passed;
- strict `mypy` passed for the four changed Python files;
- `git diff --check` and prose formatting passed;
- the benchmark itself produced executable UCBLogo trajectories and frozen
  comparison evidence in
  `data/phase0-smoke-benchmark-6b204513.json`.

No official review agent was requested for the benchmark/export tooling commit.
Owner tests and this report are not substitutes for future stage approval.

## Defects And Process Findings

### Dependency-resolution gate escape

- **Observed:** the paid Job failed before training because
  `datasets==5.2.0` was excluded by `unsloth==2026.12.8`.
- **Resolution status:** resolved for the smoke package.
- **Work toward resolution:** selected `datasets==4.6.0`; added exact PEP 723
  target-platform resolution to the dry-run; reproduced that the old graph
  fails and the corrected graph resolves 114 packages.
- **Process implication:** an HF configuration dry-run is not a dependency
  resolver or trainer-startup test.

### Text-only batch reached the vision collator

- **Observed:** TRL 0.22.2 classified Unsloth's Qwen processor as a
  `ProcessorMixin` and selected `DataCollatorForVisionLanguageModeling`, which
  raised `KeyError: 'images'`.
- **Resolution status:** resolved for the smoke package.
- **Work toward resolution:** select the nested tokenizer, confirmed against
  exact TRL 0.22.2 source, and add focused type/controller coverage. The next
  Job completed all four steps and published its adapter.

### Concurrent ownership collision

- **Observed:** a separate refactor agent temporarily changed the Unsloth
  controller and hash-pinned manifest.
- **Resolution status:** contained and restored; no defective Unsloth hunk was
  committed or paid.
- **Work toward resolution:** stopped the work, compared the frozen package
  against Git and public bytes, resumed only after integrity passed, and
  posted evidence on [#82](https://github.com/n1ywb-1/ucblogo-copilot/issues/82).
- **NCR:** [#82](https://github.com/n1ywb-1/ucblogo-copilot/issues/82), closed.

### Ollama rejected direct PEFT adapters

- **Observed:** current Ollama returned `LoRA adapters are no longer supported`.
- **Resolution status:** resolved operationally; not a release-quality export
  claim.
- **Work toward resolution:** converted the adapter to GGUF, merged it into the
  exact base GGUF with `llama-export-lora`, requantized at one worker, imported
  it, and ran the benchmark. The required `--allow-requantize` step remains a
  warning-bearing smoke fallback.
- **Process implication:** future cloud Jobs stay at the raw-adapter boundary;
  local export is a separate measured phase.

### NCR coverage gap

The dependency conflict and TRL collator runtime failure escaped prior QA, but
no dedicated forward NCR was created for those two product/process defects.
The close of [#78](https://github.com/n1ywb-1/ucblogo-copilot/issues/78) covered
the earlier package-quality and binding defects, not these later failures.
This is a tracking gap for the next corrective-action review; it is not evidence
that the later defects were covered or resolved by closure of #78.

## Decisions

- Do not promote the smoke adapter.
- Do not repeat the 28-row smoke corpus and call it the full training set.
- Use a larger accepted Phase 1 corpus selected by verified quality and the
  one-hour step estimate, not by an arbitrary requirement of exactly 100 rows.
- Preserve the 12 frozen held-out prompts and near-duplicates outside training.
- Use local Ollama for bulk teacher generation.
- Keep paid training at the raw-LoRA boundary.
- Perform conversion, merge, quantization, import, and benchmark locally at one
  worker.
- Run independent final QA only after the complete Phase 1 dataset and package
  are frozen and staged, immediately before the paid-approval request.

## Andon And Next State

No active Andon remains for the completed smoke package. Open NCRs
[#79](https://github.com/n1ywb-1/ucblogo-copilot/issues/79),
[#80](https://github.com/n1ywb-1/ucblogo-copilot/issues/80), and
[#81](https://github.com/n1ywb-1/ucblogo-copilot/issues/81) are unrelated or
pre-existing and were outside this task's scoped correction. No new paid work
is approved.

Next owner should:

1. build a balanced prompt inventory without held-out overlap;
2. generate and oracle-verify the Phase 1 corpus with local Ollama;
3. freeze accepted-row counts, hashes, provenance, and exclusion evidence;
4. create a separate Phase 1 Job package and output repository;
5. run all free package gates, stage exact artifacts, and request final
   independent QA; and
6. request one bounded human paid approval only after QA PASS.

<!-- Co-authored by GitHub Copilot. Scope: Phase 0 smoke-training
session retrospective. Active model and reasoning-effort setting unavailable.
Elapsed wall-clock time for the measured evidence interval: about 1 hour 53
minutes. Energy (kWh) and CO2 unavailable. -->
