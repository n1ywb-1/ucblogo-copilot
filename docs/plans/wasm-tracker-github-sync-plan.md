# Plan: Synchronize the WASM Tracker with a GitHub Issue

> **Status:** Draft plan. It does not authorize implementation, workflow changes,
> issue or PR mutation, commits, pushes, releases, or deployments.
>
> **Scope:** Host-wrapper automation for the WASM upstream integration tracker.
> It excludes upstream source work, PR state changes, the frozen `wasm` branch,
> and any ordinary merge publication behavior.

## Canonical Task Preflight Card

- **Repository:** `n1ywb-1/ucblogo-copilot`
- **Worktree:** `/home/jeff/ucblogo-copilot`
- **Branch:** `copilot/evidence-identity-capture`
- **Host HEAD at plan drafting:** `4e84a72b28be368ac265b4aa7b142004661aa915`
- **Status snapshot:** `2026-12-11T15:14:50Z`; no staged tracked diff;
  `ucblogo-code` is modified; untracked paths are `.worktrees/`,
  `gerrit-mcp-server/`, and this Plan
- **Stage/revision:** Draft Plan; implementation not approved
- **Target artifact:** `docs/plans/wasm-tracker-github-sync-plan.md`
- **Allowed edit now:** this Plan artifact only
- **Edit/commit boundary:** no implementation edit or push; commit only after
  independent QA approval
- **Dirty-state boundary:** unrelated staged scripts, submodule changes,
  worktrees, and Python caches remain outside this Plan and its commit
- **Required skills/instructions:** UCB Logo Build And Deploy,
  Safe Bash for UCBLogo, Markdown prose formatting, and repository Markdown
  instruction
- **Commit/push/PR permissions:** commit none before QA approval; push none;
  issue/PR mutation none
- **Verification:** Markdown formatting and read-only diff review; no live
  issue, PR, workflow, branch, or upstream mutation
- **Verification commands/results:** `node scripts/format-whitespace.js --changed`
  reports no whitespace changes; `git diff --check` passes; the draft SHA-256
  is reported by the independent QA gate

## Canonical Scope Guard Card

- **Active evidence:** this Plan, the PR tracker, the issue-ready progress
  mirror, the integration plans, repository workflows, and live issue identity
- **Historical evidence:** prior QA reports and SHA-256 values; these remain
  evidence only and shall not authorize implementation or issue mutation
- **Allowed files:** this Plan plus later separately approved implementation
  packet files named in the Parallel Implementation Map
- **Excluded files:** `ucblogo-code/**`, upstream PR/source/branch state,
  generated Web/WASM artifacts, existing workflows outside the named
  synchronization workflow, issue/PR state before approval, and unrelated host
  worktree changes
- **Protected hunks:** existing workflow behavior outside
  `.github/workflows/sync-wasm-tracker.yaml`; live issue identity and body;
  tracker evidence and totals; frozen snapshot identity; `ucblogo-code/**`;
  and unrelated staged scripts or worktrees
- **Human boundaries:** final implementation approval, issue creation/identity,
  repository variable, branch protection, manual recovery, and canary push
  remain maintainer-owned
- **Commit/push/PR boundaries:** no commit or push in this Plan stage; no issue
  or PR mutation; implementation PR and live issue changes require separate
  approved actions
- **Stop conditions:** missing canonical issue, inconsistent mirror, ambiguous
  marker, stale SHA, stale live body, PR write access, or protected-hunk drift
- **Andon conditions:** revision/worktree mismatch, missing independent QA,
  unapproved staged hunks, or an unresolved NCR/Andon record
- **Expected staged-diff shape:** one draft Plan file in this Plan stage

## Canonical Evidence Identity Card

- **Repository:** `n1ywb-1/ucblogo-copilot`
- **Branch:** `copilot/evidence-identity-capture`
- **Host HEAD:** `4e84a72b28be368ac265b4aa7b142004661aa915`
- **Host worktree:** `/home/jeff/ucblogo-copilot`
- **Artifact:** `docs/plans/wasm-tracker-github-sync-plan.md`
- **Target scope:** Draft Plan only
- **Prior QA target SHA-256:** `fb930f64ef7067057f37cc3a47d4060556479e48d8e4e12a5d52e210294e6f27`
- **Prior QA target size:** `29605` bytes
- **Prior QA timestamp:** `2026-12-11T15:12:46Z`
- **Status snapshot:** `2026-12-11T15:14:50Z`; no staged tracked diff;
  modified `ucblogo-code`; untracked `.worktrees/`, `gerrit-mcp-server/`, and
  this Plan
