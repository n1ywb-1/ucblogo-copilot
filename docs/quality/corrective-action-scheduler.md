# Corrective Action Scheduler

The `corrective-action-scheduler` workflow is the deterministic queue planner
for the verified manual Corrective Action Pilot. It is a normal GitHub Actions
workflow, not an Agentic Workflow. It does not use a model, create issues or
pull requests, edit source, merge, deploy, or initialize `ucblogo-code`.

## Current Enablement

The workflow has only `workflow_dispatch`. It has no `schedule` trigger and no
post-push activation. `dispatch_pilot` defaults to `false`, so an ordinary run
only validates the queue and uploads the selection plan. This is the kill
switch and the default operating mode.

Explicitly setting `dispatch_pilot` to `true` permits exactly one dispatch of
the existing `corrective-action-pilot.lock.yml`. Any model execution, patch
work, safe output, branch, commit, or draft PR remains owned by that pilot.

## Manual Inputs

Every scheduler run requires:

- exact base branch, fixed to `main`;
- exact 40-character base SHA;
- combined queue cap from 1 through 10, defaulting to 10;
- `dispatch_pilot`, defaulting to `false`.

The checkout uses the exact base SHA with submodules disabled. The workflow
verifies `HEAD`, the exact commit object, and ancestry from
`refs/remotes/origin/main` before reading the queue.

## Queue Contract

The workflow reads open `ncr` issues and open draft pull requests. The
deterministic selector accepts an issue only when it:

- is open and labeled `ncr`;
- has the canonical title
  `[NCR] NCR-YYYY-MM-DD-NNN: <symptom>`;
- starts with `<!-- ucblogo-ncr-v1 -->`;
- names `n1ywb-1/ucblogo-copilot` in its repository/worktree section;
- does not name `n1ywb-1/ucblogo-code` or `jrincayc/ucblogo-code`;
- is in `OPEN` or `CONTAINED` NCR state;
- has complete correction/allowed-scope and target-check sections;
- has Critical, High, Medium, or Low severity;
- is not represented by an existing open corrective draft PR.

Duplicate exact NCR IDs, missing exact identities, and queue-state ambiguity
fail closed. Candidate priority is:

1. `CONTAINED` before `OPEN`;
2. Critical, High, Medium, then Low severity;
3. oldest creation time;
4. lowest issue number.

The combined queue count includes all canonical open NCR issues plus
corrective draft PRs. A corrective draft PR is identified by the queue labels
or by a `ca/` or `copilot/ca-` branch. The selector does not count ordinary
human PRs merely because they use the general `copilot/PRNNNN-*` convention.

At the cap, or when no eligible host-only candidate exists, the workflow exits
successfully with a plan showing why no dispatch occurred. It never invents a
success or fallback issue.

## Permissions

The scheduler has:

- read access to contents, issues, and pull requests;
- write access to Actions only, so it can request one existing workflow run.

It has no contents write, pull-request write, issue write, deployment, or
Copilot secret access. `COPILOT_GITHUB_TOKEN` remains exclusive to the manual
pilot.

## Verification

The queue helper has focused tests for:

- host versus source repository selection;
- `BLOCKED_ANDON` and non-selectable states;
- duplicate NCR IDs;
- combined queue-cap behavior;
- existing draft-PR deduplication;
- missing markers;
- deterministic CLI output;
- manual-only, disabled-by-default workflow contract.

After a plan-only run, inspect the uploaded
`corrective-action-queue-plan` artifact and the job summary. A dispatch run
must also create exactly one `Corrective Action Pilot` workflow run. Scheduler
success alone is not evidence that the pilot task completed.

## Future Enablement

Adding a `schedule`, repository event trigger, automatic dispatch default, or
rewrite/update authority requires a separate reviewed enablement PR. That PR
must add the trigger, exact trigger-event identity, kill switch, failure
budget, overlap handling, and explicit human approval. This scheduler PR does
not grant any of those powers.
