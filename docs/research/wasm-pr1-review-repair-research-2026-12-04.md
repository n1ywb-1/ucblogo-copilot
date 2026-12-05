# Research Findings: WASM Phase 1 PR 1 Review Repairs

**Status:** Complete
**Researched:** 2026-12-04 (UTC)
**Question:** Which PR 2 review concerns, security risks, and adjacent defects
are established at `n1ywb-1/ucblogo-code` PR 2 head
`e8329c40d0c8e289525ea37805a4c1b9f90b6d97`, and what evidence should constrain a
new repair Plan?
**Scope and assumptions:** Read and experiment only for the WASM upstream
integration Phase 1 PR 1 repair line. The reviewed source was the required
`ucblogo-code` submodule on `pr1-wx-smoke`. The active PR branch remained
unchanged. Builds, tests, and patches used detached worktree
`/tmp/copilot/pr1-review-research-e8329c4`. CI evidence is bound to the exact
reviewed head unless another source revision is stated. No upstream PR was
created, no reviewed-branch commit or push was made, no thread was replied to or
resolved, and no baseline was changed.

## Key Findings

1. The review comments refer to a real, green, exact PR head:
   `e8329c40d0c8e289525ea37805a4c1b9f90b6d97`. The draft PR contains four
   commits, 11 changed files, 19 focused Python tests, five 1024x768 RGB
   baselines, and 30 additions/3 deletions in the existing CI workflow. [E1]
2. Live CI for the exact head passed: fresh wx build, 94/94 UnitTests, 19/19
   smoke unit tests, all five visual stages, five byte-identical
   baseline/capture pairs, and artifact upload. This is strong preservation
   evidence, not evidence that the review concerns are invalid. [E3][E4]
3. Nine inline review threads are unresolved and current. One is explicitly
   advisory/no-change (`<&>`), one is an advisory polling preference, and the
   others require repair, documentation, or capability verification. [E2]
4. The Xvfb authentication concern is confirmed. Current Xvfb starts without an
   authority file and an unauthenticated local client connects successfully.
   A 0600 private Xauthority prototype permitted the intended client while an
   unauthenticated client failed. `-nolisten tcp` does not protect the local
   Unix X socket. Severity is medium because the affected CI process is
   isolated, but shared/self-hosted/local execution exposes screen observation
   and X input to another reachable local process. [E7]
5. Absolute temporary paths embedded directly in generated Logo source are a
   confirmed robustness and input-integrity defect. A hostile `TMPDIR`
   containing spaces and metacharacters made the original driver hang until an
   external 60-second timeout. No shell command injection was found, but a
   controlled Logo program can be malformed or injected when a temporary path
   contains Logo syntax. [E9][E14]
6. Running the Logo process from an explicit temporary `cwd` and using only
   fixed relative marker/data names removed the hostile-path failure. The same
   five scenes completed in that environment, with generated scripts containing
   no absolute temporary path. [E10]
7. Pillow 10.2's XCB backend produced 1024x768 RGB captures byte-identical to
   the current XWD parser for all five local wx scenes. The live CI package is
   Pillow 12.1.1, but its XCB capability was not exercised by the submitted
   run; a live repaired-head preflight remains required. [E8][E10]
8. The CI shell block is largely redundant with the Python driver's current
   directory and baseline-copy behavior. A prototype Tee captured combined
   stdout/stderr into `console.log`, allowing the workflow to become one Python
   invocation while preserving complete diagnostics and ordinary Python exit
   propagation. [E12]
9. The marker/acknowledgement mechanism has a real protocol, but it is
   undocumented and under-tested. A Plan should define owner, states, transition,
   polling timeout, atomic acknowledgement, diagnostic mirror, cleanup, and
   failure behavior before changing its implementation. [E13]
10. An external termination probe found an additional lifecycle defect: the
    original driver left Xvfb and UCBLogo running after the driver received an
    external timeout. The children use separate sessions, so a subshell alone
    does not reclaim them. A prototype with exact PID tracking, SIGTERM/SIGINT
    unwinding, process-group termination, and task-owned temporary-directory
    cleanup left no child process or Xauthority directory. [E17]
