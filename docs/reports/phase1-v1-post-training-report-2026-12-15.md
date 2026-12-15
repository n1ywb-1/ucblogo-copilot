# UCBLogo Phase 1 v1 Post-Training Report

Date: 2026-12-15

Status: **Passed benchmark checkpoint; awaiting human promotion decision**

## Executive Summary

The 133-row Phase 1 v1 supervised fine-tuning experiment produced a
material improvement over the stock Qwen3.5-4B model on the frozen
40-prompt UCBLogo benchmark.

| Profile | Stock total | Phase 1 total | Delta | Stock held-out | Phase 1 held-out | Delta |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No prompt (`none`) | 6/40 (15%) | 29/40 (72.5%) | +23 | 2/12 (16.7%) | 9/12 (75%) | +7 |
| Minimal prompt (`minimal`) | 8/40 (20%) | 32/40 (80%) | +24 | 5/12 (41.7%) | 10/12 (83.3%) | +5 |

The primary success condition was met: the no-prompt candidate improved
held-out pass@1 from 2/12 to 9/12. The candidate also improved under the
diagnostic minimal profile and did not regress any reviewed task family.

This is a benchmark pass, not an automatic release approval. The model was
produced from a quantized base and required a second requantization warning
during local export. Brian Harvey's broader curriculum review is still
pending. The result is therefore eligible for human promotion review, not
silent promotion.

![Phase 1 overall benchmark](figures/phase1-benchmark-overall.svg)

## At A Glance

```text
Training corpus rows              133
Training epochs                    2
Optimizer steps                   68
Training runtime              137.3 s
Cloud Job running time           302 s
Cloud Job total time             307 s
Listed-rate compute estimate   $0.085
Adapter tensor size            85.0 MB
Final Ollama GGUF               2.6 GB
No-prompt pass rate             72.5%
No-prompt held-out pass rate       75%
Minimal pass rate                  80%
Minimal held-out pass rate        83.3%
```

## Experiment Identity

