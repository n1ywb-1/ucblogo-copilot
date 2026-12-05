# Plan: PR Review Re-entry and Upstream PR Lifecycle Workflow

> **Status:** Draft plan; no workflow, policy, agent, source, or Git operation is
> authorized. It requires independent Plan QA and explicit human approval before
> implementation begins.
>
> **Strict-routing dependency:** The related
> [strict write-routing draft](./strict-agent-write-routing.md) is preserved as
> future work and is not part of this plan's implementation. Until that separate
> plan is revised, approved, and implemented, handoff and authority controls
> remain procedural rather than runtime-enforced.

## Objective

Make external pull-request review feedback a normal, repeatable workflow input
instead of an ad hoc context handoff. Preserve the six-stage development
controls while allowing Research to perform broad experimentation and provide
working samples to later implementation workers.

Prepare the workflow for future WASM upstream-integration PRs so each PR has:

- an exact base, branch, scope, review question, predecessor, and stop
  condition;
- a durable lifecycle record;
- a standard path from review feedback into Research;
- an unambiguous current stage and authorization boundary;
- reusable, validated research samples and test evidence;
- separate approval for commits, pushes, PR updates, baseline changes, and
  thread resolution.

This plan is prompted by the Phase 1 PR 1 repair handoff at commit
`49015a8b90e9310635df0f3f2ecdf55e361c7299`. Historical handoffs, reports, and
earlier approvals shall remain unchanged.

## Confirmed policy decisions

1. PR review change requests are normal work, not an Andon event. They normally
   arrive after implementation has reached a review pause, so unrelated
   production lines remain stopped or inactive rather than requiring an
   emergency process.
2. A new PR review cycle normally re-enters at Research.
3. Research, Plan, and Test Plan artifacts are drafts until their applicable
   QA and human approval gates pass.
4. A handoff or draft repair plan never authorizes implementation by itself.
5. Research may build, test, instrument, patch, prototype, and provide working
   sample code when useful. Experiments must be isolated or otherwise clearly
   identified as research and must not silently become PR integration work.
6. Development Workers should receive explicit, worker-ready specifications and
   useful samples instead of being expected to rediscover Research findings.
7. Immediate implementation is an exception for an explicitly approved,
   narrowly scoped deviation. PR feedback does not itself grant that deviation.
8. Local commits, pushes, baseline refreshes, PR comments, thread resolution,
   upstream PR creation, merges, and releases remain separate exact-scope
   actions. Missing the exact repository, remote, branch, revision/commit range,
   destination, artifact, or approver keeps that action BLOCKED.

## Problems to address

### Re-entry classification

The current contract explains escaped-defect reopening but does not explicitly
define the normal transition from external PR review feedback back into the
workflow. A fresh agent can therefore mistake a context-continuation handoff for
implementation authority.

### Research authority

The Research Agent currently prohibits project builds, tests, installations,
source edits, and working prototypes. That conflicts with the desired role of
Research: validate assumptions early, reject infeasible approaches, and hand
developers executable evidence.

### Draft-artifact authority

Existing plans use several status phrases and do not share a canonical
authorization vocabulary. Terms such as draft, proposed, handoff plan, and
saved for a fresh agent can be interpreted inconsistently.

### Handoff shape

The ledger requires useful state, but handoffs lack one canonical schema that
separates:

- historical evidence;
- current stage;
- authorized action;
- prohibited action;
- exact revisions;
- QA and human approvals;
- next gate;
- GitHub and push authority.

### PR lifecycle and review state

The upstream integration tracker records PR sequence and completion gates, but
does not define each PR's repeated review cycles, review-thread ownership, CI
artifact identity, resubmission evidence, or relationship between fork review,
upstream submission, and upstream disposition.

## Proposed policy model

### A. Workflow transition classes

Define three distinct classes:

1. **Normal progression:** the next approved stage after a PASS and explicit
   human approval.
2. **Normal rework/re-entry:** returned evidence or feedback starts a new
   Research cycle. This is expected workflow iteration, not a deviation and not
   an Andon.
3. **Exception/deviation:** the human explicitly authorizes skipping, merging,
   or shortening a stage. The record names the default rule, exact exception,
   rationale, limits, affected stages, validation, rollback, and expiry.

Escaped defects, systemic blockers, and active Andon events continue to use the
existing stop-the-line rules. PR review feedback shall not automatically
inherit that classification.

### B. PR review re-entry

