# Research Findings: Python Grader and Logo-Native Replacement Requirements

**Status:** Partial
**Researched:** 2026-12-09 (UTC)
**Question:** What behavior does the existing Python/Node/AWK result grading implement, and what can a Logo-native runner realistically and compatibly replace?
**Scope and assumptions:** Read-only submodule research at the staged revision `24cb7201928635cebcec4aee1833e1f5212e83a0`; named origin/upstream refs and their predecessor commits; the host PR 3 plan and host JavaScript predecessor. No build, test run, source edit, branch/checkout, network mutation, push, or PR. Runtime behavior is inferred from source/help/tests, not live execution.

## Key Findings

1. **The canonical Python implementation is the strictest existing result grader.** The `origin/pr3-python-grader-canonical` and `upstream/pr-291-final-head` refs are both commit `50f2ee98d0e228a4be17789b47599f5f657d367c`. Both contain `scripts/grade-logo-test-results.py` and `tests/native/test_grade_logo_test_results.py`.

   The actual ref identity verified in this pass is:

   - `origin/pr3-python-grader-canonical`: `50f2ee98d0e228a4be17789b47599f5f657d367c`
   - `upstream/pr-291-final-head`: `50f2ee98d0e228a4be17789b47599f5f657d367c`

2. **Accepted result grammar is one exact status line per test**, with surrounding line whitespace normalized:

   ```text
   Tests.Name... Ok
   Tests.Name... Failed
   Tests.Name... Error
   ```

   Canonical code requires the prefix `Tests.`, a three-dot separator, no whitespace in the test name, and a whitespace separator before the status; it recognizes only the three exact statuses. It strips surrounding whitespace and accepts CRLF. The host JavaScript predecessor is less strict about the `Tests.` prefix and canonical Python subsequently added regressions against wrong prefixes and arbitrary ellipsis prefixes.

3. **Exit behavior is clear in the canonical Python CLI:** `0` means at least one valid result record, no issues, and all records `Ok`; `1` means Failed, Error, malformed/unknown status, missing/empty/no-result/invalid UTF-8/read failure; `2` means CLI misuse or unknown option. `--help` is success.

4. **The Python grader aggregates across one or more files** and reports per-file plus aggregate `passed`, `failed`, `error`, and `issue` counts. GHA mode emits `::error` annotations for Failed/Error records and report issues, with file and line information.

5. **The Logo harness emits the raw format but is not itself a machine-gradeable runner.** `RunTests` prints the test name plus padded output and then `Ok`, `Failed`, or `Error` according to true, false, or caught-error behavior. `RunAll` prints a completion sentence, but not counts or an aggregate status. `-x` calls `BYE`, and `BYE`/native `main` exit with status `0` on Unix in the source inspected here.

6. **Timeout and partial-completion detection is not supplied by parsing alone.** The canonical grader rejects empty/no-result reports, but it does not know the expected test count or suite completion count. A report with one or more valid `Ok` records can grade success even if suites later timed out. Completion text is not currently required. CI timeout needs to be distinguished at the process/job boundary or the harness needs a completeness sentinel/count.

7. **The Python implementation is a CLI-only replacement for weak native grading, not a Logo-native result format change.** AWK handled ellipsis lines and any non-`Ok` status but did not provide individual counts or robust setup-file handling. Python adds strict parsing, file validity checks, exit codes, summaries, and GHA file/line annotations. It does not replace the UnitTests harness or define a Logo execution primitive.

8. **A pure Logo procedure can perform much of report reading and grading.** Verified primitives include `OPENREAD`, `SETREAD`, `READRAWLINE`, `READCHARS`, `EOFP`, `CLOSE`, `CATCH "Error`, list/string primitives, `IFELSE`, `FOREACH`, `WHILE`, `MAKE`/`LOCALMAKE`, and `PRINT`/`TYPE`. `READRAWLINE` preserves the exact line characters and is more suitable than `READLIST` or `READWORD` for separator/spacing validation.

