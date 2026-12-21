# Session Retrospective: SnapScript Web Preview Release

**Status:** Special Web Edition preview deployed and verified

**Retrospective date:** 2026-12-21 UTC

**Scope:** SnapScript/UCBLogo interpreter integration, dedicated source branch,
embedded VFS assets, accessible starter banner, special GitHub Pages subtree,
CI deployment, public browser validation, and release cleanup

## Outcome

The session delivered a dedicated SnapScript Web Edition at:

<https://n1ywb-1.github.io/ucblogo-code/snapscript/>

Completed:

- Created and published source branch `snapscript-preview`.
- Added a dedicated workflow that builds the UCBLogo Web Edition and updates
  only the `snapscript/` subtree on `gh_pages`.
- Embedded the generated SnapScript interpreter and four ASV examples into the
  WebAssembly virtual filesystem under `/snapscript/`.
- Added a keyboard- and screen-reader-named starter banner with actions for
  Fibonacci, FizzBuzz, a recursive fractal tree, and 50,000 tail-recursive
  calls.
- Added a starter action that opens raw ASV in the built-in Logo editor.
- Added clean-directory `index.html` staging and a PWA manifest scoped to the
  special preview URL.
- Verified the live HTML, manifest, service worker, cache prefix, public
  browser flow, and preservation of the normal Web Edition root.
- Measured a 1.16 MB service-worker precache and an approximately 2.1 MB staged
  directory including icons, Help documents, source maps, and Workbox.

Not completed:

- The special preview was not promoted to the normal Web Edition root.
- Native wxWidgets or macOS/Windows graphics validation was not part of this
  Web-only release.
- No PR was opened for the `snapscript-preview` branch; the requested release
  was delivered directly from the special branch.
- The workflow's cross-repository commit-reachability gate remains to be
  implemented; the current release repaired its failure manually.

## Repository State

Final evidence snapshot at `2026-12-21T05:57:28Z`:

### Snap Agent

