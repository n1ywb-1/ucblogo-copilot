# Plan: Host Corrective-Action Workflow

> **Status:** PR 6 and PR 7 implementation plans approved on 2026-12-04.
> PR 8 is the bounded cloud retrospective/corrective-action trigger
> implementation. PR 9 remains proposed and disabled. No source push or
> pull request is authorized by this document alone.

## Objective

Create a sustainable host-side process that continuously turns verified
process defects into small reviewable `ucblogo-copilot` pull requests. The work
must improve the WASM integration workflow without entering, editing, building,
or committing to `ucblogo-code`.

The program is intentionally incremental. It shall not attempt to solve every
historical workflow defect in one implementation.

## Ownership

- Before the Corrective Action Agent is bootstrapped, the human maintainer
  owns this plan and the Development Orchestrator maintains its status.
- After the Corrective Action Agent passes its bootstrap gate, it owns this
  plan's execution order, NCR intake, deduplication, and corrective-PR queue.
- The human maintainer retains approval of Andon closure, automation enablement,
  pushes, and merge policy.
- The Corrective Action Agent shall never edit the active workspace directly.
  It shall coordinate workers in isolated task worktrees and use independent
  review/edit routing before opening a pull request.
- The agent may create draft PRs for later review. It shall not merge, deploy,
  rewrite pushed history, or modify the WASM source repository.

  The production execution plane is cloud-only. GitHub Actions or an explicitly
  approved equivalent cloud runner shall provide an ephemeral checkout and
  isolated task worktrees for the agent. Correctness shall not depend on a local
  hook, local model runtime, or the maintainer's network. Local agent execution
  is an explicitly requested development dry run only, never an automation
  dependency.

  The agent shall also make evidence-backed recommendations that fall outside the
  low-hanging-fruit queue. Larger, uncertain, cross-cutting, or
  dependency-changing findings shall not be implemented speculatively. The agent
  shall notify the human maintainer and open an issue in `ucblogo-copilot` with
  the evidence, impact, proposed direction, alternatives, and approval question.
  Implementation begins only after explicit human approval of that issue's
  scope. Source-project issues remain outside its authority.

## Inputs

The forward process may consolidate evidence from:

- retrospective reports;
- QA result logs and structured QA returns;
- workflow-run records;
- defect reports and security reviews;
- failed or blocked agent tasks;
- user corrections;
- pull-request reviews and CI failures;
- hook, formatter, validator, or pre-push failures;
- explicit Andon events;
- recurring process observations not yet represented by a durable record.

Historical records remain unchanged. New findings link to historical evidence
instead of rewriting it.

## Product Boundary

This plan applies only to `ucblogo-copilot` policy, agents, hooks, scripts,
skills, tests, workflow automation, and quality records. It shall not:

- implement an upstream WASM PR;
- edit, commit, build, test, or push `ucblogo-code`;
- preempt another source-project PR;
- authorize package or build changes in the UCBLogo runtime;
- automatically merge a corrective-action PR;
- treat a local QA PASS or PR draft as upstream approval.

## Non-Conformance Report Contract

### Core Rule

An NCR shall be generated every time a process defect or product defect is
detected. Quality is every agent's responsibility: the detecting agent is
responsible for reporting enough information for the NCR to be actionable,
even when another role is assigned to repair the issue.

The forward source of truth shall be one canonical GitHub issue labeled `ncr`
for each incident. The issue title shall use
`[NCR] NCR-YYYY-MM-DD-NNN: <symptom>` and the body shall include marker
`<!-- ucblogo-ncr-v1 -->`. Historical QA logs, retrospectives, reviews, and workflow records remain
evidence sources and are linked from the issue rather than rewritten or
extended.

### Minimum NCR Entry

Each NCR shall record:

1. unique NCR ID and UTC timestamp;
2. detector, role, task, stage, and exact repository/worktree/branch;
3. exact artifact, base/head, or commit revision;
4. linked evidence from QA, retrospective, CI, review, hook, or conversation;
5. observed non-conformance in factual terms;
6. severity, user/reviewer impact, and affected downstream work;
7. immediate containment or stop decision;
8. whether an Andon is active;
9. proposed correction, owner, allowed scope, and target checks;
10. resolution actions and exact reviewed revisions;
11. validation results and residual limits;
12. final status and human approval when Andon applies.

Missing fields make the NCR incomplete. A source incident may be linked to
one primary NCR and referenced as duplicate evidence by later reports.

### Disposition

An NCR shall use one of these states:

