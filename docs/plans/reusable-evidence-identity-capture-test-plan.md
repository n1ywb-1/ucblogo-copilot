# Test Plan: Reusable Host-Only Evidence Identity Capture

**Status:** Proposed.
**Stage:** Test Plan / ECR 54.
**Implementation gate:** Not authorized by this Test Plan.
**Human approval:** Pending separate Test Plan approval.

## Scope and stage boundary

This Test Plan specifies acceptance checks for the host-only evidence capture
Plan. It does not add implementation code, fixtures under tracked
files, templates, workflow records, grader changes, source-repository changes,
commits, pushes, pull requests, deployment, issue mutation, or NCR closure.

Implementation remains a separate gate. The Plan and this Test Plan require
independent QA and explicit human approval before TDD implementation can begin.
PASS here validates test coverage and evidence planning only.

## Canonical Task Preflight Card

```text
Task Preflight Card
- Repository identity: n1ywb-1/ucblogo-copilot
- Repository path: /home/jeff/ucblogo-copilot
- Worktree path: /home/jeff/ucblogo-copilot
- Branch: main
- Exact base SHA: 76988973ada163d6da296d3fce92ba6f286bfe2f
- Dirty state: untracked Plan artifact and Test Plan artifact plus
  .worktrees/ and gerrit-mcp-server/; no staged diff
- Target artifacts: docs/plans/reusable-evidence-identity-capture-test-plan.md
- Allowed files: this Test Plan artifact only
- Excluded/protected files: implementation source, scripts/**,
  ucblogo-code/**, docs/templates/**, workflow-runs, issue mutation,
  commits/push/PR/build/deploy, NCR closure
- Edit permission: this Test Plan may be created and revised
- Commit permission: NONE
- Push permission: NONE
- PR permission: NONE
- Required skills/instructions: python-development, safe-bash-ucblogo,
  PEP 8 baseline, prose formatting, development orchestration
- Current task/stage/revision: Test Plan / ECR 54 /
  76988973ada163d6da296d3fce92ba6f286bfe2f
- Verification evidence: Plan SHA-256
  50a5effb7e87aed079593cd77d2157cc0a18a6f131f0eaf7666fcac0f78d130d
```

## Canonical Scope Guard Card

```text
Scope Guard Card
- Active scope: test specification for host-only evidence capture
- Active/historical evidence: controlling Plan and tagged 2026-12-11 Research;
  prior plans inform but do not authorize work
- Allowed files: docs/plans/reusable-evidence-identity-capture-test-plan.md
- Excluded files: implementation source, scripts/**, ucblogo-code/**,
  docs/templates/**, workflow-runs, git history, issue mutation,
  commits/push/PR/build/deploy, NCR closure
- Protected files/hunks: existing grader, historical evidence, NCR/ECR records,
  submodule, policy, and unrelated hunks
- Stop conditions: scope drift, outside-workspace operation, protected-hunk
  change, mismatched Plan SHA, target/revision mismatch, unapproved edit,
  or missing independent QA
- Human approval boundaries: Test Plan gate only
- Expected staged-diff shape: no staged diff for this Test Plan gate
```

## Canonical Evidence Identity Card

```text
Evidence Identity Card
- Repository identity: n1ywb-1/ucblogo-copilot
- Worktree: /home/jeff/ucblogo-copilot
- Branch: main
- Exact artifact or commit/hash: this Test Plan artifact; exact byte SHA-256
  is reported in the separate QA Evidence Identity record
- Target scope: Test Plan stage and
  docs/plans/reusable-evidence-identity-capture-test-plan.md only
- Target revision: 76988973ada163d6da296d3fce92ba6f286bfe2f
- Commands/results: live status, exact file SHA-256, format check, and QA
- Checker/role: Development Lead draft; independent Development QA
- Verdict: Pending independent QA
- Approval state: Test Plan Pending; implementation Pending
- Linked NCR or N/A: NCR 43; no new NCR/N/A
- Timestamp: 2026-12-11 UTC
```

## Plan and evidence provenance

The controlling artifact is
`docs/plans/reusable-evidence-identity-capture-plan.md`, at SHA-256
`50a5effb7e87aed079593cd77d2157cc0a18a6f131f0eaf7666fcac0f78d130d`.

The tagged Research is
`docs/research/reusable-evidence-identity-capture-2026-12-11.md`, at SHA-256
`5c4dc024f38bbc427aeb89f16eb28414a1fbe59107d5cd9be3ca4fdb6155694a`.

