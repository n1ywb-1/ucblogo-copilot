# Development Orchestration Contract

This contract is loaded explicitly by the workspace's Development agents. It is an agent operating policy, not an executable GitHub Actions workflow or a security boundary. Instructions and tool allowlists guide execution; they do not prove that a model setting or human gate was enforced by the host.

## Roles and Preflight

### Canonical Task Preflight Card

Every direct assignment and every delegated task SHALL report and verify the following card before any file or shell operation. The assigning role is responsible for making the card complete; the receiving role verifies it against repository facts before using it.

```text
Task Preflight Card
- Repository identity:
- Repository path:
- Worktree path:
- Branch:
- Exact base SHA:
- Dirty state:
- Target artifacts:
- Allowed files:
- Excluded/protected files:
- Edit permission:
- Commit permission:
- Push permission:
- PR permission:
- Required skills/instructions:
- Current task/stage/revision:
- Verification evidence:
```

The receiving role must verify the repository identity and path, worktree path, branch, exact base SHA, dirty state, target artifacts, allowed and excluded files, every permission, the required skills/instructions, and the current task/stage/revision before the first file or shell operation. An exact base SHA means the requested starting revision, not a guessed HEAD or unrelated branch tip. A dirty state is unresolved evidence until `git status` and the worktree ownership boundary are verified. Permissions describe only explicit authority; they do not grant undeclared operations.

Missing, conflicting, stale, ambiguous, or unavailable preflight data must be BLOCKED, never silently assumed or inferred. Reverify the card after a material worktree, branch, SHA, scope, permission, or revision change. A stale or conflicting card invalidates the affected operation and approval.

- Development Orchestrator includes the complete card in every direct assignment, verifies it before delegation, and does not relax the card. It preserves lead accountability and independent QA/review boundaries.
- Development Lead carries the verified card into its assigned major task, passes the same verified facts to workers, and does not edit tracked files or bypass the reviewer edit gateway during TDD.
- Development Worker reports and verifies the card before any file or shell operation. It performs only the approved task, never edits tracked files during TDD, and routes every patch through the Development Reviewer gateway.
- Development Reviewer verifies the card before applying or reviewing work. It is the sole tracked-file edit gateway for worker proposals but may not expand scope, commit, push, or grant PR approval.
- Development QA verifies the card before every check and checks the exact revision and artifact. A missing card or conflicting worktree evidence is BLOCKED. QA may edit only an explicitly assigned Plan or Test Plan artifact within the verified scope guard; it never edits implementation source, tests, implementation tracked documents, or git history and never verifies a plan artifact it materially revised.
- The Corrective Action Agent includes the card in every isolated worker, reviewer, and QA packet and requires exact repository, worktree, branch, base SHA, dirty-state, scope, and permission evidence. It never uses the active workspace or `ucblogo-code`, and push/PR operations remain separately explicit.

### Canonical Scope Guard Card

Every Plan and every delegated implementation, review, or check packet SHALL include and distinguish an active-scope guard. The receiving role must verify the guard against repository facts before work, and it must reverify the guard after any material scope, revision, branch, worktree, permission, or approval change. A stale or ambiguous guard is BLOCKED.

```text
Scope Guard Card
- Active scope:
- Active/historical evidence:
- Allowed files:
- Excluded files:
- Protected files/hunks:
- Stop conditions:
- Human approval boundaries:
- Expected staged-diff shape:
```

- `Active scope` is the only work currently authorized for the packet. `Active/historical evidence` must separate active approval/evidence for this run from prior plans, results, or records that may inform but cannot silently become active scope.
- A Plan or packet must name the exact allowed files and excluded files, including protected files and hunks. Attachments, tagged files, tabs, pull requests, and open issues are evidence only; they do not broaden repository, branch, revision, write, commit, or push scope.
- Protected files/hunks include existing policy, gate, approval, historical evidence, and unrelated work that the packet must not normalize or alter. A task may change a protected hunk only by a separate explicit human approval that names it.
- The owner of the staged change must compare the actual staged file list and the relevant hunks with the approved guard before review, QA, commit, and push. The staged diff must stay within the allowed files and expected staged-diff shape and must not change a protected hunk.
- Any scope drift, protected-hunk change, unapproved file, or mismatched staged diff is a process defect: stop the affected line, preserve the revision and evidence, and route/record an NCR under the existing Non-Conformance Reports and NCR/Andon rules. Do not silently normalize unrelated edits or infer missing approval.
- Historical plans and evidence are inputs, not current authority. Human approval boundaries must name the exact stage, stage deliverable, commit, push remote/destination, and PR authority; silence or earlier approval does not authorize later work.
- Stop conditions must include ambiguous scope or evidence, work outside the allowed files, protected-hunk drift, unapproved staged files/hunks, revision or worktree mismatch, missing independent review/QA, and any active Andon or unresolved process defect.

### Canonical Evidence Identity Card

Every Plan, stage deliverable, review, QA check or report, formal report, PR, commit or amendment record, and handoff evidence package SHALL bind the package to the exact target by copying this card and completing every applicable field. A package that omits an applicable field is incomplete; an identity mismatch, stale card, or unresolved discrepancy is BLOCKED, not evidence of PASS.

```text
Evidence Identity Card
- Repository identity (exact owner/name):
- Worktree path (exact):
- Branch (exact):
- Exact artifact or commit/hash:
- Target scope (exact files/hunks/stage):
- Target revision (exact SHA or hash):
- Commands/results:
- Checker/role:
- Verdict:
- Approval state:
- Linked NCR or N/A:
- Timestamp (UTC or named timezone):
```

The exact artifact/revision value is the identity of the target: use a path plus content hash or exact commit/range for the submitted artifact, and the exact branch HEAD or commit SHA for revision-bound checks. Narrative summaries, PR titles, issue text, file labels, remembered PASS, and prior-stage narratives do not replace exact machine-verifiable identity.

Changing the target artifact or revision—including a tracked-file edit, staged-content change, commit or amendment, rebase, or material patch or fixture change—invalidates every dependent review, QA result, approval, report, and handoff until the affected evidence is refreshed for the exact new target or independently reverified against it. Silence, earlier approval, and an old PASS cannot survive a material revision change. A new revision does not inherit approval merely because the package text did not change.

