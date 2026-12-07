# Implementation Plan: PR 2 - Makehelp ASAN TDD Fix

> **Status:** Proposed implementation plan. It authorizes no branch, commit, push, PR, build, or source edit. Implementation begins only after PR 1 is dispositioned and upstream approves continuation with Python.

## Objective

Add a setup-valid ASAN regression for an overlong help title and make the smallest source correction that lets `makehelp.c` remain a valid help-index generator.

The implementation is a bug fix only. It shall not include suite setup, CI expansion, ASAN/GC implementation, parser changes, or general cleanup.

## Future test scope rule

Keep future test fixtures narrow around the defect that was actually fixed.
Do not add sorting, suite, output-order, HTML, or unrelated compatibility
coverage merely because the test harness or build can generate it.

Broader fixture and process coverage is justified when the reviewed change
creates a security or lifecycle risk, as with the PR 1 framebuffer/smoke
work's Xauthority, process cleanup, symlink, hostile-path, and report surfaces.
It is not justified for the makehelp fixed-buffer case unless an observed
defect demonstrates that risk.

## Test ownership split

Keep only the setup-valid ASAN red/green fixture in upstream `ucblogo-code`.
The fixture belongs to PR 2 and proves only the demonstrated fixed-buffer
overflow.

Broad makehelp behavior coverage belongs in `ucblogo-copilot`, in
`tests/native/test_makehelp.py`. It is a roadmap and acceptance suite for a
future replacement of `makehelp.c`, not a maintainer-facing suite to merge
with the upstream buffer fix. The host-owned suite may cover normal help
generation, first-level and subsection index entries, generated help files,
special-name handling, and integration behavior that is unrelated to this
overflow. It shall not be copied into or submitted as part of PR 2.

## Review Question

Can an overlong help title be proven to overflow the fixed `makehelp.c` arrays and fixed by changing only the fixed help-index bounds?

## Red Evidence

Master currently uses fixed 100-, 31/30-, and 21/20-byte buffers.

On a setup-valid standalone ASAN run:

- Master `9759803a0c0af198a1937c04014b0ee2339ffab5` reports a global-buffer-overflow at `makehelp.c:40` when a 52-character title reaches `tocname`.
- The earlier out-of-tree build crash is not valid red evidence.
- The fixed in-source build fixture is the required baseline.

## Source Scope

### Files

- `makehelp.c`
- `ucblogo-code/tests/native/test_makehelp_asan.py` or the smallest
  maintainer-approved upstream native test location
- `Makefile.am` or CI wiring only if the test is mechanically required

### Host-owned roadmap coverage

- `ucblogo-copilot/tests/native/test_makehelp.py`
- The host workflow runs and type-checks this suite with the existing host
  native-test tooling
- PR 2 shall not include or depend on this broader suite

### Excludes

- `mem.c`, GC, ASAN implementation, reserve-tank, poisoned-node, or fake-stack work
- Unit-suite setup or `UnitTests.lg`
- PTY, wx smoke, or CI matrix expansion
- Broad makehelp replacement behavior tests
- Sorting or output-order assertions
- Python grader changes beyond use of the already-approved PR 1 tooling
- General warning, formatting, cleanup, or build-modernization hunks

## Fixture

Create a temporary isolated directory containing:

1. A freshly compiled `makehelp` executable
2. `helpfiles/`
3. A minimal `usermanual` fixture whose title is 52 characters

The fixture title shall meet `makehelp.c` parser constraints: uppercase letters,
periods, digits, or grave accents before a separator. The simplest fixture is
repeated uppercase `A` characters.

Example structural shape:

```text
AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA     Help title
Section text
	Body text
-
```

The exact fixture must use the real parser loop rather than a synthetic direct
write. Its only output assertions shall be:

- the exact 52-character title is present in `helpfiles/HELPCONTENTS`;
- the exact 52-character title is present in `helpfiles/ALL_NAMES`;
- no truncation or substituted character changes that title.

No sorting, ordering, HTML/entity conversion, suite loading, or unrelated
help-index result is part of this fixture.

The test shall run with:

```text
CFLAGS="-O1 -g3 -fsanitize=address -fno-omit-frame-pointer"
ASAN_OPTIONS="detect_leaks=0:abort_on_error=1"
```

## TDD Sequence

### 1. Add the red test first

The test script shall:

- Create a fresh temporary fixture
- Compile `makehelp.c` into a standalone ASAN binary
- Run from a directory containing `usermanual` and `helpfiles/`
- Require the overlong title to trigger ASAN on the bugged source
- Reject stale executable, compile failure, missing fixture, timeout, or setup/working-directory failure as invalid red evidence
- Print the exact command, return status, stdout, stderr, and ASAN report path

The red commit or test-only commit shall contain no source fix.

### 2. Run the red test

Expected original-source evidence:

- Nonzero process status
- `AddressSanitizer: global-buffer-overflow`
- Overflow location in `makehelp.c` while writing `tocname`

If the test reports setup failure instead of ASAN overflow, stop and repair the fixture or build directory.

### 3. Apply the narrow source fix

Change the fixed help-index declaration block only:

- Add `#define BUFSIZE (1024)`
- Size `line`, `line2`, and `line3` with `BUFSIZE`
- Size `name` and `name2` with `BUFSIZE`
- Size `tocname` and `tocname2` with `BUFSIZE`

The staged commit shall preserve parser loops, filename construction, and
output text. Sorting and pre-existing index order are outside this fix.

The fix is deliberately not a general fixed-buffer audit: it changes only the declaration block implicated by the setup-valid 52-character title.

### 4. Run the identical green fixture

The green run shall use the same compiler flags, ASAN options, fixture title, working directory, and output checks.

Required green evidence:

- Process exits 0
- No ASAN report
- `helptemp` is created
- `helpfiles/HELPCONTENTS` is created
- `helpfiles/ALL_NAMES` is created
- The overlong title is represented without truncation or HTML entity conversion
- The exact fixture title appears intact in `HELPCONTENTS`
- The exact fixture title appears intact in `ALL_NAMES`

## Native Validation

After the source fix, the upstream PR 2 validation is limited to:

- The narrow standalone ASAN fixture
- `make regenerate-help-index`

The ASAN fixture is the red/green gate. Existing normal builds prove that the wider buffers do not break native help generation.

The host wrapper owns the broader makehelp replacement roadmap suite and
its normal host CI execution. That suite is not a PR 2 gate and shall not be
added to the upstream branch.

## Merge Gate

PR 2 may merge only if:

- Test-only red evidence is setup-valid
- Identical-fixture green evidence passes
- `make regenerate-help-index` succeeds
- `HELPCONTENTS` and `ALL_NAMES` remain usable
- The raw diff contains only `makehelp.c` plus the narrowly necessary regression fixture/build wiring
- No broad suite, sorting assertion, CI, ASAN/GC, or general cleanup hunk is bundled

## Attribution

Co-authored-by: GitHub Copilot <223556219+Copilot@users.noreply.github.com>
