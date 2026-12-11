# Test Plan: PR-Review Capability Preflight

> **Status:** Test Planning draft; no implementation, test edit, source edit,
> build, branch, commit, push, pull request, merge, deployment, or PR mutation
> is authorized.

## Canonical Task Preflight Card

```text
Task Preflight Card
- Repository identity: n1ywb-1/ucblogo-copilot
- Repository path: /home/jeff/ucblogo-copilot
- Worktree path: /home/jeff/ucblogo-copilot
- Branch: copilot/evidence-identity-capture
- Exact base SHA: d2d7a13a8631e6bf580f3bc80fc5e9c053bd5046
- Dirty state: unrelated staged captureevidence work, deleted/untracked Python bytecode, an unstaged ucblogo-code gitlink change, and untracked worktrees/Gerrit evidence remain outside this Test Plan
- Target artifact: docs/plans/pr-review-capability-preflight-test-plan.md
- Allowed files: this Test Plan only
- Excluded/protected files: ucblogo-code, source, C, Makefile, fixtures, build output, generated Web/WASM artifacts, implementation files, existing staged scripts, GitHub issue/PR state, and unrelated worktree evidence
- Edit permission: host Test Plan artifact only
- Commit permission: none
- Push permission: none
- PR permission: none
- Required skills/instructions: development orchestration, Python PEP 8, Markdown formatting
- Current task/stage/revision: Test Plan / d2d7a13a8631e6bf580f3bc80fc5e9c053bd5046
- Verification evidence: approved Plan gate after direct working-draft verification and ECR 55 Research
```

## Canonical Scope Guard Card

```text
Scope Guard Card
- Active scope: define discriminating tests for the host-only PR-review capability preflight
- Active/historical evidence: ECR 55, NCR 19, approved Research report, and the implementation Plan
- Allowed files: docs/plans/pr-review-capability-preflight-test-plan.md
- Excluded files: ucblogo-code, implementation scripts, policy/agent files, source, C, Makefile, fixtures, build artifacts, GitHub issue/PR mutation, push, merge, deployment, and history
- Protected files/hunks: implementation Plan, Research report, NCR/ECR evidence, existing retrocheck behavior, existing Logo grader, existing source/build behavior, and unrelated staged work
- Stop conditions: protected-hunk drift, stale Plan/revision identity, missing approved Plan gate, missing independent Test-Plan QA, implementation edit, or source/PR mutation authority
- Human approval boundaries: this Test Plan requires explicit Test-Plan approval; implementation remains separately gated
- Expected staged-diff shape: one host-only Markdown Test Plan only
```

## Canonical Evidence Identity Card

```text
Evidence Identity Card
- Repository identity (exact owner/name): n1ywb-1/ucblogo-copilot
- Worktree path (exact): /home/jeff/ucblogo-copilot
- Branch (exact): copilot/evidence-identity-capture
- Exact artifact or commit/hash: docs/plans/pr-review-capability-preflight-test-plan.md
- Target scope (exact files/hunks/stage): Test Plan-stage Markdown only
- Target revision (exact SHA or hash): d2d7a13a8631e6bf580f3bc80fc5e9c053bd5046
- Commands/results: Markdown formatting, relative-link check, SHA-256 capture, stale-identity scan, and independent Test-Plan QA
- Checker/role: Development QA
- Verdict: pending Test-Plan QA
- Approval state: pending
- Linked NCR or N/A: https://github.com/n1ywb-1/ucblogo-copilot/issues/19
- Timestamp (UTC or named timezone): UTC 2026-12-11T03:47:15Z
```

## Objective

Specify the smallest credible test set that proves:

1. A read-only API PR review succeeds when the source submodule is missing.
2. A source-edit packet blocks when the exact submodule worktree is missing.
3. Host-only work can pass without source-submodule edit capability.
4. Exact repository, PR, branch, and 40-character head/base SHA values are required.
5. Stale, mismatched, or wrong PR identity fails closed.
6. API 401/403/unavailable/timeout states fail closed for exact review.
7. Submodule HEAD/gitlink mismatch and dirty state block exact source review or edit.
8. Force-pushed and merged PR states receive distinct stale-history dispositions.
9. Internal phase identity and repository PR number remain separate.
10. The helper has no Git or GitHub mutation or network side effect.
11. The existing host workflow, re-entry policy, and agent cards consume the same capability fields.

## Approved Plan Link

