# Plan: Backport the Frozen WASM Web Edition into Upstream `master`

> **Status:** Approved planning source of truth, revised 2026-12-03 for numbered PR planning and host-wrapper operation. The `wasm` branch is frozen at an immutable snapshot. This document does not authorize implementation, branch operations, pull requests, rebases, pushes, or releases. Implementation remains deferred pending upstream maintainer approval.
>
> **PR stack workflow revision:** 2026-12-11. Every new upstream PR starts as a draft. The maintainer reviews the complete stack, then performs a final review and approval of the PR at the bottom of the stack and asks for upstream review. After upstream approves and merges that bottom PR, the remaining PRs are restacked/rebased from the updated master and returned to draft or left in draft until the next maintainer review. The process repeats with the new bottom PR. This document-only update does not change or mark any live PR.
>
> **Priority revision:** 2026-12-10. PR #283 was incorporated into an upstream ASAN PR that has approval and is expected to merge. PR #268 was rejected upstream. The numbered test/CI stack in Phase 1 replaces the rejected Web PR approach. The Phase 1 PR queue remains under upstream review. The narrow makehelp fix merged as upstream PR 290, and Phase 2 is complete for the frozen snapshot. Phases 3–8 are revised here to account for the implemented Phase 1 termios repair, the corrected PR 212 ASAN dependency, the mixed `.gitignore` inventory, and the frozen snapshot's 4.0.5 Emscripten baseline. Master remains the healthy integration baseline.

## Backport priority and quality rationale

The frozen snapshot is the source inventory for incremental upstream backports. The preferred sequence is:

1. **Land PR 1 wx smoke and CI-owned baselines.** Use Python/Pillow and Xvfb to run a three-scene/five-stage visual smoke covering Text, Graphics, and File I/O, and upload reviewable stage images. Defer HTML-string/literal-markup coverage until the Phase 4 restore gate.
2. **Land `.gitignore`-only PR 1.5.** Add a focused Python bytecode/cache/temp pattern set immediately after PR 1, without framework, distribution/build, IDE, secret, or host-policy patterns.
3. **Land PR 2 makehelp fix with TDD.** Reproduce the fixed-buffer overflow under ASAN, then extend only the overflowing `tocname`/`tocname2` buffers to a reasonably large bound.
4. **Land PR 3 Python native grader pilot.** Replace weak native JavaScript/Node result grading with a Python 3 standard-library grader.
5. **Add the remaining native test/CI PRs.** Continue with terminal objects/no-objects, PTY, ASAN terminal/wx, and the expanded native suite as PRs 4–9.
6. **Dispose of ASAN integration through its accepted upstream form.** PR #283 is not a separate future PR template. Its work was incorporated into an earlier ASAN PR that has upstream approval and is expected to merge.
7. **Close Phase 2 with the merged makehelp fix.** PR #290 is the only setup-valid legacy bug fix found in the frozen snapshot after the hunk-level audit. No additional `wasm`-inventory Phase 2 PR remains; reopen Phase 2 only for a newly demonstrated native defect with explicit scope approval.
8. **Backport general legacy improvements in Phase 3.** Keep backward-compatible improvements separate from defect repair. The Phase 1 termios repair is not counted again.
9. **Backport shared and Web implementation in later phases.** Land shared C/build compatibility, the WASM skeleton, runtime, UI, persistence, PWA, deployment, documentation, and remaining features in master-based capability phases.
10. **Complete a convergence ledger.** Account for every frozen-snapshot capability as landed, deferred, or intentionally excluded. The frozen snapshot receives no ongoing commits or reconciliation interval.

For C work, maintain the highest quality bar:

- Design for legacy ABI, platform, stack, GC lifetime, object/no-object, and native build compatibility as primary requirements.
- Explain every meaningful block: problem, necessity, bug fix versus general improvement, affected invariant, and validation evidence.
- Add focused red/green or native regression tests for bug fixes and appropriate coverage for general improvements.
- Preserve existing line endings, indentation, whitespace, and surrounding style.
- Exclude incidental cleanup, renames, warning fixes, formatting, and unrelated bug repairs from behavioral C PRs.
- Perform scope-integrity QA against the complete raw diff and commit history; a multiple-semantic-set result is a warning, not a fixed line-count rule.

## Objective

Integrate the intentional functionality of the frozen `wasm` snapshot into `jrincayc/ucblogo-code:master` through small, independently reviewable backport PRs. Master remains the healthy integration baseline; the frozen snapshot is the source inventory and does not receive further development.

Completion requires master to contain the intentional Web Edition capabilities and infrastructure, with tests proving native and Web behavior and preserving legacy compatibility.

The implementation sequence shall pull or backport approved changes from the frozen snapshot into the cumulative integration branch before preparing and submitting reviewable upstream PRs. The integration branch is a staging and convergence branch, not upstream `master` and not a continuation of the frozen `wasm` branch.