The target revision is
`76988973ada163d6da296d3fce92ba6f286bfe2f`, on `main`, in
`/home/jeff/ucblogo-copilot`, for
`n1ywb-1/ucblogo-copilot`.

## Acceptance matrix

| ID | Plan criterion | Test cases | PASS | FAIL/BLOCKED/N/A |
| --- | --- | --- | --- | --- |
| A1 | Template field coverage | TP-01 | Every required/applicable field and disposition is present | FAIL for missing/misleading coverage; BLOCKED if contract unavailable |
| A2 | Clean matching fixture | TP-02 | PASS with exact 40-character Git SHAs and 64-character SHA-256 values | FAIL for wrong identity/value; BLOCKED for incomplete identity |
| A3 | Mismatch and invalid-state matrix | TP-03 | Exact mapped `BLOCKED` or reasoned `FAIL` for every fixture | FAIL for wrong/nondeterministic disposition; BLOCKED if fixture unavailable |
| A4 | Byte SHA-256 matrix | TP-04 | ASCII, CRLF, binary, and zero-byte hashes and sizes match | FAIL for hash/size mismatch; BLOCKED for unreadable/ambiguous file |
| A5 | Deterministic serialization | TP-05 | Fixed UTC and sorted canonical JSON repeat byte-stably | FAIL for nondeterminism or wrong format; BLOCKED for malformed input |
| A6 | Atomic no-overwrite output | TP-06 | Existing/duplicate destinations fail closed and no temp file remains | FAIL for overwrite/partial/temp leak; BLOCKED for destination ambiguity |
| A7 | Read-only forbidden-side-effect behavior | TP-07 | No shell/network/Git/configure/build/test mutation | FAIL for forbidden behavior; BLOCKED if behavior cannot be isolated |
| A8 | Python strict mypy and unittest discovery | TP-08 | Strict mypy and host `test*.py` discovery pass | FAIL for test/type failure; BLOCKED for unavailable Python 3.12/mypy |
| A9 | Existing grader unchanged and passing | TP-09 | Grader files unchanged and suite passes | FAIL for changed/suite failure; BLOCKED if suite unavailable |
| A10 | Live identity recheck | TP-10 | Exact clean/matching applicable identity or deterministic mismatch | PASS only exact match; otherwise BLOCKED |
| A11 | Authorized cumulative scope | TP-11 | Only explicitly authorized task-owned artifacts changed | FAIL for protected/excluded drift; BLOCKED for revision/diff mismatch |

## Environment and setup

- Platform: Linux; Python 3.12; Git; existing mypy and unittest environment.
- Node is required only for TP-09.
- Temporary fixtures use `tempfile.TemporaryDirectory` or an equivalent local
  temporary directory.
- No secret or large payload is needed.
- Capture behavior must not use network, fetch, shell, configure, build,
  test execution, source mutation, or Git mutation.

Precheck commands:

```sh
git branch --show-current
git rev-parse HEAD
git status --short --branch
git diff --cached --name-status
git diff --name-status
test "$(git branch --show-current)" = "main"
test "$(git rev-parse HEAD)" = "76988973ada163d6da296d3fce92ba6f286bfe2f"
sha256sum docs/plans/reusable-evidence-identity-capture-plan.md
sha256sum docs/plans/reusable-evidence-identity-capture-test-plan.md
python3 --version
git --version
```

The Plan hash must match
`50a5effb7e87aed079593cd77d2157cc0a18a6f131f0eaf7666fcac0f78d130d`.
The Test Plan hash is bound externally by the independent QA record. A
branch, revision, Plan-hash, or live-artifact mismatch is BLOCKED.

## Fixture inventory

