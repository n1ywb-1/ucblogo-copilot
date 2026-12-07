# Session Retrospective: Corrective Action Pilot and ECR Intake

## Scope

This retrospective covers the host-only `n1ywb-1/ucblogo-copilot` policy,
automation, review, and issue-intake work completed during the continuation
session on 2026-12-06 through 2026-12-07. It does not claim source-repository
changes in `n1ywb-1/ucblogo-code`, deployment, scheduler enablement, or human
acceptance of an open Andon.

## Outcome

Completed:

- TDD became the default workflow, with reviewer-gated edits and the legacy
  iterative workflow removed through merged PRs
  [#1](https://github.com/n1ywb-1/ucblogo-copilot/pull/1) through
  [#7](https://github.com/n1ywb-1/ucblogo-copilot/pull/7).
- Later host policy added task preflight, correction/retry discipline, scope
  protection, revision-bound evidence, QA handoff, and the cloud trigger
  through merged PRs
  [#8](https://github.com/n1ywb-1/ucblogo-copilot/pull/8),
  [#9](https://github.com/n1ywb-1/ucblogo-copilot/pull/9),
  [#10](https://github.com/n1ywb-1/ucblogo-copilot/pull/10),
  [#12](https://github.com/n1ywb-1/ucblogo-copilot/pull/12),
  [#13](https://github.com/n1ywb-1/ucblogo-copilot/pull/13), and
  [#15](https://github.com/n1ywb-1/ucblogo-copilot/pull/15).
- Forward NCR authority moved to canonical GitHub issues in
  [#24](https://github.com/n1ywb-1/ucblogo-copilot/pull/24). The consolidated
  Markdown register and its validator scripts were removed from `main`.
- The manual-only Corrective Action Pilot was registered by
  [#16](https://github.com/n1ywb-1/ucblogo-copilot/pull/16).
- The retired/unaccepted model configuration was replaced through
  [#29](https://github.com/n1ywb-1/ucblogo-copilot/pull/29) and
  [#30](https://github.com/n1ywb-1/ucblogo-copilot/pull/30). The live pilot uses
  `gpt-6-luna`.
- Exact-SHA checkout, credential-free agent preflight, required canonical NCR
  input, structured queue counting, and terminal `noop` behavior were repaired
  in [#33](https://github.com/n1ywb-1/ucblogo-copilot/pull/33).
- The feature-ref run
  [47748200933](https://github.com/n1ywb-1/ucblogo-copilot/actions/runs/47748200933)
  passed all jobs with no PR or issue output.
- The registered-main run
  [47749348158](https://github.com/n1ywb-1/ucblogo-copilot/actions/runs/47749348158)
  passed all five jobs at exact SHA
  `79d9da9a31ea022e02036bbdbf2ab6444e0de0d8`, emitted one terminal `noop`,
  and created no PR or issue. The audit reported zero workflow errors.
- The Engineering Change Request intake contract, issue form, QA gate, Code
  Review gate, labels, deviations, and repository boundary landed in
  [#25](https://github.com/n1ywb-1/ucblogo-copilot/pull/25). The `ecr`,
  `ecr-ready`, and `ecr-blocked` labels exist.
- The automatic pilot failure issue
  [#27](https://github.com/n1ywb-1/ucblogo-copilot/issues/27) was closed after
  the corrected registered-main run.

Not completed:

- No scheduled corrective-action runner or queue scheduler is enabled.
- No autonomous cloud ECR implementer exists yet.
- No ECR implementation against `ucblogo-code` is authorized or performed.
- The open canonical NCRs have not all been corrected or human-approved.
- The current active checkout still has a private, unrelated local commit
  that is not part of `origin/main`.

## Repository State

Snapshot at `2026-12-07T04:50:12Z`:

- `origin/main`:
  `3534053556be434cc83e19566088c6590357d8dc`
- Active checkout branch: `main`
- Active checkout `HEAD`:
  `f5df9177090b1145ae3f27eafd2a233803926df4`
- Active checkout versus origin: 1 commit ahead, 46 commits behind.
- Active checkout status: no staged, unstaged, or untracked files.
- The local-only `f5df917` commit is `Cross-link wasm upstream integration
  tracker`; it was not pushed, rebased, rewritten, or merged during this
  continuation.
- The merged PR25 and PR33 worktrees are clean at their branch heads.
- A superseded `PR0017-ecr-workflow` worktree remains behind `origin/main`
  with six modified policy files, untracked issue templates, and an untracked
  ECR plan. It was not used for integration and was not discarded.
- No open pull requests remained in the host repository at the snapshot.

Unsaved editor-buffer state is unknown. The Git status does not prove whether
VS Code contains unsaved buffers.

## QA and Review

Evidence completed:

- Strict `gh aw compile corrective-action-pilot --strict --shellcheck` passed
  for PR16, PR29/PR30 model changes, and PR33.
- Focused `retrocheck` unit testing passed 15 tests during the NCR issue
  migration, and strict mypy passed for the two edited `retrocheck` Python
  files.
- The ECR issue form parsed successfully with `yq`; all 14 field IDs were
  unique, stale lifecycle terms were absent, and whitespace checks passed.
- The feature-ref pilot run
  [47748200933](https://github.com/n1ywb-1/ucblogo-copilot/actions/runs/47748200933)
  and registered-main run
  [47749348158](https://github.com/n1ywb-1/ucblogo-copilot/actions/runs/47749348158)
  both completed successfully with zero workflow errors and no write output.
- The successful registered-main run still has a resource-efficiency warning:
  it used approximately 468k tokens for a narrow no-change health check.

Official Development QA and Development Reviewer agents were not invoked for
the late PR24, PR25, PR29, PR30, or PR33 revisions. Owner spot-checks, strict
compile, and workflow runs are evidence, not substitutes for those named
roles. No human final-acceptance record exists for this retrospective.

Repository-wide checks that remain red:

- Cloud Corrective Action Trigger checks require PR retrospective/N-A
  evidence and currently stop on unresolved `BLOCKED_ANDON` NCR
  `NCR-2026-12-06-020`.
- Strict Mypy fails on host `tests/native/test_wx_smoke.py` because `PIL` and
  submodule-provided `wx_smoke` cannot be imported by that job. This is now
  tracked by canonical NCR
  [#35](https://github.com/n1ywb-1/ucblogo-copilot/issues/35).

## Defects and Decisions

### Pilot model and runtime

- **Observed:** `router/economy` was retired. `mai-code-2-flash` appeared in
  the provider inventory but was rejected for the pilot's 49-tool request
  with "no model endpoints available given user constraints."
- **Resolution status:** Resolved for the manual pilot.
- **Work toward resolution:** PR29 switched the declared model; PR30 selected
  the documented fallback `gpt-6-luna`; the registered-main smoke run passed
  all five jobs.

### Exact-SHA preflight and credential boundary

- **Observed:** The agent prompt required authenticated `git fetch` and
  `git checkout` after credentials had intentionally been removed.
- **Resolution status:** Resolved for the manual pilot.
- **Work toward resolution:** PR33 moved checkout to the trusted workflow step,
  limited the agent to local read-only SHA/ancestry checks, required a
  canonical NCR issue, fixed structured queue counting, and added a terminal
  `noop` for verified no-change health checks. Exact feature-ref and main runs
  passed.

### NCR input and closure

- **Observed:** The dispatch field said the NCR number was optional while the
  prompt rejected a blank value.
- **Resolution status:** Fixed pending human approval.
- **Work toward resolution:** Canonical NCR
  [#32](https://github.com/n1ywb-1/ucblogo-copilot/issues/32) records the
  defect and exact repairs. It is `FIXED_PENDING_VERIFY`; human approval is
  pending and the issue remains open.

### ECR lifecycle consistency

- **Observed:** The ECR form and draft lifecycle plan used different state
  names, and the required existing-evidence field was missing from the form.
- **Resolution status:** Resolved in the merged ECR contract.
- **Work toward resolution:** PR25 aligns the form, lifecycle, QA gate, Code
  Review gate, readiness labels, and existing-evidence field. YAML parsing and
  unique-ID checks passed.

### Open source-product defect

- **Observed:** NCR
  [#34](https://github.com/n1ywb-1/ucblogo-copilot/issues/34) reports that the
  `jrincayc/ucblogo-code#291` grader can ignore a malformed failed record and
  pass CI.
- **Resolution status:** Pending / `BLOCKED_ANDON`.
- **Work toward resolution:** Exact base/head, failing probe, CI run, allowed
  source scope, target checks, and owner are recorded in the issue. No
  `ucblogo-code` mutation was performed by the host session.

### Host strict-mypy baseline

- **Observed:** Strict Mypy includes a host test whose Pillow and submodule
  imports are unavailable in the host-only job.
- **Resolution status:** Pending / `BLOCKED_ANDON`.
- **Work toward resolution:** Canonical NCR
  [#35](https://github.com/n1ywb-1/ucblogo-copilot/issues/35) records the exact
  job failure, allowed host-only correction boundary, and target checks.

## NCR and Andon Coverage

Forward defects now use canonical GitHub issues. The session created or updated
NCRs #32 and #35 and linked the generated failure issue #27.

The successful pilot smoke does not clear an Andon. NCR #32 remains
`FIXED_PENDING_VERIFY` with human approval pending. NCR #35 remains
`BLOCKED_ANDON`. NCR #34 also remains `BLOCKED_ANDON` for the source-project
defect. Older `ncr`-labeled issues #19, #20, #21, and #23 remain open and use
legacy body/title shapes; they were not silently relabeled or rewritten.

## Historical Scope

Earlier QA logs, reports, plans, and retrospectives were not retroactively
relabeled. PR24 removed the consolidated forward register and pointed policy at
GitHub issues. The ECR and pilot changes are forward policy additions; neither
edits `ucblogo-code` nor claims upstream approval.

## Next State

1. Human maintainer reviews and explicitly approves or rejects closure of NCR
   #32.
2. A future host-only corrective packet addresses NCR #35, with focused strict
   mypy reproduction and fresh QA/review evidence.
3. The owner of `jrincayc/ucblogo-code#291` addresses NCR #34 through the
   normal source-repository review/edit process.
4. After a successful manual pilot, add the separately reviewed scheduler PR;
   keep scheduling disabled until explicit enablement approval.
5. Add the future cloud ECR implementer as a separate execution plane,
   preserving the current rule that CA coordination does not directly edit
   `ucblogo-code`.
6. Rebase or otherwise reconcile the active checkout's private `f5df917`
   tracker commit before that local work is pushed. Do not merge, rebase, or
   overwrite it from this report.

<!-- Co-authored by GitHub Copilot (MAI Code 2; reasoning-effort setting unavailable). Scope: session retrospective. Measured continuation interval: 3h26m57s (2026-12-07T01:23:15Z to 2026-12-07T04:50:12Z). Energy (kWh) and CO2 unavailable: no measured data or defensible estimation inputs. -->
