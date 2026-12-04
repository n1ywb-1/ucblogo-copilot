# Logo Language Improvement Ideas

Status: Draft idea inventory; no proposal or implementation is approved.

These ideas would improve UCB Logo through additive, backward-compatible library
procedures, macros, examples, and tooling. Unless noted otherwise, they should be
implementable in pure Logo without interpreter changes.

## 1. Named, List-Backed Records

Provide constructors, predicates, named field access, functional update, and
destructuring while keeping records represented by ordinary lists.

Possible operations:

- `record.make`
- `record.p`
- `record.get`
- `record.put`
- `record.update`
- `record.remove`
- `record.keys`

Records should be values, not identity-bearing objects. They should remain
printable, storable, passable to procedures, and compatible with existing list
tools. This is not inheritance, a class system, or static typing.

## 2. Explicitly Bound Procedure Values

Add first-class callable values through explicit value capture and partial
application.

Possible operations:

```logo
make "add7 (capture [[x] :x + :amount] "amount 7)
show apply :add7 [5]

make "say.hello (partial "sentence [hello])
show apply :say.hello [world]
```

Only explicitly named values should be captured. Uncaptured variable references
should continue to resolve through UCB Logo's ordinary dynamic scope. This avoids
an accidental lexical-closure model while making callbacks and parameterized
templates easier to reuse with `apply`, `map`, `filter`, and `foreach`.

## 3. Destructuring Assignment

Add prefix-form structural binding for values returned from procedures and for
nested lists:

```logo
localunpack [x y] :point
localunpack [[x y] color] [[10 20] "red]
```

The initial version should:

- evaluate the source value exactly once;
- validate the complete shape before assigning anything;
- require an exact positional match by default;
- support nesting;
- support `_` as an ignored position;
- provide a caller-local form such as `localunpack`;
- provide a non-local form that follows normal `make` scope rules;
- report clear errors for missing or extra values.

This is positional destructuring, not a general pattern-matching language. Rest
capture, predicates, alternatives, and literal matching should be separate,
future decisions.

## 4. Richer Sequence Toolkit

Extend the existing `map`, `filter`, `find`, `reduce`, `foreach`, and `map.se`
family with common composable operations:

- seeded left fold;
- `take`;
- `drop`;
- `zip`;
- `partition`;
- `group`;
- `some?`;
- `every?`;
- indexed transformation and filtering.

The implementation should establish consistent behavior for words and lists,
empty inputs, mismatched parallel inputs, ordering, and result type.

## 5. Option And Result Values

Standardize explicit values for unavailable data and recoverable failure:

```logo
[none]
[some value]
[ok value]
[error reason]
```

Add operations for mapping, chaining, inspection, and converting caught Logo
errors into `Result` values. The design should preserve the distinction between:

- ordinary `false`;
- an absent value;
- an empty Logo value;
- a recoverable error;
- an unexpected interpreter error that should continue outward.

## 6. Small Testing And Assertion Library

Provide reusable assertions for Logo libraries and educational programs:

- equality with expected and actual diagnostics;
- truth and falsehood;
- expected error and expected no-error;
- list shape and record field checks;
- readable suite summaries;
- value-level isolation where possible.

The library should reduce the existing test harness's reliance on global
success and error flags without replacing runtime-specific validation.

## 7. Namespace And Module Loader

Provide a library-level module system with:

- explicit module-local names;
- generated qualified procedure and variable names;
- declared exports;
- explicit imports;
- import aliases;
- convention-based private names;
- readable diagnostics and dependency errors.

Pure Logo can provide qualification, name rewriting, loading, and
convention-enforced privacy. It cannot guarantee truly private interpreter-level
names or isolated dynamic scope without interpreter changes. Those guarantees
should therefore remain explicitly out of scope for the pure-Logo version.

## Suggested Starting Slice

Start with the mutually reinforcing set:

1. list-backed records;
2. destructuring assignment;
3. explicitly bound procedure values.

This slice provides structured data, convenient extraction, and reusable
callbacks without changing interpreter semantics. The richer sequence toolkit
and `Option`/`Result` values are strong follow-on additions.

<!-- Co-authored by GitHub Copilot. Scope: Logo language improvement idea inventory. Model identity and reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs available. -->
