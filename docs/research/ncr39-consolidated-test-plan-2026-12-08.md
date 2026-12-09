# Research Findings: NCR 39 Consolidated Research and Test Plan

**Status:** Partial
**Researched:** 2026-12-08 (UTC)
**Question:** What is the exact NCR 39 red/green evidence, source and restack identity, Ubuntu configure/test requirements, and residual risk for a human-reviewed Phase 1 PR 3.5/PR 4 handoff?
**Scope and assumptions:** Read-only consolidation for NCR 39. The source repository is `jrincayc/ucblogo-code`; the canonical host repository is `n1ywb-1/ucblogo-copilot`; the exact source worktree is `/home/jeff/ucblogo-copilot/ucblogo-code`; the branch is `p1-pr3-5-posix-termios`; and the exact target base/HEAD is `50f2ee98d0e228a4be17789b47599f5f657d367c`. This pass consulted only the three supplied reports and the relevant source/configuration/build files, plus public PR and Actions records for exact identity verification. Issue 237 Problem1/Problem2 and PR/mutation work were not consulted. No source, test, workflow, plan, host workflow, branch, commit, PR, CI run, or issue was mutated.

> **Stage gate:** Research and Test Plan evidence are consolidated. Implementation, restacking, building, testing, commits, pushes, and PR actions remain blocked pending human review. No QA PASS or implementation approval is asserted.

## Key Findings

1. **The exact PR 292 red evidence is setup-valid and terminal-specific.** Actions run `47847853086`, attempt 1, on PR 292 head `3a8afbff0996b4d7b6d84041b4811377b69b8948`, completed overall as `failure` on 2026-12-07 UTC. Terminal job `146728320549` ran on `ubuntu-latest`, failed in the `Build Logo` step, and skipped `Run Tests` and `Grade Tests`; terminal artifact upload also failed because no result file was available. [E2]

2. **The exact wx sibling is green.** Job `146728321028` in the same run completed successfully. Its Python-result-grader unit test, build, UnitTests, grading, and archive steps all passed. Artifact `16071702974` was retained. [E3]

3. **The red/green split is not a suite failure.** The terminal job never reached UnitTests or the Python grader, so run `47847853086` is evidence of a setup/compile defect only. The wx job's successful archive and the existing Phase 1 evidence establish green regression baselines, but the 94-result count is not the count produced by the terminal side of the red run. [E2-E3, E8]

4. **Ubuntu configure/output evidence distinguishes the APIs.** `configure.ac:129` checks both `termios.h` and `termio.h`. The PR 292 public verification and prior advisory describe Ubuntu as detecting `termios.h` and not `termio.h`. The PR 292 terminal job then fails at `term.c` under that macro mismatch. [E2, E6]

5. **The source worktree currently contains a pre-existing repair-shaped hunk, not a committed source fix.** HEAD is exact commit `50f2ee98d0e228a4be17789b47599f5f657d367c`, and only `term.c` is dirty. The dirty diff adds 20 lines: macro-separated `struct termios`/`struct termio`, `tcgetattr`/`tcsetattr`, and `TCGETA`/`TCSETA` branches. This hunk is outside PR 292 and must remain excluded from the consolidated evidence/implementation handoff. [E5]

6. **The live PR identities conflict with the stale restack identity.** PR 291 live head is `50f2ee98d0e228a4be17789b47599f5f657d367c`; PR 292 live head is `3a8afbff0996b4d7b6d84041b4811377b69b8948`. `93b239b2f8b6070262564df2dff9324ce3020649` is their merge-base and an ancestor of both, not the live PR 291 head. PR 291 and PR 292 are siblings. [E9]

7. **PR 292's terminal patch is workflow-only, but the restack delta is not merely a 47-line append onto live PR 291.** Commit `3a8afb` changes only `.github/workflows/ci.yaml` and adds 47 terminal-job lines. A direct live-PR-291-to-PR-292 workflow diff also changes the wx timeout from 10 to 5 and contains 48 insertions/1 deletion. A restack must preserve the live PR 291/Python-grader state and reconcile that timeout. [E10]

