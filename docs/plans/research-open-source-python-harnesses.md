This is a **research dispatch plan** for an **8-lane parallel worker pool**. It
directs researchers to inspect open-source repositories and return concrete,
typed-Python extraction specifications for the existing ucblogo-copilot
orchestrator.

An Upstream Maintainer Brief is not required for this research packet: the
ucblogo-copilot maintainer owns the plan and its approval directly.

The research run has **8 bounded jobs** (1 per lane), strict read-only scope,
a 20-minute per-lane limit, and a mandatory JSON output schema so researchers
produce comparable evidence rather than narrative reports.

## Preflight

```text
Task Preflight Card
- Repository identity: n1ywb-1/ucblogo-copilot
- Repository path: /home/jeff/ucblogo-copilot
- Worktree path: /home/jeff/ucblogo-copilot
- Branch: main
- Exact base SHA: 233edc8c75885b399b1366e2b49dbca97d6213e8
- Dirty state: plan and unrelated work are present; plan is untracked
- Target artifacts: docs/plans/research-open-source-python-harnesses.md
- Allowed files: docs/plans/research-open-source-python-harnesses.md
- Excluded/protected files: source, tests, workflows, generated artifacts, and unrelated worktrees
- Edit permission: plan document only
- Commit permission: none
- Push permission: none
- PR permission: none
- Required skills/instructions: safe-bash-ucblogo; Markdown prose formatting
- Current task/stage/revision: Research dispatch-plan revision
- Verification evidence: repository identity and revision verified at 2026-12-11 22:43 UTC
```

```text
Scope Guard Card
- Active scope: revise and review this research dispatch plan
- Active/historical evidence: this plan and current repository policy
- Allowed files: docs/plans/research-open-source-python-harnesses.md
- Excluded files: all source, test, workflow, generated, submodule, and unrelated files
- Protected files/hunks: repository policy and unrelated work
- Stop conditions: missing target revision, unapproved scope expansion, or conflicting evidence
- Human approval boundaries: plan approval by the ucblogo-copilot maintainer; research dispatch requires separate approval
- Expected staged-diff shape: Markdown-only plan revision
```

```text
Evidence Identity Card
- Repository identity (exact owner/name): n1ywb-1/ucblogo-copilot
- Worktree path (exact): /home/jeff/ucblogo-copilot
- Branch (exact): main
- Exact artifact or commit/hash: docs/plans/research-open-source-python-harnesses.md
- Target scope (exact files/hunks/stage): research dispatch plan
- Target revision (exact SHA or hash): 233edc8c75885b399b1366e2b49dbca97d6213e8
- Commands/results: git revision/status and repository license checks completed
- Checker/role: Copilot SDK / plan QA
- Verdict: pending after revision
- Approval state: not approved
- Linked NCR or N/A: N/A
- Timestamp (UTC or named timezone): 2026-12-11 22:43 UTC
```

---

### 1. Target Corpus Across the 8 Lanes

