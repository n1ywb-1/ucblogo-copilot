# Phase 1 Hard UCBLogo Questions For Brian Harvey

Date: 2026-12-14

Prepared for review by Brian Harvey. Jeff Laughlin's answers are provisional
and are not represented as approved guidance.

## Purpose

Review the hard UCBLogo curriculum used for the Phase 1 small-model training
experiment. The 35B local teacher answered 72 hard prompts:

```text
72 attempted
42 oracle-matched       ██████████████████████████████ 58%
29 mismatched            ███████████████████ 40%
 1 malformed/not run    █ 1%
```

This report asks which questions are good UCBLogo curriculum, which answers
are genuinely idiomatic, and which apparent model failures are actually prompt,
oracle, naming, or runtime-fixture defects.

The accepted corpus currently contains the 42 hard answers that exactly
matched their executable stdout oracle, plus easier and medium questions. No
hard question is automatically approved by appearing in that corpus.

## How To Review One Batch

Review batches of five, at any pace. For each question, please mark one
disposition:

1. **Accept prompt and expected canonical behavior.**
2. **Accept the prompt, but revise the requested answer or expected output.**
3. **Revise the prompt because it is ambiguous, dialect-specific, or collides
   with an existing UCBLogo name.**
4. **Reject the question for this curriculum.**
5. **Move it to held-out evaluation instead of training.**

For a rejected teacher answer, please also identify the teaching rule the
model missed. Suggested categories:

- reporter output was not consumed;
- command/reporting procedure distinction;
- literal word needed quotation;
- precedence or parenthesization;
- arity or parenthesized call;
- list versus word;
- recursion base case or argument progression;
- dynamic scope;
- existing procedure-name collision;
- higher-order template;
- portability or runtime fixture.

The source inventory is
[phase1-corpus-inventory-v1.jsonl](../../config/phase1-corpus-inventory-v1.jsonl).
Accepted hard rows appear in
[phase1-teacher-corpus-v1.jsonl](../../data/phase1-teacher-corpus-v1.jsonl).
The original teacher run was recorded as
`teacher-20261214T211406Z` in the local evidence pipeline.

## Jeff's Provisional Interactive Review

These are deliberately marked provisional.

### Batch A: `phase1-higher-003`

Prompt: use `MAP [? * 3] [2 4 6]` and show `[6 12 18]`.

Jeff's proposed answer:

```logo
SHOW MAP [? * 3] [2 4 6]
```

Jeff's proposed rule:

> When a Logo operation outputs a value, that value must be consumed by
> another operation.

Native UCBLogo result: matched `[6 12 18]`.

Terminology note from Copilot: the procedure here is a reporter. A procedure
which uses `OUTPUT` reports a value; a command procedure does not report a
value.

### Batch B: `phase1-higher-010`

Prompt: use `MAP "COUNT [[a b] [c d e] []]` and show `[2 3 0]`.

Jeff's proposed answer:

```logo
SHOW MAP "COUNT [[a b] [c d e] []]
```

Jeff's diagnosis:

> `MAP` reports a value that must be consumed by `SHOW`. `RESULT` is not a
> built-in value in this program.

Native UCBLogo result: matched `[2 3 0]`.

Terminology note: `RESULT` would require explicit assignment first, such as
`MAKE "result ...`; later reference would be `:result`.

### Batch C: `phase1-proc-019`

Prompt: define `isfive :n`, report `TRUE` for 5 and `FALSE` otherwise, then
print `isfive 5`.

Jeff identified that literal Boolean words must be quoted rather than
evaluated as procedure names. His first proposed source used `EQ?`, but native
UCBLogo did not know `EQ?` in this runtime. Replacing `EQ?` with `=` produced:

```logo
TO isfive :n
  IF :n = 5 [OUTPUT "TRUE]
  OUTPUT "FALSE
END

PRINT isfive 5
```

Native UCBLogo result: matched `TRUE`.