8. **`94/94` and Python-grader evidence are available, but not all at the same red boundary.**

   - PR 291 run `47872337453`, head `50f2ee98d0e228a4be17789b47599f5f657d367c`, is green; its public PR body records 25/25 Python grader unit tests and 94 native UnitTests with 94 passed, 0 failed, 0 errors, and 0 issues. [E8]
   - Run `47847853086`'s wx sibling is also green and has successful Python-unit, Run Tests, Grade Tests, and archive steps, but the red terminal job did not run UnitTests or grading. [E2-E3]
   - PR 292's public body reports a local Linux Mint 94/94 terminal objects result and a Python grader return of 0, but Linux Mint is separate from the red Ubuntu run and does not prove the termio-only fallback. [E8]

9. **A direct legacy `termio.h`-only compile/behavior check remains unverified.** Mint evidence demonstrates a successful environment with legacy `termio.h` available, but Mint may also provide `termios.h`, so it does not prove selection of the `HAVE_TERMIO_H` fallback branch. [E11]

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | PR 291 live head is `50f2ee98d0e228a4be17789b47599f5f657d367c`; PR 291 is open/draft with canonical branch `pr3-python-grader-canonical`. | Documented fact | High; exact public PR API | [PR 291 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/291), 2026-12-08 UTC | Defines the live PR 3.5 predecessor identity and the current green Python-grader baseline. |
| E2 | PR 292 live head is `3a8afbff0996b4d7b6d84041b4811377b69b8948`. Run `47847853086` failed overall; terminal job `146728320549` failed in `Build Logo`; Run Tests and Grade Tests were skipped; archive failed. | Documented fact | High; public run/jobs APIs agree with the exact head and step conclusions | [Run 47847853086](https://api.github.com/repos/jrincayc/ucblogo-code/actions/runs/47847853086); [run jobs](https://api.github.com/repos/jrincayc/ucblogo-code/actions/runs/47847853086/jobs); exact run start 2026-12-07T14:56:18Z | Supplies the exact setup-valid red evidence. |
| E3 | In run `47847853086`, wx job `146728321028` completed successfully, including Python grader unit test, build, UnitTests, grading, and archive steps. | Documented fact | High; exact public jobs API | [wx job 146728321028](https://github.com/jrincayc/ucblogo-code/actions/runs/47847853086/job/146728321028); run 2026-12-07 UTC | Supplies the exact green sibling. |
| E4 | PR 291 run `47872337453`, job `146814856926`, live head `50f2ee98d0e228a4be17789b47599f5f657d367c`, completed successfully. | Documented fact | High; public run/jobs API | [PR 291 run](https://api.github.com/repos/jrincayc/ucblogo-code/actions/runs/47872337453); [job 146814856926](https://github.com/jrincayc/ucblogo-code/actions/runs/47872337453/job/146814856926); 2026-12-07 UTC | Supplies the green Python-grader native baseline. |
| E5 | The source worktree is branch `p1-pr3-5-posix-termios` at exact HEAD `50f2ee98d0e228a4be17789b47599f5f657d367c`; status is `M term.c` only, 20 insertions/0 deletions. | Direct observation | High; exact local Git status/diff | `/home/jeff/ucblogo-copilot/ucblogo-code`, checked 2026-12-08 UTC | Separates the pre-existing dirty hunk from committed PR revisions. |
| E6 | `term.c` HEAD uses unconditional `struct termio` and `TCGETA`/`TCSETA`; `configure.ac:129` checks both terminal headers; `Makefile.am:46-59` selects `term.c` for no-wx builds and `wxterm.c` for wx builds. | Direct observation | High; exact local source/configuration/build files | `/home/jeff/ucblogo-copilot/ucblogo-code/term.c`; `configure.ac:129`; `Makefile.am:46-59` | Defines the source/configuration branch map and the no-wx scope. |
| E7 | The pre-existing dirty `term.c` hunk restores macro branches: `HAVE_TERMIOS_H` for `struct termios`, `tcgetattr`, `tcsetattr`; `HAVE_TERMIO_H` for `struct termio`, `TCGETA`, `TCSETA`. | Direct observation | High; exact local diff | `git diff -- term.c` at 50f2ee HEAD, 2026-12-08 UTC | Identifies the protected dirty hunk and the evidence-only repair shape. |
| E8 | PR 291 public verification records 25/25 Python grader unit tests and 94/94 native UnitTests; PR 292 public verification records a local Mint 94/94 terminal result and Python grader success. | Documented fact | High for published PR verification; medium for local Mint provenance because this pass did not re-run it | [PR 291 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/291); [PR 292 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/292); 2026-12-08 UTC | Supplies green-count and grader evidence while preserving environment distinctions. |
| E9 | The merge-base of PR 291 head 50f2ee9 and PR 292 head 3a8afb is 93b239b2; 93b239b is an ancestor of both and neither live PR head is an ancestor of the other. | Direct observation | High; exact local merge-base/ancestry checks | Source worktree Git graph, 2026-12-08 UTC | Blocks claims that PR 292 is already restacked onto live PR 291. |
| E10 | Commit `3a8afb` changes only `.github/workflows/ci.yaml` and adds 47 terminal-job lines. Live 50f2ee-to-3a8afb workflow diff changes wx timeout 10→5 and adds 48 insertions/1 deletion overall. | Direct observation | High; exact commit and branch-range diffs | Local commits `50f2ee98d0e228a4be17789b47599f5f657d367c` and `3a8afbff0996b4d7b6d84041b4811377b69b8948`, 2026-12-08 UTC | Prevents loss of live PR 3 timeout/grader state and preserves the PR 4 patch scope. |
| E11 | No dedicated termios/termio or PTY fixture is present at PR 292 source head; the existing tests inventory is the grader test plus the Logo suite. | Direct observation | High; exact tracked-file inventory | `tests/native/test_grade_logo_test_results.py`; PR 292 head `3a8afb`, 2026-12-08 UTC | Separates compile/API coverage from charmode/PTY coverage. |
| E12 | PR 213's merged blob introduced the unconditional termio implementation and that blob remained unchanged at master 24cb720. PR 213 merge is `f0ca245e5215f39de7e24252fd2b1946c321c772`. | Documented fact/direct observation | High; exact merge and blob/diff evidence | [PR 213 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/213); local Git history, 2026-10-16/2026-12-07 UTC | Establishes source provenance and excludes a later master hunk. |

## Source Branch and Hunk Map

| Identity or hunk | Exact evidence | Status |
| --- | --- | --- |
| Source worktree | `/home/jeff/ucblogo-copilot/ucblogo-code` | Verified |
| Branch | `p1-pr3-5-posix-termios` | Verified |
| Live PR 291/head/base | `50f2ee98d0e228a4be17789b47599f5f657d367c` / upstream base `24cb7201928635cebcec4aee1833e1f5212e83a0` | Live PR metadata and local HEAD/base verify |
| Live PR 292/head/base | `3a8afbff0996b4d7b6d84041b4811377b69b8948` / upstream base `24cb7201928635cebcec4aee1833e1f5212e83a0` | Live PR metadata and exact commit verify |
| Stale ancestral head | `93b239b2f8b6070262564df2dff9324ce3020649` | Merge-base/ancestor only; not live PR 291 head |
| Upstream master blob | `term.c` blob `aedcf7261c56153444695abc1a069a61d55b9ef1` at master 24cb720 | Unpatched/unconditional termio at HEAD |
| PR 213 defect origin | Merge `f0ca245e5215f39de7e24252fd2b1946c321c772`; hunk removed split POSIX/sgtty branches | Verified from merge diff |
| Pre-existing dirty hunk | 20 inserted lines in `term.c`; declaration/init/charmode sections only | Protected, excluded, and not committed |
| Header checks | `configure.ac:129`: `AC_CHECK_HEADERS([termios.h termio.h ...])` | Verified |
| no-wx source selection | `Makefile.am:46-59`: WX branch uses `wxterm.c`; else branch uses `term.c` | Verified |
| Terminal CI commit | `3a8afb` adds 47 lines to `.github/workflows/ci.yaml` | Workflow-only commit |
| Restack workflow delta | wx timeout 10→5 plus terminal job in 50f2ee-to-3a8afb diff | 48 insertions/1 deletion overall |

### Exact `term.c` Dirty-Hunk Summary

At dirty worktree HEAD:

- Declaration: `#if HAVE_TERMIOS_H`, `struct termios`, `#elif HAVE_TERMIO_H`, `struct termio`.
- Initialization: termios `tcgetattr` branch; termio `ioctl(TCGETA)` fallback branch.
- Character mode on/off: termios `tcsetattr(..., TCSANOW, ...)`; termio `ioctl(TCSETA, ...)` fallback branch.

The tracked HEAD without the dirty hunk has only the unconditional `struct termio`/`TCGETA`/`TCSETA` implementation. The 20-line dirty hunk is not evidence of a committed fix or CI green state and must not be folded into a PR by this handoff.

## Test Plan

**Test-plan status:** Proposed; not approved and not executed in this Research pass.

### TP-R1: Exact Ubuntu Red Baseline

**Evidence revision:** PR 292 head `3a8afbff0996b4d7b6d84041b4811377b69b8948`.

**Expected and observed evidence:**

- Overall Actions run `47847853086` is `failure`.
- Terminal job `146728320549` is `failure` in `Build Logo`.
- `Run Tests`, `Grade Tests`, and the terminal result artifact do not become green or exist.
- wx sibling job `146728321028` is `success`.
- Public runner label is `ubuntu-latest`; the exact Ubuntu image version and raw compiler diagnostic remain unverified.

**Setup-valid distinction:** This is compile/setup red evidence. It is not evidence that 94 Logo UnitTests fail, pass, or contain individual failed/error cases.

### TP-G1: Ubuntu no-wx Termios-Only Configure and Build

**Target profile:** objects-enabled, no-wx, docs disabled, fresh isolated worktree.

Proposal:

```sh
autoreconf --install
./configure --enable-objects --enable-gitid --disable-wx --disable-docs

grep -Fx '#define HAVE_TERMIOS_H 1' config.h
! grep -Eq '^#define HAVE_TERMIO_H([[:space:]]|$)' config.h
grep -Fx '#define OBJECTS 1' config.h
! grep -Fx '#define HAVE_WX 1' config.h

make
make regenerate-help-index
```

**Required result:** Configure/build success; `HAVE_TERMIOS_H=1`; no `HAVE_TERMIO_H` definition; `OBJECTS=1`; no `HAVE_WX` definition; generated help-index step completes.

**Macro source:** Header probes are in `configure.ac:129`; no-wx source selection is in `Makefile.am:51-59`.

### TP-G2: Terminal Objects UnitTests and 94/94 Report

**Target profile:** the approved restacked terminal job hunk.

The test-plan command shape is the existing workflow shape:

```sh
cd tests
LOGOLIB="$GITHUB_WORKSPACE/logolib" \
$GITHUB_WORKSPACE/ucblogo UnitTests.lg - \
  -f "$GITHUB_WORKSPACE/terminal-unit-test-results.txt" -x
```

**Required result:** `terminal-unit-test-results.txt` exists and is individually green with 94 `Ok`, 0 `Failed`, 0 `Error`, and no report issue. The artifact remains retained on success and failure.

**Evidence note:** PR 292 local Mint evidence claims 94/94 and a grader return of 0, but no fresh Ubuntu-green run exists yet. It is not a substitute for TP-G2.

### TP-G3: Python Grader Pass

**Required checks:**

- `python3 -m unittest tests/native/test_grade_logo_test_results.py` passes 25/25.
- `python3 scripts/grade-logo-test-results.py --github-actions "$GITHUB_WORKSPACE/terminal-unit-test-results.txt"` exits 0 for exactly 94 valid `Ok` records.
- Missing, empty, malformed, unknown-status, failed, errored, and setup/no-result conditions remain rejected.

**Existing evidence:** PR 291 run `47872337453`, job `146814856926`, is green and the public PR 291 verification records 25/25 grader tests plus 94/94 UnitTests.

### TP-G4: wx 94/94 and Python-Grader Regression

**Required result:** preserve the existing wx job, build, 94/94 individual `Ok` UnitTests, successful grader unit tests, successful report grading, and artifact retention.

**Existing evidence:** run `47847853086` wx sibling `146728321028` is green, and PR 291 live run `47872337453` is green. Historical Phase 0 evidence also records master wx objects 94/94.

**Evidence boundary:** The public PR 292 run API proves wx job success and successful Run/Grade steps, but it does not expose the individual 94-count in the job metadata; count evidence comes from the PR report and historical Phase 0 report.

### TP-L1: Legacy `HAVE_TERMIO_H` Fallback

**Environment required:** a verified environment with `termio.h` available and `termios.h` absent, or an explicitly defined macro-only compile probe that independently proves the fallback branch.

**Required assertions:**

- Configure reports `HAVE_TERMIO_H=1`.
- Configure reports `HAVE_TERMIOS_H` absent for the termio-only branch.
- The fallback build chooses `struct termio`, `TCGETA`, and `TCSETA`.
- Basic charmode/terminal-state behavior is checked if a PTY fixture is available.

**Status:** Not evidenced directly. Linux Mint reports may contain both headers and therefore select `HAVE_TERMIOS_H`, not the legacy branch.

### TP-N1: Negative and Deferred Behavior

- A system with neither header is not covered by existing evidence or the proposed narrow split; configure/build behavior for that platform remains a separate decision.
- macOS/BSD, PTY, prompt/echo, charmode restoration, and Ctrl-C behavior remain outside this PR 3.5 compile/API scope.
- No PTY claim shall be inferred from 94/94 UnitTests or an Ubuntu build green.
- No no-header, no-objects, ASAN, Win32, or `sgtty` coverage is claimed here.

## Restack and Review Invariants

1. **Predecessor identity:** The exact predecessor must be approved as PR 291 live head `50f2ee98d0e228a4be17789b47599f5f657d367c`, an explicit successor, or resulting upstream master; `93b239b2f8b6070262564df2dff9324ce3020649` is not the live PR 291 head.
2. **PR 3 content:** Preserve the live PR 291 Python grader, tests, and the wx 10-minute timeout. Do not regress wx timeout to 5 minutes.
3. **PR 4 terminal patch:** Preserve the semantic 47-line terminal CI addition and the separate terminal job identity; revalidate its exact line shape after conflict resolution.
4. **Restacked scope:** Relative to the approved predecessor, PR 4 should be reviewable as terminal-CI-only rather than duplicating inherited PR 3 grader/test changes.
5. **Source exclusion:** Do not include the dirty `term.c` hunk until it is a separately approved PR 3.5 commit; do not include it as a restack mutation in this report.
6. **Compatibility exclusion:** Preserve removal of Win32/`sgtty` implementation scope; do not add suite expansion, no-objects, PTY, ASAN, PWA, or Web work.
7. **Issue exclusion:** Exclude issue 237 Problem1/Problem2 and unrelated PR/mutation work.
8. **Publication identity:** Refresh every run, job, branch, commit, diff, and PR body against the exact restacked revision before a merge readiness claim.

## Options and Trade-offs

- **Separate PR 3.5, then restack PR 4:** This gives the source defect a reviewable corrective scope and lets PR 4 remain CI-only. Trade-off: it requires predecessor and maintainer-gate reconciliation before work may proceed.
- **Fold the source split into PR 4:** This would reduce the branch count but violate the existing evidence boundary that PR 4 is CI-only and can conflate a source repair with test infrastructure.
- **Leave PR 292 on its stale 93b239b ancestry:** This preserves the current draft patch shape but is contradicted by live PR 291 identity and cannot certify the wx timeout/grader predecessor state.

No option is selected or approved here. The planning agent must address these choices without treating this report as implementation authority.

## Conflicts and Counterevidence

- **PR 291 identity mismatch:** live 50f2ee9 conflicts with the prior/stale 93b239b identity.
- **Ubuntu versus Linux Mint:** Mint may expose both headers and green 94/94, while Ubuntu exposes termios only and is red before tests. Mint does not close Ubuntu or termio-only residual risk.
- **CI-only commit versus inherited branch scope:** commit `3a8afb` is workflow-only, but the complete PR 292 branch versus upstream master is not CI-only because of inherited Phase 1 changes.
- **No maintainer approval evidence:** green CI is not a public upstream merge/review disposition. PR 291 and PR 292 remain open/draft in the public metadata.
- **Red-run count evidence:** the red terminal job has no 94/94 result; the 94/94 value belongs to green/local baselines and PR 291, not to the failed terminal job.

## Constraints and Dependencies

- Exact predecessor, restack authority, and upstream Python-policy disposition must be verified before implementation or PR mutation.
- Ubuntu no-wx verification must select `term.c` through `Makefile.am` and assert both header macros.
- Legacy fallback and charmode/PTY claims require separate environments or fixtures.
- Dirty `term.c` is a protected pre-existing hunk, and issue 237 is excluded.
- Existing wx behavior and the removal of obsolete Win32/`sgtty` code must remain intact.
- No build or test was run in this Research pass; no green state is invented from the proposed Test Plan.

## Unknowns and Residual Risks

- Exact Ubuntu runner image and raw compiler text for run `47847853086` remain unverified.
- A direct `HAVE_TERMIO_H=1`/`HAVE_TERMIOS_H`-absent compile and behavior result is unavailable.
- macOS/BSD, no-header platforms, charmode, PTY, prompt/echo, and Ctrl-C behavior are unverified.
- The exact approved PR 291 successor/predecessor, live restacked PR 292 head, and maintainer approval state are unknown.
- PR 292's stale PR 291 ancestry and wx timeout conflict require restack reconciliation.
- The 20-line dirty `term.c` hunk is repair-shaped but untested in this pass and remains uncommitted.
- Raw 94-result artifact text was not downloaded in this pass, so count claims rely on public PR verification and historical Phase 0 evidence unless a future green run retains and independently records the report.

## Search Coverage and Limitations

**Workspace documents:** the three supplied reports, `term.c`, `configure.ac`, `Makefile.am`, the Phase 1 3.5 plan, Phase 0 report, and relevant PR/tracker evidence already bounded by the reports.

**Public sources:** PR 291/292 APIs, PR 291/292 run/jobs APIs, run 47847853086 artifact metadata, and the GNU libc terminal-mode manual.

**Search terms/categories:** `termios.h`, `termio.h`, `tcgetattr`, `tcsetattr`, `TCGETA`, `TCSETA`, `HAVE_TERMIOS_H`, `HAVE_TERMIO_H`, `94/94`, PR 291/292, 50f2ee98, 93b239b2, 3a8afb, 47847853086, 47872337453, 146728320549, 146728321028, restack, no-wx, PTY.

**Network outcome:** Public GitHub API fetches for the runs, jobs, PR bodies, and artifact metadata succeeded on the first attempt. Retry count: 0/3; no network retry or network failure occurred.

**Limitations:** No project build or test was run. Raw red compile logs and raw 94-result artifacts were not downloaded; exact Ubuntu image identity was not exposed; legacy fallback and PTY behavior were not reproduced. No issue 237 or unrelated PR was consulted.

## Planning Handoff

The planning agent should address:

1. Confirm whether live PR 291 head `50f2ee98d0e228a4be17789b47599f5f657d367c` is the approved predecessor or whether upstream master/a later successor supersedes it.
2. Decide whether Ubuntu macro assertions are required in the terminal CI hunk and how legacy fallback coverage is to be represented.
3. Specify an exact green test matrix that includes no-wx termios-only configure/build, 94/94 Logo results, Python grader unit/report pass, wx 94/94, and separately labeled legacy/PTY residuals.
4. Plan the restack only after the exact approved predecessor and terminal patch conflict resolution are known.
5. Preserve the no-`term.c`/no-issue-237/no-source scope until implementation human approval is explicit.

This report does not choose a restack sequence, authorize source changes, or grant implementation approval.

## Evidence Identity Card

- **Repository identity (exact owner/name):** source `jrincayc/ucblogo-code`; host `n1ywb-1/ucblogo-copilot`
- **Worktree path (exact):** `/home/jeff/ucblogo-copilot/ucblogo-code`
- **Branch (exact):** `p1-pr3-5-posix-termios`
- **Exact artifact or commit/hash:** `docs/research/ncr39-consolidated-test-plan-2026-12-08.md`; source HEAD `50f2ee98d0e228a4be17789b47599f5f657d367c`; PR 292 head `3a8afbff0996b4d7b6d84041b4811377b69b8948`
- **Target scope (exact files/hunks/stage):** this Research/Test Plan handoff only; relevant evidence in `term.c`, `configure.ac`, `Makefile.am`, PR 291/292, and run/job IDs
- **Target revision (exact SHA or hash):** source HEAD/base `50f2ee98d0e228a4be17789b47599f5f657d367c`
- **Commands/results:** exact `git status`, `git diff -- term.c`, merge-base/ancestry, workflow diff, and public PR/Actions API reads; no build/test/source mutation
- **Checker/role:** Research specialist
- **Verdict:** Partial/consolidated; restack authority and implementation green evidence remain blocked
- **Approval state:** Human review required for implementation; no implementation approval granted
- **Linked NCR or N/A:** NCR 39
- **Timestamp (UTC):** 2026-12-08T02:18:12Z

## Stage Gate

**IMPLEMENTATION BLOCKED PENDING HUMAN REVIEW**

- Research and Test Plan: **presented, but not QA-approved or implementation-approved**
- PR 291 predecessor identity: **live evidence verified; upstream maintainer disposition unresolved**
- PR 292 red evidence: **verified setup/compile red**
- wx sibling: **verified green**
- 94/94/25/25 evidence: **available across green/prior evidence, not terminal-red evidence**
- Restack: **blocked on exact predecessor, restack authority, and workflow reconciliation**
- Issue 237: **excluded**
- Commit/push/PR/build/implementation: **not authorized**

## Upstream Maintainer Brief Candidate

- Native no-wx builds on Ubuntu currently fail in `term.c` before the terminal UnitTests job can run.
- A narrow termios/termio split would restore the POSIX terminal API while retaining an explicit legacy fallback and the existing wx behavior.
- PR 292 already provides a bounded terminal CI job; it is CI-only and should remain separate from the source portability correction.
- Compatibility should be checked with `HAVE_TERMIOS_H=1`/no `HAVE_TERMIO_H` on Ubuntu, plus 94/94 UnitTests and the Python grader; legacy and PTY coverage remain separate evidence needs.
- Residual risks are the stale PR 291 ancestry, wx timeout conflict, direct termio-only fallback, PTY/charmode coverage, and maintainer disposition of PR 291/292.

## Sources

- [PR 291 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/291)
- [PR 291 Actions run 47872337453](https://api.github.com/repos/jrincayc/ucblogo-code/actions/runs/47872337453)
- [PR 291 job 146814856926](https://api.github.com/repos/jrincayc/ucblogo-code/actions/runs/47872337453/job/146814856926)
- [PR 292 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/292)
- [PR 292 Actions run 47847853086](https://api.github.com/repos/jrincayc/ucblogo-code/actions/runs/47847853086)
- [Terminal job 146728320549](https://github.com/jrincayc/ucblogo-code/actions/runs/47847853086/job/146728320549)
- [wx sibling job 146728321028](https://github.com/jrincayc/ucblogo-code/actions/runs/47847853086/job/146728321028)
- [PR 213 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/213)
- [GNU C Library Terminal Mode Functions](https://sourceware.org/glibc/manual/latest/html_node/Mode-Functions.html)
- [NCR 39](https://github.com/n1ywb-1/ucblogo-copilot/issues/39)
- `docs/research/phase1-pr3-5-termios-advisory-2026-12-07.md`
- `docs/research/pr291-pr292-ci-reverification-2026-12-08.md`
- `docs/research/pr291-pr292-restack-identity-2026-12-08.md`
- `docs/plans/wasm-upstream-phase1-pr3-5-posix-termios-plan.md`
- `docs/plans/wasm-upstream-phase-0-report.md`
- `/home/jeff/ucblogo-copilot/ucblogo-code/term.c`
- `/home/jeff/ucblogo-copilot/ucblogo-code/configure.ac`
- `/home/jeff/ucblogo-copilot/ucblogo-code/Makefile.am`