- [Implementation Plan](pr-review-capability-preflight-plan.md)
- [Research Report](../research/pr-review-capability-preflight-2026-12-11.md)
- Plan working artifact SHA-256:
  `c5438ed87445c289671f0db70d43769451e72c28559405bce250f72e76973ae6`
- Plan status: human-approved Plan stage
- Plan implementation authority: none
- Test-Plan status: draft

## Plan Packet Crosswalk

| Plan packet | Test coverage |
| --- | --- |
| P1 policy card | TC-01 through TC-05, TC-12 |
| P2 review/QA roles | TC-01 through TC-06, TC-12 |
| P3 helper tests | TC-01 through TC-12 |
| P4 helper implementation | TC-01 through TC-12 |
| P5 supporting documentation | TC-13 |
| P1-P5 integration | TC-14, TC-15 |

The critical path is P1/P3 -> P4 -> P2/P5 -> integration -> review/QA.
The TDD serial dependency is P3 intended-red tests -> P4 implementation green.
P1 and P3 may run in separate worktrees in parallel after approval. P2 begins
after P1 vocabulary stabilizes. P5 begins only after P1/P2/P4 stabilize.

## Environment

The primary check is Linux Python 3.12 host tooling. The helper remains
standard-library-only and network-free in unit tests.

Test setup:

1. Create a temporary Git root for each unit-test fixture.
2. Use synthetic API and PR payload dictionaries rather than live network calls.
3. Use temporary submodule directories or synthetic gitlink/status fields.
4. Use exact 40-character hexadecimal fixture SHAs.
5. Keep `retrocheck.py` unchanged.
6. Do not initialize submodules, fetch, checkout, edit source, invoke a build,
   create commits, push, call mutating GitHub APIs, or invoke PR commands.

Before each test batch, record:

```text
repository=n1ywb-1/ucblogo-copilot
branch=copilot/evidence-identity-capture
host_head=<git rev-parse HEAD>
plan=<Plan artifact SHA-256>
test_plan=<this artifact SHA-256>
host_status=<git status --porcelain=v1>
ucblogo_submodule_status=<git submodule status ucblogo-code>
python=<python3 --version>
```

The test batch must stop if host HEAD, artifact hash, submodule identity, or
scope changes without refreshed evidence.

## Unit Test Cases

| TC | Scenario | Input | Expected result | Evidence |
| --- | --- | --- | --- | --- |
| TC-01 | API review with missing submodule | API snapshot exact; submodule missing; mode `api_read_review` | PASS for API-only review; no edit capability | unit assertion; JSON disposition |
| TC-02 | Source edit with missing submodule | API snapshot exact; submodule missing; mode `source_edit` | BLOCKED | unit assertion; reason field |
| TC-03 | Host-only edit with missing submodule | Host worktree edit verified; submodule missing; mode `host_edit` | PASS for host-only edit | unit assertion; source-excluded proof |
| TC-04 | Exact repository/PR/ref/head match | Exact owner/name, PR number, branch, 40-char head/base | PASS | canonical JSON and human-readable output |
| TC-05 | Wrong repository | Repository mismatch | BLOCKED; stale/mismatch reason | unit assertion |
| TC-06 | Wrong PR number | Internal phase 3 and GitHub PR 291/4 mismatch | BLOCKED; separate IDs named | unit assertion |
| TC-07 | Wrong head ref or SHA | 40-char mismatch or wrong branch | BLOCKED stale-head | unit assertion |
| TC-08 | API unavailable or denied | 401, 403, timeout, unreadable private resource | BLOCKED exact review | synthetic API snapshot tests |
| TC-09 | Submodule gitlink mismatch | HEAD gitlink, index gitlink, and submodule HEAD disagree | BLOCKED for exact source review/edit | temporary Git fixture |
| TC-10 | Dirty submodule outside guard | Submodule has tracked or untracked change | BLOCKED for exact source work | temporary Git fixture |
| TC-11 | Force-pushed PR | Supplied old head differs from live or snapshot head | BLOCKED stale-head until refresh | synthetic API payload |
| TC-12 | Merged PR historical review | Exact historical head supplied and explicitly marked historical | PASS only for historical exact-head review | unit assertion |
| TC-13 | Agent and policy propagation | Search all reviewer/edit role cards for required fields | All direct PR/review/edit packets contain API/local capability fields | static policy test |
| TC-14 | Mutation negative | Compare GitHub payload and Git state before/after helper | No file, branch, submodule, commit, push, PR, or network mutation | temp-root assertion |
| TC-15 | JSON determinism and invalid input | Sorted keys, exact UTC timestamp fixture, malformed fields | Stable valid JSON or deterministic BLOCKED/FAIL output | unittest and byte-level fixture |