- **Checker/role:** Development QA, read-only Plan gate
- **Verdict:** QA CHANGES REQUIRED
- **Current revision evidence:** the next independent QA gate shall compute and
  record the current SHA-256 and size; the prior SHA is historical evidence,
  not a self-referential artifact hash
- **Plan status:** Draft; no implementation approval
- **QA approval state:** Pending
- **NCR/Supersedes state:** No NCR or issue mutation; this Plan supersedes none

## Problem

Every committed and pushed update to
[the WASM upstream integration PR tracker](./wasm-upstream-integration-pr-tracker.md)
shall update the canonical GitHub issue that mirrors that tracker. The
synchronization must work for every contributor and merge, not rely on an
optional local Git hook, and must fail visibly when the document and issue
cannot be proven consistent.

A local post-push hook is not an adequate authority:

- it is optional and easy to bypass;
- it is not present on another contributor's checkout;
- it can depend on local credentials and network state;
- it does not run for GitHub-created merges;
- it cannot provide a repository-required status check.

The primary mechanism shall be a GitHub Actions workflow.

## Source of Truth and Mirror

The PR tracker is the repository source of truth:

- [WASM upstream integration PR tracker](./wasm-upstream-integration-pr-tracker.md)

The issue-ready mirror is:

- [WASM upstream integration progress issue body](./wasm-upstream-integration-progress.md)

The workflow shall also use:

- [WASM upstream integration plan](./wasm-upstream-integration.md)
- [WASM upstream integration phase 1 plan](./wasm-upstream-phase-1.md)
- [WASM upstream integration progress plan](./wasm-upstream-integration-progress-plan.md)
- [WASM upstream integration summary](./wasm-upstream-integration-summary.md)

The issue is a synchronized publication, not a separate source of truth.

## Maintainer Brief

- This is a host-wrapper-only automation. It does not touch upstream source,
  upstream PR state, or the frozen `wasm` branch.
- The GitHub issue is the published mirror of the PR tracker; the pushed
  repository commit remains the source of truth.
- A repository-required pull-request check prevents stale tracker/mirror content
  from reaching `main`.
- A trusted `main` push workflow performs exact-SHA synchronization with
  least-privilege issue-write access and read-back verification.
- Ambiguous issue identity, stale issue or mirror state, stale commits, and
  API/read-back failures stop and report rather than guess or create an
  alternate issue.

## Repository Issue Identity

No open or closed issue currently matched the tracker title or issue-body text
when checked by repository evidence. Implementation shall therefore begin with
an explicit bootstrapping gate:

1. A maintainer shall identify or create the canonical tracker issue.
2. The issue shall contain this exact marker in its body:

   `<!-- ucblogo-wasm-upstream-tracker-v1 -->`

3. The repository variable
   `WASM_UPSTREAM_TRACKER_ISSUE` shall contain the issue number.
4. The automation shall refuse to create or update an unmarked issue.
5. The automation shall fail explicitly if the variable is missing, is not a
   positive integer, or identifies an issue that does not contain the marker.

The workflow shall not guess from the issue title, existing body text, or
partial search results. It shall not create a replacement issue automatically.

The implementation gate shall require all of the following:

- exactly one open repository issue has the exact marker;
- no other open or closed issue has the exact marker;
- issue enumeration shall use the GitHub issues endpoint and exclude objects
  that are pull requests;
- the repository variable contains a positive decimal issue number with syntax
  `^[1-9][0-9]*$`;
- the issue number resolves to that single marked open issue;
- a closed, missing, duplicate, or ambiguous marked issue stops the workflow;
- an issue-number override shall equal the repository variable and the single
  marked open issue; no alternate issue identity is permitted.

The workflow shall fail closed for every identity mismatch. It shall not reopen
a closed issue or search for a similar title.

## Automation Architecture

### 1. Tracker validation on pull requests

Add a normal `pull_request` workflow check for changes to:

- `docs/plans/wasm-upstream-integration-pr-tracker.md`
- `docs/plans/wasm-upstream-integration-progress.md`
- the synchronization script
- the synchronization workflow

