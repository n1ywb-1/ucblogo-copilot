# Research Findings: Open-Source Python Harnesses

**Status:** Complete
**Researched:** 2026-12-11 (UTC)
**Question:** Which typed-Python orchestration patterns in representative open-source
agent harnesses are worth extracting for the ucblogo-copilot orchestrator?

**Scope and assumptions:** Seven repositories were inspected at pinned commits
using local submodules. The goal was architectural and behavioral extraction,
not direct copy or implementation. License findings are compatibility
observations, not legal advice. The existing orchestrator was assumed to target
typed Python and AGPL-3.0, although its exact Python floor and module layout
remain open planning decisions.

## Key Findings

1. **Completion requires verification and independent review.**
   Several lanes converge on a terminal gate that separates task execution from
   machine verification and fresh-context review. Completion should expose
   approved, rejected, exhausted, unknown, and escalated outcomes rather than
   inferring success from agent text. [E01](#e01) [E02](#e02)
   [E03](#e03) [E05](#e05)

2. **Budgets should be host-enforced and atomic.**
   Run-wide call ceilings, hierarchical cost limits, warning thresholds, and
   hard-stop behavior are stronger than prompt-level limits. Concurrent
   fan-out requires reservation or increment logic that cannot interleave.
   Streaming cost enforcement is not complete at every lane. [E01](#e01)
   [E02](#e02)

3. **History should be append-only and diffable.**
   JSONL or frozen-event histories support crash-tail repair, replay, stable
   audit output, and latest-segment resume. Derived in-memory history may be
   compacted without rewriting the append-only source. [E06](#e06)
   [E07](#e07) [E09](#e09) [E11](#e11)

4. **Security boundaries need both policy and isolation.**
   Workspace containment, shell allow/deny rules, protected patterns, timeout
   limits, environment filtering, and process cleanup are useful policy
   primitives. They do not replace OS or container isolation for untrusted
   execution. [E01](#e01) [E05](#e05)

5. **Context and tool output need tiered reduction.**
   Production-time tool-output limiting, spill storage, cheap context passes,
   summarization, pinned context, and irreducible-floor retries reduce repeat
   compaction costs. The evidence conflicts on the trigger: 70% was requested
   while one pinned implementation triggers at 80%. [E01](#e01) [E06](#e06)
   [E08](#e08)

6. **Retries should be source-bound and failure-typed.**
   Worktree setup, foreground checks, delivery receipts, and recovery records
   should bind to exact commits and test fingerprints. Recovery should classify
   failures, detect circular fixes, keep checkpoints, and distinguish
   inconclusive outcomes from confirmed success. [E09](#e09) [E11](#e11)
   [E12](#e12)

7. **Tool results and approvals need typed verdicts.**
   A tool round should resolve exactly once for success or every failure mode.
   Argument guards may defer for approval before execution, but result guards
   cannot retroactively approve a tool that already ran. [E01](#e01)
   [E08](#e08) [E12](#e12)

8. **Process recovery needs stable identity.**
   PID alone is insufficient. Process creation time, run or session leases,
   launch generations, ready handshakes, and tri-state probe results are
   candidates for orphan reconciliation and restart recovery. [E09](#e09)
   [E11](#e11)

9. **Durable facts should precede derived status.**
   Activity, termination, hibernation, controller-generation, and PR facts
   should be stored separately from display status. Status derivation should be
   pure and precedence-driven. [E11](#e11)

10. **DAG and structured-output validation need real enforcement.**
    Typed playbook schemas and Pydantic/dataclass models are useful, but a
    DAG also needs cycle and dependency enforcement. Structured output should
    parse, coerce, validate, and repair in bounded deterministic stages.
    [E07](#e07) [E09](#e09) [E12](#e12)

## Lane Findings

### L0: pydantic/pydantic-ai-harness

**License:** MIT
**Pinned source:** `4399efacd4755ff6feccc727d3180a97428e76cf`
**Language:** Python
**Artifact:** [lane-0.json](../../artifacts/research/lane-0.json)
**Artifact SHA-256:** `0d8799a13345a8afdb6496db44537f229656253ca26dd64fdb9a183ddd7ef6ae`

Key extraction candidates:

- Real-root and cwd filesystem containment with symlink resolution,
  protected patterns, read limits, and descriptor-based write rechecks.
- Shell command policy with executable allow/deny lists, denied operators,
  interactive-command rejection, output and timeout limits, and process-group
  cleanup.
- Host-side atomic `max_agent_calls` ceilings and per-delegate budgets.
- Advisor escalation with per-request consultation limits.
- Production-time tool-output reduction with spill/readback, tiered
  compaction, pinned context, and near-limit warnings.
- Typed tool-policy verdicts: allow, block, replace, retry, or approval.
- Strict-Pyright-style typed Python patterns, including dataclasses,
  generics, TypedDict, Literal, Protocol, and TypeGuard.

Primary risk: this repository snapshot is archived, and active development
moved to `pydantic/pydantic-ai/src/pydantic_ai_harness`. Shell and filesystem
rules are policy guardrails rather than security boundaries.

### L1: phuryn/mini-harness

**License:** MIT
**Pinned source:** `26f7b0d28a5aa755107889e7e29eba586eda9c88`
**Language:** Python
**Artifact:** [lane-1.json](../../artifacts/research/lane-1.json)
**Artifact SHA-256:** `b0beefcd67f2d5742f9c7f386702823e3afe020e341881242077c5fb498000bd`

Key extraction candidates:

- Append-only JSONL session events with crash-tail repair and latest-segment
  resume.
- Preservation of system/tool prefixes and provider-cache key isolation.
- A verify-then-fresh-review completion gate. A nonzero verify command rejects
  completion, and an independent reviewer must emit a structured success
  verdict.
- A small-model permission judge with allow, deny, and ask outcomes, confidence
  thresholds, context redaction, and fail-closed behavior.
- Provider-neutral typed judge and session-event interfaces.

Primary risks: the upstream floor is Python 3.12 in the pinned repository,
provider cache behavior is vendor-specific, and text-based final-line review
parsing should become typed or structured.

### L2: frangelbarrera/agentic-harness

**License:** Apache-2.0
**Pinned source:** `6010c52494c56cd6eaca49c9947c90451259ed41`
**Language:** Python
**Artifact:** [lane-2.json](../../artifacts/research/lane-2.json)
**Artifact SHA-256:** `c0616f301e8755fd727c4fe06074893a4061393d29b55cf6628dc00a5567b01c`

Key extraction candidates:

- Pydantic v2 YAML playbook schemas with typed specialist, tool, budget,
  retry, HITL, and review blocks.
- Hierarchical task/agent/project/org cost budgets with warning, pause, and
  hard-stop thresholds.
- Frozen timestamped events reduced into stable state and rendered as
  diffable Markdown or JSON.
- Actor-critic review loops with bounded iterations and independent feedback.
- Isolated asyncio branches with deterministic event-delta merging.

Primary risks: `requires` is currently a schema field rather than a validated
DAG edge, cycles are not rejected, review exhaustion can still report success,
and streaming cost checks do not cover every mid-stream 95%/100% case.

### L3: beacoder/python-agent-harness

**License:** MIT
**Pinned source:** `6358e728f780c6d521f0404b088f95a29cd6c50a`
**Language:** Python
**Artifact:** [lane-3.json](../../artifacts/research/lane-3.json)
**Artifact SHA-256:** `1f2f56e256a173f050fd5d856758dc9373306a8918f5240b1661bee612f50553`

Key extraction candidates:

- A predicate-table agent FSM with terminal WAIT, TOOL, TRET, SUPERVISE,
  DONE, ERRS, and ABRT states.
- Bounded completion supervision that resets on tool rounds or compaction.
- Exactly-one ordered tool results for unknown tools, invalid arguments,
  crashes, async failures, cancellation, and hook blocks.
- Context estimation and compaction with pinned/recent context, irreducible
  floors, and retry-after-growth behavior.

Primary risks: the pinned implementation compacts at an 80% context ratio,
not the plan's 70% target. Its Pyright configuration is not direct evidence of
mypy strict compatibility, and exception text lacks a demonstrated redaction
boundary.

### L4: gugarosa/cpmux

**License:** MIT
**Pinned source:** `2fa53382e48d804a93c4f51c82e53fb2f9e45b52`
**Language:** Python
**Artifact:** [lane-4.json](../../artifacts/research/lane-4.json)
**Artifact SHA-256:** `b9680c0a60313b3412ab2cbe9a6251e9b29d080152604fe85d78b6ffb460499e`

Key extraction candidates:

- Headless Copilot CLI argument assembly with stable session identity.
- JSONL event folding into typed session status, tool, result, usage, and
  file-change state.
- Per-task git worktrees from exact base SHAs with collision and restoration
  checks.
- Foreground setup and verification commands with process-group cancellation
  and background-child rejection.
- Stage-aware retry, resume, and fresh-session recovery.
- PID plus process creation time, leases, ownership handshakes, and orphan
  reconciliation.
- Atomic sibling-temporary-file, fsync, and replace persistence.

Primary risks: the upstream requires Python 3.12 in the pinned metadata,
process ownership uses POSIX dependencies, and Copilot JSONL is not isolated
behind a fully versioned schema.

### L5: AndyMik90/Aperant

**License:** AGPL-3.0
**Pinned source:** `20250db069a849ab001ac6ab9e3e9779886ab9e2`
**Language:** TypeScript
**Artifact:** [lane-5.json](../../artifacts/research/lane-5.json)
**Artifact SHA-256:** `524645f728954eca4c6bdd92c4b019b2ec28a5ee08ce25dab00322dd64a73032`

Key extraction candidates:

- Project-derived command profiles with a separate reporting model and explicit
  deny/allow enforcement.
- Resolved, symlink-aware workspace containment and Windows-cased path checks.
- Immutable role-to-tool and role-to-write-subtree capability maps.
- A bounded reviewer/fixer/revalidation loop with recurring-issue and
  consecutive-unknown escalation.
- Deterministic prerequisite, context, spec, and implementation-plan
  checkpoints followed by at most three bounded AI repair passes.
- Typed failure classification, checkpoint recovery, and circular-fix detection.
- Parse, repair, coerce, and Pydantic/dataclass validation for structured
  model output.

Primary risks: dynamic allowlists are informational at this pinned commit,
enforcement is denylist-oriented, source reuse is mostly TypeScript, and direct
porting must preserve AGPL obligations. Shell, Windows, symlink, and
sibling-prefix collision edge cases require dedicated tests.

### L6: OrchestratorInc/agent-orchestrator

**License:** Apache-2.0
**Pinned source:** `41c820b0668eb9acb72c2822e6a1dbb652bc50fb`
**Language:** Go
**Artifact:** [lane-6.json](../../artifacts/research/lane-6.json)
**Artifact SHA-256:** `065785d9b82cebc3456f201448d0166c04639915b4c79450d8cf9eb64278711f`

Key extraction candidates:

- Durable facts for activity, termination, hibernation, launch generation,
  and PR state, with status derived in a pure read-time function.
- Separate observer/reaper behavior from lifecycle action.
- Tri-state alive/dead/inconclusive probe facts and launch-generation fences.
- Per-PR-head retry budgets and escalation after exhausted automatic review
  passes.
- Boot/restart reconciliation of interrupted review runs.
- Signature-keyed, persisted feedback deduplication, attempt budgets,
  backoff, and uncertain-provider-result handling.

Primary risks: this lane is architectural evidence from Go/TypeScript rather
than a Python implementation to reuse directly. CI feedback can be unbounded
by signature, and exhausted-review and human-escalation outcomes need explicit
target contracts.

## Ranked Extraction Plan

| Rank | Candidate | Source lanes | Reuse mode | Target | Cost | Reliability | License |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Bounded completion/revalidation gate | L1/L2/L3/L5 | Adapt | `orchestrator/gates.py` | High | High | AGPL-3.0 |
| 2 | Atomic call/hierarchical cost budget | L0/L2 | Adapt | `orchestrator/budgets.py` | High | High | Apache-2.0 |
| 3 | Append-only history/diffable audit | L1/L2/L4/L6 | Adapt | `orchestrator/state.py` | High | High | Apache-2.0 |
| 4 | Workspace/command execution guardrails | L0/L5 | Adapt | `orchestrator/security.py` | High | High | AGPL-3.0 |
| 5 | Tiered context/tool-output compaction | L0/L1/L3 | Adapt | `orchestrator/context.py` | High | High | MIT |
| 6 | Source-bound worktree/foreground verification | L4/L6 | Adapt | `orchestrator/worktrees.py` | High | High | Apache-2.0 |
| 7 | Typed retry/recovery circuit breaker | L2/L5/L6 | Adapt | `orchestrator/recovery.py` | High | High | AGPL-3.0 |
| 8 | Tool-result/approval verdict containment | L0/L3/L5 | Adapt | `orchestrator/gates.py` | Medium | High | AGPL-3.0 |
| 9 | Identity-bound process/orphan reconciliation | L4/L6 | Adapt | `orchestrator/ownership.py` | Medium | High | Apache-2.0 |
| 10 | Durable facts/pure status derivation | L6 | Adapt | `orchestrator/status.py` | Medium | High | Apache-2.0 |
| 11 | Topological DAG/parallel admission | L2/L4 | Adapt | `orchestrator/playbooks.py` | Medium | Medium | Apache-2.0 |
| 12 | Structured-output/checkpoint validation | L2/L5 | Adapt | `orchestrator/gates.py` | Medium | High | AGPL-3.0 |

The synthesis artifact is [synthesis-plan.json](../../artifacts/research/synthesis-plan.json)
and has SHA-256 `89e6c27e59db7fce82d39f77a4cfd358965bc802b5eb8f14df25703ac644876`.

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E01 | Pydantic AI harness exports typed filesystem, shell, budget, compaction, and verdict patterns | Direct observation | High; pinned source and tests inspected | [L0 lane](../../artifacts/research/lane-0.json) | Security, budget, context, and gate design |
| E02 | Agentic Harness defines hierarchical costs and actor-critic review | Direct observation | High; pinned implementation and tests inspected | [L2 lane](../../artifacts/research/lane-2.json) | Budget and completion gate design |
| E03 | Mini Harness uses machine verification plus a fresh reviewer | Direct observation | High; pinned implementation and tests inspected | [L1 lane](../../artifacts/research/lane-1.json) | Completion and review sequencing |
| E04 | Mini Harness uses a cheap fail-closed permission judge | Direct observation | Medium; vendor integration and provider behavior remain coupled | [L1 lane](../../artifacts/research/lane-1.json) | Permission-gate design |
| E05 | Aperant uses role capabilities, revalidation, recovery, and structured output | Direct observation | High; pinned TypeScript implementation inspected | [L5 lane](../../artifacts/research/lane-5.json) | QA and repair-loop design |
| E06 | Mini Harness preserves append-only sessions and prefix/cache structure | Direct observation | High; implementation and tests inspected | [L1 lane](../../artifacts/research/lane-1.json) | State, cache, and history design |
| E07 | Agentic Harness uses Pydantic event/thread models and diffable audit | Direct observation | High; source and tests inspected | [L2 lane](../../artifacts/research/lane-2.json) | Models, audit, and replay |
| E08 | Python Agent Harness has explicit FSM states and bounded tool/context handling | Direct observation | High; source and tests inspected | [L3 lane](../../artifacts/research/lane-3.json) | Agent-loop and compaction design |
| E09 | CPMux provides worktrees, JSONL monitoring, process identity, and recovery | Direct observation | High; pinned source inspected | [L4 lane](../../artifacts/research/lane-4.json) | Runtime and recovery design |
| E10 | CPMux process semantics depend on POSIX facilities | Direct observation | Medium; source and dependency behavior | [L4 lane](../../artifacts/research/lane-4.json) | Cross-platform portability |
| E11 | Agent Orchestrator separates durable facts, observations, and status | Direct observation | High; architecture and source inspected | [L6 lane](../../artifacts/research/lane-6.json) | Lifecycle and status design |
| E12 | Aperant provides typed recovery and circular-fix routing | Direct observation | High; pinned implementation and tests inspected | [L5 lane](../../artifacts/research/lane-5.json) | Retry and escalation design |
| E13 | MIT, Apache-2.0, and AGPL-3.0 terms affect reuse decisions | Documented fact | High; repository licenses inspected | L0-L6 repository license files | License review and source reuse |

## Options and Trade-offs

### Adapt patterns versus reuse source

- **Adapt patterns:** Best default for heterogeneous licenses and languages.
  It preserves the architectural benefit while allowing strict-Python types,
  cross-platform behavior, and clean module boundaries.
- **Port typed modules:** Suitable where pinned implementations are already
  Python and tightly align with target semantics, especially hierarchy, state,
  and recovery primitives.
- **Avoid direct reuse:** Required where API or provider coupling is vendor
  specific, the upstream is archived or incomplete, or the implementation
  language is not Python.

### Completion gate

- Keep machine verification and independent review as separate stages.
- Do not accept text-only success for terminal outcomes.
- Decide whether exhausted, repeated, or unknown review becomes failure,
  escalation, or an advisory.

### Compaction trigger

- Parameterize the trigger and target rather than choosing a single universal
  fraction.
- Preserve pinned and recent context and prevent repeated summary attempts
  below an irreducible floor.

### Submodule lifecycle

- Keep research submodules available while evidence is consumed.
- Remove or retain them after the maintainer completes synthesis review.
- Never treat submodule source as implementation scope without an explicit
  implementation packet.

## Conflicts and Counterevidence

- The plan target said 70% compaction, while L3's pinned implementation triggers
  at 80%.
- L1 and L4 have Python 3.12 or PEP 695 patterns; L2 requests Python 3.11 plus
  strict mypy configuration; L3 uses Pyright standard rather than mypy strict.
- L2 presents a compiled playbook DAG, but the pinned implementation does not
  enforce `requires` edges or reject cycles.
- L2 review exhaustion may still produce success, so review exhaustion cannot
  be ported without an explicit outcome policy.
- L5 command profiles are presented as informational allowlists at this pinned
  commit, while enforcement is primarily denylist-based.
- L6 is primarily Go/TypeScript. Architectural patterns are strong evidence,
  but direct Python reuse is not available.

## Constraints and Dependencies

- Exact source pins are the evidence baseline.
- The lane outputs and synthesis are machine-readable artifacts.
- Direct MIT, Apache-2.0, or AGPL-3.0 reuse needs notice and attribution review.
- The target Python floor, strict checker, module names, and cross-platform
  support are unresolved.
- POSIX process groups and Windows path handling are competing portability
  constraints.
- OS/container isolation remains outside application policy.
- No implementation behavior was changed during research.

## Unknowns and Unverified Items

- Should run-wide and per-delegate call budgets be unified?
- Should Pydantic AI's optional sandbox be part of a later port?
- What Python floor and strict type baseline will replace Pydantic, Pyright,
  and py3.12-specific evidence?
- Is 70%, 80%, or a configurable threshold the target compaction policy?
- What outcome should exhausted QA, repeated review, missing signoff, and
  circular repair produce?
- Are Windows process leases required, or are POSIX process and file features
  sufficient for the target environment?
- Will direct reuse, adaptation, or clean-room implementation be used for each
  extracted pattern?
- Which provider-neutral permission judge interface should the existing
  orchestrator expose?
- Is an external lane-evidence inventory required in addition to live artifact
  SHA-256 values?

## Search Coverage and Limitations

- Seven repositories were pinned and inspected in parallel.
- Lane evidence is stored in JSON with source commits, file references, line
  ranges, reuse modes, license compatibility flags, target modules, and open
  questions.
- The Pydantic harness lane inspected an archived commit; it did not rely on
  the current moved repository.
- Aperant's lane inspected TypeScript rather than a substantial Python
  implementation.
- The Agent Orchestrator lane inspected Go/TypeScript architectural behavior
  rather than copyable Python code.
- Focused test execution was not available for every lane, so this report
  classifies claims from source and lane tests without broad runtime validation.

## Planning Handoff

The Plan stage should treat the following as high-priority implementation
investigations:

1. Define typed completion, verification, review, and escalation states.
2. Define run-wide and hierarchical call/cost budgets.
3. Define append-only session, audit, status, and recovery state models.
4. Define workspace, shell, approval, and tool-result guardrails.
5. Define context and tool-output compaction thresholds and retry floors.
6. Define worktree and foreground verification receipts.
7. Define retry, circular-fix, and uncertain-result recovery semantics.
8. Define process identity and orphan reconciliation boundaries.
9. Define real DAG dependencies and parallel admission.
10. Define structured parse/repair/validation checkpoints.

The Plan stage also needs to establish exact target files, test ownership,
acceptance criteria, Python compatibility, license review, and rollback
behavior. The research evidence does not authorize implementation.

## Sources

- [Research dispatch plan](../plans/research-open-source-python-harnesses.md)
- [Synthesis plan](../../artifacts/research/synthesis-plan.json)
- [L0 Pydantic lane](../../artifacts/research/lane-0.json)
- [L1 mini-harness lane](../../artifacts/research/lane-1.json)
- [L2 Agentic Harness lane](../../artifacts/research/lane-2.json)
- [L3 Python Agent Harness lane](../../artifacts/research/lane-3.json)
- [L4 cpmux lane](../../artifacts/research/lane-4.json)
- [L5 Aperant lane](../../artifacts/research/lane-5.json)
- [L6 Agent Orchestrator lane](../../artifacts/research/lane-6.json)

### Artifact Identity

| Artifact | SHA-256 |
| --- | --- |
| Research plan | `410fc3b3ddd870c14ce86452bca9e75de3086df1e1bb24f104b6fd28b304fbfa` |
| L0 lane | `0d8799a13345a8afdb6496db44537f229656253ca26dd64fdb9a183ddd7ef6ae` |
| L1 lane | `b0beefcd67f2d5742f9c7f386702823e3afe020e341881242077c5fb498000bd` |
| L2 lane | `c0616f301e8755fd727c4fe06074893a4061393d29b55cf6628dc00a5567b01c` |
| L3 lane | `1f2f56e256a173f050fd5d856758dc9373306a8918f5240b1661bee612f50553` |
| L4 lane | `b9680c0a60313b3412ab2cbe9a6251e9b29d080152604fe85d78b6ffb460499e` |
| L5 lane | `524645f728954eca4c6bdd92c4b019b2ec28a5ee08ce25dab00322dd64a73032` |
| L6 lane | `065785d9b82cebc3456f201448d0166c04639915b4c79450d8cf9eb64278711f` |
| Synthesis | `89e6c27e59db7fce82d39f77a4cfd358965bc802b5eb8f14df25703ac644876` |

Independent research-stage QA: PASS on 2026-12-11T23:11:45Z.

<!-- Co-authored by GitHub Copilot. Scope: open-source harness research report. Model: MAI Code 2 Flash; reasoning-effort setting: max. Energy (kWh) and CO2: unavailable. -->
