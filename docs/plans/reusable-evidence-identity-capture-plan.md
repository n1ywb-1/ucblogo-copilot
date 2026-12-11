# Plan: Reusable Host-Only Evidence Identity Capture

> **Status:** Planning artifact for ECR 54. Research is approved; implementation,
> commits, pushes, PRs, issue mutations, and NCR 43 closure remain unauthorized
> until the required readiness gate is satisfied.

## Canonical Task Preflight Card

```text
Task Preflight Card
- Repository identity: n1ywb-1/ucblogo-copilot
- Repository path: /home/jeff/ucblogo-copilot
- Worktree path: /home/jeff/ucblogo-copilot
- Branch: main
- Exact base SHA: 76988973ada163d6da296d3fce92ba6f286bfe2f
- Dirty state: live worktree is untracked for this Plan artifact, plus
  .worktrees/ and gerrit-mcp-server/; submodule and host gitlink relationship
  must be rechecked before implementation
- Target artifacts: docs/plans/reusable-evidence-identity-capture-plan.md
- Allowed files: this Plan artifact only
- Excluded/protected files: ucblogo-code/**, scripts/**,
  docs/templates/**, docs/workflow-runs/**, docs/qa-result-log.md,
  docs/plans/pure-logo-unit-test-grader-test-plan-draft.md,
  .github/copilot-instructions.md, GitHub issue/label/comment mutation,
  implementation source/build/fixtures/commits/pushes/PRs/merges/
  deployment/NCR closure
- Edit permission: this Plan may be created and revised
- Commit permission: NONE
- Push permission: NONE
- PR permission: NONE
- Required skills/instructions: python-development, safe-bash-ucblogo,
  PEP 8 baseline, prose formatting, development orchestration
- Current task/stage/revision: Plan / ECR 54 / 76988973
- Verification evidence: live ECR 54, NCR 43, tagged Research report,
  repository Python tooling, and Git identity
```

## Canonical Scope Guard Card

```text
Scope Guard Card
- Active scope: implementation-ready host-only evidence capture Plan
- Active/historical evidence: live ECR 54 and
  docs/research/reusable-evidence-identity-capture-2026-12-11.md;
  prior plans inform but do not authorize work
- Allowed files: docs/plans/reusable-evidence-identity-capture-plan.md
- Excluded files: implementation source, tests, templates, Test Plan,
  workflow records, submodule, GitHub mutation, and git history
- Protected files/hunks: historical evidence, NCR/ECR records,
  .github/copilot-instructions.md, ucblogo-code/**, unrelated hunks
- Stop conditions: ambiguity, scope drift, outside-workspace operation,
  protected-hunk change, revision mismatch, or unapproved edit
- Human approval boundaries: Plan and implementation are separate gates
- Expected staged-diff shape: no staged diff for this Plan-stage gate; Plan
  file is currently untracked
```

## Canonical Evidence Identity Card

```text
Evidence Identity Card
- Repository identity: n1ywb-1/ucblogo-copilot
- Worktree: /home/jeff/ucblogo-copilot
- Branch: main
- Exact artifact or commit/hash: this Plan artifact. Its exact byte identity
  is self-referential and is not stored inside the document; capture the
  SHA-256 of the final file in the separate QA Evidence Identity record.
- Target scope: Plan stage and implementation-ready P0-P7 map
- Target revision: 76988973ada163d6da296d3fce92ba6f286bfe2f
- Commands/results: `git status --short --branch`; `git ls-files --error-unmatch`
  (untracked); `git diff --cached --name-status` and `git diff --name-status`
  (no staged diff); `sha256sum` (exact byte hash recorded in the separate
  QA Evidence Identity record)
- Checker/role: Development Lead; independent Development QA
- Verdict: Pending independent QA
- Approval state: Plan Pending; implementation Pending
- Linked NCR or N/A: NCR 43; no new NCR/N/A
- Timestamp: 2026-12-11 UTC
```

## Objective

Add the smallest reusable host-only evidence capture without changing UCBLogo
source, the existing Logo grader, or runtime behavior.

Implementation deliverables:

1. `docs/templates/evidence-identity-card.md`
2. `scripts/captureevidence.py`
3. `scripts/testcaptureevidence.py`
4. Approved refreshes of the existing Pure-Logo Test Plan and workflow record

Optional CI wiring is not required unless existing Python discovery does not
cover the new files. Existing Python CI already discovers `scripts/test*.py`
and strict-mypy checks tracked host Python files.

## Resolved Implementation Decisions

- Use Python 3.12 and the standard library only.
- Invoke Git with argument arrays and `subprocess.run(..., shell=False)`.
- Never fetch, clone, authenticate, configure, build, run tests, execute shell,
  mutate Git, or mutate source-repository files.
