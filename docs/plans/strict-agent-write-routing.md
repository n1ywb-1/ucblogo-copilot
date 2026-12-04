# Plan: Strict Agent WRITE Routing

> **Status:** Draft plan; no implementation is authorized. This document
> records the proposed design and awaits explicit implementation approval.

## Problem And Approach

Implement a runtime `preToolUse` policy gate for delegated task sessions without
blocking ordinary interactive Copilot use. A session is routed only when
`COPILOT_TASK_MANIFEST` names an absolute task-manifest file. Missing
`COPILOT_TASK_MANIFEST` keeps legacy interactive behavior, but once a strict
session is bound, malformed, missing, stale, or branch-mismatched state is a
deny.

The gate will use one policy entrypoint so `deny > ask > allow` precedence is
deterministic. It will preserve the generated-Web-artifact prompt for ordinary
interactive sessions and enforce generated-artifact denial, role capability,
path ownership, canonical worktree containment, and limited shell execution for
manifest-bound sessions.

The Development Lead is the integration owner for a stage. The Orchestrator
coordinates and assigns but does not edit or integrate code. Workers return
scoped changes to the Lead unless a task manifest explicitly grants a bounded
commit capability.

## Decisions

- Strict routing is active only for task sessions bound by an absolute
  `COPILOT_TASK_MANIFEST`; there is no implicit `.copilot-task.json` or cwd
  discovery.
- Manifest files live under `/tmp/copilot/<task-id>/` unless a durable test
  fixture is intentionally committed.
- The Orchestrator is read/coordination-only. The Lead integrates worker output
  and may stage/commit when its manifest grants that capability.
- A router is a defense-in-depth control, not an OS security boundary. Cloud
  and local workers still receive isolated worktrees; unrestricted arbitrary
  shell is not treated as safely path-routable.
- Protected harness paths cannot be weakened by a strict worker/integrator
  session: `.github/**` and `scripts/copilot-shell-gate.sh` are hard-denied
  unless the router is inactive during an explicitly human-driven policy
  maintenance session.

## Implementation Todos

1. Define and validate the task-manifest and tool-input contract.
2. Add red tests for path, role, branch, symlink, generated-file, patch, and
   shell routing.
3. Implement the write router and single `preToolUse` policy entrypoint.
4. Align role/tool policy, the orchestration contract, scoped instructions, and
   the agent handoff document.
5. Run focused tests, hook fixtures, and a disposable-worktree dry run.
6. Review the complete diff, commit only the approved semantic block, and report
   residual limits.

## Parallel Implementation Map

### Task 1: Manifest And Hook-Contract Definition

- Output contract:
  - `task_id`, `repo_root`, `branch`, `role`, `worktree`,
    `read_globs`, `write_globs`, `deny_globs`, `required_paths`,
    `execute_allow`, `allow_git_commit`;
  - supported roles:
    `orchestrator`, `lead-integrator`, `code-writer`, `doc-writer`,
    `qa`, `reviewer`, `design-reviewer`, `research`;
  - JSON schema or equivalent executable validator without adding package
    dependencies.
- Invariants:
  - `COPILOT_TASK_MANIFEST` is absolute;
  - manifest `repo_root` is the canonical Git top-level;
  - `worktree` is canonical and equals or is contained by `repo_root`;
  - `branch` equals the active branch;
  - each `required_paths` entry exists;
  - every write glob is nonempty and uses the supported glob subset;
  - deny patterns are evaluated before write patterns;
  - `allow_git_commit` is false by default.
- Check: unit fixtures for valid, malformed, stale, wrong-worktree,
  wrong-branch, and missing-required-path manifests.
- Dependency: none.

### Task 2: Router Test Suite

Create focused Node tests beside the existing hook tests before production
logic.

Cases:

- ordinary interactive call with no manifest remains allowed and generated
  guard still returns `ask`;
- allowed create/edit/move/delete inside `write_globs`;
- out-of-lane write denied;
- `deny_globs` wins over a broader allow;
- `..`, absolute-path escape, and symlink-parent escape denied;
- new file under a valid real parent allowed;
- missing/malformed manifest in a bound strict session denied;
- wrong branch and missing `required_paths` denied at first routed operation;
- generated Web outputs denied in strict sessions;
- patch tool payloads parsed from file headers; ambiguous/unparseable patch
  payload denied;
- parallel tool batches evaluate every contained write;
- orchestrator, QA, reviewer, design-reviewer, and doc-writer mutation denied
  as required by role;
- code-writer and lead-integrator writes allowed only in scoped paths;
- only the lead-integrator with `allow_git_commit: true` can stage or commit;
- shell redirection, `tee`, in-place edit flags, `python -c`, `node -e`, and
  mutation commands are denied unless an explicit approved execution entry
  exists;
- hook error/timeout result is fail-closed in strict mode.

Validation command:

```sh
node --test .github/hooks/write-router.test.js \
  .github/hooks/guard-generated-files.test.js
```

Dependency: Task 1.

### Task 3: Write Router Implementation

Likely files:

- `.github/hooks/write-router.js`
- `.github/hooks/write-router.json`
- `.github/hooks/policy-gate.js` or equivalent shared dispatcher

Implementation requirements:

- one `preToolUse` registration reads stdin once;
- classify read-only, edit/create/delete/move, patch, execute, Git, and batch
  requests;
- canonicalize all target paths using `realpath` of the nearest existing
  parent;
