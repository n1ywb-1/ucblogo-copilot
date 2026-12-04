# Handoff: Finish PR 2 Review Repairs

**Status:** Saved for a fresh agent
**Created:** 2026-12-04 (UTC)
**Source repository:** `/home/jeff/ucblogo-copilot/ucblogo-code`
**Branch:** `pr1-wx-smoke`
**PR head at handoff:** `e8329c40d0c8e289525ea37805a4c1b9f90b6d97`
**PR:** `n1ywb-1/ucblogo-code#2`

## Required handoff inputs

- [QA defect record](../reports/wasm-pr1-review-defect-report-2026-12-04.md)
- [Review repair plan](../plans/wasm-upstream-pr-1-review-fix-plan.md)
- Existing live CI run and artifact recorded by the PR and test report

## Current state

- The source checkout is clean at the stated PR head.
- The branch is pushed to `origin` and four commits ahead of upstream master.
- Nine current inline review threads are unresolved.
- General security/test-format review remains open.
- The Xvfb Xauthority issue is the only reportable security vulnerability:
  medium severity, confidence 9/10.
- No PR review thread was resolved.
- No upstream PR was created.
- The existing awk UnitTests grader remains unchanged.
- The `<&>` case is acceptable and remains in scope as literal-output
  protection.
- Function/decorator organization is a future advisory preference, not a PR 1
  blocker or implementation requirement.

## Host-wrapper staging correction

The user staged the `ucblogo-code` submodule gitlink while preserving the
handoff work, then recognized that the staging intent was uncertain and
unstaged it.

The assistant subsequently determined that the host handoff should record the
exact reviewed source revision. Therefore, the handoff commit may intentionally
include this submodule pointer:

`e8329c40d0c8e289525ea37805a4c1b9f90b6d97`

The fresh agent shall:

1. Verify the submodule pointer matches the PR head before using it.
2. Do not stage or commit unrelated dirty host files:
   - `.github/workflows/development-orchestration.md`
   - `docs/research/README.md`
3. Do not include the unrelated cloud-agent handoff incident file unless the
   user explicitly asks for it.
4. Reconsider a new submodule pointer after repair commits; the host wrapper
   should be updated only when the PR repair revision is intentionally recorded.

## Fresh-agent authorization

The next agent may:

- investigate and implement only the review-repair plan;
- run focused unit, native wx, and live fork-CI checks;
- commit new repair commits locally;
- push only `pr1-wx-smoke` to `origin`;
- reply to and resolve PR threads after exact-revision evidence exists.

The next agent shall not:

- amend commits already pushed;
- change PR scope to include C/Web/HTML-string behavior;
- create an upstream PR;
- modify unrelated host-wrapper process files;
- resolve threads based only on this plan;
- silently refresh approved baselines.

## Handoff completion message

Return:

1. exact starting and final SHAs;
2. files changed and commit IDs;
3. defect-to-commit mapping;
4. focused, local, and live CI results;
5. unresolved blockers and residual risks;
6. thread resolution state;
7. host-wrapper submodule pointer decision;
8. whether an additional human approval is required.

<!-- Co-authored by GitHub Copilot. Scope: fresh-agent PR #2 review repair handoff. -->