11. A reusable, exact working sample exists as detached Research commit
    `72f8d60f04f731929a2b3b2b48e85cd218b419dd`, parented by the reviewed
    head. It is unpushed and does not advance `pr1-wx-smoke`. It is a prototype,
    not reviewed production implementation. [E15]
12. Local visual drift was 1.091894%–5.807877% versus the CI baselines, while
    the existing XWD implementation and prototype XCB implementation produced
    identical local captures. That drift is environmental evidence and is not
    permission to refresh CI-owned baselines. [E6][E10]
13. Default mypy mode reported success on the submitted untyped scripts, while
    `mypy --strict` found 107 errors. A separate isolated typing/documentation
    sample then passed strict mypy and 19/19 focused tests. Mypy is host
    development/fork-validation tooling and shall not become a UCBLogo
    runtime/build dependency. [E19]

## Finding Disposition

| Review ID | Disposition | Research conclusion |
| --- | --- | --- |
| D-PR-01 CI shell refactor | Confirmed required | Python already owns report preparation and baseline copying; make it own console capture and failure propagation, then reduce CI to one driver invocation. |
| D-PR-02 Acknowledgement contract | Confirmed required | The mechanism is functional but undocumented; specify pending/ready, ownership, timeout, atomic replacement, mirror purpose, and cleanup. |
| D-PR-03 Literal `<&>` | No change | Accepted by the reviewer as literal-output protection; preserve and optionally comment it as non-HTML-string coverage. |
| D-PR-04 Logo path construction | Confirmed required | Do not merely replace operators with `os.path.join` and still interpolate the result into Logo. Use fixed relative names plus an explicit `cwd`. |
| D-PR-05 XWD conversion | Capability verification required | Direct Pillow XCB is feasible and exact locally. Keep a live-capability preflight and decide how to retain capture timeout behavior. Retain parser only if live CI does not support or match XCB. |
| D-PR-06 Specific exceptions | Confirmed required | Add distinct Xvfb-start and screen-capture errors; preserve process and protocol outcomes separately. |
| D-PR-07 Path concatenation | Confirmed required | Use `pathlib.Path` throughout Python; build controlled suffixes rather than manual separator strings. |
| D-PR-08 Polling interval | Advisory improvement | A named one-second poll is feasible if sleep is bounded by the remaining deadline. `time.monotonic()` is preferable to wall clock. |
| D-PR-09 Injection/untrusted input | Confirmed hardening | No `shell=True` or shell interpolation was found. Hostile TMPDIR can still alter Logo source and cause hangs; remove that source interpolation. |
| D-PR-10 Result/artifact contract | Contract/test gap | The formats work, but the exact fields, failure rules, relative/absolute path policy, and artifact contents are not documented or comprehensively tested. |
| D-PR-11 Function/decorator scenes | Advisory, not a PR blocker | Declarative scenes are concise and exact-inventory-friendly; functions improve isolation and testability. Keep scope narrow rather than reorganizing solely for style. |
| D-PR-12 Xvfb authentication | Confirmed security repair | Generate a private random MIT cookie, use 0600 Xauthority and Xvfb `-auth`, propagate `XAUTHORITY`, deny an unauthenticated client, and clean up. |
| New D-PR-13 External termination | Confirmed lifecycle defect | Track child process groups and temp roots; convert TERM/INT into orderly cleanup; an agent/harness supervisor must also own the full process tree. |
| New D-PR-14 Pillow deprecation | Low maintainability issue | Live CI warns that `Image.getdata()` will be removed in Pillow 14. Replace it while preserving exact changed-pixel semantics. |
| New D-PR-15 Python tool quality | Confirmed scope addition | Add useful module/class/function docstrings, focused protocol/security/lifecycle comments, complete practical annotations, typed stage/result shapes, and strict mypy validation. Keep mypy outside the UCBLogo runtime/build dependency graph. |

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | PR head is `e8329c40d0c8e289525ea37805a4c1b9f90b6d97` on `pr1-wx-smoke`; local branch, local HEAD, origin ref, and PR API agree. The PR is draft/open with merge base `9759803a0c0af198a1937c04014b0ee2339ffab5`. | Direct observation | High; independent local Git and GitHub API reads | `n1ywb-1/ucblogo-code#2`, read 2026-12-04 | Exact research and later implementation identity |
| E2 | Nine inline review threads are unresolved and not outdated; the broad review requests security review and scene-organization trade-offs. | Direct observation | High; REST and GraphQL review reads agreed | PR review `6190082693`, submitted 2026-12-04 | Defines required review coverage without resolving threads |
| E3 | Exact-head run `47346558317`/job `145087677820` passed on 2026-12-04, including build, UnitTests, 19 smoke unit tests, five live stages, and artifact upload. | Direct observation | High; GitHub run/job/check metadata and logs | `https://github.com/n1ywb-1/ucblogo-code/actions/runs/47346558317` | Preservation baseline for repair regression testing |
| E4 | Latest artifact `15846959458` contains five baseline/capture pairs with identical SHA-256 values, 0.000000% results, `results.txt`, `artifact-index.md`, scripts, ack mirrors, and logs. | Direct observation | High; downloaded artifact, hashes, and comparisons | Artifact run `47346558317`, inspected 2026-12-04 | Existing CI-owned baseline and artifact contract |
| E5 | A fresh isolated wx objects build with `--enable-objects --enable-gitid --disable-docs`, `HAVE_WX=1`, and the exact head binary completed locally; its UnitTests result was 94 `Ok`, 0 bad. | Direct observation | High; fresh build and result grading | Detached worktree, 2026-12-04 | Confirms build/regression baseline without changing PR branch |
| E6 | The fresh local smoke run against the same source completed but differed from CI baselines by 1.091894%–5.807877%. | Direct observation | High; generated local captures/diffs | Detached worktree, 2026-12-04 | Local visual mismatch is runner drift, not baseline-refresh evidence |
| E7 | Original unauthenticated Xvfb accepted `xdpyinfo` with exit 0. A prototype Xvfb `-auth` with a private 0600 MIT-cookie authority returned 0 for the authorized client, 1 for the unauthenticated client, and kept XCB capture working at RGB 1024x768. | Direct observation | High; reproducible controlled probes | Local Xvfb probes, 2026-12-04 | Confirms the security defect and repair feasibility |
| E8 | Pillow XCB and current XWD capture both produced RGB 1024x768 blank-X and wx-scene images with no pixel difference; all five local wx PNGs were byte-identical between capture methods. | Direct observation | High for local Pillow 10.2; Medium for CI Pillow 12.1.1 | Local detached build/worktree, 2026-12-04 | Supports replacing bespoke XWD conversion if CI capability and timeout requirements pass |
| E9 | An original driver run with a `TMPDIR` containing spaces and metacharacters timed out at 60 seconds and left Xvfb PID 272182 and UCBLogo PID 272215 alive until exact-PID cleanup. | Direct observation | High; process IDs, status 124, and later cleanup verified | Original `wx_smoke.py` at reviewed head, 2026-12-04 | Confirms path/protocol and external-termination defects |
| E10 | The research prototype generated fixed relative Logo paths, completed all five stages with the same hostile temp root, produced the same local drift/capture hashes, and removed absolute `/tmp` paths from generated scripts. | Direct observation | High; full prototype run and generated-script inspection | Prototype commit `72f8d60`, 2026-12-04 | Working implementation direction for D-PR-04/07/09 |
| E11 | The unchanged focused suite remains 19/19 passing against the prototype; syntax compilation and `git diff --check` pass. | Direct observation | High; exact commands/results | Prototype worktree, 2026-12-04 | Preserves existing focused behavior; does not replace needed new tests |
| E12 | The prototype moved `console.log` ownership into Python. A 14-line/2064-byte combined log was produced for a hostile-path run, so workflow directory/copy/tee blocks can be removed without changing artifact content. | Direct observation | High for local behavior | Prototype run, 2026-12-04 | Supports D-PR-01 refactor and single Python invocation |
| E13 | The marker is created in the temporary cwd with `ready`; the controller writes `.ack` as `pending`, then atomically replaces it with `ready`; the report mirror is separate diagnostics. `PRELUDE` polls a bounded 1200 iterations. Existing unit coverage checks basic ready/pending but not malformed, withheld, or end-to-end timeout behavior. | Direct observation/documented fact | High; direct source and prototype review | `wx_smoke.py`, 2026-12-04 | Defines the protocol a Plan must document and test |
| E14 | No `shell=True`, `os.system`, or shell-string subprocess execution exists in the reviewed Python. `exe`, scripts, `xwd`, and other programs use argument arrays. | Direct observation | High; scoped source search | `tests/native/wx_smoke.py`, 2026-12-04 | No reportable shell-command injection; remaining injection is Logo source/path integrity |
| E15 | Detached Research commit `72f8d60f04f731929a2b3b2b48e85cd218b419dd` changes only `tests/native/wx_smoke.py` and demonstrates Path, Xauth, XCB, specific exceptions, monotonic bounded polling, console teeing, and tracked cleanup. | Direct observation | High for sample existence; low as production approval | `/tmp/copilot/pr1-review-research-e8329c4`, 2026-12-04 | Worker-ready sample, not an approved implementation |
| E16 | Live exact-head logs emit Pillow 12.1.1 deprecation warnings for `Image.Image.getdata`. | Direct observation | High; exact CI console log | Run `47346558317`, 2026-12-04 | Low-priority compatibility repair if changing comparison logic |
| E17 | A SIGTERM prototype run exited through the application timeout path with no remaining UCBLogo/Xvfb process and removed its recorded temp/Xauthority root. A new-session child does not die merely because the launching shell exits. | Direct observation | High for tested prototype; no claim for SIGKILL/host termination | Prototype termination probe, 2026-12-04 | Application cleanup plus process-supervisor policy are both needed |
| E18 | The current scenes are defined in a declarative list and the exact stage/baseline contract is asserted. That is compact and easy to inventory but couples data and behavior, limits named test isolation, and makes broad modifications less local. | Direct observation/inference | Medium; source structure review | `SCENES` and `test_pr1_scene_and_baseline_contract`, 2026-12-04 | Function/decorator refactor is optional and should be scoped to review needs |
| E19 | Normal mypy accepted the untyped reviewed scripts; strict mode found 107 errors. A detached sample with explicit function/class types, `TypedDict` result shapes, a process protocol, useful docstrings, and typed tests passes `python3 -m mypy --strict` and 19/19 tests. | Direct observation | High; exact reviewed and sample commands | Mypy 1.9.0, 2026-12-04 | Require effective strict validation as developer/fork tooling, not a UCBLogo package/build dependency |

