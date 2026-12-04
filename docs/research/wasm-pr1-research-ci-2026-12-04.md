# Research Findings: CI, Artifacts, Xvfb/Pillow, and Negative Paths for PR 1

**Status:** Complete
**Researched:** 2026-12-04 (UTC)
**Question:** Which existing CI, artifact, Xvfb/Pillow, and negative-path evidence can PR 1 reuse without inspecting or implementing the wx smoke/baseline details assigned elsewhere?

**Scope and assumptions:** Read-only research limited to the verified `ucblogo-code` submodule and the supplied PR 1 plan. The wx smoke implementation, six baselines, and complete scene/driver details were not inspected. No build, test, package installation, live GitHub run, source edit, or CI edit was performed. Public Ubuntu package, GitHub runner, upload-artifact, and Pillow sources were checked for package and API evidence.

## Key Findings

1. The existing CI already builds with wx objects and runs `UnitTests.lg` under `xvfb-run` under one Ubuntu job. It sets a 5-minute job timeout and a 2-minute test-step timeout, exports `LOGOLIB`, writes a plain-text result file, grades that file with `awk`, and archives it even when earlier steps fail. [C1]
2. The existing package setup does not explicitly install Xvfb or Pillow. It already relies on `xvfb-run` for the UnitTests run, but the dependency step installs only the wx/GTK/build packages; PR 1 package setup is therefore a new, explicitly owned concern. [C1][C2]
3. The repository has no current Python smoke, `.py` harness, wx baseline directory, reports directory, `results.txt`, `artifact-index.md`, or Pillow/Xvfb setup in this submodule. [C2][C5]
4. The Logo UnitTests framework has reusable text-result and failure grading conventions: tests print fixed-width `TestName...` lines, each result ends with `Ok`, `Failed`, or `Error`, and command-line `-f` redirects output and `-x` runs and exits. The CI then treats any non-`Ok` test line as an error and exits nonzero. [C3][C4]
5. Existing Logo tests contain negative argument/error cases, for example bad random ranges and invalid file/macro operations, but these validate Logo-language behavior. They are not process, acknowledgement, timeout, stale-file, or visual negative-path harnesses for a GUI smoke driver. [C4][C5]
6. PR 1's plan requires a human-reviewable report directory containing all baselines, captures, mismatch PNGs, `results.txt`, acknowledgement/command scripts, application/Xvfb logs, and `artifact-index.md`; it proposes stable five-stage filenames for Text, Graphics, and File I/O and explicit fields for stage, baseline/fresh paths, mismatch ratio, pass/fail, and direct PNG links. HTML-string is deferred. [C6]
7. `python3-pil`, `xvfb`, `x11-apps`, `x11-utils`, and `xauth` are present in both Ubuntu 24.04 (Noble) and Ubuntu 26.04 (Resolute) package catalogs. The package name for Pillow is valid without a pip install on both releases. Package versions differ by release. [C7][C8]
8. Pillow's `ImageChops.difference()` is explicitly an absolute, pixel-by-pixel difference; the PR 1 visual gate still requires image-size/mode and mismatch-metric rules before it can be made reproducible. [C10]
9. GitHub Actions' `upload-artifact@v4` supports `if-no-files-found: error`, retention periods, and unique artifact names; it is immutable and matrix jobs need distinct names. The current repository uses `upload-artifact@v4` and one `if: always()` CI archive but no `if-no-files-found` or explicit retention setting. [C9][C1]
10. `ubuntu-latest` was scheduled to roll from Ubuntu 24.04 to 26.04 between October 19 and November 19, 2026. As of this report, the PR 1 plan's unpinned `ubuntu-latest` dependency is therefore a release-migration and package-version risk. [C8]

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| C1 | CI has a single `build_and_test` Ubuntu job, wx 3.2.9 matrix, 5/2-minute timeouts, objects build, `xvfb-run`, UnitTests result output/grading, `if: always()` artifact upload, and no retention/no-missing-file setting. | Direct observation | High; exact workflow lines inspected. | `.github/workflows/ci.yaml:1-70` | Reuse the job structure and `always` upload pattern, but explicitly add smoke setup and stricter artifact no-file behavior. |
| C2 | Existing dependency setup lists GTK/wx/notify only; no Python/Pillow or explicit X package setup is present. There is no `reports/wx-smoke`, `.py`, baseline, or artifact-index implementation in the submodule. | Direct observation | High; exhaustive scoped workspace text/directory searches. | `.github/workflows/ci.yaml:31-39`; submodule root/tests and package-file searches | Package setup, directories, baselines, and harness are PR 1 additions rather than existing reuse. |
| C3 | UnitTests print fixed-width `TestName...`, classify success/error/failure, support `-f` output and `-x` run-and-`BYE`, and the CI grades any test line not ending in `Ok`. | Direct observation | High; implementation and invocation are exact. | `ucblogo-code/tests/UnitTests.lg:24-39,124-154`; `ucblogo-code/.github/workflows/ci.yaml:46-64` | Reusable text/result convention and shell exit pattern; do not assume a Logo result line is a process-cleanup or visual verdict. |
| C4 | Logo negative tests catch expected errors and verify error identities for random bad inputs, invalid file arguments, and macro stop behavior. | Direct observation | High; exact test procedures inspected. | `ucblogo-code/tests/UnitTests-Random.lg:52-81`; `ucblogo-code/tests/UnitTests-Files.lg:116-130`; `ucblogo-code/tests/UnitTests-Macros.lg:73-92` | Shows an existing `CATCH "Error` pattern, but no reusable GUI process/harness semantics. |
| C5 | No Python file, shell smoke harness, acknowledgement/polling code, stale-ack check, or wx baseline is present in the submodule under the scoped search. `winbuild.sh` is Windows build automation, not an evidence-harness analogue. | Direct observation | High; `.py`/`.sh` and negative-term searches produced no matching harness. | Submodule root and scoped searches; `ucblogo-code/winbuild.sh:1-11` | Confirms the plan's negative checks are genuinely missing and need separate coverage. |
| C6 | PR 1's approved plan prescribes OS `python3-pil`, X packages, `TMPDIR="$GITHUB_WORKSPACE/reports/wx-smoke"`, broad artifact contents, stable names, always-archive behavior, and process/ack negative cases. | Proposal from supplied plan, not implemented fact | High on plan text; implementation status remains absent. | `docs/plans/wasm-upstream-pr-1-wx-smoke.md:9,40-66,100-143` | Planning dependencies and intended evidence contract; not evidence that setup or harness currently works. |
| C7 | Ubuntu package catalogs list `python3-pil` and the X packages for amd64 and the other published architectures in Noble and Resolute. | Documented fact | High; primary Ubuntu/Launchpad package pages opened. | Ubuntu Noble: <https://launchpad.net/ubuntu/noble/+package/python3-pil>, <https://launchpad.net/ubuntu/noble/+package/xvfb>, <https://launchpad.net/ubuntu/noble/+package/x11-utils>, <https://launchpad.net/ubuntu/noble/+package/x11-apps>, <https://launchpad.net/ubuntu/noble/+package/xauth>; all no publication date shown. Ubuntu Resolute: corresponding URLs under `https://launchpad.net/ubuntu/resolute/...`; fetched 2026-12-04. | Supports package-name/OS-package decisions, but package versions and apt success on the live runner remain unverified. |
| C8 | The Ubuntu 24.04 package generation carries Pillow 10.2.0, while Resolute lists Pillow 12.1.1/other package versions; GHA's `ubuntu-latest` migration from 24.04 to 26.04 was announced for October-November 2026. | Documented fact | High; official GitHub changelog plus package catalogs. | <https://github.blog/changelog/2026-09-17-ubuntu-26-generally-available-and-latest-migration/> (2026-09-17); <https://raw.githubusercontent.com/actions/runner-images/main/images/ubuntu/Ubuntu2604-Readme.md> (image version 20261122.9.1); package URLs in C7 | Reproducibility depends on runner pinning/version policy and tests under the selected Ubuntu release. |
| C9 | `upload-artifact@v4` is idempotent/immutable, requires unique names for matrix artifacts, supports `if-no-files-found: error`, and permits 1-90-day explicit retention. | Documented fact | High; official action README opened. | <https://raw.githubusercontent.com/actions/upload-artifact/main/README.md>, fetched 2026-12-04 | Artifact naming, no-file behavior, and retention are reusable constraints. |
| C10 | Pillow's official implementation describes `ImageChops.difference()` as absolute pixel-by-pixel difference and states that most ImageChops operations are for 8-bit modes. | Documented fact | High; official Pillow source and docs opened. | <https://raw.githubusercontent.com/python-pillow/Pillow/main/src/PIL/ImageChops.py>; <https://pillow.readthedocs.io/en/stable/reference/ImageChops.html>; fetched 2026-12-04 | Supports the visual-diff mechanism category, while size, mode, tolerance, and mismatch ratio remain unverified implementation decisions. |
| C11 | Submodule verification resolves to `/home/jeff/ucblogo-copilot/ucblogo-code`; at head `1141c2101d9a0a6ecc86eba258a444bdb0eaaaf2`, the branch is `integration`, and status/diff are clean. | Direct observation | High. | Git: `git rev-parse`, `git status --short --branch`, `git diff --stat`, 2026-12-04 UTC | Establishes the evidence revision and absence of task-owned source changes. |

