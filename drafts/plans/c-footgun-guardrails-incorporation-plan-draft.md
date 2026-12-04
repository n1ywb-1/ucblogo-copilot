# Draft Plan: C Footgun Guardrails Skill

## Objective

Finish and publish a repository C memory-safety skill for writing, editing, and reviewing C code. The skill will complement, rather than replace, the UCBLogo GC instructions.

The current draft is [the C footgun guardrails skill draft](../skills/c-footgun-guardrails/SKILL.md).

## Scope

- Keep raw C heap allocation rules separate from UCBLogo `NODE *` lifetime, rooting, and write-barrier rules.
- Preserve concrete BAD/GOOD examples and explicit preconditions.
- Do not include a verification section or duplicate repository QA policy.
- Do not implement C-snippet testing as part of skill publication unless a separate task approves it.
- Require explicit review of the draft before any file under `.github/skills/` or `.github/instructions/` is changed.

## Remaining Skill Work

1. Re-read the approved draft and remove ambiguous or non-runnable fragments.
2. Verify that every rule is valid for the repository's C dialect and native/Emscripten toolchains.
3. Confirm pointer examples distinguish storage of the pointer, stored address, and pointed-to value.
4. Confirm string examples distinguish character length, byte capacity, allocation size, and NUL termination.
5. Verify overflow checks use representable casts and include a clear allocation-size policy.
6. Verify overlap, aliasing, `realloc`, alignment, `restrict`, and strict-aliasing wording is precise.
7. Verify mixed signed/unsigned examples perform range checks before conversion.
8. Verify the GC note links to the existing GC instructions and does not duplicate or weaken them.
9. Verify the magic-number rule removes only opaque/domain-bearing literals and leaves idiomatic constants alone.
10. Run the repository Markdown whitespace normalizer and inspect the complete diff.

## Future C-Snippet Harness

Treat snippet testing as a separate implementation task. The proposed harness should:

- Extract fenced `c` and `cpp` blocks from repository Markdown and prose files.
- Preserve source file, line, fence type, and surrounding BAD/GOOD classification.
- Compile GOOD snippets with GCC and Clang when available.
- Wrap incomplete snippets with explicit test declarations or fixture code rather than silently changing their meaning.
- Keep BAD snippets in negative fixtures or coverage fixtures; do not accidentally present unsafe examples as passing examples.
- Run focused address/undefined-behavior sanitizer fixtures where the target and toolchain support them.
- Report file, line, block, compiler, flags, target, exit status, and sanitizer diagnostics.
- Add setup-valid red fixtures for defects and green fixtures for corrected patterns.
- Treat warning-free compilation as only one result, not proof of memory correctness.

## Proposed Harness Coverage

- Pointer re-seating through `T **`.
- Pointer alias versus value copy.
- Array-to-pointer decay and `&array` versus `&array[0]`.
- `strlen(s)` with `s == NULL` and `SIZE_MAX` bounds.
- NUL termination and `snprintf` truncation.
- Pointer parameters that incorrectly use `sizeof(pointer)`.
- Zero capacity in pointer arithmetic.
- Pointer differences and `PTRDIFF_MAX`.
- Disjoint versus overlapping `memcpy`/`memmove` regions.
- Failed `realloc`, `realloc(ptr, 0)`, and sole ownership.
- Stack lifetime versus caller buffer versus heap allocation.
- Padding and semantic struct equality.
- Alignment and strict aliasing.
- `fgetc`/`getchar` stored in `char`.
- `<ctype.h>` use with `(unsigned char)`.
- Array size multiplication overflow and zero-size policy.
- Signed-to-`size_t`, mixed signed/unsigned loops, division edges, and shift UB.
- Unsafe fixed-buffer string operations and unbounded formatting.

## Incorporation Steps

### 1. Finish the draft

- Review the exact draft skill content and resolve the final review questions.
- Obtain explicit approval for the exact text before copying it into `.github/skills/`.
- Keep the draft in `drafts/skills/` while it is under review.

### 2. Publish the skill

- Create `.github/skills/c-footgun-guardrails/SKILL.md` only from the approved draft.
- Preserve the existing skill frontmatter and reference style.
- Link the skill from the interpreter-development skill only if the exact publication scope approves it.
- Leave `.github/instructions/gc-memory.instructions.md` as the authority for GC and `NODE` lifetimes.

### 3. Validate the Markdown

- Run `node scripts/format-whitespace.js --check --changed` or the explicit-file form for the affected Markdown files.
- Inspect the complete diff.
- Verify the skill can be discovered and no repository verification procedure was duplicated.

### 4. Publish only after review

- Independent review of every rule and snippet.
- Independent review of the staged diff.
- Commit only the approved, task-owned files.
- Defer C-snippet harness implementation to a separately approved task.

## Acceptance Criteria

- Every raw-C-heap rule is internally consistent on ownership, aliasing, bounds, overflow, overlap, and lifetime.
- GC/NODE guidance remains in the existing GC instructions and is not contradicted.
- Every BAD/GOOD pair is concrete and does not hide an ownership or capacity precondition.
- The skill contains no build, sanitizer, or QA-verification section.
- No repository skill or instruction file is changed before approval of the exact text.
- The final Markdown is normalized and the staged diff contains only approved draft content.

## Rollback

Before publication, discard or revise the top-level draft files without touching repository source or history. After publication, make only a small approved follow-up change or remove the published skill if its review finds a substantive defect.
