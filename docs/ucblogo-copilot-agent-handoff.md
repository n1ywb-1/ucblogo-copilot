# Agent Handoff: UCBLogo Copilot Harness Context

## Scope And Provenance

The private/recent `ucblogo-copilot` and `ucblogo-code` repositories are not
assumed to be indexed by public search. This document is therefore based on
the local repositories, their checked-in configuration, and the checked-out
or locally available Git refs.

Snapshot inspected on 2026-12-04:

- host: `ucblogo-copilot` on `main`;
- source: `ucblogo-code` at
  `/home/jeff/ucblogo-copilot/ucblogo-code` on `pr1-wx-smoke`;
- local `wasm` ref inspected without checking it out, because Web Edition
  files are branch-specific.

The source repository is a submodule with a separate Git history. A host
commit changes only the captured submodule gitlink unless the source commit
and host gitlink are handled separately.

## Repository Model

```text
ucblogo-copilot/                 Host workspace and harness
|-- .github/                     Copilot customization, hooks, workflows
|-- .vscode/                     VS Code settings, launch, IntelliSense
|-- scripts/                     Host-side build/test/deployment helpers
|-- docs/                        Plans, research, QA, specs, schemas
|-- drafts/                      Draft source material
|-- reports/                     Host reports
|-- screenshots/                 Visual evidence
`-- ucblogo-code/                 Git submodule: UCBLogo source
```

The submodule currently exposes several local branches:

- `master`: native/upstream baseline;
- `integration`: incremental Web integration staging;
- `wasm`: frozen Web Edition inventory;
- `pr1-wx-smoke`: current working branch at inspection time;
- `asan`: native sanitizer work.

Do not assume that a path visible on `wasm` exists on another source branch.
In particular, `integration` and native branches do not contain the complete
Web inventory such as `package.json`, `shell.html`, `pre.js`, or
`tests/acceptance/`.

## Host Repository File Map

| Area | Exact globs | Purpose |
| --- | --- | --- |
| Global agent policy | `.github/copilot-instructions.md` | Shell, workflow, security, commit, source-worktree, attribution, and process rules |
| Agent roles | `.github/agents/*.agent.md` | Orchestrator, lead, worker, reviewer, QA, research, design, and domain roles |
| Shared workflow | `.github/workflows/development-orchestration.md` | Six-stage gates, task ledger, ownership, parallelism, QA, and integration policy |
| Path instructions | `.github/instructions/*.instructions.md` | Rules selected by source/test/generated-artifact/prose paths |
| Reusable skills | `.github/skills/**` | Domain instructions and reference material |
| Copilot hooks | `.github/hooks/*.{js,json}` | Pre-tool and post-tool policy/normalization |
| Git hooks | `.github/git-hooks/pre-push` | CI warning/confirmation before a push |
| GitHub automation | `.github/workflows/*.{yaml,yml}` | Host CI/CD and Web deployment |
| VS Code | `.vscode/{settings.json,launch.json,c_cpp_properties.json}` | Shell approval, Node/Wasm launch, include paths, toolchain profiles |
| Host tooling | `scripts/**` | Help generation, staging, CI inspection, formatting, grading, shell gates, and host tests |
| Host tests | `scripts/*.test.js`, `.github/hooks/*.test.js` | Node tests for scripts and hooks |
| Architecture/process docs | `docs/plans/**`, `docs/specs/**`, `docs/schemas/**`, `docs/workflow-runs/**`, `docs/research/**` | Durable plans, contracts, and evidence |
| QA/accounting docs | `docs/qa-result-log.md`, `docs/accounting/**`, `docs/reports/**` | Validation records and accounting |
| General docs | `README.md`, `docs/**/*.md`, `drafts/**` | Workspace and project documentation |
| Generated host evidence | `reports/**`, `screenshots/**` | Do not treat as source unless intentionally updated |
| Source gitlink | `ucblogo-code` | Separate repository; source writes belong to source lanes |

The host root has no `package.json`; host Node commands are direct `node`
scripts, while Web npm commands run in `ucblogo-code` on a branch that contains
the Web package files.

## Source Repository File Map

All source paths below are relative to `ucblogo-copilot/ucblogo-code/`.

| Area | Exact globs | Branch note |
| --- | --- | --- |
| Interpreter/runtime C | `*.c`, `*.h`, `plm` | Shared native/Web source |
| GC-sensitive source | `mem.c`, `logodata.c`, `intern.c`, `lists.c`, `eval.c`, `logo.h` | Requires GC instruction review |
| wxWidgets UI | `wx*.cpp`, `wx*.h`, `TextEditor.cpp`, `TextEditor.h`, `LogoFrame.h`, `wxterm.c`, `xgraphics.c`, `xgraphics.h` | Native UI lane |
| Web bridge/runtime | `webmain.c`, `weblib.c`, `webterm.c`, `webgraphics.c`, `webgraphics.h`, `pre.js`, `liblogo.js` | Primarily available on `wasm` |
| Web shell and PWA | `shell.html`, `manifest.json`, `workbox-config.js`, `logo-inspect.js`, `storage-status.js`, `webserver.js` | `wasm` inventory |
| Web examples/startup | `webstartup.lg`, `webedition.md`, `web.lgo`, `htmldemo.lg`, `animationdemo.lg`, `animationdemo2.lg`, `logoeyes.lg` | `wasm` inventory |
| Interpreter/primitives tests | `tests/UnitTests*.lg`, `tests/_suite-template.lg`, `tests/_how-to.txt` | Native and shared language behavior |
| Native smoke tests | `tests/native/**` | Current branch includes wx smoke code and baselines |
| Browser acceptance tests | `tests/acceptance/**` | `wasm` only in the inspected refs |
| Logo libraries | `logolib/**` | Language/library lane |
| Help corpus | `helpfiles/**`, `docs/ucblogo.texi`, `docs/ucblogo.1`, `usermanual` | Documentation/generated-help inputs |
| CSLS/support material | `csls/**`, `contrib/**` | Auxiliary Logo and integrations |
| Native build inputs | `configure.ac`, `Makefile.am`, `makefile.msys`, `winbuild.sh`, `tests/Makefile.am`, `docs/Makefile.am` | Configure/build recipes |
| Web build inputs | `package.json`, `package-lock.json`, `wasmer.toml`, `workbox-config.js`, `Makefile.am`, `scripts/**` | `wasm` only for the package-based flow |
| Source workflows | `.github/workflows/{ci.yaml,cd.yaml}` | Source-repository validation and distribution |
| Generated Web output | `ucblogo.html`, `ucblogo.js`, `ucblogo.wasm`, `sw.js`, `workbox-????????.js` | Never a hand-edit lane; rebuild from sources |
| Build/test by-products | `*.o`, `config.h`, `config.log`, `config.status`, `reports/**`, `screenshots/**`, `*.txt` | Preserve only intentional evidence; generally not source |

## Existing Agent Customization Inventory

### Host `.github/` configuration

The host has one global instruction file:

- `.github/copilot-instructions.md`

It has these custom-agent files:

- `.github/agents/agent-faq.md`
- `.github/agents/development-orchestrator.agent.md`
- `.github/agents/development-lead.agent.md`
- `.github/agents/development-worker.agent.md`
- `.github/agents/development-qa.agent.md`
- `.github/agents/development-reviewer.agent.md`
- `.github/agents/development-design-reviewer.agent.md`
- `.github/agents/research.agent.md`
- `.github/agents/logo-language-cto-reviewer.agent.md`
- `.github/agents/ucb-logo-turtle-studio.agent.md`

The role hierarchy separates:

- write-capable orchestration: orchestrator and lead;
- bounded implementation: worker;
- independent read/check-only roles: QA, reviewer, and design reviewer;
- isolated research/document production: research agent.

The host has four path-scoped instruction files:

- `.github/instructions/acceptance-tests.instructions.md`;
- `.github/instructions/gc-memory.instructions.md`;
- `.github/instructions/generated-artifacts.instructions.md`;
- `.github/instructions/prose-formatting.instructions.md`.

The acceptance and GC instructions use source-root-shaped `applyTo` globs such
as `tests/acceptance/**` and `mem.c`. When the host workspace root is
`ucblogo-copilot/`, the actual paths are prefixed by `ucblogo-code/`. Do not
assume automatic matching across that submodule boundary; explicitly load
those instructions or extend their globs when hardening the harness. The
generated-artifact instruction already lists both host-root and
`ucblogo-code/` paths.

The skill directory contains these top-level skills:

- `ai-usage-accounting`
- `combined-tdd-deviation`
- `deploy-pages`
- `safe-bash-ucblogo`
- `session-retrospective`
- `triage-ci`
- `ucb-logo-build-deploy`
- `ucb-logo-copilot-assisted-coding`
- `ucb-logo-help`
- `ucb-logo-interpreter-development`
- `ucb-logo-programming`
- `ucb-logo-turtle-graphics`
- `ucb-logo-web-frontend`
- `ucb-logo-web-testing`

The hook configuration is:

- `.github/hooks/format-whitespace.json`
  - `postToolUse`;
  - `agentStop`;
  - invokes `.github/hooks/format-whitespace.js`;
- `.github/hooks/guard-generated-files.json`
  - `preToolUse`;
  - invokes `.github/hooks/guard-generated-files.js`;
  - asks before a recognized edit tool targets generated Web outputs in the
    host root or submodule root.

The exact hook implementation/test files are
`format-whitespace.js`, `format-whitespace.test.js`, `guard-generated-files.js`,
`guard-generated-files.test.js`, and `pre-push.test.js`; the corresponding
JSON registrations are `format-whitespace.json` and
`guard-generated-files.json`.

The host workflows are:

- `.github/workflows/ci.yaml`;
- `.github/workflows/cd.yaml`;
- `.github/workflows/deploy-web.yaml`;
- `.github/workflows/development-orchestration.md`.

The generated-file guard is targeted, not a general write router. It resolves
known path fields and recognizes selected read-only tools, but it does not
enforce arbitrary lane-to-path ownership.

The submodule currently has only `.github/workflows/ci.yaml` and
`.github/workflows/cd.yaml`; it has no inspected `.github/agents/`,
`.github/instructions/`, `.github/skills/`, `.github/hooks/`, or
`copilot-instructions.md` customization in the checked-out branch.

No `AGENTS.md`, `.mcp.json`, or equivalent MCP declaration was found in either
repository. The harness is VS Code/Copilot customization plus shell/tool
policy, not an MCP-server deployment.

## Host Entry Points And Invocation Flow

There is no standalone host process that starts or drives Copilot sessions.
The host repository is opened as a VS Code workspace:

```sh
code /path/to/ucblogo-copilot
```

Copilot then consumes the host `.github/` agents, instructions, skills, and
hook configuration. The relevant executable entry points are:

1. `.vscode/settings.json`
   - defines the Windows MSYS2 terminal environment;
   - auto-approves `./scripts/run-safe.sh` and
     `./scripts/copilot-shell-gate.sh`;
   - supplies C/C++ and shell settings.
2. `.vscode/launch.json`
   - launches `ucblogo-code/ucblogo-node.js`;
   - passes `ucblogo-code/tests/test.lg`;
   - uses `ucblogo-code` as the working directory;
   - requires the `wasm` branch but does not build it.
3. `.vscode/c_cpp_properties.json`
   - provides Linux, Win32, DOS, and Emscripten source/include profiles;
   - reads the `EMSDK` environment variable for Emscripten include/compiler
     paths.
4. `scripts/copilot-shell-gate.sh`
   - wraps `/bin/bash`;
   - when called with `-c`, validates the command text with ShellCheck and
     custom policy checks;
   - rejects here-strings, non-single-quoted heredocs, `eval`, and `ruby`;
   - attempts to load `emsdk_env.sh` from `EMSDK`, `$HOME/emsdk`, `/opt/emsdk`,
     or `/usr/local/emsdk`;
   - executes the validated shell command.
5. `scripts/run-safe.sh`
   - validates a repository shell script and single-line arguments;
   - requires `shellcheck` and `python3`;
   - auto-loads Emscripten;
   - executes the selected script with Bash.

The shell environment is passed to ordinary child processes by the scripts;
there is no separate Copilot-session environment builder or result parser.
Validation and output checks are distributed across:

- the shell gates;
- hook tests and host Node tests;
- target-specific source builds and tests;
- GitHub Actions;
- `scripts/ci-run.sh` for run summaries/failure inspection;
- `.github/git-hooks/pre-push`, which warns on a failed latest CI run and can
  cancel the push interactively.

No single host entrypoint currently validates all Copilot outputs. The
orchestration contract assigns review and QA responsibilities, while tools
enforce selected narrow policies.

## Current WRITE Governance

The existing workflow already defines the semantic model for multi-lane
execution:

1. Every task packet names allowed files, worktree/build directory,
   dependencies, checks, prohibited actions, and an integration/commit owner.
2. Parallel writers receive disjoint semantic units and non-overlapping
   active file ownership.
3. A single owner integrates and commits for each worktree.
4. Concurrent writes to one file require isolated worktrees or explicit patch
   boundaries and conflict integration.
5. Reviewer and QA edit authority is role-specific: Development Reviewer is the
   TDD tracked-file edit gateway; Development QA may edit only an explicitly
   assigned Plan or Test Plan artifact within its exact scope guard. Design
   review remains read-only.
6. Workers without commit ownership return a diff and evidence instead of
   staging or committing.
7. Generated Web artifacts are protected by instruction and hook.
8. The host and submodule must be reviewed and committed independently.

This is policy-complete but not runtime-complete. An agent with an edit tool
could still request a path outside its task packet unless the host adds a
path-aware `preToolUse` gate or relies on externally isolated worktrees and
permissions.

## Proposed Strict Multi-Lane Routing

### Lane contract

Every delegated task should carry an explicit, deny-by-default manifest:

```yaml
task_id: interpreter-example
repository: ucblogo-code
branch: integration
worktree: /absolute/path/to/task/worktree
path_base: repository-root
read_globs:
  - "**"
write_globs:
  - "eval.c"
  - "eval.h"
  - "tests/UnitTests-Control.lg"
deny_globs:
  - "ucblogo.{html,js,wasm}"
  - "sw.js"
  - "workbox-????????.js"
commit_owner: interpreter-integrator
focused_check: "native control-flow unit test command"
```

The example paths are relative to the assigned `ucblogo-code` repository
root; host-workspace routes use the same rule with their own declared root.
Paths must be normalized relative to that root. Reject
absolute paths outside the assigned worktree, `..` escapes, symlink escapes,
and write requests that match no `write_globs`.

### Suggested lanes

| Lane | Default WRITE paths |
| --- | --- |
| Harness policy | `.github/copilot-instructions.md`, `.github/agents/**`, `.github/instructions/**`, `.github/skills/**`, `.github/workflows/development-orchestration.md` |
| Host tooling | `scripts/**`, `.github/hooks/**`, `.github/git-hooks/**`, `.vscode/**` |
| Host automation | `.github/workflows/*.{yaml,yml}` |
| Host documentation/evidence | `README.md`, `docs/**`, `drafts/**`, `reports/**`, `screenshots/**` |
| Interpreter core | `ucblogo-code/*.{c,h}`, `ucblogo-code/plm` |
| wxWidgets UI | `ucblogo-code/wx*.{cpp,h}`, `ucblogo-code/TextEditor.{cpp,h}`, `ucblogo-code/LogoFrame.h` |
| Web runtime/bridge | `ucblogo-code/{web*.c,web*.h,weblib.c,pre.js,liblogo.js}` |
| Web frontend/PWA | `ucblogo-code/{shell.html,manifest.json,workbox-config.js,storage-status.js,logo-inspect.js,webserver.js}` |
| Language/library/docs | `ucblogo-code/{logolib,helpfiles,csls,contrib,docs,usermanual}/**`, `ucblogo-code/*.lg` |
| Native tests | `ucblogo-code/tests/{UnitTests*.lg,native/**,_suite-template.lg}` |
| Browser tests | `ucblogo-code/tests/acceptance/**` |
| Source build/release | `ucblogo-code/{configure.ac,Makefile.am,makefile.msys,winbuild.sh,package*.json,wasmer.toml,scripts/**,.github/workflows/**}` |
| Generated output | No writers; build tools may produce after explicit generated-artifact approval |

The lane lists are starting scopes, not permission to edit every matching
path. An individual task packet should narrow them to the exact files or
semantic units approved for that task.

### Enforcement points

1. Add a `preToolUse` path router alongside `guard-generated-files.js`.
2. Classify both editor operations and shell commands:
   - editor tools can be matched directly by normalized path fields;
   - arbitrary shell commands should use an allowlist, a write sandbox, or an
     isolated worktree when strict routing is required.
3. Deny by default when lane metadata is absent.
4. Permit read-only tools across repositories.
5. When assigning an edit-capable subagent, permit only exact paths in that
   role's active packet. Prevent implementation edits outside the Reviewer
   gateway and prevent QA edits outside explicitly assigned Plan/Test Plan
   files; do not assign other active QA, review, integration, or worker paths.
6. Store the active lane assignment in machine-readable task state and bind it
   to the worktree/repository root.
7. Verify branch and required paths before the first write.
8. Keep a single integration owner and prevent workers from advancing the
   host gitlink before the source commit exists.
9. Re-run route validation after handoff, worktree movement, branch switching,
   or scope change.

The shell gate alone cannot provide strict WRITE isolation: once Bash is
authorized it can express redirection, generated scripts, interpreters, and
other indirect writes. Strict routing therefore requires either a constrained
execution API or an OS/worktree permission boundary in addition to lexical
command checks.

## Handoff Checklist For The Next Agent

Before planning or implementation:

1. Verify
   `git -C /home/jeff/ucblogo-copilot/ucblogo-code rev-parse --show-toplevel`.
2. Record the host branch, submodule branch, and both worktree statuses.
3. Choose the source branch explicitly; do not infer Web availability from
   the host workspace.
4. Load the matching repository skill and path-scoped instructions.
5. Define exact `read_globs`, `write_globs`, `deny_globs`, worktree, and
   focused checks.
6. Assign one writer per file and one integration/commit owner per worktree.
7. Give QA/reviewer roles read/search/check tools only.
8. Route all generated outputs through the build and verify freshness.
9. Commit source changes before advancing the host submodule gitlink.
10. Preserve pre-existing user changes and stop rather than resolving an
    unassigned path conflict.

<!-- Co-authored by GitHub Copilot. Scope: UCBLogo Copilot agent handoff. Active model and reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs. Partial-task elapsed time: 21 minutes 35 seconds, measured from 2026-12-04 15:07:05 UTC to 15:28:40 UTC. -->

## Handoff: UCBLogo HF Phase 0 Smoke Training

**Stopped at:** 2026-12-14

**Original stopped HEAD:** `ba609dfe47eb05427b9c9e416e5ac8dbaf14c370`

**Frozen package commit:** `760b3aaf7fbddf0baeefea9984f7f66ecde7c190`

**Package hashes:**

- `scripts/unsloth_phase0_smoke.py`: `f4b2f06f38efa82bcb22a3e4ac3692606525cb743d23e4207a1dd7f70f0fbe39`
- `scripts/unsloth_jobctl.py`: `7cc01cd1dc04b874f7a43737f59608426b41b1657bed35ea9c5ef6690042a67c`
- `config/phase0-unsloth-smoke-job.json`: `acd683d47c45dae1992a977b02878ba09fea2a8fb8a5b9700c6fbead8a6ffc24`

**Public dataset:** [n1ywb-1/ucblogo-4b-phase0-smoke-v1](https://huggingface.co/datasets/n1ywb-1/ucblogo-4b-phase0-smoke-v1)
contains 28 rows: 16 seed and 12 validation.

**Existing Jobs:**

1. `6b1fea75cc12545d656a6da9` — ERROR, torch/torchao mismatch.
2. `6b1feb28cc12545d656a6fdf` — CANCELED, namespace typo.
3. `6b1feb4ccc12545d656a7066` — ERROR, TRL `tokenizer=` incompatibility.
4. `6b202144cc12545d656ae776` — ERROR, Triton dependency resolution conflict.

No fifth paid Job was submitted.

**Remaining blockers:**

- exact public script/Jobctl/manifest revision binding;
- independent QA PASS artifact;
- exact human approval artifact;
- fresh live dry-run and no-active-Job verification;
- issue [#78](https://github.com/n1ywb-1/ucblogo-copilot/issues/78),
  open with deferred closure.

**Next owner:** Do not submit until the exact package, public revisions,
worktree, QA PASS, human approval, live dry-run, and issue handoff are all
verified. Preserve the pre-existing `ucblogo-code` submodule state.

**Gate defect resolution:** QA and human approval must bind to an immutable
`package_commit`, not to the live repository HEAD. Evidence-only commits may
advance HEAD after the package is frozen. The submit controller verifies that
the script, controller, and manifest blobs still match the recorded package
commit, and any package-file mutation requires fresh QA and approval.
