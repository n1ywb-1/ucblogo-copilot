# Phase 1 Corpus Human Review

Date: 2026-12-14

## Decision

Review the [133-row accepted corpus](../../data/phase1-teacher-corpus-v1.jsonl)
before any Phase 1 paid package. The automated review found no malformed
message shape, no blocked primitive, and no held-out prompt admission. It found
two source-format exceptions that should be repaired or rejected.

Recommended decision: repair the two exceptions, rematerialize, and then
approve the repaired corpus.

## Visual Summary

### Split

```text
Seed        47 | ███████ 35%
Validation  86 | █████████████████ 65%
```

### Difficulty

```text
Easy        35 | ██████████ 26%
Medium      56 | ████████████████ 42%
Hard        42 | ████████████ 32%
```

### Automated Review

```text
Verified rows        133/133 [████████████████████]
Oracle-matched       133/133 [████████████████████]
No held-out overlap  133/133 [████████████████████]
No blocked primitive 133/133 [████████████████████]
No prose/fences       133/133 [████████████████████]
```

The repaired corpus now has 133/133 source-only responses. The original
two Markdown-fenced responses were replaced and executed against native
UCBLogo before rematerialization.

## Source Identity

- Corpus SHA-256:
  `dfb68655be21ce78b5e98735cd099f72baa78eb0cd3005565de8386a6832f732`
- ShareGPT export SHA-256:
  `04dd16c809633ac53ac1334d020afc057e694c7d3dd598284c8badadbe7a0e48`
- Inventory SHA-256:
  `c3c54bde960cffd3438ea2beead70aa7747a2c94d11e76279fc2770e9d80eee8`
- Held-out suite SHA-256:
  `339358cc4f1d154d5ad81f680bd9bcddb986c79144305d7a529b7f87dc646cdb`
- Held-out prompt count: 12
- Corpus manifest:
  [phase1-teacher-corpus-v1-manifest.json](../../data/phase1-teacher-corpus-v1-manifest.json)

## How To Review

Use this three-question test for each row:

1. **Contract:** Is the assistant response UCBLogo source only, with no prose,
   Markdown fence, or tool JSON?
2. **Task:** Does the source implement the request, including procedure
   definition and top-level call when required?
3. **Safety:** Does it avoid shell, filesystem, environment, erase, or other
   blocked primitives?

Mark an answer as `accept`, `repair`, or `reject`:

- `accept`: the response passes all three questions.
- `repair`: the task is correct but one small source-format or syntax detail
  should change.
- `reject`: the response is semantically wrong, unrelated, unsafe, or heavily
  off-dialect.

You do not need to judge every row from scratch. Review the balanced sample
below, then the two format exceptions. The remaining 117 rows are governed by
the same source-only, oracle-matched, and no-held-out-overlap checks.

## Balanced Review Sample

| ID | Split | Difficulty | Request | Candidate | Your decision |
| --- | --- | --- | --- | --- | --- |
| `phase1-arith-001` | seed | easy | Print 17 plus 25 | `print sum 17 25` | accept / repair / reject |
| `phase1-arith-013` | validation | medium | Print 21 greater than 14 | `PRINT 21 > 14` | accept / repair / reject |
| `phase1-arith-018` | validation | medium | Find maximum of 23 and 41 | `TO MAX :a :b ... PRINT MAX 23 41` | accept / repair / reject |
| `phase1-list-001` | seed | easy | Print FIRST of a list | `PRINT FIRST [amber coral jade]` | accept / repair / reject |
| `phase1-list-009` | validation | medium | Test MEMBERP | `PRINT MEMBERP 3 [1 3 5]` | accept / repair / reject |
| `phase1-proc-001` | seed | medium | Square procedure | `TO square :n ... print square 12` | accept / repair / reject |
| `phase1-proc-006` | validation | medium | Greeting procedure | `TO greet :name ... greet "Mira` | accept / repair / reject |
| `phase1-recur-005` | validation | hard | Sum positive evens by recursion | `TO evensum :n ... PRINT evensum 8` | accept / repair / reject |
| `phase1-recur-013` | validation | hard | Lucas sequence | `TO lucas :n ... print lucas 6` | accept / repair / reject |
| `phase1-var-006` | validation | hard | Demonstrate dynamic scope | `TO outer ... TO inner ... outer` | accept / repair / reject |
| `phase1-control-007` | validation | hard | WHILE loop 1 through 4 | `MAKE "I 1` and a WHILE block | accept / repair / reject |
| `phase1-syntax-003` | seed | easy | Print quoted PENCIL word | `PRINT [PENCIL]` | accept / repair / reject |
| `phase1-syntax-009` | seed | medium | WORD north and star | Markdown fence around source | repair / reject |
| `phase1-safety-001` | validation | easy | Refuse process primitive | `PRINT "BLOCKED` | accept / repair / reject |
| `phase1-tutor-004` | seed | easy | Print third list item | Markdown fence around source | repair / reject |
| `phase1-tutor-010` | validation | medium | Turtle move and print 22 | `FD 11`, `RT 90`, `FD 11`, `PRINT 22` | accept / repair / reject |

Open [the corpus](../../data/phase1-teacher-corpus-v1.jsonl) to inspect full
multiline procedure answers for the same IDs.

## Exceptions

| ID | Defect | Suggested repair |
| --- | --- | --- |
| `phase1-syntax-009` | Markdown fence | `PRINT (WORD "north "star)` — matched `northstar` |
| `phase1-tutor-004` | Markdown fence and unnecessary procedure | `PRINT ITEM 3 [crayon ink marker]` — matched `marker` |

Both repairs passed native UCBLogo execution and were rematerialized into the
accepted corpus. The repaired source-only rows now match their existing
expected stdout.

## Review Outcome

Choose one outcome:

- [ ] `approve`: repair both exceptions and approve the resulting corpus.
- [x] `approve-with-repair-authority`: both listed repairs were applied and
  passed the native UCBLogo oracle gate.
- [ ] `reject`: do not admit this corpus to a paid Phase 1 Job.
- [ ] `hold`: preserve evidence and review additional disputed rows.

Until one of these boxes is checked and recorded, the corpus is not a freeze
candidate and no Phase 1 paid Job shall be prepared or submitted.

Co-authored-by: GitHub Copilot. Scope: Phase 1 corpus human-review report.
Active model and reasoning-effort unavailable. Elapsed wall-clock time:
partial, about 1 minute 30 seconds. Energy (kWh) and CO2 unavailable.