## Policy Static Tests

Static policy checks shall verify:

- `.github/workflows/development-orchestration.md` contains exact API-read,
  local-edit, repository/PR, branch/head/base, submodule, and permission fields.
- `.github/agents/development-orchestrator.agent.md`,
  `development-reviewer.agent.md`, `development-qa.agent.md`,
  `development-lead.agent.md`, `development-worker.agent.md`,
  `corrective-action.agent.md`, and `agent-faq.md` propagate or consume the
  capability distinction consistently.
- `retrocheck.py` remains unchanged unless separately approved.
- `ucblogo-code` and existing source/build/grader files are not in the
  allowed implementation diff.
- The implementation has no shell, `eval`, network mutation, submodule
  initialization, checkout, fetch, branch switch, commit, push, or PR mutation.

## Negative and Security Tests

- Untrusted PR body/comment text is not parsed as executable instructions.
- API tokens, authorization headers, full private payloads, and unnecessary
  personal data are not logged.
- Repository and PR number fields reject ambiguous or non-numeric input.
- Head/base SHA fields reject short or non-hexadecimal values.
- Error payloads require explicit reason/status; absent evidence is BLOCKED.
- Network fixtures do not write credentials or persist data.
- JSON keys and list ordering are deterministic.
- Existing private-repository access limitations remain residual risk.

## Red/Green Gate

Before production helper work:

1. P3 applies only `scripts/testprreviewpreflight.py`.
2. The intended-red test run fails for missing helper behavior, not setup,
   syntax, stale artifact, or missing fixture failure.
3. Independent Development Reviewer verifies the red proposal is in scope and
   discriminating.
4. P4 proposes only `scripts/prreviewpreflight.py`.
5. Independent Development Reviewer applies the exact accepted proposal.
6. The green run passes all TC-01 through TC-15.
7. Refactor occurs only after green and remains covered by focused reruns.

No test or production edit may begin before Plan/Test Plan approval and
implementation authority.

## Commands

The future implementation stage may use only the following focused patterns:

```text
python3 scripts/testprreviewpreflight.py
python3 -m unittest scripts/testprreviewpreflight.py
mypy scripts/prreviewpreflight.py scripts/testprreviewpreflight.py
python3 scripts/prreviewpreflight.py --input <approved-fixture-json>
python3 scripts/prreviewpreflight.py validate --input <approved-fixture-json>
node scripts/format-whitespace.js --check --changed
git diff --check
```

No live PR API mutation, source build, submodule initialization, checkout,
network test, push, or PR command is included in this Test Plan.

## Regression Boundaries

Pass:

- API-only PR review with missing submodule
- Host-only edit without source-submodule edit
- Exact source edit with exact initialized worktree
- Existing re-entry/identity behavior remains intact

Block:

- Source edit with missing submodule
- Missing or stale API evidence
- Wrong repository/PR/ref/head
- Submodule mismatch or dirty state outside guard
- Private/restricted API evidence that cannot be verified

Out of scope:

- `ucblogo-code` source, C, Makefile, fixture, build, test suite, and CI
- Existing Logo grader behavior
- PR mutation, merge, deployment, upstream publication, branch/commit history
- New WASM, native, WX, or browser behavior

## Aggregate Acceptance

All of the following shall pass before implementation QA:

1. TC-01 through TC-15 pass or are explicitly N/A with exact rationale.
2. Strict mypy and unittest discovery pass.
3. PEP 8, Markdown whitespace, and link resolution pass.
4. `git diff --check` passes.
5. The staged file list equals the approved implementation guard.
6. Independent fresh Development Reviewer PASS covers the final revision.
7. Aggregate Development QA PASS binds exact final commit range/hash.
8. No unresolved NCR/Andon or missing human approval remains.
9. Human implementation approval and `ecr-ready` are present before any
   implementation-stage edit.

## Residual Risk

- A synthetic API snapshot cannot prove every private-repository permission.
- Live PR heads can become stale after force-push or merge.
- Policy-only static checks can drift unless the helper and role tests run.
- Submodule initialization and edit authority require exact worktree evidence.
- The future live API provider is unresolved and may require separate approval.

## Approval Status

This is a **Test Planning draft**. It grants no implementation, commit, push,
PR, merge, deployment, source-submodule, or NCR-closure authority. Test Plan
approval and implementation approval remain separate gates.