## Repository topology

The host wrapper and the upstream repository have separate roles:

- `/home/jeff/ucblogo-copilot` is the `n1ywb-1/ucblogo-copilot` host-wrapper checkout. Its default branch is `main`; planning documents and Copilot workspace tooling live here.
- `n1ywb-1/ucblogo-copilot:master` is a pristine upstream-master mirror, not the integration branch and not a frozen-snapshot branch.
- `/home/jeff/ucblogo-code` is the `jrincayc/ucblogo-code` worktree used for upstream integration work. `upstream/master` is the integration baseline and `origin/master` is the fork mirror.
- `wasm` in `/home/jeff/ucblogo-code` is the frozen source snapshot. Its immutable SHA is anchored in Phase 0; it must not receive new commits or act as an ongoing reconciliation interval.
- The cumulative integration branch will be based on approved upstream master state. Pulling, cherry-picking, or reimplementing approved snapshot changes into that branch is integration work, separate from advancing `wasm`.

Planning or tooling changes belong in the host-wrapper checkout. Integration work belongs in a fresh upstream-based worktree and never in the wrapper's mirror branches.

## PR tracker

Use [the PR-based tracker](./wasm-upstream-integration-pr-tracker.md) for implementation order, Fibonacci estimates, PR merge gates, and checklist progress. It does not replace this document as the source of truth.

### Native CI dependency rule