## Options and Trade-offs

### Screen capture

- **Use Pillow XCB directly:** smallest code, no custom format parser, locally
  exact. Risks: no explicit Python-level capture timeout and live CI XCB
  capability remains unproven.
- **Use Pillow XCB in a bounded child capture operation:** preserves a timeout and
  structured failure but adds IPC/temp-output complexity.
- **Retain XWD plus a hardened parser:** preserves current timeout and known live
  behavior, but keeps 30–40 lines of byte-layout code and requires extensive
  malformed/24/32-bpp tests.

The current evidence supports direct XCB as the leading option if live CI proves
XCB support and exact capture. A Plan should explicitly choose the timeout
model, not silently rely only on the GitHub job timeout.

### Temporary paths

- **Use fixed relative names under an explicit `cwd`:** verified with hostile
  paths, keeps external paths out of Logo source, and is easiest to review.
- **Add a Logo quoting/escaping helper for absolute paths:** broader support, but
  it expands the parser/syntax trust surface and is unnecessary for PR 1's
  controlled files.
- **Keep absolute paths but use `pathlib.Path`:** insufficient; it fixes Python
  construction consistency but not Logo syntax/source injection.

### CI ownership

- **Python owns preparation, copy, tee, reports, and exit status:** removes
  redundant shell, makes negative behavior unit-testable, and matches PR scope.
