# Research Findings: Logo unit test harness shortcomings

**Status:** Partial
**Researched:** 2026-12-09 (UTC)
**Question:** What can upstream/master's Logo unit-test runner prove, what result states can it emit or lose, and what must remain an external grader or require a C/primitive change for a 100%-Logo replacement?

**Scope and assumptions:** Read-only static research against the Canonical Task evidence revision `24cb7201928635cebcec4aee1833e1f5212e83a0`, on branch `experiment/pure-logo-test-grader`. No build, test execution, tracked-file edit, branch mutation, or implementation was performed. “100% pure Logo” means reporting and grading logic written in Logo, using existing Logo procedures/primitives rather than a JS or Python replacement.

## Key Findings

1. **There is no `tests/test.lg` at the evidence revision.** The evidence tree contains `tests/UnitTests.lg`, suite files, `_suite-template.lg`, `_how-to.txt`, and Makefiles, but no `test.lg`. [E1]
2. **The framework has one global suite registry and one suite-setup procedure per suite.** `InstallSuite` appends `[suite title, setup procedure]` pairs to `Tests.All`; `RunAll` prints the suite count and runs each setup procedure. The current suites use `RunTests :Tests.<Suite>` rather than suites containing nested suites. [E2][E3]
3. **Ten suites are loaded and one suite list is active in `UnitTests.lg`.** Arithmetic, Bitwise, Constructors, Controls, Files, Macros, MemoryManager, OOP, Predicates, and Random are loaded. Manual list counts are 18, 6, 10, 8, 5, 3, 2, 29, 8, and 5 tests respectively (94 named test entries). [E3][E4]
4. **The individual result format is text-only and weakly structured:** `name + ellipsis + padded spaces + Ok/Failed/Error`. It records no suite totals and no machine-readable aggregate outcome. `RunAll` always prints `All tests completed.` after suite traversal, even if tests failed or errored. [E5][E6]
5. **Pass/fail/error classification has a small but real implementation.** `PrepTest` sets `Success=1, Err=0` for a returned true value, `Success=0, Err=0` for a returned false value, and `Err=1` for a caught `Error`; `RunTests` prints `Ok`, `Failed`, or `Error`. Unexpected errors produce only a generic `Error`, not the procedure's error code or message. [E7]
6. **The harness has no counters or failure flag.** It does not aggregate counts or return a final pass/fail value from `RunTests` or `RunAll`. The suite and test lists are the only in-memory inventory. [E5][E6]
7. **There is no Logo-native process exit status.** `-x` means “RunAll and call BYE”; `BYE`'s C implementation exits with status 0 and no failure argument. It does not derive status from test outcomes. Normal Logo errors also do not become a process nonzero status. [E8][E9]
8. **The CI workflow uses an external `awk` grader.** It redirects the harness output to `logo-unit-test-results.txt`, then treats every `...` line not ending in `Ok` as an error and exits on the first such line. It also times out `Run Tests` after 2 minutes and the whole job after 5. [E10]
9. **The external grade is not a complete report validator.** An empty or suite-header-only file with no `...` line passes `awk`; missing suite/test lines, duplicates, malformed names, missing status lines, and partial runs are not counted or compared with an expected inventory. A missing report file makes `awk` fail, but the result is shell/CI behavior rather than Logo status. Unknown/malformed statuses are usually detected only when they appear on a line containing `...` and do not end in `Ok`; a malformed line without that pattern can be ignored. [E10]
10. **There is no runner timeout mechanism.** The CI 2-minute step limit is enforced by the CI process manager, not by Logo; `WAIT` only delays execution and `TIME` only reports elapsed wall time. No existing primitive preempts or kills an individual test or suite. [E11][E12]
11. **Pure Logo has enough primitives to read and validate a text report, but not enough to set process status or enforce timeout.** `OPENREAD`, `SETREAD`, `READRAWLINE`, `EOFP`, `CLOSE`, `CATCH`, `ERROR`, `MEMBERP`, `COUNT`, `ITEM`, `BUTFIRST/BUTLAST`, and `EQUAL?` support line parsing, status suffix validation, counters, and aggregation. `BYE`/`THROW "SYSTEM"` provide no nonzero exit interface; `SHELL` can collect stdout but the implementation ignores `pclose` status. [E13][E14]
12. **A Logo-library replacement could improve the internal data model and text format.** It could add pass/fail/error counters, exact suite/test inventory checks, explicit status records, and a final summary/sentinel variable, all without C changes. It could also detect a missing report via `CATCH "Error [OPENREAD ...]` and print individual diagnostics. [E13][E15]
13. **C/primitive additions are still required for process-level grading semantics.** At minimum, a process exit/nonzero primitive and/or timed/preemptive test-run primitive would need C support (or an equivalent operating-system primitive). Logo's existing `SHELL` is not a substitute because its C implementation discards child status; timeout also cannot be implemented safely by `WAIT/TIME` alone. [E14][E16]
14. **Packaging omits several active suites.** `tests/Makefile.am`/generated `tests/Makefile.in` distribution lists omit `UnitTests-Control.lg`, `UnitTests-Files.lg`, and `UnitTests-Macros.lg`, although `UnitTests.lg` loads them. This is a concrete distribution weakness distinct from runner grading. [E17]
15. **Known suite weak spots include incomplete coverage and textual-only diagnostics.** The arithmetic suite explicitly marks several trig, sequence, and natural-log tests incomplete; OOP and macro suites contain TODO or intentionally regression-oriented coverage; harness output does not include expected/actual values or full caught-error text for ordinary test failures. [E18][E19]

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | Worktree is clean on `experiment/pure-logo-test-grader`; HEAD is exact evidence revision `24cb7201928635cebcec4aee1833e1f5212e83a0`. The local `upstream/master` ref was also checked and is a descendant of this revision, not the exact evidence identity. `tests/test.lg` is absent from filesystem and the exact commit tree. | Direct observation | High; exact `git rev-parse`, `git status`, `git ls-tree`, and filesystem glob. Revision commit date: 2026-12-06; preflight UTC timestamp: 2026-12-09. | `.git` via read-only Git; workspace path `ucblogo-code/tests/` | Binds all findings to the requested revision and prevents claiming a file that does not exist. |
| E2 | `_suite-template.lg` copies a title/suite name into `InstallSuite` and a setup procedure that calls `RunTests`. | Direct observation | High | `ucblogo-code/tests/_suite-template.lg:1-33` | Establishes the intended suite authoring pattern. |
| E3 | `Tests.All` is initialized empty; `InstallSuite` appends pairs; `RunAll` iterates suite pairs and invokes setup procedures. It prints suite count and a final completed banner. | Direct observation | High | `ucblogo-code/tests/UnitTests.lg:16-20,49-57` | Core control flow and lack of aggregate result. |
| E4 | The root loads ten suites and package names. Named list counts are 18/6/10/8/5/3/2/29/8/5; total 94. | Direct observation | High; manual count cross-check of suite `MAKE "Tests.*` blocks. | `UnitTests.lg:157-168`; suite files `UnitTests-Arithmetic.lg:16-41`, `Bitwise.lg:17-24`, `Constructors.lg:17-28`, `Control.lg:15-24`, `Files.lg:16-23`, `Macros.lg:15-20`, `MemMgr.lg:16-20`, `OOP.lg:15-44`, `Predicates.lg:16-24`, `Random.lg:16-23` | Inventory for report completeness and external expected-count validation. |
| E5 | `RunTests` executes each test via `PrepTest`, prints status, and recursively continues. It has no pass/fail/error counters or aggregate return. | Direct observation | High | `ucblogo-code/tests/UnitTests.lg:26-40` | Explains why individual text is the only in-run evidence. |
| E6 | Individual result line is name padded to 45 characters plus `Ok`, or indented `Error`/`Failed`; suite output has only title/text banners and no final status. | Direct observation | High | `ucblogo-code/tests/UnitTests.lg:28-38,49-57,75-83` | Exact grading format and known ambiguity. |
| E7 | `PrepTest` sets success/error global variables around a caught `IFELSE` test expression. It can distinguish returned true, returned false, and caught error, but the harness prints no caught `ERROR` list. | Direct observation | High | `ucblogo-code/tests/UnitTests.lg:65-71`; source primitive behavior `helpfiles/catch:1-12`, `helpfiles/error:1-7` | Result semantics and diagnostic weakness. |
| E8 | `-f` redirects output, `-x` sets RunAndExit, and `BYE` is called after `RunAll`. Unknown options are printed but do not set failure. | Direct observation | High | `ucblogo-code/tests/UnitTests.lg:124-154` | Invocation recipes and lack of argument validation/status. |
| E9 | C `lbye` executes `exit(0)` (except paths with a noninteractive WX variant); normal main loop exit is also `exit(0)`. Fatal/unrecoverable C errors call `exit(1)`, but that is not controlled by test outcomes. | Direct observation | High | `ucblogo-code/coms.c:316-350`; `main.c:317-320`; `error.c:108-116` | Establishes process exit limitation. |
| E10 | CI invokes `ucblogo UnitTests.lg - -f report -x`, sets two step/job timeouts, and grades with `awk`. The `awk` checks only bad `...` lines and has no line-count, suite-count, or final-banner validation. | Direct observation | High | `ucblogo-code/.github/workflows/ci.yaml:46-70` | Exact external grader behavior and false-pass/false-detection boundaries. |
| E11 | Existing primitive `WAIT` delays 60ths of a second and `TIME` returns wall time. They do not cancel work or enforce a per-test/suite deadline. | Direct observation and documented help | High | `ucblogo-code/helpfiles/wait:1-5`; `ucblogo-code/coms.c:448-462` | Timeout gap. |
| E12 | CI has a 2-minute test step timeout and 5-minute job timeout, but these limits are external process control. | Direct observation | High | `ucblogo-code/.github/workflows/ci.yaml:21-22,46-48` | Separates runner timeout from CI timeout. |
| E13 | Existing file primitives and readers can parse text line-by-line and detect EOF; `CATCH/ERROR` exposes caught error details. `READRAWLINE` preserves exact line characters. | Documented fact plus source | High | `helpfiles/openread:1-3`, `helpfiles/setread:1-4`, `helpfiles/readrawline:1-7`, `helpfiles/eofp:1-3`, `helpfiles/catch:1-12`, `helpfiles/error:1-7`; `files.c:244-244,356-368,531-559,645-654` | Supports Logo-only parsing/aggregation in principle. |
| E14 | `BYE` and `THROW "SYSTEM"` have no nonzero status interface; C `lbye` calls `exit(0)`. `SHELL` collects stdout and closes via `pclose`, but its C implementation does not return or expose child status. | Direct observation and source | High | `helpfiles/bye:1-3`, `helpfiles/throw:1-22`, `coms.c:336-350,401-445` | Defines C/primitive additions or external OS grading. |
| E15 | Logo list/string primitives provide count, item, but-first/but-last, equality, membership, and output, sufficient to implement counters, exact suffix checks, and summaries once called by the suite runner. | Documented fact plus source | High | `helpfiles/count:1-3`, `helpfiles/item:1-1`, `helpfiles/butfirst:1-1`, `helpfiles/butlast:1-2`, `helpfiles/memberp:1-4`, `helpfiles/equalp:1-16` | Library-only improvement boundary. |
| E16 | No Logo source or primitive in the examined primitive table was found that accepts an exit-code argument or an enforceable test timeout. | Direct observation; negative evidence | Medium; bounded search of primitive registration and C exit/pause/time functions, no runtime execution. | `ucblogo-code/init.c:125-469`; `rg` for `exit`, `alarm`, `setitimer`, `waitpid`, timeout. | Open implementation choice: C primitive or external process supervisor. |
| E17 | `tests/Makefile.am` and generated `Makefile.in` omit three suite `.lg` files from `EXTRA_DIST`, even though the root loads them. | Direct observation | High | `ucblogo-code/tests/Makefile.am:1-4`; `ucblogo-code/tests/Makefile.in:235-239`; root loads are in `UnitTests.lg:157-168` | Distribution/release risk. |
| E18 | Arithmetic marks trig and sequence procedures as `Incomplete`; OOP has TODOs for object-method syntax. Other suites include direct and error-conversion regression cases. | Direct observation | High | `UnitTests-Arithmetic.lg:31-41,119-139`; `UnitTests-OOP.lg:290-310` (TODO near file end); `UnitTests-Macros.lg:68-94`; `UnitTests-Files.lg:115-129` | Coverage gap rather than grader status gap. |
| E19 | Some suite procedures aggregate subchecks internally with `AND`, so one individual test result hides which subcheck failed or the actual/expected values. | Direct observation | Medium; source pattern repeated across suites. | `UnitTests-Arithmetic.lg:57-114`; `UnitTests-Bitwise.lg:39-86`; `UnitTests-Files.lg:49-129` | Individual diagnostics remain coarse even in a Logo-only parser. |