The check shall:

- use an ephemeral checkout and no issue-write permission;
- set top-level `permissions: {}` and grant only `contents: read` plus
  `issues: read` in this job;
- set `persist-credentials: false`;
- validate Markdown formatting;
- run a dedicated Python unit-test suite;
- verify that the tracker and progress mirror remain consistent by comparing
  status, as-of date, current master, merge base, overall progress, remaining
  points, phase totals, and PR registry;
- ignore synchronization marker source SHA/digest fields while comparing
  semantic mirror content;
- read the live issue only to verify exact marker uniqueness and issue identity;
- fail closed if the issue number is missing or if duplicate, closed, missing,
  or ambiguous marker identity is detected;
- verify every required source link and the exact issue marker;
- fail for missing evidence, stale PR state, stale point totals, or a stale
  issue mirror;
- emit a summary of which synchronization fields differ.

This check shall be a required status check for `main` before synchronization
work is enabled as an enforcement mechanism.

### 2. Post-push synchronization on `main`

Add a push-triggered workflow for `main` with path filters covering:

- the PR tracker;
- the issue-ready progress mirror;
- the synchronization script;
- the synchronization workflow.

The synchronization job shall:

- set top-level `permissions: {}` and grant only `contents: read` plus
  `issues: write` in this job;
- set `persist-credentials: false`;
- check out `github.sha` with `fetch-depth: 0`;
- reject a push unless `github.sha` exactly equals `github.event.after`, and
  require both values to match the regular 40-character lowercase hexadecimal
  commit form;
- run `git cat-file -e "${sha}^{commit}"` and verify
  `git rev-parse HEAD` equals the exact SHA;
- require `github.ref == refs/heads/main`, and fetch and verify the event SHA
  is the current `origin/main` HEAD before mutation;
- skip stale-event issue mutation and emit an explicit stale-run summary when
  the event SHA is no longer `origin/main`; the latest push shall perform the
  synchronization;
- run the same read-only validator used by pull requests;
- verify the issue number and marker;
- read the issue body;
- render or copy the exact mirror document;
- attach the exact synchronization marker defined below;
- compare the candidate body with the current issue body;
- skip the API update when the body is already exact;
- re-read the issue immediately before mutation;
- fail if the live body changed after the initial read;
- re-fetch `origin/main` immediately before the issue PATCH and require
  `github.sha == git rev-parse origin/main`; if `main` changed, skip mutation
  and report a stale push race;
- perform the final mutation sequence without intervening mutation operations:
  1. fetch and verify `origin/main == github.sha`;
  2. immediately re-read the live issue;
  3. verify that live body equals the validated pre-PATCH baseline;
  4. validate the candidate body and marker identity;
  5. PATCH the issue;
- update the issue body only after the final sequence succeeds and the candidate
  differs;
- use no external credential or token other than `GITHUB_TOKEN`;
- read the issue again and verify the final body exactly.

The push workflow shall not run for pull requests or untrusted fork branches.

### 3. Manual recovery

Add `workflow_dispatch` recovery with explicit inputs for:

- required `target_sha` input containing exactly 40 lowercase hexadecimal
  characters;
- issue number override or repository variable default;
- dry-run;

Manual recovery shall:

- require explicit maintainer input;
- run in a protected environment with maintainer approval;
- require a 40-character lowercase hexadecimal exact target SHA input;
- check out that exact target SHA with `fetch-depth: 0`;
- set `persist-credentials: false`;
- run `git cat-file -e "${sha}^{commit}"`;
- verify `git rev-parse HEAD` equals the target SHA;
- require a fresh `git fetch origin main` and
  `git rev-parse origin/main` equals the target SHA before any mutation;
- require `git merge-base --is-ancestor "${sha}" origin/main`;
- require the target SHA to equal `origin/main` HEAD for every mutation;
- reject fork targets, alternate issue numbers, and unstated override values;
- use the same marker and consistency checks;
- support dry-run output before mutation;
- record the target SHA, source digest, issue number, and result in the job
  summary;
- never use `pull_request_target`.

## Least-Privilege GitHub Configuration

The workflow shall use only:

- top-level `permissions: {}`;
- `contents: read`;
- `issues: read` in the pull-request validation job;
- `issues: write` only in the synchronization job;
- no `pull_request_target`;
- no external secrets;
- the ephemeral `GITHUB_TOKEN`;
- pinned third-party actions and pinned action commit SHAs;

