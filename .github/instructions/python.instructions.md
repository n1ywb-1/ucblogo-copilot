---
description: "Use before writing, reviewing, or QA-checking Python code."
applyTo:
  - "**/*.py"
  - "**/*.pyi"
---

# Python Style Baseline

Before writing, editing, reviewing, or QA-checking a matching Python file,
read [the repository-local cached PEP 8 baseline](../../docs/pep-0008.rst)
first.

Apply PEP 8 as the baseline style guide. Preserve documented project-specific
conventions and compatibility constraints. Do not invent or silently expand
exceptions in the absence of an explicit repository convention.

Prefer flat, data-driven code over deeply nested control flow. Before adding
nesting, consider an early return or guard clause, a small named helper, a
predicate or dispatch table, a comprehension or generator expression, or a
higher-order operation. Comprehensions and `map`, `filter`, and `reduce` should
make the data transformation easier to read; do not use them merely to replace
a loop or lambda-expression nesting that is already clear.

Nested comprehensions and lambdas are a bad code smell when they make the
result difficult to scan. Extract the operation into a named function,
generator, or separate collection-building step instead. Prefer pure
transformations and avoid side effects hidden inside higher-order functions.
Guard clauses and data maps are preferable to chains of parallel `if`,
`for`, and `if` blocks. Local exceptions are acceptable when an explicit
predicate, loop, or state-machine structure is genuinely clearer.

Use short module names: prefer one word, or combine two words directly, rather
than using underscores. A module name such as `reportbuilder` is preferred over
`report_builder`. Underscores may be acceptable only for compatibility with an
existing module or an explicitly documented external API. Prefer flat package
layouts; add nesting only when it improves a real domain boundary or navigation,
and keep group names short.

For review and QA, apply the relevant PEP 8 guidance for layout, indentation,
line length, imports, whitespace, comments, docstrings, naming, annotations,
and programming recommendations. Style findings must be separated from
functional, security, test, and scope findings.

Official PEP 8 source: https://peps.python.org/pep-0008/

The cached copy is the local-first policy reference and SHALL NOT be refreshed
or replaced without an explicitly approved policy update.

<!-- Co-authored by GitHub Copilot. Scope: Python style instructions. Active model and reasoning-effort unavailable. Energy (kWh) and CO2 unavailable; elapsed task time is tracked in the task report. -->
