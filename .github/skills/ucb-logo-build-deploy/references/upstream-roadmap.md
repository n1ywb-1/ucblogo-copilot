# Upstream Integration Roadmap

The integration target is **`jrincayc/ucblogo-code`, base branch `master`**. The frozen `wasm` snapshot is source inventory for incremental backports; it is not a continuing development branch.

## Priority sequence

1. **Land PR 1: wx smoke and CI-owned baselines.** Use Python/Pillow and Xvfb for three-scene/five-stage visual-diff coverage and reviewable screenshot artifacts. Defer HTML-string/literal-markup coverage until it is restored under Phase 4.
2. **Land PR 1.5: Python bytecode and mypy-cache `.gitignore` hygiene.** Change only `.gitignore`, using `__pycache__/`, `*.py[cod]`, and `.mypy_cache/` while excluding unrelated tool-cache, framework, distribution/build, IDE, secret, and host-policy patterns.
3. **Record PR 2: makehelp TDD fix complete.** Upstream PR 290 merged the narrow fixed-buffer correction with retained red/green evidence.
4. **Land PR 3: Python native grader pilot.** Replace native JavaScript/Node result grading with a Python 3 standard-library grader.
5. **Land Phase 1 PRs 4–9.** Continue with terminal objects/no-objects, PTY, ASAN terminal/wx, and the expanded native suite.
6. **Record ASAN integration disposition.** PR #283 was incorporated into earlier upstream ASAN work that has approval and is expected to merge. PR #268 was rejected upstream.
7. **Phase 2: close with PR 290.** The final frozen-snapshot hunk audit found no additional setup-valid legacy bug fix. Reopen only for a newly demonstrated native defect with explicit scope approval.
8. **Phase 3: backport the remaining general legacy improvements.** Keep backward-compatible collection, numeric ABI, and silent-build work separate from defect repair. The Phase 1 PR 3.5 termios-header correction is complete in master: upstream PR 293 was closed after its fix was cherry-picked/effectively merged, and PR 301 supplies the merge-commit record.
9. **Phase 4: backport shared C and build compatibility.** Start GC work from corrected PR 212, carry only the remaining hunk difference, and land platform guards, evaluator, parser/I/O, printing/terminal, graphics, and the minimum pinned-4.0.5 Emscripten foundation.
10. **Phase 5: backport the Web runtime.** Add the browser/Node skeleton, lifecycle, bridge, graphics, persistence, and runtime paths.
11. **Phase 6: backport the browser experience.** Add terminal/editor/help/settings, mobile input, accessibility, demos, controls, and Web primitives.
12. **Phase 7: package, deploy, and operate.** Revalidate the as-built 4.0.5 pin before any separately approved upgrade; separate tooling, CI/CD, PWA, service worker, staging/deployment, release verification, and packaging.
13. **Phase 8: document, organize, and clean up.** Update docs/examples/platform support, move-only paths, obsolete plans, and cleanup separately from behavior.

## Phase 0 and frozen snapshot rules

- Phase 0 is audit-only: no branch, PR, commit, rebase, merge, push, or implementation.
- Master is the healthy integration baseline.
- The snapshot SHA is immutable. Do not invent ongoing `wasm` commits or reconciliation intervals.
- Account for every snapshot capability in a static convergence ledger: already on master, Phase 1 test/infra, Phase 2 legacy bug fix, Phase 3 general legacy improvement, later shared/Web/packaging/deployment work, deferred, or excluded.

## Host-wrapper topology

- `/home/jeff/ucblogo-copilot` is the host wrapper, maintained on `n1ywb-1/ucblogo-copilot`. Its default branch is `main`, and it owns planning documents and workspace tooling.
- `/home/jeff/ucblogo-copilot:master` is a pristine upstream-master mirror, not the integration branch.
- `/home/jeff/ucblogo-code` is the upstream worktree. The `upstream` remote identifies `jrincayc/ucblogo-code`; `master` there is the integration baseline and `wasm` is the frozen snapshot.
- Audit reports may be written in the host wrapper, but upstream source, branches, test builds, and PR work remain in the upstream worktree.
- Approved frozen-snapshot changes shall be pulled or backported into the cumulative integration branch, not directly into `wasm`; isolate, review, and land them as small upstream PRs.

## Phase 1 rules

