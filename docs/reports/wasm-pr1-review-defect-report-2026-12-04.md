# QA Defect Record: PR 2 wx Smoke Review

**Status:** BLOCKED pending implementation and fresh QA
**Recorded:** 2026-12-04 (UTC)
**Pull request:** `n1ywb-1/ucblogo-code#2`
**Branch:** `pr1-wx-smoke`
**PR head:** `e8329c40d0c8e289525ea37805a4c1b9f90b6d97`
**Upstream base:** `9759803a0c0af198a1937c04014b0ee2339ffab5`
**Source checkout:** `/home/jeff/ucblogo-copilot/ucblogo-code`

## QA Verdict

The draft fork PR remains review-blocked. Nine current inline review threads are
unresolved, the general review requests remain open, and an independent focused
security review identified one medium-severity X11 authentication issue.

No source file was changed while producing this record. No review thread was
resolved, no new PR was created, and no push was performed.

## Security Summary

| # | Severity | File | Lines | Vulnerability | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | MEDIUM | `tests/native/wx_smoke.py` | 177-203 | Xvfb starts without a private Xauthority cookie; another process on a shared host can potentially inspect or inject X11 input | 9/10 |

`-nolisten tcp` blocks network access, but not access through the local Unix X
socket. Exposure is low on isolated GitHub-hosted runners and meaningful on a
shared workstation or insufficiently isolated self-hosted runner. UCBLogo's
privilege context determines the impact of injected Logo input.

No reportable command injection, unsafe argument-array subprocess call, Logo
source injection from external input, artifact traversal, or CI-expression
injection was found in the reviewed diff. The untrusted-input assessment must
be preserved during refactoring.

## Defect Inventory

| ID | Concern | Type / Severity | Exact current anchor | Required resolution and acceptance |
| --- | --- | --- | --- | --- |
| D-PR-01 | CI shell refactor | Required / MEDIUM | `.github/workflows/ci.yaml:79-87` | Move baseline setup, directory setup, console capture, and smoke invocation into the Python driver. CI should invoke one concise Python command while preserving `pipefail`-equivalent exit behavior and artifact upload. |
| D-PR-02 | Ackfile contract | Required / MEDIUM | `tests/native/wx_smoke.py:31-51,344-363,366-380,454-538` | Document marker and acknowledgement ownership, `pending`/`ready` values, atomic replacement, polling timeout, report mirror, and cleanup. Tests cover ready, pending, timeout, and early exit. |
| D-PR-03 | Literal `<&>` test | Advisory / LOW | `tests/native/wx_smoke.py:56,83` | Keep the test. It protects literal/shell-like output and is not HTML-string implementation behavior. No code change is required unless the text itself moves into a refactored stage function. |
| D-PR-04 | Logo path construction | Required / MEDIUM | `tests/native/wx_smoke.py:81-90,375-380` | Construct paths in Python, preferably with `pathlib.Path`, and avoid inserting temporary directory separators into Logo scene strings. Cover spaces and metacharacters in temporary paths. |
| D-PR-05 | XWD conversion implementation | Verification / LOW | `tests/native/wx_smoke.py:97-136` | Prefer Pillow `ImageGrab.grab(xdisplay=...)` if live CI Pillow supports it; otherwise document and test the XWD parser. Cover unsupported/truncated headers and 24/32-bpp layouts. No baseline pixel change may be hidden. |
| D-PR-06 | Exception specificity | Required / LOW | `tests/native/wx_smoke.py:133-135,207` | Replace generic `RuntimeError` uses with specific exception classes for screen capture and Xvfb startup; callers and tests distinguish capture, timeout, startup, and process failures. |
| D-PR-07 | Filesystem path concatenation | Required / LOW | `tests/native/wx_smoke.py:179-180,355-357,376` | Use `pathlib.Path` or `os.path.join` for filesystem components and clear suffix helpers. Remove manual directory/name string concatenation and retain explicit testable stage names. |
| D-PR-08 | Polling interval | Advisory / LOW | `tests/native/wx_smoke.py:204,244` | Define a centralized polling constant, prefer `1.0` seconds unless measured evidence requires less, use `time.monotonic()`, and preserve bounded timeouts. |
| D-PR-09 | Injection and untrusted-input threat model | Verification / LOW | `tests/native/wx_smoke.py:53-93,125-128,177-198,366-393,684-738`; `ci.yaml:79-87` | Preserve argument-array execution and no `shell=True`. Add tests for spaces, metacharacters, and hostile path values. Document that future externally sourced scene data must be validated rather than interpolated into shell or Logo text. |
| D-PR-10 | Result format contract | Verification / LOW | `tests/native/wx_smoke.py:560-650,797-808` | Document stable `results.txt` and `artifact-index.md` fields and exit behavior, or explicitly retain them as human-readable formats. Add exact-format tests for status, paths, mismatch, and failure. |
| D-PR-11 | Declarative tests vs function/decorator suites | Advisory / LOW | `tests/native/wx_smoke.py:53-93` | Future Python suites should consider function/decorator registration case by case. It is not enforced, not a blocker, and not required to reorganize PR 1. |
| D-PR-12 | Xvfb authentication | Security / MEDIUM | `tests/native/wx_smoke.py:177-198,699-702` | Generate a private temporary Xauthority file and cookie, start Xvfb with `-auth`, propagate `XAUTHORITY` to capture and Logo processes, use `0600` permissions, clean it up, and prove unauthenticated local access is denied. |

## Current Threads

Inline thread IDs retained for the fresh agent:

- `PRRT_kwDOOBW0gM6_uHQo` - CI shell refactor
- `PRRT_kwDOOBW0gM6_uhr4` - acknowledgement contract
- `PRRT_kwDOOBW0gM6_ujb9` - `<&>` accepted
- `PRRT_kwDOOBW0gM6_umuo` - Logo path construction
- `PRRT_kwDOOBW0gM6_un-X` - XWD conversion
- `PRRT_kwDOOBW0gM6_upiZ` - specific exception types
- `PRRT_kwDOOBW0gM6_uuNx` - path concatenation
- `PRRT_kwDOOBW0gM6_uvAd` - path concatenation
- `PRRT_kwDOOBW0gM6_uwcK` - polling interval

General review identity: `PRR_kwDOOBW0gM8AAAABcPUqhQ`, `6190082693`.

## Evidence

- Nine current unresolved inline threads; all reported as not outdated.
- Local branch and PR head both resolve to
  `e8329c40d0c8e289525ea37805a4c1b9f90b6d97`.
- The reviewed branch is four commits ahead of upstream master.
- No `shell=True` subprocess use or reportable injection path was found.
- Local Pillow version lacked an XWD plugin, but live CI Pillow 12.1.1 should be
  capability-tested for XCB-backed `ImageGrab`.
- No source or PR thread was changed while recording this report.

## Next Gate

Do not resolve any thread until the corresponding repair is implemented on a
new pushed commit, focused checks pass, independent code review passes, the
aggregate QA package passes, and live fork CI reruns green.

<!-- Co-authored by GitHub Copilot. Scope: PR #2 QA defect record. -->
