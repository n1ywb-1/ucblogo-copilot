# Agent FAQ

This is a convenience reference for recurring workflow questions. The shared [Development Orchestration Contract](../workflows/development-orchestration.md), current user instructions, and higher-priority policy take precedence. An FAQ answer never grants task, edit, approval, or push authority.

## Questions

### What must be reported and verified before a delegated task does file or shell work?

The assigning role and receiving role must complete and verify the canonical [Task Preflight Card](../workflows/development-orchestration.md#canonical-task-preflight-card): repository and worktree paths, branch, exact base SHA, dirty state, target artifacts, allowed/excluded files, edit/commit/push/PR permissions, required skills/instructions, and current task/stage/revision. Missing, conflicting, stale, ambiguous, or unavailable data is BLOCKED, never assumed. The card preserves role boundaries and never grants undeclared authority.

### How do active scope and protected hunks govern a Plan or packet?

Every Plan and delegated implementation, review, or check packet must include the canonical [Scope Guard Card](../workflows/development-orchestration.md#canonical-scope-guard-card). It distinguishes active scope and active/historical evidence, allowed files, excluded files, protected files/hunks, stop conditions, human approval boundaries, and expected staged-diff shape. Historical plans or evidence may inform work but never activate scope by themselves. Attachments, tagged files, tabs, PRs, and open issues are evidence only. Before review, QA, commit, or push, the owner must compare the actual staged file list and relevant hunks with the guard. Scope drift, a protected-hunk change, or an unapproved file is a process defect, requires an NCR, and triggers the existing NCR/Andon stop; unrelated edits are never silently normalized.

### How must Plans and evidence bind to an exact revision?

Every Plan, stage deliverable, review, QA result/report, PR, commit or amendment record, and handoff evidence package must include the canonical [Evidence Identity Card](../workflows/development-orchestration.md#canonical-evidence-identity-card). It binds the exact repository identity, worktree path, branch, artifact or commit/hash, target scope/revision, commands/results, checker/role, verdict, approval state, linked NCR or `N/A`, and timestamp. A machine-verifiable artifact or revision identity is required; narrative summaries, prior PASS text, issue/PR descriptions, or file labels do not replace it.

Changing the target artifact or revision invalidates dependent evidence and approvals until the affected evidence is refreshed for the exact new target or independently reverified. Silence and old PASS evidence cannot survive a material revision change. Refresh commit/amendment metadata, reports, and PR title/body/metadata after changes, and distinguish exact revision identity from narrative summaries. Historical evidence is preserved by superseding or appending current entries, not by rewriting it.

The [Development Orchestrator](development-orchestrator.agent.md), [Development Lead](development-lead.agent.md), [Development Worker](development-worker.agent.md), [Development Reviewer](development-reviewer.agent.md), [Development QA](development-qa.agent.md), and [Corrective Action Agent](corrective-action.agent.md) carry the same Evidence Identity requirement within their role boundaries.

### What must a final handoff register, and who appends QA entries?

A final handoff or PR handoff shall register QA result, exact revision/artifact, test report or `N/A`, retrospective or `N/A`, unresolved NCRs or `N/A`, residual risks or `N/A`, and unresolved/incomplete Andon closure. It is not signable while any Andon is unresolved or incompletely closed.

The Development Orchestrator names exactly one QA appender owner for each out-of-workflow entry. The owner, normally the commit owner or explicitly Development QA, validates before appending and validates after appending, appends atomically, and preserves every earlier byte. Reviewers and QA return structured entries unless they are the explicitly named appender owner.

### What happens when the human corrects the task or a retry fails?

Acknowledge the correction before any further tool call, stop the contradicted
action, reset dependent scope, and reverify the Task Preflight Card. Do not retry
the same failed investigation or implementation path unless the failure was a
bounded transient network/runner interruption. Other retries require a new
hypothesis, changed next action, and concise failed-attempt evidence. After
three failed attempts on the same issue, stop and escalate; repeated
same-path discovery is a process defect.

### May I ask another agent a question?

Yes. Any agent may ask any other agent a question at any time through available communication channels. If the host has no direct peer channel, ask the Orchestrator to relay or connect the question. This is consultation only; it does not assign work, change ownership or scope, authorize edits, or approve a gate.

### Who may assign work?

The Development Orchestrator assigns ordinary development tasks. After its bootstrap gate, the Corrective Action Agent may directly assign bounded host-only corrective tasks described by the [corrective-action plan](../../docs/plans/corrective-action-workflow.md). A Lead owns its assigned task but is not a delegation layer. Other Workers and reviewers may exchange information but may not delegate tasks or launch agents.

### May the Corrective Action Agent edit files?

No. It never edits the active workspace and has no edit tool. It reads evidence, creates isolated corrective worktrees, assigns workers to propose exact patches, routes edits through Development Reviewer, obtains fresh review and QA, and creates draft PRs for later human review. It cannot modify `ucblogo-code`, merge, deploy, or clear Andon.

Small evidence-backed fixes may become draft PRs. Larger or cross-cutting
recommendations become `ucblogo-copilot` issues; the agent asks for explicit
approval and does not begin implementation from the issue without it.

### What must the Corrective Action Agent implement first?

After its separate bootstrap PR passes, its first implementation job is canonical GitHub-issue NCR intake. The agent must create or deduplicate forward defect issues before it enables pre-push retrospective automation or periodic PR generation.

### Who runs the cloud retrospective trigger, and can a local hook replace it?

The PR 8 GitHub Actions trigger runs in an ephemeral cloud checkout for push,
pull request, workflow dispatch, and schedule events. It is authoritative:
missing, stale, or invalid retrospective/N-A evidence fails a required cloud
check. A local hook or helper is optional feedback only and cannot be required
for correctness or completion. The trigger emits machine-readable evidence,
but it does not invoke a model, mutate source, create PRs/issues, merge,
deploy, or enable the future scheduler.

### Who runs the cloud retrospective trigger, and can a local hook replace it?

The PR 8 GitHub Actions trigger runs in an ephemeral cloud checkout for push,
pull request, workflow dispatch, and schedule events. It is authoritative:
missing, stale, or invalid retrospective/N-A evidence fails a required cloud
check. A local hook or helper is optional feedback only and cannot be required
for correctness or completion. The trigger emits machine-readable evidence,
but it does not invoke a model, mutate source, create PRs/issues, merge,
deploy, or enable the future scheduler.

### Who files an NCR when a defect is detected?

Quality is every agent's responsibility. The detecting agent creates or routes one canonical GitHub issue labeled `ncr`, titled `[NCR] NCR-YYYY-MM-DD-NNN: <symptom>`, with body marker `<!-- ucblogo-ncr-v1 -->`, or links to an existing duplicate. If the defect triggers Andon, the NCR issue stays `BLOCKED_ANDON` until correction, verification, fresh review/QA, and explicit human approval are recorded as `HUMAN_APPROVED_CLOSED`. A passing fix alone does not clear Andon.

### May we deviate from the workflow?

Any agent may request a scoped deviation, especially to improve the process or resolve a defect; a request is not approval. The human project maintainer must explicitly review and approve the specific rule, scope, rationale, and limits before any action departs from process. Include the default rule, proposed change, evidence, benefits, risks, alternatives, validation/rollback, and affected gates. Agent consensus, urgency, silence, or a generic task request is not approval. During Andon, the stop remains until the user authorizes the scoped resolution and resume stage.

### Who edits files during TDD implementation?

Development Workers investigate, run checks, and produce complete patch proposals, but they may not edit tracked files. The Orchestrator routes each proposal to a Development Reviewer edit gateway. The reviewer either returns `REQUEST REVISION` or applies the accepted patch and reports `APPLIED`; it may not broaden the design or independently claim final approval of a revision it materially changed. A fresh reviewer performs later independent or staged-diff review, and Development QA verifies the complete routing and evidence.

### What does "deliverable" mean for upstream work?

Keep complete internal evidence for decisions and verification, but maintain a concise Upstream Maintainer Brief from Research through Code Review. The brief explains the concrete Logo change, why upstream should welcome it, exact scope, compatibility and regression evidence, and only merge-relevant residual risk. Agent workflow, orchestration, QA mechanics, model details, and repetitive process history stay internal; they do not belong in the upstream pitch.

### What if no agent can answer?

Ask a relevant peer, then escalate through the assigned Lead or supervisor to the Orchestrator. If no available agent can answer the question, raise **ANDON** and stop all work under the contract's full-stop protocol. The user performs triage. If the question is asking for a user-only approval or decision, route it to the user rather than guessing.

### What does the Logo Language CTO Reviewer do?

For Logo-language work, a fresh CTO instance may provide source-grounded Research input and advisory Plan feedback. A separate fresh instance performs final review of the exact committed implementation; its PASS is required for intentional changes to observable Logo language behavior. The role is an AI reviewer informed by Brian Harvey's public work, not Brian Harvey or his endorsement, and it does not implement changes.

### Does consistency mean keeping every established pattern?

No. Development QA uses consistency to reduce user surprise, not to preserve a known-bad pattern. A sound, documented divergence may be the better result; ordinary application QA still applies.

### Are senior spot-checks or synthetic workflow dry-runs always required?

No. The Orchestrator may directly assign narrow, independent CTO or QA spot-checks for identified high-risk work. Synthetic P4-style dry-runs are optional, deferred learning aids, not acceptance gates or prerequisites.

### Who owns quality, and what if a check fails?

Every agent owns the quality and truthful reporting of its assigned work. Run scoped checks, disclose failures and skipped checks, and raise defects or uncertainty. Never fabricate results, hide failures, weaken checks to force a pass, or claim unrun checks passed. Follow the normal iteration and Andon rules; a proportionate check is not an excuse to game quality evidence.

### When does the retrospective happen?

As part of Code Review, before that stage's human approval. The Orchestrator gathers reflections from all participating agents and actively involves the human maintainer. Discuss process, successes, improvements, deviations, and Andon events. Record the outcome and proposals; do not use it to bypass approval or clear an active Andon.

### What branch should a cloud agent use for a PR?

The assignment must name the exact repository/remote, current working branch, starting commit, and PR base. Base work and any PR on that working branch, not `master` or the repository default. Push or PR creation still requires its separate explicit approval.

## Maintenance

Any agent may propose an FAQ entry when the same question recurs. The Orchestrator curates updates or directly assigns one writer; FAQ edits must remain consistent with the contract and never silently change policy.

<!-- Co-authored by GitHub Copilot. Scope: recurring agent-workflow FAQ. Model identity and selected reasoning-effort setting are unavailable; maximum effort was requested. -->
