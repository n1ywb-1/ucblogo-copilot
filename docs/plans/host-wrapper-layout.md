# Host Wrapper Layout Plan

## Revised Live Status

This section supersedes stale baseline statements in the original plan.

Live review of `/home/jeff/ucblogo-copilot` and
`/home/jeff/ucblogo-copilot/ucblogo-code` found substantial layout work already
completed by another agent:

- `/home/jeff/ucblogo-copilot` is on `main` at
  `743cb52`.
- `/home/jeff/ucblogo-copilot/ucblogo-code` is clean on `integration` at
  `fa3ed7a97021e5993c2749f505ee25df5a3c15f2`.
- `/home/jeff/ucblogo-copilot/.gitmodules` registers
  `/home/jeff/ucblogo-copilot/ucblogo-code`.
- `/home/jeff/ucblogo-copilot/ucblogo-code` is already an index gitlink at
  `fa3ed7a97021e5993c2749f505ee25df5a3c15f2`.
- `/home/jeff/ucblogo-copilot/.vscode/launch.json`,
  `/home/jeff/ucblogo-copilot/.vscode/c_cpp_properties.json`, and
  `/home/jeff/ucblogo-copilot/.vscode/settings.json` already use or support
  the submodule layout.
- `/home/jeff/ucblogo-copilot/docs/Makefile` is already absent.
- `/home/jeff/ucblogo-copilot/.gitignore` already ignores the VS Code browse
  database cache family.
- The remaining host status at review time was this plan file, currently
  untracked at `/home/jeff/ucblogo-copilot/docs/plans/host-wrapper-layout.md`.

The original parallel implementation map is retained below as useful
implementation detail, but H0/H1/V1/D1 work that is already live SHALL be
verified rather than repeated.

## Revised Scope

Keep:

- `/home/jeff/ucblogo-copilot/README.md`
- `/home/jeff/ucblogo-copilot/LICENSE`
- `/home/jeff/ucblogo-copilot/.gitmodules`
- `/home/jeff/ucblogo-copilot/.gitignore`
- `/home/jeff/ucblogo-copilot/.github/`
- `/home/jeff/ucblogo-copilot/.vscode/`
- `/home/jeff/ucblogo-copilot/scripts/`
- `/home/jeff/ucblogo-copilot/docs/plans/`
- `/home/jeff/ucblogo-copilot/docs/research/`
- `/home/jeff/ucblogo-copilot/docs/workflow-runs/`
- `/home/jeff/ucblogo-copilot/docs/qa-result-log.md`
- `/home/jeff/ucblogo-copilot/reports/`
- `/home/jeff/ucblogo-copilot/screenshots/`

These host paths belong to wrapper automation or historical evidence. They
SHALL NOT be bulk-deleted merely because similar process files also exist on
the UCBLogo `wasm` branch.

Remove or relocate, with no submodule changes:

- `/home/jeff/ucblogo-copilot/docs/Makefile.am`
- `/home/jeff/ucblogo-copilot/docs/Makefile.in`
- `/home/jeff/ucblogo-copilot/docs/texinfo.tex`
- `/home/jeff/ucblogo-copilot/docs/ucblogo.1`
- `/home/jeff/ucblogo-copilot/docs/ucblogo.info`
- `/home/jeff/ucblogo-copilot/docs/ucblogo.texi`
- `/home/jeff/ucblogo-copilot/docs/rlogo.md`
- `/home/jeff/ucblogo-copilot/scripts/__pycache__/ci-test-stats.cpython-312.pyc`
- `/home/jeff/ucblogo-copilot/scripts/__pycache__/copilot_accounting.cpython-312.pyc`
- `/home/jeff/ucblogo-copilot/scripts/__pycache__/report-agent-usage.cpython-312.pyc`
- `/home/jeff/ucblogo-copilot/.vscode/browse.vc.db`
- `/home/jeff/ucblogo-copilot/.vscode/browse.vc.db-shm`
- `/home/jeff/ucblogo-copilot/.vscode/browse.vc.db-wal`
- `/home/jeff/ucblogo-copilot/.vscode/browse.vc.db.lock`

The canonical UCBLogo documentation locations are:

- `/home/jeff/ucblogo-copilot/ucblogo-code/docs/Makefile.am`
- `/home/jeff/ucblogo-copilot/ucblogo-code/docs/ucblogo.1`
- `/home/jeff/ucblogo-copilot/ucblogo-code/docs/ucblogo.texi`