## Options and Trade-offs

- **Logo-library-only hardening:** improve counters, suite/test inventories, explicit status records, summary output, and the text report parser. This is feasible with existing primitives and would reduce ambiguity and strengthen individual diagnostics. It cannot produce OS nonzero status or preempt a hung test.
- **C/primitive addition:** add a process exit status primitive and a timed/preemptive test execution primitive. This would close the process-exit and timeout gaps. It is a compatibility boundary rather than a library-only change and would require platform-specific behavior to be defined carefully.
- **External process grader:** keep text and suite execution in Logo but let an operating-system/CI grader validate inventory and status and own timeout/exit. This is already the CI model (`awk`). A Logo report parser is possible but does not remove the need for an external process owner for nonzero status and timeout.
- **Hybrid contract:** improve Logo output and internal counters while retaining an external process step for missing-report, timeout, and process status. This provides a more machine-readable Logo record while preserving a reliable OS boundary.

No JS or Python replacement is assumed or proposed.

## Conflicts and Counterevidence

- **Counterevidence on pure-Logo parsing:** `READRAWLINE` and EOF/file primitives do exist, and `CATCH/ERROR` exposes caught details. Therefore parsing a text report and aggregating counts is not inherently blocked by the primitive set.
- **Counterevidence on exit:** `THROW "SYSTEM"` explicitly leaves Logo, but source/main behavior ends in an ordinary `exit(0)`, not a caller-selected status. Internal fatal C cases exit 1, but they are not test-result exits and can bypass normal grading.
- **Counterevidence on timeout:** CI timeout exists, so there is operational timeout coverage externally, but it has no Logo/individual-test granularity and a partial report can be incorrectly graded as passing if it contains no bad `...` line.
- **Unknown status:** the framework has only three emitted states, so unknown status is mainly a malformed report or future-format concern, not an outcome the current `RunTests` normally generates. The external grader's not-`Ok` rule does catch unknown statuses on `...` lines but not all malformed report forms.

