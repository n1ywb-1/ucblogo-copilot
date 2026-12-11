# Research Findings: PR-Review Capability Preflight

**Status:** Complete
**Researched:** 2026-12-11 (UTC)
**Question:** Whether Task Preflight/review policy distinguishes GitHub API review access from local source-edit worktree availability, and the smallest bounded correction.
**Scope and assumptions:** Read-only host research for n1ywb-1/ucblogo-copilot ECR 55. No implementation, source edit, commit, push, PR mutation, merge, deployment, issue/comment mutation, or NCR closure was performed.

## Evidence Identity Card

- Repository: `n1ywb-1/ucblogo-copilot`
- Worktree: `/home/jeff/ucblogo-copilot`
- Branch: `main`
- Exact host HEAD: `76988973ada163d6da296d3fce92ba6f286bfe2f`
- Target scope: `host-only read-only PR-review capability preflight Research`
- Target revision: `76988973ada163d6da296d3fce92ba6f286bfe2f`
- Target artifact: `docs/research/pr-review-capability-preflight-2026-12-11.md`
- Linked ECR: [ECR 55](https://github.com/n1ywb-1/ucblogo-copilot/issues/55)
- Linked NCR: [NCR 19](https://github.com/n1ywb-1/ucblogo-copilot/issues/19)
- Commands/results:
  - `git rev-parse HEAD` returned `76988973ada163d6da296d3fce92ba6f286bfe2f`
  - `git submodule status` returned the initialized clean `ucblogo-code` gitlink at `1bdeb3013d0b514fb9ab9ce50ab6408b4dd9bc9a`
  - Live `gh` issue/PR reads verified ECR 55, NCR 19, and source PR 4 identity
- Research checker: Development Research Agent
- Independent review: PASS — `QA-2026-12-11-001`, UTC `2026-12-11T01:58:44Z`
- Canonical verdict: `PASS`
- UTC timestamp: `2026-12-11T01:58:44Z`
- Approval state: Research approved; implementation, push, PR, merge, deployment, and NCR closure pending
- Supersedes: None

## Key Findings

1. **The existing preflight does not currently separate API review capability from local edit capability.** [E3] The canonical card records repository, worktree, base SHA, dirty state, and permissions, but has no PR number, PR repository, head SHA, head branch, API-read status, or submodule capability fields.
2. **The repository already has exact-identity and stale-evidence mechanisms, but they are only partially reusable.** [E4][E8] Evidence Identity, Scope Guard, re-entry, and `retrocheck.py` cover exact revisions and PR event fields, yet none expresses a general API-review-versus-local-edit capability decision.
3. **A missing or uninitialized submodule does not imply missing GitHub API access.** [E2][E9] Git submodules distinguish `.gitmodules`/gitlink registration from initialized worktree availability. GitHub REST can expose public PR metadata independently of a local checkout.
4. **The smallest policy correction is to extend the canonical Task Preflight Card and propagate it to all review/edit roles.** This is the lowest-cost fix and can stop future misclassification.
5. **The smallest deterministic implementation is policy plus one read-only helper and one unittest module.** The existing `retrocheck.py` should remain domain-specific rather than be expanded into a general capability validator.
6. **For API-only review, missing submodule: PASS.** This requires live or verified PR metadata, exact repository/PR/branch/head, and an explicit read-only-review mode. It must not imply edit capability.
7. **For source-edit work, missing submodule: BLOCKED.** Initialization or checkout is a mutating action and is outside this preflight; it requires separate authority and exact worktree evidence.
8. **Stale or mismatched PR/head identity: BLOCKED.** Repository, PR number, branch, and 40-character head SHA must agree with live or explicitly supplied verified metadata.
9. **Live evidence currently contradicts the historical NCR snapshot.** [E2][E5] The NCR records source head `1a2e354...`, while live PR 4 currently identifies head `2a7d180...`, merged at merge commit `f00b9f2...`. This is evidence of why stale identity must be refreshed rather than inherited.

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | ECR 55 authorizes full-scope Research only; implementation, push, PR, merge, deployment, NCR closure, and source work are unapproved. | Documented fact | High; live issue body and comment. | [ECR 55](https://github.com/n1ywb-1/ucblogo-copilot/issues/55), 2026-12-11 UTC | Sets the exact research boundary. |
| E2 | NCR 19 recorded that API review remained readable while the source submodule worktree was absent, and proposed separate API, edit, phase identity, PR number, branch, head, submodule, and worktree fields. | Documented fact | High; live issue body. | [NCR 19](https://github.com/n1ywb-1/ucblogo-copilot/issues/19), 2026-12-06 UTC | Defines the defect and required correction. |
| E3 | The canonical Task Preflight Card does not contain API-read, PR identity, head-ref, PR-head SHA, submodule status, or separate local-edit/read-only-review capability fields. | Direct observation | High. | `.github/workflows/development-orchestration.md`, lines 7-31 | Primary policy gap. |
| E4 | The existing Evidence Identity Card requires exact repository/worktree/branch/artifact/SHA and makes stale mismatches BLOCKED. | Documented fact | High. | `.github/workflows/development-orchestration.md`, lines 66-94 | Reuse rather than create a second identity model. |
| E5 | Live PR 4 is merged and reports head `pr3-python-grader` at `2a7d1800e6ea5c7e81c62e9b066721de2c0b4aa7`, base `master` at `6393d4311da7c9e314f7d5db3721808e90890e11`, and merge commit `f00b9f2f9523c3354e845e123d04805595ac50dc`; NCR 19 records an older/different source head `1a2e35462b2087ae04852e1bdd6571293228186c`. | Direct observation | High; live REST and live GitHub JSON. | [Source PR 4](https://github.com/n1ywb-1/ucblogo-code/pull/4), 2026-12-11 UTC | Demonstrates stale historical PR identity risk. |
| E6 | Live host main is at `76988973ada163d6da296d3fce92ba6f286bfe2f`; `ucblogo-code` is tracked as gitlink `1bdeb3013d0b514fb9ab9ce50ab6408b4dd9bc9a`; submodule HEAD and the gitlink are equal, and submodule status is clean. | Direct observation | High; read-only Git inspection. | `/home/jeff/ucblogo-copilot`, 2026-12-11 UTC | Provides an exact live baseline, but not the historical missing-submodule case. |
| E7 | The re-entry policy freezes reviewed head, base, PR number, branch, remote, comment set, CI, and artifacts before new research; PR feedback starts normal re-entry rather than automatic Andon. | Documented fact | High. | [PR re-entry plan](docs/plans/pr-review-workflow-reentry-improvement.md), lines 121-158 | Provides a compatible PR lifecycle envelope. |
| E8 | `retrocheck.py` already parses exact PR number, head/ref, base SHA, and head SHA from pull-request event payloads and rejects incomplete identities. | Documented fact | High. | `scripts/retrocheck.py`, lines 668-692 and 884-920; `scripts/testretrocheck.py`, lines 519-665 | Reusable parsing/test conventions, but not a general capability model. |
| E9 | Git identifies submodules through a gitlink and `.gitmodules`, while `git submodule status` distinguishes initialized and mismatched worktrees. | Documented fact | High. | [Git submodules](https://git-scm.com/docs/gitsubmodules.html); [git submodule](https://git-scm.com/docs/git-submodule.html) | Establishes that submodule absence is a local-edit fact, not an API fact. |
| E10 | GitHub REST pull-request responses expose repository, PR number, state, head ref/SHA, base ref/SHA, and merge metadata. | Documented fact | High. | [GitHub pull requests API](https://docs.github.com/en/rest/pulls/pulls) | Defines authoritative API fields for exact review. |
| E11 | Existing Python CI installs Python 3.12, runs strict mypy across host Python, and runs unittest discovery under `scripts/`. | Documented fact | High. | `.github/workflows/python-tooling.yaml` | Supports a standard-library helper and unittest implementation. |
| E12 | No dedicated PR review capability preflight helper or test was found. | Direct observation | High; focused repository search. | `scripts/`, `tests/`, `.github/agents/`, `.github/workflows/` | Confirms a new small helper or policy-only test is needed. |

## Options and Trade-offs

### 1. Policy/card correction only

Benefits: smallest change; no runtime dependency; immediately usable across all agents; reuses existing Evidence Identity and Scope Guard cards.

Trade-offs: no machine enforcement; prose can drift; manual verification may remain nondeterministic.

Recommended minimum: update the canonical card and every role prompt that carries it.

### 2. Policy/card correction plus a read-only Python validator

Benefits: deterministically rejects missing or mismatched fields; reusable unit tests; no source/build mutation; matches existing Python tooling conventions.

Trade-offs: adds schema and maintenance surface; API access still must be represented by a snapshot or read-only provider.

Recommendation: smallest robust implementation.

### 3. Extend `retrocheck.py`

Benefits: reuses existing PR event parsing and exact-SHA validation.

Trade-offs: it is tied to cloud retrospective trigger eligibility and NCR state; adding submodule/local-edit work would create coupling and risks to the PR 8 trigger.

Disposition: not recommended.

### 4. Reuse evidence capture from ECR 54

Benefits: could share worktree/gitlink capture.

Trade-offs: ECR 54 remains a separate implementation decision; no existing script was found in this worktree.

Disposition: defer until a separate approved implementation establishes the shared interface.

## Recommended Capability Fields

The canonical preflight should preserve internal identity and GitHub identity separately.

| Field group | Recommended fields |
| --- | --- |
| Task identity | `task_id`, `internal_phase_id`, `stage`, `packet_type` |
| Work mode | `mode` = `api_read_review`, `source_edit`, `host_edit`, or `hybrid` |
| Target repository | Exact `owner/name`, canonical URL |
| PR identity | Repository PR number, PR URL, PR state/disposition |
| Head identity | `head_ref`, 40-character `head_sha`, head repository/fork |
| Base identity | `base_ref`, 40-character `base_sha` |
| API capability | `api_read_verified`, `api_read_timestamp`, `api_permission/status`, `api_read_error` |
| PR mutation permission | `pr_read_permission`, `pr_mutation_permission` |
| Submodule | `.gitmodules` path/URL, index/HEAD gitlink SHA, initialization state, worktree path |
| Submodule worktree | Submodule branch, submodule HEAD SHA, dirty state, exact worktree registration |
| Host worktree | Exact worktree path, branch, host HEAD SHA, dirty state, owner/build isolation |
| Local edit capability | `local_edit_available`, `local_edit_permission`, `local_edit_reason` |
| Existing permissions | Edit, commit, push, PR mutation; all remain explicit and separate |
| Identity verification | Verification command/result, UTC timestamp, linked NCR/N/A |

The fields `internal_phase_id` and `repository_pr_number` must never be interchangeable. For example, “Phase 1 PR 3” is not PR 4 or upstream PR 291.

## Smallest Reusable Validator

Recommended implementation shape:

- A read-only standard-library Python helper with synthetic event/API payload input and optional live read provider.
- Output canonical JSON plus human-readable PASS/BLOCKED reason.
- Exact repository, PR number, branch, and 40-character SHA validation.
- Separate API-read and local-edit results.
- No submodule initialization, checkout, fetch, branch switch, file edit, commit, push, or PR mutation.
- Unit tests using temporary Git fixtures and mocked API payloads; no live network dependency in CI.

Strict minimum without a helper: extend the Task Preflight Card and require all orchestrator/reviewer/QA roles to verify it. Add static cross-agent assertions or a policy test to reduce drift.

## Pass/Block Rules

| Scenario | API capability | Local-edit capability | Disposition |
| --- | --- | --- | --- |
| PR readable; submodule missing or uninitialized | Verified | `false` or not applicable | PASS for API-only read/review |
| Local source-edit packet; submodule missing | May be verified | `false` | BLOCKED |
| Host-only edit; submodule missing | Not required | Host worktree/edit capability true | PASS for host-only edit, not source edit |
| Exact repository/PR/branch/head verified | Verified | Depends on mode | PASS exact review |
| Local exact source review; local HEAD differs from PR head | API may be verified | Local checkout present but mismatched | BLOCKED |
| PR/head stale or wrong repository/number/branch | Stale/missing | Not relevant | BLOCKED until refreshed |
| API unavailable, private/unreadable, 401/403, timeout | Not verified | Not relevant | BLOCKED exact PR review |
| Normal source-edit success | Not required for host-edit-only work | Initialized exact worktree, exact allowed HEAD/base, clean or approved dirty state | PASS |
| Submodule gitlink mismatch or dirty state outside guard | Not relevant | Not exact | BLOCKED for exact source-edit packet |

A missing submodule is fail-open only for read-only API review. It is fail-closed for source-edit packets.
An unavailable API is fail-closed for exact PR/head review.

## Test Matrix

The future Test Plan should include:

1. Readable PR plus missing submodule: API-only PASS.
2. Readable PR plus missing submodule plus source-edit intent: BLOCKED.
3. Host-only edit plus missing submodule: PASS.
4. Exact repository/PR/branch/head match: PASS.
5. Live head differs from expected head: BLOCKED stale-head.
6. Wrong PR number or repository: BLOCKED.
7. Wrong head branch: BLOCKED.
8. API 401/403/unavailable: BLOCKED exact review.
9. Source-edit with initialized exact worktree and clean state: PASS.
10. Source-edit with uninitialized/missing worktree: BLOCKED.
11. Submodule HEAD differs from index/gitlink: BLOCKED for exact source review/edit.
12. Dirty submodule outside approved guard: BLOCKED.
13. Force-pushed PR: old head stale, BLOCKED until exact new head is supplied.
14. Merged PR: historical exact-head API review PASS if explicitly historical and exact.
15. Normal host policy edit: PASS without source-submodule capability where the guard proves source files are excluded.

## Host-Only Future Paths

| Surface | Path | Disposition |
| --- | --- | --- |
| Canonical policy | `.github/workflows/development-orchestration.md` | Reuse and extend canonical cards |
| Orchestrator assignment | `.github/agents/development-orchestrator.agent.md` | Reuse; require new fields in direct assignments |
| Reviewer | `.github/agents/development-reviewer.agent.md` | Reuse; validate API/local mode before review |
| QA | `.github/agents/development-qa.agent.md` | Reuse; BLOCK stale or missing capability evidence |
| Worker/Lead | `.github/agents/development-lead.agent.md` and `.github/agents/development-worker.agent.md` | Reuse and propagate exact card |
| Corrective agent | `.github/agents/corrective-action.agent.md` | Reuse; host-only and source-excluded boundaries |
| PR re-entry policy | `docs/plans/pr-review-workflow-reentry-improvement.md` | Reuse; add capability preflight to the re-entry envelope |
| Future helper | `scripts/prreviewpreflight.py` | New; smallest proposed machine validator |
| Future tests | `scripts/testprreviewpreflight.py` | New; unittest and synthetic fixtures |
| CI | `.github/workflows/python-tooling.yaml` | Reuse existing Python discovery |
| Markdown template | None required in minimum scope | Existing inline cards are sufficient |

No future helper should write repository files, initialize submodules, update worktrees, mutate GitHub data, or inspect source/build state outside an exact declared submodule.

## Compatibility

- Review agents: compatible if API-review mode is explicit.
- Task Preflight Cards: compatible; existing fields should be extended rather than replaced.
- Evidence Identity: compatible; PR repository/number/branch/head become additional exact-identity fields.
- TDD workflow: source-edit packets remain blocked until exact initialized worktree evidence exists.
- PR re-entry: compatible; re-entry already requires freezing reviewed head, base, PR, branch, remote, CI, and artifacts.
- NCR/Andon: missing capability evidence is a current-gate BLOCKED condition.

## Conflicts and Counterevidence

- Historical NCR text and live PR metadata disagree on the exact source head. This supports fail-closed stale-head behavior.
- The live submodule is initialized and clean, so it is not a live reproduction of the original missing-submodule state.
- Existing re-entry policy permits isolated worktree experiments; that authority does not prove the active worktree can edit source.

## Constraints and Dependencies

- GitHub API read is public-resource dependent or token/permission dependent.
- Local edit capability depends on exact worktree registration, submodule initialization, gitlink equality, branch/HEAD, dirty state, and edit permission.
- Internal phase and GitHub PR identities must remain separate.
- Host-only changes must not modify `ucblogo-code`.
- Push, PR mutation, merge, and deployment require separate explicit authority.
- Implementation remains blocked until an implementation-stage ECR is Ready and human-approved.

## Unknowns and Unverified Items

- Final maintainer preference for policy-only versus policy-plus-validator.
- Canonical JSON schema and CLI name.
- Private-repository API behavior in this host.
- Whether Windows and macOS CI need identical submodule/worktree behavior.
- Which historical PR snapshot is the exact head intended by NCR 19.
- Whether dirty submodule state should be passable for read-only source review.

## Search Coverage and Limitations

Focused searches covered shared workflow policy, agent prompts, PR re-entry, evidence identity, host layout, release, NCR plans, `retrocheck.py`, official Git and GitHub documentation, live ECR/NCR/PR metadata, and host/submodule status. A dedicated capability preflight or helper was not found.

## Planning Handoff

### Decision questions

1. Should the first implementation be policy-only or policy-plus-validator?
2. What exact JSON field names and status enum should be canonical?
3. Is dirty submodule state allowed for API-only review and host-only edit, but blocked for source edit?
4. Should live API access be performed by a helper or should the helper consume a verified API snapshot?
5. Is a Markdown template needed, or are existing cards sufficient?

### Measurable implementation acceptance

- Every direct review/edit assignment contains complete API and local capability fields.
- Missing API evidence produces BLOCKED.
- Missing submodule produces PASS only for API-only review or host-only edit.
- Missing submodule produces BLOCKED for source-edit work.
- Exact repository/PR/branch/head produces PASS only when all values agree.
- Stale/wrong repository/PR/branch/head produces BLOCKED.
- Normal source-edit packets require exact worktree, gitlink, branch/HEAD, dirty state, and edit permission.
- Unit tests cover all matrix rows.
- Strict mypy and unittest discovery pass.
- No mutation of `ucblogo-code`, GitHub issues/PRs, branches, commits, pushes, or deployment state.
- Independent Code Review PASS and Development QA PASS bind to the exact implementation revision before `ecr-ready`.

## Residual Risk

- Policy-only implementation can drift unless mechanically checked.
- Live API snapshots can become stale immediately after force-push or merge.
- Submodule worktree existence alone does not prove exact branch/HEAD or edit cleanliness.
- Public-resource API access may not extend to private or restricted repositories.
- A helper cannot prove human approval or downstream gate authority.

## Deviations and Check Reduction

- Recommended deviation: none.
- Check reduction: none recommended.
- Do not substitute Linux-only unit tests for source/build or upstream behavior checks; these are separate surfaces.

## Upstream Maintainer Brief Candidate

- The need is to stop GitHub API review availability from being conflated with local source-edit worktree availability.
- A host-only change can reduce false blockers and keep review identity exact without changing Logo behavior or source project code.
- The smallest change is host policy and one optional read-only validator: exact repository, PR number, branch/head, submodule, worktree, and edit capability.
- Compatibility is limited to host agents, preflight cards, and tests; `ucblogo-code` is unaffected.
- The remaining implementation decision is policy-only versus policy-plus-validator and the exact machine-schema choice.

## Sources

- [ECR 55](https://github.com/n1ywb-1/ucblogo-copilot/issues/55)
- [NCR 19](https://github.com/n1ywb-1/ucblogo-copilot/issues/19)
- [Source PR 4](https://github.com/n1ywb-1/ucblogo-code/pull/4)
- [GitHub pull requests API](https://docs.github.com/en/rest/pulls/pulls)
- [Git submodules](https://git-scm.com/docs/gitsubmodules.html)
- [git submodule](https://git-scm.com/docs/git-submodule.html)
- `.github/workflows/development-orchestration.md`
- `.github/agents/development-reviewer.agent.md`
- `.github/agents/development-qa.agent.md`
- `docs/plans/pr-review-workflow-reentry-improvement.md`
- `scripts/retrocheck.py`
- `scripts/testretrocheck.py`
- `.github/workflows/python-tooling.yaml`

**Final status:** Research complete; no blockers to evidence gathering. Implementation, publication, source edits, push/PR authority, and NCR closure remain unapproved.