Host scripts, plans, README text, and tests SHALL reference the canonical
submodule paths above rather than `/home/jeff/ucblogo-copilot/docs/ucblogo.*`.

## Problem

The host wrapper at `/home/jeff/ucblogo-copilot` and UCBLogo at
`/home/jeff/ucblogo-copilot/ucblogo-code` are separate repositories, but
several host Copilot and VS Code files still assume UCBLogo is the workspace
root.

Planning baseline:

- Host default/working branch: `main`
- Host `main`: `8e4e0ad25431413578a777843d23b6f07e57ea30`
- Submodule `integration`: `fa3ed7a97021e5993c2749f505ee25df5a3c15f2`
- Submodule `asan`: `fa3ed7a97021e5993c2749f505ee25df5a3c15f2`
- Frozen submodule `wasm`: `7bb80bbda33063ef69383e5d5e4bff5957c72b7f`
- Host `origin`: `n1ywb-1/ucblogo-copilot`
- Submodule `origin`: `n1ywb-1/ucblogo-code`
- Submodule `upstream`: `jrincayc/ucblogo-code`

## Scope

- Normalize the host gitlink and submodule metadata.
- Update host-wrapper build/deploy helpers, hooks, and VS Code configuration.
- Update active host documentation.
- Preserve native/ASAN and Web Edition behavior by branch.

Out of scope:

- Host or submodule CI, workflows, and remotes.
- Merging `asan` into `integration`.
- Advancing frozen `wasm`.
- Rebases, pushes, rewrites, or submodule branch changes.
- Historical reports/evidence.
- The submodule `contrib/vscode/c_cpp_properties.json` template as a default
  implementation change. It is inventoried as deferred to a separate approved
  submodule staging change; modifying it would advance or dirty integration.

## Parallel Implementation Map

Use a flat worker pool of at most eight. Implementation starts with a
read-only H0 baseline, then H1 normalizes submodule identity, then independent
workers run in parallel. The parent is the reducer and integration owner.
No worktree build or browser runtime is needed for any layout task.

| ID | Worker | Exact files and state | Depends on | Input/readiness | Focused check | Output contract | Review/commit owner |
|---|---|---|---|---|---|---|---|
| H0 | Parent | Session artifact `files/host-layout-baseline.json`; no repository edits | None | All live refs, status, index, remotes, workflow, cache, and historical inventory accessible | Timestamped read-only snapshot command or manifest generator | JSON contains host/submodule SHAs, branch names, status/index/gitlink state, remotes, workflow/historical hashes, and cache state | Parent captures; independent QA reviews I1 comparison |
| H1 | Submodule metadata worker | `.gitmodules`, host gitlink entry, submodule sync metadata | H0 | H0 records integration SHA and clean submodule | `git submodule status --recursive`; `git ls-files --stage ucblogo-code`; submodule status | Gitlink equals integration SHA; internal Git metadata agrees; no submodule commit/branch change | Parent; no commit without approval |
| V1 | Host VS Code worker | `.vscode/launch.json`, `.vscode/c_cpp_properties.json`, `.vscode/settings.json` disposition | H0 | Host workspace root and submodule path exist | JSONC-aware parse; assert launcher/output/include/browse paths | Launch/include/browse paths use `ucblogo-code`; settings remain unchanged unless a hook path requires a real change | Parent; no commit without approval |
| S1 | Build/script worker | `scripts/build-help.js`, `scripts/build-help-docs.js`, `scripts/stage-web-deploy.js`, new `scripts/build-help-docs.test.js`, new `scripts/layout-source.test.js`, new `scripts/stage-web-deploy.test.js` | H0, H1 | Submodule path exists; native/ASAN and wasm inventories known | Exact three `node --test` commands in the verification section | Submodule source resolution, branch-aware links, missing-source errors, and positive staged-source behavior pass | Parent; no commit without approval |
| G1 | Hooks worker | `scripts/format-whitespace.js`, `.github/hooks/format-whitespace.js`, existing `scripts/format-whitespace.test.js`, `.github/hooks/format-whitespace.test.js`, `.github/hooks/guard-generated-files.js`, `.github/hooks/guard-generated-files.test.js` | H0, H1 | Temp host/submodule Git fixture roots exist | Combined Node test command in the verification section | Host/submodule `--changed` and Stop formatting, nested submodule generated-file cases, no CI/pre-push change | Parent; no commit without approval |
| D1 | Docs/cache worker | `docs/Makefile`, `docs/plans/turtle-graphics-skill-test-plan.md`, `.gitignore`, `.vscode/browse.vc.db`, `browse.vc.db-shm`, `browse.vc.db-wal`, `.vscode/browse.vc.db.lock` | H0 | H0 records baseline cache/index state and desired ignore entries | Read-only diff/status check plus targeted file and JSON searches | Stale Makefile removed; browse cache removed/ignored; active turtle plan references submodule; historical plans unchanged | Parent; no commit without approval |
| I1 | Parent/reducer | No source edits; integration verification | H1, V1, S1, G1, D1 | Every worker has a passing or explicit blocked output contract | H0 snapshot comparison; branch/status; workflow/remote; JSONC/test evidence | Final diff, preservation evidence, exact test evidence, and branch status | Independent QA reviews; parent integrates; no commit/push without approval |