- Native wxWidgets and Unix terminal builds and CI jobs shall use Python 3 as the proposed build and CI scripting language, selected through a forgiveness-first PR 1/Pillow pilot.
- PR 1 shall introduce wx smoke, Xvfb, system `python3-pil`/Pillow, CI-owned baselines, and reviewable screenshot artifacts.
- PR 1.5 shall change only `.gitignore`, adding focused Python bytecode/cache/temp and local-environment patterns while excluding framework, distribution/build, IDE, secret, and host-only policy sections.
- PR 3 shall replace JavaScript/Node Logo-result grading with a Python 3 standard-library grader and unit tests in native CI.
- Upstream approval or rejection of Python/Pillow comes from PR 1's review and merge disposition.
- PR 1 is represented by upstream [PR 289](https://github.com/jrincayc/ucblogo-code/pull/289), which is currently ready for upstream review and is the bottom PR of the active stack as reported by the maintainer.
- No PR higher in the stack becomes merge-ready before the bottom PR has upstream approval and merge evidence. A higher PR may remain drafted while that disposition is pending.
- If upstream rejects Python, native tooling shall be reworked to the approved alternative before resuming the stack.
- Wasm-only tooling is not constrained by this native Python policy and may use JavaScript/Node.

### PR stack and landing workflow

The upstream integration stack shall use one landing workflow for every future PR:

1. Create or restack each PR as a draft. A draft is the default state while code and CI evidence are under local review or while it is waiting behind the lower PR(s).
2. Review the complete stack as an ordered set. Each PR shall be independently buildable, reviewable, and backed by the evidence for its own scope.
3. Perform a final review of the PR at the bottom of the stack. When the maintainer approves that PR, mark it ready and ask for upstream review.
4. Wait for upstream review and merge. Do not mark a higher PR ready merely because its own CI is green.
5. After the bottom PR merges, restack/rebase every remaining PR onto the updated upstream master or the immediately preceding merged state.
6. Review the restacked stack again, perform a final review of the new bottom PR, mark it ready, and ask for upstream review.
7. Repeat until the stack is exhausted or the next phase reaches an explicit approval gate.

This workflow is separate from and does not authorize the PR operations themselves. It describes the human-owned maintainer and upstream sequence. GitHub operations, rebases, force-pushes, branch work, final-review approval, and upstream review requests require their own approval and shall not be performed merely because this plan is updated.

## Phase 0 — Audit the frozen snapshot

Phase 0 is audit-only. It creates no PR and performs no backport implementation.

1. Lock immutable master and snapshot anchors.
2. Inventory every hunk and classify bug fix, general legacy improvement, shared C/build work, tests/CI/CD, Web runtime/UI, persistence, packaging/deployment, docs, generated output, or excluded work.
3. Build dependency and test graphs.
4. Capture fresh master/snapshot baseline evidence.
5. Create a static convergence ledger for every capability.
6. Publish the maintainer tracker and approval gates. It proposes review boundaries but creates no branch or PR.

## Phase 1 — Test, toolchain, CI/CD, and smoke coverage only

The ordered Phase 1 PR list is in [the Phase 1 plan](./wasm-upstream-phase-1.md). It is deliberately native-first and Node-free.

### Includes

- Expanded Logo unit coverage for wx and Unix console.
- PR 1.5 `.gitignore`-only cleanup for Python bytecode, caches, test/coverage output, local Jupyter/PEP 582 state, and standard local virtual environments.
- Memory/GC/ASAN and allocation-heavy regressions where valid and approved.
- Approved PTY and wx smoke coverage.
- Minimum build/toolchain plumbing needed to compile and run tests.
- CI/CD individual-result grading, missing/empty/timed-out rejection, artifact retention, and visible skipped coverage.
- Test comments and directly necessary test documentation.

### Excludes

- C bug fixes or general legacy improvements.
- Shared interpreter, evaluator, GC, parser, I/O, terminal, or graphics implementation changes.
- Web runtime/UI/PWA/deployment/generated-artifact changes.
- Optional build modernization not required to run or grade tests.

A test that reveals a defect does not become an implementation PR here. The defect moves to Phase 2 with its own red/green evidence and scope.

## Phase 2 — Legacy bug fixes

**Status:** Complete for the frozen `wasm` inventory. Upstream PR
[#290](https://github.com/jrincayc/ucblogo-code/pull/290) merged the makehelp
fix. The final hunk audit found no other setup-valid legacy-native bug fix in
the snapshot.

### Ordered PR list

| PR | Review question | Scope | Red/green evidence | Merge gate |
| --- | --- | --- | --- | --- |
| **PR 2 Fix makehelp fixed-array buffer overflow** | Can an overlong help title be proven to overflow `tocname` and fixed by changing only the fixed help-index bounds? | Change only `makehelp.c` fixed array/`BUFSIZE` declarations for the demonstrated global-buffer-overflow. | Setup-valid master ASAN red: a 52-character entry and 1024-byte fixture overflowed `tocname` at `makehelp.c:40`. The snapshot and integration fix exit successfully on the identical setup. | Red and green use the identical standalone ASAN fixture; fresh terminal objects/no-objects and wx objects builds pass; the staged diff contains no suite, CI, ASAN/GC, or general cleanup hunks. |

Phase 2 is closed. The only remaining reader-null evidence came from a
snapshot Web caller and an incomplete one-condition hunk; it belongs to the
complete Phase 4 parser/input contract unless a new current-master native
caller produces setup-valid red evidence. P0-OOP-1 and P0-WXVIS-1 are
test/setup findings, not legacy bug-fix PRs. Future defects outside the frozen
snapshot require explicit Phase 2 reopening rather than inferred scope.

Backport only demonstrable bug fixes in legacy C or native behavior.

- Start from a setup-valid failing case or reproducible legacy defect.
- Keep one bug invariant and one review question per PR where practical.
- Add or update the narrow regression test.
- Preserve current correct behavior and explicitly document the legacy invariant protected.
- Rerun wx, Unix terminal, objects/no-objects, and relevant ASAN/memory cases before and after.
- Do not combine an unrelated general improvement or cleanup with the bug fix.
- If the defect fix depends on a general improvement or shared interface, keep or split the work only when both PRs remain independently buildable and testable.

## Phase 3 — General improvements to legacy code

### As-built reconciliation

The implementation work already opened upstream changes the later-phase
inventory in four material ways:

1. [Phase 1 PR 3.5](https://github.com/jrincayc/ucblogo-code/pull/293)
   restores the `HAVE_TERMIOS_H`/`HAVE_TERMIO_H` split in `term.c`. PR 293 was
   closed after upstream cherry-picked/effectively merged the fix; upstream
   [PR 301](https://github.com/jrincayc/ucblogo-code/pull/301) supplies the master
   merge-commit record. Only a distinct, newly evidenced terminal improvement
   may reopen this scope.
2. Corrected [PR 212](https://github.com/jrincayc/ucblogo-code/pull/212) is now
   the ASAN/fake-stack prerequisite for the Phase 1 ASAN jobs. Phase 4 GC work
   shall start from that merged or approved predecessor and carry only the
   remaining snapshot difference, not duplicate pointer typing, poison-node,
   or fake-stack work.
3. The frozen snapshot's `.gitignore` delta mixes Web build outputs with
   host-only editor, AI-accounting, report, and Python-cache paths. Phase 4
   may add only ignores required by the build it introduces; Phase 1 PR 1.5 owns
   the focused Python-cache/temp entries, and Phase 7 and Phase 8 own the PWA,
   deployment, report, and final cleanup policy.
4. The frozen snapshot actually uses the Emscripten 4.0.5 pin. Phase 4 and
   Phase 5 therefore establish and prove that baseline. A later SDK upgrade is
   optional, separately approved work rather than a prerequisite implied by
   the snapshot.

The source inventory remains anchored at
[`7bb80bb`](https://github.com/jrincayc/ucblogo-code/commit/7bb80bbda33063ef69383e5d5e4bff5957c72b7f).
Later work on the local `wasm` ref, including the post-audit preview-asset
commit, is not part of the frozen inventory and is not reconciled implicitly.

### Ordered PR list

| PR | Review question | Scope | Merge gate |
| --- | --- | --- | --- |
| **3.1 Remove unused member-predicate state** | Does removing unused `val` state preserve every member predicate result? | `CORE-COLLECTION`, `lists.c`: remove the unused `val` call while preserving `member/member?/substring?` results. | Focused predicate tests and native terminal/wx object suites remain green. |
| **3.2 Align native `srandom` call ABI** | Can native `rerandom` use the POSIX seed ABI without changing ordinary seed sequences? | `CORE-MATH`, `math.c`: use `unsigned int` seed conversion and discard the function return consistently. | Native builds compile without signature mismatch; focused `random`/`rerandom` boundary sequences remain stable. |
| **3.3 Enable silent native build rules** | Do silent native build rules change no native target or source selection? | `BUILD-FOUND`, `configure.ac`/`Makefile.am`: add `AM_V_*`-compatible quiet recipes and `V=1` full-command fallback only where the current native recipes support it. | Clean terminal/wx builds keep the same targets and source selection; quiet and `V=1` modes are verified. |

The former parser/null-prompt PR remains owned by PR 4.8. The former POSIX
terminal PR is removed because the fix is complete in master: PR 293 was closed
after upstream cherry-picked/effectively merged it, while PR 301 supplies the
merge-commit record. Renumbering the remaining
silent-build item to 3.3 does not change an upstream PR number; it reconciles
this planning stack only.

GC/ASAN, Node, inspector, Web runtime/UI, persistence, PWA, and deployment hunks remain excluded. Mixed uncertain hunks in `eval.c`, `print.c`, `files.c`, `wrksp.c`, `graphics.c`, `init.c`, and build files require hunk-level reclassification before PR creation.

Backport backward-compatible improvements that do not claim to repair an existing wrong behavior.

- Platform and build-boundary cleanup needed to improve maintainability or native/Web compatibility.
- Safe parser, I/O, printing, GC/lifetime, graphics, terminal, and warning/overflow improvements that remain behavior-preserving or have explicit compatibility evidence.
- API, structure, documentation, and testability improvements.
- Separate general improvements from bug fixes even when their source regions overlap.
- Use a legacy regression suite plus focused tests for new capability or invariant.
- Do not bundle modernization with a bug fix; present it as a separate PR or a clearly disclosed technical dependency.

## Phase 4 — Shared C, build, and native/Web compatibility backports

### Ordered PR list

| PR | Review question | Scope | Merge gate |
| --- | --- | --- | --- |
| **4.1 Reconcile master/native overlap** | Which master-side native changes must be preserved rather than replaced by snapshot copies? | Reconcile only actual conflict hunks in `.github/workflows/cd.yaml`, `LogoFrame.h`, `README.md`, `inno/ucblogo.iss`, `makefile.msys`, `winbuild.sh`, and `wxTerminal.cpp`. | Raw diff preserves master behavior and adds no snapshot C/Web hunk. |
| **4.2 Add native-safe Autotools/source selection** | Can native build source/object selection be stabilized before Emscripten support? | Hunk-limited native `configure.ac`, `Makefile.am`, help/logolib Makefiles, and only the `.gitignore` entries required by this native/build foundation. Do not bulk-copy host, AI-accounting, report, or deployment ignores from the snapshot. | Clean terminal/wx configure, make, and `make check` pass in objects/no-objects configurations; ignored files are owned by an introduced build rule. |
| **4.3 Add shared target/backend guard macros** | Can native builds receive explicit platform-neutral guards with no Web behavior? | Hunk-limited `logo.h` and `globals.h` native target declarations and no-op native guards. | Native unit suites remain green and Web-specific guards compile as absent native behavior. |
| **4.4 Add minimum Emscripten compile/link skeleton** | What build profile is sufficient to link a browser/Node target without runtime/UI semantics? | Native-safe hunk-limited `configure.ac`, `Makefile.am`, and owned Web-output `.gitignore` entries for the snapshot's pinned 4.0.5 browser/Node profile. | Native matrix remains green; browser and Node artifacts link with exact 4.0.5 toolchain identity; no separate SDK upgrade is implied. |
| **4.5 Add shared NODE/HTML data contract** | Can HTML-string identity survive GC without changing native printing or layout? | Hunk-limited `logo.h`, `globals.h`, `logodata.c`, `init.c`, and HTML sweep in `mem.c`. | HTML node conversion and GC sweep pass focused tests; native output remains literal. |
| **4.6 Add remaining GC stack/lifetime compatibility** | After PR 212, what snapshot-only GC/lifetime difference remains necessary for future Wasm use? | Start from the merged or explicitly approved PR 212 state. Backport only the remaining hunk-level `mem.c`, `main.c`, and `globals.h` difference after excluding PR 212's pointer typing, poison-node, and fake-stack work. | PR 212 ancestry is recorded; no carried hunk is duplicated; live values survive GC and 100k-allocation stress; native and approved ASAN matrices pass. Re-estimate or close this PR if the post-PR-212 audit leaves no capability gap. |
| **4.7 Add evaluator/control-flow guard** | Which native-compatible evaluator guard prevents invalid execution without adding Web state? | Hunk-limited `eval.c` NIL/UNBOUND and native-compatible control corrections. | Existing evaluator suites remain unchanged and pass. |
| **4.8 Add parser/input contract** | Can native and future Web readers share complete prompt/EOF contracts without async browser input? | Hunk-limited `parse.c` and `globals.h` reader redirection/prompt/EOF behavior. A nullable-prompt implementation must guard every `strcmp` and `*prompt` dereference; snapshot commit `e71059a65cad8ae21d62926ce1c6838a1c0e537f` is incomplete evidence rather than the full patch. | PTY, redirected input, EOF, native non-null prompt, and explicitly approved null-prompt checks pass. |
| **4.9 Preserve file and line-key I/O contracts** | Can snapshot stream indirection land without regressing wx or file-stream `keyp`? | Hunk-limited `files.c` and `globals.h` native/WX stream precedence. | Native/wx file, `keyp`, EOF, and line suites pass. |
| **4.10 Add terminal-neutral printing contract** | Can ordinary and HTML-string printing stay target-neutral while native output remains literal? | Hunk-limited `print.c` plus `logo.h`/`globals.h` dependencies. | Literal terminal output, print buffers, wx markup behavior, and dribble remain green. |
| **4.11 Add terminal/no-graphics backend contract** | Which proven terminal/backend hunks can be restored without a whole-file snapshot replacement? | Hunk-limited `term.c`, `nographics.c`, and native backend Makefile branches. | PTY state restoration and no-graphics/terminal builds pass. |
| **4.12 Add native/terminal-neutral graphics contract** | Which graphics primitives can be platform-neutral without adding SVG or DOM behavior? | Hunk-limited `graphics.c` and backend Makefile selection. | Native turtle and wx smoke/visual gates pass; no SVG/DOM behavior is added. |

Accepted ASAN/GC implementation must land separately. No browser UI, PWA, Node UI, persistence, TestCafe, or deployment work belongs in this phase.

Backport implementation capabilities that are shared or technically necessary for later Web support:

1. Platform boundaries and target guards.
2. GC/lifetime and NODE layout compatibility.
3. Evaluator/control flow and platform-neutral fixes.
4. Parser/I/O/printing contracts.
5. Graphics and terminal-neutral operations.
6. Minimum build foundation needed for the WASM skeleton.

## Phase 5 — Minimal WebAssembly skeleton

### Ordered PR list

| PR | Review question | Scope | Merge gate |
| --- | --- | --- | --- |
| **5.1 Split browser and Node build profiles** | Can browser and Node Wasm artifacts be configured and cleaned independently without changing native targets? | Add independent browser/Node Wasm configuration and output targets on the established Emscripten 4.0.5 baseline. | Separate clean builds, exact 4.0.5 toolchain identity, and unchanged native matrix. |
| **5.2 Add minimal browser startup/lifecycle shell** | Does a fresh browser session reach interpreter-ready state and report startup failure visibly? | Browser startup/loading hunks in `webmain.c`, `main.c`, `pre.js`, `shell.html`, and link rules. | Real Chrome/Firefox reach ready state and visibly report startup failure. |
| **5.3 Add minimal Node startup/loader** | Does Node start and execute Logo without browser globals or filesystem assumptions? | Node entry/link hunks in `webmain.c`, `main.c`, `pre.js`, `globals.h`, and `Makefile.am`. | Node runs a tiny Logo script and exits correctly without browser globals. |
| **5.4 Add Asyncify yields and bounded event queue** | Can evaluator, print, and graphics loops yield/re-enter safely without GC or reentrancy regressions? | Yield/event hunks in `weblib.c`, `liblogo.js`, `eval.c`, `print.c`, `graphics.c`, `main.c`, and `webmain.c`. | Browser/Node yield, stop, resume, and GC stress pass; native matrix remains green. |
| **5.5 Define minimal C/JS bridge allowlist** | Is every exported C symbol or JS runtime method required and source-testable? | Narrow exports/runtime-method hunks in `liblogo.js`, `pre.js`, `Makefile.am`, `logo.h`, `globals.h`, and declarations. | Browser/Node call required entry points; exported surface is source-testable and no inspector API is added. |
| **5.6 Add browser terminal I/O foundation** | Can browser output and line/character input use text DOM contracts without HTML/layout assumptions? | `webterm.c`, `files.c`, `print.c`, minimal `pre.js`/`shell.html`, and link rules. | Real Chrome/Firefox pass prompt, text, read/line/key and literal `<&>` checks. |
| **5.7 Fix Node console I/O and EOF behavior** | Does Node distinguish EOF from browser wake/interrupt semantics and exit correctly? | Node `files.c`/`parse.c`/`main.c`/`webmain.c` stdin and exit behavior plus Node result runners. | Piped input, empty input, no-final-newline, EOF, `0xFF`, and `bye` exit cases pass individually. |
| **5.8 Add basic SVG turtle graphics foundation** | Can core Logo drawing primitives produce deterministic SVG scenes? | `webgraphics.c/h`, `graphics.c`, `liblogo.js`, SVG mount hunks, and link rules. | Real browsers execute core turtle/pen/palette/fill operations and produce reproducible SVG. |
| **5.9 Add browser virtual filesystem and IDBFS foundation** | Are mount/readiness/write state accurate while storage failure remains usable and explicit? | IDBFS mount/sync-status hunks in `pre.js`, `storage-status.js`, fixtures, and build rules. | Real Chrome/Firefox save/reload or explicitly report storage failure; no cloud or eviction claim is made. |
| **5.10 Add Node smoke gate** | Does CI grade actual Node Logo results and stdin/exit behavior rather than process exit alone? | Node CI, Node Logo runner, grader, stdin harness, and minimal link/check wiring. | Missing/failed/error/timed-out/empty runs fail; native and browser evidence remains separate. |
| **5.11 Add browser startup/terminal/SVG/filesystem smoke gate** | Can CI prove startup, terminal, SVG, and `/d` reload end-to-end in real browsers? | A narrow browser CI fixture and fresh-artifact runner for startup, terminal I/O, SVG, and `/d` reload. | Chrome and Firefox pass all required cases; failures retain logs/screenshots and stop CI. |

No full UI, settings, editor/help, PWA, service worker, deployment, or backup implementation is included.

Create independently buildable browser and Node targets, then extend startup, terminal I/O, lifecycle, bridge, graphics, and filesystem behavior vertically.

## Phase 6 — Browser experience

### Ordered PR list

| PR | Review question | Scope | Merge gate |
| --- | --- | --- | --- |
| **6.1 Add terminal layout and ordered output** | Does terminal output remain scrollable, ordered, accessible, and responsive? | `shell.html`, `pre.js`, `webterm.c`, and directly necessary I/O hunks. | Chrome/Firefox plus emulated portrait/landscape pass scroll, prompt, output order, cleartext, focus, and 200% reflow; human iPad is recorded if used. |
| **6.2 Add command keyboard/history/soft-key input** | Can touch or keyboard users submit, stop, history-navigate, and insert punctuation without losing focus? | `shell.html`, `pre.js`, touch-key, history, and caret fixtures. | Touch/keyboard submit, stop, history, punctuation insertion, caret/focus, and visual viewport pass; human iPad behavior is maintainer-gated. |
| **6.3 Add editor workspace** | Can the editor open, apply, discard, and restore focus without text loss or trapping? | `wrksp.c` plus editor dialog/textarea hunks and browser fixtures. | Apply/discard, caret, focus, close, and native workspace suites pass in desktop and human/emulated mobile checks. |
| **6.4 Add autocomplete layout and insertion** | Does autocomplete reserve layout and preserve caret/focus while leaving terminal completion unchanged? | `shell.html`, `pre.js`, and autocomplete fixtures. | Layout reserve, keyboard/click insertion, caret/focus, 44px targets, and terminal suggestion compatibility pass. |
| **6.5 Add help dialog/search/insertion** | Can users find/read/insert Logo help with predictable dialog semantics and focus? | Help UI, `scripts/build-help*.js`, help assets, and help fixtures. | Dialog semantics, loading/error/empty states, search, insertion, focus, reflow, and generated help build pass. |
| **6.6 Add settings/themes/text/BEL** | Do settings visibly change and persist while BEL remains a non-disruptive status cue? | Settings UI, persistence setters, theme/text/BEL controls, and fixtures. | Reload persistence and computed DOM states pass; storage and PWA behavior remain separate. |
| **6.7 Add external-reader/keyboard accessibility baseline** | Can keyboard/external-reader users perform core terminal/editor/dialog workflows without a mouse or focus loss? | Core terminal/editor/dialog accessible names, roles, state, focus, zoom, and live-region fixtures. | High-severity keyboard/accessibility findings are green; unavailable AT/Safari coverage is explicit. |
| **6.8 Add graphics controls/split modes** | Do graphics controls change visible DOM modes without losing terminal/drawing usability? | Graphics mode controls in `shell.html`/`pre.js` and SVG container behavior. | Text/split/full modes, toolbar names/state, Chrome/Firefox graphics, and native graphics suites pass. |
| **6.9 Add drawing summary/on-demand inspection** | Does a drawing summary describe only observed SVG/turtle facts and expose unsupported/stale content? | Keyboard-reachable SVG/turtle summary and fixture coverage. | Observed geometry/turtle facts and stale/unsupported states pass maintainer-reviewed AT/browser checks. |
| **6.10 Add palette/grayscale/pattern visual modes** | Can visual modes be selected reversibly without changing Logo RGB semantics? | Settings and SVG visual-mode controls plus directly necessary graphics hunk. | Representative visual modes pass and Logo RGB semantics remain unchanged. |
| **6.11 Add approved Web runjs/animation primitives** | Do `runjs`, `animationstart`, and `animationstop` remain bounded, async-safe, and native-compiled-out? | `runjs`, `animationstart`, `animationstop`, bridge, graphics event, and browser/Logo fixtures. | Browser/Node bridge grading passes; native Web-only guards compile out and animation cancellation is bounded. |
| **6.12 Add approved text/style/sensor primitives** | Do text styling and approved sensors preserve permission and output behavior without native regressions? | Italic/underline and approved sensor primitives plus fixtures. | DOM/text rendering and sensor permission/failure behavior pass; native builds compile with Web primitives absent. |
| **6.13 Add curated Web demos** | Do shipped demos execute visibly and reproducibly without becoming cross-browser parity claims? | Existing `.lg` demos and turtle-example/TestCafe runner updates. | Fresh Chrome/fixture evidence reconciles reports/screenshots; no unsupported browser parity claim is made. |

PWA, install, service-worker, storage eviction, and deployment behavior remain Phase 7. Real iPad and Safari signoff require human/maintainer sessions and are never inferred from emulation.

Backport terminal layout/input, mobile input, editor, autocomplete/help, themes/BEL/settings, accessibility, graphics controls, demos, and Web primitives in feature-sized PRs.

## Phase 7 — Tooling, CI/CD, packaging, and deployment

### Ordered PR list

| PR | Review question | Scope | Merge gate |
| --- | --- | --- | --- |
| **7.1 Pin npm/tooling dependencies** | Can clean `npm ci` reproduce Web tooling without Node `latest` or native CI coupling? | Web/Node-only `package.json`, lockfile, and Wasmer/package metadata. Native wx/terminal Python tooling is governed by PR 1 and the continuation approval gate. | `npm ci`, engine checks, and source tests reproduce on the approved tooling Node floor. |
| **7.2 Revalidate or upgrade the Emscripten SDK pin** | Does the shipped SDK pin remain reproducible, and is any newer version independently justified? | Revalidate the established 4.0.5 CI/deployment pin. Include an upgrade and compatibility fixes only under a separately approved, demonstrated requirement; otherwise retain 4.0.5. | Exact approved SDK, browser/Node/GC/Asyncify, native/wx, and full test gates pass; a no-upgrade decision records 4.0.5 as authoritative. |
| **7.3 Add portable TestCafe runner/result grading** | Do runner and Logo graders reject failure, missing/empty, timeout, and pipeline errors? | Web/Node-only shared runner, Logo result graders, Node grader, and runner self-tests. Native wx/terminal Python grading remains in the Phase 1 path. | Failure, missing/empty, timeout, startup, and pipeline cases return useful nonzero results. |
| **7.4 Add manually triggered capability probes** | Can each supported desktop target report capability or a named blocker? | A separate manual browser/Node workflow and shared runner. | Named desktop targets are observed or have a documented blocker; probes remain nonblocking. |
| **7.5 Add required browser/Node CI and change filters** | Does each required target fail meaningfully while irrelevant changes receive explicit N/A reporting? | Dedicated Web CI workflow, Node/browser jobs, and result artifacts. | Stable required jobs pass; change filters and branch protection are separately verified on a real PR. |
| **7.6 Add PWA portability foundation** | Do manifest/worker URLs, offline precache, and cache bounds work at root and nested prefixes? | Manifest, Workbox config, package/build rules, and PWA/source tests. | Root/nested production reload, relative URLs, offline precache, and cache bounds pass. |
| **7.7 Add PWA identity/icons/update affordance** | Are installed identity, icons, iOS metadata, and update/install affordance correct without overstating device support? | Manifest identity, icons, iOS metadata, UI update affordance, and docs. | Static manifest/icon checks pass; real-iPad install/title behavior is separately human-gated. |
| **7.8 Add staging/revision verification** | Does staging copy only exact verified content and reject missing/mismatched revisions? | Staging script/tests and stale-artifact removal. | Fresh production artifact passes positive and negative staging checks and is served locally. |
| **7.9 Add manual-only staging/deploy workflow** | Can a maintainer stage/upload without any ordinary-merge publish or tag step? | `workflow_dispatch` staging/deployment workflow without ordinary-merge publication. | Uploaded staging artifact passes local PWA/browser smoke; no gh_pages/tag publish step exists. |
| **7.10 Add immutable release packaging/provenance** | Does approved packaging produce immutable, verifiable Web artifacts without publishing? | Approved archive/checksum/manifest format and packaging tests. | Commit/toolchain/output hashes and negative mismatch checks pass; no tag or publish action is added. |
| **7.11 Add tag-triggered Web publication** | Does publication occur only after a separate maintainer-approved release tag? | Separate tag/release workflow and exact candidate verification. | Tag publication occurs only after explicit approval and no ordinary merge trigger exists. |
| **7.12 Add live verification and iPad runbook** | Can the live revision be verified read-only and tied to human iPad signoff? | Read-only live/workflow verification and maintained human iPad runbook. | Live HTML/Wasm/worker/manifest checks pass and iPad signoff uses the same revision. |

No publish, tag, or release step is implied by merging PRs 7.1–7.10. PRs 7.11–7.12 require separate approval.

Backport npm/toolchain work, browser/Node CI gates, PWA assets, service-worker/Workbox generation, staging, deploy workflow, release tags, and verification as separate pieces.

## Phase 8 — Documentation, organization, and cleanup

### Ordered PR list

| PR | Review question | Scope | Merge gate |
| --- | --- | --- | --- |
| **8.1 Synchronize upstream manual** | Are manual additions limited to primitives and platform behavior already landed? | Manual/source help text already represented by landed behavior only. | Native help/manual generation passes; docs-only diff. |
| **8.2 Refresh Web Edition documentation** | Does `webedition.md` describe only shipped features and approved limitations? | `webedition.md` and directly affected Web behavior documentation. | Claims match acceptance evidence and link validation; no stale PWA/release claim. |
| **8.3 Land approved examples/demos** | Are shipped examples valid for the behavior they document? | Approved `DOCS-DEMO` `.lg` examples and assets. | Every shipped example runs in the approved native/Web target; docs-only diff. |
| **8.4 Synchronize help assets/generators** | Are help assets/generators documentation/build-only and synchronized with landed primitives? | Help index/docs generators and directly referenced help assets. | Generated help builds and native lookup pass; no generated output bytes are committed. |
| **8.5 Record platform support/build instructions** | Does the repository state exact native/wx/browser/Node/toolchain floors and gaps? | README, platform help, and exact build/toolchain matrix. | CI evidence matches documented floors/limitations; docs-only diff. |
| **8.6 Move-only R-Logo specification relocation** | Is the R-Logo relocation byte-identical and independent of implementation? | Move `docs/rlogo.md` to the approved research location only after maintainer approval. | 100% Git rename, unchanged content hash, and no stale references. |
| **8.7 Retire obsolete plan/emscript work** | Are resolved plans archived rather than leaving stale active guidance? | Archive or remove resolved plan/emscript guidance only after decisions close. | No active broken links or source/build behavior changes. |
| **8.8 Clean generated-artifact policy** | Does `.gitignore` exclude rebuildable outputs without hiding source assets or importing host-only exclusions? | Reconcile all `.gitignore` ownership after the build, Web, PWA, report, and deployment PRs; remove tracked rebuildable outputs where approved. Exclude `.vscode`, AI-accounting, and host-policy paths unless upstream separately approves them. | Clean build leaves each rebuildable output owned by its source rule and ignored/untracked; PWA source assets and all host-only policy boundaries remain explicit. |
| **8.9 Final cumulative scope/convergence audit** | Does every stated scope and cumulative diff close as landed, deferred, or excluded? | Refresh ledgers and compare the cumulative diff/commit history against every stated PR scope. | All 260 paths, 439 hunks, 512 commits, and direct master/snapshot inventories close as landed/deferred/excluded; audit-only diff. |

The proposed `web/` subdirectory move remains deferred until Makefile, scripts, tests, CI, and virtual-filesystem references can be handled in separately mergeable PRs.

Update manuals, examples, demos, platform support, build instructions, repository organization, move-only path changes, obsolete plans, and cleanup separately from behavioral changes.

## Verification per PR

1. Use a fresh master-based worktree/check out and never alter the frozen snapshot.
2. Run clean builds for the PR's declared targets and verify selected macros/sources.
3. Grade every relevant Logo and infrastructure result individually.
4. For legacy bug fixes, demonstrate red then green evidence and rerun the legacy native matrix.
5. For general legacy improvements, verify no unintended compatibility regression and run focused plus native gates.
6. Run wx/Unix terminal checks for C/shared backports and browser/Node checks for Web backports.
7. Inspect raw C diffs for line-ending, whitespace, formatting, and unrelated-change churn.
8. State exact base SHA, source snapshot, commands, targets, individual results, gaps, and upstream-baseline exceptions.
9. Run final scope-integrity QA against the actual diff and commit history.

<!-- Co-authored by GitHub Copilot. Scope: frozen-WASM Phase 3-8 as-built reconciliation. Model and reasoning-effort setting unavailable. Elapsed: 9 minutes, measured from 2026-12-10T03:13Z through 2026-12-10T03:22Z. Energy (kWh) and CO2: unavailable. -->