The pull-request validation job shall omit `issues: write`. The synchronization
job shall run only on trusted `main` pushes and protected manual recovery.
Every checkout shall set `persist-credentials: false`. Third-party actions shall
be pinned to full commit SHAs and reviewed by the exact action/version policy.

## Deterministic Synchronization Script

Implement a standard-library Python helper with focused unit tests.

The helper shall provide separate operations:

1. `validate`:
   - validates both Markdown source files;
   - validates the issue marker;
   - reconciles tracker totals;
   - compares synchronized summary fields;
   - performs no network or issue mutation.
2. `render`:
   - reads the exact progress mirror;
   - adds the synchronization marker;
   - returns a deterministic issue body.
3. `verify`:
   - compares candidate and live issue bodies;
   - verifies marker and source identity;
   - performs no mutation.
4. `update`:
   - updates the issue only after validation and render succeed;
   - reads back the issue after update;
   - fails if read-back differs.

The GitHub API calls shall use `gh` or `actions/github-script`; the helper shall
not contain a custom credential transport or embed a token.

The script shall accept explicit paths and issue data through arguments or
environment variables, not interpolation into shell commands.

## Deterministic Issue Body

The progress mirror shall be UTF-8, contain no CR characters, and end with
exactly one LF newline.
It shall not contain the exact issue identity marker or synchronization marker;
the renderer shall add exactly one of each marker to the candidate issue body.

The exact issue identity marker shall be:

`<!-- ucblogo-wasm-upstream-tracker-v1 -->`

The synchronization marker shall be exactly:

`<!-- ucblogo-wasm-upstream-tracker-v1 source_sha="<40 hex>" tracker_sha256="<64 hex>" mirror_sha256="<64 hex>" -->`

The candidate issue body shall be:

1. the exact progress-mirror text, including its final newline;
2. the exact issue identity marker line;
3. the synchronization marker line;
4. one LF newline after the synchronization marker.

The renderer shall produce no additional blank lines or footer text. The
tracker and mirror SHA-256 values shall be computed over the exact checked-out
UTF-8 file bytes. The source SHA shall be the exact 40-character event or
dispatch commit SHA.

The canonical marker body shall remain distinct from the exact-marker
identity check. A workflow shall reject duplicate synchronization markers,
unknown field formats, or a source SHA that is not 40-character lowercase
hexadecimal. The candidate shall preserve exactly one exact issue identity
marker line and exactly one synchronization marker line. Identity matching
shall use a complete line match, not a substring match inside the longer
synchronization marker.

## Consistency Rules

The validator shall establish at least:

- PR tracker and progress mirror exist;
- checked and unchecked task counts reconcile with Fibonacci totals;
- status, as-of date, current master, merge base, overall progress, remaining
  points, and PR registry agree across both files;
- every live upstream PR reference is recorded consistently;
- merged PRs are not marked merged without fresh merge evidence;
- open PRs are not marked complete;
- draft/ready/restacked status is not inferred from passing CI alone;
- every tracker update with a push has a source SHA in the synchronization
  marker;
- the issue marker is unique and non-ambiguous.

The issue body may be published as the progress mirror plus synchronization
metadata. It shall not silently contain a different status than the pushed
tracker.

## Concurrency and Ordering

Set workflow concurrency to:

- a single named synchronization group;
- `cancel-in-progress: false`;

Concurrency prevents simultaneous issue writes, but it does not prove that an
older run was the latest push. The workflow shall therefore combine
serialization with an exact stale-SHA guard against `origin/main`.

An older event run shall succeed with no mutation and record that it is stale.
The latest event run shall be the one that sees its SHA equal `origin/main`
and performs the synchronized update. Repeated push testing shall include
out-of-order completion, stale runs, and final-head verification.

## Failure Handling

The workflow shall fail rather than guess when:

- the issue variable or issue is missing;
- the issue marker is missing or duplicated;
- the tracker and issue mirror differ;
- totals or live PR states cannot be reconciled;
- the pushed SHA or source digest is inconsistent;
- the issue update API fails;
- read-back verification fails;
- no push event is associated with the exact source commit.

Failures shall:

- remain visible as required workflow status;
- include an explicit blocker and exact next action;
- write the exact expected and observed synchronization fields to the job
  summary;
