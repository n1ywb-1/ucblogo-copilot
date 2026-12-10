# Pure-Logo Unit-Test Grader — Planning

- Task ID: `PURE-LOGO-GRADER-2026-12-09`
- UTC start: `2026-12-09T21:42:00Z`
- Current gate: **TDD Implementation — human implementation approval received**
- Implementation: approved and starting under the TDD gate
- Host repository: `n1ywb-1/ucblogo-copilot`
- Host worktree: `/home/jeff/ucblogo-copilot`
- Host branch: `main`
- Host HEAD: `03061976b73cfae49fac359922d373c3166449f9`
- Source worktree: `/home/jeff/ucblogo-copilot/ucblogo-code`
- Source branch: `experiment/pure-logo-test-grader`
- Source revision: `24cb7201928635cebcec4aee1833e1f5212e83a0`
- Plan artifact:
  `docs/plans/pure-logo-unit-test-grader-draft.md`
- Plan SHA-256:
  `e7e6772d488ec7c88dc325fe983af4ecc741aa030015140b3ac27548bf3961b7`
- Test Plan artifact:
  `docs/plans/pure-logo-unit-test-grader-test-plan-draft.md`
- Test Plan SHA-256:
  `30dec905c80890e7b858bdb7b83086761c3e87b81c440f8fea45490c3fe08a77`

## Task Preflight Card

```text
Task Preflight Card
- Repository identity: n1ywb-1/ucblogo-copilot
- Repository path: /home/jeff/ucblogo-copilot
- Worktree path: /home/jeff/ucblogo-copilot
- Branch: main
- Exact base SHA: 03061976b73cfae49fac359922d373c3166449f9
- Dirty state: host Plan/research files are task-owned; ucblogo-code is clean on its experiment branch
- Target artifacts:
  - docs/plans/pure-logo-unit-test-grader-draft.md
  - docs/workflow-runs/PURE-LOGO-GRADER-2026-12-09.md
- Allowed files: host Plan and workflow-run artifacts only
- Excluded/protected files: ucblogo-code source, tests, C, Makefiles, workflows, generated artifacts, commits, branches, implementation work
- Edit permission: host Plan/workflow artifacts only
- Commit permission: none
- Push permission: none
- PR permission: none
- Required skills/instructions: research handoff, Markdown formatting, development orchestration
- Current task/stage/revision: Plan / 24cb7201928635cebcec4aee1833e1f5212e83a0
- Verification evidence: four bounded research reports and independent Planning-stage QA
```

## Scope Guard Card

```text
Scope Guard Card
- Active scope: formalize Plan-stage tasks, dependencies, acceptance criteria, runtime gates, and implementation boundaries
- Active/historical evidence: draft Plan, three initial research reports, timeout feasibility report, and existing Python grader plan
- Allowed files:
  - docs/plans/pure-logo-unit-test-grader-draft.md
  - docs/workflow-runs/PURE-LOGO-GRADER-2026-12-09.md
- Excluded files: ucblogo-code source/test/C/Makefile/workflow/build artifacts
- Protected files/hunks: existing Python grader plan, unrelated host changes, and unrelated submodule work
- Stop conditions: scope drift, protected-hunk change, revision mismatch, missing QA, implementation edit, or active Andon
- Human approval boundaries: approve only this Plan and revision; implementation remains a separate approved gate
- Expected staged-diff shape: host Plan/workflow artifacts only
```

## Evidence Identity Card

```text
Evidence Identity Card
- Repository identity (exact owner/name): n1ywb-1/ucblogo-copilot
- Worktree path (exact): /home/jeff/ucblogo-copilot
- Branch (exact): main
- Exact artifact or commit/hash: Plan SHA-256 e7e6772d488ec7c88dc325fe983af4ecc741aa030015140b3ac27548bf3961b7
- Target scope (exact files/hunks/stage): Plan-stage host artifacts
- Target revision (exact SHA or hash): 24cb7201928635cebcec4aee1833e1f5212e83a0
- Commands/results: git/status/revision checks, research reads, Markdown formatting, and Plan QA
- Checker/role: Development QA
- Verdict: pending revised-Plan QA
- Approval state: Pending
- Linked NCR or N/A: N/A
- Timestamp (UTC or named timezone): 2026-12-09 UTC
```

