# Research Findings: reusable host-only evidence identity capture

**Status:** Complete
**Researched:** 2026-12-11 (UTC)
**Question:** Determine the smallest reusable host-only deliverable that binds workflow-run and Test Plan evidence to exact live host, submodule, gitlink, configure, binary, report, artifact, and timestamp identity.
**Scope and assumptions:** Read-only research for n1ywb-1/ucblogo-copilot ECR 54. Source-repository implementation, C/Makefile/fixture/build changes, commits, pushes, PRs, merges, deployment, upstream publication, and NCR/ECR closure are excluded. The live evidence baseline was captured without changing the worktree or running build/test/project code.

## Key Findings

1. **A Markdown card alone is insufficient.** [E1] The repository contract requires exact machine-verifiable artifact/revision identity and makes stale or mismatched cards BLOCKED. [E4] Manual Markdown capture cannot reliably distinguish host HEAD, index gitlink, host-indexed gitlink, submodule HEAD, dirty state, and stale prior evidence. A capture script is warranted, with the Markdown card as a rendering/template interface.

2. **Recommend a standard-library Python tool, not a shell script or Node-only extension.** [E2] Python is already the host-only validation convention (`qahandoff.py`, `retrocheck.py`) and is strict-mypy checked on Ubuntu with Python 3.12. [E7][E8] Python's `subprocess`, `hashlib`, `json`, `datetime`, `tempfile`, `pathlib`, and `unittest` modules cover the need without another dependency.

3. **Recommended deliverable:** add one Markdown template, one short Python capture/validation script, and one Python unittest module. The capture script should emit canonical JSON to stdout by default, atomically write an explicit JSON destination, and optionally render the canonical Markdown evidence card. It should not edit Git state or execute configure/build/report commands. [E7][E8][E10]

4. **Exact proposed host-only paths:**
   - Template: `docs/templates/evidence-identity-card.md`.
   - Capture/validation script: `scripts/captureevidence.py`.
   - Unit tests: `scripts/testcaptureevidence.py`.
   - Ephemeral/default evidence destination: stdout, as canonical JSON.
   - Optional durable machine snapshot: `docs/evidence/<task-id>/<UTC-ISO>.json`.
   - Human/formal refreshed record: `docs/workflow-runs/PURE-LOGO-GRADER-2026-12-09.md` for the linked Pure-Logo workflow.
   - Existing Test Plan refresh target: `docs/plans/pure-logo-unit-test-grader-test-plan-draft.md`.
   - The existing global `docs/qa-result-log.md` is in scope only for a genuinely out-of-workflow check. ECR 54's formal workflow evidence belongs in the workflow-run record, not a mirror in the global log. [E4][E9]

5. **The live baseline is not PASS-clean for evidence binding.** At 2026-12-11T01:06:01Z:
   - Host: `n1ywb-1/ucblogo-copilot`, `/home/jeff/ucblogo-copilot`, branch `main`, HEAD `b935f4fae8db8271dd38d9e61cd090888b7a6fe0`, 6 commits ahead of `origin/main`.
   - Host status is dirty; it contains `M ucblogo-code` and untracked host files/worktrees.
   - Host HEAD and index both record gitlink `24cb7201928635cebcec4aee1833e1f5212e83a0`.
   - Submodule HEAD is `1bdeb3013d0b514fb9ab9ce50ab6408b4dd9bc9a` on branch `copilot/PR0292-restack-terminal-ci-live`; submodule tracked status is clean.
   - Therefore the live submodule HEAD mismatches the live host/index gitlink. It is not safe to treat this as a PASS baseline. [E3]

6. **Baseline authority should be live HEAD/index facts, not remembered issue text.** Historical NCR/workflow text recorded host gitlink `94df3916484a2cd1f08a2437c2df32e04fe05b22` and submodule HEAD `24cb720...` at an older host HEAD. Those values are now stale for this worktree. [E5][E6] The script must capture and compare, rather than silently accepting either historical value.

7. **Do not modify or replace the existing Logo grader.** `scripts/grade-logo-test-results.js` and `scripts/grade-logo-test-results.test.js` already provide the host grader behavior. Evidence capture is an identity wrapper, not result grading. [E11]

