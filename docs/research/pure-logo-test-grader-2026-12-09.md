# Research Findings: Pure Logo Test Grading and WASM/Native Runner Applicability

**Status:** Partial
**Researched:** 2026-12-09 (UTC)
**Question:** Which WASM/native runner and primitive capabilities already exist, and what is the smallest viable boundary between a pure-Logo suite and host shell/CI grading?

**Scope and assumptions:** Read-only local evidence only. Inspected `origin/wasm`, `origin/pr3-python-grader`, `origin/pr3-python-grader-canonical`, the
experiment branch, host plans/docs/workflows, and Git refs. The task base/evidence identity was
`upstream/master 24cb7201928635cebcec4aee1833e1f5212e83a0`. No checkout, source edit, build,
test, browser run, network request, push, or PR operation was performed.

## Key Findings

1. **The existing unit suite already contains substantial pure-Logo runner logic.** It registers
   suites, runs individual tests, distinguishes `Ok`, `Failed`, and `Error`, catches errors, and
   emits an aggregate completion marker. This logic is usable on native wx and terminal and is
   present in the WASM snapshot. [E2]
2. **Text and file I/O primitives exist across native and WASM branches.** `PRINT`, `TYPE`,
   `READWORD`, `READLIST`, `READCHAR`, `READCHARS`, `OPENREAD`, `OPENWRITE`, `OPENAPPEND`,
   `SETREAD`, `SETWRITE`, `SAVE`/`SAVEL`, `LOAD`, `CLOSE`, and `ERASEFILE` are registered
   primitives. Literal text/file suites exercise them. [E3][E4]
3. **The command-line argument variable is already shared by native and browser entry points.**
   Native and WASM `main` code collect arguments after `-` into `COMMAND.LINE`; suite code
   consumes `-f` and `-x` in pure Logo. Browser URL parameters are not intended to populate
   `COMMAND.LINE`; that remains an explicit host/URL choice rather than an interpreter primitive
   change. [E5][E6]
4. **No existing status primitive changes process exit status.** `BYE` calls `exit(0)` in the
   native/WASM control path. WASM `BYE` can trigger Emscripten's abort/shutdown path, which is
   distinguishable by a host runner but is not a portable nonzero Logo exit-status mechanism.
   No `exit`, `exitstatus`, `errorlevel`, or equivalent primitive was found in the WASM
   branch. [E7]
5. **External grading is not currently performed by pure Logo.** Both the native Python branch
   and the WASM host runner parse and validate test output outside Logo. The host is responsible
   for missing/empty reports, malformed/multiline records, crash/timeout/signal handling,
   process status, CI annotations, and artifacts. [E8][E9][E10]
6. **The smallest boundary is clear:** keep suite registration, capability filtering, test
   execution, catch/error classification, and completion/result emission in Logo; keep process
   launch/timeout/signal/watchdog, report capture, parsing/validation, CI annotations, artifacts,
   and job status in the host. [E8][E9][E11]
7. **WASM portability is backend-portable, but host behavior is not.** Pure-Logo suite code can
   run on native wx, terminal, Node, and browser because the suite format and I/O primitives are
   shared. Node uses `NODERAWFS`, browser uses embedded files/IDBFS, and browser-only DOM/SVG,
   storage, URL, TestCafe, and PWA behavior is unavailable to native builds. [E12][E13]
8. **A small upstream primitive change could improve native process status, but not make browser
   CI fully pure Logo.** A native `EXITSTATUS`/`EXIT n`-style primitive could let Logo return
   suite failure without a shell wrapper. A browser would still need JavaScript/TestCafe or a
   host to observe output and turn it into CI status; browser workers have no OS process status.
   [E7][E14]
