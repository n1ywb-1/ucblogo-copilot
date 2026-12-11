# Plan: PR-Review Capability Preflight

> **Status:** Plan draft; not approved
>
> **Scope:** Host-only policy and read-only Python preflight tooling for
> [ECR 55](https://github.com/n1ywb-1/ucblogo-copilot/issues/55).
> Source-repository implementation and PR publication are excluded.

## Task Preflight Card

- Repository identity: `n1ywb-1/ucblogo-copilot`
- Repository path: `/home/jeff/ucblogo-copilot`
- Worktree path: `/home/jeff/ucblogo-copilot`
- Branch: `copilot/evidence-identity-capture`
- Exact base SHA: `d2d7a13a8631e6bf580f3bc80fc5e9c053bd5046`
- Dirty state: live exact snapshot:
  - staged modifications: `scripts/captureevidence.py` and
    `scripts/testcaptureevidence.py`
  - unstaged submodule gitlink change: `M ucblogo-code`
  - existing deleted tracked Python bytecode files:
    `scripts/__pycache__/ci-test-stats.cpython-312.pyc`,
    `scripts/__pycache__/copilot_accounting.cpython-312.pyc`, and
    `scripts/__pycache__/report-agent-usage.cpython-312.pyc`
  - unrelated untracked worktrees and `gerrit-mcp-server/`
  - untracked Python bytecode and `gerrit-mcp-server/` evidence
  - the Plan checkpoint is committed at `3e2b7c2`, while later working-draft
    modifications remain outside implementation scope
- Target artifact: this Plan only; a later Test Plan is future scope
- Allowed files in implementation: policy and agent files, one Python helper,
  one Python test module, the re-entry plan, and directly related tests/docs
- Excluded files: `ucblogo-code`, source/C/Makefile/fixture/build files,
  historical evidence, GitHub issue/PR state, generated artifacts, unrelated
  workflow-run evidence, and unrelated untracked work
- Edit permission: not granted by this Plan
- Commit permission: not granted by this Plan
- Push permission: not granted
- PR permission: not granted
- Required skills/instructions: development orchestration, Python PEP 8,
  Markdown formatting
- Current stage/revision: Plan draft at stage checkpoint
  `d2d7a13a8631e6bf580f3bc80fc5e9c053bd5046`
- Verification evidence: approved Research report
  `docs/research/pr-review-capability-preflight-2026-12-11.md`, SHA-256
  `d6bf6a48dfb7b7c38a8435b95078f2190282f17621b1c6a9618556ebbaec9aa6`

## Scope Guard Card

- Active scope: Plan for a host-only policy and read-only preflight helper
- Active/historical evidence:
  - Active: ECR 55, NCR 19, approved Research report, and this Plan
  - Historical: older PR 4 evidence, Phase 1 handoffs, prior plans and comments
- Allowed files:
  - `.github/workflows/development-orchestration.md`
  - `.github/agents/development-orchestrator.agent.md`
  - `.github/agents/development-reviewer.agent.md`
  - `.github/agents/development-qa.agent.md`
  - `.github/agents/development-lead.agent.md`
  - `.github/agents/development-worker.agent.md`
  - `.github/agents/corrective-action.agent.md`
  - `.github/agents/agent-faq.md`
  - `docs/plans/pr-review-workflow-reentry-improvement.md`
  - `scripts/prreviewpreflight.py`
  - `scripts/testprreviewpreflight.py`
  - future `docs/plans/pr-review-capability-preflight-test-plan.md`
  - directly related formal workflow/QA handoff records
- Excluded files:
  - `ucblogo-code/**`
  - source, C, Makefile, fixtures, build output, and generated Web/WASM
    artifacts
  - historical evidence and workflow records not directly required for this
    change
  - GitHub issue/PR mutation data
- Protected files/hunks:
  - existing NCR/ECR/approval records
  - existing `retrocheck.py` behavior
  - existing source, build, and Logo grader behavior
- Stop conditions:
  - stale or conflicting repository/branch/HEAD evidence
  - source-repository or PR-mutation authority without a separate approval
  - protected-hunk drift
  - missing independent Plan QA or human approval
  - implementation-stage authority before `ecr-ready`
- Human approval boundaries:
  - this Plan requires Plan-stage approval only
  - Test Plan, implementation, commit, push, PR, merge, deployment, and NCR
    closure remain separate approvals
- Expected staged-diff shape:
  - policy/agent documentation changes
  - one read-only Python helper
  - one focused unittest module
  - re-entry documentation and directly related test/QA records

## Evidence Identity Card

- Repository identity: `n1ywb-1/ucblogo-copilot`
- Worktree path: `/home/jeff/ucblogo-copilot`
- Branch: `copilot/evidence-identity-capture`
- Exact artifact: `docs/plans/pr-review-capability-preflight-plan.md`
- Submitted Plan commit chain:
  - local mixed commit: `d5e173b6d2f76c523d19bc0c6c7db5c9b978f816`
  - Plan-only revision commit: `286a5962cc9b995f80465f4c602e7b654e1074b8`
  - Plan-only identity commit: `1424eb7b79107168bcbf19d72299a7406febb0f4`
  - live mixed repair commit: `24b136b74fb8922c0a81f735213d9a643a5c7a43`
  - Plan-only repair commit: `3e2b7c25f64c6b44b78d95dfcaf48b0497879b86`
  - Plan/Test Plan stage commit: `d2d7a13a8631e6bf580f3bc80fc5e9c053bd5046`
- Committed Plan blob at revision `3e2b7c2`:
  `436f65167ee59c7757a2698d72d32ddd9b40cd78`
- Target scope: Plan stage for ECR 55, host-only policy and helper
- Target revision: stage checkpoint
  `d2d7a13a8631e6bf580f3bc80fc5e9c053bd5046`; exact submitted artifact
  hash is captured by Plan/Test-Plan QA
- Commands/results:
  - `git rev-parse HEAD` returned stage checkpoint
    `d2d7a13a8631e6bf580f3bc80fc5e9c053bd5046`
  - `git status --porcelain=v1 -uall` documented the live dirty state
  - `git show --name-status d5e173b` documented the exact mixed commit scope
  - `sha256sum` verified the live Plan artifact
  - Research artifact SHA-256 verified as
    `d6bf6a48dfb7b7c38a8435b95078f2190282f17621b1c6a9618556ebbaec9aa6`
  - live ECR 55 and NCR 19 metadata remain open and pending implementation
- Linked scope defect: [NCR 57](https://github.com/n1ywb-1/ucblogo-copilot/issues/57)
- Checker/role: Development Orchestrator
- Verdict: Plan draft; independent revision-bound QA refresh required
- Approval state: Plan stage not yet approved
- Linked NCR: [NCR 19](https://github.com/n1ywb-1/ucblogo-copilot/issues/19)
- Timestamp: `2026-12-11T03:47:15Z`

## Local Commit-Scope Containment

Commit `d5e173b6d2f76c523d19bc0c6c7db5c9b978f816` contains both this Plan
and five pre-existing evidence-capture files:

- `docs/plans/reusable-evidence-identity-capture-plan.md`
- `docs/plans/reusable-evidence-identity-capture-test-plan.md`
- `docs/templates/evidence-identity-card.md`
- `scripts/captureevidence.py`
- `scripts/testcaptureevidence.py`

Commit `24b136b74fb8922c0a81f735213d9a643a5c7a43` also repeated the
three-file scope defect:

- `docs/plans/pr-review-capability-preflight-plan.md`
- `scripts/captureevidence.py`
- `scripts/testcaptureevidence.py`

The maintainer approved retaining the commit and documenting its scope. This
Plan does not seek to amend, rebase, push, or rewrite the commit. The exact
scope defect is recorded in [NCR 57](https://github.com/n1ywb-1/ucblogo-copilot/issues/57).

## Objective

Prevent API review capability from being conflated with local source-edit
capability. The correction shall retain exact repository, PR, branch, head,
base, submodule, worktree, and permission identities in direct assignments and
return deterministic PASS/BLOCKED dispositions.

The implementation should preserve read-only GitHub PR review when a source
submodule is absent or uninitialized, while blocking source-edit packets until
the exact local worktree and edit state are verified.

## Problem Statement

NCR 19 describes a real false blocker: GitHub API metadata remained readable,
but a missing local submodule was incorrectly inferred to block the API
review. It also shows that internal phase identity and repository PR number
must remain separate.

The current canonical preflight has repository, worktree, branch, base, dirty
state, and permission fields, but it lacks API-read state, PR identity,
head/base identity, submodule initialization state, and a separate local-edit
capability. Prose alone can repeat the NCR 19 defect.

## Proposed Decision

Use both policy and a read-only deterministic helper.

1. Extend the canonical Task Preflight Card and propagate the fields through
   Orchestrator, Reviewer, QA, Lead, Worker, and Corrective Action prompts.
2. Add `scripts/prreviewpreflight.py` for synthetic and live read-only
   capability snapshots.
3. Add `scripts/testprreviewpreflight.py` for deterministic unittest coverage.
4. Reuse the existing re-entry and Evidence Identity concepts.
5. Leave `retrocheck.py` unchanged.
6. Leave `ucblogo-code`, PR mutation, source behavior, and publication tooling
   untouched.

The policy-only minimum is not sufficient for the target NCR because the
existing class of defect can recur in an unchecked handoff. The helper is
small, read-only, standard-library-only, and does not initialize or mutate
submodules.

## Recommended Schema

The validator should consume explicit input or a read-only verified snapshot
and emit canonical JSON plus a human-readable disposition.

Required identity fields:

- `task_id`
- `internal_phase_id`
- `stage`
- `packet_type`
- `mode`: `api_read_review`, `source_edit`, `host_edit`, or `hybrid`
- exact repository `owner/name`
- repository PR number
- PR URL and state/disposition
- 40-character head SHA
- head ref and head repository/fork
- 40-character base SHA
- base ref
- API read verification status and UTC timestamp
- PR read/mutation permissions
- submodule path, `.gitmodules` state, and initialized state
- index gitlink and HEAD gitlink values
- submodule branch, HEAD, and dirty state
- host worktree path, branch, HEAD, and dirty state
- local edit availability, permission, and reason
- edit, commit, push, and PR mutation permissions
- linked NCR or `N/A`
- UTC timestamp and exact verifier command/result

Internal phase identity and repository PR number shall remain separate fields.

## Pass/Block Contract

| Scenario | API read | Local edit | Disposition |
| --- | --- | --- | --- |
| PR readable; submodule missing or uninitialized | Verified | false/not applicable | PASS for API-only review |
| Local source-edit packet; submodule missing | May be verified | false | BLOCKED |
| Host-only edit; submodule missing | Not required | Verified | PASS for host-only edit |
| Exact repository/PR/ref/head verified | Verified | Depends on mode | PASS |
| PR/head stale or repository mismatch | Stale/missing | Not relevant | BLOCKED |
| API 401/403/timeout/unavailable | Not verified | Not relevant | BLOCKED |
| Exact source-edit worktree clean and initialized | Not required | Verified | PASS |
| Submodule gitlink mismatch or dirty state outside guard | Not relevant | false/not exact | BLOCKED for source edit |
| Force-pushed PR; old head supplied | Stale | Not relevant | BLOCKED until refreshed |
| Merged PR; exact historical head supplied | Verified | Not required | PASS historical review only |

Missing API evidence is fail-closed for exact PR review. Missing submodule
evidence is fail-open only for API-only review or host-only edit.

## Implementation Surface

### Policy surfaces

The Plan and Test Plan must require an exact capability packet in:

- `.github/workflows/development-orchestration.md`
- `.github/agents/development-orchestrator.agent.md`
- `.github/agents/development-reviewer.agent.md`
- `.github/agents/development-qa.agent.md`
- `.github/agents/development-lead.agent.md`
- `.github/agents/development-worker.agent.md`
- `.github/agents/corrective-action.agent.md`
- `.github/agents/agent-faq.md`

The implementation shall not change `.github/copilot-instructions.md`,
historical evidence, `ucblogo-code`, or source/build behavior.

### Helper

Add:

- `scripts/prreviewpreflight.py`
- `scripts/testprreviewpreflight.py`

The helper shall:

- be Python 3.12-compatible and standard-library-only
- accept verified snapshot input and optional read-only live API payload
- invoke Git only with argument arrays and no shell
- emit canonical JSON and PASS/BLOCKED human output
- reject stale, missing, ambiguous, or mismatched identity
- perform no network mutation, fetch, checkout, submodule initialization,
  file edit, branch switch, commit, push, or PR mutation

The helper shall not extend `retrocheck.py`. It shall be covered by existing
Python unittest and strict-mypy tooling.

### Documentation

Update:

- `docs/plans/pr-review-workflow-reentry-improvement.md`
- future Test Plan
- directly related QA/workflow evidence

The implementation shall not rewrite historical NCR/ECR/retrospective records.

## Parallel Implementation Map

Five worker-ready paths are separable after the Plan and Test Plan are approved.
All implementation packets require isolated task worktrees, exact base SHA
verification, one owner, and an explicit `APPLIED` reviewer gateway before
integration. No packet grants commit, push, or PR authority.

Execution waves:

- Wave 1: P1 and P3 may run in parallel.
- Wave 2: P2 starts after P1; P4 starts after P3 red.
- Wave 3: P4 green/refactor and P2 independent review stabilize.
- Wave 4: P5 starts only after P1/P2/P4 vocabulary is stable.
- Wave 5: Integration, fresh independent Code Review, aggregate QA, and human
  approval are serial.

The P3-to-P4 red-to-green dependency is the implementation critical path.
P1 and P2 are prerequisites for P5; P5 must not run ahead of P1/P2/P4
stabilization. P1/P3 are the initial parallel opportunities. P4 and P2 can
run in separate worktrees, but P5 waits for both.

### Packet P1: Policy card

- Task ID: `ECR55-P1`
- Owner: Development Worker
- Worktree: `.worktrees/ecr55-p1-policy-card`
- Review owner: fresh Development Reviewer
- Commit owner: Development Lead
- Allowed files:
  `.github/workflows/development-orchestration.md`,
  `.github/agents/development-orchestrator.agent.md`,
  `.github/agents/development-lead.agent.md`
- Prerequisite: approved Plan and Test Plan
- Output: canonical capability fields and blocked/pass rules
- Focused check: policy text assertions and Markdown formatting
- Integration owner: Development Lead
- Wave: 1

### Packet P2: Review and QA roles

- Task ID: `ECR55-P2`
- Owner: Development Worker
- Worktree: `.worktrees/ecr55-p2-role-policy`
- Review owner: fresh Development Reviewer
- Commit owner: Development Lead
- Allowed files:
  `.github/agents/development-reviewer.agent.md`,
  `.github/agents/development-qa.agent.md`
- Prerequisite: P1 policy vocabulary
- Output: reviewer/QA packet requirements and stale-identity rejection
- Focused check: role prompt static checks and reviewer/QA sample scenarios
- Integration owner: Development Lead
- Wave: 2

### Packet P3: Helper tests

- Task ID: `ECR55-P3`
- Owner: Development Worker
- Worktree: `.worktrees/ecr55-p3-helper-tests`
- Review owner: fresh Development Reviewer
- Commit owner: Development Lead
- Allowed files: `scripts/testprreviewpreflight.py`
- Prerequisite: approved Test Plan
- Output: intended-red tests for identity, API, submodule, stale, and mutation
  negative cases
- Focused check: unittest expected-red result
- Integration owner: Development Lead
- Wave: 1

### Packet P4: Helper implementation

- Task ID: `ECR55-P4`
- Owner: Development Worker
- Worktree: `.worktrees/ecr55-p4-helper`
- Review owner: fresh Development Reviewer
- Commit owner: Development Lead
- Allowed file: `scripts/prreviewpreflight.py`
- Prerequisite: P3 red tests
- Output: read-only schema, validation, and PASS/BLOCKED result
- Focused check: unittest green, strict mypy, PEP 8, `git diff --check`
- Integration owner: Development Lead
- Wave: 2-3

### Packet P5: Supporting documentation

- Task ID: `ECR55-P5`
- Owner: Development Worker
- Worktree: `.worktrees/ecr55-p5-supporting-docs`
- Review owner: fresh Development Reviewer
- Commit owner: Development Lead
- Allowed files:
  `.github/agents/development-worker.agent.md`,
  `.github/agents/corrective-action.agent.md`,
  `.github/agents/agent-faq.md`,
  `docs/plans/pr-review-workflow-reentry-improvement.md`
- Prerequisite: P1-P4 stable vocabulary
- Output: consistent re-entry and role guidance
- Focused check: link resolution, Markdown formatting, policy consistency
- Integration owner: Development Lead
- Wave: 4

Integration and final independent Code Review/QA are serial after all packets
are applied.

This map is serial on P3-to-P4 TDD because production behavior must follow
intended-red tests. P1-to-P2 and P3-to-P4 do not justify a monolithic
implementation; P2/P5 run in separate files and should remain independent.

Serial-only justification:

- P2 depends on P1's canonical capability vocabulary.
- P4 depends on P3's intended-red evidence.
- P5 depends on P1/P2/P4 stability.
- Integration depends on every packet's exact `APPLIED` diff.
- Fresh independent Code Review depends on the integrated diff.
- Aggregate QA depends on fresh review and final commit range evidence.

## Dependencies

1. Plan approval
2. Test Plan approval
3. P1/P3 red-phase work
4. P2/P5 policy propagation
5. P4 helper implementation
6. Integration diff inspection
7. Fresh independent Code Review
8. Aggregate QA
9. Human implementation approval and `ecr-ready`

P1/P3 are the critical-path start. P4 is on the implementation critical path;
P2/P5 should not change P1/P4 acceptance surfaces without returning to Plan.

## Test Plan Inputs

The future Test Plan shall cover:

- readable PR plus missing submodule
- local-edit packet plus missing submodule
- host-only edit plus missing submodule
- exact repository/PR/ref/head match
- stale/wrong repository/PR/ref/head
- API 401/403/timeout/unavailable
- exact initialized source worktree
- uninitialized/missing worktree
- submodule HEAD/gitlink mismatch
- dirty submodule outside guard
- force-pushed PR
- merged PR historical review
- internal phase vs repository PR number separation
- no mutation or network side effect
- strict mypy and unittest
- Markdown link and whitespace checks

## Acceptance Criteria

1. Every direct review/edit assignment has separate API and local-edit fields.
2. Missing API evidence blocks exact PR review.
3. Missing submodule passes API-only and host-only work, but blocks source edit.
4. Stale or mismatched repository/PR/ref/head returns BLOCKED.
5. Exact source-edit work requires exact worktree/gitlink/branch/HEAD/dirty state.
6. Unit tests cover all pass/block matrix rows.
7. The helper performs no Git or GitHub mutation.
8. Strict mypy, unittest, PEP 8, whitespace, and diff checks pass.
9. Independent Reviewer and aggregate QA pass the exact final revision.
10. No `ucblogo-code`, PR, push, merge, deployment, or source behavior changes.

## Residual Risks

- Policy-only drift can recur if role prompts are not kept aligned.
- A live API snapshot can become stale after force-push or merge.
- Public API access does not prove private-repository access.
- A local worktree can exist without exact edit authority.
- The helper may require a future live-provider boundary that exceeds
  synthetic/unit scope.

## Rollback

- Plan-only correction: no implementation rollback is required; revert or
  supersede this Plan with a revision-bound human-approved update.
- Policy/helper implementation: preserve the pre-change commit or exact base,
  stop further integration, and revert only the exact in-scope commit/range
  through a separate approved task. Do not rebase or rewrite shared history.
- Failed packet: discard or preserve the isolated task worktree according to
  the packet owner, leave the active integration worktree unchanged, and
  return the defect to the responsible stage.
- Stale API evidence: invalidate the exact snapshot and rerun only the
  read-only API/capability check; do not substitute an earlier PR head.
- Scope drift or protected-hunk change: stop affected work, route the defect
  through an NCR, and do not normalize the unrelated change.

## Upstream Maintainer Brief

- **Useful behavior:** PR review can proceed without a local source submodule,
  while source-edit work remains explicitly blocked.
- **Why welcome:** this prevents false review blockers and keeps exact PR/base/
  head identity machine-verifiable without touching Logo source.
- **Scope:** host policy, one read-only Python preflight helper, focused tests,
  and re-entry documentation.
- **Compatibility:** no C, Makefile, fixture, build, WASM, or Logo behavior
  changes; existing API and source-edit workflows remain distinct.
- **Regression evidence:** focused unittest, strict mypy, PEP 8, link, and
  policy-consistency checks; final residual risk remains stale live API data
  and private-repository permission boundaries.

## Approval Status

This document is a **Plan draft**. It does not authorize implementation,
Test Plan creation, commit, push, PR creation, PR mutation, merge, deployment,
NCR closure, or history changes.