For a submitted PR receiving comments or requested changes:

1. Freeze and record the reviewed head, base, PR number, branch, remote, comment
   set, thread state, CI run, and artifact identities.
2. Create a review-reentry record naming the trigger, current stage, exact
   revision, required inputs, and explicitly prohibited PR mutations.
3. Enter Research by default.
4. Allow Research to verify, reproduce, challenge, prototype, and provide
   samples.
5. Produce a fresh Research report with independent QA and human approval.
6. Create a new or revised Plan, rather than silently upgrading an earlier
   draft.
7. Reopen the Test Plan when behavior, security, lifecycle, CI, artifact, or
   negative-path expectations may change.
8. Implement and review only after the applicable gates pass.
9. Push and respond to threads only under separate exact-revision approval.

### C. Research experimentation contract

Research shall remain evidence-producing rather than integration-oriented.
Researchers may:

- inspect and edit isolated worktrees or task-owned disposable state;
- run focused builds, tests, static checks, CI reproductions, and live probes;
- add temporary fixtures, instrumentation, or test cases;
- write substantial patches or prototypes;
- produce working sample code for Planning and implementation workers;
- install dependencies only when existing repository policy or an explicit
  Research assignment authorizes it;
- retain compact samples in the research record or a named Research artifact
  directory.

Researchers shall:

- record exact base revision, commands, environment, failures, and cleanup;
- distinguish validated sample behavior from production-ready implementation;
- state limitations, assumptions, integration risks, and remaining tests;
- avoid silently modifying the reviewed PR branch;
- avoid presenting a sample as an approved Plan or reviewed implementation;
- preserve private or third-party data boundaries.

### D. Canonical artifact states

Adopt these normalized statuses:

- `Draft — not approved`
- `Research — in progress`
- `Research — QA pending`
- `Research — human approval pending`
- `Plan — draft`
- `Plan — human approval pending`
- `Plan — approved at <revision>`
- equivalent stage-specific forms
- `Historical — preserved, not active authority`
- `Superseded by <artifact or revision>`

Every draft must state what it authorizes now and what it does not authorize.
Status names are descriptive; only the stage workflow and exact human approval
establish authority.

### E. Distinguish handoff kinds

“Handoff” is a generic transport operation: one agent may pass any current unit
of work to another agent. A checkpoint handoff during an approved implementation
stage does not restart Research merely because the owner or context window
changed. The receiving agent resumes the exact approved stage, scope, revision,
and remaining packet unless the task or evidence itself requires a stage
re-entry.

Define handoff kinds, at minimum:

1. **Stage-continuation handoff:** pauses and resumes work within the same
   approved stage and scope, often after a local checkpoint commit or context
   rollover. It preserves implementation authority already granted for the
   remaining approved packet.
2. **Review-reentry handoff:** carries external PR feedback into a new Research
   cycle because the external evidence changes or challenges the submitted
   work.
3. **Gate-transition handoff:** passes a QA- and human-approved artifact to the
   next stage.
4. **Escalation/Andon handoff:** preserves evidence while affected work is
   stopped and awaits resolution or authorization.
5. **Research-artifact handoff:** transfers findings, experiments, prototypes,
   and samples to Planning or implementation without granting implementation
   authority by itself.
6. **Cloud/local handoff:** supplies an approved work packet across execution
   environments without changing the task's stage or authority.

The handoff envelope shall identify its kind. Authority derives from the
underlying stage approval and the envelope's explicit allowed/prohibited
actions, not from the generic word “handoff.”

The committed
[strict write-routing draft](./strict-agent-write-routing.md) proposes a
generic task manifest and hardened handoff boundary for all delegated sessions.
It is currently a design draft, and its runtime implementation is explicitly
deferred. This plan shall use the draft's useful handoff concepts procedurally:
exact task/worktree identity, stage authority, checkpoint state, file
ownership, evidence, and return format. It shall not require or duplicate a
runtime router. W2.4 and W3.1 shall remain compatible with a future
manifest-based envelope once the separate design addresses its worktree,
Research, generated-output, role, branch-revalidation, and Git-staging
concerns.

### F. PR review-reentry packet

Add a repository template for the PR review-reentry handoff kind with:

1. Task/PR identity and trigger
2. Historical predecessors and superseded artifacts
3. Exact repository, remote, branch, base, head, and checkout
4. Current stage and authorized next action
5. Evidence inputs
6. Allowed actions
7. Prohibited actions
8. Experimental/sample-code policy
9. Commit and push authority
10. PR-comment and thread-resolution authority
11. Baseline and generated-artifact authority
12. QA verdicts and exact target revisions
13. Human approvals and revision references
14. Unresolved questions, risks, and cleanup/process ownership
15. Required return format

### Action authorization matrix

The packet shall carry a row for every externally meaningful action:

| Action | Required identity | Default state | Approval rule |
| --- | --- | --- | --- |
| Local task commit | Repository/worktree, exact staged paths, base/head or commit range, commit owner | BLOCKED | Human approval for the exact semantic checkpoint or policy stage; stage-specific worker/Lead restrictions still apply |
| Push | Repository/remote, source branch, destination branch, exact commit/range | BLOCKED | Fresh human approval for the exact push; no inherited approval |
| PR create/update | Repository, PR/base/head, exact head revision, title/body or operation | BLOCKED | Fresh exact-scope approval |
| PR comment/thread reply | Repository, PR, thread/comment ID, exact revised head, proposed text | BLOCKED | Approval may cover an explicit thread set and revision only |
| Resolve review thread | Repository, PR, thread ID, exact repair commit and evidence | BLOCKED | Separate approval after revised-head evidence; never inferred from a comment approval |
| Baseline write/refresh | Baseline set, exact hashes, rendering environment, candidate artifacts | BLOCKED | Separate baseline/screenshot approval |
| Merge | Repository, PR, merge method, exact head/base, required checks | BLOCKED | Separate final merge approval |
| Upstream PR | Exact upstream repository, base/head, title/body, source revision/range, and target PR | BLOCKED | Separate upstream-PR approval |
| Release | Exact repository, release/tag identity, source revision/range, assets, and target channel | BLOCKED | Separate release approval |
| Deploy | Exact repository, environment, artifact/revision, destination, and workflow/run identity | BLOCKED | Separate deployment approval |
| Workflow cutover | Candidate commit range, prior revision, changed policy/role artifacts, frozen evidence package | BLOCKED | Explicit human cutover approval after aggregate QA |
| Workflow rollback | Restored revision or approved forward-revert range, rollback diff, verification command set | BLOCKED | Separate human rollback approval and independent rollback QA |

An approval expires after a material change to any identity or proposed content
field. The absence or ambiguity of a required field is BLOCKED, never an
assumed permission.

The template supplements the generic handoff contract; it does not replace a
checkpoint handoff used to continue the same approved implementation stage.
Historical handoffs shall not be retroactively reformatted.

### G. Upstream PR lifecycle packet

Add a reusable packet for every future WASM upstream-integration PR with:

- workstream and phase;
- semantic PR number versus repository/host PR number;
- exact upstream master or predecessor SHA;
- branch and remote;
- one review question;
- scope, non-goals, file ownership, and exclusions;
- Python/Pillow, native, Web, baseline, and artifact policy decisions where
  applicable;
- predecessor disposition and stop conditions;
- original Research, Plan, Test Plan, implementation, Review, QA, and approval
  revisions;
- fork-PR and upstream-PR identities, when created;
- review-cycle/re-entry records;
- CI run, artifact, baseline hash, and thread-resolution evidence;
- push/PR/merge authority;
- current lifecycle state and next stage.

The existing PR tracker shall link to these packets rather than embed the
complete review-cycle history.

## Proposed changes

The implementation plan shall update these surfaces, integrating current dirty
changes rather than overwriting them:

- `.github/workflows/development-orchestration.md`
  - add transition classes, PR review re-entry, Research experimentation,
    draft authority, handoff-kind classification, and exact GitHub-action
    boundaries.
- `.github/agents/research.agent.md`
  - permit isolated experiments, tests, patches, prototypes, working samples,
    and disposable commits under explicit assignment; retain evidence and
    non-integration boundaries.
- `.github/agents/development-orchestrator.agent.md`
  - classify incoming work, construct re-entry/handoff packets, preserve exact
    PR identity, and route PR feedback to Research by default.
- `.github/agents/development-lead.agent.md` and
  `.github/agents/development-worker.agent.md`
  - consume approved samples and specifications; distinguish an input sample
    from authorization to copy or integrate it.
- `.github/agents/development-qa.agent.md`
  - verify transition class, artifact status, revision identity, Research
    sample disclosure, and handoff authority boundaries.
