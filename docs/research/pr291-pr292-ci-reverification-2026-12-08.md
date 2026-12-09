# Research Findings: PR 291/292 Exact-Revision and CI Reverification

**Status:** Partial
**Researched:** 2026-12-08 (UTC)
**Question:** Are PR 291 and PR 292 at the exact revisions supplied for this pass, can PR 292's terminal CI evidence be verified, and can PR 292 be restacked onto PR 291/PR 3.5 without an unknown workflow delta?

**Scope and assumptions:** Read-only GitHub/workflow research only. The source repository is `jrincayc/ucblogo-code`; the canonical host repository is `n1ywb-1/ucblogo-copilot`; the source worktree is `/home/jeff/ucblogo-copilot/ucblogo-code`; the requested branch is `p1-pr3-5-posix-termios`; and the requested base is `50f2ee9`. Issue 237 and unrelated PR work were excluded. No files, workflow settings, branches, commits, PRs, issues, or CI runs were mutated.

> **Stop-the-line status:** Live GitHub metadata shows an exact-revision mismatch for PR 291. This pass therefore does not treat any PR 291- or PR 292-restack conclusion as verified, and it does not advance beyond read-only evidence for that mismatch. NCR 39 remains the linked active evidence record; issue 237 was not consulted.

## Key Findings

1. **PR 291 is not live at the exact requested head.** The public PR 291 API record on 2026-12-08 reports the open PR head as full SHA `50f2ee98d0e228a4be17789b47599f5f657d367c`, branch `pr3-python-grader-canonical`, base SHA `24cb7201928635cebcec4aee1833e1f5212e83a0`, merge commit `7f57ac36fadfd68518b292bb305ebc0022a81204`, mergeable state `clean`, and title “Phase 1 PR 3: Replace native AWK result grading with Python.” [E1] This conflicts with the supplied requested head `93b239b`. A prior workspace research report records `93b239b2f8b6070262564df2dff9324ce3020649` as the historical PR 291/PR 3 identity. [E2]

2. **PR 292's exact requested head is confirmed.** The public PR 292 API record reports full SHA `3a8afbff0996b4d7b6d84041b4811377b69b8948`, branch `pr4-terminal-objects-ci-canonical`, base SHA `24cb7201928635cebcec4aee1833e1f5212e83a0`, merge commit `1b92b04cdd82034db77e217d421be4ac28ffcd86`, mergeable state `unstable`, and title “Phase 1 PR 4: Add terminal objects unit-test CI.” [E3] This passes the requested PR 292 head identity independently of the PR 291 mismatch.

3. **The mismatch stops restack identity verification.** PR 292 must not be described as restackable onto, or demonstrably based on, the supplied PR 291 revision until the intended PR 291 revision is reconciled. The exact PR 292 workflow delta may also differ from the restacked/live PR 291 state, so it cannot be certified in this pass. [E1-E3]

4. **The source worktree and base preflight are internally consistent.** Direct Git reads confirm `/home/jeff/ucblogo-copilot/ucblogo-code` as the worktree, branch `p1-pr3-5-posix-termios`, exact commit `50f2ee98d0e228a4be17789b47599f5f657d367c` as an ancestor of HEAD, and `50f2ee9` as an exact commit. `term.c` is the sole reported modified file in that worktree and has `20` insertions and `0` deletions. [E4]