| Fixture | Input | Required evidence |
| --- | --- | --- |
| FI-01 | Clean matching temporary host/submodule | Exact 40-character Git SHAs and 64-character SHA-256 values; `PASS` |
| FI-02 | Host tracked or untracked dirty | Exact host porcelain status; `BLOCKED` |
| FI-03 | Submodule tracked or untracked dirty | Exact submodule status; `BLOCKED` |
| FI-04 | Missing submodule path or Git metadata | `BLOCKED`; no clone or inference |
| FI-05 | Host HEAD gitlink differs from index gitlink | `BLOCKED` |
| FI-06 | Host/index gitlink differs from submodule HEAD | `BLOCKED` |
| FI-07 | Detached temporary HEAD | Exact detached state; reasoned PASS only if policy allows, otherwise `BLOCKED` |
| FI-08 | Card/artifact/hash differs from live revision or bytes | `BLOCKED`; never stale PASS |
| FI-09 | Small ASCII file | Independent SHA-256 and size match |
| FI-10 | CRLF text | Byte SHA-256 preserves CRLF |
| FI-11 | Small binary file | Regular-file check and byte SHA-256 match |
| FI-12 | Zero-byte file | Empty SHA-256 and size zero |
| FI-13 | Representative configure evidence | Invocation/status and available file hashes; missing applicable evidence is `BLOCKED` |
| FI-14 | Small binary and source/report files | Paths, sizes, regular-file checks, and hashes match |
| FI-15 | Unreadable/symlink/directory required file | `BLOCKED` unless the controlling policy explicitly defines `FAIL` |
| FI-16 | Missing/non-UTC/invalid timestamp | `BLOCKED` |
| FI-17 | Repeated explicit output destination | Fail closed; no overwrite or temp leak |
| FI-18 | Fixed inputs and UTC timestamp | Canonical sorted JSON and optional Markdown repeat byte-stably |

## Test cases

### TP-01: canonical template coverage

Verify every canonical identity field and applicable configure/binary/report
field. Verify PASS/FAIL/BLOCKED/N/A semantics and rejection of unlabeled
placeholders.

PASS: complete coverage.
FAIL: required field or disposition missing or misleading.
BLOCKED: contract unavailable or ambiguous.

### TP-02: clean matching identity

Create FI-01 with a caller-fixed UTC timestamp. Validate host HEAD, index and
HEAD gitlinks, submodule HEAD/branch/status, and target SHA-256.

PASS: exact 40-character Git SHAs and 64-character SHA-256 values.
FAIL: wrong identity or behavior disagreement after complete capture.
BLOCKED: incomplete or ambiguous identity.

### TP-03: mismatch and invalid state matrix

Run FI-02 through FI-08 and FI-15 through FI-16. Verify one exact disposition
for every fixture.

PASS: exact mapped disposition.
FAIL: behavior disagreement after complete exact capture.
BLOCKED: missing/ambiguous required evidence.
N/A: optional ahead/behind or unrelated optional data only with explicit
rationale; core dirty/missing/mismatch identity is never N/A.

### TP-04: byte SHA-256 matrix

Run FI-09 through FI-12. Independently compute hash and size.

PASS: all values match.
FAIL: hash or size disagreement.
BLOCKED: unreadable or ambiguous file.

### TP-05: determinism and serialization

Run FI-18. Verify fixed UTC shape `YYYY-MM-DDTHH:MM:SSZ`, sorted canonical
JSON, and repeatable Markdown.

PASS: byte-stable fixed input.
FAIL: nondeterminism or wrong serialization.
BLOCKED: malformed or missing input.

### TP-06: atomic output

Run FI-17 and explicit output in a temporary directory.

PASS: fail-closed existing/duplicate destination and no temp leak.
FAIL: overwrite, partial output, or temp leak.
BLOCKED: destination ambiguity.

### TP-07: prohibited behavior

Execute capture only in an isolated temporary fixture. Verify no shell,
network/fetch, authentication, remote mutation, configure/build/test execution,
or source/Git mutation.

PASS: no prohibited behavior observed.
FAIL: forbidden operation or mutation observed.
BLOCKED: behavior cannot be isolated or observed completely.

### TP-08: strict typing and unittest discovery

Run strict mypy and host `test*.py` unittest discovery.

PASS: strict mypy and unittest discovery pass.
FAIL: test or typing failure.
BLOCKED: Python 3.12 or mypy unavailable.
N/A: optional CI wiring if existing discovery and strict mypy already cover
the new files.

### TP-09: existing grader regression

Run the existing grader suite and verify implementation diff does not change
grader or Logo behavior.

PASS: suite passes and no grader/source scope drift.
FAIL: suite failure or protected scope drift.
BLOCKED: required grader tooling or fixture unavailable.

### TP-10: live evidence recheck

Capture host/submodule/target identities and applicable configure/binary/report
identity. Recheck host HEAD, index gitlink, submodule HEAD/status, and target
hashes.

