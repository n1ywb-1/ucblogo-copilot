# Engineering Change Request Workflow

## Purpose

Engineering Change Requests (ECRs) let the human maintainer submit an issue
that may be implemented in `n1ywb-1/ucblogo-copilot`,
`n1ywb-1/ucblogo-code`, or both repositories.

The issue is the source of truth for the requested change. It remains open
until the human approves the target PR(s) or other deliverable.

## Canonical Issue

- Label: `ecr`
- Title: `[ECR] ECR-YYYY-MM-DD-NNN: <summary>`
- Body marker: `<!-- ucblogo-ecr-v1 -->`
- A single issue may target both repositories.

Required fields:

- target repository/repositories;
- deliverable;
- problem/opportunity;
- observable outcome;
- measurable acceptance criteria;
- optional draft plan;
- unresolved high-risk questions;
- extra checks;
- reduced checks and rationale;
- risk and effort;
- existing evidence;
- ECR state;
- human implementation approval.

## State

The issue may use:

- `Draft`
- `Ready for QA and Code Review`
- `Ready for orchestration`
- `Blocked`
- `Implementing`
- `Deliverable ready for human review`
- `Accepted`
- `Closed without implementation`

The automation SHALL require `ecr-ready`, QA PASS, Code Review PASS, and explicit
human approval before implementation. It SHALL preserve and validate any
deviation from the standard gate/check profile.

## Pre-Orchestration Gates

### Development QA

QA SHALL verify:

- the issue is canonical;
- target repository/repositories are explicit;
- acceptance criteria are measurable;
- the draft plan is optional and incomplete plans are handed to Research/Plan;
- extra/reduced checks are justified and explicitly approved;
- unresolved risk/effort/authority questions are identified;
- human-ready evidence exists.

### Development Code Review

Code Review SHALL verify:

- technical feasibility;
- target-repository ownership;
- architecture/compatibility/security risk;
- testability;
- scope and likely work products;
- whether an omitted draft plan can be resolved safely.

Major unresolved risk, effort, authority, or repository ambiguity returns
`BLOCKED` and asks the human for a decision.

## Execution

Once ready, the cloud implementation agent SHALL:

1. create isolated exact-SHA worktrees;
2. run capability preflight;
3. run Research and Plan;
4. create an implementation-ready Test Plan;
5. implement through test-first TDD;
6. run the standard and explicitly approved extra/reduced checks;
7. obtain fresh independent Code Review and aggregate QA;
8. open draft PR(s) for the target repository/repositories;
9. keep the ECR issue open until human acceptance;
10. never merge or deploy.

The issue stays open across implementation and review. Human approval closes the
deliverable process; silence is not approval.