## Constraints and Dependencies

- The evidence branch and revision must remain fixed for a downstream plan.
- The runner's text format is tied to `PrintTestName`, `PRINT`, and `SETWRITE`; any stronger format change should keep backward compatibility or have an explicit parser migration.
- `MAKE`/global variables are case-insensitive and harness state can be clobbered by suite/test code; a stronger harness needs ownership of its counters/status.
- The CI report archive is `logo-unit-test-results.txt` under the `tests` working directory. [E10]
- The suite distribution should include every suite loaded by `UnitTests.lg`; current packaging must be reconciled before downstream release validation. [E17]
- Runtime behavior, an actual partial report, and platform-specific timing/exit behavior remain unverified by this static pass.

## Unknowns and Unverified Items

- Actual report bytes and exact spacing for the 94-entry suite set.
- Whether a timeout or crash leaves a report file and whether a partial file can contain enough `Ok` lines to satisfy the current `awk`.
- Cross-platform behavior of `BYE`, WX noninteractive exit, and `THROW "SYSTEM"`.
- Whether `-f` and `-x` combinations behave identically with all supported shells/platforms.
- Whether a future pure-Logo grader can close/flush/retain a report correctly in all supported build variants.
- No runtime test execution was allowed, so pass/fail/error counts, observed timeouts, and real process exit codes are not evidence from this research.