9. **Pure Logo cannot, by itself, provide the canonical OS exit contract found in the current source.** `BYE` accepts no status input and source implementation calls `exit(0)` or enters an exit-0 wx path. This makes an external wrapper or an added interpreter primitive/exit interface the likely boundary for nonzero CLI/GHA status.

10. **Timeout, shell-dependent behavior, UTF-8 strictness, and GHA property escaping need explicit boundary decisions.** Logo has `SHELL`, but it is platform-dependent and is not a substitute for a portable timeout/result protocol. `READCHARS`/`ASCII`/`RAWASCII` are available for custom byte checks, but no UTF-8 decoder or encoding primitive was identified. GHA escaping and annotations can be printed from Logo, but portable line-oriented output escaping and status propagation remain to be designed.

## Evidence Identity

| Item | Exact identity | Observation |
| --- | --- | --- |
| Base evidence revision | `24cb7201928635cebcec4aee1833e1f5212e83a0` | Staged HEAD; AWK CI and Logo UnitTests, no Python grader files. |
| origin/master | `e0fa9cbe1a2c14c425d54768a35143b07e10cc81` | Initial/older Python grader tree; grader script blob `a0f113031dbfc9a1ae3cab780c44a5bb78065774`, test blob `d322032751b4a9731670aec407dc1f48f5be4846`. |
| origin/pr3-python-grader | `66347f491bd313b54580124b0574e93c64993431` | Same grader script/test blobs as `origin/master`/backups in this pass. |
| origin/pr3-python-grader-canonical | `50f2ee98d0e228a4be17789b47599f5f657d367c` | Strict final grader tree; script blob `c95b98ec2f51b89ac0afaca3befd70ba1624f537`, test blob `ecd004a6ae68ca11467d3f56baeed5c4c6d3abaf`. |
| upstream/pr-291-final-head | `50f2ee98d0e228a4be17789b47599f5f657d367c` | Identical commit and grader blobs to canonical branch. |
| upstream/master | `3eec15e8533dbf57336cceecf6299ed42b33e5c7` | No grader files at this ref. |
| backup 94ad11c | `94ad11c1da683a25017dcbb66a3ee6da36fa7c48` | Initial replacement commit name; old blob pair in this pass, not strict canonical. |
| staging backup 93b91f6 | `93b91f63b89d31c958ad4cff080fbf4a1b385a45` | Older grader blob pair. |