Wave definitions:

- Wave 0: H0 only.
- Wave 1: V1 and D1 run in parallel after H0; they touch disjoint host
  configuration/cache/documentation files and do not require H1.
- H1 runs serially after H0 and is the submodule-registration gate.
- Wave 2: S1 and G1 run in parallel after H1, using temp directories and fixture
  copies; they must not configure or build the real submodule.
- Gate I1 waits for H1, V1, D1, S1, and G1; I1 is the only reducer.

Serial-only constraints:

- H1 runs before submodule-aware script/hook tests because S1/G1 resolve the
  real submodule as a Git/workspace fixture.
- V1 and D1 do not depend on H1 and may run in Wave 1.
- S1/G1 may run in parallel in Wave 2 and must not configure or build the real
  submodule.
- I1 waits for every worker and is the only reducer.

Critical path: `H0 -> H1 -> max(S1, G1) -> I1`. V1 and D1 are parallel
non-blocking Wave 1 tasks; I1 cannot complete until they pass, but neither
extends the longest serial dependency unless it fails and requires repair.

Worker handoff contract: each worker returns a concise list of changed files,
test commands, test results, and preservation risks. H1 and I1 explicitly
return branch SHAs and remotes. The parent rejects/withholds integration if a
worker changes workflow, remote, or submodule branch state.

Commit/review contract: no worker commits. H0 is read-only and I1 is a
verification/review gate, not an implementation commit. A separate independent
QA review verifies I1 and the staged diff. No commit or push occurs unless the
user explicitly approves the commit stage.

Rollback contract: no `reset --hard`, force-push, rebase, or branch deletion.
Before H1, snapshot H0. Revert only the exact files or gitlink entry changed
by a worker, using the baseline diff and normal uncommitted/committed rollback
steps; restore submodule metadata with `git submodule sync` and a read-only
verification. The submodule remains at `fa3ed7...` unless the user separately
approves a submodule commit.

## Exact File and Artifact Inventory

### Submodule registration

- `.gitmodules` already names `ucblogo-code`; H1 adds or verifies the host
  gitlink at `fa3ed7a97021e5993c2749f505ee25df5a3c15f2`.
- The internal `.git/modules/ucblogo-code` directory and
  `ucblogo-code/.git` pointer must agree.
- Host `main` remains the host working branch. No submodule commit or branch
  advance is part of the default implementation.

### VS Code configuration

- `.vscode/launch.json` uses
  `${workspaceFolder}/ucblogo-code/ucblogo-node.js`,
  `${workspaceFolder}/ucblogo-code/tests/test.lg`, and the submodule working
  directory.
- `.vscode/c_cpp_properties.json` prefixes UCBLogo source/include/browse paths
  with `${workspaceFolder}/ucblogo-code` while retaining system include paths.
- `.vscode/settings.json` has no UCBLogo code-root path. It configures the
  MSYS2 terminal as MINGW64 and preserves wrapper script terminal approvals.
  require a real layout change.
- `.vscode/browse.vc.db`, `browse.vc.db-shm`, `browse.vc.db-wal`, and
  `.vscode/browse.vc.db.lock` are host-only generated cache. D1 removes cache
  state and ignores it in the host `.gitignore`; it is not moved to the
  submodule and is not source.