- **Keep report logging in shell while moving setup into Python:** smaller diff
  but preserves a mixed failure/quoting boundary.
- **Move everything including baseline approval into a separate script/tool:**
  broader than PR 1 and introduces baseline-refresh risk.

### Acknowledgement protocol

- Keep the current marker/ack handshake but extract the contract and focused
  tests.
- Replace it with a simpler Python-initiated synchronization primitive.
- Remove the handshake and use timed screenshots.

The first option has the strongest evidence and smallest behavioral change. A
simpler primitive may improve design but requires proving it preserves
stage-level capture and process-liveness distinctions. Time-only capture is
weaker because it does not prove the Logo command reached the intended point.

### Scene representation

- **Declarative `SCENES`:** compact; easy exact inventory; easy to preserve the
  five-stage baseline list.
- **Named functions:** easier per-stage fixtures, localized failures, and
  worker ownership.
- **Decorator registration:** discoverable tests but more framework machinery for
  a five-stage driver.

No production reorganization is required by the review. If path/lifecycle
changes already extract a `build_scene_script` or stage fixture helper, functions
can improve isolation without introducing a registration framework.

### Python documentation and static typing

- **Strict new/changed-tool policy:** catches untyped-call chains and impossible
  states while making protocol/result contracts explicit.
- **Gradual annotation policy:** lowers migration cost but leaves public helpers
  and data shapes weakly checked.