Jeff's provisional rule:

> Quote literal symbols representing Boolean values; bare words are evaluated
> as procedures.

Brian's review is especially requested on whether this teaching pattern should
use quoted words, native predicate values, or an entirely different example.

## Batch 1: Procedures And Reporters

| # | ID | Expected | Teacher result | Prompt summary |
| --- | --- | --- | --- | --- |
| 1 | `phase1-proc-007` | `go`, `go`, `go` | matched | `repeatword` prints a word a requested number of times. |
| 2 | `phase1-proc-008` | `d b c a` | matched | `swapends` moves the last and first list items. |
| 3 | `phase1-proc-009` | `0` | matched | `clamp` reports zero for a negative input. |
| 4 | `phase1-proc-010` | `zero` | matched | `sign` prints negative, positive, or zero. |
| 5 | `phase1-proc-011` | `1` through `5` | matched | `rangeprint` prints consecutive integers. |

## Batch 2: Recursive Reporters

| # | ID | Expected | Teacher result | Prompt summary |
| --- | --- | --- | --- | --- |
| 1 | `phase1-proc-012` | `10` | mismatch/error | Recursive `total` of `[2 3 5]`. |
| 2 | `phase1-proc-013` | `24` | matched | Recursive product of list items. |
| 3 | `phase1-proc-018` | `47` | matched | `bigger` chooses the larger number. |
| 4 | `phase1-proc-019` | `true` | mismatch/error | Boolean reporter `isfive`. |
| 5 | `phase1-proc-020` | `10` | matched | Convert 50 Fahrenheit to Celsius. |

## Batch 3: Recursion Foundations

| # | ID | Expected | Teacher result | Prompt summary |
| --- | --- | --- | --- | --- |
| 1 | `phase1-recur-001` | `256` | mismatch/error | Recursive `power 2 8`; name may collide with existing `power`. |
| 2 | `phase1-recur-002` | `4,3,2,1` | matched | Recursive countdown that does not print zero. |
| 3 | `phase1-recur-003` | `1,2,3,4,5,6` | matched | Recursive count upward to six. |
| 4 | `phase1-recur-004` | `44` | mismatch/error | Recursive tribonacci reporter. |
| 5 | `phase1-recur-005` | `20` | matched | Sum even numbers recursively. |

## Batch 4: Recursion Over Numbers

| # | ID | Expected | Teacher result | Prompt summary |
| --- | --- | --- | --- | --- |
| 1 | `phase1-recur-006` | `16` | matched | Sum odd numbers recursively. |
| 2 | `phase1-recur-007` | `22` | mismatch/success | Sum integer range 4 through 7; actual output was 30. |
| 3 | `phase1-recur-008` | `sogol` | mismatch/error | Reverse a word recursively. |
| 4 | `phase1-recur-009` | `[c b a]` | mismatch/success | Reverse a list recursively; actual output was `c c c`. |
| 5 | `phase1-recur-010` | `4` | matched | Count list items recursively. |

## Batch 5: Recursion Over Lists

| # | ID | Expected | Teacher result | Prompt summary |
| --- | --- | --- | --- | --- |
| 1 | `phase1-recur-011` | `true` | mismatch/error | Recursive membership test. |
| 2 | `phase1-recur-012` | `720` | matched | Recursive factorial-style product. |
| 3 | `phase1-recur-013` | `18` | matched | Lucas sequence reporter. |
| 4 | `phase1-recur-014` | `5` | matched | Small Ackermann example. |
| 5 | `phase1-recur-015` | `5,4,3,2,1` | matched | Decrement and print to one. |

## Batch 6: Recursive Shape And Control