9. **100% pure Logo is plausible for suite logic and test assertions, but not for the complete
   required CI contract.** It is plausible for test selection, test setup, CATCH/error
   classification, individual statuses, completion markers, and portable file/text assertions.
   It is not plausible for 100% of required cases without a host primitive boundary for launch,
   status, timeout/crash detection, artifact capture, and CI result propagation.

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | Ref identity: experiment HEAD and requested task base are `24cb7201928635cebcec4aee1833e1f5212e83a0`; origin refs are WASM `7bb80bbda33063ef69383e5d5e4bff5957c72b7f`, Python grader `66347f491bd313b54580124b0574e93c64993431`, canonical grader `50f2ee98d0e228a4be17789b47599f5f657d367c`. Local `upstream/master` later drifted to `3eec15e8533dbf57336cceecf6299ed42b33e5c7`. | Direct observation | High | Read-only `git rev-parse`, `show-ref`, and `status`; 2026-12-09 UTC | Treat 24cb720 as the evidence base; do not silently use 3eec15e for base-sensitive conclusions. |
| E2 | `RunTests` executes each test in `CATCH`, prints `Ok`, `Failed`, or `Error`, and `RunAll` prints an overall completion marker. | Documented fact | High | `origin/wasm:tests/UnitTests.lg:27-69`, `origin/wasm:tests/UnitTests.lg:77-85` | Pure-Logo suite/result production already exists. |
| E3 | Suite code processes `COMMAND.LINE` and provides `-x`/`-f` behavior, opens/writes result files, and calls `BYE`. | Documented fact | High | `origin/wasm:tests/UnitTests.lg:140-173`; shared suite is also in `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests.lg:140-173` | Pure-Logo suite can control suite completion/report output once host arguments are supplied. |
| E4 | Text/file primitives are registered, including `print`, `type`, `readword`, `readlist`, `readchar`, `readchars`, open/set/close primitives, `save`, `savel`, `load`, and `dribble`. | Documented fact | High | `origin/wasm:init.c:275-402`, `origin/wasm:init.c:434-447`, `origin/wasm:init.c:496`; `origin/wasm:files.c:288-329`, `origin/wasm:files.c:592-663` | Text/file test assertions are portable candidates. |
| E5 | Literal file suite covers open/write/read, char buffers, multiline text, save/load, constructors, and dribble. | Documented fact | High | `origin/wasm:tests/UnitTests-Files.lg:16-32`, `origin/wasm:tests/UnitTests-Files.lg:177-336` | Broad literal-I/O suite logic is already pure Logo. |
| E6 | Native and WASM entry points put arguments after `-` in `COMMAND.LINE` and load arguments before `-`. | Documented fact | High | `origin/wasm:main.c:267-284`, `origin/wasm:webmain.c:238-255`; `origin/wasm:init.c:832-833` | Portable argument consumption exists; host launch/argument convention remains required. |
| E7 | `lbye` prepares to exit and calls `exit(0)`; no existing exit-status primitive was found in the WASM branch. | Documented fact | High | `origin/wasm:coms.c:320-355`; registration search of `origin/wasm:init.c` found no exit/status primitive | Native suite cannot itself return arbitrary failure status; browser cannot expose OS status. |
| E8 | Canonical native Python grader validates files/UTF-8, individual records, missing/empty/no-result/malformed/unknown cases, aggregates counts, emits annotations, and returns 0/1/2. | Documented fact | High | `origin/pr3-python-grader-canonical:scripts/grade-logo-test-results.py:14-23`, `:74-229`, `:248-345`; CI in `:48-66` | Strong native grading implementation, but host-side by definition. |
| E9 | The original and canonical grader branches harden malformed prefixes and multiline expected-error handling differently, with canonical work extending negative coverage. | Documented fact | High | `origin/pr3-python-grader:scripts/grade-logo-test-results.py:130-215`; canonical branch diff and tests at `origin/pr3-python-grader-canonical:tests/native/test_grade_logo_test_results.py` | Canonical branch should be primary evidence; grader still needs external parsing and exit propagation. |
| E10 | Current host CI uses Node for native grading; Python-native grading exists only on the separate canonical branch. | Documented fact | High | Host `.github/workflows/ci.yaml:135,192,214,252`; host `scripts/grade-logo-test-results.js:1-166`; host `scripts/grade-logo-test-results.test.js` | Native policy is an upstream decision boundary, not a settled implementation. |
| E11 | The WASM Node wrapper captures stdout/stderr/exit/signal/spawn/timeout and converts suite output to its own exit code. The browser/Node Logo grader detects completion, missing records, crashes, known failures, and XFAIL. | Documented fact | High | `origin/wasm:tests/acceptance/run-logo-node.js:13-65`; `origin/wasm:tests/acceptance/logo-results.js:1-114`; `origin/wasm:tests/acceptance/logo-results.test.js:11-235` | These are host responsibilities and include browser shutdown edge handling. |
| E12 | Node builds use `NODERAWFS=1`; browser builds embed files and mount IDBFS. | Documented fact | High | `origin/wasm:Makefile.am:194-220`; `origin/wasm:pre.js:45-60`; `origin/wasm:pre.js:940-958` | File I/O suite is portable at primitive level, but storage semantics differ. |
| E13 | The browser plan keeps DOM/SVG/PWA/TestCafe and browser lifecycle separate from native. | Documented fact | High | `/docs/plans/browser-node-ci.md:134-143`; `/docs/plans/wasm-upstream-integration.md:175-223` | Browser-only behavior cannot be represented as native pure Logo. |
| E14 | Known Node stdin/EOF issues and a Node `LiteralDribble` boundary remain unresolved; browser stdin is event-driven and has no EOF. | Direct observation / historical documented fact | High for the evidence, Medium for remaining repair | `/docs/plans/node-stdin-io.md:7-34`; `/docs/plans/historical-native-build-evidence.md:578-607`; `/docs/plans/historical-native-build-evidence.md:630-645` | Text input and exit behavior need host-specific C/JS investigation or primitive/C fixes; not pure Logo alone. |

