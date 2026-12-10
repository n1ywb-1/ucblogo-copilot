# Frozen WASM Semantic-Set Ledger

> **Status:** Phase 0 semantic organization. It does not authorize implementation, branch rewrites, pulls, pushes, rebases, pulls requests, builds, or deployment.

## Purpose

This ledger turns the frozen snapshot into reviewable upstream PR sets. It is complementary to the raw inventory and the [Phase 0 report](./wasm-upstream-phase-0-report.md).

Coverage:

- 260 snapshot paths
- 439 snapshot hunk headers
- 512 snapshot commits
- 0 unassigned snapshot paths
- 0 unassigned snapshot hunk headers
- 512 commits assigned once to a primary set; commit assignment is heuristic
- 0 fallback commit assignments remain unresolved

Machine-readable ledgers:

- [Path/hunk primary-set ledger](./wasm-upstream-semantic-sets/path-hunk-ledger.tsv)
- [Hunk header ledger](./wasm-upstream-semantic-sets/hunk-semantic-ledger.tsv)
- [Commit primary-set ledger](./wasm-upstream-semantic-sets/commit-semantic-ledger.tsv)

The commit ledger is a primary-set partition based on commit subjects and touched paths. It is not a claim that every commit body has been semantically reviewed. The hunk ledger assigns each `@@` hunk header by primary path set; mixed files have secondary dependencies listed below.

## Set index

| Set | Title | Category | Candidate PR/disposition | Paths | Hunks | Commits |
| --- | --- | --- | --- | ---: | ---: | ---: |
| EXCL-HOST | Host submodule pointer | Excluded | Host-wrapper gitlink only | 1 | 1 | 0 |
| EXCL-COPILOT | Copilot agents and policy | Excluded | No upstream UCBLogo PR | 61 | 61 | 48 |
| EXCL-AI | AI accounting | Excluded | Host-only tooling | 5 | 5 | 39 |
| EXCL-PLANS | Plans, research, and workflow logs | Excluded or later maintainer docs | Host-only unless a concise upstream summary is requested | 69 | 69 | 58 |
| EXCL-GENERATED | Generated or binary artifacts | Generated policy/evidence | Rebuild and regenerate; do not hand-edit | 3 | 0 | 0 |
| CLEANUP-OBSOLETE | Obsolete emscript and cleanup work | Cleanup/exclusion | Drop or fold into build cleanup | 0 | 0 | 4 |
| MASTER-OVERLAP | Master/native overlap reconciliation | Native reconciliation | Reconcile before native PRs | 2 | 5 | 0 |
| BUILD-FOUND | Autotools and build foundation | Shared/build | Serial foundation PR | 5 | 35 | 29 |
| BUILD-CI | CI and build tooling | Test/CI/CD | Hardening PR | 10 | 21 | 23 |
| BUILD-PACKAGE | Package dependencies | Packaging | Small tooling/dependency PR | 3 | 3 | 10 |
| CORE-MAKEHELP | Makehelp buffer fix | Bug fix | First narrow upstream PR | 1 | 1 | 1 |
| CORE-GC | GC, ASAN, and poison safety | Memory bug fix | Separate ASAN/GC PR | 4 | 25 | 24 |
| CORE-DATA | NODE, Logo, HTML, and data layout | Shared C | Core follow-up PR | 3 | 20 | 4 |
| CORE-EVAL | Evaluator, init, and control | Shared C/bug or improvement | Separate evaluator PRs | 3 | 50 | 8 |
| CORE-COLLECTION | List and collection primitives | Shared C | Separate collection PR | 1 | 2 | 1 |
| CORE-MATH | Math and numeric primitives | Shared C | Separate numeric PR | 1 | 2 | 1 |
| CORE-PARSER | Parser and input contracts | Shared C | Parser/I/O PR | 1 | 9 | 2 |
| CORE-I/O | Files, printing, and HTML output | Shared C/I/O | I/O PR | 2 | 16 | 1 |
| CORE-WORKSPACE | Workspace and editor adapter | Shared C | Workspace PR | 1 | 7 | 0 |
| CORE-NATIVE | Native terminal and no-graphics adapter | Native/general | Native platform PR | 2 | 6 | 4 |
| CORE-INSPECTOR | Logo heap inspector | Memory/JS API | After GC inspector PR | 1 | 1 | 2 |
| TEST-LOGO | Logo unit suites | Test | Expanded suite PR | 6 | 13 | 2 |
| TEST-NATIVE | wx and PTY smoke | Test/CI | wx/PTY smoke PR | 11 | 3 | 8 |
| TEST-NODE | Node Logo suite | Test/CI | Node suite PR | 3 | 3 | 1 |
| TEST-BROWSER | TestCafe browser acceptance | Test/CI | Browser acceptance PR | 24 | 24 | 22 |
| TEST-RUNNER | Result grading and runner | Test/CI | Test-infrastructure PR | 6 | 6 | 0 |
| DOCS-DEMO | Demos and examples | Docs/example | Parallel docs PR | 11 | 11 | 5 |
| DOCS-HELP | Help generation and help assets | Docs/build | Help PR | 3 | 3 | 1 |
| DOCS-WEB | WebEdition and upstream docs | Docs | Docs PR | 2 | 2 | 16 |
| WEB-RUNTIME | Web runtime and lifecycle | Web runtime | Foundational Web PR | 4 | 13 | 24 |
| WEB-BRIDGE | JavaScript primitive bridge | Web bridge | Foundational Web PR | 2 | 2 | 30 |
| WEB-GRAPHICS | SVG turtle graphics | Web graphics | Graphics PR after runtime | 3 | 15 | 63 |
| WEB-TERMINAL | Web terminal and HTML output | Web UI/runtime | Terminal PR | 1 | 1 | 14 |
| WEB-UI | Shell, layout, and interaction | Web UI | UI PR after runtime | 1 | 1 | 48 |
| WEB-PERSISTENCE | Upload, download, and storage status | Web persistence | Persistence PR | 1 | 1 | 4 |
| WEB-PWA | Manifest, service worker, and Workbox | Packaging/PWA | PWA PR after approval | 2 | 2 | 15 |