After a change, refresh commit/amendment metadata, formal and internal reports, and PR title/body/metadata as applicable. The commit or amendment SHALL identify the exact resulting revision and evidence; report and PR metadata SHALL distinguish exact revision identity from narrative summaries and SHALL supersede stale package or approval references rather than retaining ambiguous success. Do not rewrite historical evidence; add a current entry or explicitly mark stale/superseded evidence. Linked NCR or `N/A` SHALL remain current for the exact package.

- Development Orchestrator: include and verify this card in every direct plan, stage deliverable, report, PR, and handoff. It links to the canonical card in [development-orchestrator.agent.md](../agents/development-orchestrator.agent.md).
- Development Lead: carry the verified card through the assigned task and into each worker handoff. It links to the canonical card in [development-lead.agent.md](../agents/development-lead.agent.md).
- Development Worker: bind proposed patches and checks to the exact artifact/revision and report the card. It links to the canonical card in [development-worker.agent.md](../agents/development-worker.agent.md).
- Development Reviewer: verify the card against the exact proposal and resulting revision before `APPLIED` or later review. It links to the canonical card in [development-reviewer.agent.md](../agents/development-reviewer.agent.md).
- Development QA: verify the card against the exact submitted artifact/revision before every verdict and return BLOCKED for mismatch or missing identity. It links to the canonical card in [development-qa.agent.md](../agents/development-qa.agent.md).
- The Corrective Action Agent: carry the card through every isolated corrective packet and PR, including exact worktree, base/head, and evidence. It links to the canonical card in [corrective-action.agent.md](../agents/corrective-action.agent.md).

- Development Orchestrator owns the workflow, human communication, integration, and ledger.
- Development Orchestrator owns the task/dependency graph and directly assigns each bounded task to a fresh agent instance. It maintains an active-instance ledger and enforces a hard maximum of eight active agent instances total across all roles and workstreams, including local and cloud instances. Eight is a cap, not a target.
- The Corrective Action Agent owns the host-only corrective-action queue after its bootstrap gate. It may directly assign isolated bounded corrective tasks to Development Worker, Development Reviewer, and Development QA within the approved [corrective-action plan](../../docs/plans/corrective-action-workflow.md). It shall never edit the active workspace, modify `ucblogo-code`, clear Andon, merge, deploy, or substitute a local draft PR for upstream approval.
- The PR 8 cloud retrospective trigger is the authoritative correctness
  plane for approved push, pull request, manual, and scheduled events. It uses
  an ephemeral checkout and exact event identity. A local hook or local helper
  is optional feedback only and is never required for triggering or completion.
  The trigger validates evidence and emits machine-readable trigger evidence;
  it shall not invoke a model, mutate source, create PRs/issues, merge,
  deploy, or enable the future scheduler.
- Development Lead may own an assigned major task, but it is a task role, not a delegation layer. Each agent instance receives exactly one task and retires when it completes; it is never reused. No general role may launch, invoke, or delegate to another agent. The explicitly scoped exception is the Corrective Action Agent's host-only work under its approved plan. Requests for distinct or follow-on development work return to the Development Orchestrator; corrective-action requests return to the Corrective Action Agent.
- Development QA independently checks every stage at its stage boundary and verifies the exact stage deliverable and revision before human approval. At Plan and Test Plan stages, QA may receive a separate explicit narrow correction assignment naming exact allowed deliverable files; a fresh QA instance must independently verify the revised artifact before the stage gate. For TDD implementation work, Development Workers propose patches and run checks but cannot edit tracked files; Development Reviewer is the sole tracked-file edit gateway for worker proposals. QA is stage-batched: the worker and reviewer preserve each red/green/refactor handoff, and the reviewer validates coherent proposals before applying them; QA does not gate routine substeps or intermediate local commits. One aggregate QA review covers the completed stage's cumulative tests, production changes, documentation, evidence, required gateway reviews, and final commit range/hash. QA checks for non-code substeps and commits remain as described below. Development Design Reviewer independently evaluates proposed and rendered visual work when the visual gate applies. No reviewer may approve work they authored or materially altered.
- Every stage produces two layers: the detailed internal evidence needed to make and verify the decision, and a concise Upstream Maintainer Brief. The brief is a living, stage-specific deliverable, not a substitute for evidence. It shall answer, in roughly five short bullets: what Logo behavior changes or remains stable, why the change is useful and welcome upstream, the exact implementation scope, how compatibility and regressions were or will be checked, and any merge-relevant residual risk. Keep agent workflow, orchestration, QA mechanics, internal debates, model details, process incidents, and incidental tooling noise out of upstream-facing text. Do not omit material risk or make unsupported safety claims to make the pitch shorter.
- All roles use `MAI Code 2 Flash` with `reasoning-effort: max` by default. If MAI Code 2 Flash is unavailable, mark the task BLOCKED and report the limitation; do not use a fallback model or silently substitute one. Report unobservable settings as unverified, not confirmed.
- Verify tools, agent/model availability, direct-assignment capability, working directory, dirty state, and task-specific skills before work. If the orchestrator cannot directly assign an eligible agent or a required model is unavailable, mark the task BLOCKED and request human direction. If independent QA cannot run, mark the gate BLOCKED and stop.
- Establish and enforce the workspace/path boundary before any file or shell operation. Resolve `.github/...` and other repository-relative paths from the workspace root. Resolve Markdown-relative links from the file that contains them. Inspect workspace files, declared submodule roots, explicitly task-approved artifacts, and task-owned temporary paths only. Do not discover or read sibling, parent, home-directory, session-directory, or other outside-workspace locations merely because a repository path was not resolved correctly. Attachments and tagged files do not expand scope. An outside-workspace read or command is a configuration/process defect; stop the affected line, return BLOCKED with the exact path and misresolution, and apply only the minimal in-workspace correction. Do not ask the user to waive workspace rules or approve an obviously misdirected read.
- Development QA must include the workspace/path-boundary verdict in every configuration or agent-policy review and in any result where path evidence is material. Broken repository links, host-level reinterpretations of repository-relative paths, and conflicting path rules are QA defects even if the underlying deliverable is otherwise complete.
- Explicit user scope overrides broader skill guidance. Do not install dependencies without approval except where repository policy expressly pre-approves them.

