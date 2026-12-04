---
name: c-footgun-guardrails
description: Eliminates beginner C mistakes (pointer indirection confusion, off-by-one null terminators, strlen/sizeof confusion, pointer arithmetic underflow/bounds, realloc leaks, overlap/aliasing UB, integer overflow, and magic numbers) using concrete Bad/Good code patterns. Complements UCBLogo GC instructions without overriding them. Use whenever writing, editing, or reviewing C code.
---

# C Anti-Footgun Patterns (Concrete Rules)

Do not rely on intuition for C memory, pointers, or string bounds. Match the exact **GOOD** patterns below and reject any **BAD** patterns in both new code and touched legacy functions.

*(Note: For UCBLogo `NODE *` lifetimes, rooting, and write barriers, defer strictly to `.github/instructions/gc-memory.instructions.md`. The raw heap rules below apply exclusively to standard C allocations.)*

## 1. Pointer Anatomy & Levels of Indirection

Never confuse a pointer's own storage location with the address it holds or the data at that target address. Keep these four concepts distinct:

```c
int target = 42;        /* Stored at address 0x1000, holds value 42 */
int *ptr = &target;     /* Stored at address 0x2000, holds value 0x1000 */
int **pptr = &ptr;      /* Stored at address 0x3000, holds value 0x2000 */
```

- **Address of the pointer (`&ptr`):** Where `ptr` itself lives in memory (`0x2000`, type `int **`). Pass `&ptr` only when a callee needs to re-seat `ptr` to point somewhere else.
- **Value of the pointer (`ptr`):** The memory address stored inside `ptr` (`0x1000`, type `int *`). Comparing `ptr == NULL` or advancing `ptr++` inspects or modifies this address.
- **Address of the thing pointed at (`&(*ptr)` / `&target`):** Identically the value of `ptr` (`0x1000`, type `int *`) when `ptr != NULL`.
- **Value of the thing pointed at (`*ptr` / `target`):** The actual data stored at `0x1000` (`42`, type `int`).

### Common Indirection Mistakes (`BAD` vs. `GOOD`)