- create no generic issue, comment, or fallback update that could hide a
  synchronization defect.

## Rollback and Containment

If synchronization updates the wrong body or produces a read-back mismatch:

1. Stop the workflow and disable the synchronization workflow or required
   status from accepting a new run.
2. Preserve the failed run logs, live issue body, candidate body, source SHA,
   and both file digests.
3. Restore the issue only by a separate maintainer-approved operation using
   the last verified progress mirror and exact synchronization marker.
4. Revert the workflow or validator commit rather than creating a compensating
   issue or rerunning with a different issue identity.
5. Re-run read-only validation and the disposable-repository tests before
   reenabling push synchronization.

An issue update with a mismatched read-back shall never be recorded as success.
The workflow shall not automatically retry an identity mismatch or stale
read-back race.

## Local Hook Boundary

No local post-push hook shall be required or treated as authoritative.

A local hook may optionally provide:

- a warning;
- a pre-push formatting check;
- a reminder to run the validator;

It shall not update the GitHub issue and shall not be a required dependency.

## Parallel Implementation Map

The implementation shall use bounded, serial dependencies where integration
authority requires one owner to apply them.

| ID | Exact packet operation | Allowed file/hunk | Depends on | Owner | Ready check / output |
| --- | --- | --- | --- | --- | --- |
| S0.1 | Reconcile tracker and mirror status/master/merge-base fields | Header and summary tables in both tracker and progress mirror | `docs/plans/wasm-tracker-github-sync-reconciliation-approval.md` naming exact maintainer, approving revision, tracker/mirror SHA-256 values, and timestamp | Maintainer | Exact fields agree; reconcile commit |
| S0.2 | Reconcile task totals, phase totals, and PR registry | Checklist and summary sections in both tracker and progress mirror | S0.1 | Maintainer | Totals and PR states agree; reconcile commit |
| S0.3 | Verify progress mirror has no exact identity or sync marker | Complete progress mirror file | S0.2 | Development Worker | Read-only validator succeeds |
| S1.1 | Add command-line and input validation contract | `scripts/sync-wasm-tracker.py`: argument/env parsing only | S0.3 | Development Worker | Unit tests cover valid/invalid inputs |
| S1.2 | Add tracker/mirror consistency validation | `scripts/sync-wasm-tracker.py`: validate function and extracted field parser | S1.1 | Development Worker | Unit tests cover totals, states, and stale evidence |
| S1.3 | Add deterministic candidate rendering | `scripts/sync-wasm-tracker.py`: render function and marker format | S1.2 | Development Worker | Unit tests cover exact body bytes and marker counts |
| S1.4 | Add live issue verify/read-back/update adapter | `scripts/sync-wasm-tracker.py`: issue identity and API operations | S1.3 | Development Worker | Mock tests prove no mutation on validation/race failure |
| S2 | Add focused unit tests and fixtures | `scripts/test-sync-wasm-tracker.py`; `tests/fixtures/wasm-tracker-sync/{valid,invalid,race,api,issue}/` exact files listed in the Test Plan | S1.1-S1.4 interface freeze | Development Worker | Red/green suite and no live issue mutation |
| S3.1 | Add pull-request read-only validation job | `.github/workflows/sync-wasm-tracker.yaml`: PR trigger and read-only job | S1.4 and S2 test contract | Development Worker | Required-status canary proves no write permission |
| S3.2 | Add trusted push synchronization job | `.github/workflows/sync-wasm-tracker.yaml`: push trigger, exact-SHA check, stale guard, issue write job | S1.4 and S2 test contract | Development Worker | Dry-run and mock tests prove exact SHA/read-back behavior |
| S4 | Establish canonical marked issue and repository variable | Issue body plus repository variable `WASM_UPSTREAM_TRACKER_ISSUE` | Maintainer approval and S0.3 | Maintainer | Exactly one open exact marker; variable and issue agree |
| S5 | Add required status and protected environment | GitHub branch/repository settings | S2, S3.1, S3.2, S4 | Maintainer | Main protection and protected dispatch environment pass; S4 is a direct prerequisite |
| S6 | Perform independent implementation QA | Read-only review of S1-S5 | S1-S5 complete | Development QA | QA APPROVED or ANDON |
| S7 | Perform manual dry-run, canary, and recovery test | Workflow dispatch plus canonical issue, after approval | S4, S5, S6 | Maintainer | Read-back verified; no stale/duplicate/mismatched state |