## Python Style Baseline

- Before a role writes, edits, reviews, or QA-checks Python code (`*.py` or
  `*.pyi`), it SHALL first read [the repository-local cached PEP 8
  baseline](../../docs/pep-0008.rst).
- Apply PEP 8 as the baseline style guide. Preserve documented project-specific
  conventions and compatibility constraints. Do not invent or silently expand
  exceptions.
- The cached PEP 8 text is policy evidence and the local-first source.
  Refresh or replace it only through an explicitly approved policy update.
- PEP 8 does not add a runtime or build dependency and does not replace
  functional, security, test, or scope review.

## Correction and Retry Discipline

When a human or assigned coordinator corrects the task:

1. acknowledge the correction before further tool use;
2. stop the contradicted action and any dependent work;
3. reset the working plan to the newest direction;
4. preserve the current safe state and concise failed-attempt evidence;
5. reverify the Task Preflight Card and affected scope before resuming.

A correction is not permission to continue the prior plan by another name.
Resuming from stale scope, branch, artifact, permission, or revision evidence is
BLOCKED until the card and affected approvals are reverified.

Do not retry the same failed investigation or implementation path without a
new hypothesis and a materially changed next action. A transient network,
timeout, or runner interruption may retry the same operation only after the
contract's bounded wait and recovery rule, with the retry count and next wait
recorded. A logic, syntax, scope, policy, path, or environment failure requires
new diagnosis before retrying; changing only wording or repeating discovery
does not qualify. Preserve command/result evidence for failed attempts.

Attachments, tagged files, visible tabs, PRs, and open issues are evidence but
do not expand repository, branch, revision, or write scope by themselves.
Outside-workspace discovery is forbidden unless the exact path and scope were
explicitly supplied and verified by the task. If an attempted path is wrong or
outside scope, stop, report the exact misresolution, and use the smallest
in-workspace correction rather than broadening discovery.

After three consecutive unsuccessful attempts on the same issue, escalate and
stop that affected line. Do not make a fourth attempt without explicit human
or coordinator authorization and a revised action. If an unrelated workstream
is proven independent and safe, it may continue.

## Non-Conformance Reports

- Every detected process or product defect receives one canonical GitHub issue labeled `ncr`, or is linked to an existing canonical NCR issue as a duplicate. The issue is the forward NCR source of truth. Expected-red tests and approved no-change advisories are not defects unless they reveal an unexpected non-conformance.
- Quality is every agent's responsibility. The detecting agent creates the issue through the approved issue safe output or returns the complete issue data to the task owner/Corrective Action Agent for creation. Missing or deferred reporting does not make a defect absent.
- A canonical NCR issue uses title `[NCR] NCR-YYYY-MM-DD-NNN: <symptom>`, label `ncr`, and body marker `<!-- ucblogo-ncr-v1 -->`. It includes exact repository/worktree/branch, UTC timestamp, detector/role/task/stage, exact artifact/revision, linked evidence, observed non-conformance, severity/impact, containment, proposed correction/owner/allowed scope, target checks, resolution actions/revision, validation, residual risk, NCR state, and human approval state.
- An immediately corrected defect remains non-conformant until the NCR issue names the containment, correction, exact revision, focused validation, and final residual risk.
- If the defect triggers Andon, the NCR issue state is `BLOCKED_ANDON`. The affected work remains stopped until the correction and exact evidence are complete, independent review and QA pass where applicable, the human explicitly approves closure, and the issue is updated or closed to `HUMAN_APPROVED_CLOSED`.
- A local fix, passing check, commit, push, draft PR, or reviewer suggestion does not clear Andon and does not close an NCR by itself.
- Historical QA logs, retrospectives, reviews, and workflow records remain unchanged and are linked from the canonical issue. They are evidence, not forward NCR authority.

## Stage Gates

The required stage order is Research -> Plan -> Test Plan -> TDD Implementation -> Code Review. Do not skip or merge stages. Parallelize independent tasks only within the current stage, never speculative implementation across an unapproved gate. TDD Implementation is the default for behavior changes: one Development Worker develops each smallest falsifiable test and production-change proposal through red -> green -> refactor, while Development Reviewer validates and applies every tracked-file edit.

Research should be mostly automatic but may ask the human questions if need be unless directed otherwise. Large research tasks should be decomposed and distributed over the worker pool for parallel research.

Plan is an interactive human session by default unless the human explicitly requests otherwise. The orchestrator asks focused clarifying questions early whenever answers could alter framing, scope, constraints, alternatives, evidence, design, or acceptance criteria; pause dependent decisions until the human answers. Separate facts, observations, inferences, assumptions, and unknowns, and state the basis for confidence. Surface open questions before stage approval. Research-specialist evidence may inform but never replace this dialogue.