## Plan Deliverable

The authoritative Plan is
[Pure-Logo Unit-Test Runner and Timeout Event](../plans/pure-logo-unit-test-grader-draft.md).

The Plan requires a pure-Logo runner to own suite execution, individual status
classification, aggregation, timeout classification, report completion, and final
pass/fail state.

The Plan preserves a narrow C boundary:

- C-owned one-shot timer arm/disarm.
- Async-signal-safe pending-event marking.
- Evaluator dispatch at a sequence boundary.
- Optional numeric `BYE` status or a separately named exit primitive.

The host owns launch, outer watchdog, process status, crash/signal detection,
report capture, and CI artifacts. It does not grade individual test records.

## Research Basis

- [Logo harness shortcomings](../research/logo-unit-test-harness-shortcomings-2026-12-09.md)
- [Python grader replacement](../research/python-grader-logo-replacement-2026-12-09.md)
- [WASM/native applicability](../research/pure-logo-test-grader-2026-12-09.md)
- [Timeout action feasibility](../research/timeout-action-feasibility-2026-12-09.md)
- [Existing Python grader plan](../plans/wasm-upstream-pr-3-python-grader.md)

The timeout report is `Partial`, not a runtime feasibility verdict. Live timer
delivery, cancellation, nested unwind, GC/evaluator interaction, WX/platform
behavior, and process exit status remain implementation-gate evidence requirements.

## Parallel Implementation Map

The Plan maps `PL01` through `PL10`, with `PL01`/`PL02`/`PL03` on the Logo runner
path, `PL04`/`PL05` on C timeout delivery, `PL06` on exit status, `PL07` on host
integration, `PL08` on distribution, and `PL09`/`PL10` on serial integration/review.

The critical path is `PL01 -> PL02 -> PL03 -> PL07 -> PL09 -> PL10`, with
`PL04 -> PL05 -> PL03` for C timeout delivery. C timer and evaluator work is
serial-only within that packet because pending state, GC/evaluator boundaries,
and timeout catch are tightly coupled.

## Acceptance

Plan acceptance requires:

1. The implementation map is acyclic and worker-ready.
2. Dependencies, ownership, readiness, focused checks, and integration owners are explicit.
3. Logo, C, host, and excluded scopes do not overlap ambiguously.
4. Runtime-validation blockers remain explicit rather than assumed resolved.
5. Independent Planning-stage QA passes against the exact Plan artifact.
6. The human approves this exact Plan and revision before Test Planning or implementation.

## Implementation Gate

- Plan approval: received.
- Test Plan QA: PASS.
- Test Plan approval: received.
- Implementation approval: received.
- NCR #43 remains open for final human disposition, but the correction evidence
  was independently QA-verified and is not an active Andon.
- Push and PR authority remain absent.

## Human Approval State

- Plan: **Approved** on `2026-12-09` for Plan SHA-256
  `e7e6772d488ec7c88dc325fe983af4ecc741aa030015140b3ac27548bf3961b7`.
- Test Plan: **Approved** on `2026-12-09` for Test Plan SHA-256
  `30dec905c80890e7b858bdb7b83086761c3e87b81c440f8fea45490c3fe08a77`.
- Implementation: **Approved** on `2026-12-09T11:04:08Z` for the exact experimental
  branch and revision `experiment/pure-logo-test-grader` /
  `24cb7201928635cebcec4aee1833e1f5212e83a0`.

## Upstream Maintainer Brief

