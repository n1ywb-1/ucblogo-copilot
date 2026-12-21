# Session Retrospective: snap-agent NCR #2

**Retrospective date:** 2026-12-21 UTC

**Scope:** ASV variable lowering, repeat-expression lowering, snap-gate
semantic and CLI validation, Test Plan evidence, Andon resolution, documentation,
host submodule publication, and repository cleanup.

## Outcome

The session resolved and closed
[n1ywb-1/snap-agent issue #2](https://github.com/n1ywb-1/snap-agent/issues/2).
The implementation fixes green-flag hat variable scope, expression-valued repeat
counts, snap-gate dash stdin, custom-block scope collisions, and per-script
semantic scope isolation.

Completed:

- Produced and verified a Test Plan with a canonical Task Preflight Card,
  Scope Guard Card, and Evidence Identity Card.
- Reproduced intended-red ASV and snap-gate failures at the exact dirty
  worktree baseline.
- Added focused ASV and snap-gate test coverage.
- Added variable declarations and expression lowering to the ASV-to-XML
  compiler.
- Added dash stdin, block-definition scope validation, and per-script variable
  scope validation to the snap-gate semantic validator.
- Added snap-gate tests to the TypeScript typecheck and aggregate npm test flow.
- Updated repository documentation for dash stdin and variable/compound-repeat
  support.
- Created three implementation/documentation commits in snap-agent.
- Pushed snap-agent master and committed/pushed the host submodule gitlink.

Not completed:

- No browser/host live-Morphic rendering validation was performed.
- No commit or push was authorized before the final implementation stage.
- No pull request was requested.
- No generated Snap XML, Logo, examples, or live UCBLogo demo assets were
  rebuilt or published.

## Repository State

### snap-agent

- Repository: [n1ywb-1/snap-agent](https://github.com/n1ywb-1/snap-agent)
- Branch: `master`
- Final HEAD:
  [`671a781`](https://github.com/n1ywb-1/snap-agent/commit/671a7811370f96104d0e285d23c26f178fe3cb12)
- `master` matches `origin/master`.
- Worktree: clean.
- Commits:
  - [`0e0de24`](https://github.com/n1ywb-1/snap-agent/commit/0e0de24)
    Fix ASV variable and repeat lowering.
  - [`145e28f`](https://github.com/n1ywb-1/snap-agent/commit/145e28f)
    Add snap-gate scope and stdin checks.
  - [`671a781`](https://github.com/n1ywb-1/snap-agent/commit/671a7811370f96104d0e285d23c26f178fe3cb12)
    Document ASV and snap-gate support.

### Host wrapper

- Repository: [n1ywb-1/ucblogo-copilot](https://github.com/n1ywb-1/ucblogo-copilot)
- Branch: `main`
- Final HEAD:
  [`572811f`](https://github.com/n1ywb-1/ucblogo-copilot/commit/572811f1b551e17e2e67b626b59c53a27d511ec0)
- `main` matches `origin/main`.
- Worktree: clean.
- The submodule gitlink points snap-agent at `671a7811370f96104d0e285d23c26f178fe3cb12`.
- Unsaved editor-buffer state remains unknown; Git cleanliness cannot establish
  whether editor buffers contain unsaved changes.

## QA and Review

### Test and build checks

- `npm test`: PASS.
- `npm run test:snap-gate`: PASS.
- `npx tsc --noEmit`: PASS.
- `npm run test:ucblogo`: PASS.
- `git diff --check`: PASS.
- Documentation whitespace check: PASS.

### Named QA and review

Fresh independent Development QA returned PASS for the final guarded snapshot.
Fresh independent Development Reviewer returned PASS with no findings for the
same implementation scope.

The QA entry and reviewer result applied to:

- Revision `dfc5fbc2f3483a7ca6b4ddc20fabe1653409aab2` plus the guarded dirty
  implementation and test artifacts.
- snap-agent issue #2.
- Package, ASV, snap-gate, test, and documentation scope in that snapshot.

The evidence was not recorded in a formal repository QA log in this session.
The issue closure comment and its live closed state provide the forward
human-closure evidence.

## Defects and Decisions

### ASV hat variable scope

- **Observed:** Green-flag hats used an empty variable context, so valid assigned
  variables and loop variables could become undeclared custom calls.
- **Resolution status:** Resolved.
- **Work toward resolution:** Hat lowering now collects assigned and loop
  variables, declares them, and uses a hat-specific expression context.
- **Validation:** ASV focused tests and `npm test` pass.
- **NCR coverage:** Issue #2 was the canonical NCR and is closed after human
  approval.

### Repeat counts

- **Observed:** Repeat lowering required a literal number and rejected variables
  and compound expressions.
- **Resolution status:** Resolved.
- **Work toward resolution:** Repeat lowering now uses normal expression
  lowering.
- **Validation:** Variable and compound-repeat fixtures pass in ASV/XML tests.
- **NCR coverage:** Issue #2, closed after human approval.

### Custom-block input shadowing

- **Observed:** Custom definitions could declare a local name that duplicated
  a definition input.
- **Resolution status:** Resolved.
- **Work toward resolution:** Assigned and loop names that match definition
  inputs are excluded from local declarations while remaining in the expression
  context.
- **Validation:** Collision fixtures and aggregate checks pass.
- **NCR coverage:** Issue #2, closed after human approval.

### Snap-gate bare variables and block-definition scopes

- **Observed:** The semantic gate returned before checking variable references
  without a selector and did not validate block-definition bodies.
- **Resolution status:** Resolved.
- **Work toward resolution:** Bare `var` blocks are checked; definition inputs
  and declarations become local scope; owner scripts receive per-script
  declaration scope.
- **Validation:** Ghost-variable, custom-block, and cross-script fixtures pass.
- **NCR coverage:** Issue #2, closed after human approval.

### Snap-gate dash stdin and positional parsing

- **Observed:** Exact `-` was rejected despite stdin documentation and
  implicit stdin support.
- **Resolution status:** Resolved.
- **Work toward resolution:** The parser now accepts `-`, preserves implicit
  and file modes, and rejects mixed or duplicate positional inputs.
- **Validation:** Focused gate tests, `npm test`, and typecheck pass.
- **NCR coverage:** Issue #2, closed after human approval.

### Revision and process mismatches

- **Observed:** Several stages initially used stale or mismatched target
  identities; the first two commits in the issue evidence were good and both
  needed to remain in master.
- **Resolution status:** Resolved.
- **Work toward resolution:** The work was reconciled against the exact current
  master HEAD; issue evidence was retained as both a historical ancestor and
  active content source.
- **Residual risk:** Historical review records may still refer to
  `762bda2eef7eca929341eed383c2a99de7cdbc70` while final implementation
  evidence binds to `dfc5fbc2f3483a7ca6b4ddc20fabe1653409aab2`.

### Documentation and live demo scope

- **Observed:** Existing docs omitted dash stdin and expression-repeat support.
- **Resolution status:** Resolved.
- **Work toward resolution:** README and test documentation now record the
  gate CLI and test coverage.
- **Not required:** The live UCBLogo ASV demo source/interpreter and generated
  assets do not depend on the Snap XML lowering or snap-gate fixes.

## NCR Coverage

- Canonical [n1ywb-1/snap-agent issue #2](https://github.com/n1ywb-1/snap-agent/issues/2)
  was labeled `ncr`.
- The issue was closed after human approval and the `blocked-andon` label was
  removed.
- Exact resolution evidence is the snap-agent commits
  [`0e0de24`](https://github.com/n1ywb-1/snap-agent/commit/0e0de24),
  [`145e28f`](https://github.com/n1ywb-1/snap-agent/commit/145e28f), and
  [`671a781`](https://github.com/n1ywb-1/snap-agent/commit/671a7811370f96104d0e285d23c26f178fe3cb12),
  plus passing final QA and independent review.

## Andon

The defect escape in semantic gate variable validation required a stop-the-line
event after a passing gate.

The Andon correction work completed the missing test and validator changes,
received final independent QA and reviewer PASS, and received human closure
approval. The issue was closed and `blocked-andon` was removed.

No active Andon remains in this session.

## Push and Next State

- snap-agent master was pushed to origin.
- The host wrapper main was pushed to origin.
- The host commit contains the snap-agent gitlink at
  `671a7811370f96104d0e285d23c26f178fe3cb12`.
- Both worktrees are clean and match their origin branches.
- This retrospective is the remaining host-side documentation artifact.
- No pull request, generated demo rebuild, or live browser deployment is
  authorized or required by the completed work.

<!-- Co-authored by GitHub Copilot (MAI Code 2 Flash; reasoning effort unavailable). Scope: snap-agent NCR #2 session retrospective. -->
