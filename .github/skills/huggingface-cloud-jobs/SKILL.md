---
name: huggingface-cloud-jobs
description: "Prepare, dry-run, QA-gate, submit, monitor, and verify paid Hugging Face Jobs for SFT and evaluation."
argument-hint: "Describe the Hugging Face Job, dataset, base model, output repo, and expected result."
---

# Hugging Face Cloud Jobs

Use this skill for Hugging Face Jobs, HF Jobs billing, GPU jobs, public or
private datasets, Qwen/Unsloth post-training, and adapter/model output repos.

## Mandatory Gate

Paid or billable Job submission is forbidden until independent Development QA
returns a fresh `PASS` for the exact package.

The QA package shall identify:

- exact script path and SHA-256;
- exact launch manifest path and SHA-256;
- exact dataset repo and dataset SHA-256;
- base model and output repo;
- hardware flavor, timeout, and arguments;
- first-party or third-party account/billing consequence;
- current revision and worktree boundary;
- observed prior failures and corrected diagnosis;
- exact dry-run configuration;
- no unresolved defect or active Andon.

No role may approve its own package. The submitting role may not also perform
independent QA.

## Procedure

1. Use a repository-local `.venv` and `hf auth whoami`.
2. Verify the account, repo namespace, dataset, output repo, model ID, and
   artifact identities.
3. Keep secrets in the HF Job secret mechanism. Never put tokens in scripts,
   manifests, command history, commits, logs, or source.
4. Use `/venv/bin/hf jobs hardware` or the equivalent local CLI to record live
   flavor, cost, and availability.
5. Freeze the exact package files and create one immutable
   `package_commit`.
6. Upload or publish the exact script, Job controller, manifest, and dataset
   revisions. Do not make another package change after staging.
7. Verify live public parity for every published package file and dataset.
8. Resolve the exact staged launcher's full dependency graph for the target
   platform and Python version, without running a Job. For the Phase 0
   controller, `dry-run` checks the launcher's inline dependencies with uv
   before it checks the HF configuration. When available, verify installation
   and trainer startup on equivalent hardware without billing. Record any
   checks that could not run: an HF dry-run checks configuration, not
   dependency resolution or trainer startup.
9. Verify that no Hugging Face Job is running or scheduling.
10. Run independent Development QA for the exact staged package. A `BLOCKED`
    or `FAIL` stops the line. QA may add a signed result artifact only; it
    must not edit or rewrite the package.
11. Obtain explicit human approval for the exact staged package, public
    revisions, live dry-run, hardware, timeout, and maximum charge.
12. Submit once with `--detach` only after QA PASS and human approval.
13. Monitor with `hf jobs wait` and `hf jobs logs`; inspect the output repo and
    exact terminal status.
14. Record the Job ID, URL, cost signal, duration, outcome, and adapter/model
    SHA-256 in the evidence package.

The frozen package identity is a Git `package_commit`, not the repository's live
HEAD. QA and approval records are added after the package freeze, so their
commits may advance HEAD. The submit gate must instead prove that the current
script, controller, and manifest blobs exactly match the recorded
`package_commit`, remain clean in the worktree, and match the recorded public
revisions. A later package-file change invalidates the QA and approval and
requires a new package commit and fresh gates.

## Retry Discipline

Treat a failed Job as a diagnosis problem, not a permission to retry.

- A missing dependency or API mismatch requires a new hypothesis and exact
  package change.
- Rerun unit/dry-run validation after the fix.
- Re-run independent QA for the revised script and manifest.
- Obtain fresh human approval for another chargeable attempt.
- A typo or namespace mismatch is a defect. Cancel an unscheduled or
  scheduling Job immediately and preserve the failed Job ID.
- Do not repeat the same paid attempt under another name only to disguise it.

## Post-Training Ollama Export

Keep the paid Job at the reproducible PEFT-adapter boundary. Do not add local
merge, GGUF conversion, quantization, Ollama import, or benchmarking to a
touchy paid training launcher.

After a successful adapter Job:

1. Download the adapter by pinned revision and verify the expected tensor
   SHA-256.
2. Run `scripts/phase0export.py` with the exact base GGUF, pinned llama.cpp
   checkout, repository `.venv` Python, and one worker.
3. Preserve and hash the converted adapter GGUF, merged GGUF, final quantized
   GGUF, and export manifest.
4. Treat `--allow-requantize` as a warning-bearing fallback when the exact base
   is already quantized. The released GGUF should prefer a full-precision or
   directly quantizable base when feasible.
5. Import the final GGUF into Ollama, run an executable UCBLogo smoke prompt,
   then run the frozen benchmark profile comparison.
6. Do not promote a model merely because conversion or import succeeded;
   require held-out benchmark and human artifact review.

Future model, quantization, or architecture changes require a newly proven
export path and focused tests before updating this procedure.

## Output

Return:

- exact dataset and output URLs;
- Job ID and URL;
- hardware flavor and timeout;
- terminal status and logs;
- independent QA verdict;
- human approval record;
- adapter/model repo state;
- residual risk and next step.
