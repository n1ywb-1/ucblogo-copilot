# Draft Research Re-entry Plan: WASM Phase 1 PR 1 Review Repairs

**Status:** Draft; Research-stage authorization only
**Workstream:** WASM upstream integration Phase 1 PR 1
**Fork PR:** `n1ywb-1/ucblogo-code#2`
**Source checkout:** `/home/jeff/ucblogo-copilot/ucblogo-code`
**Branch:** `pr1-wx-smoke`
**Reviewed source revision:** `e8329c40d0c8e289525ea37805a4c1b9f90b6d97`
**Historical handoff commit:** `49015a8b90e9310635df0f3f2ecdf55e361c7299`
**Current stage:** Research
**Handoff kind:** Review re-entry
**Related future-work input:** [strict write-routing draft](./strict-agent-write-routing.md)

## Purpose

Resume the Phase 1 PR 1 repair line after external pull-request review feedback.
The next agent shall independently research the reported concerns and produce a
neutral handoff for a new Plan.

PR review feedback demonstrates defects or gaps in the submitted work. It is
not an Andon and does not itself authorize implementation. This successor
record starts normal workflow processing rather than modifying the historical
handoff.

## Draft-input status

The existing defect record, review-repair plan, and historical handoff are
evidence and draft inputs only. They are not approved research findings, an
approved implementation plan, or authorization to modify the pull request.

Required inputs:

- [historical handoff](../workflow-runs/wasm-pr1-review-fix-handoff-2026-12-04.md)
- [PR review defect record](../reports/wasm-pr1-review-defect-report-2026-12-04.md)
- [draft review-repair plan](./wasm-upstream-pr-1-review-fix-plan.md)
- [original PR 1 implementation plan](./wasm-upstream-pr-1-wx-smoke.md)
- [fresh review-repair Research report](../research/wasm-pr1-review-repair-research-2026-12-04.md)
- the fork PR's current review comments, unresolved threads, general reviews,
  commit range, CI runs, and uploaded artifacts
- the existing CI-owned baseline PNGs and their hashes
- the exact source diff for
  `e8329c40d0c8e289525ea37805a4c1b9f90b6d97`
- this documented policy interpretation: PR change requests enter the normal
  workflow unless the human explicitly approves a deviation

## Research questions

1. Which review findings are confirmed defects at the exact reviewed revision?
2. Which findings are required changes, advisories, non-actions, or duplicated
   observations?
3. Is the Xvfb/Xauthority concern accurate, and what exploit conditions,
   severity, evidence, and live negative check establish its impact?
4. Does the CI shell ownership concern affect correctness, portability,
   evidence quality, or reviewability?
5. Are the acknowledgement lifecycle, process cleanup, and failure-state
   contracts complete and independently testable?
6. Are path construction and subprocess execution safe for spaces and
   metacharacters while preserving no-`shell`-execution guarantees?
7. Is Pillow/XCB capture suitable in live CI, or must the XWD parser remain with
   explicit tests and documented limits?
8. What result and artifact formats require a stable contract?
9. Which concerns can be answered without source changes?
10. What related defects or counterevidence were not captured in the original
    review and draft repair plan?
11. What scope, baseline, security, CI, and wx-runtime constraints must Planning
    preserve?
12. Which implementation and negative-path tests are necessary, and which
    deserve a Test Plan gate?
13. How shall Python tool scripts and tests gain useful docstrings, focused
    comments, complete practical type annotations, and strict static
    validation without making mypy a UCBLogo runtime/build dependency?

## Scope boundaries

The Research pass shall preserve the original PR 1 boundary: wx smoke and
CI-owned visual-baseline infrastructure. In particular:

- preserve the existing UnitTests and awk Grade Tests behavior;
- retain the five approved visual stages unless evidence changes that decision;
- keep `<&>` as literal-output coverage only, not HTML-string behavior;
- do not introduce C, Web, PWA, deployment, generated product, or
  HTML-string implementation work;
- do not silently refresh or replace approved baselines;
- do not create an upstream pull request.

## Research method

The Research agent shall:

1. Verify the source root resolves to the required submodule and confirm the
   branch, head, remote head, and worktree state.
2. Read each review comment with its code anchor and correlate it to the exact
   PR diff.
3. Inspect relevant CI, Python driver, focused test, baseline, and artifact
   behavior at the reviewed revision.
4. Reproduce confirmed defects from existing source, CI runs, artifacts, and
   focused local probes where practical.