- `OPEN`: detected and not yet contained;
- `CONTAINED`: downstream work is protected while correction proceeds;
- `FIXED_PENDING_VERIFY`: correction exists but exact validation is incomplete;
- `RESOLVED`: immediately correctable defect is repaired and verified;
- `BLOCKED_ANDON`: work cannot continue safely or within authority;
- `HUMAN_APPROVED_CLOSED`: blocked Andon closure has been approved;
- `DUPLICATE`: linked to an existing NCR without independent impact.

### Immediate Resolution

If the defect can be corrected immediately within the current approved scope:

1. contain the issue;
2. create the NCR before treating the issue as resolved;
3. make the bounded correction through the normal role/edit gateway;
4. run focused validation;
5. link the exact correction revision and evidence;
6. mark the NCR `RESOLVED`.

The existence of an attempted fix is not resolution. Exact verification
evidence is required.

### Andon Resolution

If a defect cannot be corrected immediately, the detecting agent shall mark
the NCR `BLOCKED_ANDON` and stop affected work.

An Andon shall not be cleared until:

1. the NCR contains the complete defect and impact statement;
2. the corrective action and exact revision are recorded;
3. required validation and fresh independent review are complete;
4. QA confirms the exact artifact and resolution evidence;
5. the human maintainer explicitly approves closure; and
6. the NCR is `HUMAN_APPROVED_CLOSED`.

Silence, a passing test, a local commit, a pushed branch, or a draft PR is not
human approval of Andon closure.

## PR Sequence

PRs remain small and independently reviewable. The corrective-action program
shall not batch unrelated policy, tooling, and runtime automation.

### PR 1: Task Preflight Card

Require each delegated task to verify:

- repository root and target repository;
- branch and exact starting SHA;
- isolated worktree;
- staged, unstaged, and untracked state;
- allowed, excluded, and protected paths;
- edit, commit, push, and PR permissions;
- relevant skills and path instructions.

Missing or conflicting preflight data is `BLOCKED`, not an assumed default.

### PR 2: Correction and Retry Discipline

Add deterministic rules for:

- immediately stopping actions contradicted by a user correction;
- requiring a new hypothesis before retrying a failed path;
- treating attachments as evidence, not automatic scope expansion;
- denying outside-workspace discovery;
- preserving a concise failed-attempt record for handoff.

### PR 3: Active-Scope and Protected-Hunk Guard

Require every implementation plan and assignment to distinguish:

- active scope;
- historical evidence;
- excluded files;
- protected files or hunks;
- stop conditions;
- human approval boundaries.

Require a pre-review and pre-commit comparison of the staged diff against that
scope statement.

### PR 4: Revision-Bound Evidence Guard

Define and validate the minimum evidence tuple:

- exact artifact or commit hash;
- command and result;
- reviewer or QA identity;
- verdict;
- approval state;
- linked NCR or `N/A` rationale.

Changing the target revision invalidates dependent evidence until refreshed.

### PR 5: QA and Deliverable Handoff Helper

Add a host-only validator/appender for canonical QA entries and require the
final handoff to register:

- test report when applicable;
- retrospective or explicit `N/A`;
- unresolved NCRs;
- exact revisions and residual risk.

Keep automatic accounting, metrics, and Git mutation outside this PR.

### PR 6: Corrective Action Agent Bootstrap

Add the host agent definition and operating contract. The agent:

- reads approved QA, NCR, retrospective, defect, CI, and review sources;
- owns this plan after bootstrap;
- deduplicates and ranks findings;
- creates bounded task packets and PR proposals;
- records larger recommendations as `ucblogo-copilot` issues and requests
  approval before implementation;
- uses a flat worker pool within the existing cap;
- never edits the active workspace directly;
- never modifies `ucblogo-code`;
- uses isolated task worktrees and independent reviewer routing;
- opens draft PRs but does not merge, deploy, or clear Andon.

Bootstrap acceptance requires focused policy checks and an independent review.
No corrective-action automation is enabled by this PR.

### PR 7: NCR Process

This is the bootstrapped agent's first implementation job.

Implement canonical GitHub-issue NCR intake and supporting deterministic
checks. The scope includes:

- issue label `ncr` and title/body canonical format;
- unique sortable NCR IDs;
- required fields and allowed issue states;
- duplicate-source linking;
- immediate-resolution path;
- `BLOCKED_ANDON` clearance path;
- issue safe-output creation and exact issue-number intake;
- role/agent policy requiring every detecting agent to create or route an NCR;
- integration with QA, retrospective, and workflow-result handoffs;
- tests for complete, incomplete, duplicate, resolved, blocked, and
  human-approved NCR issues.

