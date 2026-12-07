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
      combined_queue_cap:
        default: "10"
        description: Downward configurable combined queue cap
        required: false
        type: string
      ncr_issue_number:
        description: Exact open canonical NCR issue number for this run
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
  create-issue:
    title-prefix: "[NCR] "
    labels:
      - ncr
      - automation
      - corrective-action
    deduplicate-by-title: true
    max: 1
    footer: false
    target-repo: "n1ywb-1/ucblogo-copilot"
  create-pull-request:
    allowed-base-branches:
      - main
      - "copilot/*"
    allowed-branches:
      - "ca/*"
      - "copilot/PR*-*"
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
  ref: ${{ inputs.base_sha }}
  submodules: false
concurrency:
  cancel-in-progress: false
  group: corrective-action-pilot-queue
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
model: gpt-6-luna
post-steps:
  - env:
      BASE_BRANCH: ${{ inputs.base_branch }}
      BASE_SHA: ${{ inputs.base_sha }}
      COMBINED_QUEUE_CAP: ${{ inputs.combined_queue_cap }}
      NCR_ISSUE_NUMBER: ${{ inputs.ncr_issue_number }}
      GH_TOKEN: ${{ github.token }}
    name: Enforce exact base, NCR intake, queue, and safe-output contract
    run: |
      set -euo pipefail

      printf '%s\n' "$BASE_SHA" | grep -Eq '^[0-9a-fA-F]{40}$'
      git cat-file -e "${BASE_SHA}^{commit}"
      test "$(git rev-parse HEAD)" = "$BASE_SHA"
      git merge-base --is-ancestor "$BASE_SHA" HEAD
      git merge-base --is-ancestor "$BASE_SHA" "origin/${BASE_BRANCH}"
      test -z "$(git rev-list --merges "${BASE_SHA}..HEAD")"

      mapfile -t CHANGED_FILES < <(
        {
          git diff --name-only --no-renames "${BASE_SHA}..HEAD"
          git diff --name-only --cached --no-renames
          git diff --name-only --no-renames
          git ls-files --others --exclude-standard
        } | sort -u
      )
      for file in "${CHANGED_FILES[@]}"; do
        case "$file" in
          ucblogo-code/*|.github/copilot-instructions.md|docs/qa-result-log.md|docs/quality/non-conformance-register.md|docs/reports/*|docs/workflow-runs/*)
            exit 1
            ;;
          .github/agents/*|.github/instructions/*|.github/skills/*|.github/workflows/*|docs/plans/*|docs/quality/*|scripts/*|requirements-dev.txt)
            ;;
          *)
            exit 1
            ;;
        esac
      done

      if [[ ! "$COMBINED_QUEUE_CAP" =~ ^([1-9]|10)$ ]]; then
        exit 1
      fi

      NCR_COUNT="$(
        gh search issues \
          --repo 'n1ywb-1/ucblogo-copilot' \
          --state open \
          --label ncr \
          --json number,title,body,labels --limit 100 |
          jq '[.[] | select((.title | test("^\\[NCR\\] NCR-[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{3}: .+$")) and (((.body // "") | startswith("<!-- ucblogo-ncr-v1 -->"))))] | length'
      )"
      PR_COUNT="$(
        gh pr list \
          --repo 'n1ywb-1/ucblogo-copilot' \
          --state open \
          --draft \
          --json headRefName --limit 100 |
          jq '[.[] | select(.headRefName | test("^(copilot/(ca-|PR[0-9]{4}-)|ca/)"))] | length'
      )"
      if (( NCR_COUNT + PR_COUNT >= COMBINED_QUEUE_CAP)); then
        exit 1
      fi

      if [[ ! "$NCR_ISSUE_NUMBER" =~ ^[1-9][0-9]*$ ]]; then
        exit 1
      fi
      ISSUE_JSON="$(
        gh issue view "$NCR_ISSUE_NUMBER" \
          --repo 'n1ywb-1/ucblogo-copilot' \
          --json state,labels,title,body
      )"
      printf '%s\n' "$ISSUE_JSON" |
        jq -e '
          (.state == "OPEN")
          and ([.labels[].name] | index("ncr") != null)
          and (.title | test("^\\[NCR\\] NCR-[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{3}: .+$"))
          and ((.body // "") | startswith("<!-- ucblogo-ncr-v1 -->"))
        ' >/dev/null
    shell: bash
timeout-minutes: 30
tools:
  bash:
    - "git cat-file *"
    - "git ls-files *"
    - "git merge-base *"
    - "git rev-list *"
    - "git rev-parse *"
    - "git status *"
    - "git diff *"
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
- Canonical NCR issue number: `${{ inputs.ncr_issue_number }}`
- Combined queue cap: `${{ inputs.combined_queue_cap }}`
- The enforced safe-output allowlist is limited to `.github/agents/**`,
  `.github/instructions/**`, `.github/skills/**`, `.github/workflows/**`,
  `docs/plans/**`, `docs/quality/**`, `scripts/**`, and
  `requirements-dev.txt`.

## Mandatory Preflight

Before any edit or command:

1. The trusted workflow checkout already resolved `${{ inputs.base_sha }}` and
   checked it out before the credential-free agent sandbox started. Use only
   local read-only commands to verify `git rev-parse HEAD` equals
   `${{ inputs.base_sha }}`, `git cat-file` resolves the exact commit, and
   `git rev-parse --verify refs/remotes/origin/${{ inputs.base_branch }}^{commit}`
   resolves the requested branch lineage. Then prove the approved SHA is an
   ancestor with
   `git merge-base --is-ancestor ${{ inputs.base_sha }}
   refs/remotes/origin/${{ inputs.base_branch }}`. Do not use a local `main`
   branch. Do not fetch, checkout, commit, or merge; leave `HEAD` exactly at
   the approved base SHA.
2. Confirm `ucblogo-code/**` is excluded without entering or initializing it.
   `git ls-files --stage -- ucblogo-code` may inspect only its gitlink index
   entry; do not run `git submodule`.
3. Verify the active task, allowed files, excluded files, and edit/PR
   permissions.
4. Load the Task Preflight Card, Scope Guard Card, correction/retry,
   Evidence Identity, NCR, reviewer gateway, and Upstream Maintainer Brief
   policies from the shared orchestration contract.
5. Stop with no safe output if any identity, scope, or permission is ambiguous.
6. Report repository identity/path, dirty state, target artifacts, exact
   task/stage/revision, allowed/excluded files, and edit/commit/push/PR
   permissions as the canonical Task Preflight Card.

## NCR Issue Intake

- Require `ncr_issue_number` as an exact positive integer. Before any edit
  or safe output, fetch that issue and verify repository
  `n1ywb-1/ucblogo-copilot`, open state, label `ncr`, title prefix `[NCR]`,
  and body marker `<!-- ucblogo-ncr-v1 -->`.
- Stop with no issue or PR if the number is missing or closed, the repository
  is not `n1ywb-1/ucblogo-copilot`, or the issue is mislabeled, malformed,
  ordinary, or non-canonical. Never infer an NCR from issue title text alone.
- Search open issues only with
  `repo:n1ywb-1/ucblogo-copilot is:issue is:open label:ncr`. Ignore ordinary
  or malformed issues. Deduplicate only exact NCR IDs, never by approximate
  symptom text.

## Issue and PR Output Contract

- Parse `combined_queue_cap` as an integer; default to 10 and accept only a
  downward configuration from 10 in the inclusive range 1 through 10. Invalid
  values stop with no safe output. Count open draft PRs generated by this queue
  plus open issues labeled `ncr`. Stop all issue and PR creation at the cap.
- For a small, bounded, implementable host-only defect, create at most one
  draft PR and no issue for that defect.
- For a large or uncertain NCR, create at most one canonical NCR issue and no
  PR. Issue creation and PR creation are mutually exclusive for the same defect.
- An emitted issue title is
  `[NCR] NCR-YYYY-MM-DD-NNN: <symptom>`; because the safe output adds
  `title-prefix: "[NCR] "`, emit the remaining title
  `NCR-YYYY-MM-DD-NNN: <symptom>` only.
- The issue body starts with `<!-- ucblogo-ncr-v1 -->` and is the forward NCR
  authority. Include:
  exact repository, worktree, and branch; UTC timestamp; detector/role,
  task, and stage; exact artifact/revision; evidence; severity and impact;
  containment; proposed correction, owner, and allowed scope; target checks;
  resolution/revision; validation; residual risk; NCR state; and human
  approval state. Do not append or update a consolidated Markdown register.
- Deduplicate the issue by exact NCR ID. Never act on ordinary or malformed
  issues, and never create a fallback issue for PR creation.

## Work Boundary

- Make the smallest test-first corrective change that satisfies the exact task.
- Use isolated task packets and retain the worker/reviewer separation required
  by repository policy.
- Do not edit protected instructions, historical QA/report records, generated
  Web artifacts, or `ucblogo-code/**`.
- Do not weaken tests, broaden scope, merge, deploy, or rewrite history.
- The manual pilot may create at most one canonical NCR issue for work that is
  too large for one small PR and no PR for that same defect.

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

For an explicitly no-change smoke/health task that has no defect requiring a
patch, call `noop` exactly once as the terminal safe output after all required
checks. Include the exact base SHA, canonical NCR issue number, preflight
evidence, and confirmation that no files, PR, or issue were created.

If the task is blocked, produce no pull request. Report the exact blocker,
evidence, and next required human action in the workflow result.

<!-- Co-authored by GitHub Copilot. Scope: manual cloud corrective-action workflow pilot. -->
