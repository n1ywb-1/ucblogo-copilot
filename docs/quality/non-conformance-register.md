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