- `docs/research/README.md`
  - define experimental methods, sample-code provenance, disposable revision,
    and integration caveats.
- `.github/agents/agent-faq.md`
  - answer recurring questions about PR feedback, Research code, rework, draft
    plans, Andon classification, handoffs, and pushes.
- the procedural handoff envelope now, with future compatibility with the
  committed strict-routing draft
  - align the review-reentry packet with common identity, revision, workspace,
    ownership, checkpoint, evidence, stage authority, and resume fields without
    introducing a competing generic contract.
- `docs/templates/development-handoff.md` only after the generic handoff
  structure is settled
  - add only PR review-reentry fields not owned by the generic envelope.
- `docs/templates/wasm-upstream-pr-lifecycle.md`
  - add the reusable upstream PR lifecycle packet.
- `docs/plans/wasm-upstream-integration-pr-tracker.md`
  - link lifecycle packets and review cycles without rewriting historical
    evidence.
- `.github/copilot-instructions.md`, only if the approved implementation finds
  direct-agent wording necessary; any edit requires the exact protected-file
  diff and explicit user approval before application.

No historical workflow-run, handoff, research report, plan, or prior approval
record shall be modified to conform to the new format.

## Parallel Implementation Map

This map applies only after this Plan and its separate Test Plan receive QA and
human approval. Every task has one active writer. The orchestrator is the plan
integration owner; the named implementation-owner or commit-owner field below
identifies the agent that may stage and commit that task's output.

### Test Plan stage gate

| ID | Exact deliverable and files | Inputs/readiness | Owner and isolation | Focused check | Output |
| --- | --- | --- | --- | --- | --- |
| TP.1 | Add `docs/plans/pr-review-workflow-reentry-improvement-test-plan.md` with mapped scenarios, fixtures, exact inputs, expected state/output/evidence, setup/cleanup, validation commands, regression scope, and negative cases for the dry runs below | This Plan must first receive Plan QA and explicit human approval | Test Plan owner; no production or policy edits in this stage | Independent Test Plan QA verifies discriminating coverage, fixture usefulness, exact commands, and expected outcomes; then explicit human approval | Approved Test Plan revision bound to this Plan revision |

TP.1 is the next stage after Plan approval. No Wave 0–4 implementation task may
start until TP.1 receives independent QA and explicit human approval.

For each non-code packet, the assigned Development QA reviewer verifies the
cleared substep and staged content before commit. For each code/test packet, the
assigned Development Reviewer reviews the exact packet before integration and
Development QA performs the aggregate stage review described by the shared
contract. The matrix below names the required task-level reviewer/QA owner; it
does not waive the later aggregate gate.

### Wave 0 — Preserve and identify state

| ID | Exact task and files | Inputs/readiness | Isolation and owner | Focused check | Output and commit owner |
| --- | --- | --- | --- | --- | --- |
| W0.1 | Inventory the complete worktree, exact staged/unstaged/untracked state, target-file diffs, and HEAD; explicitly identify unrelated files to preserve, including `.github/workflows/development-orchestration.md`, `docs/research/README.md`, this draft, and the PR 1 re-entry plan when still dirty | TP.1 approved | Main checkout read-only; Orchestrator | `git status --short`, scoped `git diff`, staged diff, and recorded SHA-256s | State-inventory section in the task ledger; Orchestrator; no commit |
| W0.2 | Define the exact common terminology in `.github/workflows/development-orchestration.md`: normal progression, normal rework/re-entry, deviation, handoff kinds, artifact states, Research experiments, and authority sources | Blocked by W0.1 and approved TP.1 | One isolated policy worktree; Development Lead owns integration, one Worker writes | Targeted assertions for each term and policy transition plus Markdown whitespace check | Updated shared contract; Lead reviews staged diff; Lead is commit owner |

W0.2 is serial because every later task depends on one stable vocabulary. It
shall reconcile, not overwrite, the current dirty contract changes.

### Wave 1 — Role and Research surfaces