- `ucblogo-code/contrib/vscode/c_cpp_properties.json` contains the layout
  dependent `/home/jeff/ucblogo-code/emsdk/upstream/**` path, but changing it
  is deferred. It belongs to a separate submodule staging commit on
  `integration`, and advancing that commit or dirtying the submodule requires
  explicit user approval.

### Build and deployment scripts

- `scripts/build-help.js` and `scripts/stage-web-deploy.js` derive their default
  source root from `../ucblogo-code` relative to `scripts/`.
- `scripts/stage-web-deploy.js` preserves `--source` and `--expect-version`.
- `scripts/build-help.js` preserves its output option and exposes testable
  submodule-root resolution.
- `scripts/build-help-docs.js` renders repository links using the submodule:
  named `integration`, `asan`, or `wasm` use that branch name; detached HEAD
  uses the exact SHA.
- Native `integration`/ASAN checkouts may lack `package.json`, `shell.html`,
  `pre.js`, `liblogo.js`, `manifest.json`, and Web outputs. The scripts report
  a named missing-source error rather than fallback to the host wrapper.

### Hooks

- `scripts/format-whitespace.js` enumerates host and submodule changed paths
  independently for `--changed`.
- `.github/hooks/format-whitespace.js` handles host paths and
  `ucblogo-code/...` paths, correctly roots the submodule, and never formats
  the submodule gitlink itself.
- `.github/hooks/guard-generated-files.js` protects host generated outputs and
  the same generated basenames under `ucblogo-code/`; read-only operations
  remain unblocked.
- `.github/git-hooks/pre-push` and the CI/remotes scripts are excluded and
  unchanged.

### Active and historical documentation

- `docs/plans/turtle-graphics-skill-test-plan.md` is active setup
  documentation and is updated to run under
  `/home/jeff/ucblogo-copilot/ucblogo-code` on `integration`/`asan` or an
  explicitly selected Web branch, never an assumed `wasm`.
- `docs/Makefile` is a tracked generated artifact containing stale
  `/home/jeff/ucblogo-code` absolute paths and is removed.
- `docs/plans/historical-native-build-evidence.md`,
  `docs/research/url-hash-logoversion-2026-11-22.md`,
  `docs/qa-result-log.md`, and
  `docs/plans/web-edition-subdirectory.md` are historical/superseded and remain
  unchanged; their old paths are not globally rewritten.

## Implementation Approach

1. **Capture H0 preservation snapshot**
   - Write the session artifact named in H0 with host SHA/branch/status/index,
     submodule HEAD/branches/status/dirty state, host and submodule gitlink
     presence, host/submodule remote URLs, workflow hashes, browse-cache state,
     and historical-document hashes.
   - The initial live host state is `main` at
     `8e4e0ad25431413578a777843d23b6f07e57ea30`, tracking local
     `origin/main` while `ucblogo-code/` is untracked and no gitlink is recorded.
   - The initial submodule state is clean `integration` at
     `fa3ed7a97021e5993c2749f505ee25df5a3c15f2`, with internal
     `.git/modules/ucblogo-code` metadata already self-consistent.
   - Record every file under both `.github/workflows/` trees, including
     host `development-orchestration.md`, `ci.yaml`, `cd.yaml`, and
     `deploy-web.yaml`, plus submodule `ci.yaml` and `cd.yaml`.
   - Record exact remote entries: host `origin`;
     submodule `origin` and `upstream`. No network refresh is allowed.
   - Record browse-cache state: host DB/SHM/WAL are ignored and
     `.vscode/browse.vc.db.lock` is tracked; no submodule browse cache is present.
   - Hash historical/superseded files
     `docs/plans/historical-native-build-evidence.md`,
     `docs/research/url-hash-logoversion-2026-11-22.md`,
     `docs/qa-result-log.md`, and
     `docs/plans/web-edition-subdirectory.md`.
   - Use H0 rather than hard-coded SHA values for comparison. The live starting
     workflow hashes are reference evidence: host
     `development-orchestration.md` `791f0b2031d6d97e0ddac8febb1b0a223f4fe839bbcc3ff75c32cddb28138a07`,
     `ci.yaml` `53790ed73c2f490acaeb5b4649f76a7454ece5bad752ae55dcb209f9689c986d`,
     `cd.yaml` `9307f075980bb4958ecf8b3ef834ec69ebb82b5b62a3b7888856b4442554814f`,
     `deploy-web.yaml` `a6504018fbb5744e1851a6b04e5b6b977a641ad52598a1ba7fe5eb5f35dff4de`;
     submodule `ci.yaml`
     `6fdfa9244e81fe52f37978f5c9573ede795e1caed53f9fbbaf3ca7bc25c887a8`
     and `cd.yaml`
     `6ea27733dc56d8fc1a17b25fdec0a688c1f7e322467dedf9e180ae860e4d9037`.

