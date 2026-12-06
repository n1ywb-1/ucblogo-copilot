# Fix makehelp fixed-buffer overflow

## Summary

This PR supersedes the makehelp fix already present on the integration
branch and applies the narrow upstream change:

- widen `name[30]` to `name[31]`;
- widen `tocname[20]` to `tocname[21]`.

## Scope

- `makehelp.c` only;
- no parser, suite, CI, ASAN/GC, or cleanup changes.

## Validation

The 2-line makehelp hunk was already tested and accepted on integration.
The integration branch has been pushed for its final CI check.

## Supersession

This PR replaces the integration-only makehelp hunk. It contains no unrelated
integration commits.