8. **Pure-Logo timer/watchdog/source semantics are explicitly outside this ECR.** The ECR excludes C, Makefile, fixture, build, and source work. Existing research marks timeout/runtime behavior `Partial`, and the Test Plan retains timer/watchdog as separate implementation residual risk. [E1][E12]

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | ECR 54 is open under title `[ECR] ECR-2026-12-10-002: Research reusable evidence identity capture`, approved only for full-scope Research, has label `ecr` and `In review` state, implementation and publication authorities remain pending, and NCR 43 is linked. | Documented fact | High; live GitHub API issue body and comments. | https://github.com/n1ywb-1/ucblogo-copilot/issues/54; issue comment 7605972098, 2026-12-11 UTC. | Blocks implementation and defines host-only scope. |
| E2 | NCR 43 is open under title `[NCR] NCR-2026-12-09-001: repaired Test Plan evidence identity incomplete`, with label `ncr`; it requires exact live host/submodule/gitlink/configure/binary/report/timestamp binding and says implementation/NCR closure remain pending. | Documented fact | High; live GitHub API issue body/comments. | https://github.com/n1ywb-1/ucblogo-copilot/issues/43; issue comment 7605629527 and 7605187470, 2026-12-11 UTC. | Establishes the defect and linked corrective authority. |
| E3 | Live host and submodule are dirty/mismatched as described in Key Finding 5. | Direct observation | High; read-only `git status`, `ls-tree`, `ls-files`, `submodule status`, and submodule status commands. | `/home/jeff/ucblogo-copilot`; live observation 2026-12-11T01:06:01Z UTC. | Authoritative stale-baseline example and test fixture needs. |
| E4 | The workflow contract makes exact Evidence Identity Cards mandatory, invalidates evidence after target/revision changes, and treats mismatch or stale cards as BLOCKED. It also defines append-only H3 QA entries. | Documented fact | High; repository contract. | `.github/workflows/development-orchestration.md`, lines 66-94 and 371-395. | Defines required fields and stale-evidence semantics. |
| E5 | Historical NCR/Test Plan identity used host `030619...`, submodule `24cb720...`, host gitlink `94df391...`, and dirty clean/host fields from 2026-12-09. | Documented fact | High for historical text; Medium because it is not the live baseline. | NCR 43 body, 2026-12-09; `.github/workflows/development-orchestration.md` only for contract. | Shows the existing evidence has been superseded. |
| E6 | The workflow and Test Plan manually repeated host/submodule/gitlink/configure/binary/report fields but were not produced by a reusable capture script. | Direct observation | High; exact setup block. | `docs/plans/pure-logo-unit-test-grader-test-plan-draft.md`, environment lines 105-165; `docs/workflow-runs/PURE-LOGO-GRADER-2026-12-09.md`, QA entries 164-290. | Reuse the fields and QA format; automate capture. |
| E7 | The host has existing Python validators with standard-library code, unittest coverage, strict typing, and canonical append/validation conventions. | Documented fact | High. | `scripts/qahandoff.py`; `scripts/testqahandoff.py`; `scripts/retrocheck.py`; `scripts/testretrocheck.py`. | Establishes Python language/interface/testing precedent. |
| E8 | CI runs Python 3.12 strict mypy and `unittest` discovery for host scripts; no third-party runtime package is needed for a Git/hash/JSON/Markdown tool. | Documented fact | High. | `.github/workflows/python-tooling.yaml`; `requirements-dev.txt`. | Defines recommended dependencies and CI check. |
| E9 | Formal workflow QA entries are Markdown under `docs/workflow-runs/<task-id>.md`; out-of-workflow entries are append-only in `docs/qa-result-log.md`; `qahandoff.py` validates exact entries. | Documented fact | High. | `.github/workflows/development-orchestration.md`, 371-395; `docs/qa-result-log.md`; `scripts/qahandoff.py`. | Defines destination and no-mirror rule. |
| E10 | A prior host-layout plan proposed a timestamped read-only JSON baseline and separate host/submodule/script/test verification, but no reusable evidence script now exists. | Documented fact | Medium; plan is planning evidence, not an implementation artifact. | `docs/plans/host-wrapper-layout.md`, H0 and lines 280-360. | Supports a JSON snapshot plus Markdown integration pattern. |
| E11 | The existing Logo grader is a host-side parser/CLI and has focused Node unit coverage. It is separate from evidence capture. | Documented fact | High. | `scripts/grade-logo-test-results.js`; `scripts/grade-logo-test-results.test.js`; `.github/workflows/ci.yaml`, line 52. | Protects existing behavior from scope drift. |
| E12 | Existing Pure-Logo plan/research mark timer/evaluator/watchdog behavior as partial or separate residual risk. | Documented fact | High. | `docs/research/timeout-action-feasibility-2026-12-09.md`; `docs/plans/pure-logo-unit-test-grader-draft.md`, residual and exclusions; `docs/plans/pure-logo-unit-test-grader-test-plan-draft.md`, residual risks. | Keeps timeout/watchdog semantics out of this ECR. |

