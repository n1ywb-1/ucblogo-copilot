---
# Research Findings: PR 291 / PR 292 Restack Identity

**Status:** Partial
**Researched:** 2026-12-08 (UTC)
**Question:** How should Phase 1 PR 291 identity be preserved or restacked to PR 292, whether PR 292 should be rebased onto corrective 3.5 with its terminal patch unchanged at CI-only scope, how PR 291 is prerequisite evidence, and which files/hunks must remain excluded.

**Scope and assumptions:** Read-only restack/identity research only. No source, test, workflow, plan, tracker, commit, rebase, push, or PR mutation was performed. Issue 237 Problem1/Problem2 and any PR 237 work were excluded and not inspected.

## Evidence Identity Card

- **Repository identity (exact owner/name):** source `jrincayc/ucblogo-code`; host `n1ywb-1/ucblogo-copilot`
- **Worktree path (exact):** `/home/jeff/ucblogo-copilot/ucblogo-code`
- **Branch (exact):** `p1-pr3-5-posix-termios`
- **Exact artifact or commit/hash:** report `docs/research/pr291-pr292-restack-identity-2026-12-08.md`; live PR 291 `50f2ee98d0e228a4be17789b47599f5f657d367c`; live PR 292 `3a8afbff0996b4d7b6d84041b4811377b69b8948`
- **Target scope (exact files/hunks/stage):** PR/branch identity, ancestry, PR 292 terminal workflow hunk, and excluded dirty `term.c`; Research stage only
- **Target revision (exact SHA or hash):** local/PR 291 branch tip and HEAD `50f2ee98d0e228a4be17789b47599f5f657d367c`; PR 292 tip `3a8afbff0996b4d7b6d84041b4811377b69b8948`; upstream base `24cb7201928635cebcec4aee1833e1f5212e83a0`
- **Commands/results:** exact PR REST GETs for 291 and 292; local `rev-parse`, `merge-base`, branch-range diffs, and terminal commit diff-tree/numstat/diff
- **Checker/role:** Research Agent, read-only
- **Verdict:** Partial/BLOCKED on restack authority because the requested PR 291 `93b239b2` head identity conflicts with live/local head `50f2ee9`
- **Approval state:** no restack, commit, push, PR, workflow, or tracker mutation approved
- **Linked NCR or N/A:** N/A
- **Timestamp:** 2026-12-08T02:07:33Z

## Key Findings

