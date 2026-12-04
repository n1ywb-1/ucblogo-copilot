# Implementation Plan: PR 3 - Python Native Result Grader

> **Status:** Proposed implementation plan. It authorizes no branch, commit, push, PR, build, or CI change. Implementation begins only after PR 1 and PR 2 dispositions and explicit upstream approval to continue with Python.

## Objective

Replace weak native JavaScript/Node or AWK-only result grading with a Python 3 standard-library grader that grades individual Logo unit results.

## Review Question

Can native wx/Unix CI retain individual-result grading with Python 3 and no third-party package?

## Scope

### Files

- `scripts/grade-logo-test-results.py`
- `tests/native/test_grade_logo_test_results.py`
- `.github/workflows/ci.yaml`
- Directly necessary native CI documentation

### Excludes

- Node/npm dependencies
- pip-installed Python packages
- wx smoke implementation changes
- Makehelp implementation changes
- Terminal objects/no-objects implementation changes unless directly necessary for result invocation
- ASAN implementation
- Logo suite expansion
- PWA, Web, deployment, or generated artifacts

## Dependencies

1. PR 1 wx smoke/Pillow is dispositioned.
2. PR 2 makehelp TDD is dispositioned.
3. Upstream explicitly approves continuation with Python native tooling.
4. Existing wx UnitTests and terminal result formats are setup-valid.

## Result Format

The grader shall recognize exactly:

```text
Tests.Name... Ok
Tests.Name... Failed
Tests.Name... Error
```

It shall reject:

- Missing file
- Empty file
- No result lines
- Invalid UTF-8
- Unknown status
- Malformed result line
- Multiple statuses on one line
- Timeout/setup output with no usable result count

## TDD Sequence

### 1. Add grader tests first

Use only Python 3 and `unittest`.

Test cases:

- Parses `Ok`, `Failed`, and `Error`
- Rejects unknown and malformed statuses
- Ignores non-result header/completion text
- Grades all-Ok, mixed, and failed/error reports
- Rejects missing, empty, no-result, and invalid-UTF-8 files
- Normalizes CRLF and surrounding whitespace
- Aggregates pass/failure across multiple files
- Returns usage and aggregate exit statuses
- Emits GitHub Actions file/line annotations
- Handles multiline expected-error text without misclassification

Run before implementation:

```sh
python3 -m unittest tests/native/test_grade_logo_test_results.py
```

The run shall fail until the grader API exists or is incomplete.

### 2. Implement the grader

Create a standard-library-only Python script with:

- One or more result-file arguments
- `--github-actions`
- `--help`
- Individual result counts
- Aggregate pass/fail counts
- Exit 0 only for all-Ok, nonempty, valid reports
- Exit 1 for failed, errored, malformed, missing, empty, or no-result reports
- Exit 2 for CLI misuse
- GitHub Actions file/line annotations

### 3. Replace native grading

Update only native wx and directly coupled terminal CI grading steps to call:

```sh
python3 scripts/grade-logo-test-results.py --github-actions "$RESULT_FILE"
```

Do not add Node/npm setup, JavaScript execution, pip, or third-party Python packages.

## Validation Matrix

Run in a fresh isolated state:

1. Python grader unit tests
2. Existing wx objects build and UnitTests
3. Existing terminal objects build and UnitTests if already approved
4. Missing report negative test
5. Empty report negative test
6. Mixed Failed/Error negative test
7. Unknown/malformed status negative test
8. Timeout/setup no-result negative test

## Artifact and Report Policy

The CI job shall retain:

- Raw Logo result report
- Grader summary
- GitHub Actions annotations
- Individual passed/failed/error counts
- Known missing/empty/timed-out/setup-failed status

Aggregate pass text is not sufficient evidence.

## Merge Gate

PR 3 may merge only if:

- The standard-library grader test suite passes
- Every native result is individually graded
- Missing, empty, unknown, malformed, failed, errored, and timed-out reports fail CI
- Existing wx UnitTests remain green
- Any terminal job changes remain setup-valid
- No Node/npm dependency is added
- No pip dependency or third-party Python package is introduced
- The staged diff contains only Python grader, native CI grading, tests, and directly necessary documentation

## Attribution

Co-authored-by: GitHub Copilot <223556219+Copilot@users.noreply.github.com>
