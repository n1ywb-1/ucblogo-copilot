# Research Findings: Reconcile WASM PR 1 scope

**Status:** Complete
**Researched:** 2026-12-04 (UTC)
**Question:** What scope, exact likely ownership, exclusions, dependencies, acceptance criteria, risks, and unresolved decisions separate PR 1 (`wx` smoke and CI-owned visual baselines) from the later Phase 1 and integration work, and is the evidence sufficient to proceed to Plan?

**Scope and assumptions:** Research is limited to the five named planning/roadmap documents and read-only file-existence or CI anchors in the host and `/home/jeff/ucblogo-copilot/ucblogo-code` source checkout. No source build, test, implementation, branch, commit, push, PR, or source edit was performed. The report distinguishes a plan's named owner from a file that currently exists. “Exact likely file ownership” is limited to PR 1 evidence; later PR ownership is included only as dependency context.

## Key Findings

1. **PR 1 is the first native Python/Pillow acceptance pilot, not a WebAssembly implementation PR.** The Phase 1 stack, PR-specific plan, tracker, progress plan, and roadmap agree that PR 1 adds one wx smoke and visual-baseline capability before later native test work. The objective is to prove reproducible CI-owned screenshots and forgiveness-first native tooling, then stop for upstream disposition. [E1] [E5] [E6]
2. **The likely PR 1 source-owned surface is narrowly bounded.** Direct ownership is likely:
   - new `ucblogo-code/tests/native/wx_smoke.py`;
   - new `ucblogo-code/tests/native/wx-smoke-baseline/README.md`;
   - five new `ucblogo-code/tests/native/wx-smoke-baseline/*.png` files;
   - a modified `ucblogo-code/.github/workflows/ci.yaml`;
   - and runtime output or a directly necessary summary file, with exact tracked-versus-generated ownership still to be resolved. [E2] [E3]
3. **The PR-specific plan's exclusions are explicit and mutually consistent across the higher-level documents.** PR 1 excludes makehelp/C behavior, the Python Logo-result grader, terminal object/no-object CI, PTY, ASAN, suite expansion, HTML-string/literal-markup smoke coverage, Node/npm, PWA/Web, deployment, and generated-product implementation. [E2] [E4] [E5]
4. **Acceptance depends on both behavior and evidence.** A fresh wx objects build must run three scene groups and produce five named captures for Text, Graphics, and File I/O; baselines must match at `0.000%` or have an explicitly approved replacement. HTML-string/literal-markup coverage is deferred. Negative paths must fail and retain diagnostics; `results.txt` and `artifact-index.md` must remain; all existing wx unit tests must stay individually green; and the staged diff must remain limited to the smoke, Pillow, baseline, artifact, and directly necessary CI scope. [E3] [E7]
HTML-string/literal-markup is planned for restoration after Phase 4 PR 4.5 and PR 4.10, with a separately approved fresh-CI baseline.
5. **The strict dependency chain is PR 1 -> upstream Python/Pillow disposition -> PR 2 makehelp -> PR 3 Python grader -> PR 4-9.** PR 2 is a Phase 2 bug fix even though the Phase 1 document lists it as the second stack entry and the top-level tracker sequence. PR 3 and PR 4-9 are the remaining Phase 1 native test/CI work. This numbering is organizationally consistent, but it is a likely source of misreading because PR 2 moves between the Phase 1 stack and the Phase 2 checklist. [E5] [E6] [E8]
6. **The existing CI file has a terminology mismatch with the PR-specific plan.** Directly observed CI has one `build_and_test` job that builds objects, runs `UnitTests.lg` under `xvfb-run`, grades with `awk`, and archives `logo-unit-test-results.txt`; it does not contain separate jobs named “wx objects” and “wx UnitTests.” The planning agent should identify the exact step/job insertion anchor rather than assume two existing jobs. [E9]
7. **At least one baseline preflight fact is currently unverified.** The source checkout has no `tests/native/wx_smoke.py`, no `tests/native/wx-smoke-baseline/` directory or PNGs, no `reports/wx-smoke/` output directory, and no `scripts/grade-logo-test-results.py` or `tests/native/pty_terminal.py`. This makes the PR 1 plan's preflight statement “confirm five baseline PNGs exist” an unresolved prerequisite, not an existing fact. [E10]
8. **Research has enough evidence to proceed to a bounded PR 1 Plan.** There is adequate agreement on goal, exclusions, dependencies, merge gate, and likely files. It does not have enough evidence to authorize implementation: upstream disposition, baseline approval, exact source SHA, and exact CI insertion/interface decisions remain human or upstream gates.