## Options and Trade-offs

| Option | What remains pure Logo | What remains host-side | Main trade-off |
| --- | --- | --- | --- |
| **A. Keep existing Logo suite; external native and WASM grading** | Test suite, individual status emission, capability skips, catch/error classification, and file/text assertions | Launch, timeout, report capture, parsing, exit propagation, CI annotations/artifacts | Lowest interpreter change; strongest existing evidence; external grader needed for reliable CI. |
| **B. Add suite-native exit/report primitive(s)** | Suite could set an exit/failure status and possibly emit a machine-readable summary | Browser/Node runner still must observe and map status; native shell still needs launch/report capture | Removes one grading step for native status but is not browser-equivalent and requires upstream C/API approval. |
| **C. Move more suite logic into Logo and have host treat text-only completion** | Suite is authoritative for pass/fail and completion | Host only detects process-level crashes/timeouts and artifacts | Risks weaker setup validation and OS-independent crash detection; still not 100% host-free. |

## Conflicts and Counterevidence

- Host plans previously proposed native Python/Pillow tooling; current host CI still grades native
  files with Node. The canonical Python branch is a strong candidate but remains a separate
  upstream PR pending disposition. [E9][E10]
- A recent host report records 75/75 Node suite results with a known `LiteralDribble` missing
  boundary and 105/105 native object-suite results on separate snapshots. This is evidence of
  suite strength, not evidence that external grading can be removed. [E14]
- `origin/wasm` is not a descendant of current upstream master and is intentionally divergent:
  the frozen snapshot is a static integration source, not a fresh native baseline.
- The task branch and base both match `24cb720`, while local `upstream/master` later moved to
  `3eec15e`. This is a stale-ref/worktree caveat and may invalidate subsequent comparisons if
  the ref changed after evidence capture.

## Constraints and Dependencies

- Native wx/terminal Python policy is upstream-gated; WASM tooling may use JavaScript/Node.
- The suite assumes no-objects builds skip OOP via `kindof` capability checks. A no-objects suite
  must distinguish setup validity from test failure.
- `LiteralDribble` is a known Node/browser result-format issue; it is not a basis for claiming
  100% suite portability without a host fix or test correction.
- Browser `BYE`/shutdown and Node stdin/EOF are runtime-lifecycle concerns, not pure-Logo suite
  assertions.
- Host CI needs to preserve raw reports and artifacts even when the run step fails; grading needs
  to run with `if: always()` semantics.

## Unknowns and Unverified Items