- **Build/runtime mypy dependency:** rejected for this scope; it changes
  UCBLogo's dependency contract.
- **Host/fork validation:** runs mypy as agent/developer/fork-CI tooling without
  changing UCBLogo package/build dependencies.

Comments should explain security, synchronization, lifecycle, and other
non-obvious rationale. Routine code should remain self-explanatory rather than
receiving comment noise.

## Security and Untrusted-Input Assessment

- No shell injection path was found. Subprocess calls are argument arrays and
  no `shell=True` is used.
- `TMPDIR` is the principal tainted string currently interpolated into Logo
  source. A space or Logo token can alter parsing; newline input can create
  additional command lines. The local reproduction demonstrated denial of
  completion, not host command execution.
- `SCENES` is currently internal static data. The present threat therefore
  depends on environment/path control or future externally sourced scene data,
  not ordinary PR authors editing PNGs. Future scene input must be validated as
  Logo syntax or kept out of generated source.
- Xvfb without `-auth` is the confirmed reportable vulnerability. Its impact
  increases on a shared workstation or insufficiently isolated self-hosted
  runner and is lower on an isolated GitHub-hosted runner.
- The Xauthority file should remain under the 0700 temporary workspace and mode
  0600. The cookie is random, not logged, and removed with the workspace.
- A process supervisor should not assume children die with a shell. The original
  driver explicitly uses `start_new_session=True`. A normal subshell may exit
  while both detached sessions continue. A safe harness should own an exact
  process group or tracked child sessions and perform TERM, bounded wait, KILL,
  and final verification.

## Conflicts and Counterevidence

- The original implementation has a strong exact-Head CI run and all expected
  artifacts, but green end-to-end evidence does not contradict source-level
  Xauthority, path, or termination findings.
- The review requested `os.path.join`, but Research found that replacing string
  operators alone would leave the unsafe Logo-source interpolation. Fixed
  relative cwd paths are the stronger repair.
- The review suggested one-second polling. The tested implementation used a
  one-second maximum interval but bounded sleep to the remaining deadline;
  sleeping a full second after a 10 ms unit-test timeout slowed tests and was
  discarded.