| # | ID | Expected | Teacher result | Prompt summary |
| --- | --- | --- | --- | --- |
| 1 | `phase1-recur-016` | `3,2,1,1,2,3` | matched | Work before and after recursion. |
| 2 | `phase1-recur-017` | `[2 4 6]` | mismatch/error | Recursively double every list item. |
| 3 | `phase1-recur-018` | `15` | mismatch/error | Recursive list sum. |
| 4 | `phase1-recur-019` | `15` | mismatch/timeout | Divide-and-conquer recurrence; likely bad progression. |
| 5 | `phase1-recur-020` | Collatz sequence | mismatch/error | Recursive Collatz sequence. |

## Batch 7: Scope And Variables

| # | ID | Expected | Teacher result | Prompt summary |
| --- | --- | --- | --- | --- |
| 1 | `phase1-var-006` | `73` | matched | Dynamic scope between outer and inner. |
| 2 | `phase1-var-007` | `91` | matched | Input is made into dynamically visible local value. |
| 3 | `phase1-var-008` | `[blue green]` | mismatch/error | `NAME` and `THING` usage; prompt may encode wrong semantics. |
| 4 | `phase1-var-009` | `12`, `13` | matched | Local variable update inside a procedure. |
| 5 | `phase1-var-011` | `100`, `6` | matched | Local shadowing and original input retention. |

## Batch 8: Dynamic Scope And MAP

| # | ID | Expected | Teacher result | Prompt summary |
| --- | --- | --- | --- | --- |
| 1 | `phase1-var-014` | `12`, `9` | matched | Swap displayed input values with local variables. |
| 2 | `phase1-var-020` | `21` | matched | Dynamic scope through a helper procedure. |
| 3 | `phase1-higher-003` | `[6 12 18]` | mismatch/error | `MAP` reporter value was not consumed. |
| 4 | `phase1-higher-004` | `[6 7 8]` | mismatch/error | `MAP` result and invented `RESULT` value. |
| 5 | `phase1-higher-005` | `[c d]` | mismatch/error | Map `FIRST` over lists; data shape requires review. |

## Batch 9: APPLY And FOREACH

| # | ID | Expected | Teacher result | Prompt summary |
| --- | --- | --- | --- | --- |
| 1 | `phase1-higher-006` | `10` | mismatch/error | Apply `SUM`; argument-list shape was wrong. |
| 2 | `phase1-higher-007` | `19` | mismatch/error | Apply `SUM`; same argument-shape issue. |
| 3 | `phase1-higher-009` | `a!`, `b!`, `c!` | mismatch/success | Correct words but wrong printed quoting representation. |
| 4 | `phase1-higher-010` | `[2 3 0]` | mismatch/error | `MAP "COUNT`; unconsumed reporter and `RESULT`. |
| 5 | `phase1-higher-011` | `4`, `5`, `6` | matched | FOREACH with a temporary variable. |

## Batch 10: Higher-Order Semantics

| # | ID | Expected | Teacher result | Prompt summary |
| --- | --- | --- | --- | --- |
| 1 | `phase1-higher-012` | `[1 2 3]` | mismatch/success | Source executed but printed `1 2 3` instead of list form. |
| 2 | `phase1-higher-013` | `yes`, `yes` | matched | FOREACH with a conditional template. |
| 3 | `phase1-higher-014` | `[north south]` | mismatch/error | `MAP "WORD` over list-shaped arguments. |
| 4 | `phase1-higher-015` | `10` | matched | FOREACH-based sum procedure. |
| 5 | `phase1-higher-016` | `[6 10 14]` | mismatch/error | Procedure invokes `MAP` but does not report it. |

## Batch 11: Higher-Order Procedure Design

| # | ID | Expected | Teacher result | Prompt summary |
| --- | --- | --- | --- | --- |
| 1 | `phase1-higher-017` | `11` | mismatch/error | Reporter procedure based on `APPLY "SUM`. |
| 2 | `phase1-higher-018` | `positive` | mismatch/error | FOREACH predicate procedure used `ITEM` instead of template input. |
| 3 | `phase1-higher-019` | `[4 5 7]` | mismatch/error | MAP result not consumed and duplicated expected list printed. |
| 4 | `phase1-higher-020` | `item3`, `item6`, `item9` | matched | FOREACH builds and prints words. |
| 5 | `phase1-control-007` | `1,2,3,4` | matched | WHILE loop increments a global. |