PASS: exact complete clean/matching applicable identity.
FAIL: complete capture disagrees with a behavior expectation.
BLOCKED: dirty/missing/mismatched/stale/malformed or unresolved approval.

### TP-11: cumulative scope

Inspect the cumulative implementation revision.

PASS: only explicitly authorized task-owned artifacts changed.
FAIL: protected/excluded/source/grader drift.
BLOCKED: unavailable or mismatched revision/diff/QA evidence.

## Validation commands

Test Plan artifact and gate checks:

```sh
git branch --show-current
git rev-parse HEAD
git status --short --branch
git diff --cached --name-status
git diff --name-status
git diff --check -- docs/plans/reusable-evidence-identity-capture-test-plan.md
sha256sum docs/plans/reusable-evidence-identity-capture-plan.md
sha256sum docs/plans/reusable-evidence-identity-capture-test-plan.md
node scripts/format-whitespace.js --check --changed
```

`git diff --check` does not cover an untracked target. Independent QA must
record the exact Test Plan SHA-256 in a separate QA Evidence Identity record.
A content or target-revision change invalidates prior QA and requires a fresh
check.

Future implementation commands, after separate implementation approval:

```sh
python3 -m unittest scripts/testcaptureevidence.py
python3 -m unittest discover -s scripts -p 'test*.py'
python3 -m mypy --strict scripts/captureevidence.py scripts/testcaptureevidence.py
node --test scripts/grade-logo-test-results.test.js
git diff --exit-code -- ucblogo-code scripts/grade-logo-test-results.js scripts/grade-logo-test-results.test.js
git diff --cached --name-status
git diff --name-status
git status --short --branch
```

These commands are held until implementation authorization.

## Teardown

- Temporary repositories, fixtures, artifacts, output files, and directories
  must be removed by `TemporaryDirectory` or bounded teardown.
- Teardown failure or leftover task-owned state is BLOCKED or a test defect.
- No `git reset`, submodule reset, fetch, checkout, stash, clean, commit, push,
  or source-repository mutation is permitted.
- Teardown must not alter host state or historical records.

## PASS/FAIL/BLOCKED/N/A

- PASS: exact complete capture or passing behavior assertion against it.
- FAIL: complete exact capture disagrees with the controlling behavior contract.
- BLOCKED: missing evidence/tool/repository/submodule, dirty/mismatched identity,
  stale target, malformed timestamp, unreadable artifact, unresolved approval,
  ambiguous output, or teardown failure.
- N/A: only explicit rationale. Optional ahead/behind and optional CI wiring are
  examples. Core dirty/missing/mismatched identity is never N/A.

Setup or syntax failure is not intended-red PASS evidence.

## Regression scope

- Required: capture unittest cases, strict mypy, host `test*.py` discovery,
  and existing Node grader tests.
- Where applicable: configure/binary/report fixtures and live identity.
- Protected: `ucblogo-code/**`, grader behavior, C/Make fixtures, build behavior,
  Pure-Logo timeout/watchdog semantics, historical records, policy, git history,
  and remote/publication state.
- Residual risk: platform and retention edge handling are bounded by Linux
  fixtures, byte hashes, and fail-closed mismatch/staleness rules.

## Separate implementation gate

Implementation is blocked until:

1. This Test Plan receives independent QA PASS and explicit human approval.
2. The controlling Plan receives independent QA PASS and explicit human approval.
3. Human implementation approval is `Approved`; ECR 54 is `Ready`;
   `ecr-ready` replaces `ecr-blocked`; no conflicting readiness label exists.
4. A separate implementation assignment names exact packets and permissions.
5. Independent staged-diff review and aggregate QA cover the exact final
   implementation revision.

Push, PR, merge, deployment, issue mutation, and NCR 43 closure are separate
authorities and are not granted here.

## Upstream Maintainer Brief

- Keeps Logo behavior, the existing grader, and ucblogo source unchanged.
- Adds reusable evidence binding for host, submodule, artifact, configure,
  binary, report, timestamp, and approval identity.
- Limits implementation to a Markdown template, standard-library Python
  capture/test pair, and authorized refresh or N/A CI treatment.
- Trusts exact 40-character/64-character identity checks, mismatch and dirty
  fixtures, byte hashes, determinism, atomic output, read-only behavior, strict
  typing, unittest discovery, and grader regression.
- Residual risk is platform/retention edge handling, bounded by Linux fixtures,
  exact hashes, and fail-closed mismatch/staleness rules.