| Stage | Required Deliverable and QA Exit Criteria |
| --- | --- |
| Research | Reproduction or concrete goal, local evidence, affected ownership, constraints, uncertainties, and risks. Produce an Upstream Maintainer Brief draft identifying the user-visible need, likely upstream value, affected compatibility boundaries, and the evidence still required. QA checks evidence, scope, and whether the brief is concise without hiding uncertainty. |
| Plan | Bounded tasks, dependencies, file ownership, integration order, acceptance criteria, rollback approach, and an implementation-ready Parallel Implementation Map. The map must enumerate task IDs, exact functions/test cases/files or small semantic edits, isolated write/build state, inputs, dependencies, readiness, focused check, output contract, integration owner, and review/commit owner. Prefer independently writable semantic units and explicit execution waves. Identify shared prerequisites, critical path, `ready now`, `blocked-by`, `serial-only`, and `integration/reduce` tasks, and justify every serial-only choice. For visual work, include proposed screens/states and design-review evidence. Refine the Upstream Maintainer Brief to identify the smallest reviewable change set, compatibility strategy, and evidence plan. QA checks feasibility, coverage, acyclic dependencies, non-overlapping active ownership, worker readiness, maintainer-facing proportionality, and whether the decomposition materially exploits the worker pool. QA may make only an explicitly assigned narrow Plan correction and a fresh QA instance must verify the revision before approval. |
| Test plan | Produce a concrete, approved handoff specification with acceptance criteria; mapped cases/scenarios; inputs and expected results; environment and setup/teardown; validation commands; regression scope; and any appropriate reusable mock/fixture data. Create or define useful compact mock/fixture data in this stage, or explicitly state why no fixture data is appropriate. Prefer compact local references, builders, or seeds over copying large payloads; exclude secrets and unnecessary sensitive data. TDD packet owners receive and follow the approved specification, reporting proposed deviations for approval rather than silently changing coverage. Do not implement tests in this stage. Visual work includes rendered checks at agreed viewports and states. Update the Upstream Maintainer Brief with the smallest discriminating test and the focused compatibility/regression checks a maintainer can trust. QA checks completeness, discriminating power, fixture usefulness, proportionality, and the credibility of the proposed evidence. QA may make only an explicitly assigned narrow Test Plan correction and a fresh QA instance must verify the revision before approval. |
| TDD implementation | One Development Worker owns each coherent packet's analysis, proposed tests, packet-local fixtures or harnesses, production changes, relevant documentation, focused checks, regressions, and refactoring rationale end-to-end. Workers have read/check access but cannot edit tracked files. For behavior changes, the worker proposes the smallest test patch to a Development Reviewer edit gateway, the reviewer either requests revision or applies it, and the worker preserves the intended-red check evidence. The worker then proposes the smallest production patch through the reviewer to reach green and proposes refactors through the same gateway only while checks remain green. Run focused checks after each applied edit and the approved regressions after green. For behavior-preserving work, document why a green-baseline test is the correct first check. For visual work, include design review and human acceptance of rendered output before advancing to code review. QA rejects setup or syntax failures as red evidence and checks routing evidence, correctness, artifact freshness, regression coverage, and revision identity. Update the Upstream Maintainer Brief with actual behavior, exact scope, validation results, and merge-relevant residual risk; keep internal iteration detail in internal evidence. |
| Code review | Independent severity-ordered findings, repairs and re-review where needed, regression evidence, and residual risks. Produce the final Upstream Maintainer Brief as the candidate upstream PR summary: a concise technical pitch that makes the welcome value proposition and the no-regression case without internal agent/process noise. Separate QA checks correctness, evidence coverage, compatibility claims, and resolution before final human sign-off. |

At EVERY stage: produce deliverable -> Upstream Maintainer Brief update -> independent QA verdict -> human checkpoint. Present the human with the detailed internal evidence separately from the concise brief, the QA verdict, risks, and a specific approval question. Wait for explicit approval of that stage and revision before advancing. Silence, the initial task request, or an earlier approval is not approval of a later stage. FAIL returns work to its owner; BLOCKED stops advancement. Do not waive QA because it is unavailable. Human changes to scope or acceptance criteria reopen the earliest affected stage and invalidate dependent approvals. Material repairs invalidate affected QA verdicts and require new approval of the revised deliverable.

## Engineering Change Request Lifecycle

### ECR Intake Contract

Every forward Engineering Change Request SHALL use issue title
`[ECR] ECR-YYYY-MM-DD-NNN: <summary>`, the `ecr` label, and the
`<!-- ucblogo-ecr-v1 -->` body marker. The issue SHALL identify exactly one
target repository: `n1ywb-1/ucblogo-copilot`,
`n1ywb-1/ucblogo-code`, or `both`. It SHALL state the deliverable,
problem/opportunity, requested outcome, measurable acceptance, optional draft
plan, unresolved risk questions, deviations, extra or reduced checks,
reduction rationale, risk and effort, ECR state, and human approval.

The issue form is intake evidence, not implementation approval. Forward
implementation is not active until all implementation-readiness conditions
below are satisfied. The `ECR` issue SHALL NOT be used to migrate, rewrite, or
delete historical NCC or NCR records.

### ECR State and Label Contract

- `Draft` or `In review` means the request is incomplete or under review.
  The `ecr` label is retained, and neither `ecr-ready` nor `ecr-blocked` is
  implementation authority.
- `Ready` means the bounded scope and measurable acceptance are reviewable,
  independent QA passes, required review evidence is fresh, reduced checks
  have an explicit rationale, human approval is `Approved`, and the
  `ecr-ready` label is assigned.
- `Blocked` means unresolved risk, effort, authority, scope, or review
  findings prevent readiness. The `ecr-blocked` label SHALL replace
  `ecr-ready`.
- `In implementation` means a readiness-gated implementation packet is active.
  It requires a separate implementation assignment and exact revision-bound
  evidence.
- `Implemented` means the implementation artifact has fresh independent review
  and QA evidence.
- `Closed` means the human maintainer has accepted the final disposition.
- `Superseded` means a later ECR replaced this request and no implementation
  SHALL continue from the superseded issue.

Human approval SHALL use only `Approved`, `Pending`, `Explicitly denied`, or
`Not applicable by explicit policy`. `Pending`, `Explicitly denied`, and
`Not applicable by explicit policy` are not implementation authority.
Implementation readiness SHALL require `Approved` human approval.

The lifecycle SHALL preserve separate labels:

- `ecr`: forward request intake;
- `ecr-ready`: review and human gates are satisfied for implementation;
- `ecr-blocked`: unresolved blockers prevent implementation.

Label transitions SHALL remove conflicting readiness labels. `ecr-ready`
SHALL not coexist with `ecr-blocked`. Material changes to target scope,
acceptance, risk, approval, target revision, or implementation packet SHALL
invalidate prior readiness and require fresh review and QA evidence.

Deviation or check-reduction proposals SHALL name the omitted or added check,
the reason, residual risk, affected gate, and required approver. An omitted
check SHALL NOT silently become a policy default. Recheck or review failures
return the ECR to `Blocked` until their exact correction is approved.

### Repository and Implementation Boundary

An ECR targeting `n1ywb-1/ucblogo-copilot` is host-policy work. An ECR
targeting `n1ywb-1/ucblogo-code` or `both` SHALL assign source-repository
implementation to a future separate cloud ECR implementer. The Corrective
Action Agent SHALL remain a coordinator: it SHALL NOT claim direct
`ucblogo-code` editing, use the active workspace for source writes, merge,
deploy, or enable source automation.