## Options and Trade-offs

- **Extend the existing `build_and_test` job versus a separate smoke job:** The existing job already builds and has Xvfb UnitTests; extending it minimizes duplicate builds but couples the smoke setup to the unit-test job and timeout. A separate smoke job would isolate failures but would need a build/package dependency and artifact ownership. The plan currently favors extending the existing wx objects job. [C1][C6]
- **Explicit Xvfb setup versus relying on runner/preinstalled `xvfb-run`:** Explicit apt packages make intent reproducible and align with the package list in the PR plan, while relying on runner state preserves the smallest diff but is sensitive to Ubuntu runner changes. [C1][C7][C8]
- **One directory upload versus split artifacts:** A single `reports/wx-smoke/**` artifact gives human-reviewable index and file locality, whereas split artifacts can isolate baselines/logs/captures but require more matrix-safe names and coordination. The plan selects one directory and an explicit no-file failure. [C6][C9]
- **Strict zero mismatch versus a tolerance metric:** The plan treats `0.000%` or an approved replacement as the merge target, while Pillow can support a pixelwise difference and generated mismatch image. A tolerance policy trades platform sensitivity against the risk of accepting appearance changes; the package and image mode/size rules remain to be established. [C6][C10]
- **Archive result text alone versus archive all diagnostics:** The current UnitTests artifact retains only `logo-unit-test-results.txt`; PR 1's richer artifact is easier to review but larger and needs no-file/retention/index rules. [C1][C6][C9]

