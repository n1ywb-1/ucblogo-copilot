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