- Require the exact repository identity and worktree path.
- Emit canonical JSON to stdout by default.
- Optionally derive Markdown from the same captured data.
- Atomically write an explicit snapshot without overwriting an existing file.
- Hash source artifacts, configure evidence, binaries, reports, and snapshots
  by bytes using SHA-256. Git object IDs do not replace byte hashes.
- Return `PASS` only for complete exact clean/matching applicable identity.
- Return `FAIL` for a behavior disagreement after complete exact capture.
- Return `BLOCKED` for dirty/missing/mismatched/stale/ambiguous identity,
  malformed timestamps, missing required evidence, or unresolved approval.
- Preserve append-only supersession semantics; no stale PASS survives a changed
  target or revision.
- Treat ahead/behind as optional diagnostic data only from already-fetched
  tracking refs; never fetch to create it.

## Scope Boundaries

Excluded:

- `ucblogo-code/**` source, C, Makefile, fixtures, builds, branches, commits,
  push, PR, merge, deployment, upstream publication, and NCR closure
- Existing Logo grader and Pure-Logo timeout/watchdog semantics
- Historical evidence rewrites
- Shell, network, configure, build, test, and Git mutation in the capture tool

Historical entries remain intact. Corrections append and reference the earlier
result instead of rewriting it.

## Parallel Implementation Map

### P0 - Contract and Fixture Baseline

- Serial prerequisite.
- Files: `scripts/captureevidence.py` and
  `scripts/testcaptureevidence.py`, contract only.
- Inputs: this Plan, tagged Research, PEP 8, existing Python CI.
- Output: exact CLI, JSON keys, verdict rules, required fields, timestamp
  format, and fixture inventory.
- Focused check: contract review, PEP 8, strict mypy.
- Worker: proposes the P0 contract and fixture inventory.
- Reviewer: sole tracked-file edit gateway.
- Commit owner: integration lead.
- Independent QA: checks the exact packet revision.

### P1 - Markdown Template

- Parallel after P0.
- Files: `docs/templates/evidence-identity-card.md`.
- Dependencies: P0.
- Output: canonical required/optional fields and verdict semantics.
- Focused check: field coverage and placeholder rejection.
- Worker: proposes the template; Reviewer applies it.
- Commit owner: integration lead.
- Independent QA: fresh QA checks the exact template revision.

### P2 - Host and Submodule Identity

- Serial after P0.
- Files: `scripts/captureevidence.py` and
  `scripts/testcaptureevidence.py`.
- Output: repository/worktree/branch/status, host and index gitlinks,
  submodule presence/HEAD/status/branch, and mismatch dispositions.
- Focused check: clean, dirty, missing, mismatch, and detached-HEAD fixtures.
- Serial-only reason: P2 establishes identity used by P3/P4.
- Worker: proposes P2 patches; Reviewer applies only that packet.
- Commit owner: integration lead.
- Independent QA: fresh QA checks the exact P2 revision.

### P3 - Artifact, Configure, Binary, and Report Identity

- Serial after P2.
- Files: the same script and test files.
- Dependencies: P0 and P2.
- Output: byte SHA-256, sizes, configure/binary/report fields, stale-target
  validation, and verdict logic.
- Focused check: missing, zero-byte, CRLF, binary, invalid UTF-8, symlink,
  directory, unreadable, stale, and configure-evidence cases.
- Serial-only reason: P3 extends P2 in the same files.
- Worker: proposes P3 patches; Reviewer applies only that packet.
- Commit owner: integration lead.
- Independent QA: fresh QA checks the exact P3 revision.

### P4 - CLI and Output

- Serial after P3.
- Files: the same script and test files.
- Dependencies: P0, P2, and P3.
- Output: argparse, JSON, Markdown, fixed timestamps, sorting, atomic output,
  no-overwrite behavior, and final target revalidation.
- Focused check: determinism, repeat capture, duplicate destination, and no
  shell/network/Git/configure/build/test behavior.
- Serial-only reason: P4 completes the coherent script/test packet.
- Worker: proposes P4 patches; Reviewer applies only that packet.
- Commit owner: integration lead.
- Independent QA: fresh QA checks the exact P4 revision.

### P5 - Test Plan and Workflow Refresh

- Parallel branch after P4.
- Files:
  `docs/plans/pure-logo-unit-test-grader-test-plan-draft.md` and append-only
  `docs/workflow-runs/PURE-LOGO-GRADER-2026-12-09.md`.
- Dependencies: P4 exact contract and final revision.
- Output: exact live identities, test matrix, live disposition, and superseding
  H3 entry without rewriting historical entries.
