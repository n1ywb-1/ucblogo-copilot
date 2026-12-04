# Implementation Plan: PR 2 - Makehelp ASAN TDD Fix

> **Status:** Proposed implementation plan. It authorizes no branch, commit, push, PR, build, or source edit. Implementation begins only after PR 1 is dispositioned and upstream approves continuation with Python.

## Objective

Add a setup-valid ASAN regression for an overlong help title and make the smallest source correction that lets `makehelp.c` remain a valid help-index generator.

The implementation is a bug fix only. It shall not include suite setup, CI expansion, ASAN/GC implementation, parser changes, or general cleanup.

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
- `tests/native/test_makehelp_asan.py` or the smallest maintainer-approved native test location
- `Makefile.am` or CI wiring only if the test is mechanically required

### Excludes

- `mem.c`, GC, ASAN implementation, reserve-tank, poisoned-node, or fake-stack work
- Unit-suite setup or `UnitTests.lg`
- PTY, wx smoke, or CI matrix expansion
- Python grader changes beyond use of the already-approved PR 1 tooling
- General warning, formatting, cleanup, or build-modernization hunks

## Fixture

Create a temporary isolated directory containing:

1. A freshly compiled `makehelp` executable
2. `helpfiles/`
3. A minimal `usermanual` fixture whose title is 52 characters

The fixture title shall meet `makehelp.c` parser constraints: uppercase letters, periods, digits, or grave accents before a separator. The simplest fixture is repeated uppercase `A` characters.

Example structural shape:

```text
AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA     Help title
Section text
	Body text
-
```

The exact fixture must use the real parser loop rather than a synthetic direct write. It must also verify that generated `helpfiles/HELPCONTENTS` and `helpfiles/ALL_NAMES` do not contain HTML/entity corruption or partial names.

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

The staged commit shall preserve parser loops, filename construction, sorting, and output text.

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
- The generated index can be sorted and consumed normally

## Native Validation

After the source fix, run:

- The narrow standalone ASAN fixture
- Fresh terminal objects build
- Fresh terminal no-objects build
- Fresh wx objects build
- `make regenerate-help-index`
- Relevant Logo unit suite and existing native smoke gates

The ASAN fixture is the red/green gate. Existing normal builds prove that the wider buffers do not break native help generation.

## Merge Gate

PR 2 may merge only if:

- Test-only red evidence is setup-valid
- Identical-fixture green evidence passes
- `make regenerate-help-index` succeeds
- Relevant native terminal/wx builds pass
- `HELPCONTENTS` and `ALL_NAMES` remain usable
- The raw diff contains only `makehelp.c` plus the narrowly necessary regression fixture/build wiring
- No test/CI/ASAN/GC/general cleanup hunk is bundled

## Attribution

Co-authored-by: GitHub Copilot <223556219+Copilot@users.noreply.github.com>
