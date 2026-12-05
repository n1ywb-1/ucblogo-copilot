# Non-Conformance Register

This is the forward source of truth for host corrective-action NCRs. It is
append-only: add a new uniquely identified entry for every newly detected
defect, then update that same entry as its resolution evidence changes. Link
historical QA, review, retrospective, CI, and workflow records; do not rewrite
them.

Every agent that detects a defect is responsible for filing or routing a
complete NCR. A missing NCR does not make a defect absent.

## Entry Format

Each entry starts with:

```text
### NCR-YYYY-MM-DD-NNN — short factual summary
```

and includes every field validated by `scripts/ncrvalidator.py`. Use `N/A`,
`None`, `Pending`, or `Not required` only where those values accurately
describe the current state. For `BLOCKED_ANDON`, keep `Andon: Yes` and
`Human approval: Pending` until the human explicitly approves closure.

Allowed states:

- `OPEN`
- `CONTAINED`
- `FIXED_PENDING_VERIFY`
- `RESOLVED`
- `BLOCKED_ANDON`
- `HUMAN_APPROVED_CLOSED`
- `DUPLICATE`

An Andon may become `HUMAN_APPROVED_CLOSED` only after correction, validation,
fresh independent review/QA as applicable, and explicit human approval are
recorded.

## NCR Entries

<!-- Add completed NCR entries below. Do not insert or rewrite historical QA evidence here. -->

### NCR-2026-12-05-002 — Cloud retrospective target binding was incomplete

- `NCR ID`: NCR-2026-12-05-002
- `UTC timestamp`: 2026-12-05T05:02:21Z
- `Detector`: Development Reviewer
- `Task/stage`: CA-0006 / Cloud retrospective implementation review
- `Repository/worktree`: n1ywb-1/ucblogo-copilot / /tmp/copilot/ca-cloud-retrospective-v2
- `Branch`: copilot/ca-cloud-retrospective-v2
- `Artifact/revision`: failed head 729635e39041d57d53abe215b9f17a08c8424c73; replacement implementation a8b7bfe042e1f80aaf6b11e240239e9f226d5ed7; identity repairs e198f1bea0648fdbaff5cd752e5da0ea5337f6b4, c9c3296b32b563114c149cdd3e23e177cb8b0bb1, and 12265c5e0ff9075a045b867581f67ab1f5bd805c; final dispatch-wiring code revision 9818193678f06b99eb5c8ebf04abd5c37293369d; metadata/NCR commits 80470d1873c8cb17bc876add4d67938f3284de0b, f2d323c62ecde77a1963eecb138f47d6dcbd56c1, ec3f5a5638375051b49bf182ecbfdd8578d5666e, and this exact commit
- `Evidence`: PR #14 independent review; identity mismatch probes; manual target/ref evidence; supplied-path containment evidence
- `Observed`: Canonical record identity accepted unbound artifact/task values, manual evidence omitted the explicit target identity, supplied paths could escape the repository, PR evidence used a merge ref rather than explicit head-ref identity, and the workflow did not rerun when the exact-head PR-body retrospective record was added.
- `Severity`: Critical
- `Impact`: The cloud trigger could emit a valid verdict for a record not canonically bound to the exact repository, target SHA, or event head.
- `Andon`: No
- `Containment`: PR #14 remains draft and the replacement remains the only active candidate; downstream automation is disabled; no source/model/PR creation ran from the trigger.
- `State`: RESOLVED
- `Correction owner`: Task owner / Development Reviewer gateway
- `Correction`: Bind artifact to repository@SHA, require canonical task IDs and changed-record filenames, contain supplied paths within repository root, emit exact target_sha/head_ref, and add event/path tests.
- `Validation`: prior 42-test and independent review PASS evidence is preserved; independent live pull_request edited run 47512905199 passed at exact head 0a6e27216c796a9ee3f10278709b3082626238fa, and the final independent reviewer recorded PASS at 2026-12-05T06:29:14Z.
- `Duplicate of`: N/A
- `Human approval`: Not required
- `Residual risks`: none unresolved for this cloud-trigger identity incident; the autonomous scheduler remains intentionally disabled.

