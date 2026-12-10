# Gerrit Migration Plan for the WASM Upstream Phase 1 Stack

## Decision

Use `n1ywb-1/ucblogo-code` on GerritHub as the pilot review repository. Recreate the existing upstream-review work in Gerrit as a fork-based stack, while leaving every existing GitHub PR and its branches unchanged.

The fork baseline will be synchronized with the latest `jrincayc/ucblogo-code/master` before the migration branch is created.

## Verified context

- Gerrit SSH access is working for `n1ywb-1@review.gerrithub.io`.
- GerritHub currently exposes `n1ywb-1/ucblogo-code`; the upstream project name has not yet been verified as a GerritHub project.
- Before the Gerrit migration, fork `origin/master` was `e0fa9cbe1a2c14c425d54768a35143b07e10cc81` and upstream `upstream/master` was `46691a10f38a7598a6df77ed00c0b1a89c6eea76`; their merge base was `9759803a0c0af198a1937c04014b0ee2339ffab5`.
- The fork master was reset to the exact upstream SHA `46691a10f38a7598a6df77ed00c0b1a89c6eea76`. The pre-reset fork tip `e0fa9cbe1a2c14c425d54768a35143b07e10cc81` is retained on [`backup/fork-master-pre-gerrit-2026-12-10`](https://github.com/n1ywb-1/ucblogo-code/tree/backup/fork-master-pre-gerrit-2026-12-10) for rollback and recovery.
- The existing repository tracker identifies these open migration candidates:
  - Phase 1 PR 0 / upstream PR 212: Address Sanitizer integration.
  - Phase 1 PR 1 / upstream PR 289: wx smoke and CI-owned visual baselines.
  - Phase 1 PR 3 / upstream PR 291: Python native-result grader.
  - Phase 1 PR 4 / upstream PR 292: terminal objects CI.
  - Phase 1 PR 5 / upstream PR 295: terminal no-objects CI.
  - Phase 1 PR 6 / upstream PR 296: native PTY smoke CI.
  - Phase 1 PR 7 / upstream PR 297: terminal ASAN CI.
  - Phase 1 PR 8 / upstream PR 298: wx ASAN CI.
  - Phase 1 PR 9 / upstream PR 299: expanded native suite.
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
  <- commit PR 212 (Phase 1 PR 0)
     <- commit PR 289 (Phase 1 PR 1)
        <- commit PR 291 (Phase 1 PR 3)
           <- commit PR 292 (Phase 1 PR 4)
              <- commit PR 295 (Phase 1 PR 5)
                 <- commit PR 296 (Phase 1 PR 6)
                    <- commit PR 297 (Phase 1 PR 7)
                       <- commit PR 298 (Phase 1 PR 8)
                          <- commit PR 299 (Phase 1 PR 9)
```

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

- [Change 1265483: Phase 1 PR 0: Address Sanitizer integration](https://review.gerrithub.io/c/n1ywb-1/ucblogo-code/+/1265483) — patch set 1 commit `bea32d2f47ab64832c1752f5dfda8dfea011f137`, with `Change-Id` `I790ddab14029f70ac548c90fe8356fe24355009c`.
- [Change 1265480: Phase 1 PR 1: Add native wx smoke and CI-owned visual baselines](https://review.gerrithub.io/c/n1ywb-1/ucblogo-code/+/1265480) — patch set 2 commit `0b29bc55a65edd103834339b98e362c4bb680b98`, with `Change-Id` `I0f793d12ee73cb873a0208c9ec4b2a654e9509f2`.
- [Change 1265481: Phase 1 PR 3: Replace native AWK result grading with Python](https://review.gerrithub.io/c/n1ywb-1/ucblogo-code/+/1265481) — patch set 2 commit `e05f983b44513e6cb1cc33f8ec6f4a4d1b6093b0`, with `Change-Id` `Ifdf7333a49c098b825793421112d066618cfae6f`.

The parent chain is linear:

```text
46691a10f38a7598a6df77ed00c0b1a89c6eea76
  <- bea32d2f47ab64832c1752f5dfda8dfea011f137
     <- 0b29bc55a65edd103834339b98e362c4bb680b98
        <- e05f983b44513e6cb1cc33f8ec6f4a4d1b6093b0
```

Gerrit reports all three changes as WIP, open, and on the same topic. Its related-change and submitted-together views show PR 212 as the parent of PR 289, and PR 289 as the parent of PR 291.

Validation evidence:

- PR 291's 25 Python grader tests pass.
- Strict `mypy --strict` passes for the three recreated Python source/test files.
- A fresh wx objects build passes with `HAVE_WX 1`.
- The local native unit report grades 94 passed, zero failed, and zero error.
- Upstream PR 212's [GitHub Actions run 48460324709](https://github.com/jrincayc/ucblogo-code/actions/runs/48460324709) passed terminal objects, terminal no-objects, wx, and PTY jobs.
- The CI baselines in upstream PR 289's [GitHub Actions run 48443898745](https://github.com/jrincayc/ucblogo-code/actions/runs/48443898745) pass all five smoke stages with 0.000000% mismatch.
- The SHA-256 hashes of the five PR 289 Gerrit commit baselines exactly match the PNG baselines in that CI artifact.
- Local desktop visual mismatches are environment-dependent pixel/window-decoration drift and are not used as replacements for CI-owned baselines.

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

### 4. Pilot PR 289 as one Gerrit change

Recreate upstream PR 212 PR 0 as the first commit on the cumulative branch, then place upstream PR 289 after it.

For the pilot:

- Base it directly on synchronized fork `master`.
- Preserve the complete PR scope: wx smoke, Pillow, CI-owned baselines, and reviewable image artifacts.
- Preserve test and CI behavior.
- Add one stable `Change-Id`.
- Push as WIP initially to:

```text
refs/for/master%topic=wasm-phase1-gerrit-pilot
```

- Capture the Gerrit change number and patch-set 1 URL.
- Verify Gerrit is the fork project and not upstream GitHub PR state.
- Verify the change file list and diff contain only PR 289's isolated capability.
- Verify GitHub Actions reuse or identify the exact missing CI bridge before marking the pilot ready.

Do not publish or circulate a Gerrit link until the isolated diff and CI evidence are reviewed.

### 5. Extend the cumulative chain

After the pilot passes, recreate the remaining active changes in implementation order:

1. PR 212: corrected ASAN/fake-stack prerequisite, already represented by PR 0.
2. PR 289: wx smoke and CI-owned visual baselines.
3. PR 291: Python native-result grader.
4. PR 292: terminal objects CI.
5. PR 295: terminal no-objects CI.
6. PR 296: PTY smoke CI.
7. PR 297: terminal ASAN CI.
8. PR 298: wx ASAN CI.
9. PR 299: expanded native suite.

Create one commit and one Gerrit change per PR. Keep each commit parented to the immediately preceding commit. Assign the same topic to the entire chain.

PR 212 remains a separate PR 0 review even though it incorporates historical PR 283. PR 290 and PR 301 remain predecessor baselines from synchronized master and are not duplicated.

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
4. Recreate PR 212 PR 0, then PR 289 PR 1, as WIP Gerrit pilot changes.
5. Prove GitHub Actions feedback and isolated-change rendering.
6. Recreate PR 291, PR 292, PR 295, PR 296, PR 212, PR 297, PR 298, and PR 299.
7. Verify the cumulative stack, topic, relation chain, and isolated diffs.
8. Present the change links and review evidence for maintainer approval before any submit or merge.

<!-- Co-authored by GitHub Copilot. Scope: Gerrit migration workflow. Model: MAI Code 2 Flash; reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs available. -->