5. **Prior evidence exists for the CI/run shape, but it was not freshly reverified after the mismatch stop.** The existing workspace report records run `47847853086`, failing terminal job `146728320549`, passing wx job `146728321028`, and Ubuntu configure output showing `termios`-header acceptance and no `termio`-header acceptance. [E2] The raw run/log and exact PR 292 workflow diff were not re-opened after the mismatch was identified, so those details are retained only as prior evidence, not as a fresh pass verdict.

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | Public PR 291 head is `50f2ee98d0e228a4be17789b47599f5f657d367c`, not `93b239b`; public PR 291 state/base/merge metadata are recorded. | Documented fact | High; direct GitHub API response | GitHub API `GET /repos/jrincayc/ucblogo-code/pulls/291`, 2026-12-08 UTC. https://api.github.com/repos/jrincayc/ucblogo-code/pulls/291 | Exact target mismatch blocks PR 291 identity and all restack conclusions that depend on it. |
| E2 | A prior workspace pass records full historical PR 291 head `93b239b2f8b6070262564df2dff9324ce3020649`, PR 292 head `3a8afb...`, run `47847853086`, terminal job `146728320549`, wx job `146728321028`, and configure/`termios` evidence; that pass's restack conclusions are stale for this exact-revision gate. | Documented fact / direct prior observation | Medium; workspace report is explicit but this pass did not freshly re-fetch every linked API/log endpoint. | `docs/research/phase1-pr3-5-termios-advisory-2026-12-07.md`, 2026-12-07 UTC. https://github.com/jrincayc/ucblogo-code/pull/292 | Identifies prior evidence and known candidate details, while preserving that this report does not revalidate them after mismatch. |
| E3 | Public PR 292 head is exactly `3a8afbff0996b4d7b6d84041b4811377b69b8948`; base, merge commit, state, and mergeable state are recorded. | Documented fact | High; direct GitHub API response | GitHub API `GET /repos/jrincayc/ucblogo-code/pulls/292`, 2026-12-08 UTC. https://api.github.com/repos/jrincayc/ucblogo-code/pulls/292 | Confirms the PR 292 head, but not restackability onto the mismatched PR 291 target. |
| E4 | Worktree/branch/base/dirty-state preflight is exact for the source side: branch `p1-pr3-5-posix-termios`, base commit `50f2ee98d0e228a4be17789b47599f5f657d367c`, and `term.c` 20 insertions only. | Direct observation | High; direct Git read of the supplied worktree | `/home/jeff/ucblogo-copilot/ucblogo-code`, 2026-12-08 UTC | Confirms source worktree identity; the dirty hunk is separate from public PR revision identity. |

## Options and Trade-offs

- **Reconcile PR 291 first:** Replace or confirm the intended 93b239b revision, then re-fetch PR 291 and PR 292 metadata, ancestry, diffs, and CI evidence. This is the only basis for a fresh restack conclusion.
- **Treat PR 292 as isolated from PR 291 until reconciled:** Reverify PR 292 at 3a8afb on its own only if the exact live PR 291/PR 3.5 revision is not required for that subquestion. This pass does not select that option because the bounded question combines both identities.

No implementation option is selected.

## Conflicts and Counterevidence

- The live PR 291 public head `50f2ee9` conflicts with the requested `93b239b` head.
- The prior workspace report is internally consistent with the live PR 291 head and identifies 93b239b as historical; it does not resolve why the live PR record now points to 50f2ee9.
- PR 292's exact 3a8afb head agrees with the requested identity and no contradiction was found for that PR.

## Constraints and Dependencies

- Exact PR 291/PR 292 head identities must be verified before workflow or restack conclusions are accepted.
- Public metadata and source branch refs are the permitted evidence sources; the PRs must not be mutated.
- The source worktree has a pre-existing dirty `term.c` 20-insertion change that must remain preserved and cannot be included as a PR/research edit.
- Approval state is `N/A`; no PR, commit, push, or workflow approval was granted or sought.

## Unknowns and Unverified Items

- Whether `93b239b` is a historical PR 291 commit, a stale attachment identity, or a renamed branch/ref; full public commit/ref resolution was not performed after the stop.
- Whether PR 292 is a merge restackable onto live PR 291 `50f2ee9` or onto another intended PR 291/PR 3.5 revision.
- Whether PR 292's terminal job is exactly 47 lines in the live diff and what exact workflow delta remains after a restack.
- Whether the supplied run 47847853086 and jobs 146728320549/146728321028 remain the exact CI evidence for PR 292 head 3a8afb, and whether current Ubuntu configure logs still establish `termios=yes`, `termio=no`.
- Raw Ubuntu runner image/compiler details and exact log text were not freshly re-fetched.