Wave 1 shall complete S0.1-S0.3. S4 may run after S0.3 and shall remain
serial as a human identity gate. Wave 2 may implement S1.1-S1.4 and S2-S3
after the exact interface is frozen; S2 and S3 are integration inputs, not
independent scope changes. Wave 3 shall integrate S1-S3, complete S5, and send
S1-S5 to S6. S6 shall gate S7. S7 is the first approved live issue mutation.

The critical path is S0 -> S1 -> S2/S3 integration -> S5 -> S6 -> S7.
S4 is a direct prerequisite of S5 and shall not be inferred from a title or
search result. S2 and S3 may execute in bounded parallel only after S1's
interface is frozen.

Each implementation packet shall hand off:

- exact changed files and hunks;
- red/green test command and individual result;
- staged-diff owner and staged-diff review evidence;
- integration owner and final commit owner;
- unresolved block or ANDON evidence.

Development Workers may implement only their assigned packet. The
Development Lead owns integration and commit ordering. Development QA owns
read-only staged-diff verification before final approval. No handoff shall
silently include issue/PR mutation, upstream source edits, or unrelated host
changes.

Packet handoff ownership is explicit:

- **Implementation Worker:** returns exact diff, tests, and unresolved defects.
- **Development Reviewer:** returns a focused staged-diff review and approval
  or changes-required result.
- **Development Lead:** integrates only approved packet hunks and resolves
  integration evidence, without broadening scope.
- **Commit Owner:** stages only the approved packet and creates the packet
  commit with the required co-author trailer.
- **Development QA:** independently verifies the integrated staged diff and
  approves or blocks the final Plan/implementation gate.
- **Maintainer:** owns reconciliation approval, issue identity, repository
  variable, branch protection, protected recovery environment, and canary.

No implementation worker shall edit protected source, upstream worktrees,
existing workflows outside S3, issue state, PR state, branch protection, or
repository variables. The implementation Lead owns final integration and
commit, but each commit shall stage only its own packet.

## Test Plan

The fixture inventory shall be bounded to these exact paths:

- `tests/fixtures/wasm-tracker-sync/valid/tracker.md`
- `tests/fixtures/wasm-tracker-sync/valid/progress.md`
- `tests/fixtures/wasm-tracker-sync/valid/issue.json`
- `tests/fixtures/wasm-tracker-sync/invalid/cr-mirror.md`
- `tests/fixtures/wasm-tracker-sync/invalid/no-final-lf-mirror.md`
- `tests/fixtures/wasm-tracker-sync/invalid/duplicate-identity.md`
- `tests/fixtures/wasm-tracker-sync/invalid/near-identity.md`
- `tests/fixtures/wasm-tracker-sync/invalid/unknown-marker-fields.md`
- `tests/fixtures/wasm-tracker-sync/invalid/uppercase-digest.md`
- `tests/fixtures/wasm-tracker-sync/race/stale-main.json`
- `tests/fixtures/wasm-tracker-sync/race/stale-issue.json`
- `tests/fixtures/wasm-tracker-sync/api/update-success.json`
- `tests/fixtures/wasm-tracker-sync/api/readback-mismatch.json`
- `tests/fixtures/wasm-tracker-sync/issue/open-marked.json`
- `tests/fixtures/wasm-tracker-sync/issue/closed-marked.json`
- `tests/fixtures/wasm-tracker-sync/issue/duplicate-marked.json`
- `tests/fixtures/wasm-tracker-sync/issue/pr-object.json`

Add focused tests before implementation:

- positive synchronization from an exact SHA;
- already-synchronized issue body is an idempotent no-op;
- missing issue variable;
- issue number that is not positive;
- issue number override that differs from repository identity;
- issue missing marker;
- issue missing because it is closed;
- duplicated issue marker;
- duplicate marked issues;
- GitHub issues endpoint enumeration excludes pull-request objects;
- issue variable rejects leading zeros, whitespace, and non-decimal strings;
- marker field format and source-SHA format;
- marker fields use 40-character source SHA and 64-character digest formats;
- unknown synchronization-marker fields are rejected;
- mirror text containing CR characters is rejected;
- mirror text not ending with exactly one LF is rejected;
- exact identity-marker preservation in candidate issue body;
- identity marker removed or duplicated in candidate issue body;
- synchronization marker removed or duplicated;
- progress mirror contains neither exact identity nor synchronization marker;
- synchronization-marker line is not substring-matched as the exact identity marker;
- near-match identity-marker lines do not satisfy exact full-line identity matching;
- candidate body contains exactly one identity marker line and one sync marker line;
- candidate body has exact progress text, final LF structure, and no extra footer;
- tracker/mirror field mismatch;
- stale PR merge or incomplete status;
- incorrect phase totals;
- changed source digest;
- push SHA differs from `github.event.after`;
- dispatch `target_sha` missing;
- dispatch `target_sha` has 39 or 41 characters;
- dispatch `target_sha` contains uppercase, whitespace, leading/trailing
  whitespace, or non-hex characters;
- dispatch `target_sha` is exactly 40-character lowercase hexadecimal;
- SHA checkout differs from `git rev-parse HEAD`;
- stale event SHA differs from current `main`;
- dispatch checkout differs from `git rev-parse HEAD`;
- dispatch target is stale or differs from current `main`;
- a newer push arrives between stale-head check and issue PATCH;
- exact older SHA is not accepted for canonical manual synchronization;
- fork or pull-request write isolation;
- stale concurrent issue body is detected before PATCH;
- action pins and permissions are exact;
- candidate body update plus read-back success;
- API failure does not claim success;
- read-back mismatch fails;
- repeated pushes remain ordered;
- pull-request validation has no issue-write permission;
- workflow dispatch dry-run mutates no issue.

Tests shall use fixtures and mocks, not live issue mutation. One end-to-end
workflow validation may use an explicitly approved test issue and a disposable
test repository; it shall not use the canonical tracker issue.

## Rollout

1. **Mirror reconciliation gate:** reconcile the current PR tracker and
   progress mirror so status, master SHA, merge base, task totals, phase totals,
   and PR registry agree. Commit both documents before enabling synchronization.
2. **Identity gate:** create or identify the canonical tracker issue, add the
   marker, and set `WASM_UPSTREAM_TRACKER_ISSUE`.
3. **Test and script gate:** add the validator/tests and prove red/green locally.
4. **Pull-request gate:** add read-only validation and make it a required status.
5. **Manual dry-run gate:** dispatch the workflow against the exact planned SHA
   and verify no mutation occurs.
6. **Canonical canary:** perform one approved push that changes only tracker
   synchronization metadata or a documented tracker update, and verify the
   issue body plus source SHA.
7. **Enforcement gate:** enable trusted `main` push synchronization.
8. **Recovery gate:** document and test manual retry without using a PAT or
   creating an alternate tracker issue.

No rollout stage shall mutate the issue or workflow until the corresponding
approval gate is recorded.

## Completion Criteria

Completion requires:

- the canonical tracker issue and marker are verified;
- validation and synchronization tests pass;
- required status protects `main`;
- a pushed tracker commit updates or confirms the issue;
- read-back verification succeeds;
- source SHA and digest are visible in Actions evidence;
- missing markers and mismatched bodies fail loudly;
- no local hook or fork-side workflow is required;
- no upstream PR, upstream source, or PR state is mutated;
- no push or issue mutation occurs as an implementation side effect of this
  plan until separate implementation approval.

## Protected Files

Implementation shall preserve:

- `ucblogo-code/**`;
- upstream PR state and live branch state;
- frozen snapshot identity;
- generated Web/WASM artifacts;
- existing workflow behavior outside the synchronization workflow;
- existing tracker and issue evidence unless the approved task explicitly
  updates those synchronized artifacts.

## Stop Conditions

Stop and raise Andon for:

- missing or ambiguous canonical issue identity;
- a marker that could match multiple issues;
- a proposed PAT or credential beyond `GITHUB_TOKEN`;
- `pull_request_target` or issue-write access for untrusted PR code;
- a workflow that updates an issue without read-back verification;
- an automatic replacement issue or issue search fallback;
- tracker/mirror totals or PR status inconsistency;
- any upstream PR, source, branch, rebase, merge, or push operation;
- a proposed implementation change outside this plan's host-only scope.

<!-- Co-authored by GitHub Copilot. Scope: WASM tracker GitHub issue synchronization plan. Model: MAI Code 2 Flash; reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable. -->