| ID | Exact task and files | Inputs/readiness | Isolation and owner | Focused check | Output and commit owner |
| --- | --- | --- | --- | --- | --- |
| W1.1 | In `.github/agents/research.agent.md`, permit approved isolated builds, tests, patches, prototypes, disposable commits, and working samples; retain no-PR-integration and evidence boundaries | W0.2; ready in Wave 1 | Separate isolated worktree or exact-file packet; Worker R1 | Frontmatter validation and assertions for allowed experiment, isolated-state, sample provenance, and prohibited PR integration | Research role update; Development Lead integrates and commits |
| W1.2 | In `docs/research/README.md`, add experimental-method, exact revision, command, disposable-state, sample-code, failure, cleanup, and integration-caveat fields | W0.2; ready in Wave 1 | Exact-file packet; Worker R2, non-overlapping with W1.1 | Required-field assertions, links, and whitespace check | Research report-format update; Development Lead integrates and commits |
| W1.3 | In `.github/agents/development-orchestrator.agent.md`, add incoming-work classification, handoff kind, source of authority, PR-review Research re-entry, and exact stage resume behavior | W0.2; ready in Wave 1 | Exact-file packet; Worker R3 | Cross-contract assertions for normal progression, rework, deviation, and stage continuation | Orchestrator role update; Development Lead integrates and commits |
| W1.4 | In `.github/agents/development-qa.agent.md`, require QA verification of transition class, handoff kind, artifact state, target revision, sample disclosure, and GitHub-action authority | W0.2; ready in Wave 1 | Exact-file packet; Worker R4 | QA-role assertions against the shared contract and stage exit criteria | QA role update; Development Lead integrates and commits |

W1.1–W1.4 are independently writable after W0.2. One integration commit may
contain several reviewed packets only if the combined staged diff remains one
coherent role-contract block and has independent Development Reviewer coverage.

### Wave 2 — Worker, Lead, and handoff surfaces

| ID | Exact task and files | Inputs/readiness | Isolation and owner | Focused check | Output and commit owner |
| --- | --- | --- | --- | --- | --- |
| W2.1 | In `.github/agents/development-lead.agent.md` and `.github/agents/development-worker.agent.md`, distinguish approved sample input from integration authority and require exact continuation state, scope, remaining work, checks, and return evidence | W0.2 and W1.3; ready in Wave 2 | Two-file role packet; Worker R5 | Cross-role assertions for no stage advance, no sample self-approval, and preserved checkpoint authority | Lead/Worker role update; Development Lead is commit owner |
| W2.2 | Add `docs/templates/development-handoff.md`. Define the procedural handoff envelope and PR review-reentry extension there. If W0.1 finds a generic template introduced by another line, that later file becomes a dependency and W2.2 is revised at Plan before either file is edited. | W0.2, W1.3, and `docs/plans/strict-agent-write-routing.md` as compatibility input; blocked if another template file is discovered until Plan resolves it | Template task in isolated worktree; Worker R6 | Two fixtures in `tests/fixtures/handoffs/stage-continuation.json` and `tests/fixtures/handoffs/pr-review-reentry.json`; field-completeness/static checks | `docs/templates/development-handoff.md` plus the two fixtures; Development Lead integrates and commits |
| W2.3 | Update `.github/agents/agent-faq.md` with concise answers for PR feedback, normal rework, draft authority, Research samples, handoff kinds, Andon distinction, and exact push/PR approval | W0.2, W1.3, and W2.1 terminology | Exact-file packet; Worker R7 | Link resolution, contradiction search, and whitespace check | FAQ update; Development Lead integrates and commits |
| W2.4 | In `docs/templates/development-handoff.md`, record compatibility fields for the deferred strict-routing manifest: task/repo/worktree identity, role, handoff kind, stage authority, checkpoint, ownership, evidence, and prohibited actions; record unresolved router design questions without implementing a hook | W0.2, W2.1, W2.2, and `docs/plans/strict-agent-write-routing.md` | Same template as W2.2 after that packet is integrated; Worker R8 | Field-mapping/static assertion for every row in the strict-routing compatibility matrix; no hook, launcher, or runtime-gate file may change | Compatibility section in `docs/templates/development-handoff.md`; Development Lead integrates and commits |

W2.1, W2.2, and W2.3 can run in parallel after W0.2, subject to the stated
dependencies. W2.4 depends on the handoff shape selected in W2.2. The strict
write-routing design remains a compatibility input only.

### Strict-routing compatibility matrix

W2.4 shall compare the procedural handoff envelope with each field and
invariant in `strict-agent-write-routing.md`:

| Strict-routing concept | Procedural handoff requirement in this plan | Current plan behavior |
| --- | --- | --- |
| `task_id`, `repo_root`, `worktree` | Record exact task, canonical assigned worktree/top-level, and original checkout separately | Required now; no runtime path enforcement |
| `branch`, `required_paths` | Record assigned branch and verify representative paths during takeover and before mutating Git operations | Required procedurally; revalidate at each checkpoint boundary |
| `role` | Name orchestrator, lead, writer, QA, reviewer, design reviewer, or Research role and handoff kind | Required now; no tool-hook enforcement |
| `read_globs`, `write_globs`, `deny_globs` | Record allowed/prohibited files and state that Research/worker prototypes use isolated lanes | Required as packet ownership now; no runtime glob engine |
| `execute_allow` | Record approved build/test/read commands; defer command argument-level routing | Validation commands must be explicit; shell router is future work |
| `allow_git_commit` | Record commit owner and exact allowed checkpoint; default false for workers | Required now through task assignment and staged-diff review |
| stale manifest/branch/worktree failure | Treat contradictory takeover state as BLOCKED and request resolution; never fall back to cwd discovery | Procedural fail-closed behavior |
| generated artifacts | Distinguish active deliverables from isolated build/test output; preserve generated-file policy | No runtime generated-file classifier added |
| patch/batch/symlink/tool payload parsing | Remain a future router concern; procedural handoffs name exact files/worktrees and prohibit out-of-scope edits | Explicitly out of this plan's implementation |

The W2.4 check shall cover each row and record unresolved strict-routing items
as future-plan blockers or non-requirements. It shall not silently adopt the
strict plan's Lead-only integration, unsupported external-worktree invariant, or
Research/doc-writer restrictions.

### Wave 3 — Upstream PR lifecycle

| ID | Exact task and files | Inputs/readiness | Isolation and owner | Focused check | Output and commit owner |
| --- | --- | --- | --- | --- | --- |
| W3.1 | Add `docs/templates/wasm-upstream-pr-lifecycle.md` with semantic PR number, actual PR identity, predecessor/base, review cycles, CI/artifact/baseline evidence, handoff links, GitHub-action authority, and next stage | W0.2 and W2.2 | Isolated template packet; Worker R9 | Populate one fictional complete packet and one incomplete packet; incomplete packet must identify every blocking field | Upstream PR lifecycle template; Development Lead integrates and commits |
| W3.2 | Update `docs/plans/wasm-upstream-integration-pr-tracker.md` to link lifecycle packets and preserve the phase sequence, point totals, stop conditions, and historical evidence | W3.1 | Exact-file packet; Worker R10 | Link check, unchanged PR totals/ordering assertions, and scoped diff review | Linked tracker update; Development Lead integrates and commits |

W3.2 is serial after W3.1 because the tracker must link the settled template.

### Review and QA ownership

| Task(s) | Independent reviewer/QA ownership |
| --- | --- |
| TP.1 | Test Plan writer does not QA own work; Development QA verifies the plan and records PASS/FAIL/BLOCKED before human approval |
| W0.1 | Development QA verifies exact inventory identity; W0.1 creates no artifact requiring commit QA |
| W0.2 | Development Reviewer checks policy consistency; Development QA verifies the exact non-code packet before staging/commit and the committed hash afterward |
| W1.1–W1.4 | One fresh Development Reviewer per independently written role/report packet; Development QA verifies each non-code packet before its task commit |
| W2.1–W2.4 | One fresh Development Reviewer per role or template packet; Development QA verifies field completeness, cross-role consistency, and exact staged/committed non-code content |
| W3.1 | Development QA verifies both complete and incomplete lifecycle fixtures before commit |
| W3.2 | Development Reviewer checks tracker preservation; Development QA verifies the exact staged/committed tracker diff |
| W4.1 | Development Reviewer reviews test/static fixture implementation; aggregate Development QA covers the Implement Tests/changes evidence according to the selected stage |
| W4.2 | Development QA verifies the workflow-run entries, exact target revisions, scenario evidence, and that prior results are preserved |
| W4.3 | Development Reviewer reviews the complete integration diff; aggregate Development QA verifies the final commit range and human-cutover package |

### Wave 4 — Validation and cutover evidence

