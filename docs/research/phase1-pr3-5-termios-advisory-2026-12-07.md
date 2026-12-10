# Research Findings: Advisory Verification of the Phase 1 PR 3.5 Termios Repair

**Status:** Partial
**Researched:** 2026-12-07 (UTC)
**Question:** Which claims in the attached Phase 1 PR 3.5 advisory plan are verified, which identities or arithmetic are stale, and what remains unknown before maintainer or planning decisions?
**Scope and assumptions:** Read-only advisory research for the attached session plan and repository plan; no implementation planning, worker/dependency decomposition, source edits, tracked-file edits, builds, tests, commits, pushes, PRs, issues, merges, or workflow mutations. The source repository is `jrincayc/ucblogo-code` at `/home/jeff/ucblogo-copilot/ucblogo-code`; the host repository is `n1ywb-1/ucblogo-copilot` at `/home/jeff/ucblogo-copilot`.

> **Advisory status:** This report is evidence for planning only. It is non-binding and does not authorize or prescribe implementation, an upstream PR, a restack, a merge, or a workflow change.

> **Live reconciliation:** This advisory predates the merged implementation. PR 301 merged the termios correction at `46691a10f38a7598a6df77ed00c0b1a89c6eea76`, PR 293 was closed as superseded duplicate work, and PR 292 was restacked without the termios commit or PR 293 dependency.

## Key Findings

1. **PR 213 is the verified merge that introduced the present `term.c` defect.** Its public PR record is closed and merged, with base `31709330f75206b09a4acc7f0b0326e27cacc550`, head `241ad53d4940d6ac87b43a8eeae95d33ddccbccd`, and merge commit `f0ca245e5215f39de7e24252fd2b1946c321c772`. The PR is titled “Rm win32 sgtty take 2,” and it merged on 2026-10-16. [E1]

2. **The removal of the POSIX branch is exact and is confined to the cleanup scope.** The diff from PR 213’s merge base to `f0ca245` replaces `struct termios` with unconditional `struct termio`, removes `tcgetattr()`/`tcsetattr()`, replaces the POSIX branches with `TCGETA`/`TCSETA`, removes the `sgtty.h` fallback, and removes Win32 and obsolete Unix guards. Commit `bd3f5cacc8f7cc4aa3c959654ad76a1036cdb729` (“Remove obsolete terminal code”) contains the `term.c` POSIX-removal hunk; the PR 213 squash merge preserves that result. [E2–E3]

3. **No later upstream `master` commit has modified `term.c` from the PR 213 result.** The live master baseline is `24cb7201928635cebcec4aee1833e1f5212e83a0`, the `term.c` blob at both `f0ca245` and master is `aedcf7261c56153444695abc1a069a61d55b9ef1`, and `git diff f0ca245 master -- term.c` is empty. This directly supports the finding that PR 213 was the source of the present defect, rather than a later master hunk. [E4]

4. **PR 292 is an open, CI-only draft at the verified exact identities.** Its base SHA is `24cb7201928635cebcec4aee1833e1f5212e83a0`, its head is `3a8afbff0996b4d7b6d84041b4811377b69b8948`, and its branch is `pr4-terminal-objects-ci-canonical`. The terminal commit is `3a8afb`, and it adds only 47 lines to `.github/workflows/ci.yaml`; it does not change `term.c`. [E5–E6]

5. **The live PR 292 red result is setup-valid and is separate from the source defect.** Actions run `47847853086` on head `3a8afb` completed with overall `failure`. In job `146728320549`, “Build Logo” failed; “Run Tests” and “Grade Tests” were skipped; artifact upload failed because no result file was available. The sibling wx job `146728321028` passed. [E7] PR 292 and NCR 39 report that Ubuntu configure sees `termios.h` and not `termio.h`; the source mismatch is independently visible in `term.c`, which declares and calls only `struct termio`/`TCGETA`/`TCSETA`. [E8–E9]

   The public Actions API establishes runner label `ubuntu-latest`, but does not expose a raw runner-image version for this run. The raw job log endpoint returned 403 and a direct job page fetch timed out, so the exact runner image and verbatim compiler diagnostic could not be independently re-fetched in this bounded pass. The existing image evidence is therefore limited rather than contradictory.