### In-scope and out-of-scope file ownership

| Classification | Likely path or pattern | Evidence and ownership interpretation |
| --- | --- | --- |
| In scope, create | `ucblogo-code/tests/native/wx_smoke.py` | Named in both PR 1 and Phase 1 plans as the smoke harness. No current file exists. |
| In scope, create | `ucblogo-code/tests/native/wx-smoke-baseline/README.md` | Baseline provenance/documentation owner named in both PR 1 and Phase 1 plans. No current directory exists. |
| In scope, create | `ucblogo-code/tests/native/wx-smoke-baseline/*.png` | Five PR 1 baselines are named as stable Text, Graphics, and File I/O stage captures. The exact PNG bytes are unresolved because no baseline directory currently exists. |
| In scope, modify | `ucblogo-code/.github/workflows/ci.yaml` | Modify the current `build_and_test` job or a separately justified job in a later approved Plan. No baseline or smoke setup exists yet. |
| In scope, generated at runtime | `ucblogo-code/reports/wx-smoke/**` | Named by the PR plan as `TMPDIR` and artifact content: captures, diffs, scripts, logs, `results.txt`, and `artifact-index.md`. This is runtime output unless a later Plan explicitly makes a file source-owned. |
| Ambiguous and plan-resolved | Directly necessary test-result or artifact summary file | The PR plan does not give an exact tracked path. It must be classified as source-owned only if a new tracked summary file is actually necessary. |
| Out of scope for PR 1 | `ucblogo-code/makehelp.c`, makehelp fixture or generated help output | PR 2 cross-phase bug-fix ownership, and explicitly excluded from PR 1. |
| Out of scope for PR 1 | `ucblogo-code/scripts/grade-logo-test-results.py` and `test-grade-logo-test-results.py` | PR 3 Python grader ownership; neither script currently exists. |
| Out of scope for PR 1 | `ucblogo-code/tests/native/pty_terminal.py` | PR 6 PTY ownership; no current file exists. |
| Out of scope for PR 1 | Terminal, no-objects, ASAN, suite-tranche, Web/PWA, npm, and deployment files | Explicitly excluded unless an independently approved later PR assigns them; no PR 1 ownership is inferred. |
| Unassigned unless necessary | `ucblogo-code/Makefile.am`, `ucblogo-code/configure.ac`, suite-loader/distribution entries | The Phase 1 plan allows only minimum test/build plumbing if approved. PR 1 evidence does not establish a need to modify them. |

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | PR 1 is the proposed first native PR and acceptance pilot for Python/Pillow wx smoke. | Documented fact | High; repeated in the PR plan, Phase 1 plan, tracker, roadmap, and progress plan. | `docs/plans/wasm-upstream-pr-1-wx-smoke.md:3-13`; `docs/plans/wasm-upstream-phase-1.md:23-37`; `docs/plans/wasm-upstream-integration-pr-tracker.md:23-33`; 2026-12-03 or earlier. | Sets the first-PR boundary and upstream stop. |
| E2 | The PR-specific file list is `tests/native/wx_smoke.py`, baseline README/PNGs, `ci.yaml`, and a directly necessary summary file; PR 1 exclusions are enumerated. | Documented fact | High; explicit plan text. | `docs/plans/wasm-upstream-pr-1-wx-smoke.md:15-34`. | Primary file and exclusion owner for Plan decomposition. |
| E3 | Baseline and artifact policy requires CI-generated baselines, five stable PNG names for Text, Graphics, and File I/O, mismatch/failure artifacts, logs, scripts, and stable retention. HTML-string is deferred. | Documented fact | High; explicit policy and exact listed names. | `docs/plans/wasm-upstream-pr-1-wx-smoke.md:36-79`. | Determines baseline provenance and reviewable outputs. |
| E4 | PR 1 excludes the makehelp fix, grader, terminal/PTy/ASAN/suite work, HTML-string/literal-markup smoke, Node, and Web/PWA/deployment work. | Documented fact | High; explicit exclusions and matching Phase 1 exclusions. | `docs/plans/wasm-upstream-pr-1-wx-smoke.md:25-34`; `docs/plans/wasm-upstream-phase-1.md:86-95`. | Prevents scope spillover into later PRs. |
| E5 | Phase 1's strict sequence is PR 1 wx, PR 2 makehelp cross-phase, PR 3 grader, then PR 4-9; implementation stops after PR 1 for disposition. | Documented fact | High; explicit ordered stack and stop language. | `docs/plans/wasm-upstream-phase-1.md:23-39,127-138,242-256`; `docs/plans/wasm-upstream-pr-1-wx-smoke.md:135-146`. | Establishes dependency chain and post-PR 1 stop. |
| E6 | The PR tracker shows PR 1 estimate 13, PR 2 estimate 5, PR 3 estimate 8, PR 4-9 estimates 5/5/8/8/8/13, and marks Phase 1 blocked. | Documented fact | High; explicit tracker fields and checklist. | `docs/plans/wasm-upstream-integration-pr-tracker.md:9-17,23-33,54-67,87-110,248-268`; `docs/plans/wasm-upstream-integration-progress-plan.md:34-44,54-66`; as of 2026-12-03. | Reconciles numbering and progress state; not implementation evidence. |
| E7 | Merge gate: three scenes/five stages, 0.000% or approved replacement, negative failure, retained reports/artifacts, existing wx unit tests green, narrow diff. HTML-string remains deferred until its later Phase 4 restoration gate. | Documented fact | High; explicit merge gate. | `docs/plans/wasm-upstream-pr-1-wx-smoke.md:135-146`; `docs/plans/wasm-upstream-phase-1.md:29,53-68`. | Acceptance basis for a later test-plan and implementation gate. |
| E8 | Roadmap and tracker require stopping after PR 1; later work requires explicit upstream continuation/approval. | Documented fact | High; explicit policy. | `.github/skills/ucb-logo-build-deploy/references/upstream-roadmap.md:35-51,69-77`; `docs/plans/wasm-upstream-integration-pr-tracker.md:262-268`. | Prevents accidental continuation or scope expansion. |
| E9 | Current CI has one `build_and_test` job, not separate named wx objects and wx UnitTests jobs. | Direct observation | High; read-only view of current CI. | `ucblogo-code/.github/workflows/ci.yaml:11-67`, observed 2026-12-04 UTC. | PR 1 plan needs exact insertion-point wording and possible step ownership. |
| E10 | The proposed PR 1 smoke, baseline, report, grader, and PTY paths do not currently exist in the source checkout. | Direct observation | High; workspace glob/view no matches. | `ucblogo-code/tests/` and `ucblogo-code/.github/workflows/ci.yaml`, observed 2026-12-04 UTC. | The five current-PR baselines are genuinely preflight gaps; `reports/wx-smoke/**` is not an existing source area. |
| E11 | There is no tracked `python3-pil` install or PR 1 script in the current CI file, although `xvfb-run` and `upload-artifact@v4` already appear. | Direct observation | High; read-only CI inspection. | `ucblogo-code/.github/workflows/ci.yaml:31-67`, observed 2026-12-04 UTC. | CI mechanics can be scoped precisely in Plan without assuming package/setup already exists. |