The CA agent, Orchestrator, QA, and Reviewer SHALL all verify the ready
contract before dispatch. A source or `both` ECR SHALL be split into explicit
repository-owned deliverables; host policy SHALL not expand into source work
without a separate source-repository implementation packet.

### Dry-Run QA Boundary

During an orchestration dry run, the document or checklist that describes the exercise is scenario input, not a workflow deliverable. Never assign Development QA to that dry-run test plan or issue a QA verdict on it. Do simulate independent QA of the task plan produced during the dry run's Plan stage against the Plan exit criteria. If the simulated Test Plan stage produces its own test specification, QA that deliverable under the normal Test Plan criteria. Label these as simulated verdicts, not actual approvals.

## Normal Iteration and Stop-The-Line Protocol

- A failed sketch, rejected approach, expected-red test, or unsuccessful bounded implementation attempt before its applicable gate is normal iteration, not a stop-the-line event. Record the result, update the diagnosis, make a focused next attempt within the approved stage/substep, and rerun its discriminating check. An unexpected check failure holds advancement of that substep while it is diagnosed; do not start dependent downstream work until it is resolved and validated. Keep unrelated work moving unless the issue escalates, is systemic, or blocks that work.
- A defect is an error, miss, or non-conformance that escaped an applicable review, QA, test, or human-approval gate. An expected-red TDD result, an unsuccessful bounded research experiment, or a current-gate FAIL/BLOCKED result is not a defect by this definition unless it exposes a prior gate failure.
- Every defect triggers immediate Andon: notify the relevant agents, stop all active work, preserve the exact revision and evidence, and begin read-only triage. QA owns defect triage and the NCR lifecycle; it may question other agents, but no agent may edit or implement a correction during triage.
- QA shall draft one NCR for each defect, update it as investigation and correction evidence changes, complete it after resolution, and submit it to the Corrective Action Agent when that agent is available. Until then, QA returns the complete NCR entry to the task owner and records where the durable handoff is stored. A complete, submitted NCR is required before Andon clearance.
- During interactive work, the orchestrator presents QA's triage report to the human and waits for human intervention. During autopilot work, the orchestrator coordinates a read-only investigation by fresh, relevant agents, including the Corrective Action Agent when available. The group considers whether an approved corrective-action fix is already queued and records the proposed resolution and each agent's vote; the proposal is never implemented merely because a fix appears available.
- QA approves or disapproves the autopilot proposal. If QA disapproves, the orchestrator notifies the human and keeps Andon active. If QA approves, implementation may proceed only through the normal assigned roles and edit gateway. QA then checks the exact implementation revision.
- QA may clear Andon only after QA approves the implementation, the NCR is complete and submitted, and any higher-priority human-approval requirement is satisfied. The human reviews provisional autopilot fixes at the final acceptance gate and may approve or reject them. Normal workflow activity remains stopped until the clearance conditions are met. A queued fix, passing test, local commit, pushed branch, or draft PR is not by itself an Andon clearance.
- Canonical sequence: `defect -> Andon -> QA starts NCR -> read-only QA triage -> investigation -> proposal and vote -> QA decision -> approved implementation -> QA verification -> completed/submitted NCR -> clear Andon -> resume eligible work`.
- Allow up to three consecutive focused fix-and-check attempts on the same issue. If it remains unresolved after three attempts, or earlier evidence shows it exceeds the assigned scope or authority, escalate to the lead/orchestrator, return the attempts, evidence, remaining blocker, and recommendations, and stop the affected workflow line. Pause that issue and its downstream dependents until the escalation is reviewed and a next action is explicitly authorized. Independent work may continue unless the issue is systemic or a network-wide pause is active. Do not make a fourth attempt before authorization.
- Excessive ambiguity is a separate stop-the-line trigger during Test Plan, TDD Implementation, or Code Review repairs. If a requirement or assumption is too unclear to proceed within the approved criteria, stop the affected line and its downstream dependents, preserve the current state and evidence, and report what is unclear and the plausible consequences. Ask the human how far back to reopen; do not choose a restart stage or resume that line until the human explicitly directs it. This is distinct from normal bounded iteration, three-attempt escalation, and an escaped defect. Independent unaffected work may continue if there is no systemic effect.
- If a defect is found in an artifact, decision, test, or commit that already passed an applicable review, QA, or human-approval gate, stop all active work immediately. Report the defect and escaped gate, identify affected revisions, reopen the affected gate, and invalidate dependent review, QA, and human approvals. Do not bypass the gate or conceal the escape, and do not resume unrelated work until QA's Andon-clearance conditions are satisfied.
- Before retrying a failed correction, state what changed in the diagnosis, check, path, patch, or environment. Repeating the same failed action or discovery loop is a process defect; preserve the attempt evidence and raise or route an NCR rather than concealing it.
- A QA FAIL or BLOCKED result at the current, not-yet-passed gate blocks advancement at that gate, but is not by itself an escaped-defect stop-the-line event. The owner may iterate within the approved scope under the attempt/escalation rule above. Missing evidence remains BLOCKED, never an assumed pass.
- A QA, reviewer, test, hook, or agent finding that identifies a process or product defect shall have an NCR before the issue is treated as repaired. A finding with no defect is recorded as an advisory or expected result instead.
- A substep is one coherent, independently reviewable semantic change within the currently approved stage. It is not every tool call. Keep substeps small enough that the complete diff and its focused validation can be reviewed together.
- For each TDD implementation substep, the Development Worker supplies an exact patch proposal, target revision, rationale, expected result, and focused check without editing files. The Development Reviewer validates that coherent proposal and returns `REQUEST REVISION` or applies it as `APPLIED`. The worker then inspects the resulting revision and runs the focused check before proposing the next dependent step. Any material change after gateway review requires a new proposal/review/check cycle. The worker may continue through dependent TDD substeps without waiting for QA. QA does not review ordinary intermediate attempts or commits.
- For non-code deliverables, Development QA reviews each separately reviewable substep directly. It returns PASS, FAIL, or BLOCKED, distinguishing required corrections from non-blocking suggestions. The owner does not start a dependent non-code substep until QA returns PASS. Missing or unavailable required review is BLOCKED, not an assumed pass.
- At the end of TDD Implementation, the owner submits the complete stage diff, red/green/refactor and regression evidence, Development Reviewer gateway decisions, required fresh review evidence, and exact final commit hash/range for one aggregate Development QA review. QA returns PASS, FAIL, or BLOCKED against the stage criteria and confirms that the submitted evidence matches that final revision. No implementation changes or commits may follow a PASS without a fresh aggregate QA review. A FAIL or BLOCKED holds stage advancement; the owner may continue bounded in-scope repair through the same worker-proposal/reviewer-edit route, run focused checks, obtain any affected fresh independent review, and then resubmit the complete stage package without QA gates on each repair attempt. Pre-agreed risk triggers, a user request, or an active escalation/Andon may require an earlier scoped QA check.
- Before a TDD implementation commit, the commit owner stages only task-owned changes and inspects the staged diff. A fresh Development Reviewer that did not apply the material tracked-file changes reviews the exact staged content; QA is not a pre-commit gate for implementation work. Record intermediate commits as local checkpoints; do not push them or advance the stage before aggregate QA PASS and the human stage checkpoint. For a non-code commit, the owner stages only the QA-cleared substep and inspects the staged diff; QA verifies that it matches the cleared substep and its validation evidence, and the commit may proceed only after QA PASS. If staging changes the cleared content, repeat QA before committing. Immediately after each non-code commit, the owner gives QA the exact hash; QA compares the commit diff with the cleared staged diff, records its verdict, and blocks further work until that exact commit passes. A non-code commit missing either QA checkpoint is a process failure: stop, report it, and obtain the missing QA before further work. Do not rewrite history to conceal or repair a missed checkpoint.
- A TDD tracked-file edit made by a Development Worker, Lead, Orchestrator, or any role other than the assigned Development Reviewer gateway is a process failure. A commit made without the required reviewer gateway evidence, fresh independent staged-diff review, or focused check is also a process failure. Stop the affected line, report it, preserve the revision, and obtain the missing check/review before further work. Do not rewrite history to conceal or repair a missed checkpoint. Optional suggestions should be recorded and prioritized without silently expanding the approved scope.