## Options and Trade-offs

### 1. Markdown evidence card only

- **Benefit:** smallest change; consistent with the existing Evidence Identity Card and H3 Markdown records.
- **Trade-off:** manual, cannot atomically derive Git state or hashes, and does not provide reusable machine validation or deterministic tests.
- **Counterevidence:** the live ECR/NCR sequence found stale identity and an underspecified work product after manual repair.
- **Disposition:** insufficient for the reusable deliverable.

### 2. Standard-library Python capture script plus Markdown template

- **Benefit:** live Git capture, byte-hash identity, canonical JSON, existing Python CI, and focused temp-repository unittest fixtures.
- **Trade-off:** adds a host tool and schema that future workflow/Test Plan users must adopt; it adds maintenance cost and possible platform edge cases.
- **Disposition:** recommended.

### 3. Node capture script

- **Benefit:** existing Node test convention and the Logo grader is already Node.
- **Trade-off:** repository host process helpers are mainly Python for validation/logging and Python CI is already strict-mypy; Node would split identity tooling across runtimes.
- **Disposition:** less consistent unless the planning agent finds a decisive reason to reuse Node.

### 4. Shell-only capture

- **Benefit:** direct Git and SHA commands.
- **Trade-off:** poor cross-platform quoting/status handling, weak structured output, harder unit testing, and no existing unit-test convention for shell identity logic.
- **Disposition:** not recommended as the reusable implementation.

## Recommended Script Interface and Schema

The proposed interface should be usable from workflow runs and Test Plans without shelling into a build system:

- Command: `python3 scripts/captureevidence.py capture --task-id <id> --stage <stage> --repository n1ywb-1/ucblogo-copilot --worktree <exact absolute path> --artifact <path> [--artifact <path>...] [--configure <exact invocation>] [--build-dir <path>] [--binary <path>] [--report-source <path>] [--report <path>] [--timestamp <UTC-Z>] [--output <path>] [--format json|markdown]`.
- Optional validation: `python3 scripts/captureevidence.py validate --input <capture.json> [--target-head <sha>] [--target-gitlink <sha>]`.
- Default output: canonical JSON on stdout.
- Explicit file output: atomic temp-file plus replace, no partial file, and no overwrite of an existing historical snapshot; timestamped snapshots are unique.
- No shell execution: invoke Git with argument arrays and `shell=False`.
- No network, fetch, authentication, remote mutation, configure/build execution, or source-repository mutation.
- External dependencies: none beyond Python 3.12 and Git.

Always required fields:

- Schema and capture timestamp in canonical UTC ISO-8601 `YYYY-MM-DDTHH:MM:SSZ`.
- Repository exact owner/name and worktree exact absolute path.
- Host branch, exact host HEAD, porcelain status, dirty boolean, and host HEAD/index gitlink values.
- Submodule path/presence, exact submodule HEAD/branch/status/dirty state, and `.gitmodules` declaration state.
- Exact target scope, checker/role, task/stage, verdict, approval state, and linked NCR or `N/A`.
- Every target artifact as absolute or worktree-relative path plus size and SHA-256.
- Script/result exit basis and `Supersedes`/stale-state information.

Required only for build/runtime evidence:

- Exact configure invocation and build directory.
- Configure status and invocation/flags; hash each available configure evidence file (for example `config.status`, `config.log`, or effective generated config) rather than inferring it from a directory name.
- Binary absolute path, regular-file check, executable bit when applicable, size, and SHA-256.
- Report source and report absolute paths plus SHA-256 and sizes.