- Repository: [n1ywb-1/snap-agent](https://github.com/n1ywb-1/snap-agent)
- Branch: `master`
- Published HEAD:
  [`446d0df`](https://github.com/n1ywb-1/snap-agent/commit/446d0df34a8913c676b75e3a1c12f21ede22721d)
- `master` matched `origin/master`.
- The runtime implementation used by the preview was
  [`806c175`](https://github.com/n1ywb-1/snap-agent/commit/806c175fc867fef1bc3d0f572aae4e56011a6d34),
  followed by the design-record commit.
- Worktree: clean.

### UCBLogo Web Edition

- Repository:
  [n1ywb-1/ucblogo-code](https://github.com/n1ywb-1/ucblogo-code)
- Special branch: `snapscript-preview`
- Branch HEAD and remote:
  [`4822e94`](https://github.com/n1ywb-1/ucblogo-code/commit/4822e94ef89a822e5f61f9ef3f1d266128d70be3)
- The source release commit was
  [`dcd0dea`](https://github.com/n1ywb-1/ucblogo-code/commit/dcd0dea79944c813a187d163b96a610796282bad).
- The follow-up corrected the pinned cross-repository source commit.
- The working checkout was restored to pristine `master` after publication;
  the special branch remained published and synchronized.
- Worktree: clean.

### Host wrapper

- Repository:
  [n1ywb-1/ucblogo-copilot](https://github.com/n1ywb-1/ucblogo-copilot)
- Branch: `main`
- HEAD:
  [`15ee31e`](https://github.com/n1ywb-1/ucblogo-copilot/commit/15ee31e6714b66f533aea6fd6034cdf3bc70860e)
- `main` was three commits ahead of `origin/main`.
- Host worktree: clean.
- The host submodule was restored to its normal `master` pointer rather than
  advancing `main` to the special release branch.
- Unsaved editor-buffer state remains unknown; Git cleanliness cannot establish
  editor save state.

## Published Release Evidence

- Workflow:
  [Deploy SnapScript Preview](https://github.com/n1ywb-1/ucblogo-code/actions/runs/50737580393)
- Workflow outcome: success, 4 minutes 36 seconds.
- Live directory: <https://n1ywb-1.github.io/ucblogo-code/snapscript/>
- Live HTML, manifest, and service worker returned HTTP 200.
- The live manifest reported:
  - name: `Accessible Script Preview in UCB Logo`;
  - start URL: `/ucblogo-code/snapscript/`;
  - scope: `/ucblogo-code/snapscript/`.
- The service worker precached the special-subpath HTML, JavaScript, and Wasm
  files.
- The normal root URL still returned 200 and did not contain the SnapScript
  banner.

## QA and Review

### Source and staging

`npm run test:source` passed:

- 120 tests discovered;
- 116 passed;
- 4 skipped;
- 0 failed.

This included the new nested-target staging test, source constraints, storage
tests, Help generation, runner tests, and formatting checks.

Additional checks:

- `git diff --check`: passed.
- `node --check pre.js`: passed.
- SnapScript browser fixture syntax: passed.
- Markdown whitespace check: passed.
- Workflow YAML inspection: passed.

### Build

The isolated Emscripten build produced:

- `ucblogo.html`;
- `ucblogo.js`;
- `ucblogo.wasm`;
- `sw.js`;
- Workbox runtime and source map.

Measured runtime artifacts:

- HTML: 55,258 bytes;
- JavaScript: 194,030 bytes;
- Wasm: 906,464 bytes;
- embedded SnapScript corpus: approximately 68 KB;
- Workbox precache: 1.16 MB.

The 100 MB figure in the Workbox configuration was a maximum input-scan
allowance, not artifact size.

### Browser

The focused `SNAPSCRIPT-001` test passed:

- local isolated build;
- exact staged `/snapscript/` path;
- public GitHub Pages URL.

Verified behavior:

- the banner is visible and labeled;
- starter buttons become available after Logo initialization;
- all five VFS files exist;
- Fibonacci runs from the embedded source and prints `55`;
- the program opens in the built-in editor as raw ASV;
- final turtle state reports `0 0 0`.

No independent named Development QA or Development Reviewer assignment was
used for this release. The public-browser and CI evidence above is owner-run
verification, not a substitute for formal role-based QA.

## Defects and Decisions

### Stale root build blocked a safe in-place clean

- **Observed:** The preserved root Makefile attempted Autotools regeneration
  and failed because generated `config.guess`/`config.sub` inputs were absent.
- **Resolution status:** Resolved.
- **Work toward resolution:** Work stopped at the stale-artifact gate and moved
  to an isolated out-of-tree Emscripten build. Generated root artifacts were
  later removed.
- **NCR coverage:** No separate NCR; this was a contained build-state issue
  repaired before source release or publication.

### Out-of-tree legacy paths assumed in-tree files

- **Observed:** The legacy help generator and Emscripten embed step expected
  `usermanual`, `helpfiles/`, `web.lgo`, tests, scripts, and other inputs in
  the current build directory.
- **Resolution status:** Resolved.
- **Work toward resolution:** The isolated build materialized only the needed
  local read/write inputs. The merged upstream `makehelp` fix was cherry-picked
  onto the special branch with upstream-authoritative contents.
- **Evidence:** Preview branch commits
  [`4ec7037`](https://github.com/n1ywb-1/ucblogo-code/commit/4ec7037)
  and
  [`287c8a2`](https://github.com/n1ywb-1/ucblogo-code/commit/287c8a2).

### External Emscripten embed paths were rejected

- **Observed:** Emscripten refused embedding paths outside the build directory.
- **Resolution status:** Resolved.
- **Work toward resolution:** The Makefile now copies the pinned Snap Agent
  interpreter and examples into a local `snapscript-vfs/` staging directory
  before embedding them at `/snapscript/*`.
- **Result:** External source and VFS destination remain distinct; CI can
  check out Snap Agent in a sibling path without embedding that path directly.

### Sequential Logo commands could not share one input turn

- **Observed:** A combined `load ... peg.runfile ...` command caused the loaded
  generated interpreter to consume the action incorrectly.
- **Resolution status:** Resolved.
- **Work toward resolution:** The banner action loads the interpreter, waits
  for observable evaluator idle, and then submits the ASV action.

### `readrawline` did not provide the embedded Web source reliably

- **Observed:** The embedded ASV file existed and its bytes were correct, but
  the Logo file-reading path failed at the first parse character in the Web
  preload build.
- **Resolution status:** Resolved for the preview.
- **Work toward resolution:** Trusted Web UI code reads embedded bytes through
  the Emscripten `FS` API, converts each line to a vbarred Logo list member,
  and passes that data into `peg.run`. Editing copies the original ASV bytes to
  `/d/`, opens the built-in editor, and runs the edited bytes.
- **Boundary decision:** This remains UI/VFS glue in `pre.js`; no interpreter
  ABI or C/JS bridge primitive was changed.

### Clean-directory argument parser shadowed the `index` flag

- **Observed:** The staging loop's `index` loop variable shadowed the
  `let index = false` option and consumed `--index` incorrectly.
- **Resolution status:** Resolved.
- **Work toward resolution:** Renamed the option to `createIndex` and added a
  nested-target regression test that verifies `index.html` bytes equal
  `ucblogo.html`.

### Workflow pinned locally available but unpublished commits

- **Observed:** Two CI runs failed at `Checkout SnapScript source` because
  the pinned Snap Agent refs were not reachable from the remote repository.
- **Resolution status:** Resolved for this release; automatic prevention
  remains open.
- **Work toward resolution:** Pushed the verified Snap Agent branch, changed
  the workflow pin to published implementation commit `806c175`, reran the
  deployment, and verified the live result.
- **NCR:** [#85](https://github.com/n1ywb-1/ucblogo-copilot/issues/85).

## Process Decisions

1. Use a dedicated `snapscript-preview` source branch instead of changing the
   root release trigger.
2. Publish to a subdirectory with a scope-specific service worker and manifest.
3. Keep the normal Web Edition root untouched.
4. Use a pinned external Snap Agent revision rather than duplicating the
   generated interpreter into UCBLogo source.
5. Stage external files locally before Emscripten embedding so the VFS and
   source checkout paths are independent.
6. Use the built-in Web editor for raw ASV and the native Logo interpreter for
   execution.
7. Delegate long Emscripten/build-monitoring phases to short-lived agents and
   keep only concise status/artifact evidence in the parent context.

## Lessons Learned

1. Verify exact cross-repository ref reachability before publishing a workflow
   that pins another repository by commit.
2. Treat URL path, filesystem path, and VFS path as separate namespaces and
   test each one explicitly.
3. Out-of-tree builds expose legacy implicit assumptions earlier than CI;
   materialize only the generated inputs needed for reproducibility.
4. Browser behavior must be checked against staged bytes, not just the build
   directory, because path scope and service-worker behavior are release
   properties.
5. The release itself remained small: the full special subtree was about
   2.1 MB. A large scan threshold is not evidence of a large app.
6. Fixed UI actions are appropriate `pre.js` consumers of the trusted
   Emscripten `FS` API; user-level Logo/JavaScript integration can continue to
   use `runjs`.
7. Older Logo programs and the generated SnapScript interpreter supplied
   complementary evidence: familiar recursion/turtle idioms shaped the
   examples, while grammar generation and browser tooling made the release
   testable quickly.

## Next State

- Public preview:
  <https://n1ywb-1.github.io/ucblogo-code/snapscript/>
- Special branch:
  [`snapscript-preview`](https://github.com/n1ywb-1/ucblogo-code/tree/snapscript-preview)
- Snap Agent `master`, UCBLogo `master`, and host `main` worktrees were clean
  at evidence capture.
- UCBLogo special-branch HEAD matched
  `origin/snapscript-preview` at `4822e94`.
- Snap Agent `master` matched `origin/master` at `446d0df`.
- Host `main` remained three local commits ahead of `origin/main`; this
  retrospective does not push those commits or imply that they are published.
- Implement the cross-repository commit-reachability release gate as tracked
  by [#85](https://github.com/n1ywb-1/ucblogo-copilot/issues/85).

<!-- Co-authored by GitHub Copilot. Scope: SnapScript Web preview release retrospective. Model and reasoning-effort setting unavailable. Energy (kWh) and CO2 unavailable; no measured data or defensible estimation inputs available. -->