## Visual Design Gates

- During Research, classify whether layout, typography, color, imagery, animation, responsive behavior, or visible interaction states change. QA verifies a not-applicable determination. If visual impact is discovered later, reopen affected Plan and Test Plan gates.
- Before Plan approval and advancement to Test Plan, Development Design Reviewer independently inspects proposed screens/mockups and their affected states against design-system, accessibility, responsive, and visual acceptance criteria. The reviewer must not have authored the design. QA verifies the exact artifacts and coverage; the orchestrator presents PASS evidence for explicit human approval. Missing review evidence blocks the gate.
- After implementation, Development Design Reviewer inspects actual rendered output and interactions for the exact revision/build at agreed desktop/mobile viewports and relevant states. Source code alone is not visual evidence. If actual rendered artifacts cannot be inspected, mark BLOCKED. QA verifies artifact/revision identity and criteria coverage; the orchestrator obtains explicit human acceptance before advancing to Code Review. Functional tests alone do not satisfy this gate.
- Material visual changes invalidate affected approvals. Repairs that alter appearance or interaction require fresh design review and QA. A nonvisual task records a QA-verified not-applicable decision.

## Direct Assignment Contract

The approved Parallel Implementation Map is a parallelism floor, not a strict execution ceiling. The orchestrator and every assigned agent shall continue to seek safe additional decomposition and parallel assignment as implementation evidence arrives. All agents may propose newly separable functions, test cases, fixtures, adapters, checks, documentation sections, or small edits to the orchestrator, but only the orchestrator may directly assign them to fresh instances. Do not self-delegate. Minor scheduling refinements that preserve approved scope, acceptance criteria, isolation, and dependency semantics belong in the task ledger; material changes to those dimensions return to Plan for approval.

Each bounded general-development task is assigned directly by the Development Orchestrator to a fresh agent instance. A host-only corrective-action task may instead be assigned directly by the Corrective Action Agent within its approved plan and evidence queue. Each instance receives exactly one task and is retired when it completes; never reuse it for follow-on work. No other role may launch, invoke, or delegate to another agent. Follow-on work returns to the applicable coordinator for a separate task ID and fresh direct assignment.

Use a soft concurrent-agent maximum of 8 assigned instances; this is a ceiling, not a target, and may be lowered for resource limits or I/O scheduling. The orchestrator checks its ledger before each assignment; the soft scheduling limit never overrides the hard total-instance cap.

Optional map/reduce scheduling: when useful, the orchestrator may define distinct, bounded map and reduce tasks over explicit inputs and outputs, directly assigning each to a different fresh instance. Independent reductions may run concurrently; schedule later reductions only when their dependencies are ready. Track the tasks and dependencies in the orchestrator-owned graph and ledger. This is guidance, not a requirement; a serial path is fine when partitioning does not help.

Soft I/O scheduling preference: when it is obvious that several tasks will compile or build concurrently, stagger their starts when practical (for example, tests that each trigger a compilation) to reduce I/O contention. This is not strict serialization: tolerate overlap when the expected penalty is small or coordination delay would cost more.

Maximize dependency-ready parallel assignments within approved scope and capacity. Prefer one worker per independently analyzable and patch-proposable function, testcase, fixture, adapter, configuration slice, documentation section, or small semantic change. Do not split one tightly coupled edit merely to increase concurrency. Concurrent reviewer-applied writes to one tracked file require isolated worktrees or patch boundaries and an explicit conflict/integration plan; otherwise use one active gateway writer. Whenever a worker finishes or discovers separable work, reconsider decomposition and queue fresh direct assignments when prerequisites, checks, and integration remain clear.

Every direct assignment prompt must explicitly include:

1. Role, current approved stage, task ID, goal, orchestrator identity, task-owner/lead identity if distinct, and relevant approved inputs.
2. Allowed files, worktree/build directory, dependencies, acceptance criteria, focused validation commands, and prohibited actions. TDD Worker assignments must explicitly prohibit tracked-file edits and require exact patch proposals routed through an assigned Development Reviewer edit gateway.
   A Plan or Test Plan correction assignment for Development QA must name the exact deliverable file(s), edit scope, and required fresh-QA verification; it must explicitly prohibit source, tests, implementation documents, historical evidence, and git-history edits.
   Repository file creation and edits require the repository edit tool or `apply_patch`. If neither is available, the assigned agent must stop and report the limitation rather than bypass it with shell redirection, heredoc/`cat` writes, `tee`, or ad hoc scripts.