The issue is the only forward NCR authority. Link prior historical records,
retrospectives, QA results, and evidence from canonical issues instead.

### PR 8: Cloud Retrospective and Corrective-Action Trigger

Add one GitHub Actions workflow for approved `push`, `pull_request`,
`workflow_dispatch`, and `schedule` events. It shall use an ephemeral
checkout, `GITHUB_EVENT_PATH`, exact repository/ref/HEAD identity, and
changed files or a supplied exact target. It shall not depend on a local hook,
model runtime, active workspace, local network, or external credential.

The workflow shall use `scripts/retrocheck.py` to validate exactly one
canonical retrospective or N/A JSON record and emit a machine-readable trigger
artifact. A canonical record binds:

- exact repository, artifact, and revision SHA;
- task/stage;
- QA/review evidence;
- open NCR IDs;
- residual risks;
- next action;
- approval state;
- N/A reason and exact target when applicable.

Forward records live below `docs/quality/retrospectives/`. Historical reports
and QA logs remain unchanged.

For `pull_request`, the check shall require a changed canonical file or
supplied PR-body record whose exact revision equals the PR head SHA. Missing,
stale, malformed, or mismatched evidence shall fail the cloud check.

For `push`, the check shall inspect the exact push head and changed files,
accept a changed canonical record, or generate an explicit exact-SHA N/A
without source mutation.

For `workflow_dispatch`, an explicit target SHA requires an explicitly
supplied or canonical exact-target record. Without an explicit target SHA,
the runner validates the exact checked-out head and current open NCR queue.
For `schedule`, it validates the exact scheduled head and current open NCR
queue; it does not invent a target SHA.

The evidence artifact shall report target event identity, retrospective/N-A
verdict, open NCR summary, and next corrective-action eligibility. The trigger
shall not invoke the Corrective Action Agent or a model, mutate source, create
PRs/issues, merge, deploy, or implement scheduler behavior. An optional local
pre-push helper may improve feedback but shall never be required for
correctness or completion.

### PR 9: Manual Corrective-Action Agentic Workflow Pilot

After the agent, NCR issue process, and cloud trigger pass their focused gates,
add a manual `workflow_dispatch` GitHub Agentic Workflow pilot. The pilot shall:

- run from an ephemeral checkout rather than the user's active workspace;
- use the exact approved base SHA and disable submodules;
- load the pinned host policy, skills, agent definition, and exact base revision;
- read complete canonical NCR issue and retrospective evidence;
- run exactly one bounded task with finite turn and credit limits;
- use read-only agent permissions and a separate draft-PR safe-output job;
- enforce one draft PR maximum and host-only path allowlists;
- require exact base SHA, base/source branch, allowed-files, and patch limits;
- create no PR when task preflight or validation is blocked;
- prevent merge, deployment, and `ucblogo-code` access;
- remain manual; do not add a schedule or post-push queue activation.

The `COPILOT_GITHUB_TOKEN` secret belongs only to the agent engine and shall
not be placed in workflow-level environment variables or exposed to safe
outputs. Push and draft-PR authority remain explicit and separately approved.

### PR 10: Manual Corrective-Action Queue Scheduler

After the manual pilot proves exact cloud execution, add a deterministic
manual-only queue scheduler. Scheduling remains disabled: the workflow has
`workflow_dispatch` only, and `dispatch_pilot` defaults to `false`.

The manual scheduler:

- verifies the exact approved base branch and SHA;
- reads canonical open NCR issues and open draft corrective PRs;
- deduplicate incidents and select only small independent fixes;
- skips source-repository, blocked, incomplete, or already-linked candidates;
- exactly uses `--limit 1000` for issue and pull-request reads, without a
  pagination loop;
- at 1000 items in either fetched list, emits a loud warning and error and
  stops planning because evidence may be incomplete;
- records skipped candidates and a stable stop reason without inventing
  success;
- uploads one deterministic queue-plan artifact;
- dispatches at most one existing manual pilot run only when the human sets
  `dispatch_pilot` to `true`;
- never grants issue, content, PR, merge, deployment, or `ucblogo-code` write
  authority to the scheduler.

The scheduler uses the Actions token only for read operations and workflow
dispatch. The pilot retains its separate engine secret and draft-PR safe-output
contract.

### Future: Scheduled and Event-Driven Enablement

A later PR may add `schedule`, post-event activation, and automatic dispatch
defaults only after one successful queue selection and one successful pilot
implementation run. That PR shall add an exact trigger-event identity,
overlap/concurrency limit, failure budget, queue starvation handling, kill
switch, and explicit human enablement approval. It shall not be implemented by
the manual scheduler PR.