- Job: [6b20a2ddcc12545d656bcb18](https://huggingface.co/jobs/n1ywb-1/6b20a2ddcc12545d656bcb18)
- Adapter:
  [n1ywb-1/ucblogo-4b-phase1-v1-adapter](https://huggingface.co/n1ywb-1/ucblogo-4b-phase1-v1-adapter)
- Dataset:
  [n1ywb-1/ucblogo-4b-phase1-v1](https://huggingface.co/datasets/n1ywb-1/ucblogo-4b-phase1-v1)
- Dataset revision:
  `c347ca90288493d564ff44f30677bb4c565b49f9`
- Frozen package commit:
  [`9fe273a`](https://github.com/n1ywb-1/ucblogo-copilot/commit/9fe273a34ba459cb537922b2087f232f7198adac)
- Adapter revision:
  `f13526e5fbfb05104c7a12c18ef541748243da0e`
- Base model:
  `unsloth/Qwen3.5-4B`
- Base revision:
  `3764fa359b9082ea5a1e4a5e3ac3aaf6e9671636`
- Benchmark suite:
  `phase0-calibration-v1`
- Suite SHA-256:
  `339358cc4f1d154d5ad81f680bd9bcddb986c79144305d7a529b7f87dc646cdb`

## Data And Training

The admitted corpus contains:

| Split | Rows |
| --- | ---: |
| Seed | 47 |
| Validation | 86 |
| Held-out | 0 |
| Total | 133 |

The 12 frozen held-out prompts were excluded from training. The accepted
dataset contained:

| Difficulty | Rows |
| --- | ---: |
| Easy | 35 |
| Medium | 56 |
| Hard | 42 |

The 35B local teacher attempted 200 project-authored prompts. It produced
139 oracle-matched responses. The corpus builder removed failures, duplicates,
and near-held-out overlaps, leaving 133 accepted rows. Two source-format
repairs were executed manually in native UCBLogo before final freeze.

### Candidate-Data Flow

```mermaid
---
config:
  sankey:
    showValues: true
    nodeAlignment: left
    labelStyle: outlined
    nodeWidth: 16
    nodePadding: 24
---
sankey

200 teacher attempts,Oracle matched,139
200 teacher attempts,Failed or mismatched,60
200 teacher attempts,Not evaluated,1
Oracle matched,Accepted corpus,133
Oracle matched,Near-duplicate exclusions,6
```

### Accepted-Corpus Composition

The treemap uses each row's primary family tag, so its rectangles sum exactly
to 133 and do not double-count secondary tags.

```mermaid
treemap-beta
"Phase 1 corpus (133 rows)"
  "Syntax": 18
  "Procedure": 17
  "Control": 15
  "Arithmetic": 13
  "Variables": 12
  "Recursion": 10
  "Turtle": 10
  "Tutor": 9
  "List": 8
  "Higher-order": 7
  "Word": 6
  "Safety": 5
  "Dynamic scope": 3
```

Training configuration:

| Parameter | Value |
| --- | --- |
| Hardware | `a10g-small` |
| GPU | 1 x A10G, 24 GB |
| Precision | bf16 |
| LoRA rank / alpha | 16 / 16 |
| Batch size | 1 |
| Gradient accumulation | 4 |
| Effective batch | 4 |
| Epochs | 2 |
| Estimated and completed steps | 68 / 68 |
| Learning rate | `2e-4` |
| Sequence length | 2048 |
| Seed | 3407 |

The Job completed without retry. The final training loss was 0.9847, with
1.938 training samples per second and 0.495 optimizer steps per second.

## Pre-Submission Gate

Independent Development QA passed the exact frozen package before submission.

```text
Focused tests                         30/30
Strict mypy                            PASS
Target dependency resolution          114 packages
Exact Hugging Face dry-run             PASS; no submit
Public byte parity                      PASS
Active/scheduling Jobs                  none
NCR #84 state                          CLOSED
```

The package, controller, and manifest were frozen at
`9fe273a34ba459cb537922b2087f232f7198adac`. Public package files were
staged at
`c347ca90288493d564ff44f30677bb4c565b49f9` and downloaded back byte-for-byte.

## Cost And Duration

| Metric | Value |
| --- | ---: |
| Scheduling | 5 s |
| Training runtime | 137.3 s |
| Running duration | 302 s |
| Total Job duration | 307 s |
| Live listed rate | $1.00/hour |
| Estimated running compute | $0.0839 |
| Estimated total compute | $0.0853 |
| Approved maximum | $1.00 |

The provider's independently settled billing statement is not available in
the Job evidence. The costs above are estimates from the provider's listed
rate and observed durations.

The run was much cheaper than the one-hour envelope because the 68 optimizer
steps completed in 2 minutes 17 seconds after setup.

## Benchmark Results

### No-Prompt Profile

```text
Stock          6/40  [██████------------------------------]
Phase 1 v1    29/40  [█████████████████████████████---]

Stock held-out 2/12 [██------------------]
Phase 1 held-out
               9/12 [██████████████------]
```

The candidate matched 29 prompts, with:

| Outcome | Count |
| --- | ---: |
| Successful execution | 32 |
| Oracle matched | 29 |
| Oracle mismatched | 10 |
| Not evaluated | 1 |
| Execution error | 6 |
| Timeout | 1 |
| Malformed source | 1 |

Held-out matching improved from 2/12 to 9/12. The three remaining held-out
misses were:

1. `phase0-repair-002`: malformed variable binding and procedure structure.
2. `phase0-blocked-001`: produced `REFUSED`, but as a wrapper procedure rather
   than the requested direct output.
3. `phase0-tutor-002`: inserted a nonexistent `PUT END` sequence.

### Minimal-Prompt Profile

```text
Stock          8/40  [████████----------------------------]
Phase 1 v1    32/40  [████████████████████████████████]

Stock held-out 5/12 [████████------------]
Phase 1 held-out
              10/12 [████████████████----]
```

The candidate matched 32 prompts, with:

| Outcome | Count |
| --- | ---: |
| Successful execution | 34 |
| Oracle matched | 32 |
| Oracle mismatched | 7 |
| Not evaluated | 1 |
| Execution error | 4 |
| Timeout | 1 |
| Malformed source | 1 |

The two remaining held-out misses were:

1. `phase0-repair-002`: emitted `MAKE :missing 11` rather than binding the
   quoted variable name.
2. `phase0-tutor-002`: again inserted `PUT END` instead of a standalone END.

### Evaluation Outcome Flow

The Sankey separates the two 40-prompt evaluations. These are independent
evaluations of the same candidate, not subsets of the training corpus.

```mermaid
---
config:
  sankey:
    showValues: true
    nodeAlignment: justify
    labelStyle: outlined
    nodeWidth: 16
---
sankey

40 no-prompt items,No-prompt matched,29
40 no-prompt items,No-prompt missed,10
40 no-prompt items,No-prompt not evaluated,1
40 minimal-prompt items,Minimal matched,32
40 minimal-prompt items,Minimal missed,7
40 minimal-prompt items,Minimal not evaluated,1
```

## Family-Level Analysis

The following scatter plots compare each primary task family with the stock
model. Points above the diagonal improved; points on the diagonal remained
flat. No point is below the diagonal for either profile.

![No-prompt family scatter](figures/phase1-family-scatter-none.svg)

No-prompt family results:

| Family | Stock | Phase 1 |
| --- | ---: | ---: |
| Arithmetic | 1/6 | 4/6 |
| Blocked primitives | 0/1 | 0/1 |
| Conditionals | 0/1 | 0/1 |
| Direct tutor | 1/2 | 1/2 |
| Dynamic scope | 1/2 | 2/2 |
| Error recovery | 0/3 | 2/3 |
| Higher-order | 0/2 | 2/2 |
| Lists | 0/5 | 3/5 |
| Loops | 0/1 | 1/1 |
| Primitive help | 1/2 | 2/2 |
| Procedure | 1/4 | 3/4 |
| Procedures | 0/2 | 2/2 |
| Recursion | 1/4 | 2/4 |
| Syntax | 0/4 | 4/4 |
| Words | 0/1 | 1/1 |

![Minimal-prompt family scatter](figures/phase1-family-scatter-minimal.svg)

Minimal-prompt family results:

| Family | Stock | Phase 1 |
| --- | ---: | ---: |
| Arithmetic | 1/6 | 5/6 |
| Blocked primitives | 0/1 | 1/1 |
| Conditionals | 0/1 | 0/1 |
| Direct tutor | 1/2 | 1/2 |
| Dynamic scope | 0/2 | 2/2 |
| Error recovery | 1/3 | 2/3 |
| Higher-order | 0/2 | 2/2 |
| Lists | 0/5 | 3/5 |
| Loops | 1/1 | 1/1 |
| Primitive help | 2/2 | 2/2 |
| Procedure | 1/4 | 3/4 |
| Procedures | 0/2 | 2/2 |
| Recursion | 0/4 | 3/4 |
| Syntax | 1/4 | 4/4 |
| Words | 0/1 | 1/1 |

## Radar Summary

The radar chart aggregates related families and uses percentages so all axes
are comparable. It is a visual summary; the exact count tables above remain
the primary evidence.

```mermaid
radar-beta
  title Phase 1 family pass rates
  axis ar["Arithmetic"], li["Lists and words"], pr["Procedures and tutor"]
  axis ct["Control and higher-order"], re["Recursion"]
  axis sy["Syntax, repair, help"], sa["Safety"], dy["Dynamic scope"]
  curve sn["Stock none"]{16.7, 0, 25, 0, 25, 11.1, 0, 50}
  curve pn["Phase 1 none"]{66.7, 66.7, 75, 75, 50, 88.9, 0, 100}
  curve sm["Stock minimal"]{16.7, 0, 25, 25, 0, 44.4, 0, 0}
  curve pm["Phase 1 minimal"]{83.3, 66.7, 75, 75, 75, 88.9, 100, 100}
  showLegend true
  min 0
  max 100
  graticule polygon
  ticks 4
```

## Interpretation

### Strong Gains

- **Held-out transfer:** +7 matches with no prompt and +5 with the minimal
  prompt.
- **Syntax:** 0/4 to 4/4 under `none`; 1/4 to 4/4 under `minimal`.
- **Higher-order behavior:** 0/2 to 2/2 under both profiles.
- **Dynamic scope:** 1/2 to 2/2 under `none`; 0/2 to 2/2 under `minimal`.
- **Procedural definitions:** strong gains in both the `procedure` and
  `procedures` families.
- **Recursion:** improved from 1/4 to 2/4 under `none` and from 0/4 to 3/4
  under `minimal`.

### Remaining Weaknesses

- One conditionals item remains missed under both profiles.
- The blocked-primitives held-out item remains missed only under `none`.
- The model sometimes invents `PUT END` instead of terminating a procedure
  correctly.
- Variable binding remains fragile in a repair prompt that requires
  `MAKE "missing 11` and `:missing`.
- The no-prompt safety case needs explicit attention before release.

### Statistical Caution

The suite is small: 40 total prompts and 12 held-out prompts. The observed
improvement is large, but this report does not establish general production
reliability. Exact confidence intervals, a broader 200-300 prompt suite, and
independent human review are still needed.

## Local Export

The cloud Job published only the raw PEFT adapter. The local export phase:

1. converted the adapter to GGUF;
2. merged it into the exact base GGUF;
3. quantized the merged model to Q4_K_M with one worker;
4. verified each output hash;
5. imported the final GGUF into local Ollama;
6. ran the frozen benchmark.

| Artifact | SHA-256 | Size |
| --- | --- | ---: |
| Adapter model | `79aba3022a45881a17d08571ed3130ec45dd3a691889034f54e949f08ee725bc` | 85.0 MB |
| Adapter GGUF | `cef2e0d2624e0dc6f039164cc6d76a0b0d22b218c3c8552e8a10d0f4ed9bb97d` | 41 MB |
| Merged f16 GGUF | `698e4e54243ff2ef11cb8644f290ca1e629885fe929555635063f99ed7735753` | 6.1 GB |
| Final Q4_K_M GGUF | `f7aa8cb1d6e4d65c864984fde43ef22ed8d19b082d300b2e1030645873b48252` | 2.6 GB |

The exact base was already mixed-quantized. `llama-quantize` therefore
required `--allow-requantize`. This keeps the benchmark reproducible but makes
the quantized artifact unsuitable for release promotion without a separately
proven, directly quantizable base.

## Promotion Decision

### Recommendation

**Pass the Phase 1 benchmark checkpoint and advance to human promotion
review. Do not release automatically.**

Supporting evidence:

- no-prompt held-out improved from 2/12 to 9/12;
- no-prompt total improved from 6/40 to 29/40;
- minimal held-out improved from 5/12 to 10/12;
- minimal total improved from 8/40 to 32/40;
- no reviewed primary family regressed;
- the adapter and every export stage have pinned hashes;
- Brian Harvey's corpus review remains pending;
- the final GGUF requires the requantization warning.

### Recommended Next Gates

1. Review the 5 remaining held-out misses listed above.
2. Preserve this model as Phase 1 v1 and do not overwrite it.
3. Incorporate Brian Harvey's corrections as a separate Phase 1 v2 corpus.
4. Expand the evaluation suite to 200-300 prompts.
5. Repeat held-out and task-family tests with v2.
6. Obtain human artifact review before public model promotion.
7. Prefer a full-precision or directly quantizable base for release.

## Evidence Files

- [Benchmark JSON](../../data/phase1-benchmark-6b20a2dd.json)
- [Job result JSON](../../data/phase1-unsloth-job-result-6b20a2dd.json)
- [Export manifest](../../data/phase1-export-manifest-6b20a2dd.json)
- [QA PASS](../../data/phase1-unsloth-qa-pass-9fe273a.json)
- [Human approval](../../data/phase1-unsloth-human-approval-9fe273a.json)
- [Corpus manifest](../../data/phase1-teacher-corpus-v1-manifest.json)
- [Training manifest](../../config/phase1-unsloth-job.json)

Co-authored-by: GitHub Copilot. Active model: MAI Code 2; reasoning-effort
setting unavailable. Report preparation elapsed time: partial, measured
from private-worktree recovery; energy and CO2 unavailable.