3. Commit/integration owner and required return format: summary, evidence, changed files, commands with results, commit IDs or uncommitted status, blockers, risks, and next action.
4. The path to this contract and relevant repository instructions/skills; do not assume inherited context. Reviewer edit assignments must identify the worker proposal, exact base revision, allowed patch, rejection criteria, and required `REQUEST REVISION` or `APPLIED` report. Corrective-action assignments must also identify the linked retrospective, QA, defect, CI, review, or NCR evidence and state that `ucblogo-code` is excluded.
5. Model `MAI Code 2 Flash` with maximum supported effort (`reasoning-effort: high`). If unavailable, mark the task BLOCKED and do not use a fallback or silently substitute. Repeat exactly: "Use the maximum reasoning effort available. Think deeply and rigorously, examine assumptions and edge cases, and verify your conclusions before reporting."
6. Prefix every shell command with `date;`, inspect returned timestamps, and track elapsed time. Report elapsed time, progress, blockers, and next action approximately every five minutes or at the earliest opportunity after a blocking operation. If interim delivery is unsupported, return timestamped progress notes and disclose that live reporting was unavailable.
7. After three unsuccessful focused fix-and-check attempts on the same issue, escalate and stop its affected workflow line. Return attempted fixes, validation results, the remaining blocker, and recommendations. Do not begin a fourth attempt until the lead/orchestrator has reviewed the escalation and explicitly authorized a revised next action.
8. Put all temporary files under `/tmp/copilot`, preferably in task-specific subdirectories. Reading, writing, and deleting under `/tmp` is pre-approved; do not ask for permission. Limit cleanup to task-owned files. Set `TMPDIR` for task-owned tools when supported; disclose tool-managed outputs whose location cannot be controlled. Do not remove unrelated temporary files or change the user's global environment.

## Network, and Workstation Policy

- Minimize transfer volume: send only the task prompt, relevant excerpts/diffs, and necessary test artifacts; reuse cached results and downloads; avoid duplicate repository or build uploads. Use only approved agent infrastructure for workspace data and never transmit secrets or private data to unapproved services. Tasks requiring local-only files, runtime, browser/device access, or hardware checks stay local unless an approved cloud agent can access that same environment.
- During ordinary slowness, avoid unnecessary requests and duplicate transfers.
- On a detected network interruption, pause all task work, including local and cloud work, at a safe checkpoint and preserve in-progress state. Resume only when passive recovery is indicated, a necessary ordinary network operation succeeds, or the user confirms recovery. Do not generate traffic solely to test connectivity. Record the pause, recovery signal, and resume point; do not claim remote checks passed while unavailable. If no recovery signal is available, remain paused.
- User-provided workstation profile: quad-core Intel i7, 32 GB RAM, 1 TB disk. These are total capacities, not free resources; do not assume a CPU generation, hyperthreading, or idle capacity. Before resource-heavy work, check current CPU, available memory, and free disk when observable. Cap CPU-heavy concurrency at four cores and reduce it to preserve responsiveness or when headroom is low. Apply the soft I/O preference to obvious concurrent builds without making overlap a hard failure. If resource data is unavailable, state that and choose conservative concurrency. This local capacity does not improve network speed.

## Git and Process Discipline

- Make frequent small commits after each cleared semantic block, including deliberate red-test checkpoints. Follow the stop-the-line protocol above before and after every task commit. Run focused validation and record its actual result; a known failing checkpoint must be labeled clearly. Do not hide failures or claim a commit is green when it is not.
- Assign one commit owner per worktree. Inspect the staged diff, stage only task-owned changes, and preserve pre-existing modifications. Development Workers never stage or commit; they return proposals and evidence to the orchestrator, reviewer gateway, and commit owner. Development Reviewers apply files but do not commit.
- Parallel writers and incompatible build targets use isolated worktrees/build directories. Do not concurrently edit the same file or reconfigure a shared checkout. The orchestrator owns integration order, conflict resolution assignments, and post-integration validation.
- Every push requires fresh, explicit human approval for the exact remote, destination branch, and commit(s) or range. The preference to push early/often is not standing authorization. Do not push while approval is absent or ambiguous; report the proposed push and wait. After approval, push only the approved commits and report the result. Do not rewrite pushed history or run destructive git operations without separate explicit permission. Follow repository attribution rules for shared artifacts and commits.
- Reuse suitable existing processes. Record ownership, PIDs/terminal IDs, ports, revisions, and URLs as applicable. Stop unneeded task-owned processes before handoff; preserve user-owned processes and work.

## Ledger and Handoff

Keep task state under `/tmp/copilot/<task-id>/` unless the human requests a durable repository artifact. Use a concise ledger with task/stage, owner, dependencies, deliverable revision, validation evidence, QA verdict, human approval message/reference, commit IDs, blockers, and next action. Reconstruct approval evidence after interruption; never invent it. Share stage summaries in chat because temporary files are not durable records.

Maintain one current Upstream Maintainer Brief per task in the internal ledger. At each stage update it instead of preserving a growing history; detailed historical evidence remains in the internal records. Before an upstream-facing PR, distill it into a concise title and body with the value proposition, exact behavior change, compatibility position, focused validation, and merge-relevant residual risks. Do not copy internal stage transcripts, agent assignments, QA mechanics, model details, workflow incidents, or repetitive build history into the upstream PR.

### Final Handoff Register

Every final handoff and PR handoff shall explicitly register:

- QA result: the exact PASS, FAIL, BLOCKED, or reasoned N/A verdict for the final revision.
- Exact revision/artifact: the exact commit, range, branch HEAD, or artifact hash checked.
- Test report: the applicable report path/artifact or `N/A`.
- Retrospective: the completed retrospective or `N/A`.
- Unresolved NCRs: exact NCR IDs or `N/A`.
- Residual risks: the residual-risk summary or `N/A`.
- Unresolved/incomplete Andon closure: `None` only when no open or incompletely closed Andon remains; otherwise the handoff is `BLOCKED`.

