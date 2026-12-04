---
name: python-development
description: "Write, review, and validate repository Python with clear documentation, static typing, simple structure, and focused functional or declarative design."
argument-hint: "Describe the Python script, module, test, or review task."
---

# Python Development

Default to [PEP 8](https://peps.python.org/pep-0008/), with the project rules
below taking precedence when they ask for more. Keep Python work easy for the
next human or agent to understand and maintain.

## Core Units

- Treat modules and functions as the primary units of design. Do not introduce a
  class when a clear function, data structure, or small protocol is enough.
- Use a class when it genuinely reduces complexity: it owns related state, has
  a meaningful invariant, or gives a clearer interface than a collection of
  functions.
- Prefer functional and declarative transformations when they expose the data
  flow. Use `map`, comprehensions, generators, pipelines, and small pure helpers
  where they improve readability.
- Prefer imperative code when side effects or ordered operations are the real
  model. Do not force mutation, I/O, subprocesses, or error handling through an
  artificial functional abstraction.

## Types And Interfaces

- Add static type annotations to functions, methods, parameters, return values,
  attributes, and non-obvious local values. Mark values that require narrowing
  explicitly; do not hide missing information behind `Any`.
- Keep public interfaces precise. Use protocols, aliases, `TypedDict`, dataclasses,
  or enums when they communicate the shape better than loose dictionaries or
  positional tuples.
- Avoid `cast` unless the runtime validation or external API contract justifies
  it. Prefer a guard, parser, or explicit conversion so the type checker follows
  the actual safety rule.
- Check every changed Python file with:

  ```sh
  python3 -m mypy --strict <changed-files>
  ```

  `mypy` is a `ucblogo-copilot` development dependency. It must not be added to
  the upstream `ucblogo-code` runtime, build, packaging, or distribution
  dependencies. If a changed file cannot pass strict checking, report the
  concrete blocker rather than weakening project-wide checks.

## Documentation

- Add a module docstring that explains the module's purpose and boundaries.
- Add a docstring to every function, method, class, and public attribute that
  carries behavior or a non-obvious invariant.
- Describe inputs, outputs, side effects, important exceptions, and why a
  non-obvious choice exists. Do not narrate each line or restate a type
  annotation.
- Use enough inline comments to reveal the plan behind complex logic, but let
  clear names and structure carry obvious details.
- Keep user-facing CLI help, module docstrings, and function docstrings
  consistent.

## Control Flow And Abstraction

- Keep control flow flat. Use guard clauses, early returns, helper functions,
  generators, and small transformations instead of deeply nested branches or
  loops.
- Use decorators liberally when they remove repeated cross-cutting behavior,
  such as validation, caching, registration, timing, retry policy, or command
  wiring. A decorator should preserve a clear signature and type.
- Use metaclasses sparingly. Prefer `__init_subclass__`, descriptors, protocols,
  decorators, factories, or explicit registration unless metaclass behavior is
  truly the simplest correct model.
- Do not add indirection for a single use. Extract an abstraction only when it
  names a real concept, removes duplication, or makes a boundary testable.

## Validation

1. Format and inspect the complete diff.
2. Run the narrowest behavioral test first.
3. Run strict `mypy` on every changed Python file.
4. Run the script's normal CLI or focused regression check.
5. Report skipped checks and the reason; do not claim unrun validation passed.

<!-- Co-authored by GitHub Copilot. Scope: project Python style and validation skill. Model: MAI Code 2; reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs. -->