Optional and explicitly labeled:

- Branch-vs-upstream ahead/behind based only on already-fetched tracking refs; no fetch and no claim of remote freshness.
- Capture script version/schema version.
- File mtime and binary platform metadata. These are useful diagnostics but must not be allowed to substitute for hashes or exact timestamps.

### Verdict model

- **PASS:** only when capture is complete and the applicable host/submodule/gitlink/configure/binary/report identity is exact and clean/matching.
- **FAIL:** for a test or behavior disagreement against an otherwise complete capture. A capture field mismatch is not automatically a test FAIL.
- **BLOCKED:** missing required tool/repository/submodule, ambiguous host/index gitlink, submodule HEAD mismatch, required dirty state, stale artifact/card, configure/binary/report absence or mismatch, or unresolved target/approval identity.
- **N/A:** only an explicitly reasoned non-applicability, as in the existing canonical H3 contract.

No stale or old PASS survives a changed target or revision. Corrections append and supersede a prior result; they do not rewrite or migrate historical evidence.

## Live Baseline Rules

| State | Authoritative rule | Disposition |
| --- | --- | --- |
| Clean and matching | Host HEAD gitlink = index gitlink = submodule HEAD; submodule is present and clean; host target state is clean or explicitly allowed by policy. | PASS only for the exact captured target/configure/binary/report. |
| Host dirty | Capture exact porcelain status. Required tracked/untracked changes invalidate build or revision-bound PASS unless an approved dirty policy explicitly allows the exact target. | BLOCKED for normal PASS; record exact dirty paths. |
| Submodule dirty | Submodule may have tracked or untracked changes even when the host sees a single gitlink modification. | BLOCKED for runtime/build evidence unless a future human-approved policy explicitly permits named fixture changes. |
| Submodule missing | `.gitmodules` or submodule path/directory/Git metadata missing. | BLOCKED; do not infer or clone. |
| HEAD/gitlink mismatch | Host HEAD gitlink differs from index gitlink or live submodule HEAD; or staged gitlink differs from HEAD. | BLOCKED; no silent normalization. |
| Stale evidence | Card/result references a host/submodule/artifact/configure/binary/report identity different from the live capture. | BLOCKED/Supersedes; append a current correction. |
| Out of sync | A tracking branch or upstream-ref difference exists, but live HEAD facts remain the authority; do not fetch solely to test it. | BLOCKED for remote/publication identity; capture as diagnostic ahead/behind only if upstream ref already exists. |
| Detached HEAD | Record exact detached state and do not substitute a branch name. | PASS only if branch identity is irrelevant and exact target policy approves it; otherwise BLOCKED. |

The host HEAD gitlink comes from `git ls-tree HEAD -- ucblogo-code`; the index gitlink comes from `git ls-files --stage -- ucblogo-code` and `git rev-parse :ucblogo-code`; the live submodule comes from `git -C ucblogo-code rev-parse HEAD`. These three values, plus host/submodule porcelain status, are the core baseline set.

## Required, Optional, and Hash Identity

- **Required always:** repository, worktree, host branch/HEAD/status, submodule presence/status/gitlink relation applicable to the target, target scope, artifact hashes, timestamp, checker, verdict, approval, NCR state, and supersession.
- **Required for build/runtime:** exact configure invocation, build dir, configure state/status, binary path/hash, report source/path/hash, and elapsed/process/host watchdog status if the test itself produces it.
- **Optional:** upstream ahead/behind, file mtime, binary platform metadata, configure-cache file hashes, and report size. Optional fields must not be presented as substitutes for a required field.
- **Hashes:** SHA-256, computed over bytes, for tracked target artifacts, binary, report source, report, and generated configure evidence that can be hashed. Git object SHAs alone do not hash the worktree or binary/report content.
- **Timestamps:** UTC for capture and QA. A caller-supplied timestamp is for deterministic tests only and must match the canonical UTC shape.

## Existing Repository Patterns to Reuse