- Include tests and the minimum build/toolchain/CI/CD support needed to compile, execute, and grade them.
- Exclude C behavior fixes and general legacy improvements.
- If a test reveals a newly reproduced native defect, reopen Phase 2 explicitly and create a separate implementation PR.
- Reuse existing suites/jobs where possible and show individual, missing, skipped, timed-out, and failed results explicitly.
- Obtain approval for exact PTY and wx smoke paths and CI-owned baselines.
- Native wx and Unix terminal build tooling shall use Python 3 and approved system packages as proposed scripting.
- PR 1 is the forgiveness-first Python/Pillow acceptance pilot: wx smoke, Pillow visual diffs, CI-owned baselines, and reviewable screenshot artifacts.
- PR 1.5 is a separate `.gitignore`-only repository-hygiene PR with no native-tooling policy effect.
- PR 1 shall cover only Text, Graphics, and File I/O: its five captures are `text-before-clear.png`, `text-after-clear.png`, `graphics-shapes.png`, `graphics-background.png`, and `fileio-roundtrip.png`.
- The historical HTML-string/literal-markup stage is deferred. Restore `htmlstring-markup.png` and the `htmlstring` scene after Phase 4 PR 4.5 establishes the shared NODE/HTML data contract and PR 4.10 establishes target-neutral ordinary/HTML-string printing; require a separate fresh-CI baseline approval.
- Future Python-authored test suites should consider defining test cases as functions and using explicit registration/decorators to compose suites instead of embedding test bodies as nested declarative data lists. This is an advisory convention, not an enforced requirement; apply it case by case when it improves clarity and reuse. PR 1 retains its existing table because converting it now is optional style work, not a required behavior or safety fix.
- Stop native implementation after PR 1. Do not implement or submit PR 2 or later until upstream approves continuation with Python/Pillow. PR 1.5 is allowed as a `.gitignore`-only hygiene PR.
- Wasm-only tooling may use JavaScript/Node; the Python policy does not apply to Wasm-only tooling.

## Numbered PR stacks

- **Phase 1:** use the numbered ordered stack in `docs/plans/wasm-upstream-phase-1.md`, including PR 1.5.
- **Phases 2–8:** use the ordered numbered stacks in `docs/plans/wasm-upstream-integration.md`.
- Every PR shall represent one reviewable capability, start from the immediately preceding merged or named predecessor state, build a working program, pass green CI for every declared target, retain individual test evidence, and preserve the frozen snapshot as static inventory.

## Phase 2 and 3 rules

- Phase 2 bug fixes require setup-valid red evidence and green native evidence, plus the smallest regression test.
- Phase 2 is complete for the frozen snapshot: makehelp is merged, and no additional Phase 2 PR remains.
- Web-origin parser/input work belongs in PR 4.8 unless a current-master native caller independently establishes a crash.
- Phase 3 improvements must be backward-compatible and explicitly distinguish general improvement from defect repair.
- Phase 1 PR 3.5 is complete in master. PR 293 was closed after upstream cherry-picked/effectively merged the fix, and PR 301 supplies the merge-commit record; do not count, reimplement, or reopen it without a distinct fresh invariant and evidence.
- Do not combine a bug fix with unrelated general cleanup or modernization.
- Rerun relevant wx, Unix terminal, objects/no-objects, and ASAN/memory gates for C changes.
- Phase 4 GC work starts from corrected PR 212 and excludes pointer typing, poison-node, and fake-stack hunks already carried by that predecessor.
- The snapshot `.gitignore` delta is mixed inventory. Add only ignores owned by the PR's introduced build/output; keep host-only editor, AI-accounting, report, and policy exclusions out of upstream PRs.
- The frozen snapshot pins Emscripten 4.0.5. Phase 4/5 establish that baseline; Phase 7 may upgrade it only with separate evidence and approval.

## Review and quality policy

- A PR should represent one review question and an understandable reason to merge.
- Semantic sets are subjective. Required test/build/CI support may be coupled to the primary test objective; unrelated implementation work remains later scope.
- Explain every meaningful hunk: problem, necessity, bug-fix versus general-improvement category, affected invariant, and validation evidence.
- C diffs are surgical and preserve existing line endings/whitespace. JavaScript remains clear, tested, and free of avoidable churn.
- Every PR supplies exact base SHA, source snapshot, targets, commands, individual results, gaps, and upstream-baseline exceptions.
- Final scope QA compares the stated PR scope and semantic ledger with the complete raw diff and commit history.

## PR stack landing workflow

- New upstream PRs shall start in draft.
- Review the complete stack before promoting a PR.
- Perform the final maintainer review and approval on the PR at the bottom of the stack.
- Mark only that approved bottom PR ready and ask for upstream review.
- Upstream reviews and merges the bottom PR.
- Restack/rebase the remaining PRs onto the updated upstream master, review the restacked stack, and repeat.
- Do not mark higher PRs ready or infer merge approval merely because their CI passes.
- [PR 289](https://github.com/jrincayc/ucblogo-code/pull/289) is currently recorded as ready for upstream review and is the active bottom-of-stack PR. This roadmap update records the process; it does not change or merge any live PR.

## Maintainer handoff

Ask for staged agreement:

1. record PR #283 as incorporated into approved upstream ASAN work and PR #268 as rejected upstream;
2. acceptance of the numbered Phase 1 test/toolchain/CI/CD package;
3. record PR 2 makehelp and Phase 2 as complete, subject to any separately evidenced future defect reopening;
4. review of the numbered Phase 3 general-improvement stack;
5. explicit approval for later shared, Web, PWA/deployment, release, or cleanup work.

This roadmap authorizes no branch, PR, push, release, or implementation. Follow `docs/plans/wasm-upstream-integration.md` as the source of truth.

<!-- Co-authored by GitHub Copilot. Scope: frozen-WASM Phase 3-8 as-built roadmap reconciliation. Model and reasoning-effort setting unavailable. Elapsed: 9 minutes, measured from 2026-12-10T03:13Z through 2026-12-10T03:22Z. Energy (kWh) and CO2: unavailable. -->
