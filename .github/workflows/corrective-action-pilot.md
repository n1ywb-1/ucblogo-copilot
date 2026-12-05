---
on:
  workflow_dispatch:
    inputs:
      base_branch:
        default: main
        description: Exact approved base branch
        required: true
        type: string
      base_sha:
        description: Exact approved 40-character base SHA
        required: true
        type: string
      task:
        description: Bounded host-only objective and exact evidence links
        required: true
        type: string
      task_id:
        description: Exact corrective-action task ID
        required: true
        type: string
permissions:
  actions: read
  contents: read
  copilot-requests: none
  issues: read
  pull-requests: read
network:
  allowed:
    - github
    - gh-aw
safe-outputs:
  create-issue: false
  create-pull-request:
    allowed-base-branches:
      - main
      - "copilot/*"
    allowed-branches:
      - "ca/*"
    allowed-files:
      - ".github/agents/**"
      - ".github/instructions/**"
      - ".github/skills/**"
      - ".github/workflows/**"
      - "docs/plans/**"
      - "docs/quality/**"
      - "scripts/**"
      - "requirements-dev.txt"
    base-branch: ${{ inputs.base_branch }}
    draft: true
    excluded-files:
      - "ucblogo-code/**"
      - ".github/copilot-instructions.md"
      - "docs/qa-result-log.md"
      - "docs/quality/non-conformance-register.md"
      - "docs/reports/**"
      - "docs/workflow-runs/**"
    fallback-as-issue: false
    labels:
      - automation
      - corrective-action
    max: 1
    max-patch-files: 40
    max-patch-size: 512
    protected-files: blocked
  report-failed-jobs: false
  report-incomplete: false
  report-missing-data:
    create-issue: false
  report-missing-tool:
    create-issue: false
checkout:
  fetch-depth: 0
  submodules: false
concurrency:
  cancel-in-progress: false
  group: corrective-action-pilot-${{ inputs.task_id }}
  job-discriminator: ${{ github.run_id }}
description: "Run one approved host corrective-action task in an isolated cloud agent and propose one draft PR."
engine: copilot
intent: "Let the Corrective Action Agent turn one verified host-only defect into a small, reviewable PR without editing the active workspace."
jobs:
  agent:
    timeout-minutes: 30
  safe_outputs:
    if: needs.agent.result == 'success' && needs.detection.result == 'success'
labels: ["automation", "corrective-action"]
max-ai-credits: 100
max-turns: 40
model: router/economy
post-steps:
  - env:
      BASE_BRANCH: ${{ inputs.base_branch }}
      BASE_SHA: ${{ inputs.base_sha }}
    name: Enforce exact approved base before safe output
    run: |
      printf '%s\n' "$BASE_SHA" | grep -Eq '^[0-9a-fA-F]{40}$'
      git fetch origin "$BASE_BRANCH" "$BASE_SHA"
      git cat-file -e "$BASE_SHA^{commit}"
      git merge-base --is-ancestor "$BASE_SHA" HEAD
      git merge-base --is-ancestor "$BASE_SHA" "origin/$BASE_BRANCH"
      test -z "$(git rev-list --merges "$BASE_SHA..HEAD")"
    shell: bash
timeout-minutes: 30
tools:
  bash:
    - "git fetch *"
    - "git checkout *"
    - "git cat-file *"
    - "git merge-base *"
    - "git rev-list *"
    - "git rev-parse *"
    - "git status *"
    - "git diff *"
    - "git branch *"
    - "git add *"
    - "git commit *"
    - "node *"
    - "python3 *"
  edit:
  github:
    toolsets: [default]
---

# Corrective Action Pilot

Run exactly one bounded, host-only corrective-action task for the
`n1ywb-1/ucblogo-copilot` repository. This workflow is a manual pilot; do not
schedule it, invoke another model, create follow-on tasks, or create more than
one pull request.

## Exact Task Inputs

- Task ID: `${{ inputs.task_id }}`
- Objective: `${{ inputs.task }}`
- Approved base branch: `${{ inputs.base_branch }}`
- Exact base SHA: `${{ inputs.base_sha }}`
- The enforced safe-output allowlist is limited to `.github/agents/**`,
  `.github/instructions/**`, `.github/skills/**`, `.github/workflows/**`,
  `docs/plans/**`, `docs/quality/**`, `scripts/**`, and
  `requirements-dev.txt`.

## Mandatory Preflight

Before any edit or command:

1. From the trusted default checkout, run `git fetch origin <exact-base-sha>`
   and `git checkout --detach <exact-base-sha>` inside the sandbox. Verify
   `git rev-parse HEAD` equals `${{ inputs.base_sha }}` and that it is an
   ancestor of the requested `${{ inputs.base_branch }}` lineage. Do not create
   merge commits.
2. Confirm `ucblogo-code/**` is excluded and not initialized or inspected.
3. Verify the active task, allowed files, excluded files, and edit/PR
   permissions.
4. Load the Task Preflight Card, Scope Guard Card, correction/retry,
   Evidence Identity, NCR, reviewer gateway, and Upstream Maintainer Brief
   policies from the shared orchestration contract.
5. Stop with no safe output if any identity, scope, or permission is ambiguous.
6. Report repository identity/path, dirty state, target artifacts, exact
   task/stage/revision, allowed/excluded files, and edit/commit/push/PR
   permissions as the canonical Task Preflight Card.

## Work Boundary

- Make the smallest test-first corrective change that satisfies the exact task.
- Use isolated task packets and retain the worker/reviewer separation required
  by repository policy.
- Do not edit protected instructions, historical QA/report records, generated
  Web artifacts, or `ucblogo-code/**`.
- Do not weaken tests, broaden scope, merge, deploy, or rewrite history.
- This manual pilot cannot create issues. For work that is too large for one
  small PR, return the recommendation and required approval question in the
  workflow result instead of issuing a safe output.

## Required Validation

Run the narrowest focused checks and all directly related repository
validation. Preserve red/green evidence for behavior changes. For Python, read
the local cached PEP 8 baseline and run strict `mypy` on changed Python files.
Inspect the final diff and verify it contains only the approved allowlist.

## Safe Output

If and only if the task is complete and validated, call
`create_pull_request` exactly once. The output must be a draft PR with:

- a concise imperative title under 72 characters;
- the exact base branch and an evidence-bound `Evidence Identity Card`;
- changed files and commands/results;
- a short maintainer-facing value/compatibility summary;
- linked NCR and unresolved-risk state;
- no merge or deployment claim.

If the task is blocked, produce no pull request. Report the exact blocker,
evidence, and next required human action in the workflow result.

<!-- Co-authored by GitHub Copilot. Scope: manual cloud corrective-action workflow pilot. -->
