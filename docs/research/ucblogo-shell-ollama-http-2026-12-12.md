# Research Findings: UCBLogo Shell and HTTP Options

**Status:** Partial
**Researched:** 2026-12-12 UTC
**Question:** Can UCBLogo call Ollama through `shell`, and what is the
smallest reliable HTTP interface for terminal and wx editions?

**Scope and assumptions:** Read-only investigation in a temporary
`ucblogo-code` worktree on the latest upstream `master` revision
`003cc461d29195cf6b529d4a68e34ee171c25830`. The active scope was the
Unix terminal and wx implementations, local repository help and
implementation, local Ollama availability, and the HTTP interface trade-off.
No source, dependency, or build configuration was changed.

## Key Findings

1. The repository help for `SHELL` states that Unix sends the command to
   `/bin/sh`, returns one Logo member per line, and optionally returns each
   line as a word. The help also says the Windows wx version behaves like Unix:
   [`helpfiles/shell`](../../ucblogo-code/helpfiles/shell:1).
2. `shell` is registered as a 1/1/2-arity primitive:
   [`init.c:422`](../../ucblogo-code/init.c:422).
3. `lshell` uses a fixed `char cmdbuf[300]`, `popen`, and `fgets`, then closes
   with `pclose`:
   [`coms.c:401-445`](../../ucblogo-code/coms.c:401).
4. The implementation does not preserve a subprocess exit status. The
   return value from `pclose` is ignored.
5. `shell` captures stdout only. It has no stdin pipe or stderr capture
   API in this implementation.
6. Ollama and curl were available locally. `/api/tags` worked and returned
   both `hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL` and
   `Qwen3.6:35B-A3B`.
7. A direct `/api/generate` request succeeded outside Logo for
   `hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL` and returned `OK`.
8. A pure-Logo Ollama CLI request worked in the terminal build:

   ```logo
   show shell [/usr/local/bin/ollama run hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL OK]
   ```

   It completed in `30.92` seconds, returned terminal exit code `0`, and
   produced a nested Logo list containing the model response.
9. The identical command timed out after `90` seconds in the wx build under
   Xvfb, with exit code `124` and no returned stdout.
10. The terminal `shell` behavior has destructive capture limitations:
    newline-free output became `[]`, `printf hi` became `[]`, `false`
    became `[]`, and shell stderr was printed outside Logo's returned value.
11. This evidence makes `shell` unsuitable as the preferred Ollama integration
    API, especially for wx, JSON request bodies, streaming responses, and
    reliable error handling.

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | `SHELL` help documents `/bin/sh`, output lines, and word mode. | Documented fact | High | `ucblogo-code/helpfiles/shell:1-23`, 2026-12-12 UTC | Baseline semantics. |
| E2 | Primitive is registered as 1/1/2-arity. | Documented fact | High | `ucblogo-code/init.c:422`, 2026-12-12 UTC | API arity constraints. |
| E3 | `lshell` uses fixed 300-byte storage, `popen`, `fgets`, and `pclose`. | Documented fact | High | `ucblogo-code/coms.c:401-445`, 2026-12-12 UTC | Dynamic buffering and status are separate fixes. |
| E4 | wx `shell` uses the same shared C implementation and stdout pipe. | Documented fact | High | `ucblogo-code/coms.c:415-444`, 2026-12-12 UTC | wx inherits blocking behavior. |
| E5 | wx stdin access uses an event-aware adapter only for `stream == stdin`. | Documented fact | High | `ucblogo-code/wxterm.c:118-132`, 2026-12-12 UTC | It does not make pipe reads event-aware. |
| E6 | Ollama `/api/tags` was reachable locally. | Direct observation | High | curl on `127.0.0.1:11434`, 2026-12-12 UTC | HTTP service is available for exploration. |
| E7 | `/api/generate` returned `OK` for the selected model outside Logo. | Direct observation | High | curl JSON request, 2026-12-12 UTC | HTTP API can be tested independently. |
| E8 | Terminal pure-Logo Ollama CLI completed successfully. | Direct observation | High | built terminal executable, 2026-12-12 UTC | Demonstrates a temporary workable path. |
| E9 | wx pure-Logo Ollama CLI timed out. | Direct observation | High | Xvfb wx executable, 2026-12-12 UTC | Blocks reliable cross-edition `shell` use. |
| E10 | `shell` lost newline-free stdout and ignored exit status/stderr. | Direct observation | High | terminal executable probes, 2026-12-12 UTC | HTTP primitive should not rely on this path. |

