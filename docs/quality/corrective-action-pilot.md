# Manual Corrective-Action Pilot

The `corrective-action-pilot` agentic workflow is the manual-only cloud entry
point for one host corrective-action task. It uses an ephemeral checkout, a
read-only agent job, and a separate safe-output job that may create one draft
PR or one canonical NCR issue.

## Required Repository Secret

This repository is personally owned, so the Copilot engine cannot bill a
built-in organization `copilot-requests: write` permission. Configure a
repository Actions secret named `COPILOT_GITHUB_TOKEN` as a fine-grained
personal access token with the Copilot Requests access required by GitHub
Agentic Workflows. Keep that secret out of inputs, prompts, logs, and workflow
environment variables.

The workflow agent itself starts with read permissions. The compiled
`safe_outputs` job is the only path allowed to create the one draft PR or the
one canonical NCR issue.
Framework conclusion/diagnostic jobs retain narrow issue write permission for
infrastructure failure reporting. Protected-file failures are blocked rather
than converted to issues.

## Manual Dispatch Inputs

Every run requires:

- task ID;
- bounded objective and evidence links;
- exact base branch;
- exact 40-character base SHA;
- exact open canonical NCR issue number;
- optional downward combined queue cap, defaulting to 10;
- a bounded objective that fits the workflow's fixed host-tooling allowlist.

Every run must fetch and validate the exact issue in
`n1ywb-1/ucblogo-copilot`: it must be open, carry the `ncr` label, use the
canonical `[NCR] NCR-YYYY-MM-DD-NNN: <symptom>` title, and contain
`<!-- ucblogo-ncr-v1 -->` at the start of its body. Missing, closed, mislabeled,
malformed, ordinary, or non-canonical issues stop the run with no issue or PR
output.

Issue discovery is limited to open issues matching
`repo:n1ywb-1/ucblogo-copilot is:issue is:open label:ncr`, with exact NCR-ID
deduplication. The workflow never acts on ordinary or malformed issues.

The host workflow checks out the exact input SHA before starting the
credential-free agent sandbox. Inside the sandbox, the agent verifies `HEAD`,
the exact commit object, and the
`refs/remotes/origin/<base-branch>` ancestry using local read-only Git commands
only. It inspects the `ucblogo-code` gitlink index entry without initializing
or entering the submodule. Branch-controlled files are not executed by host
setup steps. A verified no-change health run ends with one `noop` safe output
and creates no PR or issue.

## Safety Limits

- one draft PR maximum per run;
- one canonical NCR issue maximum per run;
- issue and PR creation mutually exclusive for the same defect;
- combined open queue cap of 10 by default, configurable downward;
- no issue fallback for PR creation;
- no schedule and no automatic post-event activation;
- no `ucblogo-code/**`;
- no protected root instructions;
- no historical QA, report, or workflow-run changes;
- no merge or deployment;
- no PR update permission;
- 30-minute timeout, 40-turn limit, and 100-credit cap;
- exact base-branch allowlist and `ca/*` source-branch policy;
- submodule checkout disabled.

## Verification

After a run, inspect:

1. the agent preflight and exact base SHA;
2. the created draft PR and branch;
3. the safe-output file allowlist result;
4. required checks and independent review;
5. the linked NCR and unresolved-risk state.

The deterministic corrective-action scheduler now exists as a separate
manual-only workflow. Its default plan mode reads and validates the queue but
does not dispatch the pilot. It has no `schedule` or post-push trigger.
Automatic scheduler enablement remains a later, separately reviewed change.