The all-ref scan also found Python grader/test copies on branches descended from the PR, including `ncr34-pr291-grader-fix`, `pr4-terminal-objects-ci-canonical`, and the PR 4–9 terminal/ASAN branches. Their presence was a downstream copy propagation, not an independent implementation variant. Exact named backup and canonical identities are listed above.

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | Staged revision contains AWK grading, not Python; two AWK invocations grade ellipsis/non-Ok lines. | Direct observation | High: exact current ref and workflow text. | `ucblogo-code/.github/workflows/ci.yaml` at `24cb7201928635cebcec4aee1833e1f5212e83a0`, lines 48–64; 2026-12-09 UTC. | The replacement target is confirmed at the base evidence revision. |
| E2 | UnitTests prints name/status: success, false, and caught crash map to `Ok`, `Failed`, `Error`. | Direct observation | High: exact Logo harness source. | `ucblogo-code/tests/UnitTests.lg` lines 26–38 and 65–72. | Defines existing unit-result semantics. |
| E3 | Harness accepts `-f`, `-x`, runs `RunAll`, then `BYE`; it emits a completion sentence. | Direct observation | High: exact Logo harness source. | `ucblogo-code/tests/UnitTests.lg` lines 125–154. | Separates report creation from exit/CI concerns. |
| E4 | `BYE` calls `exit(0)` or wx exit-0 path. | Direct observation | High: exact C implementation. | `ucblogo-code/coms.c` lines 316–352; `ucblogo-code/main.c` lines 317–321. | A Logo-native runner cannot return 1/2 with existing `BYE`. |
| E5 | Canonical Python accepts exactly `Ok`, `Failed`, `Error` and counts individual records. | Direct observation | High: canonical script and tests. | `origin/pr3-python-grader-canonical:scripts/grade-logo-test-results.py` lines 14–66, 74–229; `...tests/native/test_grade_logo_test_results.py` lines 88–155. | Core format/aggregate contract. |
| E6 | Canonical parser rejects wrong prefixes, arbitrary prefixes, missing ellipsis/status, malformed spacing, unknown/multiple statuses, and empty/no-result files. | Direct observation | High: canonical implementation and tests. | Canonical grader lines 132–223; tests lines 156–324. | Defines strict and negative cases. |
| E7 | Canonical parser ignores ordinary non-result text but not every arbitrary ellipsis line. | Inference from direct observation | High for tested cases; implementation is deterministic. | Canonical test lines 116–130 and 357–371; parser lines 138–163. | Logo-native scanner should distinguish known result records from diagnostics/multiline text. |
| E8 | Canonical exit is `0` all-Ok, `1` setup/test/malformed failure, `2` CLI misuse. | Direct observation | High: exact enums and `main`. | Canonical script lines 18–23 and 315–349; tests 88–92 and 373–436. | Required external contract. |
| E9 | Canonical aggregation prints per-file and aggregate counts and can grade multiple files. | Direct observation | High: exact implementation. | Canonical script lines 273–290 and 330–345; tests 410–428. | Native runner should preserve a list/counter model or wrapper. |
| E10 | GHA annotations include escaped file/line and messages for Failed, Error, and issues. | Direct observation | High: exact implementation/tests. | Canonical script lines 232–270 and 330–333; tests 438–466. | GHA concerns are mostly wrapper formatting, not test-result semantics. |
| E11 | Canonical script rejects invalid UTF-8, missing/unreadable/empty/no-result reports and computes UTF-8 failure line. | Direct observation | High: exact implementation/tests. | Canonical script lines 76–128 and 217–223; tests 285–341. | A Logo-native reader would need custom encoding/file-error handling or an external boundary. |
| E12 | The host JavaScript predecessor implements status parsing, UTF-8, CRLF, counts, multi-file aggregation, CLI exits, and GHA annotations. | Direct observation | High: exact host files. | `scripts/grade-logo-test-results.js` lines 6–150 and 153–228; `scripts/grade-logo-test-results.test.js` lines 31–165. | Historical fallback evidence: Node was also considered and is not Logo-native. |
| E13 | Host PR 3 plan calls AWK weak, mandates individual grading and explicit timeout/setup rejection. | Documented fact | High: plan text. | `docs/plans/wasm-upstream-pr-3-python-grader.md` lines 6–39 and 115–148. | Documents rationale and merge gate; no implementation by itself. |
| E14 | Browser/Node plans also require grading by records, not process exit, and timeout/crash/completion handling. | Documented fact | High: plan text. | `docs/plans/browser-node-ci.md` lines 142–148; `docs/plans/testcafe-consolidation.md` lines 181–184. | Reinforces that process exit alone is insufficient. |
| E15 | `READRAWLINE` preserves exact characters; `READLIST` and `READWORD` transform or process special characters. | Documented fact | High: authoritative help text. | `ucblogo-code/helpfiles/readrawline`, `readlist`, `readword`. | Supports exact line parsing in Logo rather than list/word parsing. |
| E16 | File open/set/read/EOF primitives and catchable Error exist. | Direct observation/documented fact | High: help and C source. | `openread`, `setread`, `eofp`, `close` helpfiles; `files.c` lines 355–365, 531–546, 665–675; `catch` helpfile. | Missing/read errors and line iteration are feasible in Logo. |
| E17 | `MEMBER?`, `ITEM`, `COUNT`, `WORD`, `BUTFIRST`, `BUTLAST`, `FPUT`, loops and conditionals are documented. | Documented fact | High: helpfiles. | `memberp`, `item`, `count`, `word`, `butfirst`, `butlast`, `fput`, `foreach`, `while`, `localmake` helpfiles. | Concrete primitive inventory for a Logo parser/aggregator. |
| E18 | `ASCII`, `RAWASCII`, `READCHARS`, `READCHAR` and exact RAW line primitives permit custom byte-oriented parsing. | Documented fact | Medium for UTF-8: primitives exist, no decoder/encoding source found. | `ascii`, `rawascii`, `readchars`, `readrawline` helpfiles. | UTF-8 validation is possible only as custom byte logic or through an external boundary. |
| E19 | `SHELL` exists under Unix/wx but behavior/platform availability differs. | Documented fact | High: help text. | `ucblogo-code/helpfiles/shell`. | Replacing Python with `SHELL` would reintroduce platform/process concerns and is not pure portable Logo. |