## Options and Trade-offs

### PR 1 CI placement

- **Single existing `build_and_test` job with smoke steps:** aligns with the PR plan's instruction to add smoke to the existing wx objects/UnitTests work and preserves one artifacts job. Its trade-off is coupling visual diagnostics to unit-test job ordering and cleanup.
- **A separate wx smoke job:** would isolate failure and artifacts but would duplicate checkout/build/Xvfb/setup unless deliberately extracted. The plans do not require or clearly authorize this, and the current workflow has no separate job.

No implementation choice is resolved here; the planning agent should follow the explicit preference in the PR plan (extend the existing workflow) unless a future approved test plan establishes a separate job.

### Baseline and report ownership

- **Tracked baseline PNGs plus generated runtime reports:** is consistent with the plans: baseline README and PNGs live under `tests/native/wx-smoke-baseline/`; runtime captures, mismatch diffs, logs, scripts, `results.txt`, and `artifact-index.md` live under generated `reports/wx-smoke/**`.
- **Treating a summary file as source-owned:** remains a plan ambiguity because the specific plan names only “directly necessary test-result or artifact summary file” and then lists generated report outputs. The Plan should classify each output as source-owned or runtime-only and avoid expanding `tests/native/` to generated data.

## Conflicts and Counterevidence

- **Job terminology mismatch:** the PR and Phase 1 plans refer to an existing wx objects job and an existing wx UnitTests job, while the source checkout has only `build_and_test`. This is a stale/over-specific description, not evidence that the CI matrix differs. It is the clearest scope-anchor inconsistency.
- **Baseline preflight is not current evidence:** “confirm five baseline PNGs exist” is a required preflight, but no baseline directory or PNG exists in the source checkout. It may mean the preflight still needs to generate and obtain baseline approval from a fresh CI run.
- **No baseline/CI collision was found:** the five plans agree on the baseline-policy concept, stable names, and review artifacts. Where they differ, the differences are mostly omitted details rather than contradictory policy.
- **PR 2 numbering requires clarification:** the Phase 1 ordered table includes makehelp as PR 2, but the PR tracker, progress plan, and roadmap place it in Phase 2. The reconciliation is that PR 2 is the ordered second implementation PR but is cross-phase bug-fix scope, while PR 3-9 remain under Phase 1. The progress plan explicitly says not to duplicate PR 2 in both phases. [E5] [E6]
- **Potential schedule staleness:** tracker data are labeled as of 2026-12-03 and the progress plan uses proposed 2026-12-07 Phase 1 dates. Those are not implementation evidence and should be refreshed only in the Plan/tracker gate, not silently reused as accepted upstream dates.
- **The workflow, research-format, and report state changed while the pass was in progress:** initial status showed no tracked planning-host modifications, but later status showed tracked edits in `.github/workflows/development-orchestration.md` and a newline-only edit in `docs/research/README.md`. Additional untracked reports including `docs/research/wasm-pr1-research-baseline-2026-12-04.md` and `docs/research/wasm-pr1-research-wx-smoke.md` appeared; they were not created or read by this pass. These changes appeared between the initial and final checks and were not made by this research pass. The workflow change has non-PR process impact and should be reported separately from PR 1 scope evidence.