## Search Coverage and Limitations

Coverage in this pass: source-worktree identity and dirty state; canonical and source remotes; exact live PR 291 and PR 292 public metadata; and the existing workspace report for prior run/job/configure evidence. Public GitHub API access succeeded for both PR records. No issue 237 or unrelated PR source was consulted. Raw Actions logs and PR 292 file diffs were not re-fetched after the exact PR 291 mismatch triggered stop-the-line. Therefore this report is partial, not a restackability verdict.

## Planning Handoff

- **Blocked decision:** PR 291 intended revision and PR 292 restack ancestry.
- **Verified constraint:** PR 292 live head is 3a8afbff0996b4d7b6d84041b4811377b69b8948.
- **Blocking mismatch:** PR 291 live head is 50f2ee98d0e228a4be17789b47599f5f657d367c; the requested 93b239b identity is not live.
- **Next action:** Reconcile the intended PR 291/PR 3.5 revision with the human or the exact evidence owner, refresh the preflight card, and only then re-run PR ancestry/diff/run/job verification.
- **Do not use:** 93b239b as live PR 291 head identity or infer a PR 292 workflow delta until refreshed evidence exists.

## Evidence Identity Card

- Repository identity (exact owner/name): `jrincayc/ucblogo-code` (source); `n1ywb-1/ucblogo-copilot` (canonical host)
- Worktree path (exact): `/home/jeff/ucblogo-copilot/ucblogo-code`
- Branch (exact): `p1-pr3-5-posix-termios`
- Exact artifact or commit/hash: PR 291 live head `50f2ee98d0e228a4be17789b47599f5f657d367c`; PR 292 live head `3a8afbff0996b4d7b6d84041b4811377b69b8948`
- Target scope (exact files/hunks/stage): `.github/workflows/ci.yaml` and PR 291/292 exact revisions; Research stage only
- Target revision (exact SHA or hash): live source base `50f2ee98d0e228a4be17789b47599f5f657d367c`
- Commands/results: direct `git` worktree/status/base/diff reads and public `gh api` PR 291/292 metadata; mismatch found and affected restack verification stopped
- Checker/role: research specialist
- Verdict: Partial / blocked by exact PR 291 revision mismatch
- Approval state: N/A
- Linked NCR or N/A: NCR 39 attachment; issue 237 excluded
- Timestamp (UTC or named timezone): 2026-12-08T01:56:00Z preflight; 2026-12-08T01:57:20Z PR API metadata

## Upstream Maintainer Brief

- The native terminal build should gain CI coverage for terminal-object behavior, with Ubuntu configure selecting the POSIX terminal API.
- PR 292 already provides a bounded terminal CI candidate at exact head `3a8afbff0996b4d7b6d84041b4811377b69b8948`.
- Compatibility remains Linux/POSIX plus the existing wx/native matrix; a restack must not erase live PR 291 changes.
- The live PR 291 head is `50f2ee9`, not the supplied `93b239b`, so maintainers should not assume PR 292 is restacked until that identity is reconciled.
- Required evidence: exact PR 291 revision, PR 292 versus live PR 291 diff, terminal job shape/line count, run/job IDs, and Ubuntu configure assertions.

## Sources

- GitHub PR 291 public API: https://api.github.com/repos/jrincayc/ucblogo-code/pulls/291
- GitHub PR 291 public page: https://github.com/jrincayc/ucblogo-code/pull/291
- GitHub PR 292 public API: https://api.github.com/repos/jrincayc/ucblogo-code/pulls/292
- GitHub PR 292 public page: https://github.com/jrincayc/ucblogo-code/pull/292
- Prior workspace evidence: `docs/research/phase1-pr3-5-termios-advisory-2026-12-07.md`
- Source worktree preflight: `/home/jeff/ucblogo-copilot/ucblogo-code`
- Canonical local workflow: `/home/jeff/ucblogo-copilot/.github/workflows/ci.yaml`
