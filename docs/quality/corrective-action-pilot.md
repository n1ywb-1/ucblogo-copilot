# Manual Corrective-Action Pilot

The `corrective-action-pilot` agentic workflow is the manual-only cloud entry
point for one host corrective-action task. It uses an ephemeral checkout, a
read-only agent job, and a separate safe-output job that may create one draft
PR.

## Required Repository Secret

This repository is personally owned, so the Copilot engine cannot bill a
built-in organization `copilot-requests: write` permission. Configure a
repository Actions secret named `COPILOT_GITHUB_TOKEN` as a fine-grained
personal access token with the Copilot Requests access required by GitHub
Agentic Workflows. Keep that secret out of inputs, prompts, logs, and workflow
environment variables.

The workflow agent itself starts with read permissions. The compiled
`safe_outputs` job is the only path allowed to create the one draft PR.
Framework conclusion/diagnostic jobs retain narrow issue write permission for
infrastructure failure reporting, but the agent has no `create-issue` tool and
protected-file failures are blocked rather than converted to issues.

## Manual Dispatch Inputs

Every run requires:

- task ID;
- bounded objective and evidence links;
- exact base branch;
- exact 40-character base SHA;
- a bounded objective that fits the workflow's fixed host-tooling allowlist.

The host starts from the trusted default checkout. Inside the sandbox, the
agent fetches the exact input SHA, checks out that detached revision, verifies
`HEAD`, and proves it is reachable from the requested base branch before
editing. Branch-controlled files are not executed by host setup steps.

## Safety Limits

- one draft PR maximum per run;
- no schedule and no automatic post-event activation;
- no `ucblogo-code/**`;
- no protected root instructions;
- no historical QA, report, or workflow-run changes;
- no merge, deployment, issue creation, or PR update permission;
- 30-minute timeout and 40-turn limit;
- low AI-credit cap;
- exact base-branch allowlist and `ca/*` source-branch policy;
- submodule checkout disabled.

## Verification

After a run, inspect:

1. the agent preflight and exact base SHA;
2. the created draft PR and branch;
3. the safe-output file allowlist result;
4. required checks and independent review;
5. the linked NCR and unresolved-risk state.

A scheduler is intentionally absent. It is a later, separately reviewed
enablement.