## Constraints and Dependencies

- Phase 0 is complete in the planning records; PR 1 is the next implementation authorization candidate.
- The integration target is `jrincayc/ucblogo-code:master`; `ucblogo-code/wasm` is frozen inventory and receives no implementation commit.
- PR 1 must use `python3-pil`/Pillow through the OS package manager, Xvfb, the existing fresh wx objects build, and CI-owned baselines. Pip, npm/Node, and native third-party Python dependencies are out of scope.
- A fresh, setup-valid master or named-predecessor build is required; the exact SHA and CI environment geometry must be current.
- Upstream acceptance or rejection of Python/Pillow is a stop gate. No PR 2 or later native PR may be implemented or submitted until that disposition is recorded.
- A test that exposes a source defect must remain an evidence/stop result, not enter C implementation work in PR 1.
- The existing wx unit-test result must remain individually green; aggregate process success is insufficient.
- The product UI receives no proposed layout, typography, color, imagery, animation, or interaction-state change. PR 1 is test and artifact infrastructure, so no product visual redesign is in scope.

**Dependency chain:** Phase 0 evidence and frozen refs -> PR 1 smoke/baselines -> upstream Python/Pillow disposition -> PR 2 makehelp TDD -> PR 3 native Python grader -> PR 4-9 native test/CI stack.

## Unknowns and Unverified Items

