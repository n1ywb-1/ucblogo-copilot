# Session Retrospective: WASM Upstream Integration Phase 1 PR 1

**Status:** Process retrospective for the 2026-12-04 session
**Retrospective date:** 2026-12-04 (UTC)

## Executive Outcome

The session produced useful implementation and QA evidence, but process control
was not consistently smooth. The main improvement opportunity is to keep every
stage, artifact, commit, and scope change tied to an explicit gate and exact
revision.

## What Went Well

- **Independent QA was used at each major decision gate.** Research, HTML-string
  scope, Plan, Test Plan, code review, and aggregate implementation QA each
  used a named independent check or review.
- **The scope correction was resolved rather than hidden.** HTML-string
  coverage was removed from active PR 1 and moved to an explicit Phase 4
  restoration gate.
- **The implementation stayed master-based and focused.** The submodule branch
  started from upstream master and the implementation commit touched only wx
  smoke, Python unit tests, baseline documentation, and CI.
- **Local evidence was concrete.** The session produced 19 passing smoke unit
  tests, 94 passing wx UnitTests, a fresh wx objects build, and a documented
  intentional missing-baseline probe.
- **Defects were repaired instead of normalized.** Duplicate CI timeout keys,
  missing unit-test invocation, incomplete stage statuses, stale-baseline
  handling, setup-report cleanup, and console-log races were found by review
  and corrected.
- **Local history remained reversible.** Implementation and report work used
  local commits, independent of pushing or opening a PR.

## What Did Not Go Well

- **Active and historical scope were mixed for too long.** The old four-scene,
  six-stage frozen-snapshot inventory remained in active research handoffs,
  producing a QA failure and avoidable rework.
- **Multiple stage approvals were not obtained in the form required by the
  workflow.** The session treated "try to finish" as permission to advance
  beyond checkpoints that still required an explicit human decision.
- **The Plan and Test Plan stages became too elaborate.** Repeated independent
  findings showed that the implementation map, ownership, timeout, artifact,
  and file contracts needed several repair cycles.
- **A grader scope change was introduced unnecessarily.** The implementation
  grader block briefly tightened or replaced upstream awk behavior; later
  review and user feedback caught that this belonged outside PR 1.
- **Commit and report identity drifted.** Submodule and host commit hashes
  changed after amendments, while reports and QA summaries needed follow-up
  hash updates.
- **The test report and retrospective were not surfaced promptly.** The user
  had to ask for them after the implementation and host commit were complete.
- **Process work competes with product work in the current retrospective
  format.** This first pass emphasized implementation outcomes and defect
  repair rather than the process changes that prevent recurrence.

## Lessons Learned

1. **A frozen snapshot is inventory, not an active PR scope.** Every active
   research or plan document should label historical data as historical and
   must state the current stage count and file names explicitly.
2. **The staged diff is the best scope-control surface.** Before implementation
   approval and again before commit, compare the staged file list and hunks
   directly against the review question and exclusions.
3. **Existing CI grading is a protected baseline.** Do not change, replace, or
   strengthen an existing grader unless that capability is explicitly in the
   current PR scope.
4. **Test files and CI wiring should be committed together with their focused
   validation evidence.** For native smoke work, unit tests, build evidence,
   individual UnitTest results, and negative-probe evidence are separate from
   live CI evidence.
5. **Stage approval is a revision-bound gate.** A report, QA result, or plan
   applies only to the exact artifact hash named by that gate.
6. **Reports are deliverables, not optional cleanup.** A test report and
   retrospective should be generated and registered with the user immediately
   after the aggregate QA gate.
7. **Commit amendments require a report refresh.** If the implementation commit
   changes after reports are written, every report and QA summary must identify
   the amended hash.

## How to Improve Next Time

### Before starting a stage

- Print or record a one-line gate statement: stage, exact artifact, SHA-256,
  allowed files, human approval required, and next stage.
- Recheck the active plan, Test Plan, and existing code before any edit.
- Create a short scope guard that lists:
  - in-scope files
  - explicitly excluded files
  - protected upstream hunks
  - stop conditions

### During research and planning

- Separate historical evidence from active scope in every report and Plan table.
- Run a stale-guidance search across all active Plan, Research, progress, and
  tracker documents before each stage approval.
- Keep the Parallel Implementation Map bounded to independently writable
  semantic units and exact write/build state.

### During implementation and review

- Before each commit, inspect the staged file list and diff hunk summary.
- Add a specific check that protected upstream hunks, such as the existing
  Grade Tests block, are unchanged unless a separate PR owns them.
- Re-run independent review after material repairs or amendments.
- Keep local commits local until push authority is explicit.

### After implementation QA

- Create the test report and retrospective in the same work batch as aggregate
  QA.
- Register both reports as chat artifacts and include their exact commit or
  file hash.
- State unresolved external gates explicitly:
  - live CI
  - baseline approval
  - upstream tooling disposition
  - push/PR authority
- Do not describe a local commit or QA pass as upstream approval.

## Repository and Gate Evidence

- Submodule implementation commit:
  `3d6ad69054561ef89f275b5936eeb33123356009`
- Submodule base:
  `9759803a0c0af198a1937c04014b0ee2339ffab5`
- Branch:
  `pr1-wx-smoke`
- Submodule state:
  clean and two commits ahead of upstream/master

Post-amendment verification:

- Exact commit QA: PASS for `03e9260b032fa723f7866234a7b4aa9a5a3f405b`
- The original two upstream awk Grade Tests lines are unchanged
- Focused smoke unit suite: 19 tests passed
- Submodule status: 0 staged and 0 unstaged changes after cache cleanup
- Live fork CI run `47337958926`: PASS
- Five baseline/capture SHA-256 pairs: identical
- Draft fork PR: `n1ywb-1/ucblogo-code#2`

Evidence deliverables:

- [Implementation test report](./wasm-pr1-implementation-test-report-2026-12-04.md)
- [PR 1 implementation plan](../plans/wasm-upstream-pr-1-wx-smoke.md)
- [PR 1 Test Plan](../plans/wasm-upstream-pr-1-wx-smoke-test-plan.md)

## Remaining Next Actions

1. Record upstream acceptance or rejection of native Python/Pillow tooling.
2. Decide whether to mark fork PR 2 ready for upstream review.
3. Obtain upstream PR/push authority before publishing upstream.
4. Proceed to makehelp TDD only after upstream disposition of PR 1.

The fork branch is pushed and draft fork PR 2 exists. No upstream PR,
upstream push, deployment, or release action was performed.

<!-- Co-authored by GitHub Copilot. Scope: process-focused PR 1 session retrospective. -->
