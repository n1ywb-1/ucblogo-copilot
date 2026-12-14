---
description: "Use for Hugging Face datasets, HF Jobs, Unsloth training, GPU launches, paid jobs, and output model/adapter repos."
applyTo:
  - "scripts/*hf*.py"
  - "scripts/*unsloth*.py"
  - "scripts/test*hf*.py"
  - "scripts/test*unsloth*.py"
  - "config/*unsloth*.json"
  - "config/*hf*.json"
  - "data/README.phase0-teacher-seed-v1.md"
  - "data/hf-*.jsonl"
---

# Hugging Face Cloud Jobs Rules

Use the [Hugging Face Cloud Jobs skill](../skills/huggingface-cloud-jobs/SKILL.md)
for chargeable training, evaluation, and batch-compute work.

## Hard Paid-Job Gate

No `hf jobs uv run --detach`, `hf jobs uv run` without `--detach`, scheduled
Job, sandbox startup, or other billable/chargeable action SHALL execute until:

1. the exact package files and immutable `package_commit` are frozen;
2. the dataset identity and expected row/count/hash are frozen;
3. the exact script, Job controller, manifest, and dataset revisions are
   uploaded or published;
4. live public parity verifies every staged package file and dataset;
5. the full dependency graph resolves for the exact staged launcher and
   target environment, and `hf jobs uv run --dry-run` passes for the exact
   staged configuration;
6. no Job is running or scheduling;
7. independent Development QA returns a fresh `PASS` for the exact staged
   package and no QA package changes follow;
8. a human explicitly approves the exact chargeable action and maximum timeout;
9. no active Andon or unresolved NCR blocks the action.

If any condition is missing or stale, report BLOCKED and stop. A prior QA PASS,
job success, account subscription, or dry-run success does not replace this
gate.

The author of the script or manifest SHALL NOT perform the independent QA
verdict.

## Authentication And Secrets

- Prefer the repository-local `.venv/bin/hf`.
- Use `hf auth whoami` before authenticated operations.
- Use `HF_TOKEN` through `--secrets HF_TOKEN`; never print or commit the token.
- Never place account tokens in shell history, source, config, logs, or docs.
- Verify the account namespace and exact destination repo before upload or
  submission.

## Pre-Submission Evidence

Before a paid run, record:

- exact repository, worktree, branch, immutable package commit, and final live
  HEAD;
- script path and SHA-256;
- Job controller path and SHA-256;
- manifest path and SHA-256;
- dataset repo, file, and SHA-256;
- public script, Job controller, manifest, and dataset revisions;
- base model and output repo;
- flavor, live availability, estimated price, timeout, and arguments;
- target dependency resolution, available install/startup check results (or
  explicit limits), and Job dry-run output;
- independent QA verdict and timestamp;
- human approval, exact scope, and maximum chargeable duration.

Use a `scheduling-timeout` only after it is justified and displayed in the
evidence.

## Failure And Retry

On a failed Job:

1. stop affected paid work;
2. retrieve logs and inspect exact terminal status;
3. classify the root cause;
4. change only the diagnosed package/code block;
5. rerun unit, compile/type, JSON, export, and dry-run checks;
6. rerun independent QA;
7. obtain fresh human approval;
8. submit at most one bounded retry unless a new approved plan is current.

Cancel Jobs in `SCHEDULING` or otherwise cancelable states when a known typo or
defect prevents safe startup. Preserve the canceled Job ID and reason.

## Output And Reporting

Record the Job ID/URL, terminal status, duration, logs, output repo state,
adapter/model identity when available, cost signal, QA verdict, and residual
risk. Do not claim success until terminal status and output identity are
verified independently.