### NCR-2026-12-05-001 — QA handoff helper lost append and identity guarantees

- `NCR ID`: NCR-2026-12-05-001
- `UTC timestamp`: 2026-12-05T03:36:09Z
- `Detector`: Development Reviewer
- `Task/stage`: CA-0005 / TDD implementation repair
- `Repository/worktree`: n1ywb-1/ucblogo-copilot / /tmp/copilot/ca-qa-handoff
- `Branch`: copilot/ca-qa-handoff
- `Artifact/revision`: failed commit 89e908f05f7d2805c46d818dd194f6808350dfc4; repair commits 639337dc3158e4efa508ad7b69ca1810d62def34, e2e5069a2e94f1d726ce98db59dcd48cbd842b74, 030a605d70ad9cd9be1a852831986c9a4530bcc4, and final code revision ed16d7a2f860134a8e1fe048de348d0ada8e438f
- `Evidence`: PR #13 independent review; P1/P2 findings; exact failing probes for vague targets, empty or dangling documents, and concurrent append loss
- `Observed`: The helper accepted vague single-entry targets, accepted a one-entry dangling Supersedes reference, accepted no-entry documents, lacked serialized append writers, and did not semantically validate the post-append log.
- `Severity`: High
- `Impact`: QA PASS evidence could lack exact identity, and concurrent appends could lose a valid QA entry.
- `Andon`: No
- `Containment`: PR #13 remained draft; downstream work stopped; the branch was not merged and historical QA evidence was untouched.
- `State`: RESOLVED
- `Correction owner`: Task owner / Development Reviewer gateway
- `Correction`: Added strict identity for new entries, zero-entry and dangling Supersedes checks, a stable lock inode around the full read/replace/verify transaction, UTF-8 and symlink guards, and semantic validation before and after append.
- `Validation`: 28 full Python tests, strict mypy for all 6 host Python files, existing 18-entry QA-log validation, NCR validation, formatting, git diff, and current CI checks pass; independent Development Reviewer PASS at 2026-12-05T04:28:21Z for code head ed16d7a2f860134a8e1fe048de348d0ada8e438f and metadata head 63038e6814871cf63853c04877d1554e78d7ee48.
- `Duplicate of`: N/A
- `Human approval`: Not required
- `Residual risks`: The stable lock requires POSIX `flock`; directory fsync failures are fatal but occur after replacement and must be treated as uncertain by callers.

### NCR-2026-12-06-001 — Upstream PR 289 omitted reviewed fork PR 2 screenshots and maintainer prose

- `Detector: GitHub Copilot`
- `UTC timestamp: 2026-12-06T04:46:48Z`
- `Task/worktree/branch: Upstream PR publishing and fork/master recovery`
- `Repository: jrincayc/ucblogo-code`
- `Target: PR 289, base master 9759803a0c0af198a1937c04014b0ee2339ffab5, head pr1-wx-smoke 1654fc13f398343b218095ad0c4cfec69b0c88c0`
- `Evidence: Fork PR n1ywb-1/ucblogo-code#2 body at the same head contains seven PNG constructs and detailed maintainer-facing evidence. Upstream PR 289 initially contained an abbreviated body with zero PNG constructs. Exact body comparison shows only a trailing-newline representation remains after correction.`
- `Observed: The maintainer-facing PR message was wrong after upstream PR creation: it omitted screenshots, verification detail, scope rationale, and evidence links.`
- `Severity: Medium`
- `Andon: No`
- `Human approval: N/A`
- `Containment: No source or history operation was performed for the defect; upstream PR 289 body editing was the only corrective action.`
- `State: RESOLVED`
- `Work toward resolution: Replaced PR 289 body with the reviewed fork PR 2 body, preserved title/base/head, and verified all seven PNG URLs and the final body content.`
- `Resolution evidence: Corrected upstream PR URL https://github.com/jrincayc/ucblogo-code/pull/289; fork PR URL https://github.com/n1ywb-1/ucblogo-code/pull/2; independent QA entry QA-2026-12-06-001.`
- `Residual risks/limits: GitHub JSON may represent the trailing newline differently in client transport. This is not maintainer-facing content loss; rendered screenshot/image and source CI evidence remain separately reviewable.`