| Lane | Target Repo | Revision | License | Core Question for Your Harness |
| --- | --- | --- | --- | --- |
| **L0** | `pydantic/pydantic-ai-harness` (`src/pydantic_ai_harness`) | `4399efacd4755ff6feccc727d3180a97428e76cf` | MIT | Extract file/shell guardrails, `max_agent_calls` budgets, and advisor/escalation hooks. |
| **L1** | `phuryn/mini-harness` | `26f7b0d28a5aa755107889e7e29eba586eda9c88` | MIT | Extract append-only history/cache rules, `/goal` verify + fresh-context reviewer split, and cheap permission judge. |
| **L2** | `frangelbarrera/agentic-harness` (`arnes`) | `6010c52494c56cd6eaca49c9947c90451259ed41` | Apache-2.0 | Extract YAML playbook DAG/review blocks, hierarchical budget circuit breakers, and markdown/JSON audit trails. |
| **L3** | `beacoder/python-agent-harness` | `6358e728f780c6d521f0404b088f95a29cd6c50a` | MIT | Extract explicit FSM states (`WAIT / TOOL / TRET / SUPERVISE / DONE / ERRS`), completion supervision, and 70% compaction. |
| **L4** | `gugarosa/cpmux` | `2fa53382e48d804a93c4f51c82e53fb2f9e45b52` | MIT | Extract headless Copilot CLI (`-p`, `--session-id`, `--output-format json`) monitoring, worktree lifecycle, and orphan/crash reconciliation. |
| **L5** | `AndyMik90/Aperant` (`develop`) | `20250db069a849ab001ac6ab9e3e9779886ab9e2` | AGPL-3.0 | Extract command allowlisting, workspace/path containment hooks, and QA validation loops for direct AGPL-3.0 reuse or upstreaming. |
| **L6** | `OrchestratorInc/agent-orchestrator` (`docs/architecture.md`) | `41c820b0668eb9acb72c2822e6a1dbb652bc50fb` | Apache-2.0 | Extract durable-facts vs. derived-status model, crash/reaper separation from action, and retry-to-escalation routing. |
| **L7** | Synthesis & Cross-Check (no new repo) | Research revision | Your AGPL-3.0 | Merge L0–L6 findings into a prioritized typed-Python (`mypy --strict`) extraction plan mapped to existing orchestrator modules. |

---

### 2. Researcher Execution Rules (Enforced by Your Supervisor)

* **Read-only code/doc inspection:** Researchers write **only** to `artifacts/research/lane-<N>.json` (and `artifacts/research/synthesis-plan.json` for L7). Zero edits to `src/`, `host/`, or `tests/`.
* **Hard 20-minute TTL:** Each researcher gets a shallow clone or cached checkout in its assigned worktree and must emit `lane-<N>.json` before timeout; if it hits soft-stop at 15m, it writes partial findings for the items already inspected.
* **No full-repo dumps:** Researchers must cite exact file paths, symbol names, and line ranges—no vague summaries or invented APIs.
* **License check required:** Every candidate snippet/module must record repo `license` and confirm compatibility with your **AGPL-3.0** harness and **typed Python (`mypy --strict`)** target.

### 2.1 Local Submodule Setup

Before lane dispatch, the orchestrator SHALL add all seven source repositories
as read-only submodules under `research/repos/`. The submodules remain in the
ucblogo-copilot workspace until the research stage is complete, so all evidence
and source context is available locally in VS Code.

| Lane | Submodule Path | Branch | Pinned Revision |
| --- | --- | --- | --- |
| **L0** | `research/repos/l0-pydantic-ai-harness` | `main` | `4399efacd4755ff6feccc727d3180a97428e76cf` |
| **L1** | `research/repos/l1-mini-harness` | `main` | `26f7b0d28a5aa755107889e7e29eba586eda9c88` |
| **L2** | `research/repos/l2-agentic-harness` | `main` | `6010c52494c56cd6eaca49c9947c90451259ed41` |
| **L3** | `research/repos/l3-python-agent-harness` | `main` | `6358e728f780c6d521f0404b088f95a29cd6c50a` |
| **L4** | `research/repos/l4-cpmux` | `main` | `2fa53382e48d804a93c4f51c82e53fb2f9e45b52` |
| **L5** | `research/repos/l5-aperant` | `develop` | `20250db069a849ab001ac6ab9e3e9779886ab9e2` |
| **L6** | `research/repos/l6-agent-orchestrator` | `main` | `41c820b0668eb9acb72c2822e6a1dbb652bc50fb` |

Submodule setup is a separate orchestrator operation from lane execution.
Workers SHALL NOT edit submodule contents, update submodule revisions, or commit
inside submodules. After the synthesis gate passes, the maintainer MAY retain
the submodules for follow-up work or remove them explicitly.

---

### 3. Mandatory Output Schema (`artifacts/research/lane-<N>.json`)

Have each researcher output strict JSON matching this structure so L7 (and your planning/TDD lanes) can consume it deterministically:

```json
{
  "lane_id": 0,
  "repo": "pydantic/pydantic-ai-harness",
  "branch": "main",
  "source_commit": "4399efacd4755ff6feccc727d3180a97428e76cf",
  "license": "MIT",
  "language": "Python",
  "findings": [
    {
      "feature": "path_and_shell_guardrails",
      "source_files": ["src/pydantic_ai_harness/..."],
      "line_ranges": ["123-145"],
      "reuse_mode": "port_typed_python | adapt_pattern | skip",
      "agpl_compatible": true,
      "fits_existing_orchestrator": "high | medium | low",
      "target_module_in_ours": "orchestrator/gates.py",
      "notes": "Exact behavior, edge cases, and dependencies to drop."
    }
  ],
  "upstream_candidates": [
    "Any generic gate or hook we build that fits this repo's scope and license."
  ],
  "open_questions": []
}

```

The lane JSON SHALL contain no additional top-level fields, and every finding
SHALL include exact `source_files`, exact `line_ranges`, `reuse_mode`,
`agpl_compatible`, `fits_existing_orchestrator`, `target_module_in_ours`, and
`notes`.

### 3.1 L7 Synthesis Output (`artifacts/research/synthesis-plan.json`)

L7 SHALL output strict JSON with this shape:

```json
{
  "batch_id": "research-harness-synthesis-v1",
  "lane_outputs": ["lane-0.json", "lane-1.json", "lane-2.json", "lane-3.json", "lane-4.json", "lane-5.json", "lane-6.json"],
  "top_extractions": [
    {
      "rank": 1,
      "feature": "completion_gate",
      "source_lanes": ["L1", "L3"],
      "reuse_mode": "adapt_pattern",
      "target_module_in_ours": "orchestrator/gates.py",
      "cost_reduction": "high",
      "reliability_impact": "high",
      "license_constraint": "MIT",
      "notes": "Concrete behavior and typed-Python porting constraints."
    }
  ],
  "upstream_contribution_targets": [],
  "open_questions": []
}
```

---

### 4. Job Dispatch Payload for Your Supervisor

You can feed this directly into your supervisor's research queue as 8 parallel tasks (`L0`–`L7`, with `L7` depending on `L0`–`L6`):