## Batch 12: Iteration

| # | ID | Expected | Teacher result | Prompt summary |
| --- | --- | --- | --- | --- |
| 1 | `phase1-control-008` | `1,2,3` | matched | UNTIL loop. |
| 2 | `phase1-control-010` | `3,2,1` | matched | REPEAT with a changing counter. |
| 3 | `phase1-control-011` | `15` | matched | FOR loop accumulates a sum. |
| 4 | `phase1-control-015` | Four multiplication rows | mismatch/success | Nested FOR output included list/quoting artifacts. |
| 5 | `phase1-control-020` | `1,2,3` | matched | WHILE loop inside a procedure. |

## Batch 13: Turtle Drawing

| # | ID | Expected | Teacher result | Prompt summary |
| --- | --- | --- | --- | --- |
| 1 | `phase1-turtle-005` | `star` | mismatch/error | Command procedure called as `PRINT star 36`. |
| 2 | `phase1-turtle-006` | `30` | matched | Draw a 30-sided regular polygon. |
| 3 | `phase1-turtle-010` | `24` | matched | Pen-up/pen-down motion. |
| 4 | `phase1-turtle-011` | `23` | matched | Spiral procedure with changing step. |
| 5 | `phase1-turtle-014` | `home` | matched | House outline. |

## Batch 14: More Turtle Questions

| # | ID | Expected | Teacher result | Prompt summary |
| --- | --- | --- | --- | --- |
| 1 | `phase1-turtle-015` | `800` | matched | Rectangle procedure. |
| 2 | `phase1-turtle-016` | `circle` | matched | 36-step circle approximation. |
| 3 | `phase1-turtle-019` | `ring` | mismatch/error | Procedure names and hyphen parsing need review. |
| 4 | `phase1-turtle-020` | `arrow` | malformed | Teacher emitted a runaway repeated drawing without END. |
| 5 | `phase1-syntax-001` | `16` | matched | Repair malformed procedure syntax. |

## Batch 15: Tutorial Questions

| # | ID | Expected | Teacher result | Prompt summary |
| --- | --- | --- | --- | --- |
| 1 | `phase1-tutor-005` | `3,2,1` | matched | Teach recursive countdown with source only. |
| 2 | `phase1-tutor-006` | `calm` | matched | Teach dynamic scope with source only. |

## Priority Review Requests

The highest-leverage Brian review topics are:

1. **Output consumption:** are the MAP/SHOW cases teaching canonical UCBLogo
   idioms?
2. **Boolean words:** should the curriculum use quoted `TRUE`/`FALSE`, a
   predicate, or another representation?
3. **Procedure names:** should name-collision checks be part of prompt
   construction, especially `power` and procedure names resembling existing
   library words?
4. **Recursive list shape:** are the prompt templates and expected structures
   idiomatic, especially `MAP`, `FPUT`, `APPLY`, and recursive list reporters?
5. **Turtle validation:** are stdout-only oracles sufficient for drawing tasks,
   or do these questions need geometric state assertions?
6. **Prompt wording:** several teacher failures appear teachable by a
   terminology clarification; others may be defective tasks rather than model
   failures.

## Response Format Requested

Brian may return a simple note per batch:

```text
Batch 3:
1. Accept / revise / reject
2. Accept / revise / reject
...
Teaching rule or canonical answer:
Notes:
```

No response is treated as training-data approval until it is recorded with a
review revision and the affected questions are re-executed.

Co-authored-by: GitHub Copilot. Scope: Brian Harvey Phase 1 hard-question
review packet. Active model: MAI Code 2; reasoning-effort setting unavailable.
Elapsed wall-clock time for report preparation: approximately 3 minutes.
Energy (kWh) and CO2 unavailable.