- Local pixel mismatches are counterevidence to any assumption that local smoke
  should be used for baseline approval. They match XWD/XCB and therefore arise
  from runner rendering/state, not capture-method conversion.
- `ImageGrab` removes XWD parsing but gives no standalone Python-level timeout.
  A Plan must decide whether the workflow timeout is sufficient or a bounded
  child capture is required.
- Current Python's application-level signal cleanup handles catchable TERM/INT,
  not SIGKILL, VM/process-host loss, or abrupt power failure. A separate harness
  process-tree owner remains necessary.

## Constraints and Dependencies

- Preserve the original PR 1 scope: native wx smoke/test infrastructure only.
- Keep the existing UnitTests invocation and both awk Grade Tests lines
  byte-for-byte unchanged unless a later approved Plan separately changes their
  policy.
- Preserve all five CI-owned baseline names and hashes. No local capture may
  refresh them.
- Keep `<&>` as literal-output coverage only, not HTML-string/literal-markup
  implementation.
- Keep Python from the OS `python3-pil` package; add no pip dependency or native
  runtime requirement.
- XCB replacement depends on a live repaired-head CI capability/capture check.
- If `xwd` is removed, x11 package ownership must be reconsidered; `xauth`,
  `xvfb`, and any command used for the negative X11 check still need explicit
  CI installation.
- A Plan and Test Plan must preserve setup-valid negative paths, structured
  stage failure, stale-state cleanup, artifact completeness, and exact baseline
  approval.
- Mypy is development/validation tooling only. Do not add it to the UCBLogo
  runtime, Autotools, package, or build dependency graph.

## Unknowns and Unverified Items

- Pillow 12.1.1 XCB capability and exact five-image output on the live GitHub
  runner; local Pillow 10.2 is verified.
- Whether direct ImageGrab can hang long enough to require a separate
  timeout-bearing capture process.
- Whether the maintainer wants `x11-apps` retained after XWD removal and which
  package is used for the live unauthenticated-X11 negative check.
- Exact implementation of process ownership for cloud/local agent sessions and
  the interaction with `start_new_session=True`.
- Final stable schema for `results.txt` and `artifact-index.md`, including
  whether absolute runtime paths remain human-only diagnostics.
- The review-thread response and resolution content, which must wait for exact
  revised-head evidence.
- Any later live CI rendering drift caused by `ubuntu-latest` movement.

## Search Coverage and Limitations

- Read the exact PR metadata, four-commit range, current review comments, single
  broad review, all nine current thread states, latest check, latest run/job
  steps, and latest artifact.
- Inspected the complete CI workflow, 810-line driver, 349-line focused test
  file, baseline provenance, results, index, console, and Logo scripts.
- Verified local Git top-level, branch, remote head, worktree state, merge base,
  and reviewed head.
- Built wx objects from a detached worktree with `HAVE_WX=1`, ran 94 UnitTests,
  ran 19 smoke unit tests, compared current XWD and XCB captures, and ran
  authenticated/unauthenticated Xvfb probes.
- Created and tested an isolated sample commit, including hostile `TMPDIR`,
  exact capture equality, Python console tee, and SIGTERM process/temp cleanup.
- No repaired head was pushed or run in GitHub Actions. Therefore live repaired
  XCB/Xauthority behavior remains Planning/Test Plan evidence rather than a
  Research PASS.
- No external dependency was installed, and no baseline was changed.
- One initial local unit-test command used an invalid module-style path and
  failed during import; the corrected file-path invocation passed 19/19. This
  was setup error, not a product failure.
- Research elapsed wall time includes the resumed network and context
  checkpoint intervals. The active PR branch stayed clean and exact.

## Planning Handoff

A new implementation Plan may now be written for the reviewed scope. It should
require:

1. A single Python driver invocation from CI, with Python-owned preparation,
   baseline copy, console log, structured results, and exit status.