- **Re-seating a caller's pointer (must pass `T **`, not `T *`):**
  - **BAD:** `void alloc_buf(char *out) { out = malloc(64); }` (modifies a local copy; the caller's pointer stays `NULL`.)
  - **GOOD:**
    ```c
    int alloc_buf(char **out) {
      if (out == NULL) { return -1; }

      char *tmp = malloc(64);
      if (tmp == NULL) { return -1; }

      *out = tmp;
      return 0;
    }

    /* Call site: if (alloc_buf(&my_buf) != 0) { handle_error(); } */
    ```
- **Copying the address vs. copying the value:**
  - **BAD:** `int *a = get_buf(); int *b = a; free(a); use(*b);` (`b` aliases `a`, so `b` is dangling after `free(a)`.)
  - **GOOD:** Allocate distinct storage and copy `*b = *a`, or transfer sole ownership explicitly (`b = a; a = NULL;`).
- **Passing `&buf` when `buf` is expected:**
  - **BAD:** `char buf[64]; fgets(&buf, sizeof(buf), fp);` (`&buf` has type `char (*)[64]`, not `char *`.)
  - **GOOD:** `char buf[64]; fgets(buf, sizeof(buf), fp);` (`buf` decays to `&buf[0]`, the address of the first element.)

## 2. String Length vs. Buffer Capacity & Termination

Keep **character count** (`*_len`, excluding `'\0'`), **allocated byte capacity** (`*_cap`, including `'\0'`), and **NUL-terminator presence** separate.

Use C99 or later features and headers where indicated. `snprintf` is a C99 API. `<stdint.h>` provides `SIZE_MAX` and `PTRDIFF_MAX` on conforming implementations that expose the relevant types; `<stddef.h>` provides `size_t` and `ptrdiff_t`; `<string.h>` provides string and memory functions; and `<stdio.h>` provides formatted I/O.

- **Check for `SIZE_MAX` wrap-around before adding `1` for `'\0'`; check `s != NULL` before `strlen()`:**
  - **BAD:** `char *p = malloc(strlen(s)); strcpy(p, s);` (omits `'\0'` and does not validate `s`.)
  - **GOOD:**
    ```c
    if (s == NULL) { return NULL; }

    size_t len = strlen(s);
    if (len == SIZE_MAX) { return NULL; }

    char *p = malloc(len + 1);
    if (p == NULL) { return NULL; }
    memcpy(p, s, len + 1);
    ```
- **Never trust `strncpy`; validate inputs and reject `snprintf` failure or truncation:**
  - **BAD:** `strncpy(dst, src, sizeof(dst));`
  - **GOOD:**
    ```c
    if (src == NULL || dst == NULL || dst_cap == 0) {
      return -1;
    }

    int written = snprintf(dst, dst_cap, "%s", src);
    if (written < 0 || (size_t)written >= dst_cap) {
      return -1;
    }
    ```
  - `snprintf` does not make overlapping source/destination regions safe. Copy to a disjoint temporary buffer before formatting when overlap is possible.
- **Never call `sizeof` on a pointer parameter:**
  - **BAD:** `void clear_buf(char *buf) { memset(buf, 0, sizeof(buf)); }` (only zeroes 4 or 8 bytes.)
  - **GOOD:**
    ```c
    void clear_buf(char *buf, size_t buf_cap) {
      if (buf == NULL || buf_cap == 0) { return; }
      memset(buf, 0, buf_cap);
    }
    ```
- **Never use unbounded fixed-size string operations:**
  - **BAD:** `strcpy(dst, src);`, `strcat(dst, src);`, `sprintf(dst, "%s", src);`, or `gets(src);`
  - **GOOD:** Use `memcpy` for a validated exact byte count or `snprintf(dst, dst_cap, "%s", src)` with its return value checked. A bare `"%s"` conversion does not impose a fixed destination bound unless the surrounding API supplies one.

## 3. Pointer Arithmetic, Bounds & Memory Operations

- **Enforce pointer-loop preconditions:**
  1. Both `src` and `dst` must be valid, non-overlapping objects with exact in-object lengths (`src_len` within `src` allocation, `dst_cap` within `dst` allocation, and `dst_cap >= 1`).
  2. Enforce `src_len <= PTRDIFF_MAX` and `(dst_cap - 1) <= PTRDIFF_MAX` before forming end pointers.
  3. Only compare (`<`, `<=`, `==`) or subtract (`end - start`) pointers that point into or one-past-the-end of the exact same allocated object.
  - **BAD:** `while (*p != ':') { *out++ = *p++; }` (unbounded read/write.)
  - **GOOD:**
    ```c
    /* Preconditions: src[0..src_len) and dst[0..dst_cap) are valid, disjoint objects.
     * Behavior: copies up to ':', src_end, or dst_cap - 1 and NUL-terminates. */
    if (src == NULL || dst == NULL || dst_cap == 0) { return -1; }
    if (src_len > (size_t)PTRDIFF_MAX ||
        (dst_cap - 1) > (size_t)PTRDIFF_MAX) {
      return -1;
    }

    const char *p = src;
    const char *src_end = src + src_len;
    char *out = dst;
    char *dst_end = dst + (dst_cap - 1);

    while (p < src_end && *p != ':' && out < dst_end) {
      *out++ = *p++;
    }
    *out = '\0';
    return 0;
    ```
- **Overlapping memory (`memcpy` vs. `memmove`):**
  - **BAD:** `memcpy(buf + 1, buf, len);` (undefined behavior when source and destination overlap.)
  - **GOOD:** Use `memmove(buf + 1, buf, len);` whenever regions might overlap. Reserve `memcpy` for provably disjoint buffers.
- **Safe `realloc()` pattern (never overwrite the live pointer directly):**
  - **BAD:** `buf = realloc(buf, new_cap);` (loses ownership visibility if `realloc` returns `NULL` and gives `realloc(ptr, 0)` implementation-dependent behavior.)
  - **GOOD:**
    ```c
    if (new_cap == 0) {
      free(buf);
      buf = NULL;
      return 0;
    }

    void *tmp = realloc(buf, new_cap);
    if (tmp == NULL) { return -1; } /* original buf remains valid */
    buf = tmp;
    ```
  - **Precondition:** The caller owns `buf`, or `buf` is `NULL`; `new_cap > 0` must not overflow and must have been range-checked. Do not retain or free the old pointer after `realloc()` succeeds. Treat `realloc(ptr, 0)` as implementation-dependent allocation/deallocation behavior; use `free()` explicitly instead.
- **Never return a pointer to a local stack variable:**
  - **BAD:** `char *fmt_num(int n) { char buf[32]; snprintf(buf, sizeof(buf), "%d", n); return buf; }`
  - **GOOD:** Caller passes `char *buf, size_t buf_cap`, or the function heap-allocates with `malloc` and documents caller ownership.
- **Raw Heap Ownership (`free()`):** Only `free()` buffers whose pointer is the sole or authoritative owner, invalidate every secondary alias, and set `ptr = NULL` immediately afterward. Do **not** conflate raw `free()` with UCBLogo GC-managed `NODE` lifetimes (use project rooting and write barriers per `gc-memory.instructions.md`).

## 4. Initialization, Alignment & Type Rules

- **Always initialize local variables and structs at declaration.** Reading uninitialized objects yields indeterminate values and can trigger undefined behavior.
  - **BAD:** `int count; struct state st;`
  - **GOOD:** `int count = 0; struct state st = {0};`
- **Do not use `memcmp(&a, &b, sizeof(a))` for semantic struct equality.** Padding bytes may contain indeterminate values, and floating-point or pointer representations may differ. Compare fields explicitly.
- **Alignment, strict aliasing, and `restrict`:**
  - Never cast unaligned `char *` / `uint8_t *` byte buffers directly to multi-byte types (`*(uint32_t *)p`). Copy into a properly aligned variable via `memcpy(&val, p, sizeof(val))`.
  - Never pass aliased pointers to `restrict`-qualified parameters (`memcpy`, `snprintf`, or custom `restrict` helpers).

## 5. Integer Signs, Arithmetic & Overflow

- **Do not store `fgetc()` / `getchar()` in a `char`.** `EOF` (`-1`) collides with valid `0xFF` bytes on signed-char platforms or loops forever on unsigned-char platforms.
  - **BAD:** `char c; while ((c = getchar()) != EOF)`
  - **GOOD:** `int c; while ((c = getchar()) != EOF)`
- **Always cast to `(unsigned char)` before calling `<ctype.h>` functions.**
  - **BAD:** `if (isspace(*p))` (undefined behavior if `*p` has a high bit set.)
  - **GOOD:** `if (isspace((unsigned char)*p))`
- **Array allocation multiplication overflow:** Check `count > SIZE_MAX / elem_size` before `malloc(count * elem_size)`.
  - For `calloc(count, elem_size)`, require explicit overflow checking and a defined policy for zero counts and zero element sizes:
    ```c
    if (count == 0 || elem_size == 0) { return NULL; }
    if (count > SIZE_MAX / elem_size) { return NULL; }

    void *p = calloc(count, elem_size);
    if (p == NULL) { return NULL; }
    ```
  - **BAD:** `malloc(count * elem_size)` or `calloc(count, elem_size)` without checking whether `count * elem_size` fits in `SIZE_MAX`.
- **Signed-to-`size_t` conversion and `+ 1` overflow:**
  - **BAD:** `int n = get_len(); char *p = malloc(n);` (negative `n` wraps to huge `size_t`.)
  - **GOOD:**
    ```c
    int n = get_len();
    if (n < 0 || (size_t)n > SIZE_MAX - 1) { return NULL; }

    char *p = malloc((size_t)n + 1);
    if (p == NULL) { return NULL; }
    ```
- **Mixed signed/unsigned comparisons and loops:**
  - Do not compare signed and unsigned integers without proving that the signed value is non-negative and representable in the unsigned type.
  - **BAD:** `for (int i = 0; i < count; ++i)` when `count` is `size_t` (usual conversions hide the signed type and `i` may overflow.)
  - **GOOD:**
    ```c
    int n = get_len();
    if (n < 0) { return -1; }

    size_t count = (size_t)n;
    for (size_t i = 0; i < count; ++i) {
      /* use i */
    }
    ```
  - **BAD:** `if (len > n)` when `len` is `size_t` and `n` is `int`.
  - **GOOD:**
    ```c
    if (n < 0) { return -1; }

    size_t limit = (size_t)n;
    if (len > limit) { return -1; }
    ```
- **Signed arithmetic and shift UB:**
  - Never allow signed integer overflow (`a + b`, `a * b` exceeding `INT_MAX` / `INT_MIN`). Check bounds beforehand or use a wider/unsigned type where the operation's result is guaranteed to be representable.
  - Check `divisor == 0` and `(dividend == INT_MIN && divisor == -1)` before `/` or `%`.
  - Never shift negative signed integers (`-1 << n`) or shift by `>=` the bit-width of the promoted left operand (`1U << 32` on 32-bit `unsigned int`).

## 6. Boy Scout Cleanup: Eradicating Domain Magic Numbers

Whenever modifying a function, replace domain-bearing, repeated, or opaque magic numbers with named constants—while leaving self-evident idioms (`0` initializers, `1` increments, loop counters, standard `0`/`1` exits) untouched.

- **Buffer sizes & domain limits:** Extract hardcoded capacities (`char buf[256]`, `if (len > 1024)`) or mystery bitmasks (`flags & 0x04`) into named `enum` or `#define` constants (checking existing headers first to avoid duplicates).
- **ASCII math:** Replace opaque character codes (`c - 48`, `c >= 65 && c <= 90`) with character literals (`c - '0'`, `c >= 'A' && c <= 'Z'`).
- **Status/error codes:** Replace bare magic return values (`return -2;`) with named `enum` constants where the codebase uses them.