## Options and Trade-offs

### Option A: Keep the external Python grader

**Advantages:** Best existing evidence, strict canonical parser, standard-library-only, direct nonzero exit, multi-file counts, GHA annotations, CRLF/UTF-8 handling.

**Costs/limits:** Retains Python runtime and a wrapper; does not improve the raw harness contract or independently detect partial-suite timeout. Upstream has separately accepted or rejected Python policy according to the staging evidence, not established here.

### Option B: Replace the grader with a pure Logo procedure

**Advantages:** Uses existing Logo file I/O, control constructs, and no Python/Node dependency. It can classify individual lines and aggregate counters in Logo.

**Costs/limits:** Existing `BYE` cannot return canonical nonzero statuses. Exact UTF-8 validation, unreadable-file diagnostics, timeout detection, GHA escaping, and multi-file CLI parsing need custom primitives or a shell wrapper. Cross-platform shell behavior is not uniform.

### Option C: Make Logo emit a structured/completeness contract and retain a thin external wrapper

**Advantages:** Logo could remain responsible for test execution/status records and append a completion/expected-count marker; a thin wrapper could validate files, return 0/1/2, emit GHA annotations, and enforce timeout state.

**Trade-off:** This is a format/harness change plus an external wrapper, not a pure replacement. It would more clearly separate harness semantics from CI concerns.

## Conflicts and Counterevidence

1. **The old branch and canonical branch disagree on parser strictness.** `origin/master` and `origin/pr3-python-grader` use blob `a0f1130...` and omit canonical arbitrary-prefix/spacing tests. Canonical uses blob `c95b98e...` and adds them. The canonical refs are the relevant strict final form.

2. **AWK and Python disagree on setup failure handling.** AWK's missing-file/empty/no-result behavior is not a complete gate, because an empty file and a no-result file can leave the second AWK check with success. Python canonical rejects them.

3. **Plan text says “exact format,” but canonical parser trims surrounding whitespace and accepts CRLF.** The practical accepted contract is exact status vocabulary and separator/content structure after line trimming, not byte-exact lines.

4. **“Timed-out report” is claimed as a merge gate, but the grader has no timeout channel.** It only rejects timeout/setup output if it leaves no usable result record. A partial report with one or more valid records remains plausible success. Timeout evidence must come from CI/process state or an explicit harness completion/total contract.

5. **Host JavaScript implementation partially overlaps canonical Python behavior.** It is an independent predecessor and more robust than AWK, but it is host-only tooling and the requested scope is native upstream grading.

## Shortcomings by Layer

### Existing Logo Unit-Result Format/Harness

- It does distinguish `Ok`, `Failed`, and `Error` for individual test procedures.
- It has no structured count or suite/total field.
- It has a human completion sentence but no machine-verifiable completion record.
- It does not emit duplicate-name checks or required-expected-count metadata.
- It redirects output to `-f` but does not verify that the file is complete or all suites ran.
- `-x` calls `BYE`, whose native implementation returns process status 0.
- Timeout/killed/setup output is external state, not a Logo result status.

### CLI-Only Wrapper and CI Concerns

- Missing file, empty file, invalid UTF-8, unknown/malformed status, aggregation, and exit `0/1/2` are wrapper responsibilities.
- GHA file/line annotation syntax is CI-output formatting.
- GHA step `if: always()` and job timeout are CI orchestration.
- Raw report artifact retention and known timeout/setup classification are artifact/CI concerns.
- AWK does not preserve individual counts or robust setup distinction.

## Requirements Inventory for a Logo-Native Runner