- Preserve existing Logo suite execution and `Ok`/`Failed`/`Error` compatibility.
- Move suite aggregation and timeout classification into a strengthened Logo runner.
- Use only narrowly scoped C timeout-event and optional exit-status support,
  verified by native timeout, cancellation, catch, callback-safety, and exit tests.
- Keep launch, watchdog, process status, crash reporting, artifacts, and CI outside
  the Logo suite, with live timer and evaluator residual risk explicitly bounded.
- Exclude Web Edition, Node-specific behavior, external-language grading, and unrelated interpreter work.

## QA and Check Results

### QA-2026-12-09-001 — Revised Pure-Logo Grader Plan QA

- UTC timestamp: `2026-12-09T21:46:35Z`
- Task/session: `PURE-LOGO-GRADER-2026-12-09`
- Stage/scope: Plan / [Plan artifact](../plans/pure-logo-unit-test-grader-draft.md) and this workflow record
- Check type: Independent QA
- Owner/checker: Development QA, read-only
- Result: **FAIL**
- Target revision/artifact:
  Host `03061976b73cfae49fac359922d373c3166449f9`,
  submodule `24cb7201928635cebcec4aee1833e1f5212e83a0`,
  Plan pre-correction SHA-256
  `8a7f260a5656bbe9fa39266df499121872c0f6a92b0e517f0a02f766fa70326a`
- Commands/method:
  Read-only revision, status, submodule, hash, whitespace, link, dependency,
  scope, and implementation-map checks.
- Evidence:
  The timeout evidence is correctly marked `Partial`; C-owned arm/disarm,
  no-FINALLY assumptions, host watchdog boundaries, and no hidden external
  grader are present. The first map left `PL04` through `PL07` ownership too
  broad for implementation-ready QA.
- Findings/corrections:
  Replace generic C/host ownership with exact files or packet boundaries,
  isolated build/worktree state, exact integration/commit ownership, and
  non-overlap validation. Refresh the Plan and workflow identity after repair.
- Residual risks/limits:
  Implementation remains separately gated. No runtime feasibility verdict exists.
  The host gitlink points to `94df3916484a2cd1f08a2437c2df32e04fe05b22`, while
  the submodule worktree HEAD is
  `24cb7201928635cebcec4aee1833e1f5212e83a0`; this mismatch must not be silently
  normalized during implementation.
- Supersedes: None

### QA-2026-12-09-004 — Repaired Pure-Logo Test Plan QA

- UTC timestamp: `2026-12-09T22:01:17Z`
- Task/session: `PURE-LOGO-GRADER-2026-12-09`
- Stage/scope: Test Plan repair / [Test Plan artifact](../plans/pure-logo-unit-test-grader-test-plan-draft.md) and this workflow record
- Check type: Independent QA
- Owner/checker: Development QA, read-only
- Result: **BLOCKED**
- Target revision/artifact:
  Host `03061976b73cfae49fac359922d373c3166449f9`,
  submodule `24cb7201928635cebcec4aee1833e1f5212e83a0`,
  Plan SHA-256
  `e7e6772d488ec7c88dc325fe983af4ecc741aa030015140b3ac27548bf3961b7`,
  blocked Test Plan SHA-256
  `c7e96a352660ef0f538f806b1278875188f0d043ddec871f7d61663bd98a5ffa`
- Commands/method:
  Live revision/status/hash/submodule checks, crosswalk and TC coverage review,
  exact link resolution, source/build identity review, and authority review.
- Evidence:
  The crosswalk, fixture inventory, direct runs, watchdog, report, TC matrix,
  stale-artifact rule, and exclusions passed. The evidence card and runtime
  source/build capture block remained incomplete.
- Findings/corrections:
  Replace the evidence-card placeholder and add atomic host/submodule/build,
  configure, binary, and report identity capture. The repair now targets
  NCR #43.
- Residual risks/limits:
  Live timeout, callback, GC/evaluator, exit, WX, and host watchdog behavior
  remain unverified. NCR #43 and Test Plan human approval remain Pending.
