# Gerrit Migration Plan for the WASM Upstream Phase 1 Stack

## Decision

Use `n1ywb-1/ucblogo-code` on GerritHub as the pilot review repository. Recreate the existing upstream-review work in Gerrit as a fork-based stack, while leaving every existing GitHub PR and its branches unchanged.

The fork baseline will be synchronized with the latest `jrincayc/ucblogo-code/master` before the migration branch is created.

## Source of truth

- [WASM Upstream Integration Plan](./wasm-upstream-integration.md)
- [WASM Upstream Integration PR Tracker](./wasm-upstream-integration-pr-tracker.md)
- [Gerrit Workflow Dry-Run Plan](./gerrit-wasm-phase1-dryrun-plan.md)

## Dry-run gate

Before implementation of the real export workflow, complete the controlled simulation
documented in [Gerrit Workflow Dry-Run Plan](./gerrit-wasm-phase1-dryrun-plan.md).

The dry run is a hard gate, not a suggestion:

- No export script shall be implemented for real repositories until the dry run is
  approved.
- No automatic polling or merge automation shall be added.
- No existing upstream GitHub PR shall be closed or changed.
- No real Gerrit change shall be submitted or abandoned as part of the test.
- No real UCBLogo source shall be used for the dry-run repository.

After the dry run passes, answer these remaining workflow decisions:

1. Author-triggered export, draft export PR, or automatic export.
2. Required Gerrit approval label and score.
3. Whether a lower merge also requires dependent changes to be Ready.
4. What happens to GitHub upstream PR 212, 289, and 291:
   leave unchanged, repoint, or close.
5. Who may close or change those existing PRs.
6. Whether reconciliation comments are author-written or bot-written.

The recommended production default is:

- Author-triggered export.
- Squash and merge on GitHub.
- Existing real GitHub PRs remain unchanged during the pilot.
- `Change-Id` and the Gerrit change URL remain in the export PR and squash commit.
- Human approval is required before merge, close, redirect, or abandon operations.

## Verified context