5. Use live GitHub run and artifact evidence only for the exact revision to
   which it belongs.
6. Use isolated worktrees, disposable build trees, temporary fixtures, scratch
   patches, and experimental implementations to determine feasibility,
   security properties, capture behavior, and testability. Researchers may
   freely write and revise code during this work.
7. Where an experiment resolves an important unknown, provide working sample
   code, a compact patch, test cases, or a reproducible prototype as a research
   artifact. Label its validated assumptions, known limitations, provenance,
   exact validation commands, and any concerns the Plan must resolve before
   integration.
8. Separate documented facts, direct observations, inferences, assumptions,
   proposals, and unknowns.
9. Record conflicts and counterevidence rather than selecting the final
   implementation approach.
10. End with a planning handoff that identifies verified requirements, open
    decisions, dependencies, risks, evidence gaps, and reusable research
    samples.

## Research completion direction

The broad feasibility pass is complete enough for final Research QA. Detailed
annotation refinements, protocol docstrings, fixtures, and red/green tests now
belong in Test Plan and parallel TDD worker packets rather than additional
serial Research.

The Research package includes:

- a fresh findings report at
  `docs/research/wasm-pr1-review-repair-research-2026-12-04.md`;
- isolated functional sample commit
  `72f8d60f04f731929a2b3b2b48e85cd218b419dd`;
- isolated Python typing/documentation sample commit
  `0fb3a8647bd46fe88b065265847563c6deaee1a0`;
- strict mypy plus focused-test evidence for the final sample.

Neither sample is implementation authority. They provide verified starting
points for Planning and worker assignments.

## Required Research deliverable

Produce a new report using the structure and evidence discipline in
[docs/research/README.md](../research/README.md). The report must include:

- exact reviewed revision and source-checkout evidence;
- a finding-by-finding review ledger;
- scope and confidence for each confirmed defect;
- evidence for required, advisory, and no-change dispositions;
- exact smoke probes and experimental revisions, including failures and
  disposition of disposable changes;
- working sample-code artifacts or compact patches, with validation evidence and
  explicit integration caveats;
- Python documentation, type, and mypy findings that keep mypy outside the
  UCBLogo runtime/build dependency graph;
- security and untrusted-input analysis;
- options and trade-offs without implementing them;
- conflicts with the draft repair plan;
- constraints, dependencies, unknowns, and live-evidence limitations;
- a concise handoff to Plan with unresolved decisions explicitly labeled.

## Stage authorization

This document authorizes broad Research experimentation, including builds,
tests, source and test prototypes, disposable fix attempts, and working samples.
Experiments shall remain isolated and clearly identified as research until Plan
approval permits integration into the PR repair line.

This Research stage is usable without the proposed runtime task manifest. The
strict write-routing plan is a future hardening design, not a prerequisite and
not authorization to change policy or integration topology now. Researchers
shall follow the current procedural controls: assigned worktree, exact base
revision, explicit file/build isolation, preserved unrelated changes, scoped
validation, and complete evidence handoff.

An agent or context takeover during this Research stage is a stage-continuation
handoff: it resumes the same Research authority and remaining questions. It
does not change the stage or imply authority to modify the reviewed PR line.

It does not authorize:

- direct repair edits to the PR branch or automatic integration of research
  samples;
- dependency or package changes outside applicable project policy and the
  Research task assignment;
- PR-source commits, pushes, rebases, or force-pushes that advance the reviewed
  PR line;
- PR replies, thread resolution, or reviewer disposition changes;
- baseline refresh or hash changes;
- creation of an upstream pull request;
- treatment of research samples as reviewed production implementation.

Research may use an assigned isolated worktree, disposable branch, build tree,
temporary fixture, or patch artifact without awaiting runtime-router
implementation. It may retain commit-capable experimental state only inside
that isolated Research environment and shall not stage or commit into the
reviewed PR branch.

After Research, the report must receive independent Research QA and explicit
human approval before Plan begins. All subsequent implementation work remains
subject to the normal Plan, Test Plan, Implement Tests, Implement Changes, and
Code Review gates unless the human explicitly approves a deviation.

## Exit condition

Research is complete only when a fresh report provides enough verified,
revision-bound evidence to write a new implementation plan without relying on
the existing draft plan's conclusions.

<!-- Co-authored by GitHub Copilot (MAI Code 2; reasoning-effort setting unavailable). Scope: Phase 1 PR 1 review-repair Research re-entry plan. Energy (kWh) and CO2: unavailable; elapsed task time recorded in the task report. -->