- match repository-relative paths with a documented, tested glob subset;
- reject edit requests with no extractable path;
- evaluate strict `deny_globs` before `write_globs`;
- keep generated-file protection outside strict mode by calling the existing
  guard policy;
- combine outcomes with `deny > ask > allow`;
- allow no network calls in the hook;
- keep hook work bounded and local;
- return `permissionDecision: "deny"` with the task ID, role, relative path,
  and allowed globs.

For shell:

- ordinary unrestricted command text is not considered path-safe proof;
- the manifest's `execute_allow` is an argv-level allowlist for wrapped,
  read-only/build/test helpers;
- deny output redirection, `tee`, in-place editors, ad-hoc
  `python`/`node` code, package-manager writes, and arbitrary Git mutation;
- require `./scripts/run-safe.sh` or `./scripts/copilot-shell-gate.sh` for
  approved shell entrypoints where applicable;
- do not claim lexical shell inspection is complete isolation.

Dependency: Task 2.

### Task 4: Hook Registration And Role Integration

Hook/configuration:

- replace duplicate `preToolUse` enforcement with one registered policy gate;
- retain `guard-generated-files.js` as a callable policy module and its
  standalone tests;
- ensure registration has a bounded timeout and no network access;
- preserve `format-whitespace` post/stop hooks unchanged.

Role/contract alignment:

- `.github/agents/development-orchestrator.agent.md`: remove `edit`;
  integration authority moves to the assigned Lead.
- `.github/agents/development-lead.agent.md`: state that the Lead owns stage
  integration and the one commit stream for its assigned worktree; require a
  `lead-integrator` manifest for edits.
- `.github/agents/development-worker.agent.md`: no commit or cross-lane
  integration unless the manifest explicitly grants a bounded exception.
- `.github/workflows/development-orchestration.md`: update direct-assignment,
  Git, and handoff sections to make the Lead's integration ownership and task
  manifest mandatory; describe router behavior as a defense-in-depth control.
- Agent QA/reviewer tool lists remain observational; their manifest controls
  any approved test/build execution.

Instruction/path alignment:

- update acceptance-test and GC instruction `applyTo` values to include
  `ucblogo-code/...` host-root forms while retaining source-root forms.
- update [the agent handoff](../ucblogo-copilot-agent-handoff.md) with the final
  manifest contract, activation method, roles, and verified limitations.

Dependencies: Task 3.

### Task 5: Disposable-Worktree Dry Run

Use one disposable worktree from the intended source branch and one temporary
manifest. Exercise:

- a normal interactive session with no manifest;
- a code-writer write inside and outside its lane;
- a generated-output attempt;
- a branch mismatch;
- a shell redirection;
- an unauthorized commit;
- a Lead integration commit authorized by its manifest;
- a symlink escape;
- a missing/malformed manifest.

The dry run must inspect the hook's JSON decision, not only a unit-test
helper. It must verify the active worktree and branch and must leave no running
processes.

Dependencies: Task 4.

### Task 6: Review And Commit

- Run the focused Node tests and whitespace checks.
- Inspect the exact diff in each directly changed file.
- Obtain independent review for routing correctness, especially path
  canonicalization, batch handling, patch parsing, command mutation, and
  precedence.
- Commit the host-only harness change as one semantic block after validation
  and review.
- Do not push.

Dependencies: Task 5.

## Acceptance Criteria

- Ordinary interactive sessions without `COPILOT_TASK_MANIFEST` preserve
  existing behavior.
- A bound session with absent, malformed, stale, wrong-branch, or
  wrong-worktree state is denied.
- No strict-session edit outside the manifest's canonical `repo_root` and
  `write_globs` succeeds.
- Deny patterns override allow patterns.
- Symlink and `..` escapes are denied.
- Generated Web artifacts remain protected by an interactive `ask` and become
  a strict-session `deny`.
- The Orchestrator cannot edit or integrate source through a task manifest.
- The Lead can integrate scoped worker output and own the commit stream only
  when explicitly manifested.
- QA/reviewer roles remain observational except for explicitly allowed
  read/test commands.
- Hook execution has no network dependency and returns a clear, task-specific
  denial.
- Tests cover local and cloud-compatible behavior at the shared JSON/hook
  boundary; cloud execution itself is not required for initial rollout.

## Risks And Limits

- Lexical inspection cannot prove that an arbitrary shell command performs no
  writes. Strict roles therefore use an execution allowlist and isolated
  worktrees, not unrestricted shell plus path matching.
- A preToolUse hook does not sandbox a compromised process or block writes by
  unhooked tools. The plan treats it as defense in depth.
- Whether a cloud/local session launcher can inject `COPILOT_TASK_MANIFEST`
  must be proven in the dry run. If that is unsupported, task rollout remains
  blocked rather than falling back to cwd discovery.
- Branch-sensitive new-file paths cannot be inferred from existence alone;
  manifests must name representative `required_paths` for the branch layout.
- The hook input schema may vary by tool. Tests must preserve fixtures for all
  supported Copilot edit/batch/patch/execute payload shapes and deny unknown
  mutating shapes.

<!-- Co-authored by GitHub Copilot. Scope: strict agent WRITE-routing implementation plan. Active model and reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs. Partial save/verification elapsed time: 1 minute 12 seconds, measured from 2026-12-04 15:59:50 UTC to 16:01:02 UTC. -->