| ID | Exact task and files | Inputs/readiness | Isolation and owner | Focused check | Output and commit owner |
| --- | --- | --- | --- | --- | --- |
| W4.1 | Add `tests/policy/pr-review-workflow-policy.test.js` and exact fixture files under `tests/policy/fixtures/pr-review-workflow/` for terminology, role consistency, handoff kinds, action authorization, strict-routing compatibility, and historical preservation; run that test and existing whitespace/frontmatter/link checks | W0–W3 implementation and approved TP.1 | Isolated validation worktree; implementation owner I1 | `node --test tests/policy/pr-review-workflow-policy.test.js`, plus the Test Plan's exact frontmatter/link/whitespace commands | Policy test, fixtures, and validation evidence; Development Lead integrates and commits |
| W4.2 | Create `docs/workflow-runs/<workflow-task-id>.md` with the required dry-run evidence, exact candidate revision, scenario outcomes, failures, corrections, reviewer evidence, and residual risks | W4.1 complete against frozen candidate | Orchestrator-owned non-code record; implementation owner supplies structured evidence | Every required scenario has exact inputs, expected/actual outcome, target revision, and disposition | Final workflow-run record; Orchestrator appends after independent checks; commit owner Development Lead |
| W4.3 | Integrate reviewed task outputs, inspect complete staged scope, run aggregate validation, and commit only the approved semantic blocks | All affected task reviews and focused checks pass | Lead-owned integration worktree; Development Lead | Complete staged-diff review, exact commit-range inspection, and aggregate static/dry-run checks | Reviewed implementation commits and final revision range; Development Lead |

W4.1 implements the approved tests/checks. W4.2 records results after each
exact revision is frozen. W4.3 is the critical-path integration/reduce task.

The dependency graph has two main joins:

1. `TP.1 -> W0.1 -> W0.2 -> W1.3 -> W2.2 -> W2.4 -> W4.1`
2. `TP.1 -> W0.1 -> W0.2 -> W1.3 -> W2.2 -> W3.1 -> W3.2 -> W4.1`

Both joins then continue `W4.1 -> W4.2 -> W4.3`. A timing-based longest path is
not claimed until task estimates exist; the joins are the schedule-critical
paths. `W2.1` also gates `W2.4` and `W2.3`, while `W1.1`, `W1.2`, and `W1.4`
run in parallel after `W0.2`. Readiness is explicit in each row:

- `TP.1 approved`: no implementation task is ready before this gate.
- `ready in Wave N`: no additional prerequisite remains after the named
  dependencies.
- `blocked by <IDs>`: the task may not start.
- `join/integration`: begins only after all named predecessor packets are
  reviewed and available.

A task marked serial is justified by shared vocabulary, schema, same-file
ownership, or an integration join, not convenience.

The Development Lead is the implementation-stage integration and commit owner.
Workers return reviewed patches and exact validation evidence; they shall not
stage another task's files or merge into the integration stream unless the
orchestrator explicitly assigns bounded commit authority in the task handoff.
The orchestrator may propose additional safe decomposition, but same-file edits,
agent-role changes, and lifecycle terminology shall have one active writer per
artifact unless isolated worktrees and a conflict plan are explicitly assigned.

## Required dry runs

1. New upstream PR packet: starts from exact predecessor, passes all stages, and
   has separate push/PR approvals.
2. PR review requests changes: the next stage is Research; the previous repair
   plan remains draft; no implementation or thread mutation occurs.
3. Research prototype: a patch is built and tested in isolation, produces a
   working sample, and is not integrated into the PR branch.
4. Context-window takeover during Implement Changes: a new agent receives a
   stage-continuation handoff and resumes the exact approved packet without
   incorrectly restarting Research.
5. A generic implementation checkpoint preserves the approved stage and packet;
   it does not trigger Research re-entry or require a runtime manifest.
6. PR feedback is classified as normal rework, while an escaped approved gate
   defect remains an Andon.
7. A human requests an immediate small fix: a deviation record names exact
   skipped or shortened gates and prevents silent reuse for other work.
8. Baseline change requested: Research and Plan proceed, but no PNG refresh
   occurs until the separately approved baseline gate.
9. Push and thread resolution remain BLOCKED when exact remote, branch, commits,
   or revised head are absent.
10. A stale draft contradicts the approved Plan: the stale draft is marked
   historical/superseded rather than treated as implementation authority.
11. A current dirty policy file is preserved and reconciled during migration.
12. Orchestrator-directed cloud/local or agent-to-agent transfer preserves
    handoff kind, approved stage, authority, and exact checkpoint without
    changing policy scope.
13. A researcher creates and validates a sample in an isolated worktree without
    modifying the active PR worktree or requiring production commit capability.

## Acceptance criteria

- PR review feedback has an explicit default Research re-entry rule.
- PR feedback is explicitly distinguished from Andon and from a human-approved
  deviation.