6. **The proposed repair is structurally supported by earlier repository history.** Commit `ec6fa84c2301a5357b2096019d069d58c894c458` added a split that used `struct termios` plus `tcgetattr()`/`tcsetattr()` under `HAVE_TERMIOS_H`, and only used `struct termio` plus `TCGETA`/`TCSETA` under `HAVE_TERMIO_H`. The later PR 213 hunk removed that split and the `sgtty` fallback. GNU libc documents `tcgetattr`, `tcsetattr`, and `TCSANOW`; `tcsetattr` changes terminal attributes immediately under `TCSANOW`, and both functions return `-1` on failure. [E3, E10]

7. **PR 291 is live and green at `50f2ee98d0e228a4be17789b47599f5f657d367c`, but it remains an open draft.** PR 291’s public record is open/draft, base `24cb720...`, live head `50f2ee98...`, and mergeable with a clean merge state. Its live CI run `47872337453` completed successfully in the wx job. There are no public PR reviews or issue/review comments confirming upstream approval or a merge disposition. Thus the Python-policy gate is CI-green but not documented as maintainer-approved. [E11–E12]

8. **PR 292 is based on stale PR 3 ancestry and requires restacking.** Public PR 292 names historical head `93b239b2f8b6070262564df2dff9324ce3020649` as its canonical PR 3 ancestor. Local ancestry confirms `93b239b` is an ancestor of live `50f2ee9`, but `50f2ee9` is **not** an ancestor of PR 292 head `3a8afb`. Its live PR 3 body identity is therefore stale. [E11, E13]

   There is also a restack conflict in the existing CI hunk: the live PR 3 head `50f2ee9` sets the wx job timeout to 10 minutes, while the stale PR 292 ancestry/current head uses a 5-minute timeout. A 50f2-to-3a8 diff is not limited to the 47-line terminal job; it also contains `timeout-minutes: 10 -> 5`. A restack must preserve the live PR 3 hunk and then add/reconcile PR 4 without silently undoing newer PR 3 changes. [E13–E14]

9. **The draft’s proposed 3-point/1-task arithmetic is internally consistent, but the tracker identity and burndown records are stale.** The existing host tracker documents 541 estimated points across 82 tasks, 68 Phase 1 points across 8 Phase 1 tasks, 84 completed points after PR 290, and 457 remaining points. Adding PR 3.5 as 3 points and 1 task gives 544/83 overall, 71/9 Phase 1, 84 completed, and 460 remaining. [E15] The Phase Summary, burndown chart, and open-upstream-queue text still use pre-change totals/identity and need reconciliation with the live PR list. In particular, the tracker currently says 541/457 and lists only PR 212 and PR 289 as open, omitting open/draft PR 291 and PR 292. [E15–E16]

10. **No dedicated `termios` behavior fixture or PTY fixture is present at the PR 292 source head.** The source tree tracks only `tests/native/test_grade_logo_test_results.py` in `tests/native`; there is no `pty_terminal.py` or termios/termio source fixture in that directory. PR 292’s terminal job is therefore a setup-valid compile-and-UnitTests gate, not evidence of charmode behavior or of a successful legacy `termio.h` fallback. [E17]

## Exact `term.c` Hunk Map

The current source at `ucblogo-code/term.c` uses this header selection:

```c
#if defined(HAVE_TERMIOS_H)
#include <termios.h>
#elif defined(HAVE_TERMIO_H)
#include <termio.h>
#endif
```

The inconsistency is below that block. The current declaration is unconditional:

```c
struct termio tty_cooked, tty_cbreak;
```

The current interactive initialization is:

```c
ioctl(0, TCGETA, (char *)(&tty_cooked));
tty_cbreak = tty_cooked;
tty_cbreak.c_cc[VMIN] = '\01';
tty_cbreak.c_cc[VTIME] = '\0';
tty_cbreak.c_lflag &= ~(ECHO | ICANON);
```

The current character-mode calls are:

```c
ioctl(0, TCSETA, (char *)(&tty_cbreak));
```

for `charmode_on`, and:

```c
ioctl(0, TCSETA, (char *)(&tty_cooked));
```

for `charmode_off`.

The split described by the advisory draft and supported by `ec6fa84` would instead use:

```c
#if defined(HAVE_TERMIOS_H)
struct termios tty_cooked, tty_cbreak;
#elif defined(HAVE_TERMIO_H)
struct termio tty_cooked, tty_cbreak;
#endif
```

with POSIX initialization:

```c
#if defined(HAVE_TERMIOS_H)
tcgetattr(0, &tty_cooked);
tty_cbreak = tty_cooked;
tty_cbreak.c_cc[VMIN] = '\01';
tty_cbreak.c_cc[VTIME] = '\0';
tty_cbreak.c_lflag &= ~(ECHO | ICANON);
#elif defined(HAVE_TERMIO_H)
ioctl(0, TCGETA, (char *)(&tty_cooked));
tty_cbreak = tty_cooked;
tty_cbreak.c_cc[VMIN] = '\01';
tty_cbreak.c_cc[VTIME] = '\0';
tty_cbreak.c_lflag &= ~(ECHO | ICANON);
#endif
```

and POSIX/legacy character-mode calls:

```c
#if defined(HAVE_TERMIOS_H)
tcsetattr(0, TCSANOW, &tty_cbreak);
#elif defined(HAVE_TERMIO_H)
ioctl(0, TCSETA, (char *)(&tty_cbreak));
#endif
```

and:

```c
#if defined(HAVE_TERMIOS_H)
tcsetattr(0, TCSANOW, &tty_cooked);
#elif defined(HAVE_TERMIO_H)
ioctl(0, TCSETA, (char *)(&tty_cooked));
#endif
```

This hunk map is a verification of the draft’s described direction, not an implementation patch or implementation authorization. It also does not add a branch for systems with neither `HAVE_TERMIOS_H` nor `HAVE_TERMIO_H`.

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | PR 213 is closed/merged; exact base, head, merge commit, title, merge date, 11 commits, and 21 changed files. | Documented fact | High; GitHub PR REST record and local ref identity agree. | [PR 213 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/213), 2026-10-16 | Establishes the exact PR scope identity. |
| E2 | The PR 213 diff removed POSIX termios and sgtty branches while changing `term.c` to unconditional termio/TC ioctls. | Direct observation | High; exact parent-to-merge diff. | Local Git history: `31709330...` to `f0ca245... -- term.c`, workspace path `ucblogo-code/term.c` | Shows that PR 213 merge scope contained the source defect. |
| E3 | Commit `bd3f5c` removed POSIX/sgtty branches; prior commit `ec6fa84` added `HAVE_TERMIOS_H` selection. | Direct observation | High; exact commit diffs. | Local Git commits `bd3f5cacc8f7cc4aa3c959654ad76a1036cdb729` and `ec6fa84c2301a5357b2096019d069d58c894c458` | Separates cleanup intent from accidental POSIX loss. |
| E4 | `term.c` blob is unchanged from PR 213 merge commit through master `24cb720`. | Direct observation | High; same blob SHA and empty diff. | Local Git: `f0ca245...:term.c`, `24cb720...:term.c`; source workspace | Excludes later master history as the origin of the current blob. |
| E5 | PR 292 exact base/head/branch/status, five commits, three changed files, and 47-line terminal commit scope. | Documented fact | High; PR REST record plus local commit diff agree. | [PR 292 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/292); local commit `3a8afbff0996b4d7b6d84041b4811377b69b8948` | Binds red evidence and restack work to exact revisions. |
| E6 | PR 292 adds the `terminal_objects` job; it does not modify `term.c`. | Direct observation | High; exact commit stat/diff. | Local source commit `3a8afb`; [workflow](https://github.com/jrincayc/ucblogo-code/blob/3a8afbff0996b4d7b6d84041b4811377b69b8948/.github/workflows/ci.yaml) | Confirms PR 292 is CI-only rather than a source fix. |
| E7 | Run `47847853086` failed overall; terminal job `146728320549` failed in Build Logo, skipped tests/grading, and lost its artifact; wx sibling passed. | Documented fact | High; Actions run/job API. | [Run 47847853086](https://api.github.com/repos/jrincayc/ucblogo-code/actions/runs/47847853086); [run jobs API](https://api.github.com/repos/jrincayc/ucblogo-code/actions/runs/47847853086/jobs) | Verified setup-valid red stage and sibling wx green. |
| E8 | NCR 39 records the mismatch, exact red revision, and pending corrective scope. | Documented fact | High for filed evidence; medium for machine-verbatim compile log because raw log was inaccessible. | [NCR 39](https://github.com/n1ywb-1/ucblogo-copilot/issues/39), 2026-12-07 | Supplies the forward defect record and residual risk. |
| E9 | Current source has `termios.h`/`termio.h` include selection but unconditional `struct termio` and `TCGETA`/`TCSETA` operations. Configure independently checks both headers. | Direct observation | High; source and configure files agree. | `ucblogo-code/term.c:32-36,75,108-112,158-168`; `ucblogo-code/configure.ac:129` | Explains the Ubuntu header/API mismatch. |
| E10 | POSIX APIs use `struct termios`, `tcgetattr()`, `tcsetattr()`, and `TCSANOW`; failures return -1. | Documented fact | High; authoritative libc manual. | [GNU C Library Terminal Mode Functions](https://sourceware.org/glibc/manual/latest/html_node/Mode-Functions.html) | Supports the compatibility interpretation of the proposed split. |
| E11 | PR 291 live head `50f2ee9` is open/draft, has clean mergeability, 11 commits and three changed files, and live CI run `47872337453` passes. | Documented fact | High; PR and Actions APIs agree. | [PR 291 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/291); [run 47872337453](https://api.github.com/repos/jrincayc/ucblogo-code/actions/runs/47872337453) | Establishes live PR 3 identity and CI status. |
| E12 | PR 291 has no public reviews or issue/review comments. | Direct observation | High; public review/comment endpoints returned no entries. | [PR 291 reviews](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/291/reviews); [PR 291 comments](https://api.github.com/repos/jrincayc/ucblogo-code/issues/291/comments) | Maintainer Python-policy disposition remains unverified. |
| E13 | PR 292 does not contain live PR 3 head `50f2ee9`; it contains historical `93b239b`. | Direct observation | High; Git ancestry check. | Local Git refs/ancestry for `93b239b2...`, `50f2ee98...`, `3a8afbff...` | Identifies the restack requirement and stale PR 292 identity. |
| E14 | A 50f2-to-3a8 diff changes wx timeout 10→5 and adds the terminal job. | Direct observation | High; exact workflow diff. | Local Git diff `50f2ee98... 3a8afbff... -- .github/workflows/ci.yaml` | Prevents a restack from silently undoing live PR 3 timeout evidence. |
| E15 | Existing totals and PR 290 progress are internally verifiable. | Direct observation | High; host planning files agree. | `docs/plans/wasm-upstream-integration-pr-tracker.md:9-16,109-158`; `docs/plans/wasm-upstream-integration-progress.md:48-62` | Supports, with one reconciliation, the proposed 544/83/71/9/460 arithmetic. |
| E16 | Tracker’s open queue/burndown text omits PR 291/292 and is pre-PR-3.5. | Direct observation | High; exact text/links. | `docs/plans/wasm-upstream-integration-pr-tracker.md:12-16,264-283,304-317` | Identifies stale identity/arithmetic reconciliation scope. |
| E17 | PR 292 source inventory contains the grader test, not a termios or PTY fixture. | Direct observation | High; tracked-file inventory. | Local source `tests/native/test_grade_logo_test_results.py`; `git ls-files tests/native/` at `3a8afb` | A compile gate exists, but behavior coverage is absent. |

## Options and Trade-offs

### 1. Restore a narrow POSIX/legacy macro split

The repository’s prior `ec6fa84` evidence supports a two-API split:

- `HAVE_TERMIOS_H`: `struct termios`, `tcgetattr()`, `tcsetattr(..., TCSANOW, ...)`;
- `HAVE_TERMIO_H`: `struct termio`, `TCGETA`/`TCSETA`.

Trade-off: this removes the Linux/Ubuntu compile mismatch while preserving legacy termio support and avoids reintroducing Win32 or `sgtty`. It does not by itself prove charmode behavior, macOS/BSD behavior, or the legacy fallback. It also leaves an unspecified behavior for platforms that provide neither header.

### 2. Retain PR 292 as the compile regression gate

PR 292 already adds a no-wx, objects-enabled Ubuntu job that compile-checks `term.c` and is red before UnitTests. It can expose the same mismatch after a source correction.

Trade-off: the workflow currently asserts objects and absence of wx but does not explicitly assert `HAVE_TERMIOS_H` or absence of `HAVE_TERMIO_H`. A compile green result proves the selected environment is buildable, but not charmode behavior or exact macro selection unless added assertions or preprocessor evidence are retained.

### 3. Keep PTY/charmode behavior as separate coverage

A dedicated PTY fixture would exercise character mode, prompt/echo, and redirected stdio, whereas the terminal job mainly proves build and suite loading.

Trade-off: this better addresses behavior, but it exceeds the compile/API defect in term.c and belongs to the separate PTY scope identified by the existing Phase 1 plan. It should not be conflated with or assumed complete by PR 292 or PR 3.5 evidence.

### 4. Define behavior for systems with neither header

The historical broad fallback included `sgtty`; the PR 213 cleanup removed it. The narrow proposed fix as written does not state whether no-header/non-POSIX systems get a compile guard, a no-op charmode path, or a configure-time rejection.

Trade-off: sgtty restoration would reverse explicit cleanup intent and may expand the source scope. A compile guard or no-op would be narrower but changes behavior and must be compatible with existing platform expectations. This is a planning decision, not verified by the current evidence.

## Conflicts and Counterevidence

- **No counterevidence disputes PR 213 as the source of the present blob.** The exact master blob is identical to the PR 213 merge blob, and no later master `term.c` diff exists.
- **The proposed split is narrower than the pre-PR-213 implementation.** Commit `ec6fa84` also retained an `sgtty` fallback in the final `else`. Restoring only POSIX termios and termio fallback would preserve the PR 213 cleanup rather than restore every pre-213 hunk.
- **PR 292’s live identity is internally contradictory.** It claims historical `93b239b` as the canonical PR 3 head, while PR 291 now points to live `50f2ee9`. Local ancestry confirms the old head is stale.
- **PR 292 has a timeout conflict in its restack delta.** It would regress live PR 3’s 10-minute timeout back to 5 unless restack reconciliation preserves PR 3.
- **The exact Ubuntu 26.04 image is not machine-verifiable from the failed-run API.** Public run metadata says `ubuntu-latest`; separate workspace evidence associates another native run with Ubuntu 26.04.1, while the CI skill calls 26.04 a known failure environment. It is reasonable, but not exact PR 292 evidence, to infer that PR 292 used that image family.
- **The local Linux Mint pass is not independently reproduced in this research.** PR 292 and its NCR state that the exact head passes on Mint because both headers are available, and local `config.h` confirms both macros on the existing environment, but no build was run in this pass.
- **PR 291 CI success is not maintainer policy approval.** It is an open/draft PR with green wx CI and no recorded public review or disposition.

## Constraints and Dependencies

- The defect repair must distinguish POSIX `termios.h` from legacy `termio.h`; header presence, not the presence of another Unix header, determines which state type and API can compile.
- The existing `term.c` include block already prefers `HAVE_TERMIOS_H`, but the declaration and operations ignore that macro and are unconditionally termio. These hunks must agree in any repair.
- The obsolete Win32 terminal modules and `sgtty.h` fallback remain removed at master. Reintroducing them conflicts with the cleanup scope.
- PR 292 cannot become merge-ready until the source defect is separately repaired and PR 292 is restacked onto the approved predecessor. It must retain the same 47-line terminal job concept and preserve live PR 3 hunk identity.
- PR 291/Python tooling must be dispositioned before the Phase 1 native stack is considered authorized. PR 291 currently has green CI but unresolved upstream approval.
- Charmode behavior, legacy Unix compile coverage, macOS/BSD behavior, and PTY behavior need distinct evidence; they are not proven by an Ubuntu compile and UnitTests result.
- The exact implementation/fixture scope may require upstream review. This report makes no implementation or approval determination.

## Unknowns and Unverified Items

- The raw `47847853086` compile log and exact compiler diagnostic were not accessible to this pass.
- The exact runner-image version for `47847853086` was not exposed by the public run/job API.
- Whether upstream master or a PR 3.5 successor is the final predecessor of PR 292 remains unknown until PR 291/3.5 disposition and live identities exist.
- Whether the maintainer expects explicit `HAVE_TERMIOS_H`/absence-of-`HAVE_TERMIO_H` assertions in PR 292 remains unknown.
- A direct legacy `termio.h` compile check is not evidenced.
- A macOS/BSD compile or behavior check is not evidenced.
- The charmode behavior consequence of switching between POSIX and legacy APIs is not directly tested.
- It is not known whether systems with neither header require a configure-time rejection, no-op fallback, or some other compatibility behavior.
- Upstream maintainer disposition of PR 291/Python tooling is not publicly recorded in reviews/comments, so gate status is unresolved despite green CI.
- No restacked PR 292 head or PR 3.5 head exists, so future SHAs cannot inherit approval or evidence from `3a8afb` or `24cb720`.

## Residual Risk

- **Compile-only coverage could miss terminal behavior.** An Ubuntu green build would establish macro/API compilation but not character-mode restoration or PTY semantics.
- **Legacy fallback coverage could regress.** Mint likely provides both headers, while Ubuntu provides termios only; older Unix/macOS variants may expose different types or macros.
- **Restack churn could change PR 292 scope.** The stale 93b base and timeout conflict make an identity refresh necessary before a PR 292 review or merge claim.
- **No-header platforms are not covered by the attached hunk description.** A narrow fix should avoid reintroducing obsolete sgtty without silently making unsupported configurations ambiguous.
- **Stale tracker identities can compound rebase or approval errors.** The PR 291/292 open queue and the 541/457/84 evidence must not be presented as reconciled until the host documentation reflects live identities.

## Planning Handoff

The planning agent should address these decision questions:

- Is a separate PR 3.5 source correction warranted before PR 4 is restacked, and if upstream PR 291 is merged or superseded, what exact predecessor becomes authoritative?
- Should PR 292 add explicit header-macro assertions, or is the no-wx build sufficient as a compile fixture?
- Is legacy `termio.h` fallback compile coverage required on an available old-Unix/system environment, or should it remain an explicitly residual compatibility claim?
- How should a system with neither `termios.h` nor `termio.h` behave, without restoring Win32/`sgtty` code?
- Does charmode behavior require a PTY fixture now, or should it remain deferred to the separate PR 6 scope?
- What exact live PR 291/PR 292 review or policy disposition will satisfy the native-Python gate?
- How should host tracker totals and identities be reconciled once live PR 3.5/PR 4 heads exist?

This report does not select an implementation sequence, define a worker/dependency decomposition, or grant approval. It is an advisory evidence handoff only.

## Upstream Maintainer Brief (Advisory and Non-Binding)

- **Behavior:** Native no-wx builds should use POSIX `termios` state and functions when `termios.h` is available, while retaining legacy `termio.h` operations only as an explicit fallback.
- **Why welcome:** It restores a supported no-wx terminal build path and lets the new terminal CI job reach UnitTests instead of failing in `term.c`.
- **Scope:** A narrow terminal-state correction in `term.c`, with directly necessary compile or regression evidence only.
- **Compatibility:** Preserve wx behavior and the completed removal of obsolete Win32/`sgtty` code; do not use the correction to undo that cleanup.
- **Residual risk:** Compile success would not prove charmode/PTY behavior or every Unix variant; PR 291/Python policy and the PR 292 restack onto live PR 3 also remain unresolved.

## Search Coverage and Limitations

Search terms included: `termios.h`, `termio.h`, `tcgetattr`, `tcsetattr`, `TCGETA`, `TCSETA`, `charmode`, `PTY`, PR 213, PR 291, PR 292, PR 290, `50f2ee98`, `93b239b2`, `541`, `82`, `68`, `457`, `460`, and tracker arithmetic. Source categories included public GitHub PR/API/Actions/issue records, the upstream Git commit graph and file diffs, the host planning/tracker files, the current source/configure files, and the GNU libc terminal-mode manual.

The public raw CI log and job HTML could not be fetched: the log endpoint returned 403 and the HTML page timed out. The source mechanism and public PR/job summaries were cross-checked, but this pass does not claim to have independently reproduced a build or captured the exact compiler text. No project build or test command was run.

## Sources

- [PR 213 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/213)
- [PR 208 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/208)
- [PR 290 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/290)
- [PR 291 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/291)
- [PR 292 API](https://api.github.com/repos/jrincayc/ucblogo-code/pulls/292)
- [NCR 39](https://github.com/n1ywb-1/ucblogo-copilot/issues/39)
- [PR 292 Actions run 47847853086](https://github.com/jrincayc/ucblogo-code/actions/runs/47847853086)
- [Terminal job 146728320549](https://github.com/jrincayc/ucblogo-code/actions/runs/47847853086/job/146728320549)
- [Passing wx job 146728321028](https://github.com/jrincayc/ucblogo-code/actions/runs/47847853086/job/146728321028)
- [PR 291 Actions run 47872337453](https://github.com/jrincayc/ucblogo-code/actions/runs/47872337453)
- [GNU C Library Terminal Mode Functions](https://sourceware.org/glibc/manual/latest/html_node/Mode-Functions.html)
- Local: `ucblogo-code/term.c`
- Local: `ucblogo-code/configure.ac`
- Local: `ucblogo-code/.github/workflows/ci.yaml`
- Local: `ucblogo-code/tests/native/test_grade_logo_test_results.py`
- Local: `docs/plans/wasm-upstream-integration-pr-tracker.md`
- Local: `docs/plans/wasm-upstream-integration-progress.md`
- Local: `docs/plans/wasm-upstream-phase-1.md`
- Local: `docs/plans/wasm-upstream-pr-3-python-grader.md`
