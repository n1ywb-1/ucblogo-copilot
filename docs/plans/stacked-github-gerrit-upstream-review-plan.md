# Stacked GitHub PR and Gerrit Pre-Review Plan

## Problem

The upstream project does not need to move its review process to Gerrit, but
this project needs a review surface that preserves the complete, cumulative
changes while letting the maintainer review Gerrit changes before asking
upstream to review the equivalent GitHub PR.

The current workflow uses bottom-up stacked GitHub PRs and restacks after each
merge. This plan retains that workflow, adds Gerrit as an author/pre-upstream
review mirror, and uses phase-scoped letters for future semantic PR stack
labels.

## Decisions

1. **Phase 1 and Phase 2 remain unchanged.**
   - Existing numeric labels and historical records are preserved.
   - Existing upstream, fork, and Gerrit identities are not renamed or rewritten.
   - Completed merge evidence remains unchanged.

2. **Future phases use phase-scoped letters.**
   - Phase 3: `Phase 3 PR A`, `Phase 3 PR B`, `Phase 3 PR C`, and so on.
   - Phase 4: `Phase 4 PR A`, `Phase 4 PR B`, and so on.
   - This is a semantic project label, not a replacement for actual GitHub or
     Gerrit identifiers.

3. **GitHub remains the upstream merge surface.**
   - GerritHub mirrors do not replace GitHub PRs or upstream GitHub review.
   - One semantic stack item produces one isolated upstream GitHub PR while it
     is at the bottom of the stack.
   - Fork PRs and upstream PRs must record their exact repository, base, head,
     merge state, and relationships.

4. **Gerrit is the maintainer's private/pre-upstream review surface.**
   - One Gerrit commit/change represents one semantic PR item.
   - All Gerrit changes in a phase stay in a linear, cumulative parent chain.
   - Gerrit changes remain WIP while under author review or waiting behind
     predecessors.
   - The author performs their own review in Gerrit and may use Gerrit patch
     sets for corrections before the bottom GitHub PR is promoted.
   - A Gerrit change and its corresponding GitHub PR body shall cross-reference
     each other using stable, direct hyperlinks.
   - The GitHub PR body shall include the Gerrit change URL so upstream reviewers
     can open Gerrit if they choose, without requiring Gerrit for upstream
     review.
   - The Gerrit change description/commit message shall include the GitHub PR
     URL after the PR is created and shall retain the link across restack and
     reconciliation.
   - If a Gerrit or GitHub identity changes or a PR closes or merges, the
     lifecycle packet shall record the new or terminal link rather than relying
     on unverified textual matching.

5. **Upstream reviews and merges one bottom item at a time.**
   - Higher GitHub PRs remain draft or unpromoted.
   - The maintainer completes author-side review of the full stack and final
     author approval of the bottom item.
   - Only the bottom item is marked ready and sent for upstream review.
   - Passing CI is evidence, not permission to promote a higher item.

6. **Every merge triggers a restack cycle.**
   - Record the upstream merge commit and merge SHA first.
   - Refresh upstream master and restack/rebase the remaining semantic items.
   - Reuse each Gerrit change's `Change-Id`, preserving Gerrit change identity
     while creating a new patch set for amended commits.
   - Reconcile fork branches, fork PR bases, upstream export PR state, and the
     Gerrit mapping.
   - Review the restacked stack again and promote only the new bottom item.

## Naming and Identity

Each stack item shall retain three distinct identities:

| Identity | Example |
| --- | --- |
| Semantic PR label | `Phase 3 PR A` |
| Fork/upstream GitHub PR | Actual `n1ywb-1/ucblogo-code` or `jrincayc/ucblogo-code` PR number |
| Gerrit change | Actual Gerrit change number and patch set |

The PR lifecycle packet shall link all three. It shall never infer a relationship
from timing or matching text alone.

## Forward Lifecycle

1. Create or refresh a single cumulative master-based work stack.
2. Split the work into one-reviewable, independently buildable lettered items.
3. Create isolated Gerrit changes in the lettered dependency order.
4. Push Gerrit changes with the same phase topic and stable `Change-Id`s.
5. Perform author-side Gerrit review; amend the commit to form a new patch set
   instead of creating a duplicate Gerrit change.
6. Review the complete stack locally and on Gerrit.
7. Obtain the exact approval required for the bottom item.
8. Create or update only the bottom upstream GitHub PR after exact-scope
   push/PR authority is granted.
9. Add the Gerrit change hyperlink to the GitHub PR body and the GitHub PR
   hyperlink to the Gerrit change description/commit message.
10. Ask upstream for review and wait for upstream merge.
11. Record merge evidence.
12. Restack the remaining items and Gerrit patch sets.
13. Repeat; stop at a phase approval gate or scope boundary.

## Reconciliation of Existing Phase 3 Work

The existing closed GitHub PRs and Gerrit experiment may be mapped into the new
semantic scheme for forward planning:

| New semantic label | Existing scope | Existing upstream identity | Existing Gerrit identity |
| --- | --- | --- | --- |
| `Phase 3 PR A` | unused member-predicate state | GitHub upstream PR 304 | Gerrit Change 1265532 |
| `Phase 3 PR B` | native `srandom` ABI | GitHub upstream PR 302 | Gerrit Change 1265533 |
| `Phase 3 PR C` | silent native build rules | GitHub upstream PR 303 | Gerrit Change 1265534 |

This reconciliation does not reopen, rename, merge, push, or change those closed
GitHub PRs or existing Gerrit changes. Any future implementation or reopening
requires a fresh lifecycle packet and exact approval.

## Remaining Phase 1 Gerrit Migration

Add Gerrit-only review changes for the remaining open Phase 1 stack items:

| Phase 1 semantic change | GitHub upstream PR | Existing GitHub state | Planned Gerrit change |
| --- | --- | --- | --- |
| Change D | 292, terminal objects CI | Open draft/higher stack PR | Create one isolated Gerrit change |
| Change E | 295, terminal no-objects CI | Open draft/higher stack PR | Create one isolated Gerrit change |
| Change F | 296, native PTY smoke | Open draft/higher stack PR | Create one isolated Gerrit change |
| Change G | 297, terminal ASAN CI | Open draft/higher stack PR | Create one isolated Gerrit change |
| Change H | 298, wx ASAN CI | Open draft/higher stack PR | Create one isolated Gerrit change |
| Change I | 299, expanded native suite | Open draft/higher stack PR | Create one isolated Gerrit change |

The migration is limited to Gerrit changes and their review support:

1. Use the exact isolated upstream PR diff for each semantic change.
2. Preserve the existing cumulative parent chain and add D through I in stack
   order.
3. Use one stable `Change-Id` per Gerrit change, with later corrections as new
   patch sets.
4. Put the corresponding GitHub upstream PR URL in each Gerrit change
   description/commit message.
5. Keep the existing upstream and fork GitHub PR bodies, branches, heads,
   labels, draft/ready state, titles, reviews, comments, and merge state
   unchanged.
6. Do not close, reopen, promote, demote, update, comment on, merge, restack,
   rebase, or otherwise operate any existing GitHub PR.
7. Run cumulative verification and isolated-diff verification for the Gerrit
   changes without using a GitHub PR mutation as evidence or authorization.
8. Record the Gerrit change number and patch set beside each GitHub PR identity
   in the lifecycle mapping.

For this migration phase, the bidirectional hyperlink rule is intentionally
asymmetric because existing GitHub PR bodies must remain untouched:

- Gerrit change → GitHub upstream PR: required.
- GitHub upstream PR → Gerrit change: not added or modified because that would
  change an existing GitHub PR.
- For a separately approved future export PR, the normal reciprocal-link rule
  applies: link the export PR from Gerrit and link Gerrit from the export PR.

## Policy Gates

The plan preserves the repository's separate approval boundaries:

- Push approval is separate for the exact repository, branch, and commit range.
- Gerrit upload/update approval is separate for the exact change and patch set.
- PR create/update approval is separate for the exact base, head, title, and
  body.
- Baseline refresh approval is separate from implementation approval.
- Merge approval is separate and requires exact merge method, head, base, and
  required checks.
- A material change to base, head, scope, title, body, or baseline expires prior
  approval.

No branch, commit, rebase, push, Gerrit upload, GitHub PR operation, baseline
refresh, or merge is authorized merely by adopting this plan.

## Document Updates

1. Replace future Phase 3 and later numbered semantic stack labels with
   phase-scoped letters.
2. Preserve exact GitHub PR numbers in a separate identity column.
3. Add the Gerrit pre-review step to the integration plan and lifecycle
   tracker.
4. Require reciprocal links between Gerrit changes and corresponding export
   PR bodies.
5. Reconcile the Phase 3 experiment, noting its historical identities and no
   operational effect on closed PRs.
6. Keep current Phase 1 and Phase 2 wording and completion evidence unchanged.
7. Add merge SHA, restack SHA, Gerrit patch set, fork/upstream PR, CI run, and
   artifact/baseline evidence to the lifecycle record.

## Quality and Stop Conditions

- Stop if a lower merge rewrites an already centralized or approved change.
- Stop if rebasing cannot preserve isolated one-item diffs.
- Stop if Gerrit changes no longer have the intended parent chain or `Change-Id`.
- Stop if a higher item is not independently buildable and reviewable.
- Stop if stale CI, generated output, baseline, or browser state undermines
  evidence.
- Stop if the isolated diff contains a lower item's commits or unrelated work.
- Stop if a real upstream PR merge is not confirmed before restacking.
- Stop if exact push or PR approval does not cover the proposed operation.

<!-- Co-authored by GitHub Copilot. Scope: stacked GitHub/Gerrit upstream review plan. Model: unavailable; reasoning-effort setting unavailable. Partial elapsed time: 29 seconds, measured from 2026-12-11T18:40:53Z through 2026-12-11T18:41:22Z. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs available. -->