- Focused check: H3/Markdown validation and stale-artifact/scoping checks.
- P5 refreshes evidence only after the separate Test Plan stage and
  implementation have completed. It does not replace the pre-implementation
  Test Plan or its human approval.
- Worker: proposes post-implementation refreshes; Reviewer applies exact
  revisions.
- Commit owner: integration lead.
- Independent QA: fresh QA checks the exact refresh revisions.

### P6 - Optional CI Wiring

- Parallel branch after P4; independent of P5.
- Files: `.github/workflows/python-tooling.yaml`, only if explicitly approved.
- Default readiness: `N/A`, because existing discovery and strict mypy already
  cover the new Python files.
- If the N/A decision changes, Worker proposes the minimal CI patch and
  Reviewer applies it; Commit owner remains the integration lead.
- Independent QA checks the exact CI revision.

### P7 - Integration and Reduction

- Serial after P1-P6.
- Dependencies: P1-P6 complete.
- Output: exact cumulative staged diff, final revision, review/QA evidence,
  and residual risks.
- Serial-only reason: one cumulative diff, staged review, and aggregate QA
  cannot safely parallelize.
- Commit owner/integration owner: integration lead.
- Independent staged-diff reviewer: a fresh reviewer that did not apply the
  packet edits.
- Aggregate QA: one final checker verifies the exact cumulative revision,
  artifact, tests, gateway evidence, and residual risks.

## Dependency Graph and Critical Path

```text
Plan/Test Plan/ecr-ready/human implementation approval
  -> P0
P0 -> P1
P0 -> P2 -> P3 -> P4
P4 -> P5
P4 -> P6 (optional)
P1 + P4 + P5 + P6/N/A -> P7
```

Critical path: `P0 -> P2 -> P3 -> P4 -> P5 -> P7`.

## Acceptance Criteria

1. The template covers every canonical identity field and applicable
   configure/binary/report field.
2. Clean matching temporary fixtures emit exact 40-character Git SHAs and
   64-character SHA-256 values.
3. Dirty/missing/mismatched/stale/malformed cases emit deterministic
   `BLOCKED` or reasoned `FAIL`.
4. SHA-256 matches independent bytes for ASCII, CRLF, binary, and zero-byte
   fixtures.
5. JSON and fixed timestamps are repeatable under deterministic input.
6. Explicit output never overwrites, leaves no temporary file, and fails closed
   for duplicate destinations.
7. The script performs no shell, network, Git mutation,
   configure/build/test behavior.
8. Strict mypy and host `test*.py` unittest discovery pass in Python 3.12.
9. The existing Logo grader suite remains unchanged and passes.
10. Live evidence rechecks HEAD, index gitlink, submodule HEAD/status, target
    hashes, and applicable binary/report identity.
11. No task-created tracked or untracked change exists outside the approved
    implementation file set.

## Rollback

Rollback is commit/range scoped. Revert only task-owned commits and append a
superseding workflow correction rather than rewriting earlier evidence.

Do not alter `ucblogo-code`, reset the submodule, fetch, push, or affect peer
work. Reopen the affected gate after an escaped defect or stale identity.

## ECR 54 Readiness Gate

Implementation is authorized only after:

1. This Plan receives independent QA PASS and explicit human Plan approval.
2. A separate Test Plan receives independent QA PASS and human approval.
3. Human implementation approval is `Approved`, ECR state is `Ready`,
   `ecr-ready` replaces `ecr-blocked`, and no conflicting readiness label remains.
4. Fresh independent review passes exact worktree, host/index/submodule,
   target, and submodule-cleanliness identity.
5. Aggregate QA passes exact final revision, artifact, and staged diff.
6. Push, PR, merge, deployment, and NCR 43 closure remain separately authorized
   or denied.

## Live Baseline

- Host HEAD and Plan target:
  `76988973ada163d6da296d3fce92ba6f286bfe2f`
- Host branch: `main`
- Live host status: untracked Plan artifact,
  `.worktrees/`, and `gerrit-mcp-server/`
- Live staged diff: none
- Prior 2026-12-11 mismatch evidence is historical and must not be normalized
  into this live Plan baseline.

## Upstream Maintainer Brief

- Adds reusable evidence capture without changing Logo behavior or grading.
- Produces exact auditable repository, submodule, configure, binary, report,
  hash, and timestamp identity.
- Limits implementation to a Markdown template, Python tool/tests, and optional
  host CI/document refreshes.
- Preserves compatibility through read-only behavior, existing CI, append-only
  records, and no `ucblogo-code` or grader changes.
- Residual risk is platform and retention edge handling, bounded by Linux unit
  fixtures and fail-closed mismatch/staleness rules.