## Search Coverage and Limitations

Search terms included `test.lg`, `UnitTests`, `RunAll`, `RunTests`, `PrepTest`, `OutputFilename`, `RunAndExit`, `-x`, `-f`, `OPENREAD`, `SETREAD`, `READLIST`, `READRAWLINE`, `EOFP`, `BYE`, `SHELL`, `WAIT`, `TIME`, `CATCH`, `ERROR`, `THROW`, `exit`, `timeout`, suite names, Makefiles, and CI. Source categories: exact workspace commit tree, Git refs/status/history, Logo source C files, Logo help text, suite/template `.lg` files, Makefiles, and GitHub Actions YAML.

Stopping rule: two focused search passes found no additional machine-readable result primitive or native exit-status interface. The static scope forbids runtime confirmation. This is why the report is marked Partial.

## Planning Handoff

The next planning question is whether the smallest maintainable contract should be library-hardening plus an external process grader, or a C primitive surface in addition to library changes. Planning should treat these as separate decisions:

1. Define the Logo report grammar and expected suite/test inventory.
2. Decide whether individual diagnostics belong in the report text, in counters, or in both.
3. Decide whether process exit and timeout remain external CI/process responsibilities or become Logo primitive requirements.
4. Reconcile packaging omissions for all suites loaded by `UnitTests.lg`.
5. Preserve a compatibility view for existing CI users of `...`/`Ok`/`Failed`/`Error` text until an explicit migration is approved.