## Conflicts and Counterevidence

- The plan says the existing wx UnitTests job shall remain unchanged except for directly necessary setup, but CI evidence shows no explicit Xvfb/Python setup. [C1][C6]
- `xvfb-run` is already used successfully as evidence in current CI; this does not prove that the proposed package list or a separate GUI smoke process is installed or healthy under the migrated runner. [C1][C7][C8]
- The existing UnitTests result format is a robust shell-gradeable convention, but it contains no structured stage, mismatch, acknowledgement, process, or log fields required by the PR artifact. [C3][C6]
- Ubuntu package catalogs confirm package names in Noble and Resolute, but neither source proves live `apt-get` success or exact runner geometry; actual GHA validation remains a plan dependency. [C7][C8]
- The repository's CD workflow uses `upload-artifact@v4` but only in success-oriented archive steps. It does not establish a repository-wide `always`/retention/no-file convention. [C1][C9]

## Constraints and Dependencies

- PR 1 requires the wx objects executable, Xvfb/Xauthority, OS Python/Pillow, stable output paths, and human-controlled baselines. [C1][C6][C7]
- The plan's `TMPDIR` is workspace-specific; stale temporary files and acknowledgement state must be removed or detected before fresh runs. [C6]
- Artifact names must remain unique under `upload-artifact@v4`, and the no-file condition must fail rather than warn. [C9]
- The merge gate depends on negative tests returning nonzero failures while retaining diagnostics, and on a separate pass/fail result not being converted into aggregate passing text. [C6]
- The repository is currently clean at submodule head `1141c2101d9a0a6ecc86eba258a444bdb0eaaaf2`; PR 1 would need task-owned files in CI/tests/baselines/report locations. [C11]

## Unknowns and Unverified Items

- The live GitHub Ubuntu image and exact 24.04 versus 26.04 package versions are not verified in this workspace.
- No live smoke baseline, window geometry, capture mechanism, display depth, font or widget geometry, or CI-only baseline freshness evidence was inspected or run.
- No acknowledgement protocol, stale-ack cleanup, process PID ownership, post-`bye` cleanup behavior, early-exit semantics, or poll timeout currently exists.
- No `xwd`, Pillow `ImageGrab`, or another capture/normalization mechanism was selected or validated.
- The exact artifact `artifact-index.md` link format and mismatch-ratio implementation are not defined in existing repository evidence.
- The no-file and process-failure behavior of the future smoke artifact step are untested; current CI proves only that one text result upload works.

## Search Coverage and Limitations

- Workspace text searches covered CI, package names, Xvfb, Pillow/PIL, result/report names, capture/baseline/mismatch terms, acknowledgement/polling/process/timeout terms, and shell/Python/negative harness patterns.
- Two consecutive focused searches added no implementation evidence after the repository was found to contain no `.py` harness or `reports/wx-smoke` directory.
- Public sources were limited to Ubuntu/Launchpad package pages, GitHub runner migration/readme, GitHub Actions upload-artifact documentation, and official Pillow documentation/source.
- This research did not inspect complete wx smoke source or baseline details, did not run a build/test or live service, and did not install packages.
- The report was stopped at the 30-minute bound by scope completion; no subagent decomposition was used.