- Canonical Task Preflight, Scope Guard, and Evidence Identity cards from `.github/workflows/development-orchestration.md`.
- Python host tooling in `scripts/qahandoff.py` and `scripts/retrocheck.py`, including strict exit/evidence and JSON patterns.
- Python unittest discovery and strict mypy in `.github/workflows/python-tooling.yaml`.
- Append-only H3 workflow and QA record conventions.
- Atomic temp-file/replace behavior already used by host Python/Node helpers.
- The existing Test Plan setup block and stale-artifact rule in `docs/plans/pure-logo-unit-test-grader-test-plan-draft.md`.
- Existing `docs/workflow-runs/PURE-LOGO-GRADER-2026-12-09.md` as the formal place to append a live revalidation and superseding entry.

Do not reuse or broaden the existing `grade-logo-test-results.js` grader for Git identity capture. It already has an independent contract and test suite.

## Proposed Implementation Scope

1. Add `docs/templates/evidence-identity-card.md` containing every applicable field, required/optional markers, and PASS/FAIL/BLOCKED/N/A semantics.
2. Add `scripts/captureevidence.py` as a read-only, standard-library Git/status/hash/configure/binary/report snapshot tool. It should not clone, fetch, configure, build, run tests, edit source, or mutate Git.
3. Add `scripts/testcaptureevidence.py` using temporary Git roots and unittest fixtures. Add it to Python CI's existing unittest and strict-mypy coverage.
4. For live Pure-Logo evidence, refresh `docs/plans/pure-logo-unit-test-grader-test-plan-draft.md` and append a superseding H3 entry to `docs/workflow-runs/PURE-LOGO-GRADER-2026-12-09.md`; preserve historical entries and do not retroactively rewrite them.
5. Add no source-repository, C, Makefile, fixture, build, branch, commit, push, PR, merge, deployment, upstream, or NCR-closure behavior.

## Measurable Acceptance

- The template includes all canonical identity fields and every required build/runtime field.
- A clean temporary host/submodule fixture matching HEAD/index/live submodule emits `PASS` and exact 40-character/64-character SHA fields.
- A dirty host, dirty submodule, missing submodule, mismatched HEAD/index/submodule, stale target, missing binary/report, and malformed timestamp each produce a deterministic `BLOCKED` or reasoned `FAIL` result.
- SHA-256 outputs match independent byte hashes for ASCII, CRLF, binary, and zero-byte fixtures.
- JSON is stable under `sort_keys=True`, compact/indented formatting rules are fixed, and a caller-supplied timestamp makes repeated output byte-stable except when explicitly testing live `now`.
- File output leaves no temporary file and never overwrites an existing snapshot. A duplicate capture uses a distinct timestamped destination or fails closed.
- The script has no shell invocation, network/fetch operation, Git mutation, configure/build/test execution, or external runtime dependency.
- Strict mypy and focused unittest discovery pass in the existing Python CI environment.
- The existing Logo grader test suite remains unchanged and passes.
- The refresh evidence uses exact live host/submodule/gitlink values and does not claim PASS under the observed live mismatch.
- No tracked or untracked changes outside the approved host-only artifact list exist after the implementation stage.

## Test Matrix

| Area | Cases |
| --- | --- |
| Git identity | Clean matching; host tracked dirty; host untracked dirty; submodule tracked dirty; submodule untracked dirty; missing submodule; missing `.gitmodules`; HEAD/gitlink/index mismatch; detached HEAD; branch ahead/behind; missing tracking ref. |
| Artifact/report | Missing file, zero-byte file, CRLF, binary bytes, invalid UTF-8 where applicable, symlink, directory, unreadable file, stale hash, duplicate/ambiguous report path. |
| Configure/build | Missing exact invocation, missing build dir, mismatch invocation, missing config evidence, mismatched binary hash, executable/non-executable binary. |
| Determinism | Fixed timestamp, sort order, line endings, no environment/host PID/hostname field, repeat capture, atomic output. |
| Staleness | Card target differs from live HEAD; artifact differs from stored SHA-256; existing PASS result superseded; correction entry is append-only. |
| Platform | Ubuntu/Python 3.12 primary CI; Linux temp Git fixture; macOS temp Git fixture if available; Windows unit behavior for path/hash/special-file cases if Windows CI is explicitly added. Browser/visual/native timeout matrix is not applicable to capture. |
| Integration | Template field coverage; workflow-run H3 validation; no `docs/qa-result-log.md` mirror for formal workflow evidence. |

## Security, Privacy, Retention, and Determinism