```json
{
  "batch_id": "research-harness-synthesis-v1",
  "stage": "research",
  "orchestrator": "ucblogo-copilot maintainer",
  "model": "MAI Code 2 Flash",
  "reasoning_effort": "max",
  "max_parallel_lanes": 8,
  "worker_timeout_s": 1200,
  "soft_stop_s": 900,
  "role": "research-worker",
  "task_owner": "Development Orchestrator",
  "acceptance_criteria": [
    "each lane writes only its allowlisted JSON artifact",
    "every repository claim has exact file, symbol, and line evidence",
    "license and Python-portability findings are explicit",
    "L7 waits for and validates all L0-L6 lane outputs"
  ],
  "validation": [
    "jq -e '.' artifacts/research/lane-N.json",
    "jq -e '.' artifacts/research/synthesis-plan.json"
  ],
  "prohibited_actions": ["edit tracked repository files", "commit", "push", "open_pull_request"],
  "jobs": [
    {
      "job_id": "L0",
      "target": "https://github.com/pydantic/pydantic-ai-harness",
      "submodule_path": "research/repos/l0-pydantic-ai-harness",
      "branch": "main",
      "revision": "4399efacd4755ff6feccc727d3180a97428e76cf",
      "write_allowlist": ["artifacts/research/lane-0.json"],
      "prompt": "Inspect pydantic-ai-harness (and note its move into pydantic-ai) for typed Python capabilities worth porting to an AGPL-3.0 orchestrator: filesystem/shell guardrails, max_agent_calls budgets, advisor escalation, and tool-output/context controls. Emit artifacts/research/lane-0.json."
    },
    {
      "job_id": "L1",
      "target": "https://github.com/phuryn/mini-harness",
      "submodule_path": "research/repos/l1-mini-harness",
      "branch": "main",
      "revision": "26f7b0d28a5aa755107889e7e29eba586eda9c88",
      "write_allowlist": ["artifacts/research/lane-1.json"],
      "prompt": "Inspect phuryn/mini-harness (~1,400-line Python core) for append-only history/prefix-cache preservation, verify-plus-fresh-reviewer completion gates, and fast permission judges. Map reusable pieces to typed Python. Emit artifacts/research/lane-1.json."
    },
    {
      "job_id": "L2",
      "target": "https://github.com/frangelbarrera/agentic-harness",
      "submodule_path": "research/repos/l2-agentic-harness",
      "branch": "main",
      "revision": "6010c52494c56cd6eaca49c9947c90451259ed41",
      "write_allowlist": ["artifacts/research/lane-2.json"],
      "prompt": "Inspect frangelbarrera/agentic-harness (arnes) for YAML playbook DAG/review configs, hierarchical budget circuit breakers, and diffable audit logs. Note its Pydantic v2 / mypy --strict style and AGPL-3.0 compatibility. Emit artifacts/research/lane-2.json."
    },
    {
      "job_id": "L3",
      "target": "https://github.com/beacoder/python-agent-harness",
      "submodule_path": "research/repos/l3-python-agent-harness",
      "branch": "main",
      "revision": "6358e728f780c6d521f0404b088f95a29cd6c50a",
      "write_allowlist": ["artifacts/research/lane-3.json"],
      "prompt": "Inspect beacoder/python-agent-harness for its explicit FSM states, completion supervision against premature stops, tool error sanitization, and 70% context compaction. Emit artifacts/research/lane-3.json."
    },
    {
      "job_id": "L4",
      "target": "https://github.com/gugarosa/cpmux",
      "submodule_path": "research/repos/l4-cpmux",
      "branch": "main",
      "revision": "2fa53382e48d804a93c4f51c82e53fb2f9e45b52",
      "write_allowlist": ["artifacts/research/lane-4.json"],
      "prompt": "Inspect gugarosa/cpmux for headless Copilot CLI session management, JSONL event stream monitoring, per-task git worktrees, foreground-only process checks, and orphan/crash reconciliation. Emit artifacts/research/lane-4.json."
    },
    {
      "job_id": "L5",
      "target": "https://github.com/AndyMik90/Aperant",
      "submodule_path": "research/repos/l5-aperant",
      "branch": "develop",
      "revision": "20250db069a849ab001ac6ab9e3e9779886ab9e2",
      "write_allowlist": ["artifacts/research/lane-5.json"],
      "prompt": "Inspect AndyMik90/Aperant (AGPL-3.0) for command allowlists, workspace path containment, QA validation loops, and any modules directly portable under AGPL-3.0 or suitable for upstream contributions. Emit artifacts/research/lane-5.json."
    },
    {
      "job_id": "L6",
      "target": "https://github.com/OrchestratorInc/agent-orchestrator",
      "submodule_path": "research/repos/l6-agent-orchestrator",
      "branch": "main",
      "revision": "41c820b0668eb9acb72c2822e6a1dbb652bc50fb",
      "write_allowlist": ["artifacts/research/lane-6.json"],
      "prompt": "Inspect OrchestratorInc/agent-orchestrator architecture/lifecycle docs and code for durable facts vs. derived status, observer/reaper vs. action separation, and CI/failure retry-to-escalation routing. Emit artifacts/research/lane-6.json."
    },
    {
      "job_id": "L7",
      "depends_on": ["L0", "L1", "L2", "L3", "L4", "L5", "L6"],
      "write_allowlist": ["artifacts/research/synthesis-plan.json"],
      "prompt": "Read artifacts/research/lane-0.json through lane-6.json. Deduplicate overlapping ideas, drop anything requiring heavy dependencies or non-Python runtimes unless trivial to port in typed Python, rank the top 8-12 concrete extractions by cost-reduction and reliability impact, and list upstream contribution targets. Emit artifacts/research/synthesis-plan.json."
    }
  ]
}

```