## Upstream Maintainer Brief (candidate)

- **Logo need:** add a reviewable, complete test result contract rather than relying on ad-hoc prose and external text grep.
- **Why upstream may welcome it:** it would expose pass/fail/error counts, missing suites/tests, malformed/unknown statuses, and process-gradeable outcomes with a low-risk compatibility migration.
- **Compatibility boundary:** existing `UnitTests*.lg` suites and `...` text format should remain runnable; stronger output should be additive or explicitly versioned.
- **Technology boundary:** Logo-library parsing/reporting is feasible; nonzero process exit and preemptive timeout require C/primitive or external process support, not JS or Python.
- **Evidence still needed:** actual report bytes, runtime exit codes, timeout behavior, and platform confirmation for WX/non-WX builds.

## Sources

- Workspace: `ucblogo-code/tests/UnitTests.lg`
- Workspace: `ucblogo-code/tests/_suite-template.lg`
- Workspace: `ucblogo-code/tests/_how-to.txt`
- Workspace: `ucblogo-code/tests/UnitTests-{Arithmetic,Bitwise,Constructors,Control,Files,Macros,MemMgr,OOP,Predicates,Random}.lg`
- Workspace: `ucblogo-code/tests/Makefile.am`, `ucblogo-code/tests/Makefile.in`
- Workspace: `ucblogo-code/.github/workflows/ci.yaml`
- Workspace: `ucblogo-code/files.c`, `ucblogo-code/coms.c`, `ucblogo-code/error.c`, `ucblogo-code/main.c`
- Workspace: `ucblogo-code/init.c`
- Workspace: `ucblogo-code/helpfiles/{openread,setread,readrawline,eofp,readlist,readword,catch,error,throw,bye,shell,wait,count,item,first,last,butfirst,butlast,memberp,equalp,numberp,wordp,listp}`