1. **The live PR 291 head is not `93b239b2...`.** Public REST metadata for PR 291 identifies head `50f2ee98d0e228a4be17789b47599f5f657d367c`, branch `pr3-python-grader-canonical`, base `master` at `24cb7201928635cebcec4aee1833e1f5212e83a0`, and open/draft state. [E1]
2. **The live PR 292 head is exact and unchanged in the successful check.** Public REST metadata identifies head `3a8afbff0996b4d7b6d84041b4811377b69b8948`, branch `pr4-terminal-objects-ci-canonical`, base `master` at `24cb7201928635cebcec4aee1833e1f5212e83a0`, and open/draft state. [E2]
3. **`93b239b2...` is a merge-base/ancestor, not the PR 291 head.** Local ancestry resolves the prefix to `93b239b2f8b6070262564df2dff9324ce3020649`, whose subject is “Fix malformed native result prefixes.” It is a parent of PR 292’s terminal commit and an ancestor of PR 291 head `50f2ee9`; PR 291 and PR 292 are sibling branches, and neither is an ancestor of the other. [E3, E4]
4. **PR 291 is prerequisite context for a corrective 3.5 restack.** The terminal PR 292 commit descends from shared ancestor `93b239b2`, while PR 291 continues from that ancestor to live head `50f2ee9`. Restacking PR 292 onto the full live/corrective PR 291 head, rather than onto `93b239b2`, could place the terminal change after the complete 3.5 baseline. This conclusion is conditional because the exact identity of “corrective 3.5” remains unconfirmed. [E4, E5]
5. **PR 292’s terminal commit is workflow-only, but the full PR branch is not currently CI-only relative to upstream `master`.** Commit `3a8afb` adds exactly 47 lines to `.github/workflows/ci.yaml`; it adds no `term.c`, grader, test, or other source file. Relative to upstream `24cb720`, however, the complete PR 292 branch also contains the Python grader and native grader test files inherited from the shared Phase 1 branch ancestry. [E6, E7]
6. **The `term.c` dirty state is pre-existing and excluded.** The local worktree has only `term.c` modified; that dirty file is not part of PR 291 or PR 292 branch diffs and must not be folded into PR 292 restack scope. [E8]
7. **No workflow or tracker update is authorized or indicated by this identity evidence.** The one authorized artifact is this research report. Existing workflow/tracker documents were outside this bounded read scope and were not relied on for restack authority.

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | Live PR 291 head is `50f2ee98d0e228a4be17789b47599f5f657d367c`; public base is `24cb7201928635cebcec4aee1833e1f5212e83a0`. | Documented fact | High; exact public REST metadata. | [PR 291 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/291), updated 2026-12-08T00:43:59Z | Supersedes the prior `93b239b2`-as-head identity assumption. |
| E2 | Live PR 292 head is `3a8afbff0996b4d7b6d84041b4811377b69b8948`; public base is `24cb7201928635cebcec4aee1833e1f5212e83a0`. | Documented fact | High; exact public REST metadata. | [PR 292 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/292), updated 2026-12-07T15:49:28Z | Establishes the exact PR head and branch diff identity. |
| E3 | Local branch `p1-pr3-5-posix-termios` and HEAD are `50f2ee98d0e228a4be17789b47599f5f657d367c`; origin PR 291 head and upstream PR 291 final-head also resolve to that SHA. | Direct observation | High; machine-verifiable local refs. | `/home/jeff/ucblogo-copilot/ucblogo-code`; checked 2026-12-08 UTC | Separates branch tip and PR head from upstream ancestry. |
| E4 | `93b239b2f8b6070262564df2dff9324ce3020649` is the merge-base of PR 291 and PR 292, an ancestor of both heads, and the parent of PR 292 terminal commit `3a8afb`. | Direct observation | High; local merge-base and commit-parent checks. | `git merge-base origin/pr3-python-grader-canonical origin/pr4-terminal-objects-ci-canonical`; `git show -s 93b239b2...` and `3a8afb...`; 2026-12-08 UTC | Explains why the `93b239b2` prefix is meaningful but is not the live PR 291 head. |
| E5 | The current graph has 50f2ee9 descended from 93b239b2, while 3a8afbff descends directly from 93b239b2 and diverges before PR 291’s later commits. Neither PR head contains the other. | Direct observation | High; local ancestry graph. | `/home/jeff/ucblogo-copilot/ucblogo-code` relevant branch graph; 2026-12-08 UTC | Identifies PR 291’s prerequisite relationship at the ancestry level. |
| E6 | Terminal commit `3a8afb` changes only `.github/workflows/ci.yaml` and adds 47 lines. | Direct observation | High; exact commit diff-tree and numstat. | Local commit `3a8afbff0996b4d7b6d84041b4811377b69b8948`, 2026-12-07 | Supports CI-only patch preservation as a scope invariant, while not claiming the whole current PR branch is CI-only. |
| E7 | Relative to upstream `24cb720`, PR 291 changes the CI workflow, `scripts/grade-logo-test-results.py`, and `tests/native/test_grade_logo_test_results.py`; PR 292 has the same three names plus the terminal CI hunk. | Direct observation | High; exact branch range diff. | `/home/jeff/ucblogo-copilot/ucblogo-code` ranges `24cb720..50f2ee9` and `24cb720..3a8afb`; 2026-12-08 UTC | Prevents the full PR 292 branch diff from being mislabeled CI-only. |
| E8 | Local `term.c` is dirty (20 inserted lines) but absent from PR 291 and PR 292 range diffs. | Direct observation | High; exact local status and range diff. | `/home/jeff/ucblogo-copilot/ucblogo-code`, checked 2026-12-08 UTC | Keeps the dirty source file outside restack scope. |

## Options and Trade-offs

- **Confirm live PR 291 as corrective 3.5, then restack PR 292 onto `50f2ee9`.** This is compatible with the evidence that PR 291 is prerequisite and the terminal commit is CI-only, but it remains blocked until restack authority and “corrective 3.5” identity are confirmed.
- **Preserve PR 292 at 93b239b2 ancestry without later PR 291 commits.** This is internally coherent with the current graph but does not establish corrective 3.5 inclusion and leaves PR 291 prerequisite commits absent.
- **Treat `93b239b2` as the PR 291 head.** The evidence rejects this identity: 93b239b2 is the merge-base/ancestor, not the live PR head.

The successful public check superseded the prior stale 316-second partial result. The prior partial is not evidence of PASS or restack authority.

## Conflicts and Counterevidence