## Options and Trade-offs

### Option A: Harden `shell`

Pros:

- Benefits every external-command use.
- Dynamic buffering removes the 300-byte limit.
- Bound argv parameters can eliminate quoting and shell injection.
- A complete result record could include stdout, stderr, and exit status.
- Existing `/bin/sh` syntax could remain available as a compatibility mode.

Costs and risks:

- Unix and Windows process APIs differ.
- Dynamic allocation must preserve Logo `NODE` lifetimes and GC roots.
- Pipelines and stderr require deadlock-safe I/O.
- wx needs nonblocking or thread-based process handling with event yielding.
- Bound argv and compatibility `/bin/sh` behavior require separate syntax
  or explicit legacy-mode rules.
- HTTP response streaming and JSON parsing remain application concerns.

### Option B: Add an HTTP Primitive

Recommended initial shape:

```logo
make "reply (httppost "http://127.0.0.1:11434/api/generate :body)
```

A general primitive is preferable to an Ollama-only primitive for:

- HTTP status and response body separation.
- Explicit transport errors and timeouts.
- Body and URL argument binding instead of shell source construction.
- Ollama and future local HTTP services.
- Shared terminal/wx semantics.

Costs and risks:

- Requires an HTTP client dependency or platform adapter.
- Streaming responses need an asynchronous or callback contract.
- wx and native builds need separate event-loop and thread integration.
- Web Edition needs a fetch/runjs or runtime bridge implementation.
- JSON encoding or parsing should remain explicit, with clear Logo result
  shape and error behavior.

## Planning Handoff

The HTTP option is the stronger design direction. The next private-workspace
pass should answer:

- Which HTTP client libraries are already linked or available.
- Which primitive patterns support fixed and variable arity.
- Which existing result/error conventions should be reused.
- Whether a shared C implementation is practical across terminal and wx.
- Which Web Edition HTTP mechanism can preserve the same semantics.
- What timeout, redirect, TLS, streaming, cancellation, and status behavior
  the initial contract should include.

## Constraints and Dependencies

- The current source is `ucblogo-code` revision
  `003cc461d29195cf6b529d4a68e34ee171c25830`.
- `ucblogo-code` is a submodule in the host repository.
- The temporary worktree and branch used for the shell probe were removed.
- No HTTP implementation was attempted in this partial pass.
- No push or pull request was requested.

## Unknowns and Unverified Items

- Existing libcurl or socket support in configure/build metadata.
- Existing wx HTTP classes and linkage in the current build.
- Web Edition HTTP/fetch support and C/JS bridge conventions.
- Streaming Ollama response semantics.
- Exact Logo `NODE` result shape for HTTP status/body/error.

## Search Coverage and Limitations

Inspected repository-local `shell` help and implementation, wx source,
Autotools build configuration, local Ollama server, and local curl.
Did not modify source or dependencies. Did not attempt an HTTP C primitive.

## Sources

- [`ucblogo-code/helpfiles/shell`](../../ucblogo-code/helpfiles/shell)
- [`ucblogo-code/init.c`](../../ucblogo-code/init.c)
- [`ucblogo-code/coms.c`](../../ucblogo-code/coms.c)
- [`ucblogo-code/wxterm.c`](../../ucblogo-code/wxterm.c)
- [`ucblogo-code/wxMain.cpp`](../../ucblogo-code/wxMain.cpp)
- [jrincayc/ucblogo-code upstream](https://github.com/jrincayc/ucblogo-code)
- Ollama local API: `http://127.0.0.1:11434`

<!-- Co-authored by GitHub Copilot <223556219+Copilot@users.noreply.github.com> -->