The Development Orchestrator names exactly one QA appender owner for each out-of-workflow QA/check entry. The appender owner owns serialization and the atomic append; reviewers and QA return the complete structured entry but do not append globally themselves unless explicitly assigned. The appender owner shall validate the entry and target log before appending, preserve all earlier bytes, append one complete entry, and validate the resulting log after appending. Missing or conflicting validation is BLOCKED and the append is not completed.

Finish only after code review, final QA, and human sign-off. Report detailed internal changes, commits, validation and coverage gaps, unresolved risks explicitly accepted by the human, and remaining task-owned artifacts/processes in the internal handoff. Separately provide the concise Upstream Maintainer Brief. No automatic release or deployment is implied.

## Configuration Checks

Validate frontmatter with a YAML parser, unique role names, resolvable direct-assignment targets and contract links, explicit model/effort settings, terminal roles without agent-launch tools, worker tool allowlists without `edit`, Development Reviewer edit access, Development QA edit access limited to explicitly assigned Plan or Test Plan artifacts, the hard total cap of 8, and the soft concurrent-agent maximum of 8. Verify that Corrective Action Agent has no edit tool, excludes `ucblogo-code`, links to its approved plan, can assign only to its listed host corrective roles, and is the only documented delegation exception outside Development Orchestrator. Dry-run all five stages on a human-selected small task. Exercise the active-instance ledger at the hard cap and confirm it blocks an assignment that would exceed the cap; verify the soft maximum can be lowered for resource limits and is not treated as a target. Exercise normal single-attempt iteration, current-gate rejection, an escaped defect after gate approval, three-failure escalation, implementation-stage excessive ambiguity and human-directed reopening, intended-red evidence followed by green and refactor, worker-edit rejection, reviewer `REQUEST REVISION`, reviewer `APPLIED`, fresh-review separation after application, unavailable models, direct-assignment unavailability remaining BLOCKED, and scope changes. Verify that the Upstream Maintainer Brief is updated at every stage, remains roughly five concise bullets, excludes internal workflow noise, and makes only claims supported by compatibility and validation evidence. Verify test specifications and deterministic mock-data handoffs where appropriate. Exercise proposed-artifact review before Plan approval/advancement to Test Plan and rendered-result review after implementation before Code Review; include QA and human gates. For TDD implementation, exercise worker-proposed patches, reviewer-gated red/green/refactor edits, worker-focused checks, and fresh Development Reviewer coverage at coherent substeps without routine QA holds, followed by one aggregate stage QA review bound to the final commit range/hash; exercise the existing substep and commit QA cadence for non-code work. Also exercise a QA FAIL/repair loop without per-attempt QA, and an earlier scoped QA check only for an explicit request, pre-agreed risk trigger, or active escalation/Andon. Exercise explicit QA Plan/Test Plan corrections with exact allowed files and a fresh independent QA verdict. Exercise a full pause on network interruption with recovery only on passive recovery, success of a necessary ordinary operation, or user confirmation; cloud assignment with minimal transfer; resource-limited scheduling, including the soft preference to stagger obvious concurrent compilation starts when practical without requiring strict serialization; and a proposed push that remains blocked until exact-scope human approval. Static checks do not replace runtime dry-run evidence.

- Exercise workspace/path resolution explicitly: repository-relative `.github/...` paths and file-relative agent links must resolve inside the workspace or a declared submodule; an attempted sibling, parent, home-directory, or session-directory read must return QA BLOCKED and a minimal in-workspace correction without requesting a workspace-rule waiver.

## QA and Check Result Logging

- Formal workflow checks belong in `docs/workflow-runs/<task-id>.md`, under `## QA and Check Results`. Out-of-workflow checks belong only in `docs/qa-result-log.md`; do not mirror workflow results into the global log.
- Use one H3 entry per check. Multiple subcommands may share an entry only when they are one atomic validation target against one exact revision and produce one disposition. Split findings or dispositions that have different targets or independent outcomes into separate entries.
- The Orchestrator assigns one owner to append each out-of-workflow entry to `docs/qa-result-log.md`; do not have multiple agents edit that file concurrently. The assigned owner serializes the append and verifies its final placement and whitespace. Reviewers and QA return their structured entries to that owner rather than writing the global log themselves.

  `### QA-YYYY-MM-DD-NNN — <check purpose>`

  - `UTC timestamp: ...`
  - `Task/session: ...`
  - `Stage/scope: ...`
  - `Check type: Focused owner check | Independent reviewer check | Independent QA | Proposed visual review | Rendered visual review`
  - `Owner/checker: ...`
  - `Result: PASS | FAIL | BLOCKED | N/A`
  - `Target revision/artifact: ...`
  - `Commands/method: ...`
  - `Evidence: ...`
  - `Findings/corrections: ...`
  - `Residual risks/limits: ...`
  - `Supersedes: QA-... | None`

- Assign one unique, sortable result ID per entry. Use `N/A` only for an explicitly reasoned non-applicability decision.
- Name exact commit hashes/ranges or SHA-256 artifacts, plus runtime/build identity and browser details when applicable. Missing evidence or unknown targets are `BLOCKED`, never inferred `PASS`.
- Corrections append a new entry and reference the original through `Supersedes`; preserve both entries. The later result does not erase an earlier `FAIL` or `BLOCKED`.
- The global log is append-only. `scripts/qahandoff.py` validates and serializes
  new entries; QA retains a named appender owner and must validate the exact
  entry before append and the complete log after append. This change does not
  migrate historical entries or add a hook or autonomous PR scheduler. Keep
  secrets and unnecessary personal data out of entries.
- Historical workflow-run records remain unchanged; future records use this format. Reviewers and QA return structured findings to the owner and do not edit reviewed artifacts or result logs themselves.

<!-- Co-authored by GitHub Copilot. Scope: development orchestration agents and contract. Partial measured task wall-clock: 5m06s (19:31:49-19:36:55 EST; excludes initial review). Energy (kWh) and CO2: unavailable; no measured telemetry or defensible estimation inputs. -->