| Requirement | Evidence | Classification |
| --- | --- | --- |
| Read exactly one or more result files | OPENREAD/SETREAD/READRAWLINE/EOFP; canonical CLI accepts multiple file arguments | Feasible in Logo for in-process files; multi-file CLI parsing uses `COMMAND.LINE` and is feasible. |
| Recognize line as `Tests.Name... Ok/Failed/Error` | UnitTests emits exactly this shape; parser and tests define status names | Feasible by raw-line parsing and exact word/list operations. |
| Trim surrounding line whitespace and normalize CRLF | Canonical tests | Feasible with raw-line character operations; CR behavior should be source-tested. |
| Reject wrong `Tests.` prefix and arbitrary ellipsis prefix | Canonical strict parser/tests | Feasible with prefix checks, ellipsis split, and MEMBER?/list operations. |
| Reject missing status, unknown status, extra status, wrong spacing | Canonical parser/tests | Feasible with exact token/count checks. |
| Ignore ordinary headers/completion text | Harness emits both; canonical parser ignores text without an ellipsis | Feasible, but the scanner needs a rule for diagnostic ellipsis text. |
| Avoid misclassifying multiline expected-error text | Canonical test | Feasible if only exact `Tests.` grammar is accepted. |
| Reject missing, empty, unreadable, no-result, invalid UTF-8 | Canonical implementation/tests | Missing/unreadable/empty/no-result feasible via Logo file/CATCH/EOF; strict UTF-8 needs custom byte validation or external support. |
| Count passed/failed/error individually | Canonical script data model/tests | Feasible with Logo variables/lists; no built-in structured result record needed. |
| Aggregate across files | Canonical CLI/tests | Feasible with list accumulation and MAKE/LOCALMAKE/FPUT. |
| Return `0/1/2` process status | Canonical CLI/test | **Not feasible with existing `BYE`;** external wrapper or interpreter/primitive change is needed. |
| Detect timeout/cancellation and missing completion | Harness emits completion text but timeout is external | Requires process/job state or an explicit completion/expected-count sentinel. Not satisfied by raw status parsing alone. |
| Emit GHA file/line annotations | Canonical script/tests | Feasible as PRINTed stdout text, but escaping and workflow semantics need validation. |
| Preserve diagnostic text | Canonical commit `cb35156` and issue annotation tests | Feasible with raw message capture, but collision/escape handling remains. |
| Be usable in wx and Unix terminal | Existing -f/-x harness works in native builds | Requires native runtime validation; source/help evidence alone is insufficient. |
| Avoid Python/Node dependency | Logo-native objective | Logo procedure and existing primitives satisfy this only if exit/UTF-8/timeouts remain Logo-owned or are treated as CI-only wrapper concerns. |

## Constraints and Dependencies

- The canonical script requires Python 3 and standard library only, but is absent from `upstream/master` and the staged evidence revision.
- `BYE` and native `main` return success status 0, so any pure Logo grading that wants CI failure needs status transport or a C primitive.
- Logo file primitives are confirmed in source/help, including `READRAWLINE`, `OPENREAD`, `SETREAD`, `EOFP`, `CATCH "Error`, and raw character primitives.
- No UTF-8 decoder, encoding check, or Unicode normalization primitive was identified in the searched source/help.
- `SHELL` is platform-dependent and not uniformly available; Unix/wx behavior differs from DOS.
- Timeout handling belongs at the process or CI runner boundary unless the harness gains an explicit protocol.
- The staged submodule status was clean; the host index gitlink is `94df3916484a2cd1f08a2437c2df32e04fe05b22`, while the submodule worktree HEAD is `24cb7201928635cebcec4aee1833e1f5212e83a0`. This is the pre-existing host/submodule identity mismatch, not a source modification.

## Unknowns and Unverified Items

- Exact runtime behavior of `READRAWLINE` on CRLF and invalid UTF-8 bytes was not executed.
- Native Unix/wx handling of an OPENREAD error and CATCH result was not live-tested.
- There is no runtime evidence that `BYE` can be made to emit a nonzero status in this revision.
- The number of suites/tests expected by native UnitTests is not machine-recorded, so complete-suite detection remains unverified.
- GHA annotation escaping was inspected in Python/JavaScript source but not sent to live GHA.
- The upstream disposition of the Python PR and the future state of upstream/master may differ from the local snapshot.