- **Security:** use argument arrays, reject special/symlinked artifact targets, do not accept shell strings, never run configure/build/test commands, and do not read or emit remote credentials or Git config URLs.
- **Privacy:** capture only repository identity, worktree path, branches, SHAs, status paths, hashes, sizes, and necessary configure/report identity. Do not copy report contents or environment variables into the snapshot.
- **Retention:** retain machine snapshots only for the approved workflow/test lifetime. Raw reports should remain separate CI artifacts or task-owned evidence, not accumulate in source unless explicitly required. `docs/evidence/` snapshots should be append-only and not overwrite prior records.
- **Determinism:** sorted JSON keys, explicit UTF-8 and LF output, SHA-256 over bytes, no fetch/clock/hostname/PID fields, and caller-supplied timestamp for tests. Live run identity may legitimately differ solely by capture timestamp.
- **TOCTOU:** capture Git and file hashes as one record only where possible, revalidate the target immediately before a PASS verdict, and mark a revalidation mismatch stale/BLOCKED.
- **Platform:** Git and Python behavior differs for symlinks, line endings, executable bits, and detached worktrees. Hashing bytes is portable, but Git porcelain/status and file permissions need fixture coverage and a named platform matrix.
- **CI:** no third-party package or network test is needed. The existing strict-mypy/`unittest` workflow is sufficient for unit coverage; live host/submodule evidence remains a read-only integration check, not a replacement for browser/native tests.

## Conflicts and Counterevidence

- The 2026-12-09 NCR/workflow claimed the submodule was clean on `experiment/pure-logo-test-grader` and later gave the host gitlink as `94df391...`; live 2026-12-11 evidence shows a different host HEAD/gitlink and submodule HEAD/branch. The historical entries are not contradictory if treated as snapshots, but they are stale against the live worktree and must not be normalized.
- Dirty host state does not necessarily imply that every target artifact is dirty. It does, however, make an exact host-clean PASS unsafe under the repository's canonical preflight and evidence rules.
- Submodule cleanliness alone is insufficient: the live submodule is clean but mismatched to the host gitlink.
- `qahandoff.py` validates H3 entries but does not itself capture Git/submodule/build/report state; its exact-target validation is complementary, not a substitute.
- Markdown output may duplicate JSON fields and create two identities. If both are produced, JSON is the machine source and Markdown is derived or both are SHA-bound to the same capture timestamp and target.

## Constraints and Dependencies

- ECR 54 implementation, commit, push, PR, merge, deployment, and NCR closure remain unapproved.
- The capture script can operate only in the host repository/worktree and declared submodule. It must not alter `ucblogo-code`.
- Future implementation requires the normal Plan/Test Plan, independent review, aggregate QA against the exact final revision, and explicit human approval.
- Configure/binary/report capture requires named build/run artifacts but does not require or authorize any build execution in this Research stage.
- Existing historical workflow entries must remain intact; corrections append and reference the earlier result.
- The existing Python CI and PEP 8/mypy conventions apply if the tool is Python.

## Unknowns and Unverified Items

- No exact final JSON schema key names or CLI grammar is yet approved.
- No retention period or external-artifact publication policy is defined for `docs/evidence/` or raw reports.
- It is unverified whether the project will accept a new `docs/evidence/` directory or prefer stdout plus workflow-run Markdown only.
- Remote ahead/behind is not treated as authoritative without a fresh or explicitly permitted network check.
- Configure evidence file conventions differ across native build configurations and were not executed or inventoried during this read-only pass.
- Windows and macOS live Git behavior is not directly validated here; only Linux live evidence is verified.
- Whether a future capture should include host gitlink and index separately, or one normalized mismatch field, is a schema decision for Plan/Test Plan.
- NCR 43 and ECR 54 approval, revision, and closure authorities remain pending.

## Search Coverage and Limitations

Primary searches covered repository workflow contracts, Issue 43/54 live metadata/comments, host/submodule Git identity, existing Python and Node host helpers, workflow-run evidence, Pure-Logo plans/research, QA/append-only patterns, CI Python tooling, and host-layout baseline precedent.