1. No live PR/CI status or browser run was queried; the report does not substitute for a live
   CI verdict.
2. No build or test was run, per the stop guard.
3. Exact browser behavior for the Node stdin/EOF fixes and final `BYE` status remains unverified
   in this read-only pass.
4. Upstream disposition of native Python/Pillow and an exit-status primitive is unknown.
5. It is unknown whether an upstream exit primitive can be designed without breaking browser
   lifecycle semantics or existing native `BYE` behavior.

## Search Coverage and Limitations

Searched local Git refs and trees for text/file primitives, command-line handling, exit
behavior, WASM/Node filesystem flags, suite statuses, result graders, CI workflows, TestCafe,
and Node/browser runners. Host search terms included `grade-logo-test-results`,
`test:logo:node`, `test:runner:browser`, `NODERAWFS`, `process.exit`, `exitCode`, `argv`,
`COMMAND.LINE`, `DRIBBLE`, `READWORD`, and `READCHAR`. No external web search or network
operation was used. The branch inventory was intentionally bounded to the named refs and relevant
host docs. Search stopped when the central boundary and counterexamples were covered.

## Planning Handoff

Decision questions for planning:
- Should native CI use Python or retain Node/JS for grading?
- Is a new native exit-status primitive a real requirement, or is report+shell exit sufficient?
- Which suite cases are truly portable, and which remain backend/XFAIL/browser-only?
- How will missing completion, timeout, signal, crash, and malformed result be distinguished?
- Should browser suite execution remain a separate host/TestCafe fixture rather than a Logo
  `.lg`-only job?

Planning constraints:
- Preserve pure-Logo suite logic and status format.
- Keep OS, browser, timeout, CI, and artifact concerns outside the suite.
- Do not treat process exit 0 or aggregate text as substitute evidence.
- Retain setup-valid capability checks and individual result records.
- Document and isolate known XFAIL/browser-only cases.

## Upstream Maintainer Brief Candidate

- **Logo need:** Preserve and broaden portable suite assertions for text I/O, files, command-line
  arguments, and individual result reporting across native and WASM targets.
- **Why upstream may welcome it:** The suite already produces useful `Ok/Failed/Error` evidence,
  and a host-neutral boundary could remove duplicated grader logic while retaining native and
  browser-specific checks.
- **Compatibility boundary:** Suite logic and file/text primitives can be shared; native
  exit/status, browser/Node lifecycle, filesystem backend, artifacts, timeout, and CI are host or
  runtime concerns.
- **Evidence still needed:** Upstream disposition of native Python policy, a defensible exit-status
  primitive if desired, fresh Node stdin/EOF and browser shutdown results, and live CI/browser
  validation.

## Sources

- `/home/jeff/ucblogo-copilot/ucblogo-code: origin/wasm`, commit `7bb80bbda33063ef69383e5d5e4bff5957c72b7f`
- `/home/jeff/ucblogo-copilot/ucblogo-code: origin/pr3-python-grader`, commit `66347f491bd313b54580124b0574e93c64993431`
- `/home/jeff/ucblogo-copilot/ucblogo-code: origin/pr3-python-grader-canonical`, commit `50f2ee98d0e228a4be17789b47599f5f657d367c`
- `/home/jeff/ucblogo-copilot/ucblogo-code: experiment/pure-logo-test-grader`, commit `24cb7201928635cebcec4aee1833e1f5212e83a0`
- `/home/jeff/ucblogo-copilot/.github/workflows/ci.yaml`
- `/home/jeff/ucblogo-copilot/scripts/grade-logo-test-results.js`
- `/home/jeff/ucblogo-copilot/scripts/grade-logo-test-results.test.js`
- `/home/jeff/ucblogo-copilot/docs/plans/browser-node-ci.md`
- `/home/jeff/ucblogo-copilot/docs/plans/node-stdin-io.md`
- `/home/jeff/ucblogo-copilot/docs/plans/wasm-upstream-phase-1.md`
- `/home/jeff/ucblogo-copilot/docs/plans/wasm-upstream-integration.md`
- `/home/jeff/ucblogo-copilot/docs/plans/historical-native-build-evidence.md`