- Exact-head conflict: the bounded request expected PR 291 head `93b239b2...`; public and local evidence instead identify `50f2ee9...`, with `93b239b2` as an ancestor.
- PR base/head distinction: both PRs publicly base on upstream `master` at `24cb720`, but neither live branch tip is an upstream master tip; both extend it.
- Branch scope distinction: the terminal commit is CI-only, but the complete PR 292 branch diff versus upstream master is not CI-only because it includes inherited Phase 1 grader/test changes.
- Restack authority: no human-confirmed corrective 3.5 head or explicit restack authority was provided in the bounded evidence, so a restack verdict is blocked.

## Constraints and Dependencies

- Exact repository/worktree/branch: `jrincayc/ucblogo-code`, `/home/jeff/ucblogo-copilot/ucblogo-code`, `p1-pr3-5-posix-termios`.
- Exact branch HEAD/base verified: `50f2ee98d0e228a4be17789b47599f5f657d367c` / `50f2ee98d0e228a4be17789b47599f5f657d367c`.
- PR 291 live head: `50f2ee98d0e228a4be17789b47599f5f657d367c`.
- PR 292 live head: `3a8afbff0996b4d7b6d84041b4811377b69b8948`.
- Upstream ancestry base: `24cb7201928635cebcec4aee1833e1f5212e83a0`.
- PR 292 terminal patch: `.github/workflows/ci.yaml`, terminal objects CI hunk only.
- Excluded: dirty `term.c`; issue 237 Problem1/Problem2 and all PR 237 work; all source/grader/test files except as they belong to PR 291 ancestry.

## Unknowns and Unverified Items

- Whether the intended corrective 3.5 head is exactly PR 291 head `50f2ee9` or a later/different revision.
- Whether the `93b239b2` prefix was intended to name a PR 291 intermediate commit or was assumed to be the PR head.
- Who has restack authority and whether any push or PR metadata update is explicitly approved.
- No live Action-run status was added to this bounded packet; no build/test result is needed for identity resolution.

## Search Coverage and Limitations

Public exact-PR REST calls succeeded on attempt 1/3. No transient retry was needed. One GitHub API/CLI attempt verified both PR 291 and PR 292 exactly. Follow-up reads were limited to relevant refs, commit ancestry, branch ranges, and the terminal workflow hunk. No issue 237, workflow/tracker, source build, test, or history-wide discovery was performed. The read-only packet ended because of the exact-head conflict and unclear restack authority.

Elapsed evidence: public success at 2026-12-08T02:03:49Z; local restack identity check completed at 2026-12-08T02:07:33Z.

## Planning Handoff

Planning is blocked by the live PR 291 identity conflict, not by missing evidence for PR 292’s terminal commit. The planning agent should not treat `93b239b2` as PR 291’s head or authorize a rebase until the exact corrective 3.5 head and restack authority are confirmed.

Once confirmed, the decision questions are:

1. Is the full corrective baseline exactly live PR 291 head `50f2ee9`?
2. Is PR 292 to be restacked onto that baseline while preserving commit `3a8afb` content unchanged?
3. Will the rebased PR 292 branch diff be CI-only, containing only the terminal objects hunk?
4. Are PR 291 grader/test changes fully inherited rather than duplicated in PR 292?

No workflow/tracker update is supported by the identity evidence. No implementation or PR mutation was performed.

## Upstream Maintainer Brief Candidate

- **Need:** preserve the exact PR 291 prerequisite identity and keep PR 292 to the terminal CI-only patch.
- **Why welcome:** a shared, unambiguous baseline avoids duplicating Phase 1 grader/test changes and limits PR 292 review to a single terminal CI hunk.
- **Compatibility:** no `term.c`, issue 237, PTY, wx, ASAN, or unrelated source change belongs in PR 292.
- **Evidence:** live PR 291 and PR 292 heads, their branch ancestry, and the exact 47-line workflow-only terminal commit are verified.
- **Residual risk:** restack authority and the exact corrective 3.5 head remain unconfirmed; this report does not authorize a rebase or PR update.

## Sources

- [PR 291 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/291)
- [PR 292 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/292)
- Local worktree: `/home/jeff/ucblogo-copilot/ucblogo-code`
- Local commits: `93b239b2f8b6070262564df2dff9324ce3020649`, `50f2ee98d0e228a4be17789b47599f5f657d367c`, `3a8afbff0996b4d7b6d84041b4811377b69b8948`
- Local upstream base: `24cb7201928635cebcec4aee1833e1f5212e83a0`
