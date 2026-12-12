# Workflow Run: Native wx Logo Agent MVP

**Status:** Original Plan and Test Plan superseded by Plan v2 (`docs/plans/native-wx-logo-agent-mvp-v2.md`); Plan v2 awaits independent QA and human approval
**UTC:** 2026-12-12
**Repository:** `n1ywb-1/ucblogo-copilot`
**Branch:** `plan/ollama-wx-agent-2026-12-12`
**Host HEAD before Plan corrections:** `642bea5fa2764673705a0b99d330a1babfbcd465`
**Current source branch:** `experimental/wx-stdio`
**Current source HEAD:** `1d0ca6560afc996b029f034e56f6d60271e30744`

## Task Preflight Card

- Repository identity: `n1ywb-1/ucblogo-copilot`
- Repository path: `/home/jeff/ucblogo-copilot`
- Worktree path: `/home/jeff/ucblogo-copilot`
- Branch: `plan/ollama-wx-agent-2026-12-12`
- Exact base SHA: `642bea5fa2764673705a0b99d330a1babfbcd465`
- Dirty state: Plan, Test Plan, and workflow artifacts are untracked;
  `ucblogo-code` is a modified submodule; the build-policy skill file is
  modified outside the task-owned Plan scope
- Target artifacts:
  - `docs/plans/native-wx-logo-agent-mvp.md`
  - `docs/plans/native-wx-logo-agent-mvp-test-plan.md`
  - `docs/workflow-runs/native-wx-logo-agent-mvp.md`
- Allowed files: those Plan, Test Plan, and workflow artifacts
- Excluded/protected files: source, tests, private worktrees, existing reports,
  agent instructions, git history, generated artifacts, and unrelated work
- Edit permission: Plan/workflow artifacts only
- Commit permission: pending Plan QA PASS and human approval
- Push permission: none
- PR permission: none
- Required skills/instructions: orchestration workflow, research handoff,
  prose formatting
- Current task/stage/revision: Gemini-comment Plan correction and fresh re-QA
- Verification evidence: exact status/HEAD, corrected Plan/Test Plan SHA-256
  values, and workflow artifact

## Scope Guard Card

- Active scope: Native wx Ollama Logo-agent MVP Plan and its workflow evidence
- Active/historical evidence: the `native-wx-ollama-agent-2026-12-12` research
  report and private HTTP proof are inputs, not implementation authority
- Allowed files:
  - `docs/plans/native-wx-logo-agent-mvp.md`
  - `docs/plans/native-wx-logo-agent-mvp-test-plan.md`
  - `docs/workflow-runs/native-wx-logo-agent-mvp.md`
- Excluded files: `ucblogo-code` source, tests, private worktrees, existing
  reports, agent instructions, generated artifacts, and git history
- Protected files/hunks: unrelated source and existing policy/reports
- Stop conditions: identity mismatch, scope drift, unapproved staged files,
  missing review/QA, active Andon, or revision mismatch
- Human approval boundaries: Plan approval is required before Test Plan;
  implementation approval is required later and push/PR remain separate
- Expected staged-diff shape: Plan, Test Plan, and workflow Markdown only

## Evidence Identity Card

- Repository identity: `n1ywb-1/ucblogo-copilot`
- Worktree path: `/home/jeff/ucblogo-copilot`
- Branch: `plan/ollama-wx-agent-2026-12-12`
- Host HEAD: `642bea5fa2764673705a0b99d330a1babfbcd465`
- Host dirty state: Plan, Test Plan, and workflow artifacts are untracked;
  `ucblogo-code` is a modified submodule; the build-policy skill file is
  modified outside the task-owned Plan scope
- Source branch: `experimental/wx-stdio`
- Source HEAD: `1d0ca6560afc996b029f034e56f6d60271e30744`
- Exact artifacts:
  - `docs/plans/native-wx-logo-agent-mvp.md`
  - `docs/plans/native-wx-logo-agent-mvp-test-plan.md`
  - `docs/workflow-runs/native-wx-logo-agent-mvp.md`
- Workflow artifact SHA-256: externally recorded in QA entries; not embedded
  in this Markdown file because it is a self-referential artifact
- Plan SHA-256:
  `c5dde380fb4d66494e2876950df836f43ee1522195aa768da141ce947fa18d78`
- Test Plan SHA-256:
  `e1fac0950389565aae702fcdfd21e262345f4b119ad8d284879fa63cb13a7de2`
- Target revision: `642bea5fa2764673705a0b99d330a1babfbcd465`
- Commands/results: exact identity, SHA-256, stale-term, formatting, scope,
  parity/sanitizer, no-objects policy, and approval checks remain to be refreshed
- Checker/role: Development QA
- Verdict: Corrected Plan/Test Plan revision pending fresh independent QA;
  P0B exact proposal remains under `REQUEST REVISION`
- Approval state: Implementation authority INVALIDATED; live P0B NCR #67
  remains blocking, and current Plan/Test Plan hashes are not Plan-approved