## Mixed-file split rules

The path ledger assigns a mixed file to one primary set. Shared dependencies remain explicit:

- `Makefile.am`, `configure.ac`: primary `BUILD-FOUND`; shared `BUILD-CI`, `WEB-PWA`, `WEB-RUNTIME`, `WEB-GRAPHICS`, and `TEST-NATIVE` prerequisites may appear in hunk bodies.
- `main.c`: primary `WEB-RUNTIME`; GC/ASAN hunks remain in `CORE-GC` dependencies.
- `graphics.c`: primary `WEB-GRAPHICS`; native shared graphics behavior remains a `CORE-GRAPHICS` review dependency, covered with native code in `CORE-NATIVE`.
- `pre.js`: primary `WEB-BRIDGE`; graphics, UI, persistence, PWA, and runjs hunks remain secondary dependencies.
- `shell.html`: primary `WEB-UI`; PWA, accessibility, graphics split-screen, and persistence controls are secondary dependencies.
- `wrksp.c`: primary `CORE-WORKSPACE`; Web editor/help behavior remains secondary `WEB-UI`/`DOCS-HELP`.
- `eval.c`, `parse.c`, `print.c`, `files.c`: primary shared-C or I/O sets; Web adaptations remain secondary dependencies.
- `logo.h`, `globals.h`, `logodata.c`: primary `CORE-DATA` or `CORE-GC` by hunk; HTML/GC/ABI effects must not be split casually.

These secondary dependencies prevent a mechanically small hunk from being mislabeled as independently backportable.

## Primary set definitions

### EXCL-HOST

The `ucblogo-code` submodule gitlink belongs to the host wrapper, not upstream UCBLogo source.

### EXCL-COPILOT

Copilot agents, hooks, instructions, orchestration, and skill files are host/Copilot infrastructure. Reuse upstream documentation only if deliberately separated and maintainer-approved.

### EXCL-AI

AI usage accounting and Copilot-only accounting hooks are host bookkeeping, not Logo behavior.

### EXCL-PLANS

Planning, research, workflow, and QA records are static evidence or host policy. Publish only a concise upstream-facing summary.

### EXCL-GENERATED

Pngs, worker runtimes, Wasm/HTML loaders, generated workers, and other outputs are build evidence. Rebuild from source rather than backporting generated bytes.

### CLEANUP-OBSOLETE

Obsolete `emscript.sh`, old WebAssembly setup, debug-symbol, object-configuration, and VS Code cleanup commits are drop candidates or build-cleanup prerequisites. They are not independent upstream behavior changes.

### MASTER-OVERLAP

Reconcile upstream master native/Cd changes before snapshot-native work:

- `.github/workflows/cd.yaml`
- `LogoFrame.h`
- `README.md`
- `inno/ucblogo.iss`
- `makefile.msys`
- `winbuild.sh`
- `wxTerminal.cpp`

### BUILD-FOUND

Autotools, source/object selection, target guards, and native/Web build foundation. Serial before implementation PRs that depend on compile/link behavior.

### BUILD-CI

CI workflows, result grading, runners, diagnostic scripts, and minimum build plumbing. The ASAN CI and normal wx/terminal CI gates are the preferred hardening sequence.

### BUILD-PACKAGE

Node and Wasmer dependency metadata. This set is small but approval-gated for dependency/toolchain policy.

### CORE-MAKEHELP

Narrow makehelp buffer fix and matching native build result evidence.

### CORE-GC

GC roots, fake-stack marking, ASAN poison nodes, reserve tank, pointer arithmetic, and memory-safety fixes.

### CORE-DATA

NODE, HTML-string, global-layout, and data-conversion contracts.

### CORE-EVAL

Evaluator/control-flow, startup, and shared interpreter behavior.

### CORE-COLLECTION

List/collection implementation and warning fixes.

### CORE-MATH

Numeric and math primitive behavior.

### CORE-PARSER

Parsing and input/getc contracts.

### CORE-I/O

File, printing, and terminal-neutral I/O behavior.

### CORE-WORKSPACE

