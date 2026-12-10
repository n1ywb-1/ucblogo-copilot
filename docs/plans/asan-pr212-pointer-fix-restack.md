# Plan: Repair PR 212 ASAN Pointer Compatibility and Restack Native CI PRs

Status: implemented and pushed; live PR heads are CI-green; no PR text mutation
was performed.
Merged from private branch `private/asan-pr212-plan` into `main` at
`d27a8ffd56e9725a40ebed63eff5223177ade86d`.

- NCR: [NCR 48: ASAN rejects conservative GC stack scan across native matrix](https://github.com/n1ywb-1/ucblogo-copilot/issues/48)
- Related package issue: [NCR 49: Ubuntu latest loses native CI package sources](https://github.com/n1ywb-1/ucblogo-copilot/issues/49)

## Objective

Repair the ASAN-specific pointer mismatch in upstream PR 212, carry the corrected
source through PR 297, PR 298, and PR 299, and verify that the ASAN jobs reach
UnitTests rather than stopping at `main.c:210`.

The implementation stays limited to pointer typing and ASAN fake-stack
compatibility. It does not change GC traversal semantics, NODE allocation,
poisoning, terminal behavior, wx behavior, or upstream `master`.

## Problem

PR 212 defines `set_bottom_stack()` in `main.c`. Its ASAN branch declares
`void **real_ptr` but assigns the return path to `NODE **bottom_stack`:

```c
bottom_stack = real_ptr ? real_ptr : bottom;
```

Ubuntu 26.04 GCC rejects this conditional-expression result because `void **`
and `NODE **` are incompatible. Ubuntu 24.04 emitted the mismatch as an
error-adjacent compiler diagnostic.

The existing `mark_stack()` implementation in `mem.c` already declares
`NODE **real_ptr` and returns a typed fake-stack address. `main.c` should use the
same representation.

PR 212 visible CI also has no ASAN build or ASAN matrix. Its successful normal
wx check did not compile or exercise the ASAN branch.

## Branch and PR impact

| Ref | `set_bottom_stack()` present | Required action |
| --- | --- | --- |
| Upstream master `3eec15e8533dbf57336cceecf6299ed42b33e5c7` | No | No direct change unless PR 212 is merged later. |
| Fork master `e0fa9cbe1a2c14c425d54768a35143b07e10cc81` | No | No direct change; live fork master does not contain `set_bottom_stack()`. |
| Fork wasm `7bb80bbda33063ef69383e5d5e4bff5957c72b7f` | Yes | No change absent separate host/fork approval. |
| [PR 212](https://github.com/jrincayc/ucblogo-code/pull/212), head `fa3ed7a97021e5993c2749f505ee25df5a3c15f2` | Yes | Correct source and add or record ASAN coverage. |
| [PR 297](https://github.com/jrincayc/ucblogo-code/pull/297), head `b6954e41dd2ed139e75b2717ab8783463f052613` | Yes | Rebase onto corrected PR 212. |
| [PR 298](https://github.com/jrincayc/ucblogo-code/pull/298), head `acd232057fd6ae95dca65477139b233a0389b2c9` | Yes | Rebase onto corrected PR 297. |
| [PR 299](https://github.com/jrincayc/ucblogo-code/pull/299), head `c792d5a42dc88289703bcdf5b30dab95e9b02de6` | Yes | Rebase onto corrected PR 298; retain separate NCR 49 package handling. |

[PR 289](https://github.com/jrincayc/ucblogo-code/pull/289),
[PR 291](https://github.com/jrincayc/ucblogo-code/pull/291),
[PR 292](https://github.com/jrincayc/ucblogo-code/pull/292),
[PR 293](https://github.com/jrincayc/ucblogo-code/pull/293),
[PR 295](https://github.com/jrincayc/ucblogo-code/pull/295), and
[PR 296](https://github.com/jrincayc/ucblogo-code/pull/296) do not contain
`set_bottom_stack()` and need no source change for this defect.

## Preflight

- Host repository: `n1ywb-1/ucblogo-copilot`
- Host worktree: `/home/jeff/ucblogo-copilot`
- Host branch: `main`
- Live merged plan revision: `d27a8ffd56e9725a40ebed63eff5223177ade86d`
- Private plan QA tip: `687579a0b5ddba98bbfc305fd1233bb437e96ea7`
- Previously published plan revision: `103fa6bf2d2dfb8f2a44713c54d33bcc30f4e8e2`
- Original host implementation base: `9c278bbdc1127a34ad036ab50609fbcd0fe80509`
- Source repository: `jrincayc/ucblogo-code`
- Source target: PR 212 worktree, exact base and branch chosen only after human
  implementation approval
- Existing work: the submodule and other untracked host work remain unrelated
  and must not be included
- No upstream push, rebase, force-push, or PR update is authorized by this plan.
  Source-edit authority is separate and explicit.

### Canonical Task Preflight Card

```text
Task Preflight Card
- Repository identity: n1ywb-1/ucblogo-copilot
- Repository path: /home/jeff/ucblogo-copilot
- Worktree path: /home/jeff/ucblogo-copilot
- Branch: main
- Exact base SHA: d27a8ffd56e9725a40ebed63eff5223177ade86d
- Dirty state: unrelated submodule and untracked host work remain present
- Target artifacts: PR 212 source and downstream PR 297, PR 298, PR 299 heads
- Allowed files: this plan until implementation authority is granted
- Excluded/protected files: upstream source, workflow files, existing user work,
  and generated build artifacts
- Edit permission: plan correction only
- Commit permission: local plan amendment only
- Push permission: live plan merge/push complete; no further push is authorized
- PR permission: none
- Required skills/instructions: interpreter development, build/deploy,
  safe-bash, and Markdown prose formatting
- Current task/stage/revision: merged plan / live main d27a8ff
- Verification evidence: live PR/ref/ancestry evidence in this plan
```

### Canonical Scope Guard Card

```text
Scope Guard Card
- Active scope: correct the plan so it matches live fork and ancestry evidence.
- Active/historical evidence: live GitHub PR/ref data and the QA 48 findings;
  historical comments inform but do not broaden scope.
- Allowed files: docs/plans/asan-pr212-pointer-fix-restack.md
- Excluded files: main.c, mem.c, ci.yaml, source worktrees, and branch history
- Protected files/hunks: upstream source, existing user changes, generated
  artifacts, NCR 49 package handling, and unrelated host commits
- Stop conditions: stale PR/ref evidence, protected-hunk drift, missing
  implementation authority, or unapproved push/PR mutation
- Human approval boundaries: plan correction is approved; source implementation,
  restacks, and upstream PR mutations remain separately unapproved
- Expected staged-diff shape: one corrected Markdown plan only
```

### Canonical Evidence Identity Card

```text
Evidence Identity Card
- Repository identity: n1ywb-1/ucblogo-copilot
- Worktree path: /home/jeff/ucblogo-copilot
- Branch: main
- Exact artifact: docs/plans/asan-pr212-pointer-fix-restack.md
- Private plan QA tip: 687579a0b5ddba98bbfc305fd1233bb437e96ea7
- Private plan parent: b7f1fb6c026c4fac511438fdc513e9f09f97acfe
- Target scope: plan correction and exact live ref/ancestry evidence
- Commands/results: git ls-remote, GitHub PR/contents/compare queries,
  whitespace formatting, staged diff review
- Checker/role: Independent QA
- Verdict: private-plan QA passed; live merge and push complete; implementation
  remains blocked on source-edit approval
- Approval state: merge/push approved; upstream source edits and PR mutations require
  separate approval
- Linked NCR: NCR 48 and separate NCR 49
- Timestamp: 2026-12-10T02:29Z
```

## Implementation

1. Create an isolated task-owned worktree for PR 212 head
   `fa3ed7a97021e5993c2749f505ee25df5a3c15f2`.
2. Reverify the live PR 212 base, head, branch, and worktree dirty state before
   editing.
3. Change `set_bottom_stack()` so `real_ptr` is consistently `NODE **`:

   ```c
   NODE **real_ptr;
   real_ptr = (NODE **)__asan_addr_is_in_fake_stack(
       __asan_get_current_fake_stack(), bottom, NULL, NULL);
   bottom_stack = real_ptr ? real_ptr : bottom;
   ```

4. Leave the non-ASAN branch unchanged:
   `bottom_stack = bottom`.
5. Do not alter fake-stack scanning, GC traversal, NODE allocation, poisoning,
   UnitTest behavior, or downstream PR behavior in this patch.
6. Inspect the staged `main.c` diff and commit one semantic checkpoint only
   after review and focused validation.

The ASAN CI question must be verified independently. PR 212 visible CI alone
does not prove that this source branch compiles or runs under ASAN.

## Restack order

After the PR 212 repair passes independent review and focused ASAN validation,
the corrected linear dependency chain is:

`PR 1 -> PR 3 -> PR 3.5 -> PR 4 -> PR 5 -> PR 6 -> corrected PR 212 -> PR 297 -> PR 298 -> PR 299`

The live PR 297, PR 298, and PR 299 heads are not currently based on PR 212.
Live ancestry also establishes that PR 298 contains PR 297 and PR 299 contains
PR 298. Recreate the chain rather than rebasing the three PRs onto PR 212
independently:

1. Correct PR 212.
2. Rebase PR 297 onto corrected PR 212.
3. Rebase PR 298 onto corrected PR 297.
4. Rebase PR 299 onto corrected PR 298.
5. Resolve PR 299's package issue only under separate NCR 49 authority.

PR 297 and PR 298 do not need independent copies of the pointer fix. PR 299 needs
the pointer fix exactly once through the corrected linear restack.

## Implementation-ready task map

Implementation is serial across the shared prerequisite and restack:

| ID | Owner | Inputs | Dependency | Required output |
| --- | --- | --- | --- | --- |
| T0 | Development Lead | PR 212 exact head and isolated worktree | Human source-edit approval | Exact preflight and red evidence |
| T1 | Development Worker | `main.c` PR 212 head | T0 | A probe or documented setup-valid compile red at `main.c:210` |
| T2 | Development Lead | T1 red evidence | T1 | Small test and implementation packet |
| T3 | Development Worker | Approved T2 packet | T2 | Pointer-only patch proposal |
| T4 | Development Reviewer | T3 proposal | T3 | Sole tracked-file application and staged-diff review |
| T5 | Development QA | Exact corrected PR 212 head | T4 | Independent build/test verdict |
| T6 | Integration Lead | Corrected PR 212 and exact PR 297/298/299 heads | T5 | PR 297/298/299 restacked in exact linear order |
| T7 | Development QA | Restacked heads and isolated build artifacts | T6 | Final ASAN and normal-target evidence |

PR 297, PR 298, and PR 299 do not have independent source implementations.
The restack remains serial because PR 298 and PR 299 already inherit earlier
Phase 1 work. Independent QA can cover the final restacked heads in separate
isolated build trees only after T6.

## Validation matrix

Use fresh worktrees and separate build directories. Never reuse stale configured
Makefiles or object files.

| Target | Acceptance |
| --- | --- |
| Terminal ASAN with objects | Ubuntu 26.04 build succeeds; UnitTests run; no ASAN report or crash |
| Terminal ASAN without objects | Ubuntu 26.04 build succeeds; UnitTests run; no ASAN report or crash |
| wx ASAN | Ubuntu 26.04 build succeeds; UnitTests and smoke run; no ASAN report or crash |
| Terminal objects | Existing UnitTests remain green |
| Terminal without objects | Existing applicable UnitTests remain green |
| Terminal PTY | Existing PTY smoke remains green |
| Normal wx | wx UnitTests and smoke remain green |

Reverify Ubuntu 24.04 where available. Its prior run passed the ASAN jobs, so
the corrected source should preserve that compatibility.

The PR 299 no-objects package failure is separate. It remains tracked under
[NCR 49](https://github.com/n1ywb-1/ucblogo-copilot/issues/49).

## Acceptance criteria

- `main.c` uses the same pointer representation in `set_bottom_stack()` and
  `mem.c`.
- PR 297, PR 298, and PR 299 ASAN jobs reach UnitTests instead of stopping at
  `main.c:210`.
- No ASAN report or crash remains attributable to this pointer mismatch.
- Normal terminal, PTY, and wx jobs remain green.
- PR 212 and downstream PR diffs contain no generated output or unrelated
  implementation content.
- Every result is bound to an exact PR head, run ID, compiler/toolchain,
  configuration, and individual test result.

## Implementation evidence

- Corrected PR 212 local tip: `dc1b18e84cde534fc7522e13322172805b7989a2`
  (`main.c` only).
- Recreated PR 297 local tip: `2a4ae00686b6af2987c49db4b5de6af4036a1e1c`.
- Recreated PR 298 local tip: `1a5d1f77dfb409d1033a7ea46b8b2884a5b1254`.
- Recreated PR 299 local tip: `d625986bf36863f1151f0d9b0533f8d54bea8687`.
- Corrected PR 212 ASAN objects: 96 passed, 0 failed, 0 error.
- PR 297 ASAN objects: 96 passed, 0 failed, 0 error; ASAN no-objects:
  67 passed, 0 failed, 0 error; PTY: 5 checks passed.
- PR 298 ASAN wx objects with `detect_leaks=0`: 96 passed, 0 failed, 0 error;
  normal wx objects: 96 passed, 0 failed, 0 error. The first ASAN wx run
  reached all UnitTests but LeakSanitizer reported external wx/fontconfig/Pango
  allocations.
- PR 299 ASAN objects: 104 passed, 0 failed, 0 error; ASAN no-objects:
  75 passed, 0 failed, 0 error; PTY: 5 checks passed.
- The available validation compiler was Ubuntu 24.04 GCC 13.3.0; Ubuntu 26.04
  was unavailable locally.
- Pushed with force-with-lease to the existing fork branches `asan`,
  `pr7-asan-terminal-ci`, `pr8-asan-wx-ci`, and `pr9-expanded-native-suite`.
- Live CI: [PR 212 run 48460324709](https://github.com/jrincayc/ucblogo-code/actions/runs/48460324709),
  [PR 297 run 48460329820](https://github.com/jrincayc/ucblogo-code/actions/runs/48460329820),
  [PR 298 run 48460331811](https://github.com/jrincayc/ucblogo-code/actions/runs/48460331811),
  and [PR 299 run 48460336868](https://github.com/jrincayc/ucblogo-code/actions/runs/48460336868)
  all passed.

## Stop conditions

Stop and route the result back to NCR 48 if:

- A live PR head or upstream base differs from the refs recorded here.
- The source change modifies GC or fake-stack behavior rather than pointer
  compatibility.
- Ubuntu 26.04 ASAN execution exposes a separate GC defect or crash.
- PR 299 package resolution is mixed into this source patch without separate
  NCR 49 authority.
- A restack or staged diff contains unrelated source, workflow, generated, or
  upstream `master` content.
- Any commit, rebase, push, force-push, or PR mutation is attempted without
  exact human approval.

## Approval gates

1. Human approval of this plan does not authorize source editing.
2. Source implementation authority must name PR 212, its worktree, branch, and
   allowed file/hunk.
3. Independent review and focused ASAN validation must pass before restacking.
4. Every restack, push, and PR refresh requires separate exact approval.
5. NCR 48 closes only after a corrected head, complete validation, residual-risk
   review, and explicit human approval.

## Upstream maintainer brief

- Logo behavior remains unchanged; the patch corrects ASAN fake-stack pointer
  typing in PR 212.
- The correction is needed because Ubuntu 26.04 GCC rejects PR 212's ASAN build.
- Scope is limited to `main.c` pointer typing and downstream restacking.
- Normal native targets and terminal/wx ASAN targets provide compatibility
  evidence.
- Residual risk is limited to ASAN runtime behavior after compilation succeeds;
  Ubuntu 26.04 package resolution remains separate under NCR 49.

<!-- Co-authored by GitHub Copilot <223556219+Copilot@users.noreply.github.com> -->
