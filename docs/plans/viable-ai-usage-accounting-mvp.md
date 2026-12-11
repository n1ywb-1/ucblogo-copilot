# Plan: Recover Automatic AI Usage Accounting

**Status:** Human-approved corrective recovery Plan; implementation through the
serial packets below is authorized, but no implementation is included in this
plan commit.
**Date:** 2026-12-11
**Task:** `AI-ACC-RECOVERY-2026-12-11`
**Implementation target:** `n1ywb-1/ucblogo-copilot` default branch `main`
**Plan base:** `bd378485c7786f04c3d43583f04ada8a3895e373`
**Source-evidence branch:** `n1ywb-1/ucblogo-code` `wasm` at
`94df3916484a2cd1f08a2437c2df32e04fe05b22`
**NCR:** [NCR #59](https://github.com/n1ywb-1/ucblogo-copilot/issues/59)
**Supersedes scope:** The completion scope and source conclusion in
`docs/plans/ai-usage-accounting-mvp.md` and the 2026-12-01 scope below.
Historical artifacts remain unchanged.
**Evidence:** A previously working GitHub billing source was removed during the
third accounting redesign. A fresh authenticated probe on 2026-12-11 returned
58 current-month usage items, proving the source remains live.

## Objective

Recover a usable accounting MVP without a fourth clean-room redesign. Restore
the proven GitHub usage source first, record actual provider-measured usage, and
answer recent-cost questions after normal work.

The minimum user loop is:

1. The system refreshes the authenticated GitHub billing source or imports an
   explicit user-provided fallback snapshot.
2. The source response is validated and appended to a private locked ledger.
3. Copilot provider money, SKU quantity, source time, and provenance are
   available for reporting.
4. The Ask agent reports actual provider-measured dollars when present. Model
   allocation and pool-cost estimates remain secondary and unavailable when
   the source lacks that granularity.
5. The answer distinguishes measured provider usage, explicit user-provided
   usage, stale data, and unavailable data. Missing data is never a successful
   zero.

This is intentionally smaller than the SAP-style implementation, but larger than the CRUD-only MVP:

- No commit-message JSON.
- No provider-wide migration or broad historical backfill. A bounded recovery
  import from November 2026 through the current month is allowed because those
  source windows were available and the prior ledger was never populated.
- No UI or dashboard.
- No database or concurrent-writer merge service.
- No inference of missing prices, credits, budgets, or billing results.
- One active GitHub usage source plus a narrow manual snapshot fallback.

## Why the Previous Scope Was Not Viable

The implementation at `scripts/ai-usage-accounting.js` was internally complete but not an accounting product:

- Its ledger began empty unless a user manually ran `add`.
- It did not capture GitHub usage or Copilot model credit usage.
- It did not have a live recent-cost loop.
- Its test plan treated temporary ledgers as the completion surface and forbade real-ledger reads or mutations.
- Its storage path had no cross-process ledger lock.
- The 2026-12-01 plan rejected the source as historical/404 without preserving
  the working recovery path, even though the route remained usable.
- The implementation and test soak accepted an empty ledger as a valid
  completion surface, so no test proved that normal work produced accounting
  data.

A passing CRUD suite therefore did not prove that the system could answer "how much did this cost?".

## Historical Evidence

- [`44dfbd2`](https://github.com/n1ywb-1/ucblogo-code/commit/44dfbd2ae40ccc1ade604259c5c9d82f0b98f648)
  introduced append-only usage snapshots at session start/end, pre-commit,
  Andon, and significant-event checkpoints.
- The original ledger recorded a personal GitHub usage source shape:
  `GET /users/n1ywb-1/settings/billing/usage?year=YYYY&month=MM`.
- [`7210665`](https://github.com/n1ywb-1/ucblogo-code/commit/7210665c5751c674647da4cc41f36f5fc9e4cdf7)
  added read-only usage reporting and snapshot progression.
- [`b789a2f`](https://github.com/n1ywb-1/ucblogo-code/commit/b789a2fa09010376c992b58c33a511bb600720d0)
  added a collector, temporary candidate state, `flock`-style ledger
  protection, strict normalization, privacy filtering, and reporting
  components.
- The commit-native SAP format in `b789a2f` was rejected because machine-readable accounting JSON in commit messages was intrusive and unacceptable.
- [`6611107`](https://github.com/n1ywb-1/ucblogo-code/commit/66111076bf1cdf0e806cfc3df1c499df0e7999b8)
  retired the machine-readable commit format. It did not invalidate the
  billing source.
- [`15fc46f`](https://github.com/n1ywb-1/ucblogo-code/commit/15fc46f5f294e6708ea0883cd2027c24d3dcd945)
  broadly deleted the reusable source, collector, reporter, tests, schema, and
  source policy together with the rejected representation.

The recovery preserves the useful parts of this history: source collection,
strict validation, locked appends, provenance, and reporting. It excludes
commit metadata and SAP-style commit blobs. Reusing a known working source is a
recovery action, not a fourth source redesign.

## Provider Money and Secondary Pricing Rules

The live endpoint is authoritative for item-level provider money and quantity.
The first recovery must preserve those source facts even when the response does
not contain enough model attribution to apply a per-model plan rule.

Full retail is Pay-as-you-go at **$0.01 per credit**, billed monthly in arrears with no upfront commitment.

The included monthly allowance is **20,000 credits on the first of each month**.

Effective through the confirmed sale period:

| Usage state | Model category | Effective dollar value per credit |
|---|---|---:|
| Included pool | Standard/other model | $0.005 |
| Included pool | MAI Code 2 / MAI Code 2 Flash | $0.0025 |
| After included pool | Standard/other model | $0.010 |
| After included pool | MAI Code 2 / MAI Code 2 Flash | $0.005 |

The MAI sale is confirmed as effective through **May 2027**. That sale date must be recorded as a pricing-rule effective interval, not an inferred permanent discount.

When provider `grossAmount`, `discountAmount`, or `netAmount` is present, that
measured money is the primary reporting fact. The ledger shall preserve it with
the source response's exact decimal representation, source timestamp,
provenance, and reconciliation identity. A calculated pricing value is
secondary and shall not replace provider money.

For exact reporting, use integer credits and exact decimal arithmetic, or an equivalent decimal implementation. Do not calculate cost with binary floating-point arithmetic or round partial credit costs early.

The confirmed pricing rules shall be used only when the source provides enough
ordered model usage to establish the monthly 20,000-credit boundary. Otherwise
the report shall give provider-measured dollars and mark model allocation,
included credits, and pool cost as unavailable. This limitation shall not
block source collection or provider-money reporting.

## Source Contract

### Live source

The live source is proven:

`GET /users/n1ywb-1/settings/billing/usage?year=YYYY&month=MM`

On 2026-12-11 an authenticated read-only request for December 2026 returned 58
usage items. The current response contains:

- `date`;
- `product`;
- `sku`;
- `repositoryName`;
- `quantity`;
- `unitType`;
- `pricePerUnit`;
- `grossAmount`;
- `discountAmount`;
- `netAmount`.

December 2026 included the `actions`, `copilot`, and `sandbox` products. The
Copilot SKU present was `Copilot AI Credits`; no per-model field was present.
The collector shall preserve the complete validated source response for
reconciliation and support a Copilot-only rollup for AI accounting. It shall
not infer model identity from an aggregate SKU.

An implementation shall not attempt to broaden OAuth permissions automatically. It shall report the missing scope or route explicitly.

A live source record must include:

- source identifier and exact endpoint/window;
- account identifier;
- UTC `as_of` time;
- reporting month/time window;
- complete item rows or a reversible normalized equivalent;
- optional model and model-credit usage when actually present;
- exact provider gross, discount, and net values;
- source response digest;
- availability status;
- source-specific unavailable reasons.

### Manual fallback

The user may paste an explicit usage/budget snapshot from the billing page.

A manual snapshot shall contain only:

- UTC capture time;
- reporting month/window;
- model and credit totals;
- included-credits used and remaining when available;
- additional-budget spent/limit/remaining when available;
- gross/net dollars when available;
- source label `manual-user-supplied`.

The importer shall reject missing or ambiguous values, duplicate snapshot identities, malformed numbers, unknown models, negative quantities, and mixed currency representations. It shall never infer a budget, remaining balance, or cost as zero.

### Unavailable state

Unavailable is distinct from zero. A missing source or stale data shall produce one of:

- `source unavailable`;
- `source stale`;
- `authentication scope missing`;
- `route changed`;
- `data incomplete`.

The Ask answer shall say that the amount is unavailable rather than inventing $0.00.

## Ledger Contract

Reuse the existing private JSON-Lines ledger and CLI/test conventions, but
extend the record model. The existing `ai-usage-ledger-v1` shape contains only
caller-supplied cents and credits, so it cannot preserve provider source facts.
The recovery shall add a versioned source-snapshot record type rather than force
provider rows into the old shape. Readers may continue to report legacy
records, but legacy records shall be labeled as manual/unverified and shall
never be represented as provider-measured usage.

The ledger shall be `/.ai-usage.jsonl`, protected by a lock file or equivalent
OS lock, and ignored by Git through an exact `/.ai-usage.jsonl` rule. The lock
file and any rejected candidate file shall remain private and be excluded from
Git.

Ledger records shall distinguish:

- provider usage snapshots;
- manual budget snapshots;
- checkpoint or sync metadata;
- optional correction or deletion records.

Every record shall include:

- schema version;
- stable ID;
- UTC timestamp;
- checkpoint type;
- source type and provenance;
- account/login where appropriate;
- reporting window;
- availability/stale status;
- exact source snapshot time.

Each provider usage snapshot shall additionally include:

- normalized provider item rows;
- Copilot product/SKU totals;
- provider gross, discount, and net values;
- source response digest;
- optional model and credit usage when actually present;
- included-pool state when authoritative, otherwise an unavailable reason;
- additional-budget state when authoritative, otherwise an unavailable reason.

Provider monetary values are source facts. Calculated model/pool dollars and
CO₂ are derived reporting values and shall be labeled as such.

All snapshot appends and rewrites shall use:

- cross-process locking;
- atomic sibling temporary-file replacement;
- strict read-before-write validation;
- duplicate snapshot/deduplication keys;
- byte verification after write;
- private file permissions where supported;
- stale-lock cleanup;
- no interleaved writers;
- no sibling temporary files after success or failure.

No commit message, Git note, or Git history record shall contain accounting JSON.

## User-Facing Reporting

The Ask agent shall remain read-only.

The reporting commands shall answer:

- all recorded usage;
- an explicit recent UTC range;
- the latest snapshot;
- actual provider-measured gross, discount, and net dollars;
- Copilot SKU quantity and unit;
- included-credit usage and remaining credits when authoritative;
- additional budget usage and remaining balance when authoritative;
- source time and stale/unavailable status.

The default is an explicit rolling UTC range, preferably 30 days. The answer shall expose the exact `since`/`until` values.

An absent ledger, zero snapshots, a failed source read, stale data, and a valid
source snapshot whose provider net is actually zero are different states. The
JSON and human outputs shall expose that distinction. In particular, absent
or unavailable data shall not produce a success-shaped `$0.00` total.

Attribution shall remain temporal account-level attribution. A cost increase between snapshots shall not be attributed to a commit, branch, task, or agent unless the source itself proves that relationship.

## Automatic Collection and Budget Updates

Add a `sync` or `refresh` command that:

1. obtains the current month's usage, an explicit requested month, or an
   imported manual fallback;
2. validates the source snapshot;
3. deduplicates unchanged snapshots by account, reporting window, and source
   response digest;
4. acquires the ledger lock;
5. verifies existing ledger state;
6. appends or updates the snapshot atomically;
7. reports source, stale status, and exact window.

The first recovery run shall explicitly import November 2026 and December 2026
before normal ongoing refresh. This is a bounded recovery of the two missing
current-cycle windows, not the historical migration excluded below. Missing
history outside those windows remains outside MVP scope.

Collection checkpoints shall cover:

- task/session start;
- task/session end;
- significant work or large-agent event;
- Andon;
- local commit only when the checkpoint mechanism can do so without rewriting
  the message or blocking unrelated work.

A checkpoint shall never rewrite commit messages or block unrelated work solely because accounting is unavailable.

Included-credit renewal and additional-overage updates may come only from an
authoritative live snapshot or an explicit user-provided value. They shall be
timestamped and effective-date scoped. If the source does not provide them,
the report shall say `unavailable`.

## Serial TDD Packets

The implementation owner shall run serial, explicitly approved packets.

### Packet A — Source adapter

Ownership:

- the proven GitHub billing source adapter;
- live-source probe;
- manual snapshot parser;
- privacy-safe recorded response fixtures;
- exact decimal preservation and source digest.

Red/green checks:

- measured and manual snapshots normalize into the source record contract;
- the December 2026 fixture retains product, SKU, quantity, unit, and exact
  provider money without float rounding;
- stale/404/authentication failures remain unavailable;
- malformed or ambiguous snapshots fail safely;
- no payment or credential field is accepted or stored.

### Packet B — Ledger and locking

Ownership:

- strict ledger model;
- OS lock;
- atomic append/rewrite;
- stale lock cleanup;
- deduplication;
- `/.ai-usage.jsonl` ignore and lock/candidate hygiene;

Red/green checks:

- two concurrent workers cannot interleave records;
- equivalent account/window/source-digest snapshots produce one ledger entry;
- failures leave no temp siblings and preserve valid ledger bytes;
- missing ledger behavior remains explicit and is reported as unavailable,
  not as valid zero usage.

### Packet C — Provider-money reporting

Ownership:

- provider gross, discount, and net totals;
- Copilot product/SKU filtering and rollups;
- bounded UTC month and range reporting;
- source stale/unavailable handling;
- UTC period/delta reporting.

Red/green checks:

- a recorded provider row reproduces its exact source monetary strings;
- Copilot-only rollups exclude unrelated Actions and Sandbox net totals unless
  explicitly requested;
- cumulative-to-cumulative deltas are labeled temporal account changes, not
  causal task attribution;
- missing, stale, and failed source data produce `unavailable`, not `$0.00`;
- optional model/pool calculations run only when enough model detail exists;
  otherwise they report unavailable.

Packet C shall preserve the confirmed pricing rules for a later optional
model-cost packet, but they are not an acceptance blocker for provider
collection and reporting.

### Packet D — Refresh and checkpoint integration

Ownership:

- `sync`/`refresh` command;
- bounded November and December 2026 recovery import;
- checkpoint trigger hooks or instructions;
- no-commit-message mutation;
- stale and unavailable behavior.

Red/green checks:

- a live current-month sync creates a provider snapshot or an explicit
  unavailable checkpoint;
- the bounded recovery import creates one snapshot per account/window/source
  digest;
- a repeated identical refresh does not duplicate usage;
- start and end checkpoints for one representative work session are recorded;
- commit checkpoints never alter commit text;
- unavailable source does not block unrelated work.

If automatic checkpoints require changing
`.github/copilot-instructions.md`, the implementation owner shall stop and
present the exact proposed diff for explicit approval before editing that
protected file.

### Packet E — Ask reporting and live acceptance

Ownership:

- read-only Ask skill behavior;
- human/JSON summaries;
- real-work acceptance harness;
- source provenance and stale status.

Red/green checks:

- Ask reports provider-measured dollars or a specific unavailable diagnostic;
- recent and exact UTC ranges agree;
- a representative normal work cycle has start/end snapshots and an
  immediate truthful report;
- no real/private ledger is mutated outside explicitly authorized acceptance work.

## Acceptance Criteria

The MVP is complete only if:

1. A live authenticated current-month sync succeeds and validates at least one
   provider usage item. A source failure blocks completion and produces an
   explicit unavailable record, but the failure record alone is not acceptance.
2. November 2026 and December 2026 recovery windows are imported without
   duplicate snapshots. Missing or failed recovery windows block completion
   and require an explicit defect follow-up; they are not silently skipped.
3. A second identical sync proves source-digest deduplication.
4. Missing, stale, unauthenticated, and empty-ledger states are reported as
   unavailable, never as `$0.00`.
5. One representative work cycle has start/end snapshots and produces a
   truthful Ask report immediately; the project does not depend on another
   unbounded soak.
6. The report reproduces provider gross, discount, net, Copilot SKU quantity,
   exact source window, source timestamp, and provenance.
7. Optional model allocation and included-pool calculations run only with
   sufficient source detail; otherwise they report unavailable.
8. Concurrent refreshes and supported checkpoint writes produce no interleaved,
   duplicate, or corrupted ledger data.
9. Existing accounting CLI tests remain green where behavior is preserved.
10. New source, lock, recovery, refresh, reporting, and end-to-end tests pass.
11. `/.ai-usage.jsonl`, lock files, and candidate files remain private and
    ignored.
12. No commit message, Git note, SAP-style JSON, or broad historical migration
    is introduced.
13. The user can resume normal work and ask for recent spending without manual
    data entry while the live source remains available.

## Scope Exclusions

- Full historical migration from the old append-only ledger or commit-native
  accounting system. Only the bounded November–December 2026 recovery import
  is allowed.
- Commit-message accounting JSON or Git trailers.
- Broad provider/product/billing ingestion outside the approved Copilot usage source.
- Inferred model credit rates, discounts, or missing billing totals.
- UI dashboard or browser application.
- Database or networked storage.
- Concurrent-writer merge UI.
- Causal attribution of usage to commits, branches, or agents.
- Push or publication.

## Open Questions Before Implementation

1. Does GitHub expose exact included-pool state, or must it be maintained from
   an explicit user-supplied value?
2. How should provider item timestamps and cumulative monthly billing values be
   represented across a billing-month transition?
3. Which portable repository-managed mechanism can invoke non-blocking session
   start/end checkpoints without requiring a user to remember a command?
4. Does a later provider response expose enough model granularity to support
   the optional pricing rules?
5. Is MAI Code 2 Flash governed by the same sale rate and effective date as MAI
   Code 2 when a model-specific source is available?

Implementation shall not invent answers to these questions. They may block
model/pool-derived reporting, but they shall not block authoritative provider
collection and dollar reporting from the proven source.

## Rollback and Residual Risks

- Do not delete runtime usage ledgers or historical accounting evidence without explicit authorization.
- Restore only task-owned implementation files and package/documentation edits if a packet proves unsuitable.
- Preserve commit history and do not rewrite the SAP-era implementation.
- Real billing APIs and browser pages can change; source stale/authentication diagnostics are acceptable MVP outcomes, but silent estimates are not.
- The immediate real-work acceptance cannot prove future route stability; it
  proves the current source, write path, deduplication, checkpoint loop, and
  report behavior.

## Planning and Approval Gates

The human approved this recovery Plan for commit and implementation by
directing that it be committed. The following gates still apply:

- independent Plan QA before Test Planning;
- the source contract above as the resolved implementation basis;
- explicit pause of model/pool questions that cannot be answered by the
  current response;
- exact revised artifact SHA-256;
- separate Test Plan and Test Plan QA;
- serial TDD packets with independent review and final QA;
- no acceptance claim based on temporary-ledger CRUD tests alone.

<!-- Co-authored by GitHub Copilot. Scope: AI usage accounting recovery plan. Model: MAI Code 2; reasoning-effort setting unavailable. Measured partial task interval: 4 minutes 52 seconds, 2026-12-11T18:34:18Z through 2026-12-11T18:39:10Z. Energy (kWh) and CO2: unavailable. -->