Workspace save/load, editor/help, and `wrksp.c` behavior.

### CORE-NATIVE

Native terminal, no-graphics, and platform guards.

### CORE-INSPECTOR

Logo heap/object inspector API. It depends on GC poisoning and shared C layout decisions.

### TEST-LOGO

Expanded Logo unit suites. It excludes C implementation fixes.

### TEST-NATIVE

wx and Unix PTY smoke, screenshot baselines, and native test infrastructure.

### TEST-NODE

Node/Wasm Logo suite and Node-specific runner behavior.

### TEST-BROWSER

TestCafe browser fixtures and browser acceptance coverage.

### TEST-RUNNER

Shared result grading, watchdogs, report parsing, and missing/failed/skipped result handling.

### DOCS-DEMO

Animation, demos, Turtle examples, and help examples.

### DOCS-HELP

Help index/helpfile generation and help assets.

### DOCS-WEB

Web Edition documentation and upstream-facing RLogo documentation.

### WEB-RUNTIME

Wasm startup, lifecycle, yields, event queue, Node runtime, and C/JS bridge foundation.

### WEB-BRIDGE

`liblogo.js`, `pre.js`, primitive wrappers, runjs integration, and JS/C exports.

### WEB-GRAPHICS

SVG turtle graphics, palette, pen, labels, fill, mouse, and canvas primitives.

### WEB-TERMINAL

Web terminal I/O, HTML output, cleartext, cursor, and prompt behavior.

### WEB-UI

Shell layout, terminal/editor, settings, accessibility, touch, mobile, and interactions.

### WEB-PERSISTENCE

Upload/download, local directory, IDBFS persistence, save/load, and storage-status.

### WEB-PWA

Manifest, Workbox, service worker, offline cache, and installability.

## As-built reconciliation for later phases

- Phase 1 PR 3.5 / merged upstream PR 301 carries the `CORE-NATIVE` terminal
  header split. Closed duplicate PR 293 is not counted, and the corresponding
  former Phase 3 candidate shall not be backported a second time.
- Corrected upstream PR 212 carries part of `CORE-GC`. Phase 4 PR 4.6 shall be
  diffed against that predecessor and shall contain only the remaining
  snapshot-only GC/lifetime invariant.
- The frozen `.gitignore` delta is not one semantic set. Assign Web-output
  patterns to the PR that introduces the corresponding build rule, PWA, or
  deployment output. Exclude `.vscode`, AI-accounting, report, and Python-cache
  paths as host-only unless an upstream maintainer separately approves them.
- `BUILD-FOUND` and `BUILD-CI` preserve the snapshot's 4.0.5 Emscripten
  baseline. A later toolchain upgrade is not inferred from the snapshot.

## Serial and parallel PR guidance

Serial chain:

1. Master/native overlap reconciliation.
2. Build foundation and makehelp bug fix.
3. GC/ASAN inspector and shared C behavior.
4. Test runner, Logo suite, PTY/wx/Node infrastructure.
5. Web runtime foundation.
6. Graphics, terminal, UI, persistence, PWA, and feature PRs.
7. Docs/demos/deployment after behavior approval.

Parallel candidates after foundation approval:

- `TEST-NATIVE`, `TEST-NODE`, and `TEST-BROWSER` when they do not change shared implementation.
- `DOCS-DEMO` and `DOCS-HELP`.
- `WEB-GRAPHICS`, `WEB-TERMINAL`, `WEB-PERSISTENCE`, and feature-sized UI PRs only after runtime/bridge prerequisites are landed.

Inseparable groups:

- `BUILD-FOUND + WEB-RUNTIME + TEST-RUNNER`
- `CORE-GC + CORE-DATA + CORE-INSPECTOR`
- `WEB-RUNTIME + WEB-BRIDGE + WEB-GRAPHICS + WEB-TERMINAL`
- `WEB-UI + WEB-PERSISTENCE + WEB-PWA`
- `TEST-NATIVE + TEST-RUNNER + CI-workflow`

## Deferred and unresolved

- Body-level semantic review remains incomplete for mixed and high-churn C/JS files.
- Commit partition is heuristic, but no commit remains in an unclassified fallback set.
- Master overlap commit membership is not completely replayed because commit subjects may touch host/planning and native files together.
- Generated worker names, package locks, and local baseline policy require maintainer approval.
- PWA, deployment secrets, Safari/mobile, visual baselines, and Emscripten toolchain policy require explicit approval.

## Completion check

The semantic ledger completes path/hunk inventory only after:

- all 260 paths have exactly one primary set;
- all 439 hunk headers have exactly one primary set;
- every commit has exactly one primary set;
- every mixed-file dependency is recorded;
- body-level mixed-file and fallback commit review is completed;
- approval gates are attached to serial/parallel PR candidates.

<!-- Co-authored by GitHub Copilot. Scope: frozen-WASM semantic-set later-phase reconciliation. Model and reasoning-effort setting unavailable. Elapsed: 9 minutes, measured from 2026-12-10T03:13Z through 2026-12-10T03:22Z. Energy (kWh) and CO2: unavailable. -->