## Planning Handoff

The planning agent should address these decision questions:

1. Whether to pin `ubuntu-24.04`, pin `ubuntu-26.04`, or validate against both and what package/image version policy applies.
2. Whether to add dependencies and smoke setup to the existing job or define a separate build-dependent job.
3. Whether the smoke driver will use X application utilities, Pillow image capture APIs, or another capture method, and how geometry, mode, size, and mismatch ratio are validated.
4. How acknowledgement, process PIDs, early exit, poll exhaustion, stale state, script-versus-process cleanup, and a GUI process remaining open are separated and made nonzero.
5. How `results.txt` and `artifact-index.md` are generated, linked, and retained on success, mismatch, setup failure, and early process failure.
6. Whether the artifact should use one unique directory name plus stable stage names or split the baseline/fresh/mismatch/log categories.

Primary risks:

- Runner migration may change OS, Python/Pillow/X packages, fonts, or rendering geometry.
- `upload-artifact@v4` will hide or reject missing/duplicate artifacts if names or paths are wrong.
- Strict mismatch can fail on any platform/geometry drift unless baselines are approved and generated in the exact environment.
- Visual pass text may accidentally hide process-cleanup or negative-path failures unless each negative check owns an independent nonzero exit.
- Artifact review may remain incomplete if application/Xvfb logs or mismatch PNGs are omitted.

**Next action:** Produce the PR 1 implementation/test plan from this evidence, keeping live CI/package validation and baseline approval explicitly dependent on human-approved CI execution.

## Sources

- `ucblogo-code/.github/workflows/ci.yaml:1-70` — local CI workflow, read 2026-12-04 UTC.
- `ucblogo-code/.github/workflows/cd.yaml:174-189,239-242,289-292,347-350` — local release artifact conventions, read 2026-12-04 UTC.
- `ucblogo-code/tests/UnitTests.lg:24-39,49-72,124-154` — local result format and run/exit behavior.
- `ucblogo-code/tests/UnitTests-Random.lg:52-81`, `ucblogo-code/tests/UnitTests-Files.lg:116-130`, `ucblogo-code/tests/UnitTests-Macros.lg:73-92` — local negative Logo cases.
- `ucblogo-code/tests/Makefile.am:1-4` — local test distribution convention.
- `docs/plans/wasm-upstream-pr-1-wx-smoke.md:9,40-66,100-143` — supplied PR 1 scope and proposed evidence policy.
- <https://launchpad.net/ubuntu/noble/+package/python3-pil> — Ubuntu 24.04 `python3-pil` package page.
- <https://launchpad.net/ubuntu/noble/+package/xvfb> — Ubuntu 24.04 Xvfb package page.
- <https://launchpad.net/ubuntu/noble/+package/x11-utils> — Ubuntu 24.04 X11 utilities package page.
- <https://launchpad.net/ubuntu/noble/+package/x11-apps> — Ubuntu 24.04 X applications package page.
- <https://launchpad.net/ubuntu/noble/+package/xauth> — Ubuntu 24.04 xauth package page.
- <https://launchpad.net/ubuntu/resolute/+package/python3-pil> — Ubuntu 26.04 `python3-pil` package page.
- <https://launchpad.net/ubuntu/resolute/+package/xvfb> — Ubuntu 26.04 Xvfb package page.
- <https://launchpad.net/ubuntu/resolute/+package/x11-utils> — Ubuntu 26.04 X11 utilities package page.
- <https://launchpad.net/ubuntu/resolute/+package/x11-apps> — Ubuntu 26.04 X applications package page.
- <https://launchpad.net/ubuntu/resolute/+package/xauth> — Ubuntu 26.04 xauth package page.
- <https://github.blog/changelog/2026-09-17-ubuntu-26-generally-available-and-latest-migration/> — GitHub changelog for Ubuntu 26.04 and `ubuntu-latest` migration, 2026-09-17.
- <https://raw.githubusercontent.com/actions/runner-images/main/images/ubuntu/Ubuntu2604-Readme.md> — GitHub Ubuntu 26.04 runner software image, image 20261122.9.1.
- <https://raw.githubusercontent.com/actions/upload-artifact/main/README.md> — official `upload-artifact` v4 behavior, fetched 2026-12-04.
- <https://raw.githubusercontent.com/python-pillow/Pillow/main/src/PIL/ImageChops.py> — official Pillow `ImageChops.difference()` implementation, fetched 2026-12-04.
- <https://pillow.readthedocs.io/en/stable/reference/ImageChops.html> — official Pillow `ImageChops` API documentation.