Search terms/categories included: `Evidence Identity`, `evidence identity`, `gitlink`, `submodule`, `dirty`, `mismatch`, `stale`, `SHA-256`, `configure`, `binary`, `report`, `capture`, `snapshot`, `qahandoff`, `retrocheck`, `grader`, `timeout`, `watchdog`, and `retention`. Two broad focused searches beyond the last material changes found no additional implementation pattern or script.

No source build, configure, test, browser, native runtime, or live upstream mutation was performed. GitHub issue and comment metadata was read live, but no issue/label/comment mutation was made.

## Planning Handoff

Decision questions for the planning agent:

1. Does the maintainer accept a Python capture tool plus Markdown template and canonical JSON, or is Markdown-only documentation preferable for process simplicity?
2. Is machine evidence stored in `docs/evidence/<task-id>/<UTC-ISO>.json`, or should stdout plus the existing workflow-run Markdown be the only durable destinations?
3. Which exact configure/binary/report fields are mandatory for source-only, build-only, and runtime-test cards?
4. What dirty-submodule and dirty-host policy is accepted for PASS; the recommended default is fail-closed/`BLOCKED`.
5. How will the script validate repository owner/name in worktrees with SSH vs HTTPS remotes?
6. Should ahead/behind tracking be part of capture or remain outside the source/build identity plane?

Verified planning constraints:

- Use Python 3.12 standard library and existing unittest/strict-mypy CI patterns.
- Keep the existing Logo grader and timeout/watchdog semantics out of scope.
- Preserve historical Markdown and append corrections/superseding entries.
- Do not mutate `ucblogo-code`, configure/build it, or perform push/PR/upstream activity.
- Treat missing/mismatch/dirty/stale identity as BLOCKED by default; no stale PASS inheritance.

## Proposed Deviations and Check Reduction

- No deviation from the shared workflow is supported.
- No check reduction is recommended.
- A useful future deviation would be narrower only after implementation: test capture unit cases in Linux CI only, with macOS/Windows as portable static or optional-platform coverage. This is not a check reduction because browser/native timeout behavior remains separately out of scope and must not be substituted for capture coverage.

## Upstream Maintainer Brief Candidate

- A reusable host-only evidence capture would give workflow and Test Plan runs an exact, auditable record of repository/worktree/HEAD/gitlink/submodule state, configure/binary/report identity, hashes, and UTC time.
- Upstream may welcome it because it prevents stale or mismatched evidence from being mistaken for a passing result, while adding no Logo language, runner, C, Makefile, fixture, build, timeout, watchdog, or deployment behavior.
- Compatibility: host-only, read-only, standard-library Python, with machine JSON and existing Markdown QA cards; no changes to the existing Logo grader or `ucblogo-code`.
- Evidence still needed: final approved JSON schema/CLI, durable destination/retention decision, and the live implementation/review/QA gate against an exact clean or explicitly approved baseline.

## Sources

1. n1ywb-1/ucblogo-copilot, ECR 54: https://github.com/n1ywb-1/ucblogo-copilot/issues/54
2. n1ywb-1/ucblogo-copilot, NCR 43: https://github.com/n1ywb-1/ucblogo-copilot/issues/43
3. ECR 54 code-review/research-stage comments: https://github.com/n1ywb-1/ucblogo-copilot/issues/54#issuecomment-7605629553 and https://github.com/n1ywb-1/ucblogo-copilot/issues/54#issuecomment-7605972098
4. NCR 43 human/ECR linkage comments: https://github.com/n1ywb-1/ucblogo-copilot/issues/43#issuecomment-7605187470 and https://github.com/n1ywb-1/ucblogo-copilot/issues/43#issuecomment-7605629527
5. `.github/workflows/development-orchestration.md`
6. `.github/workflows/python-tooling.yaml`
7. `docs/plans/pure-logo-unit-test-grader-test-plan-draft.md`
8. `docs/workflow-runs/PURE-LOGO-GRADER-2026-12-09.md`
9. `docs/plans/pure-logo-unit-test-grader-draft.md`
10. `docs/plans/host-wrapper-layout.md`
11. `scripts/qahandoff.py`
12. `scripts/testqahandoff.py`
13. `scripts/retrocheck.py`
14. `scripts/testretrocheck.py`
15. `scripts/grade-logo-test-results.js`
16. `scripts/grade-logo-test-results.test.js`
17. `docs/research/timeout-action-feasibility-2026-12-09.md`