### PR 11: Engineering Change Request Issue Form and Lifecycle

Add the forward Engineering Change Request issue form and host lifecycle
contract. The scope includes:

- `.github/ISSUE_TEMPLATE/ecr.yml` and
  `.github/ISSUE_TEMPLATE/config.yml`;
- title `[ECR] ECR-YYYY-MM-DD-NNN: <summary>`;
- the `ecr` label and `<!-- ucblogo-ecr-v1 -->` body marker;
- target repository values for `n1ywb-1/ucblogo-copilot`,
  `n1ywb-1/ucblogo-code`, and `both`;
- deliverable, problem/opportunity, outcome, measurable acceptance,
  optional draft plan, unresolved risks, deviations, extra/reduced checks,
  reduction rationale, risk/effort, ECR state, and human approval fields;
- lifecycle states for draft, review, ready, blocked, implementation,
  implemented, closed, and superseded;
- `ecr-ready` and `ecr-blocked` label transitions;
- an implementation gate requiring `Approved` human approval, `Ready` state,
  independent QA PASS, and `ecr-ready`.

This PR is host-only. It SHALL NOT implement source behavior, edit
`ucblogo-code`, migrate or rewrite historical records, merge, deploy, or
enable the scheduler.

### PR 12: ECR Cloud Implementer and CA Coordination

Add a future separate cloud ECR implementer contract while keeping the
Corrective Action Agent coordinator-only. The scope includes:

- dispatch only after the issue is `Ready`, human approval is `Approved`,
  independent QA passes, and `ecr-ready` is present;
- repository-specific packets for `n1ywb-1/ucblogo-copilot`,
  `n1ywb-1/ucblogo-code`, or separate host/source deliverables for `both`;
- isolated cloud worktrees and exact revision-bound evidence;
- source-repository implementation owned exclusively by the future cloud ECR
  implementer;
- no active-workspace writes and no `ucblogo-code` writes by the Corrective
  Action Agent;
- fresh reviewer and QA evidence for every implementation and material repair;
- explicit approval for push and draft PR creation; no merge or deployment;
- no scheduler enablement by this contract alone;
- explicit blocked and superseded handling for pending or denied approvals.

The CA agent SHALL read, rank, deduplicate, and hand off Ready ECR packets.
It SHALL create or route host-only corrective packets but SHALL NOT present
itself as the source implementer. The future implementer SHALL own source
branches, patches, checks, commits, and draft PR creation only after its
separate authority and execution plane are approved.

## Evidence Sources and Priority

The Corrective Action Agent shall rank candidates by:

1. active Andon or safety boundary;
2. repeated defect across multiple records;
3. risk to revision/worktree ownership;
4. risk of incorrect QA, approval, or scope claims;
5. maintainer review burden;
6. implementation effort and reversibility.

Low effort is not enough by itself. The smallest candidate must have a clear
defect, evidence, acceptance check, and bounded ownership.

## Stop Conditions

Stop the corrective-action line when:

- the active workspace is the only available write state;
- target repository, branch, or SHA is ambiguous;
- an NCR lacks enough evidence to define a safe corrective action;
- a candidate expands beyond a bite-sized host-only PR;
- the scheduler would touch `ucblogo-code`;
- an active Andon lacks a complete human-approved NCR closure;
- automation lacks explicit enablement or push authority;
- production operation would depend on a local hook or local network;
- the scheduler reaches the 1000-item issue or pull-request fetch boundary and
  stops loudly because evidence may be incomplete;
- three focused attempts fail on the same corrective item.

## Acceptance Criteria

The program is working when:

- every newly detected defect has an NCR or is linked to an existing duplicate;
- every Andon has a `BLOCKED_ANDON` NCR and cannot clear early;
- no historical record is rewritten by consolidation;
- the Corrective Action Agent never edits the active workspace;
- all corrective changes occur in isolated, reviewed, revision-bound PRs;
- retrospectives are available before authorized pushes or have explicit `N/A`
  evidence;
- automation produces only small draft PRs for human review;
- cloud runs use ephemeral state and remain isolated from active local
  workspaces;
- normal corrective-action operation completes without local hooks, model
  processes, credentials, or network connectivity;
- queue pressure never suppresses NCR/issues or corrective-PR work; the
  1000-item fetch boundary produces a loud stop, not silent truncation;
- larger recommendations appear as issues and receive explicit approval before
  implementation;
- WASM integration source work remains outside this agent's write boundary.

<!-- Co-authored by GitHub Copilot. Scope: host corrective-action workflow plan. -->