2. **Normalize H1 submodule registration**
   - Confirm `.gitmodules`.
   - Add the `ucblogo-code` gitlink at the integration SHA.
   - Sync internal metadata and verify status.
   - Do not change the submodule commit or branch.

3. **Apply parallel V1/S1/G1/D1 changes**
   - V1 updates host VS Code source paths and cache configuration.
   - S1 adds submodule-aware source resolution and focused tests.
   - G1 extends host/submodule formatting and generated-file guards.
   - D1 removes stale generated artifacts/cache and updates active setup docs.

4. **Parent review and I1 integration**
   - Compare every H0 workflow/remote/history baseline.
   - Compare host/submodule branch SHAs.
   - Reconcile the staged diff and test evidence.
   - Do not commit or push unless the user explicitly approves that action.

## Concrete Verification Cases

Run only focused layout/unit tests; no real build or browser test is required
for this layout plan.

- `node --test scripts/build-help-docs.test.js` verifies help links for
  `integration`, `asan`, `wasm`, and a detached SHA fixture.
- `node --test scripts/layout-source.test.js` creates a temporary wrapper root
  and submodule fixture; asserts that default source is
  `wrapper/ucblogo-code`, an explicit `--source` override wins, and an
  integration/ASAN fixture missing Web files produces a named error containing
  the submodule path and no wrapper fallback.
- `node --test scripts/stage-web-deploy.test.js` creates:
  - A native fixture with none of the Web files; asserts `stage()` fails before
    target creation and names the missing required inventory.
  - A positive Web fixture containing `ucblogo.html`, `ucblogo.js`,
    `ucblogo.wasm`, `sw.js`, `manifest.json`, `help/docs.json`, a
    `workbox-12345678.js` runtime, and matching precache/revision entries;
    asserts the staged inventory, MD5 revisions, and target differ from source.
- `node --test scripts/format-whitespace.test.js .github/hooks/format-whitespace.test.js .github/hooks/guard-generated-files.test.js`
  creates separate temporary host and submodule Git roots. It writes changed
  host/submodule Markdown files and asserts `--changed`/Stop formats both roots
  independently. Guard fixtures assert a nested `ucblogo-code/ucblogo.js`,
  `ucblogo-code/ucblogo.wasm`, and `ucblogo-code/sw.js` edit asks for
  confirmation, a nested read-only access does not ask, and a host
  `ucblogo.js` edit retains existing behavior.
- JSONC-aware checks cover `.vscode/launch.json`,
  `.vscode/c_cpp_properties.json`, and `.vscode/settings.json`; launch comments
  are accepted and the effective UCBLogo paths are asserted.
- H0/H1 verification:
  host is on `main`; submodule status is clean on `integration`;
  integration/asan remain `fa3ed7...`; wasm remains `7bb80...`;
  remotes and workflow hashes match H0.
- Host status has no untracked `ucblogo-code/`; it is a gitlink.
- `docs/Makefile` is absent; the turtle plan contains no old workspace or
  assumed-`wasm` instruction.
- Historical reports and workflow files are byte-identical to H0.

## QA Gate

Revised QA will check:

- Complete task ownership, readiness, dependencies, critical path, handoffs,
  isolated state, review/commit ownership, and rollback.
- The submodule advance/dirty-state contradiction is removed.
- Deferred submodule template changes are clearly separated from default host
  layout work.
- Exact test-file and test-case coverage.
- Host browse cache is source-excluded.
- Native/ASAN and positive Web fixture behavior.
- Host/submodule branch, remote, workflow, and historical-document
  preservation.

Implementation requires an explicit approved implementation stage after this
plan checkpoint. It also requires separate explicit approval for any submodule
commit or git history action.