- Gerrit SSH access is working for `n1ywb-1@review.gerrithub.io`.
- GerritHub currently exposes `n1ywb-1/ucblogo-code`; the upstream project name has not yet been verified as a GerritHub project.
- Before the Gerrit migration, fork `origin/master` was `e0fa9cbe1a2c14c425d54768a35143b07e10cc81` and upstream `upstream/master` was `46691a10f38a7598a6df77ed00c0b1a89c6eea76`; their merge base was `9759803a0c0af198a1937c04014b0ee2339ffab5`.
- The fork master was reset to the exact upstream SHA `46691a10f38a7598a6df77ed00c0b1a89c6eea76`. The pre-reset fork tip `e0fa9cbe1a2c14c425d54768a35143b07e10cc81` is retained on [`backup/fork-master-pre-gerrit-2026-12-10`](https://github.com/n1ywb-1/ucblogo-code/tree/backup/fork-master-pre-gerrit-2026-12-10) for rollback and recovery.
- The existing repository tracker identifies these open migration candidates:
  - Phase 1 Change A / GitHub upstream PR 212: Address Sanitizer integration.
  - Phase 1 Change B / GitHub upstream PR 289: wx smoke and CI-owned visual baselines.
  - Phase 1 Change C / GitHub upstream PR 291: Python native-result grader.
  - Phase 1 Change D / GitHub upstream PR 292: terminal objects CI.
  - Phase 1 Change E / GitHub upstream PR 295: terminal no-objects CI.
  - Phase 1 Change F / GitHub upstream PR 296: native PTY smoke CI.
  - Phase 1 Change G / GitHub upstream PR 297: terminal ASAN CI.
  - Phase 1 Change H / GitHub upstream PR 298: wx ASAN CI.
  - Phase 1 Change I / GitHub upstream PR 299: expanded native suite.
- Upstream PR 290 (makehelp) and PR 301 (termios) are merged and should be baseline ancestry, not recreated as open Gerrit changes.
- Upstream PR 268, PR 269, PR 283, and PR 293 are historical or superseded and are not active migration candidates. PR 283's work is carried by PR 212.

## Gerrit stack model

Gerrit does not review a branch snapshot as a pull request. It reviews commits as **changes**:

- One commit becomes one Gerrit change.
- A commit with the same `Change-Id` footer updates the existing change as another patch set.
- A commit whose parent is the preceding commit becomes a dependent change.
- A topic on all pushed changes groups the stack for review and navigation.
- Gerrit can submit a topic together when the project is configured for submit-whole-topic.

The implementation therefore needs a cumulative integration branch whose commits are linear:

```text
fork master
  <- Phase 1 Change A (GitHub upstream PR 212)
     <- Phase 1 Change B (GitHub upstream PR 289)
        <- Phase 1 Change C (GitHub upstream PR 291)
           <- Phase 1 Change D (GitHub upstream PR 292)
              <- Phase 1 Change E (GitHub upstream PR 295)
                 <- Phase 1 Change F (GitHub upstream PR 296)
                    <- Phase 1 Change G (GitHub upstream PR 297)
                       <- Phase 1 Change H (GitHub upstream PR 298)
                          <- Phase 1 Change I (GitHub upstream PR 299)
```

## Gerrit naming policy

For Gerrit-owned stack items, use Gerrit terminology. Never use bare `PR <number>` or `Patch <letter>` when the namespace is ambiguous.

| Namespace | Meaning | Example |
| --- | --- | --- |
| Phase 1 Change | Human-readable project stack label. | Phase 1 Change A, Phase 1 Change B |
| GitHub upstream PR | Review item in `jrincayc/ucblogo-code` on GitHub. | GitHub upstream PR 212, GitHub upstream PR 289 |
| Gerrit change | GerritHub change record on `n1ywb-1/ucblogo-code`. | Gerrit change 1265483, Gerrit change 1265480 |
| Gerrit patch set | One revision of an existing Gerrit change. | Gerrit change 1265480 patch set 2 |

The current mapping is:

| Phase 1 Change | GitHub upstream PR | Gerrit change | Stack position |
| --- | --- | --- | --- |
| A | 212 | 1265483 | First |
| B | 289 | 1265480 | Second, patch set 2 |
| C | 291 | 1265481 | Third, patch set 2 |
| D | 292 | Not yet created | Future |
| E | 295 | Not yet created | Future |
| F | 296 | Not yet created | Future |
| G | 297 | Not yet created | Future |
| H | 298 | Not yet created | Future |
| I | 299 | Not yet created | Future |

The merged makehelp fix is GitHub upstream PR 290 and is baseline ancestry. The merged termios fix is GitHub upstream PR 301 and is baseline ancestry. Neither is recreated as a Gerrit change in this active migration stack.

For change N:

- The commit diff from change N is the semantic diff of that upstream PR.
- Its parent is change N-1, so Gerrit renders change N against the cumulative predecessor state.
- The Gerrit change is isolated to one commit even though CI and builds include the entire stack.
- Review feedback is handled by amending the commit and pushing it again with the same `Change-Id`, creating a new patch set rather than a new change.
- Master updates or rejected changes require rebase of the affected suffix, not force-push of an already centralized commit.

Official Gerrit rules to follow:

- [Upload changes with `git push ...:refs/for/master`](https://gerrit-review.googlesource.com/Documentation/user-upload.html#git_push)
- [Change-Id and patch-set behavior](https://gerrit-review.googlesource.com/Documentation/intro-user.html)
- [Topics group related changes](https://gerrit-review.googlesource.com/Documentation/intro-user.html#topics)

## Pilot result

The first three pilot changes are pushed to GerritHub as WIP changes on topic `wasm-phase1-gerrit-migration`, with `46691a10f38a7598a6df77ed00c0b1a89c6eea76` as the base master state:

- [Gerrit Change 1265483: Phase 1 Change A: Address Sanitizer integration](https://review.gerrithub.io/c/n1ywb-1/ucblogo-code/+/1265483) — patch set 1 commit `bea32d2f47ab64832c1752f5dfda8dfea011f137`, mapping to GitHub upstream PR 212 and `Change-Id` `I790ddab14029f70ac548c90fe8356fe24355009c`.
- [Gerrit Change 1265480: Phase 1 Change B: Add native wx smoke and CI-owned visual baselines](https://review.gerrithub.io/c/n1ywb-1/ucblogo-code/+/1265480) — patch set 2 commit `0b29bc55a65edd103834339b98e362c4bb680b98`, mapping to GitHub upstream PR 289 and `Change-Id` `I0f793d12ee73cb873a0208c9ec4b2a654e9509f2`.
- [Gerrit Change 1265481: Phase 1 Change C: Replace native AWK result grading with Python](https://review.gerrithub.io/c/n1ywb-1/ucblogo-code/+/1265481) — patch set 2 commit `e05f983b44513e6cb1cc33f8ec6f4a4d1b6093b0`, mapping to GitHub upstream PR 291 and `Change-Id` `Ifdf7333a49c098b825793421112d066618cfae6f`.

The parent chain is linear:

```text
46691a10f38a7598a6df77ed00c0b1a89c6eea76
  <- bea32d2f47ab64832c1752f5dfda8dfea011f137
     <- 0b29bc55a65edd103834339b98e362c4bb680b98
        <- e05f983b44513e6cb1cc33f8ec6f4a4d1b6093b0
```

Gerrit reports all three changes as WIP, open, and on the same topic. Its related-change and submitted-together views show GitHub upstream PR 212 as the parent of GitHub upstream PR 289, and GitHub upstream PR 289 as the parent of GitHub upstream PR 291.

Validation evidence:

- PR 291's 25 Python grader tests pass.
- Strict `mypy --strict` passes for the three recreated Python source/test files.
- A fresh wx objects build passes with `HAVE_WX 1`.
- The local native unit report grades 94 passed, zero failed, and zero error.
- Upstream PR 212's [GitHub Actions run 48460324709](https://github.com/jrincayc/ucblogo-code/actions/runs/48460324709) passed terminal objects, terminal no-objects, wx, and PTY jobs.
- The CI baselines in upstream PR 289's [GitHub Actions run 48443898745](https://github.com/jrincayc/ucblogo-code/actions/runs/48443898745) pass all five smoke stages with 0.000000% mismatch.
- The SHA-256 hashes of the five PR 289 Gerrit commit baselines exactly match the PNG baselines in that CI artifact.
- Local desktop visual mismatches are environment-dependent pixel/window-decoration drift and are not used as replacements for CI-owned baselines.

## Phase 3 Gerrit experiment

The three closed GitHub draft PRs for Phase 3 are also recreated as a separate
linear Gerrit experiment on topic `phase3-gerrit-experiment`.

| Phase 3 Change | GitHub upstream PR | Gerrit change | Gerrit patch set |
| --- | --- | --- | --- |
| A | [304](https://github.com/jrincayc/ucblogo-code/pull/304) | [1265532](https://review.gerrithub.io/c/n1ywb-1/ucblogo-code/+/1265532) | 4 |
| B | [302](https://github.com/jrincayc/ucblogo-code/pull/302) | [1265533](https://review.gerrithub.io/c/n1ywb-1/ucblogo-code/+/1265533) | 4 |
| C | [303](https://github.com/jrincayc/ucblogo-code/pull/303) | [1265534](https://review.gerrithub.io/c/n1ywb-1/ucblogo-code/+/1265534) | 4 |

The experiment uses this parent chain:

```text
46691a10f38a7598a6df77ed00c0b1a89c6eea76
  <- 6334f6347e5836ddbfd4a59b68a0837d044b4ee9
     <- 54bac6fe8471111ce9e617d7322256c98b8c5056
        <- 486bbbae94c3e7a16afde76df4de5e37da36219e
```

The isolated scopes are:

- Phase 3 Change A / GitHub upstream PR 304: remove unused member-predicate
  state and add predicate coverage.
- Phase 3 Change B / GitHub upstream PR 302: align the native `rerandom` seed ABI
  and add random-sequence coverage.
- Phase 3 Change C / GitHub upstream PR 303: enable silent native build recipes.

Validation evidence:

- Patch IDs match the three original GitHub PR diffs exactly.
- A fresh wx objects build passed with `HAVE_WX 1`.
- `make check` passed.
- The native unit report contains 102 `Ok` cases and no `Failed` or `Error` cases.
- The three Gerrit changes are WIP and show the dependent parent chain in
  Related Changes and Submitted Together.

The existing GitHub PR 302, 303, and 304 remain closed and untouched.

## End-to-end replacement workflow

The upstream maintainer never needs to configure Gerrit-to-GitHub synchronization.
One approved Gerrit change produces one isolated GitHub export PR, and GitHub remains
the final merge surface.

Three separate identifiers must always be shown together:

| Identifier | Where it belongs | Example |
| --- | --- | --- |
| Phase 1 Change | Human-readable stack position | Phase 1 Change A |
| GitHub upstream PR | Upstream merge PR | GitHub upstream PR 212 |
| Gerrit change | Gerrit review record | Gerrit change 1265483, patch set 1 |

### Author steps

#### 1. Start from synchronized upstream master

In `/home/jeff/ucblogo-copilot/ucblogo-code`:

```sh
git fetch --prune upstream master
git fetch --prune origin master
git switch master
git merge --ff-only upstream/master
git push origin master:master
```

Stop if the fork `master` cannot be fast-forwarded. Do not force-push it and do not
guess a merge result.

#### 2. Create an isolated worktree

Create a worktree for the current change:

```sh
git worktree add -b gerrit/phase1-change-a \
  /home/jeff/ucblogo-copilot/.worktrees/gerrit-phase1-change-a master
```

Use a different branch and worktree for each change. Never edit the frozen `wasm`
snapshot.

#### 3. Install the Gerrit Change-Id hook

In the worktree:

```sh
mkdir -p .gerrit-hooks
curl -fsS https://review.gerrithub.io/tools/hooks/commit-msg \
  -o .gerrit-hooks/commit-msg
chmod 755 .gerrit-hooks/commit-msg
git config --worktree core.hooksPath \
  /home/jeff/ucblogo-copilot/.worktrees/gerrit-phase1-change-a/.gerrit-hooks
```

Keep the hook in the worktree only. Do not remove or rewrite an existing
`Change-Id` footer.

#### 4. Make exactly one reviewable commit

Each Phase 1 Change must represent one upstream GitHub PR or one intentionally
small test/CI capability.

Before committing, verify:

1. The commit has only the current change's semantic diff.
2. It does not accidentally include a lower change.
3. It is buildable and setup-valid.
4. Required tests and CI evidence are included.
5. The commit subject is `Phase 1 Change A: ...`, `Phase 1 Change B: ...`,
   and so on.

Commit normally:

```sh
git add -- <only-the-change-files>
git diff --cached --check
git diff --cached --stat
git commit -m "Phase 1 Change A: Address Sanitizer integration"
```

The commit-msg hook creates or preserves `Change-Id`.

#### 5. Push a WIP Gerrit change

Push the commit to Gerrit for review:

```sh
git push -o wip \
  ssh://n1ywb-1@review.gerrithub.io:29418/n1ywb-1/ucblogo-code \
  HEAD:refs/for/master%topic=wasm-phase1-gerrit-migration
```

Do not push directly to `refs/heads/master`.

The push response gives the Gerrit change number. Record the change number,
patch-set number, Change-Id, and GitHub upstream PR mapping together.

#### 6. Reply to review by creating a new patch set

For a review fix:

```sh
git add -- <fixed-files>
git commit --amend --no-edit
git push \
  ssh://n1ywb-1@review.gerrithub.io:29418/n1ywb-1/ucblogo-code \
  HEAD:refs/for/master%topic=wasm-phase1-gerrit-migration
```

The new commit keeps the same `Change-Id`, so Gerrit appends a patch set to the
same Gerrit change. A previous patch set remains visible and is never hidden.

If the commit subject must change, amend it with `git commit --amend -m ...`;
do not delete the existing `Change-Id` footer.

#### 7. Mark the Gerrit change ready

After the review fixes pass, mark the Gerrit change Ready. Keep WIP off until
the author and reviewer agree that the latest patch set is ready for upstream
export.

Do not click Gerrit Submit. Submission would apply to the GerritHub mirror
repository, not automatically to `jrincayc/ucblogo-code` on GitHub.

#### 8. Export an approved patch set to GitHub

Start an export only after all required checks pass:

1. The Gerrit change is not WIP.
2. The latest patch set is the one being exported.
3. The reviewer has recorded the required approval.
4. Unresolved review comments are resolved or explicitly deferred.
5. The change's declared predecessor changes are merged upstream or included
   in the cumulative branch used for validation.

Fetch the approved patch set:

```sh
git fetch \
  ssh://n1ywb-1@review.gerrithub.io:29418/n1ywb-1/ucblogo-code \
  refs/changes/<last-two-digits>/<change-number>/<patch-set>
```

Create a clean export branch from current upstream master:

```sh
git fetch --prune upstream master
git switch master
git merge --ff-only upstream/master
git switch -c gerrit-export/phase1-change-a/<change-number>-ps<patch-set> master
git cherry-pick FETCH_HEAD
git push origin \
  HEAD:refs/heads/gerrit-export/phase1-change-a/<change-number>-ps<patch-set>
```

Open a GitHub PR from that branch. The branch must contain exactly one commit,
and the PR must show only the current change's isolated diff.

The proposed PR title and body include:

```text
Title: Phase 1 Change A: Address Sanitizer integration

Gerrit change: https://review.gerrithub.io/c/n1ywb-1/ucblogo-code/+/1265483
Gerrit patch set: 1
Change-Id: I790ddab14029f70ac548c90fe8356fe24355009c
GitHub upstream PR: export PR created from approved Gerrit review
CI: <link>
Notes: <brief review/reconciliation summary>
```

The author must use the author-side export script or the documented manual
commands above. The proposed default is author-triggered export after approval,
not automatic polling and not maintainer-side fetch-and-cherry-pick.

#### 9. Let the upstream maintainer squash and merge

The upstream maintainer reviews and squash-merges only after:

1. The Gerrit change is approved.
2. The export GitHub PR's CI is green.
3. The GitHub PR diff is isolated from lower stack changes.
4. The squash commit message retains the original subject and `Change-Id`.

After merge, the author records the merge SHA and export PR URL. The author
posts them as a Gerrit change comment and updates the mapping table.

If existing upstream GitHub PR 212, 289, or 291 are still open, close or redirect
them only after explicit maintainer approval. Never modify or close them as part
of the automatic export script.

#### 10. Rebase or update dependent changes

After a lower change merges upstream:

1. Fetch the new upstream master.
2. Rebase the next open change onto that master.
3. Push a new patch set with the same `Change-Id`.
4. Repeat export only after the latest patch set is approved and green.
5. Do not rewrite or force-push a Gerrit change that is already submitted or
   has been incorporated upstream.

### Upstream maintainer steps

The maintainer does not need Gerrit SSH access or a Gerrit client for the normal
review path.

1. Open the Gerrit change link sent by the author.
2. Review the latest patch set. Gerrit isolates each change to its commit diff.
3. Add inline comments for code problems.
4. Leave the review at `0` or `-1` while work is needed.
5. After the latest patch set is satisfactory, give the project-approved labels,
   such as `Code-Review +2`, and mark the change Ready if the workflow uses WIP.
6. Do not click Gerrit Submit.
7. Open the linked GitHub export PR.
8. Verify its title, isolated diff, CI, and upstream `master` base.
9. Squash and merge when the project accepts the export commit.
10. Keep the original subject and `Change-Id` in the squash commit message.
11. Send or allow the author to record the merge SHA in Gerrit.

If a correction is needed, stop and comment in Gerrit. The author will amend the
same Gerrit change and create a new patch set.

### Repeatability rules

- Use one Gerrit change per upstream export PR.
- Use one commit per Gerrit change.
- Use the same `Change-Id` for every patch set of that change.
- Use the same stack topic for all changes in one Phase.
- Base export PRs on current upstream `master`.
- Merge the export PRs in stack order.
- Never submit a Gerrit change to the GerritHub mirror as a substitute for the
  upstream GitHub merge.
- Never edit existing GitHub PR bodies or close existing PRs by script without
  explicit maintainer approval.
- Keep a mapping from Phase 1 Change letter to GitHub upstream PR and Gerrit
  change number.

## Proposed phases

### 1. Synchronize the fork and lock a migration baseline

In the upstream source submodule, which is the only repository used for source work:

1. Fetch `upstream` and `origin`.
2. Verify the target fork and upstream SHAs.
3. Update `n1ywb-1/ucblogo-code/master` from `jrincayc/ucblogo-code/master` using a fast-forward-only operation.
4. Push the synchronized `master` to the fork origin.
5. Record the exact before and after SHAs in the plan evidence.
6. Stop if the synchronization cannot be fast-forwarded cleanly; do not guess or force-push.

Existing GitHub PR branches and open upstream PRs are read-only inputs. This phase does not edit, close, merge, redraft, retarget, or comment on them.

### 2. Create an isolated cumulative Gerrit worktree

Create a fresh branch in a separate worktree based on synchronized fork `master`, not on `wasm`, existing integration branches, or a GitHub PR head.

Use a descriptive local branch such as:

```text
gerrit/wasm-phase1-migration
```

Keep the existing worktrees and branches unchanged until migration QA passes.

Install or verify the Gerrit `commit-msg` hook in this worktree so every commit gets a stable `Change-Id`. The hook must remain in the migration worktree only.

### 3. Inventory the existing PR set without modifying it

For each active migration candidate, record:

- GitHub PR number and stable URL.
- Head SHA and current merge base.
- Raw commit range and per-commit author/message.
- Semantic diff relative to the immediately preceding PR in the desired Gerrit chain.
- Tests and CI scope represented by the PR.
- One or more setup-valid validation commands.
- Dependencies on merged or open PR predecessors.

Do not infer a PR's semantic diff from a PR branch that also contains lower-stack commits. Derive each PR's isolated hunk set against the immediately preceding approved stack state.

### 4. Pilot Phase 1 Change B / GitHub upstream PR 289 as one Gerrit change

Recreate Phase 1 Change A / GitHub upstream PR 212 as the first commit on the cumulative branch, then place Phase 1 Change B / GitHub upstream PR 289 after it.

For the pilot:

- Base it directly on synchronized fork `master`.
- Preserve the complete PR scope: wx smoke, Pillow, CI-owned baselines, and reviewable image artifacts.
- Preserve test and CI behavior.
- Add one stable `Change-Id`.
- Push as WIP initially to:

```text
refs/for/master%topic=wasm-phase1-gerrit-migration
```

- Capture the Gerrit change number and patch-set 1 URL.
- Verify Gerrit is the fork project and not upstream GitHub PR state.
- Verify the change file list and diff contain only GitHub upstream PR 289's isolated capability.
- Verify GitHub Actions reuse or identify the exact missing CI bridge before marking the pilot ready.

Do not publish or circulate a Gerrit link until the isolated diff and CI evidence are reviewed.

### 5. Extend the cumulative chain

After the pilot passes, recreate the remaining active changes in implementation order:

1. Phase 1 Change A / GitHub upstream PR 212: corrected ASAN/fake-stack prerequisite.
2. Phase 1 Change B / GitHub upstream PR 289: wx smoke and CI-owned visual baselines.
3. Phase 1 Change C / GitHub upstream PR 291: Python native-result grader.
4. Phase 1 Change D / GitHub upstream PR 292: terminal objects CI.
5. Phase 1 Change E / GitHub upstream PR 295: terminal no-objects CI.
6. Phase 1 Change F / GitHub upstream PR 296: PTY smoke CI.
7. Phase 1 Change G / GitHub upstream PR 297: terminal ASAN CI.
8. Phase 1 Change H / GitHub upstream PR 298: wx ASAN CI.
9. Phase 1 Change I / GitHub upstream PR 299: expanded native suite.

Create one commit and one Gerrit change per PR. Keep each commit parented to the immediately preceding commit. Assign the same topic to the entire chain.

GitHub upstream PR 212 remains Phase 1 Change A even though it incorporates historical GitHub upstream PR 283. GitHub upstream PR 290 and PR 301 remain merged baseline ancestry and are not duplicated in this Gerrit stack.

### 6. Reuse GitHub Actions without touching existing PRs

The chosen CI approach is to reuse GitHub Actions, not introduce a separate Gerrit CI system for the pilot.

Before implementation, prove that the fork repository can execute a test workflow from the cumulative Gerrit stack. The preferred mechanisms, in priority order, are:

1. A GerritHub/GitHub mirror bridge that automatically exposes a change commit to GitHub Actions.
2. A dedicated normal branch named for the cumulative migration branch, pushed to the fork only, which triggers the existing Actions workflows.
3. A reviewer-driven `workflow_dispatch` that tests an explicit Gerrit patch-set ref or commit SHA.

No existing upstream or fork PR may be updated merely to carry CI. If no bridge can test Gerrit patch-set refs directly:

- Run GitHub Actions against the cumulative integration branch.
- Run the smallest applicable local or hosted native matrix for each isolated commit.
- Record that aggregate CI and isolated-change CI are distinct validation evidence.

At minimum, verify the CI decisions do not mark a setup failure as a passing test. Missing reports, empty reports, timed-out reports, and suite setup errors must remain hard failures.

### 7. Push and review the stack

Push the cumulative branch range to the Gerrit fork project:

- Target branch: `master`.
- Transport: SSH.
- Destination: `refs/for/master`.
- Topic: `wasm-phase1-gerrit-migration`.
- Initial mode: WIP/private only if GerritHub permissions support it.

Record the exact Gerrit URLs and change numbers in the tracker.

For later patch sets:

- Amend the same commit.
- Preserve its `Change-Id`.
- Push only that change to `refs/for/master`.
- Do not recreate lower changes unless their commits or parent ancestry have changed.
- If the target fork master advances, rebase the cumulative suffix and push new patch sets at the affected changes.

Use the Gerrit MCP tools for read and review workflow:

- Search changes and verify topic ownership.
- Retrieve change details, commit messages, file lists, diffs, and comments.
- Retrieve relation-chain data and submitted-together sets.
- Post draft comments for review findings.
- Publish drafts only under explicit approval.
- Move changes to ready or abandon them only after explicit approval.

## Next steps after the dry run

The following steps shall not start until the dry-run acceptance matrix passes and
the human approves the remaining workflow choices.

### 1. Approve the export contract

Approve:

- Export trigger.
- Required Gerrit approval label.
- Squash-and-merge behavior.
- Existing GitHub PR disposition.
- Bidirectional link format.
- Reconciliation comment owner.

Record the decisions in this document and the migration tracker before implementation.

### 2. Implement and test the author export command

Add a repository-approved export tool to the host wrapper:

```text
scripts/gerrit-export-change.py
```

Before real use, it must pass every dry-run acceptance test:

- Read-only plan mode.
- Apply mode behind explicit confirmation.
- Exact repository and Gerrit project checks.
- WIP and approval checks.
- Latest patch-set check.
- Change-Id check.
- Isolated-diff check.
- Existing-PR no-touch guard.
- Reconciliation output.
- Failure before merge or close operations.

The script shall not create PRs automatically unless that trigger is explicitly
approved.

### 3. Export the pilot in dependency order

After the real workflow decisions are approved:

1. Export Phase 1 Change A / GitHub upstream PR 212.
2. Let upstream squash merge it on GitHub.
3. Record the merge SHA and export PR URL.
4. Add the reconciliation evidence to Gerrit Change 1265483.
5. Rebase and export Phase 1 Change B / GitHub upstream PR 289.
6. Let upstream squash merge it.
7. Reconcile Gerrit Change 1265480.
8. Rebase and export Phase 1 Change C / GitHub upstream PR 291.
9. Let upstream squash merge it.
10. Reconcile Gerrit Change 1265481.

Do not export a dependent change until the author has reconciled and rechecked its
new parent base after the lower merge.

### 4. Existing GitHub PR disposition

GitHub upstream PR 212, 289, and 291 remain untouched during the export pilot unless
the human and upstream maintainer explicitly approve a different disposition.

Possible dispositions require separate approval:

- Leave open as historical links.
- Add a final comment with the Gerrit change and export PR links.
- Repoint the PR to the exported branch.
- Close the PR after confirming the equivalent export PR merge.

The export script shall never perform any close or redirect operation.

### 5. Extend from Change C to Change I

After the pilot completes, recreate and export one change at a time:

1. Phase 1 Change D / GitHub upstream PR 292.
2. Phase 1 Change E / GitHub upstream PR 295.
3. Phase 1 Change F / GitHub upstream PR 296.
4. Phase 1 Change G / GitHub upstream PR 297.
5. Phase 1 Change H / GitHub upstream PR 298.
6. Phase 1 Change I / GitHub upstream PR 299.

Before each export:

- Refresh upstream master.
- Rebase the affected change and only its descendants.
- Push new patch sets with the same Change-Ids.
- Run or verify cumulative CI.
- Require approval on the latest patch sets.
- Open one isolated GitHub export PR.
- Squash merge in stack order.
- Reconcile the Gerrit change and mapping table.

## Review and isolation QA

The migration is complete only when all of these pass:

- The fork master is synchronized with upstream master.
- Existing GitHub PRs are byte-for-byte unchanged.
- Every active candidate appears as exactly one Gerrit change.
- The Gerrit change count matches the migrated PR count.
- Every change has the intended parent, topic, base, and `Change-Id`.
- The diff for each change equals the intended PR's isolated diff.
- Gerrit relation-chain and submitted-together views show the correct order.
- The cumulative branch builds and tests on synchronized master.
- GitHub Actions either runs directly on each Gerrit patch set or has separately documented cumulative-branch evidence.
- No setup failure or aggregate process success is accepted as passing test evidence.
- Individual passed, failed, skipped, missing, empty, timed-out, and setup-failed cases remain visible.
- The existing historical branches and worktrees remain available and unchanged.

## Non-goals

This migration plan does not yet include:

- Upstream implementation phases 3 through 8.
- Editing or closing the existing GitHub PRs.
- Changing upstream GitHub `master`.
- Pushing directly to `master` on Gerrit.
- Merging, submitting, abandoning, or closing Gerrit changes.
- Publishing draft review comments.
- Approving or rejecting upstream Python/Pillow tooling.
- Updating the frozen `wasm` snapshot.
- Adding host-wrapper, Gerrit, or CI tooling to upstream source beyond the recreated PR scopes.

## Stop conditions

Stop and raise an andon instead of continuing if:

- The fork master cannot be synchronized to upstream master by fast-forward.
- A candidate PR cannot be represented as one setup-valid, independently understandable change.
- Rebasing a lower change would rewrite a change that is already central or approved.
- Gerrit authentication or push permissions fail.
- GerritHub does not permit the intended project/topic behavior.
- GitHub Actions cannot establish a defensible bridge for the cumulative branch or patch sets.
- The isolated diff contains changes from a lower PR or unrelated implementation work.
- A test cannot distinguish setup failure from test failure.

## Execution todo set

1. Synchronize the fork baseline.
2. Create the isolated worktree and commit-message hook.
3. Audit and map the active GitHub PR set.
4. Recreate Phase 1 Change A / GitHub upstream PR 212, then Phase 1 Change B / GitHub upstream PR 289, as WIP Gerrit changes.
5. Prove GitHub Actions feedback and isolated-change rendering.
6. Recreate Phase 1 Changes C-I / GitHub upstream PR 291, 292, 295, 296, 297, 298, and 299.
7. Verify the cumulative stack, topic, relation chain, and isolated diffs.
8. Present the change links and review evidence for maintainer approval before any submit or merge.

<!-- Co-authored by GitHub Copilot. Scope: Gerrit migration workflow. Model: MAI Code 2 Flash; reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs available. -->