- Research agents may run experiments and deliver working samples.
- Research samples are isolated, revision-bound, documented, and non-authorizing
  for PR integration.
- Every handoff identifies its kind and source of authority.
- A stage-continuation handoff resumes the same approved implementation stage;
  it does not automatically become Research re-entry.
- A PR review-reentry handoff starts Research while preserving historical PR
  state.
- A stage-continuation handoff does not require the separate strict-routing
  implementation to resume work.
- Relevant handoffs state exact inputs, allowed actions, prohibited actions,
  GitHub authority, and next gate without duplicating the generic envelope.
- The policy remains usable before runtime manifest enforcement exists.
- Draft plans cannot be confused with approval.
- Future upstream PRs use a linked lifecycle packet and preserve exact
  predecessor, PR, CI, artifact, baseline, and thread evidence.
- Pushes and PR actions remain separately approved.
- Agent roles and documentation use consistent terminology.
- Historical records remain unchanged.
- Static checks and dry runs pass against the exact candidate revision.
- Independent Review, aggregate QA, and explicit human approval pass before
  cutover.

## Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| Policy becomes too restrictive for exploratory Research | Explicitly permit isolated builds, tests, prototypes, patches, and samples; QA checks Research breadth rather than integration purity alone |
| Policy becomes too permissive and samples leak into the PR | Require isolated state, provenance, sample status, integration caveat, and Plan approval before PR-line edits |
| Several policy files drift into contradictory wording | Define canonical terms in W0.2, then run cross-file assertions |
| Templates create clerical overhead | Keep required fields concise and use dry-run evidence to remove unused fields |
| A generic checkpoint handoff is misclassified as PR re-entry | Require handoff kind and source of authority; dry-run same-stage continuation and review re-entry separately |
| The strict-routing draft conflicts with normal Research experimentation or isolated worktrees | Keep routing as deferred future work; record worktree-containment, Research write authority, generated-output, role, branch-revalidation, and Git-staging concerns as blocking design issues |
| This plan depends on the unapproved strict-routing design | Use procedural handoff controls now; reference future manifest identity without requiring router implementation |
| A historical handoff is rewritten to satisfy new policy | Record historical records as immutable; apply the lifecycle only to future events |
| Current unrelated dirty edits are lost | Reconcile exact working-tree diffs in W0.1 and stage only task-owned changes |
| PR numbering becomes ambiguous across phase and GitHub identity | Require both semantic workstream number and actual fork/upstream PR identity |
| Review cycles multiply without a single source of truth | Use one lifecycle packet plus append-only review-cycle entries linked from the tracker |
| Upstream disposition and local fork state diverge | Record repository, remote, head, base, PR state, and CI/artifact identity on each transition |

## Validation and exit

Implementation shall finish only when:

- all targeted files pass YAML/Markdown/link/whitespace checks;
- focused policy assertions cover every acceptance criterion;
- the required dry runs produce recorded results;
- no historical record changed;
- independent Development Reviewer coverage and aggregate Development QA pass;
- the exact implementation commit range is recorded;
- the human explicitly approves the new workflow and cutover;
- subsequent work continues to use the prior contract if the candidate is
  rejected or blocked.

## Cutover and rollback

Before human cutover, the Orchestrator shall freeze and record:

- the prior workflow contract and role-file commit/revision;
- the complete approved candidate commit range and final HEAD;
- the exact QA, reviewer, and dry-run evidence bound to that range;
- any staged or untracked work excluded from the candidate.

If cutover is rejected, if candidate validation regresses, or if the handoff
model cannot be used safely, the Orchestrator and Development Lead shall:

1. stop new assignments under the candidate;
2. preserve the candidate commit range and evidence;
3. restore selection of the previously approved contract and role artifacts
   using a reviewed forward commit or explicitly approved revert range—never a
   destructive rewrite of shared history;
4. verify the restored revision with the focused policy/link/whitespace checks;
5. obtain independent QA for the rollback diff and record the restored state.

No branch rewrite, force-push, or automatic merge-back is part of rollback. The
human approves the exact cutover and rollback decision separately from the
implementation-stage approvals.

<!-- Co-authored by GitHub Copilot (MAI Code 2; reasoning-effort setting unavailable). Scope: draft PR review re-entry and upstream lifecycle workflow plan. Energy (kWh) and CO2: unavailable. -->