- Supersedes: `QA-2026-12-09-003`

### QA-2026-12-09-005 — NCR #43 Test Plan Repair QA

- UTC timestamp: `2026-12-09T22:05:14Z`
- Task/session: `PURE-LOGO-GRADER-2026-12-09`
- Stage/scope: Test Plan repair / [NCR #43](https://github.com/n1ywb-1/ucblogo-copilot/issues/43)
- Check type: Independent QA
- Owner/checker: Development QA, read-only
- Result: **FAIL**
- Target revision/artifact:
  Host `03061976b73cfae49fac359922d373c3166449f9`,
  submodule `24cb7201928635cebcec4aee1833e1f5212e83a0`,
  Plan SHA-256
  `e7e6772d488ec7c88dc325fe983af4ecc741aa030015140b3ac27548bf3961b7`,
  repaired Test Plan SHA-256
  `13c0cd8ffbae36690399bf5891828c9a1425f111344bee9c099711dca209a6d4`
- Commands/method:
  Live revision/status/hash/submodule checks, evidence-card and runtime identity
  review, PL01–PL10 and TC-01–TC-15 coverage review, link resolution, and scope
  and authority review.
- Evidence:
  The repaired evidence card and runtime identity block were still incomplete:
  NCR #43 was not linked, host status and host-gitlink capture were absent,
  and report source/absolute-path binding was incomplete. NCR #43 was stale.
- Findings/corrections:
  Link NCR #43 in the evidence card, add host status and gitlink capture,
  bind report source/absolute paths and hashes atomically, and update NCR #43
  to the exact repaired revision and workflow evidence.
- Residual risks/limits:
  Live timer, callback, evaluator/GC, exit, WX, and host watchdog behavior remain
  unverified. Implementation remains unauthorized.
- Supersedes: `QA-2026-12-09-004`

### QA-2026-12-09-006 — Final Pure-Logo Test Plan Repair QA

- UTC timestamp: `2026-12-09T22:08:10Z`
- Task/session: `PURE-LOGO-GRADER-2026-12-09`
- Stage/scope: Test Plan final gate / [NCR #43](https://github.com/n1ywb-1/ucblogo-copilot/issues/43)
- Check type: Independent QA
- Owner/checker: Development QA, read-only
- Result: **PASS**
- Target revision/artifact:
  Host `main` / `03061976b73cfae49fac359922d373c3166449f9`,
  submodule `experiment/pure-logo-test-grader` /
  `24cb7201928635cebcec4aee1833e1f5212e83a0`,
  Plan SHA-256
  `e7e6772d488ec7c88dc325fe983af4ecc741aa030015140b3ac27548bf3961b7`,
  Test Plan SHA-256
  `30dec905c80890e7b858bdb7b83086761c3e87b81c440f8fea45490c3fe08a77`,
  workflow pre-append SHA-256
  `770cc93d596b13b39406cb3f18c61b9199cf85d6f5cb37fa8ad27a31036a2c8d`
- Commands/method:
  Live Git branch/HEAD/status/gitlink/submodule/hash checks, exact SHA-256
  checks, live NCR review, Markdown link resolution, and PL01–PL10/TC-01–TC-15
  coverage and authority review.
- Evidence:
  The host and submodule identities match the card. The submodule is clean.
  The host gitlink remains `94df3916484a2cd1f08a2437c2df32e04fe05b22` and the
  submodule HEAD is `24cb7201928635cebcec4aee1833e1f5212e83a0`. All relative
  links resolve. The Test Plan binds runtime/build/report identity, maps every
  Plan packet to concrete tests, preserves no-implementation authority, and
  links NCR #43. Runtime live timer/evaluator behavior remains unverified.
- Findings/corrections:
  No final Test Plan defect remains. NCR #43 correction evidence is complete;
  closure and implementation approval remain separate gates.
- Residual risks/limits:
  Live timer, callback, nested evaluator/GC, exit, WX, browser, and host
  watchdog behavior remain unverified. Implementation is not authorized.
- Supersedes: `QA-2026-12-09-005`

### QA-2026-12-09-002 — Repaired Pure-Logo Grader Plan QA

- UTC timestamp: `2026-12-09T21:50:47Z`
- Task/session: `PURE-LOGO-GRADER-2026-12-09`
- Stage/scope: Plan repair / [Plan artifact](../plans/pure-logo-unit-test-grader-draft.md) and this workflow record
- Check type: Independent QA
- Owner/checker: Development QA, read-only
- Result: **PASS**
- Target revision/artifact:
  Host `03061976b73cfae49fac359922d373c3166449f9`,
  submodule `24cb7201928635cebcec4aee1833e1f5212e83a0`,
  Plan SHA-256
  `e7e6772d488ec7c88dc325fe983af4ecc741aa030015140b3ac27548bf3961b7`,
  workflow pre-append SHA-256
  `8949037d02ac7528b063d3a5e64e143f43c793019b1e20e515759a8934164525`
- Commands/method:
  Live revision/status/hash/submodule checks, exact SHA-256 checks, Markdown
  link resolution, and acyclic dependency, scope, ownership, and evidence review.
- Evidence:
  Both target artifacts match the supplied exact identities. `PL01–PL10`
  contain exact file ownership or explicitly packeted native/host boundaries,
  dependencies, readiness, isolated build state, focused outputs, integration
  owners, and review ownership. Timeout evidence remains `Partial`.
- Findings/corrections:
  No residual Plan-stage defect remains. The prior broad ownership gaps are
  corrected. No implementation edit, runtime feasibility claim, or human
  implementation approval is inferred.
- Residual risks/limits:
  Implementation remains separately gated. Human Plan/implementation approval
  remains Pending. Live timer delivery, cancellation, nested unwind,
  GC/evaluator interaction, WX/platform behavior, and exit status remain
  unverified.
- Supersedes: `QA-2026-12-09-001`

### QA-2026-12-09-003 — Pure-Logo Test Plan QA

- UTC timestamp: `2026-12-09T21:55:44Z`
- Task/session: `PURE-LOGO-GRADER-2026-12-09`
- Stage/scope: Test Plan / [Test Plan artifact](../plans/pure-logo-unit-test-grader-test-plan-draft.md) and this workflow record
- Check type: Independent QA
- Owner/checker: Development QA, read-only
- Result: **FAIL**
- Target revision/artifact:
  Host `03061976b73cfae49fac359922d373c3166449f9`,
  submodule `24cb7201928635cebcec4aee1833e1f5212e83a0`,
  Plan SHA-256
  `e7e6772d488ec7c88dc325fe983af4ecc741aa030015140b3ac27548bf3961b7`,
  initial Test Plan SHA-256
  `b96171d08485c808c5b34feaef66602dc5adbdb09ed2beb9295cf964c03820b8`,
  workflow pre-append SHA-256
  `8f0cf0fa8831c89dca41776b2044709330429f82675cbeea59d56af6fd171e6b`
- Commands/method:
  Live revision/status/hash/submodule checks, Plan-to-TC coverage review,
  source and CI link checks, setup/fixture/identity, stale-artifact, and scope review.
- Evidence:
  Timeout, cancellation, catch, watchdog, report, exit-state, native, and
  exclusion coverage was present. The draft lacked an explicit PL01–PL10
  crosswalk, compact fixture inventory, exact direct-run setup/teardown,
  source/build identity capture, and workspace-relative source links.
- Findings/corrections:
  Add the packet crosswalk, named fixture inventory, exact setup/teardown and
  watchdog durations, source/build identity capture, and relative Markdown
  links. Refresh both target hashes before re-QA.
- Residual risks/limits:
  Live callback, nested-evaluator, exit-interface, and WX behavior remain
  outside static Test Plan evidence. Implementation remains Pending.
- Supersedes: None
