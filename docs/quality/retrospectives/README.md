# Revision-Bound Retrospectives and N/A Records

Forward retrospectives and explicit non-applicable records live below this
directory. The historical `docs/reports/` and QA records remain untouched.

## Canonical location

For a source file record, use:

```text
docs/quality/retrospectives/<40-character-head-SHA>.json
```

The file name and `target.revision` must name the exact target revision.
Forward implementations may also supply a record directly in pull-request
body text. A supplied PR record must use the exact PR head SHA; it must not
invent or substitute the PR merge SHA.

## Canonical JSON schema

One record is one JSON object using
`ucblogo-copilot-retrospective-n-a/v1`:

```json
{
  "schema": "ucblogo-copilot-retrospective-n-a/v1",
  "kind": "retrospective",
  "target": {
    "repository": "n1ywb-1/ucblogo-copilot",
    "artifact": "docs/quality/retrospectives/<40-character-head-SHA>.json",
    "revision": "<40-character-head-SHA>"
  },
  "task": {
    "id": "CA-0006-CLOUD-RETRO",
    "stage": "Code Review"
  },
  "qa_review_evidence": [
    "Independent QA evidence at the exact artifact/revision."
  ],
  "open_ncrs": [],
  "residual_risks": [
    "Explicit residual risk or N/A."
  ],
  "next_action": "The exact next permitted action.",
  "approval_state": "pending"
}
```

Allowed `kind` values are `retrospective` and `N/A`. The target repository,
artifact, and revision are all required. A retrospective must name exact
QA/review evidence, open NCR IDs, residual risks, next action, and approval
state.

For `N/A`, include a separate reasoned target:

```json
{
  "n_a": {
    "reason": "A source corrective-action change was not requested.",
    "exact_target": "<40-character-head-SHA>"
  }
}
```

The N/A reason and `n_a.exact_target` are required. An exact target SHA cannot
be omitted or replaced by `HEAD`, `latest`, or a branch name.

## PR supplied record

A PR may supply the same JSON object inside the PR body with this marker:

```text
<!-- retrocheck-record
<one canonical JSON object>
-->
```

For pull requests, the cloud check accepts a changed canonical file or a
supplied PR-body record for the exact PR head SHA. Missing, stale, malformed,
or mismatched evidence fails. A pending approval is valid evidence but does
not make corrective-action execution eligible.

## Trigger evidence

The cloud workflow writes
`corrective-action-trigger.json` as an artifact. It contains target event
identity, retrospective/N-A verdict, open NCR summary, and next-action
eligibility. It does not invoke a model, mutate source, create PRs or issues,
merge, deploy, or enable the scheduler.