2. A documented marker/ack protocol with pending/ready tests, withheld-ack,
   early-exit, timeout, capture-error, and cleanup paths.
3. Fixed relative Logo marker/data names with explicit process `cwd`; use
   `pathlib.Path` for all filesystem paths.
4. Private 0600 Xauthority creation, random MIT cookie, Xvfb `-auth`,
   `XAUTHORITY` propagation, cleanup, and a live unauthenticated-client denial
   test.
5. A live XCB capability/exact-capture check before removing XWD; preserve a
   bounded capture-timeout strategy and exact exception types.
6. Child-process and temporary-root lifecycle ownership for normal failure and
   external TERM/INT. Include a broader task/session process-supervisor policy:
   an isolated shell by itself is insufficient when children create new process
   sessions.
7. Stable `results.txt`/`artifact-index.md` field, status, path, and artifact
   contracts with exact-format tests.
8. Focused hostile-path, argument-array/no-`shell`, malformed XWD or
   unsupported-XCB, Xauthority, timeout, and stale-state tests.
9. Existing CI baseline hashes preserved; 94/94 UnitTests, 19/19 or expanded
   Python tests, five 0.000000% captures, and all artifacts required on the
   repaired live revision.
10. Separate replies/resolution for each thread only after exact revised-head
    evidence. The `<&>` and function/decorator findings can be answered without
    broad refactors.
11. Add useful docstrings, focused non-obvious comments, complete practical
    annotations, typed stage/result data, and strict mypy checks for the driver
    and tests. Delegate exact cases and implementation refinements to parallel
    TDD workers through the approved Test Plan.

The isolated sample commit is available for inspection/cherry-pick analysis:

`72f8d60f04f731929a2b3b2b48e85cd218b419dd`

A separate Python typing/documentation sample follows it:

`0fb3a8647bd46fe88b065265847563c6deaee1a0`

The sample range is unpushed and parented by the reviewed head. Planning shall
treat it as a working Research sample, not as approved final implementation.

## Sources

- [PR 1 review-reentry plan](../plans/wasm-pr1-review-repair-research-reentry-2026-12-04.md)
- [Historical PR repair handoff](../workflow-runs/wasm-pr1-review-fix-handoff-2026-12-04.md)
- [QA defect record](../reports/wasm-pr1-review-defect-report-2026-12-04.md)
- [Draft repair plan](../plans/wasm-upstream-pr-1-review-fix-plan.md)
- [Original PR 1 plan](../plans/wasm-upstream-pr-1-wx-smoke.md)
- [Original PR 1 test plan](../plans/wasm-upstream-pr-1-wx-smoke-test-plan.md)
- [Reviewed CI workflow](../../ucblogo-code/.github/workflows/ci.yaml)
- [Reviewed smoke driver](../../ucblogo-code/tests/native/wx_smoke.py)
- [Reviewed focused tests](../../ucblogo-code/tests/native/test_wx_smoke.py)
- [Baseline provenance](../../ucblogo-code/tests/native/wx-smoke-baseline/README.md)
- Fork pull request: `https://github.com/n1ywb-1/ucblogo-code/pull/2`
- Exact-head CI:
  `https://github.com/n1ywb-1/ucblogo-code/actions/runs/47346558317`
- Exact-head artifact:
  `https://github.com/n1ywb-1/ucblogo-code/actions/runs/47346558317/artifacts/15846959458`
- Detached Research worktree:
  `/tmp/copilot/pr1-review-research-e8329c4`

**Elapsed:** approximately 2 hours 6 minutes wall clock from
`2026-12-04T17:15:14Z` through `2026-12-04T19:22:20Z`, including network pause and
resumption; no parallel subagent duration was used. **Retry count:** 1
setup-command retry; 0 failed repair cycles on the successful Research prototype.

<!-- Co-authored by GitHub Copilot (MAI Code 2; reasoning-effort setting unavailable). Scope: PR 1 review-repair Research findings and isolated prototype. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs. -->