- Linked NCR: [n1ywb-1/ucblogo-copilot#66](https://github.com/n1ywb-1/ucblogo-copilot/issues/66)
- Linked P0B NCR: [n1ywb-1/ucblogo-copilot#67](https://github.com/n1ywb-1/ucblogo-copilot/issues/67)
- Linked non-blocking process NCR: [n1ywb-1/ucblogo-copilot#72](https://github.com/n1ywb-1/ucblogo-copilot/issues/72)
- Timestamp: 2026-12-12T22:47:26Z

### Session Retrospective — 2026-12-12

- **Outcome:** Reopened and decomposed the native wx Logo Agent Plan into
  1/2/3-point packets with exact files and deterministic checks.
- **Repository state:** Host branch
  `plan/ollama-wx-agent-2026-12-12`, HEAD
  `642bea5fa2764673705a0b99d330a1babfbcd465`; source branch
  `experimental/wx-stdio`, HEAD
  `1d0ca6560afc996b029f034e56f6d60271e30744`.
- **Uncommitted work:** Planning/build-policy files and the source submodule
  pointer remain host-side; source worktree retains only `Makefile.am`
  modification. Unsaved editor buffers remain unknown.
- **QA and review:** Fresh Plan QA and code review identified stale Plan hashes
  and P1-18/P1-19 ownership. P1-18/P1-19 were corrected to exact files. P0B
  remains blocked by [n1ywb-1/ucblogo-copilot#67](https://github.com/n1ywb-1/ucblogo-copilot/issues/67).
- **NCR coverage:** [n1ywb-1/ucblogo-copilot#66](https://github.com/n1ywb-1/ucblogo-copilot/issues/66),
  [n1ywb-1/ucblogo-copilot#67](https://github.com/n1ywb-1/ucblogo-copilot/issues/67),
  [n1ywb-1/ucblogo-copilot#68](https://github.com/n1ywb-1/ucblogo-copilot/issues/68),
  [n1ywb-1/ucblogo-copilot#69](https://github.com/n1ywb-1/ucblogo-copilot/issues/69),
  and [n1ywb-1/ucblogo-copilot#70](https://github.com/n1ywb-1/ucblogo-copilot/issues/70).
- **Next state:** Resolve P0B/identity/ownership evidence, obtain fresh
  independent QA and human stage approval, then resume implementation.

### Session Retrospective — 2026-12-12 Plan Correction

- **Outcome:** Corrected the Plan and Test Plan after three independent QA
  rounds (QA-028, QA-029, QA-030, all `BLOCKED`). Added ASK failure and
  timeout semantics, worker stop rules, a 10-minute packet timebox, a
  scratch-worktree and cherry-pick worker route, mechanical budget gates, and
  a step-by-step worker card. Not completed: independent QA of the current
  revision, human Plan approval, and any contract or agent-file change.
- **Repository state:** Host branch `plan/ollama-wx-agent-2026-12-12`, HEAD
  `642bea5fa2764673705a0b99d330a1babfbcd465`. Nothing staged. Untracked: the
  Plan, Test Plan, and this record. Modified outside this task: the
  build-policy skill file and the `ucblogo-code` submodule. No commit, push,
  source edit, build, or test in this session.
- **Unsaved work:** Unsaved editor buffers are unknown.
- **QA and review:** Development QA ran three times on earlier revisions. A
  fourth run was interrupted with no verdict. QA-031 through QA-034 are
  owner checks by the author and are not independent.
- **Defects and decisions:** The original Plan defects from QA-028 and the
  Test Plan gaps from QA-029 are corrected but unverified. The human decided
  that ASK words raise a Logo error on failure and use `AGENTTIMEOUT`, and
  approved the worker-edit deviation for this task.
- **NCR coverage:** Process findings are filed as non-blocking
  [n1ywb-1/ucblogo-copilot#72](https://github.com/n1ywb-1/ucblogo-copilot/issues/72).
  It relates to #67, #68, #70, and #71. The combined NCR that QA-028 drafted
  for the Plan content defects was not filed.
- **Andon:** None raised in this session. #67 remains implementation-blocking
  for P0B.
- **Suggested workflow improvements:** Keep cross-document hashes out of the
  documents and record them in one scripted place. Script the mechanical QA
  identity checks. Move the scratch-worktree route into the shared contract
  and agent files. Script the worker budget gate and measure the 60/120-line
  and 10-minute limits. Align the declared worker tier and effort with what
  is used. Require an empty "Open decisions" list before Plan QA. Ask QA for
  a complete first-round findings list with a time limit. Allocate NCR IDs
  from one source.
- **Next state:** Fresh independent QA of the current Plan and Test Plan,
  then human Plan approval. Push, PR, and implementation remain
  unauthorized.

### Session Retrospective — 2026-12-12 Close Of Session

This extends the "Plan Correction" retrospective above, which is left as
written.

- **Outcome:** The original Plan and Test Plan were corrected, then
  superseded by a nine-packet Plan v2 built on an existing blocking
  `HTTPPOST` proof. The C++ layer (packets A1 to A3) was implemented
  test-first. Not done: the Logo layer, help files, the end-to-end check,
  independent review and QA, and any change to the shared contract.
- **Repository state:** Host branch `plan/ollama-wx-agent-2026-12-12`; this
  record, both Plans, the Test Plan, and the handoff are committed locally
  in one commit on top of `642bea5fa2764673705a0b99d330a1babfbcd465`; not
  pushed. Left uncommitted because they are not this task's: the
  build-policy skill file and the `ucblogo-code` submodule pointer. Source:
  local branch `copilot/wx-httppost` at
  `cbb557c818a64fdc07153ae4b1822721e6b16607`, six commits on
  `1d0ca6560afc996b029f034e56f6d60271e30744`, not pushed.
- **Unsaved work:** Unsaved editor buffers are unknown.
- **QA and review:** Development QA ran three times on the original Plan
  (QA-028, QA-029, QA-030, all `BLOCKED`); a fourth run was interrupted.
  Plan v2 and the source commits have owner checks only (QA-035, QA-036).
- **Defects and decisions:**
  - *Original Plan contract defects:* corrected, then made moot when the
    Plan was superseded.
  - *Over-built design:* the Plan specified an asynchronous transport while
    a working blocking proof existed. Resolved for this task by Plan v2.
  - *`[::1]` accepted but unreachable:* found during implementation;
    resolved by accepting only `127.0.0.1`, with tests.
  - *QA's `--disable-x11` correction was wrong and was applied unchecked:*
    resolved in Plan v2, which uses the flags that were actually run.
  - *`UnitTests.lg` stops at the OOP suite under `--disable-objects`:*
    pending; worked around for the HTTP suite only.
  - *Human decisions:* blocking is acceptable; Logo stays single-threaded;
    no evaluator change; ASK words raise a Logo error on failure;
    `AGENTTIMEOUT` defaults to 120; workers edit in scratch worktrees for
    this task.
- **NCR coverage:** Process findings 1 to 15 and the draft contract change
  are in
  [n1ywb-1/ucblogo-copilot#72](https://github.com/n1ywb-1/ucblogo-copilot/issues/72),
  open and non-blocking. #66 to #70 remain open against the superseded
  Plan. #67's subject no longer exists in Plan v2; its closure is the
  human's decision.
- **Andon:** None raised this session.
- **Suggested workflow improvements:** Before a packet map is written, list
  what already works and why it is not being reused. Record blocking,
  threading, and evaluator-change limits as human decisions at the top of a
  Plan. Run every command before it goes into a Plan. Require QA findings
  about commands to cite a run. Report which test suites loaded, not only
  the exit status. Keep cross-document hashes out of the documents. Move
  the scratch-worktree route and the worker step card into the shared
  contract. Allocate NCR IDs from one source.
- **Next state:** Read
  [the handoff](./native-wx-logo-agent-mvp-handoff.md). Agree the Logo
  design with the human, then implement packets B1 to B4. Push, pull
  request, and merge remain unauthorized.

## QA and Check Results

### QA-2026-12-12-036 — HTTPPOST Layer 1 Implemented Test-First

- **UTC timestamp:** `2026-12-12T23:08:23Z`
- **Task/session:** `native-wx-logo-agent-mvp`
- **Stage/scope:** Direct C++ implementation at the human's request
  ("crank on it with TDD"); packets A1 to A3 of Plan v2
- **Check type:** Focused owner check
- **Owner/checker:** Orchestrator (author; not independent)
- **Result:** `PASS` for the checks listed; no independent review or QA
- **Target revision/artifact:** source repository `n1ywb-1/ucblogo-code`,
  local branch `copilot/wx-httppost`, HEAD
  `cbb557c818a64fdc07153ae4b1822721e6b16607`, worktree
  `/home/jeff/ucblogo-copilot/.worktrees/wx-httppost`, base
  `1d0ca6560afc996b029f034e56f6d60271e30744`; unpushed
- **Commands/method:** In-tree wx build with
  `--enable-wx --disable-objects --disable-docs --disable-x11`; headless
  runs under `xvfb-run` loading a Logo file; one-shot `nc` listeners with
  canned replies; one request to local Ollama; a terminal build.
- **Evidence:** Red first: six of eight new unit tests failed and an
  oversize reply was accepted. Green after: `tests/UnitTests-Http.lg` 8 of 8;
  canned reply `[200 {"response":"OK"}]` with exact request bytes; 1048576
  bytes accepted and 1048577 rejected; zero debug lines (542 before); real
  Ollama `/api/chat` status 200 with `print "hello world`; terminal build
  compiles with no `HTTPPOST`.
- **Findings/corrections:** `wxHTTP` cannot reach IPv6, so only host
  `127.0.0.1` is accepted. Out-of-tree builds crash in `makehelp`. The stdio
  bridge dropped the first piped line. `UnitTests.lg` stops loading at the
  OOP suite under `--disable-objects`.
- **Residual risks/limits:** AddressSanitizer, a stalled-server timeout, and
  the remaining wx unit suites were not run. The source worktree was created
  and committed under the human's direct instruction, outside the
  worker/reviewer route. The main source checkout still has its own
  uncommitted `Makefile.am` line.
- **Supersedes:** None

### QA-2026-12-12-035 — Plan Superseded By Plan v2

- **UTC timestamp:** `2026-12-12T22:58:00Z`
- **Task/session:** `native-wx-logo-agent-mvp`
- **Stage/scope:** Plan redesign at the human's direct request
- **Check type:** Focused owner check
- **Owner/checker:** Orchestrator (author; not independent)
- **Result:** `BLOCKED`
- **Target revision/artifact:** new file
  `docs/plans/native-wx-logo-agent-mvp-v2.md` on branch
  `plan/ollama-wx-agent-2026-12-12`, host HEAD
  `642bea5fa2764673705a0b99d330a1babfbcd465`; uncommitted
- **Commands/method:** Read-only source inspection of `wxTerminal.cpp`,
  `wxMain.cpp`, and branch `investigate/http-2026-12-12`; `git merge-tree`
  of `db946d1` onto `experimental/wx-stdio`; whitespace formatter.
- **Evidence:** The interpreter is single-threaded and already pumps wx
  events. A blocking `HTTPPOST` proof exists at `bdd1bdd` and `db946d1`, with
  recorded dummy-server and real-Ollama HTTP 200 results in
  `docs/research/ucblogo-shell-ollama-http-2026-12-12.md`. `merge-tree`
  reported no conflict. The human stated that blocking is acceptable for the
  MVP and asked for a new plan built on that branch.
- **Findings/corrections:** Plan v2 replaces about thirty packets with nine:
  land and harden the existing primitive, and write the request words in
  Logo. The earlier Plan and Test Plan are marked superseded; their hash
  references and Evidence Identity card above are no longer maintained.
- **Residual risks/limits:** Plan v2 has no independent QA and no human
  approval. The recorded proof evidence was not re-run. Folding the Test
  Plan into Plan v2 is an unapproved deviation.
- **Supersedes:** `QA-2026-12-12-034`

### QA-2026-12-12-034 — Worker Edit Route Deviation And Step-By-Step Card

- **UTC timestamp:** `2026-12-12T22:47:26Z`
- **Task/session:** `native-wx-logo-agent-mvp`
- **Stage/scope:** Plan/Test Plan correction at the human's direct request
- **Check type:** Focused owner check
- **Owner/checker:** Orchestrator (author; not independent)
- **Result:** `BLOCKED`
- **Target revision/artifact:** branch
  `plan/ollama-wx-agent-2026-12-12`; host HEAD
  `642bea5fa2764673705a0b99d330a1babfbcd465`; Plan SHA-256
  `c5dde380fb4d66494e2876950df836f43ee1522195aa768da141ce947fa18d78`;
  Test Plan SHA-256
  `e1fac0950389565aae702fcdfd21e262345f4b119ad8d284879fa63cb13a7de2`
- **Commands/method:** Whitespace formatter and SHA-256 only.
- **Evidence:** The human approved a task-specific deviation from the shared
  workflow contract on 2026-12-12: workers edit and commit in a per-packet
  scratch worktree and the reviewer cherry-picks; nobody hand-writes a patch.
  The human also reported that an earlier worker with edit access wrote about
  1000 lines of throwaway C++, and that workers run at the lowest tier on
  medium effort.
- **Findings/corrections:** Replaced the hand-written-patch TDD route. Added
  a reviewer budget gate, a no-unnamed-files rule, a test-first-commit rule,
  a 5-minute lead check, and scratch cleanup. Added a packet card, numbered
  worker steps with literal commands, and report and stop templates.
- **Residual risks/limits:** No independent QA has checked this revision.
  The route is untried: the worker agent currently has no edit tool, and the
  shared contract is unchanged. The 60/120-line budgets and the fit of a
  from-scratch build inside 10 minutes are unmeasured. P0B NCR #67 remains
  implementation-blocking.
- **Supersedes:** `QA-2026-12-12-033`

### QA-2026-12-12-033 — Packet Timebox Reduced To 10 Minutes

- **UTC timestamp:** `2026-12-12T22:43:22Z`
- **Task/session:** `native-wx-logo-agent-mvp`
- **Stage/scope:** Plan/Test Plan correction at the human's direct request
- **Check type:** Focused owner check
- **Owner/checker:** Orchestrator (author; not independent)
- **Result:** `BLOCKED`
- **Target revision/artifact:** branch
  `plan/ollama-wx-agent-2026-12-12`; host HEAD
  `642bea5fa2764673705a0b99d330a1babfbcd465`; Plan SHA-256
  `6577aa1184e9ec07c7588626a975dab7cbe4d22c470d4b1df9f8542df9ec1ee7`;
  Test Plan SHA-256
  `fb50dff5588c7e500f84f7005130009d40c0976f4d4bde590f28c083d0233ec3`
- **Commands/method:** Whitespace formatter and SHA-256 only.
- **Evidence:** Packet timebox changed from 30 to 10 minutes and checkpoint
  from 15 to 5 minutes in both documents; an overrunning packet is decomposed
  further rather than extended.
- **Findings/corrections:** None beyond the requested change.
- **Residual risks/limits:** No independent QA has checked this revision.
  Whether a from-scratch wx or ASAN build fits inside a 10-minute packet is
  unmeasured. P0B NCR #67 remains implementation-blocking.
- **Supersedes:** `QA-2026-12-12-032`

### QA-2026-12-12-032 — Worker Stop Rules Added

- **UTC timestamp:** `2026-12-12T22:42:43Z`
- **Task/session:** `native-wx-logo-agent-mvp`
- **Stage/scope:** Plan correction at the human's direct request
- **Check type:** Focused owner check
- **Owner/checker:** Orchestrator (author; not independent)
- **Result:** `BLOCKED`
- **Target revision/artifact:** branch
  `plan/ollama-wx-agent-2026-12-12`; host HEAD
  `642bea5fa2764673705a0b99d330a1babfbcd465`; Plan SHA-256
  `c01b851daec4d02804bffcf3ece686a251b1f6162ee206414a0ef2c499a48dbb`;
  Test Plan SHA-256
  `fda2aee6a263585de7cd58cb974941b30e4e10ea48be7d8e0bf90ed4576b98a2`
- **Commands/method:** Whitespace formatter and SHA-256 only.
- **Evidence:** Added a `Worker stop rules` subsection to the Parallel
  Implementation Map. The Test Plan changed only in its Plan hash references.
- **Findings/corrections:** Lower-tier workers now stop on eight named
  scope-creep and spin triggers and escalate to the supervising lead, who
  splits, returns to Plan, or rejects.
- **Residual risks/limits:** No independent QA has checked this revision.
  The 60- and 120-line patch budgets are unvalidated defaults. P0B NCR #67
  remains implementation-blocking.
- **Supersedes:** `QA-2026-12-12-031`

### QA-2026-12-12-031 — Direct Plan Corrections After Interrupted QA Gate

- **UTC timestamp:** `2026-12-12T22:41:31Z`
- **Task/session:** `native-wx-logo-agent-mvp`
- **Stage/scope:** Plan/Test Plan correction at the human's direct request
- **Check type:** Focused owner check
- **Owner/checker:** Orchestrator (author of these corrections; not
  independent)
- **Result:** `BLOCKED`
- **Target revision/artifact:** branch
  `plan/ollama-wx-agent-2026-12-12`; host HEAD
  `642bea5fa2764673705a0b99d330a1babfbcd465`; Plan SHA-256
  `04ee2d963e0800ef2f01927bf1e8af79554bef6bc264bbe6a3d7ee6fef7f54da`;
  Test Plan SHA-256
  `f333a23c2522bdc3be1a93d6c51a9f70caf74f91970cc69c6b3518f190139a71`
- **Commands/method:** Whitespace formatter, SHA-256, and stale-term search.
  No source, build, test, or network operation ran.
- **Evidence:** The fourth independent QA gate after QA-030 was interrupted
  and returned no verdict. The human then decided two open design points:
  ASK words raise a catchable Logo error on failure, and a third global
  `AGENTTIMEOUT` (default 120) supplies their timeout.
- **Findings/corrections:** Added ASK failure and timeout semantics,
  `MODELREQUEST` system-prompt semantics, a distinct `request timed out`
  diagnostic, the exact `init.c` packet order, the Test Plan in the Scope
  Guard, and matching Test Plan cases. Fixed an invalid `ASKLOGO` red-test
  example and thread wording in the risks.
- **Residual risks/limits:** No independent QA has checked this revision, so
  the Plan gate is not passed. The evaluator thread model in the wx build is
  unverified. P0B NCR #67 remains implementation-blocking.
- **Supersedes:** `QA-2026-12-12-030`

### QA-2026-12-12-028 — Native wx Logo Agent MVP Plan Review

- **UTC timestamp:** `2026-12-12T22:02:38Z`
- **Task/session:** `native-wx-logo-agent-mvp`
- **Stage/scope:** Independent Plan-stage review of the original artifact
- **Check type:** Independent QA
- **Owner/checker:** Development QA
- **Result:** `BLOCKED`
- **Target revision/artifact:** branch
  `plan/ollama-wx-agent-2026-12-12`; host HEAD
  `642bea5fa2764673705a0b99d330a1babfbcd465`; original Plan SHA-256
  `0692ad676ddd88448a79b894d0169374869cbad018059410816cbdf0b41418f4`;
  original Test Plan SHA-256
  `0f9d7cc60e6e63b3348a7ef87e37dfa2a7c4aea137f2b2b096fec0fd8f244bc9`
- **Commands/method:** Read-only branch/HEAD/status, SHA-256, and artifact
  review. No source, build, network, issue, commit, or edit operation ran.
- **Evidence:** Seven P1 findings and one P2 finding covered prompt
  append/substitute conflict, incomplete primitive/result contract,
  under-specified history/limits/loopback rules, backtick-prefix ambiguity,
  missing critical-path/topology evidence, wx X11/configuration conflict,
  stale dirty-state evidence, and missing non-ASCII fixture coverage.
- **Findings/corrections:** Correct the Plan and linked Test Plan contract,
  topology, build, fixture, and evidence identities before fresh re-QA.
- **Residual risks/limits:** No source/build/Ollama runtime evidence ran.
  Unsaved editor buffers remained unknown. P0B NCR #67 and incomplete closure
  evidence prevented signable advancement.
- **Supersedes:** `QA-2026-12-12-FINAL-002`

### QA-2026-12-12-029 — Corrected Native wx Agent Plan Re-QA

- **UTC timestamp:** `2026-12-12T22:32:14Z`
- **Task/session:** `native-wx-logo-agent-mvp`
- **Stage/scope:** Corrected Plan/Test Plan/workflow evidence before human
  Plan acceptance
- **Check type:** Independent QA
- **Owner/checker:** Development QA
- **Result:** `BLOCKED`
- **Target revision/artifact:** branch
  `plan/ollama-wx-agent-2026-12-12`; host HEAD
  `642bea5fa2764673705a0b99d330a1babfbcd465`; Plan SHA-256
  `d0e6a40a2cf0306b4e42b75a548ba0349585f8486b332cd74a0527ff6995afbd`;
  pre-correction Test Plan SHA-256
  `1b9672822245712c50b50829f9ac57ac1ac72515617a7777373a2837c00f32bb`;
  pre-correction workflow SHA-256
  `5d8efe3495743c3828376731611bafdec7e8faea72190519de9fa4a4db4e6508`
- **Commands/method:** Read-only branch/HEAD/status, SHA-256, and exact
  Markdown heading/line review. No builds, tests, source/submodule reads,
  network operations, issue operations, edits, commits, or pushes.
- **Evidence:** Core prompt, primitive/result, history, loopback, prefix,
  topology, X11/build, Unicode, and maintainer-brief coverage passed. The
  workflow Evidence Identity card remained stale and Test Plan boundary
  coverage was incomplete.
- **Findings/corrections:** Refresh workflow dirty state, target paths,
  timestamp, and checker verdict. Add loopback port/path and exact limit
  boundary matrices.
- **Residual risks/limits:** No source/build/Ollama runtime evidence ran.
  P0B NCR #67 remains implementation-blocking and implementation authority
  remains invalidated.
- **Supersedes:** `QA-2026-12-12-028`

### QA-2026-12-12-030 — Final Corrected Native wx Agent Plan Gate

- **UTC timestamp:** `2026-12-12T22:35:34Z`
- **Task/session:** `native-wx-logo-agent-mvp`
- **Stage/scope:** Independent final Plan/Test Plan QA
- **Check type:** Independent QA
- **Owner/checker:** Development QA
- **Result:** `BLOCKED`
- **Target revision/artifact:** branch
  `plan/ollama-wx-agent-2026-12-12`; host HEAD
  `642bea5fa2764673705a0b99d330a1babfbcd465`; Plan SHA-256
  `d0e6a40a2cf0306b4e42b75a548ba0349585f8486b332cd74a0527ff6995afbd`;
  Test Plan SHA-256
  `5bd442573869ff69db7e2b6f5953ae0aa49c3d5b163bb391b69e5cccb462f231`;
  pre-entry workflow SHA-256
  `be52936fd956392bb826c78fd8310cdef5737c7022a00a39558348e1aec78e3f`
- **Commands/method:** Read-only branch/HEAD/status, SHA-256, and exact
  Markdown heading/text review. No source, submodule, private-worktree,
  build, test, network, issue, edit, commit, or approval operation ran.
- **Evidence:** Host identity and hashes matched the preflight. Loopback and
  limit boundary matrices were complete. QA-028/QA-029 corrections remained
  internally consistent. The workflow Evidence Identity card lacked an
  explicit external workflow-artifact hash policy.
- **Findings/corrections:** Make workflow SHA-256 external and explicit,
  avoiding a self-referential hash in the Markdown file, and record exact
  workflow hashes in QA entries.
- **Residual risks/limits:** Runtime, source, Ollama, ASAN/UBSAN, and build
  evidence remain future implementation evidence. P0B NCR #67 remains
  implementation-blocking.
- **Supersedes:** `QA-2026-12-12-029`

### QA-2026-12-12-FINAL-002 — Fresh Current-Artifact Gate

- **UTC timestamp:** `2026-12-12T21:34:46Z`
- **Stage/scope:** Packetized Plan/Test Plan final artifact identity
- **Checker:** Development Lead / pending independent QA
- **Artifact:** Plan SHA-256
  `0692ad676ddd88448a79b894d0169374869cbad018059410816cbdf0b41418f4`;
  Test Plan SHA-256
  `0f9d7cc60e6e63b3348a7ef87e37dfa2a7c4aea137f2b2b096fec0fd8f244bc9`
- **Result:** `PENDING_INDEPENDENT_QA`
- **NCR:** [n1ywb-1/ucblogo-copilot#67](https://github.com/n1ywb-1/ucblogo-copilot/issues/67)
- **Evidence:** P0B/P0C dependencies are explicit; P1-12 integration,
  P1-18/P1-19 ownership, no-objects configure, exact model, ASAN/UBSAN, and
  live source/submodule identities are current.
- **Approval state:** Historical implementation approvals are invalid for this
  exact revision. Fresh human Plan/Test Plan/implementation approval is
  required after independent QA and P0B NCR closure.

### Session Retrospective — 2026-12-12

- **Outcome:** Packetized the MVP Plan/Test Plan, established no-objects
  policy, and produced setup-valid P0A red evidence. P0B source implementation
  remains blocked; no source P0B patch was applied.
- **Repository state:** Host branch
  `plan/ollama-wx-agent-2026-12-12`, HEAD
  `642bea5fa2764673705a0b99d330a1babfbcd465`, with planning/build-policy
  edits and a modified source submodule pointer. Source branch
  `experimental/wx-stdio`, HEAD
  `1d0ca6560afc996b029f034e56f6d60271e30744`, with only `Makefile.am`
  modified in the source worktree.
- **Unsaved work:** Unsaved editor buffers are unknown; Git state was
  collected and no editor-state claim is made.
- **QA and review:** Fresh packetized-Plan QA and code review returned
  BLOCKED/finding results for P1-18/P1-19 ownership and other deterministic
  Plan corrections. P0B exact proposal received `REQUEST REVISION`; no source
  edit or runtime pass followed.
- **Defects:** Objects/OOP scope, malformed/unbounded P0B proposal, oversized
  task decomposition, and P1-18/P1-19 ownership ambiguity.
- **NCR coverage:** [n1ywb-1/ucblogo-copilot#66](https://github.com/n1ywb-1/ucblogo-copilot/issues/66),
  [n1ywb-1/ucblogo-copilot#67](https://github.com/n1ywb-1/ucblogo-copilot/issues/67),
  [n1ywb-1/ucblogo-copilot#68](https://github.com/n1ywb-1/ucblogo-copilot/issues/68),
  and [n1ywb-1/ucblogo-copilot#69](https://github.com/n1ywb-1/ucblogo-copilot/issues/69).
  #66/#67 remain open; #68 is low-priority/non-blocking; #69 remains open.
- **Next state:** Resolve P0B #67 and packet QA ownership findings, then obtain
  fresh Plan/Test Plan QA, human stage approval, and implementation
  reauthorization. No push, PR, merge, or deployment is authorized.

### QA-2026-12-12-027 — Packetized Plan Decomposition

- **UTC timestamp:** `2026-12-12T09:06:17Z`
- **Stage/scope:** Plan reopening and implementation-packet decomposition
- **Checker:** Development Lead / pending independent QA
- **Artifact:** Plan SHA-256
  `5a0ebaae699c9ed42df0016382f60318911c9140e027d2a9ba304846bf266199`;
  Test Plan SHA-256
  `74ce8331a5064a16694a6d5ffa5a2e9c80d1d5a3cc84874b1e81485c1006bfd7`
- **Result:** `PENDING_INDEPENDENT_QA`
- **NCR:** [n1ywb-1/ucblogo-copilot#67](https://github.com/n1ywb-1/ucblogo-copilot/issues/67)
- **Granularity NCR:** [n1ywb-1/ucblogo-copilot#68](https://github.com/n1ywb-1/ucblogo-copilot/issues/68)
- **Evidence:** The monolithic P0B/P0C/W1 maps are replaced by 1–3 point
  packets with exact ownership, dependencies, deterministic checks, and
  serial reduce phases. The source remains on experimental/wx-stdio at
  `1d0ca6560afc996b029f034e56f6d60271e30744`; P0B source application remains
  blocked by the unresolved exact-patch NCR.

### QA-2026-12-12-026 — Submodule Branch/Handoff Update

- **UTC timestamp:** `2026-12-12T09:03:17Z`
- **Stage/scope:** Source handoff branch and artifact identity correction
- **Checker:** Development Lead
- **Artifact:** Host Plan/Test Plan/workflow revisions
- **Result:** `BLOCKED — P0B target revision stale`
- **NCR:** [n1ywb-1/ucblogo-copilot#67](https://github.com/n1ywb-1/ucblogo-copilot/issues/67)
- **Granularity NCR:** [n1ywb-1/ucblogo-copilot#68](https://github.com/n1ywb-1/ucblogo-copilot/issues/68)
- **Evidence:** Submodule is on `experimental/wx-stdio` at
  `1d0ca6560afc996b029f034e56f6d60271e30744`; generated build dirs are removed;
  only `Makefile.am` remains modified. Requested P0B HEAD
  `a801c8cad304e5a521fb93408132345fb8532105` is no longer the active worktree
  HEAD, and `http.cpp` is absent.
- **Residual risk:** No P0B source proposal is active until exact revision,
  branch, and allowed-file scope are refreshed.

### QA-2026-12-12-025 — P0A False Alarm Cleared

- **UTC timestamp:** `2026-12-12T06:42:38Z`
- **Stage/scope:** P0A setup-valid red result
- **Checker:** Development Lead
- **Artifact:** Source HEAD
  `003cc461d29195cf6b529d4a68e34ee171c25830`
- **Result:** `PASS_RED_SETUP`
- **NCR:** [n1ywb-1/ucblogo-copilot#66](https://github.com/n1ywb-1/ucblogo-copilot/issues/66)
- **Supersedes:** `QA-2026-12-12-024`
- **Evidence:** A no-objects terminal build with `LOGOLIB` set to the source
  logolib loaded the framework and `UnitTests-Agent.lg`, set TRUE/FALSE, and
  printed `false` for all four primitive assertions. No wx GUI, OOP suite, or
  object build was used.
- **Residual risk:** The Agent primitives and HTTP implementation remain
  unimplemented; P0A is behavior red, not implementation green.

### QA-2026-12-12-024 — P0A Setup Andon

- **UTC timestamp:** `2026-12-12T06:37:24Z`
- **Stage/scope:** P0A red harness setup
- **Checker:** Development Lead
- **Artifact:** Source HEAD
  `003cc461d29195cf6b529d4a68e34ee171c25830`
- **Result:** `BLOCKED_ANDON`
- **NCR:** [n1ywb-1/ucblogo-copilot#66](https://github.com/n1ywb-1/ucblogo-copilot/issues/66)
- **Supersedes:** `QA-2026-12-12-023`
- **Evidence:** Repository-CI-style wx run and focused wx harness both timed out
  or exited without a setup-valid individual P0A transcript.
- **Containment:** Implementation stopped. P0A test-only changes remain
  uncommitted and preserved. No objects/OOP build was enabled.

### QA-2026-12-12-023 — Human Andon Resolution

- **UTC timestamp:** `2026-12-12T06:30:15Z`
- **Stage/scope:** Human resolution and implementation reauthorization
- **Checker:** Human
- **Artifact:** Plan and Test Plan no-objects revisions
- **Result:** `APPROVED_TO_RESUME`
- **NCR:** [n1ywb-1/ucblogo-copilot#66](https://github.com/n1ywb-1/ucblogo-copilot/issues/66)
- **Supersedes:** `QA-2026-12-12-022`
- **Authority:** Resume TDD implementation only with
  `--disable-objects`; no object/OOP build is permitted.
- **Residual risk:** P0A runtime red, source implementation, ASAN/UBSAN,
  Ollama/cancellation, and final code-review evidence remain to be produced.

### QA-2026-12-12-022 — No-Objects Policy Andon

- **UTC timestamp:** `2026-12-12T06:20:14Z`
- **Stage/scope:** Human correction and implementation stop
- **Checker:** Human correction with host evidence
- **Artifact:** Plan SHA-256
  `8627e4ed790d937b3710145f3e3eb29d0aba686b427cff755e6e6c94d56b0694`;
  Test Plan SHA-256
  `d00ee6543799a3b39f0f482e0a39722e1e3c34f1301438d777c5eb764bd9af54`
- **Result:** `BLOCKED_ANDON`
- **NCR:** [n1ywb-1/ucblogo-copilot#66](https://github.com/n1ywb-1/ucblogo-copilot/issues/66)
- **Supersedes:** `QA-2026-12-12-021`
- **Evidence:** Human explicitly prohibited objects/OOP builds as a big
  nono. The build policy, Plan, and Test Plan now require
  `--disable-objects`. Source HEAD remains
  `003cc461d29195cf6b529d4a68e34ee171c25830`; source changed only P0A test
  registration before the stop.
- **Containment:** Implementation lead stopped. No commit, push, PR, merge,
  release, or deployment occurred. No object build is allowed to resume.
- **Residual risk:** P0A runtime red is unverified. The test-only diff,
  build directory, and final source implementation require fresh QA and human
  reauthorization after policy resolution.

### QA-2026-12-12-021 — Human TDD Implementation Authorization

- **UTC timestamp:** `2026-12-12T17:56:56Z`
- **Stage/scope:** Human continuation approval for TDD implementation
- **Checker:** Human
- **Artifact:** Plan SHA-256
  `f5bae9e0d81e177efdc6d6bc87fc57267e3832f52dce4a6e891e54ff8a50fc59`;
  Test Plan SHA-256
  `cd18ba3515106162278b5d988002474dbb7dce55cc2725bda9b6d36e01c6a6b0`
- **Result:** `APPROVED`
- **NCR:** `N/A`
- **Supersedes:** `None`
- **Evidence:** The human explicitly directed “send it; make it brrrr; i want
  an agent in logo wx” and “continue please” after Plan/Test Plan QA and review.
- **Authority:** TDD implementation may start on source branch
  `implementation/native-wx-logo-agent-mvp` at
  `003cc461d29195cf6b529d4a68e34ee171c25830`. Push, PR, merge, release, and
  deployment remain separately unauthorized.

### QA-2026-12-12-020 — Closing Test Plan Gate

- **UTC timestamp:** `2026-12-12T17:55:15Z`
- **Stage/scope:** Fresh final independent Test Plan QA and code review
- **Checker:** Development QA and independent code reviewer
- **Artifact:** Test Plan SHA-256
  `cd18ba3515106162278b5d988002474dbb7dce55cc2725bda9b6d36e01c6a6b0`
- **Result:** `PASS`
- **NCR:** `N/A`
- **Supersedes:** `QA-2026-12-12-019`
- **Evidence:** Exact host/source identity and hashes, both Test Plan Plan-SHA
  references, Plan/Test Plan parity/sanitizer agreement, and complete
  acceptance/scope/approval coverage.
- **Residual risk:** Runtime wx/Ollama/ASAN/source evidence remains future
  implementation evidence. Human Plan and Test Plan approval remains required.

### CR-2026-12-12-006 — Closing Test Plan Code Review

- **UTC timestamp:** `2026-12-12T17:54:47Z`
- **Stage/scope:** Fresh final independent Test Plan code review
- **Checker:** Fresh code reviewer
- **Artifact:** Test Plan SHA-256
  `cd18ba3515106162278b5d988002474dbb7dce55cc2725bda9b6d36e01c6a6b0`
- **Result:** `PASS`
- **NCR:** `N/A`
- **Findings:** No blocking Plan/Test Plan defect remained.

### QA-2026-12-12-019 — Stale Plan-Reference Correction

- **UTC timestamp:** `2026-12-12T17:53:02Z`
- **Stage/scope:** Independent fresh Plan/Test Plan QA and code review pending
- **Checker:** Pending Development QA and independent code reviewer
- **Artifact:** Test Plan SHA-256
  `cd18ba3515106162278b5d988002474dbb7dce55cc2725bda9b6d36e01c6a6b0`
- **Result:** `PENDING`
- **NCR:** `N/A`
- **Supersedes:** `QA-2026-12-12-018`
- **Correction submitted:** Both Test Plan Plan-SHA-256 references now match the
  exact current Plan hash `f5bae9e0d81e177efdc6d6bc87fc57267e3832f52dce4a6e891e54ff8a50fc59`.
- **Residual risk:** No Plan/Test Plan verdict or implementation approval is
  claimed until fresh independent QA and code review pass this revision.

### QA-2026-12-12-018 — Plan/Test Plan Consistency Revision

- **UTC timestamp:** `2026-12-12T17:49:47Z`
- **Stage/scope:** Independent fresh Plan/Test Plan QA and code review pending
- **Checker:** Pending Development QA and independent code reviewer
- **Artifact:** Plan SHA-256
  `f5bae9e0d81e177efdc6d6bc87fc57267e3832f52dce4a6e891e54ff8a50fc59`;
  Test Plan SHA-256
  `e0289577f6815b6eb3083afcf20bc1bcac2b15968494cbbd6b5f602aa6de1b5d`
- **Result:** `PENDING`
- **NCR:** `N/A`
- **Supersedes:** `QA-2026-12-12-017`
- **Corrections submitted:**
  - the Plan and Test Plan now use the same one-backslash parity fixture;
  - Plan and Test Plan ASAN/UBSAN sanitizer flags are aligned;
  - the Test Plan references the exact current Plan SHA-256.
- **Residual risk:** No Plan/Test Plan verdict or implementation approval is
  claimed until fresh independent QA and code review pass this revision.

### QA-2026-12-12-016 — Final Fixture and Sanitizer Revision

- **UTC timestamp:** `2026-12-12T17:45:06Z`
- **Stage/scope:** Independent fresh Plan/Test Plan QA and code review pending
- **Checker:** Pending Development QA and independent code reviewer
- **Artifact:** Plan SHA-256
  `d0ba56f175612b6ac4585c7cc54e3f8753f2d6fded80b08ab7931ed5a8dca810`;
  Test Plan SHA-256
  `78638e79942d30e0c6612191b9c9b605725bff5bcbc23199c406b4ec16088dcb`
- **Result:** `PENDING`
- **NCR:** `N/A`
- **Supersedes:** `QA-2026-12-12-015`
- **Corrections submitted:**
  - Plan and Test Plan use exactly one literal backslash in the parity fixture;
  - ASAN/UBSAN profile uses `address,undefined` sanitizer flags;
  - the timeout fixture uses 1 second of configured timeout against a
    2-second-delayed loopback response.
- **Residual risk:** No Plan/Test Plan verdict or implementation approval is
  claimed until fresh independent QA and code review pass this revision.

### CR-2026-12-12-005 — Fixture and Sanitizer Findings

- **UTC timestamp:** `2026-12-12T17:44:17Z`
- **Stage/scope:** Independent code review of payload-contract Test Plan
- **Checker:** Fresh code reviewer
- **Artifact:** Previous Test Plan SHA-256
  `4a16550453ea7a6fafbfce9a0222c2ba24ead6a5c14e244b16ce37d20fc98ce2`
- **Result:** `CORRECTED`
- **NCR:** `N/A`
- **Findings:** Backslash parity vectors differed, ASAN omitted UBSAN, and the
  timeout delay omitted a configured timeout shorter than the fixture delay.
- **Resolution:** QA-2026-12-12-016 supersedes the prior candidate and records
  exact corrected Plan/Test Plan artifacts for fresh review.

### QA-2026-12-12-014 — Prompt-Contract Supersession

- **UTC timestamp:** `2026-12-12T17:40:14Z`
- **Stage/scope:** Independent fresh Test Plan QA and code review pending
- **Checker:** Pending Development QA and independent code reviewer
- **Artifact:** Test Plan SHA-256
  `4a16550453ea7a6fafbfce9a0222c2ba24ead6a5c14e244b16ce37d20fc98ce2`
- **Result:** `PENDING`
- **NCR:** `N/A`
- **Supersedes:** `QA-2026-12-12-013`
- **Corrections submitted:**
  - the Test Plan explicitly supersedes the linked Plan's replace/augment
    wording for this MVP;
  - optional caller system text is append-only and cannot disable the safety
    boundary.
- **Residual risk:** No Test Plan verdict or implementation approval is claimed
  until fresh independent QA and code review pass this revision.

### CR-2026-12-12-004 — Prompt Supersession Finding

- **UTC timestamp:** `2026-12-12T17:39:47Z`
- **Stage/scope:** Independent code review of payload-contract Test Plan
- **Checker:** Fresh code reviewer
- **Artifact:** Previous Test Plan SHA-256
  `24f6afc54f8375ffe23e85161b02c2a45cfef8ea1c43239e36646ec38bf11f2d`
- **Result:** `CORRECTED`
- **NCR:** `N/A`
- **Finding:** Linked Plan replacement/augmentation wording conflicted with
  append-only Test Plan semantics.
- **Resolution:** The current Test Plan explicitly supersedes that Plan field
  for this MVP and remains append-only.

### QA-2026-12-12-013 — Payload-Contract Test Plan Correction

- **UTC timestamp:** `2026-12-12T17:35:59Z`
- **Stage/scope:** Independent fresh Test Plan QA and code review pending
- **Checker:** Pending Development QA and independent code reviewer
- **Artifact:** Test Plan SHA-256
  `24f6afc54f8375ffe23e85161b02c2a45cfef8ea1c43239e36646ec38bf11f2d`
- **Result:** `PENDING`
- **NCR:** `N/A`
- **Supersedes:** `QA-2026-12-12-012`
- **Corrections submitted:**
  - exact ASKLOGO, ASKLOGOMIXED, and ASKTEXT system prompt text;
  - canonical Ollama JSON request shape with `model` and `stream:false`;
  - caller system text is appended and cannot disable the safety boundary.
- **Residual risk:** No Test Plan verdict or implementation approval is claimed
  until fresh independent QA and code review pass this revision.

### CR-2026-12-12-003 — Exact Payload Contract Finding

- **UTC timestamp:** `2026-12-12T17:34:56Z`
- **Stage/scope:** Independent code review of the corrected Test Plan
- **Checker:** Fresh code reviewer
- **Artifact:** Previous Test Plan SHA-256
  `09f358f211575957f1c0ce379f8f8b9585e6351cd2c938704222b416099946e9`
- **Result:** `CORRECTED`
- **NCR:** `N/A`
- **Findings:** Mode-specific system instructions and canonical payload semantics
  were not literal enough.
- **Resolution:** QA-2026-12-12-013 supersedes the old candidate and records the
  exact corrected artifact for fresh review.

### QA-2026-12-12-011 — Corrected Test Plan Submission

- **UTC timestamp:** `2026-12-12T17:30:48Z`
- **Stage/scope:** Independent fresh Test Plan QA and code review pending
- **Checker:** Pending Development QA and independent code reviewer
- **Artifact:** Test Plan SHA-256
  `09f358f211575957f1c0ce379f8f8b9585e6351cd2c938704222b416099946e9`
- **Result:** `PENDING`
- **NCR:** `N/A`
- **Supersedes:** `QA-2026-12-12-010`
- **Corrections submitted:**
  - vertical-bar inputs and parity vectors now have explicit delimiters/bytes;
  - ASAN `make check` must execute focused acceptance cases;
  - validation commands use isolated `build-wx`;
  - payload model and exact mode/system prompt assertions are explicit;
  - timeout, connection-reset, post-response timeout, and UI-deadline cases
    are explicit;
  - the Plan is called a linked Plan rather than approved Plan.
- **Residual risk:** No Test Plan verdict or implementation approval is claimed
  until fresh independent QA and code review pass this revision.

### CR-2026-12-12-002 — Test Plan Code Review Findings

- **UTC timestamp:** `2026-12-12T17:29:40Z`
- **Stage/scope:** Independent code review of the first Test Plan candidate
- **Checker:** Fresh code reviewer
- **Artifact:** Previous Test Plan SHA-256
  `9b0e6beb9bfd84fb50c050182b3decca7eae173b070c32c93d0f71522466f58c`
- **Result:** `CORRECTED`
- **NCR:** `N/A`
- **Findings:** Missing vertical-bar delimiters, ASAN execution detail,
  in-source validation command, model/system payload assertions, transport
  reset timeout cases, responsive timing, and premature approved-Plan label.
- **Resolution:** QA-2026-12-12-011 supersedes the old candidate and records
  the exact corrected artifact for fresh review.

### QA-2026-12-12-009 — Test Plan Submission

- **UTC timestamp:** `2026-12-12T17:24:57Z`
- **Stage/scope:** Independent fresh Test Plan QA and code review pending
- **Checker:** Pending Development QA and independent code reviewer
- **Artifact:** Test Plan SHA-256
  `9b0e6beb9bfd84fb50c050182b3decca7eae173b070c32c93d0f71522466f58c`
- **Result:** `PENDING`
- **NCR:** `N/A`
- **Supersedes:** `None`
- **Corrections submitted:**
  - exact Test Plan preflight, scope guard, and evidence identity cards;
  - deterministic loopback Ollama fixture and teardown policy;
  - primitive, status/history, parity, prefix, safety, async, and ASAN cases;
  - isolated terminal, wx, and ASAN build commands;
  - separate Test Plan, implementation, code-review, and push/PR approvals.
- **Residual risk:** No Test Plan verdict or implementation approval is claimed
  until fresh independent QA and code review complete.

### QA-2026-12-12-008 — Evidence-Card Correction

- **UTC timestamp:** `2026-12-12T17:12:00Z`
- **Stage/scope:** Companion workflow evidence corrected for fresh independent QA
- **Checker:** Development QA
- **Artifact:** Plan SHA-256
  `1d0950c270f8fd893a8ce79114a2b8796497288dd44dd5508aeec4024fbd7d0d`
- **Result:** `PASS`
- **NCR:** `N/A`
- **Supersedes:** `QA-2026-12-12-007`
- **Corrections submitted:**
  - removed the companion workflow artifact's non-verifiable self-hash field;
  - preserved exact Plan SHA-256 as the QA target identity;
  - retained the branch/HEAD, target artifact path, and historical QA record.
- **Evidence:** Fresh QA verified exact branch/HEAD, the Plan hash, companion
  artifact scope, no stale live terminology, formatting, and Plan completeness.
- **Residual risk:** Runtime wx/Ollama/ASAN/source-build evidence remains future
  implementation evidence. Human Plan approval remains pending.

### CR-2026-12-12-001 — Fresh Independent Plan Code Review

- **UTC timestamp:** `2026-12-12T17:11:48Z`
- **Stage/scope:** Independent code review of the corrected Plan
- **Checker:** Fresh code reviewer
- **Artifact:** Plan SHA-256
  `1d0950c270f8fd893a8ce79114a2b8796497288dd44dd5508aeec4024fbd7d0d`
- **Result:** `PASS`
- **NCR:** `N/A`
- **Findings:** No high-confidence implementation-plan defect remained.
- **Residual risk:** Runtime transport, ASAN, source-build, and Ollama behavior
  remain future implementation evidence.

### QA-2026-12-12-007 — Blocker Corrections

- **UTC timestamp:** `2026-12-12T17:08:27Z`
- **Stage/scope:** Corrected Plan submitted for fresh independent QA and code review
- **Checker:** Pending Development QA and independent code reviewer
- **Artifact:** Plan SHA-256
  `1d0950c270f8fd893a8ce79114a2b8796497288dd44dd5508aeec4024fbd7d0d`
- **Result:** `PENDING`
- **NCR:** `N/A`
- **Supersedes:** `QA-2026-12-12-006`
- **Corrections submitted:**
  - removed the unsupported `--disable-wasm` terminal configure option;
  - timeout units, invalid timeout behavior, and timer/window/evaluator
    cancellation are explicit;
  - non-2xx status, JSON `error` extraction, raw-body fallback, and unchanged
    history behavior are explicit;
  - Plan evidence uses the exact current Plan hash;
  - the workflow's companion self-hash placeholder was removed.
- **Residual risk:** No Plan verdict or implementation approval is claimed
  until fresh independent QA and code review complete.

### QA-2026-12-12-006 — Independent Review Corrections

- **UTC timestamp:** `2026-12-12T17:03:23Z`
- **Stage/scope:** Corrected Plan submitted for fresh independent QA and code review
- **Checker:** Pending Development QA and independent code reviewer
- **Artifact:** Plan SHA-256
  `bee3e73556a5b92cba86f49d271ec9f269a5348fe0fca62694e9b9d5c78d184a`
- **Result:** `PENDING`
- **NCR:** `N/A`
- **Supersedes:** `QA-2026-12-12-005`
- **Corrections submitted:**
  - replaced the ambiguous `wxHTTP` transport with main-thread `wxWebRequest`
    ownership and async state/data events;
  - malformed JSON/wrong-shaped response and cancellation map to status `-1`
    with unchanged caller history;
  - exact parity helper names and representative vertical-bar byte vectors added;
  - terminal-only and wx builds use separate out-of-tree build directories;
  - wx ASAN variables are exported and the terminal build command is explicit.
- **Residual risk:** No Plan verdict or implementation approval is claimed
  until fresh independent QA and code review complete.

### QA-2026-12-12-005 — Gemini-Comment Plan Corrections

- **UTC timestamp:** `2026-12-12T16:56:30Z`
- **Stage/scope:** Independent fresh Plan QA and code review pending
- **Checker:** Pending Development QA and independent code reviewer
- **Artifact:** Plan SHA-256
  `b71681df9a9eb138c772b74c10a8c4fd9114258c62799d40024b130e20680aa2`
- **Result:** `PENDING`
- **NCR:** `N/A`
- **Supersedes:** `None`
- **Corrections submitted:**
  - backtick dispatch restricted to a top-level `"? "` prompt;
  - nested reader, char, and line-input contexts excluded;
  - main-thread wx socket initialization and hung-socket timeout included in
    P0C;
  - UCBLogo parity conversion and parity-clean request/response tests included;
  - stale `@` wording removed from the interactive plan section.
- **Residual risk:** No Plan verdict or implementation approval is claimed
  until fresh independent QA and code review complete.

### QA-2026-12-12-002 — First Plan QA

- **UTC timestamp:** `2026-12-12T16:32:47Z`
- **Stage/scope:** Independent Plan QA
- **Checker:** Development QA
- **Artifact:** Corrected Plan submission, Plan SHA-256
  `2a8896a8fd028781f1317e40922e25210b1250bd74aa83bdf50fd495a651868`
- **Result:** `BLOCKED`
- **NCR:** `N/A`
- **Supersedes:** `None`
- **Evidence:**
  - exact branch and HEAD matched;
  - Plan artifact SHA-256 mismatched the QA card;
  - whitespace check passed;
  - no implementation/source/test/private-worktree change occurred.
- **Findings:**
  - refresh exact Plan artifact identity;
  - escape quotes in the malformed red fixture;
  - add rollback;
  - name commit ownership and commit-range evidence;
  - add exact isolated write/build state and TDD gateway route.
- **Residual risk:** stale Plan identity and incomplete implementation handoff
  remained until corrected.

### QA-2026-12-12-003 — Corrected Plan QA

- **UTC timestamp:** `2026-12-12T16:45:57Z`
- **Stage/scope:** Independent corrected-Plan QA
- **Checker:** Fresh Development QA
- **Artifact:** Plan SHA-256
  `f8c29d3f358fda31c2a40b8852c4b50b14dd4afde51a938c8ee361cc196e9b62`
- **Result:** PASS
- **NCR:** `N/A`
- **Supersedes:** `QA-2026-12-12-002`
- **Evidence:** Exact HEAD/branch/status, both target SHA-256 values, whitespace
  formatting, valid success/wrong-model JSON fixtures, acyclic dependencies,
  source worktree/base/commit-range, TDD gateway, commit, rollback, and
  isolated build state.
- **Findings:** No blocking finding or defect.
- **Residual risks:** Runtime wx/Ollama/ASAN/source-build evidence remains
  future implementation evidence; source branch and final implementation HEAD
  remain to be established.

No human Plan approval is claimed. Implementation and Test Plan advancement
remain blocked until their separate approval gates.

### QA-2026-12-12-004 — Evidence Identity Correction

- **UTC timestamp:** `2026-12-12T16:50:00Z`
- **Stage/scope:** Plan evidence-identity correction
- **Checker:** Development QA
- **Result:** `BLOCKED`
- **Supersedes:** `QA-2026-12-12-003`
- **NCR:** `N/A`
- **Evidence:** A fresh exact-hash check found stale historical SHA-256 values
  in the workflow Evidence Identity Card.
- **Finding:** No implementation defect escaped a gate. The correction is
  required to preserve evidence identity before Plan approval.
- **Residual risk:** Exact post-correction hashes remain to be verified and
  reviewed once the stale card entries are removed.

## Upstream Maintainer Brief

UCBLogo gains a small native wx interface for asking a local model for general
text or UCBLogo source, while ordinary parsing and execution stay unchanged.
The MVP adds three clear words, a lower-level request operation, explicit
caller-owned history, loopback-only networking, no tool execution, and no
automatic source execution.

The implementation is small and reviewable: `wxWebRequest`, an async event
queue contract,
one JSON parser, primitive/help registration, and interactive-prefix dispatch.
The staged evidence plan covers real/dummy Ollama, parity, timeout, loopback,
source-safety, terminal preservation, ASAN, and worker responsiveness.

Merge-relevant residual risks are wx worker ownership, JSON response size,
cancellation, terminal/wasm scope, and the interactive backtick prefix.