- Whether upstream has already accepted or rejected PR 1 Python/Pillow tooling.
- Which exact five PNG baseline revisions are approved and whether they match the actual GitHub Ubuntu/Xvfb geometry.
- Whether `python3-pil` is available in the exact Ubuntu and package configuration used by the workflow.
- The exact CI step/job insertion, stable artifact name, and any existing checkout/build result that the smoke step should consume.
- Exact smoke-driver command-line interface and acknowledgement protocol, because these are implementation details that the PR plan intentionally does not fully prescribe.
- Whether `artifact-index.md`, `results.txt`, mismatch PNGs, and generated scripts are runtime-only or require tracked source/fixture files.
- Whether the 14-day artifact retention is approved or must be changed before implementation.
- Whether the exact source SHA and upstream master/ref remain live and unchanged from the 2026-12-03 tracker snapshot.

## Search Coverage and Limitations

- **Workspace documents read:** all five named documents, the workflow contract, and the research findings README.
- **Source checks:** read-only existence and CI review in `ucblogo-code`; no build, test, package command, source edit, Git operation against source, or network request.
- **Search terms/categories:** `wx_smoke`, `wx-smoke-baseline`, `python3-pil`, `Xvfb`/`xvfb`, `upload-artifact`, `wx objects`, `wx UnitTests`, `grade-logo-test-results`, `pty_terminal`, `makehelp.c`, and relevant plan headings.
- **Freshness:** repository plans include 2026-12-03 status/revision anchors; current observations are from 2026-12-04 UTC. No public web or upstream live-state check was performed because this task was bounded to local approved documents and file ownership.
- **Limitations:** baseline approval and upstream live disposition cannot be established from the local plans; smoke/CI mechanics findings are deliberately summarized rather than re-derived.

## Planning Handoff

- **Recommended checkpoint:** Research is sufficient to proceed to a bounded PR 1 Plan. The Plan should cover only PR 1 and name exact files, steps, acceptance evidence, and blocked upstream prerequisites; it should not include PR 2-9 implementation tasks.
- **Plan decisions:** resolve the job/step anchor; classify tracked baselines and generated reports; list exact new names and paths; identify the preflight evidence needed for baseline approval; and encode negative, success, artifact, and unit-test checks.
- **Readiness:** `READY to proceed to Plan` for scope and dependency reconciliation; `BLOCKED for implementation` until upstream disposition and baseline/CI preflight decisions are available.
- **Do not proceed to implementation, test implementation, branch, commit, push, PR, or CI edit under this research alone.**

**Host git state at this research pass:** initial status was `main...origin/main [ahead 7]` with one pre-existing untracked report, `docs/research/wasm-pr1-wx-smoke-research-2026-12-04.md`, and no tracked planning-host diff. The final status snapshot contains this pass's new report `docs/research/wasm-pr1-research-scope-2026-12-04.md`, plus two tracked modifications that appeared during the pass (`.github/workflows/development-orchestration.md` and newline-only `docs/research/README.md`) and additional untracked reports that appeared during the pass, including the baseline and wx-smoke reports named above. The tracked planning-host diff is 2 files, 5 insertions and 4 deletions; no source, plan, test, or CI file was edited by this pass.

**Elapsed and attempts:** approximately 7 minutes elapsed at final verification; 0 unsuccessful focused attempts; 0 implementation decompositions. The 30-minute incomplete-work stop was not reached.

## Sources

- `docs/plans/wasm-upstream-pr-1-wx-smoke.md` — proposed PR 1 scope, policy, merge gate; status line and 2026-12-03-era context.
- `docs/plans/wasm-upstream-phase-1.md` — Phase 1 ordered stack, exclusions, preconditions, gates, and stop conditions; revised 2026-12-03.
- `docs/plans/wasm-upstream-integration-pr-tracker.md` — PR sequence, estimates, phase counts, approval gates, stop conditions; as of 2026-12-03.
- `docs/plans/wasm-upstream-integration-progress-plan.md` — progress-tracker assumptions and reconciliation; no implementation authorization.
- `.github/skills/ucb-logo-build-deploy/references/upstream-roadmap.md` — host topology, Phase 1 rules, priority sequence, and stop policy.
- `ucblogo-code/.github/workflows/ci.yaml` — direct observation of current CI job and artifact setup.
- `ucblogo-code/tests/` — direct observation of existing suite and no `native/` directory.
- `.github/workflows/development-orchestration.md` — staged-workflow and research handoff policy.
- `docs/research/README.md` — required research findings format.