## Search Coverage and Limitations

- Searched every local submodule ref for grader-related paths and AWK/Python grading references.
- Inspected named refs: base HEAD, `origin/master`, `origin/pr3-python-grader`, `origin/pr3-python-grader-canonical`, `origin/pr3-python-grader-canonical-backup-94ad11c`, `origin/pr3-python-grader-staging-backup-93b91f6`, `upstream/pr-291-final-head`, and `upstream/master`.
- Inspected commit lineage from initial grader red tests through canonical strict-prefix fixes.
- Inspected host JavaScript grader/test files and host PR 3 plan.
- Inspected Logo UnitTests, C file I/O/exit implementations, and authoritative helpfiles for reader, file, control, list/string, and raw-byte primitives.
- Did not run builds or tests, use live GHA, fetch external sources, mutate refs/worktree, or push.
- Search was broad and bounded; it was stopped after named refs, commit history, primary source/help, tests, and plan evidence were exhausted for the task scope.

## Planning Handoff

- **Decision:** preserve canonical Python semantics or choose a Logo-native plus wrapper boundary.
- **Verified constraints:** canonical status, exit, aggregation, and GHA contract; Logo harness format; fixed-zero `BYE`; available Logo file/control/byte primitives.
- **Primary open assumption:** whether timeout/partial completion can be represented by CI state alone or should become part of the harness output contract.
- **Primary compatibility risk:** claiming pure Logo while silently depending on shell, C exit behavior, or ASCII-only input assumptions.
- **Most decision-relevant gap:** no recorded expected suite/test count or explicit completion record prevents distinguishing a complete all-Ok run from a timed-out/partial all-Ok-prefix report.
- **Next evidence still needed:** a read-only design could be followed by an approved test phase to validate Logo line parsing, EOF/missing-file behavior, CRLF, UTF-8, exit transport, and GHA annotation output.

## Upstream Maintainer Brief

- Native UnitTests already emit individual `Ok`, `Failed`, and `Error` records, but the harness has no aggregate process status and `BYE` currently exits 0.
- Pure Logo has enough file, line, list, string, and control primitives to grade records and aggregate counts; it does not independently provide the canonical nonzero OS exit contract.
- A Logo-native runner would be most credible if it also gains/defines a completion or expected-count marker and a portable timeout/status boundary.
- Compatibility should preserve the wx/Unix result format and avoid shell-specific assumptions, Python/Node dependencies, and unrelated C behavior.
- Evidence still needed: live primitive probes for raw-line/CRLF/missing-file/UTF-8 behavior, native exit transport, and timeout/partial-completion cases.

## Sources

- Submodule ref and file evidence: `/home/jeff/ucblogo-copilot/ucblogo-code`
- Canonical base workflow and harness: `/home/jeff/ucblogo-copilot/ucblogo-code/.github/workflows/ci.yaml`, `/home/jeff/ucblogo-copilot/ucblogo-code/tests/UnitTests.lg`
- Canonical grader source refs: `origin/pr3-python-grader-canonical`, `upstream/pr-291-final-head`
- Canonical commit lineage: commits `919ebe2`, `9be76d0`, `8ce2843`, `ac77e6a`, `af70056`, `2cbd4cd`, `fd5d0fa`, `93b239b`, `b211ea9`, `18b2ef6`, `b38ae5d`, `69d9b74`, `3fef3f4`, `a2028be`, `cb35156`
- Logo source/help: `files.c`, `coms.c`, `main.c`, `helpfiles/{openread,setread,readrawline,readlist,readword,eofp,catch,foreach,while,ascii,rawascii,readchars,shell}`
- Host JavaScript predecessor: `/home/jeff/ucblogo-copilot/scripts/grade-logo-test-results.js`, `/home/jeff/ucblogo-copilot/scripts/grade-logo-test-results.test.js`
- Host plan: `/home/jeff/ucblogo-copilot/docs/plans/wasm-upstream-pr-3-python-grader.md`
