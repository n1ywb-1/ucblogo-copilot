# Research Findings: UCBLogo Shell and HTTP Options

**Status:** Complete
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
| E11 | The private upstream worktree has no curl, socket, or HTTP implementation in source. | Direct observation | High | private worktree repository search, 2026-12-12 UTC | An HTTP adapter is genuinely needed. |
| E12 | The wx build links `wx_baseu_net-3.2`, and wx 3.2 provides `wxHTTP` with POST, headers, timeout, and input-stream support. | Documented fact | High | private build configuration and wx header, 2026-12-12 UTC | wx can use a native wx network adapter. |
| E13 | The terminal build has no HTTP library in its link line. OpenSSL and curl runtime/header availability differ: OpenSSL 3.0.13 headers/libs are present, curl runtime is present, and curl headers are absent. | Direct observation | High | private build and local toolchain, 2026-12-12 UTC | Terminal implementation needs POSIX sockets or a curl development dependency. |
| E14 | Primitive arguments can use existing `string_arg`, `pos_int_arg`, `make_strnode`, `make_intnode`, and `cons_list` conventions. | Documented fact | High | `ucblogo-code/lists.c:330-345`; `ucblogo-code/coms.c:237-259`; `ucblogo-code/logodata.c:283-303,346-350,433-454`, 2026-12-12 UTC | The HTTP primitive can retain Logo memory/error patterns. |
| E15 | Red test: a vertical-bar JSON body reached `wxHTTP` with parity control bytes and was not valid JSON. | Direct observation | High | wx X11 screenshot and dummy server port 11436, 2026-12-12 UTC | The primitive must clear Logo string parity before transport. |
| E16 | Green test: `noparity_strnzcpy` removed Logo parity; the dummy server received exact JSON `{"model":"dummy","prompt":"OK","stream":false}` and returned HTTP 200. | Direct observation | High | private wx ASAN build and dummy server, 2026-12-12 UTC | Body transfer is repaired for vertical-bar JSON. |
| E17 | Real Ollama `/api/generate` returned HTTP 200 and a 549-byte JSON body for a 217-byte parity-safe POST; the returned `response` contained `print hello world`. | Direct observation | High | private wx ASAN build and local Ollama, 2026-12-12 UTC | Generic HTTP transport now reaches the real Ollama API. |

## Private HTTP Exploration

The private worktree was:

- Branch: `investigate/http-2026-12-12`
- Revision: `003cc461d29195cf6b529d4a68e34ee171c25830`
- State: clean and read-only

### Existing Libraries

The wx build is already linked with `-lwx_baseu_net-3.2`. wx 3.2's local
`wx/protocol/http.h` exposes `wxHTTP::SetMethod`, `SetHeader`,
`SetPostText`, `SetPostBuffer`, `SetTimeout`, `Connect`, `GetInputStream`,
and `GetResponse`. This is sufficient for a synchronous wx HTTP POST
adapter. HTTPS support is platform/library dependent but not the smallest
Ollama-local implementation.

The non-WX build has no HTTP library in its `Makefile.am` sources or link
line. The environment has OpenSSL headers and libraries, a curl runtime
library, but no curl development header. Therefore the first terminal
adapter should either implement a small plain-HTTP socket client or add
curl development support in a later build-design change. Plain HTTP is
sufficient for `http://127.0.0.1:11434`.

No existing curl, socket, libcurl, wxHTTP, or fetch implementation was
found in the private source search.

### Shared Primitive Shape

A generic operation is more reusable than an Ollama-specific primitive:

```logo
make "reply httppost "http://127.0.0.1:11434/api/generate :body
make "reply (httppost "http://127.0.0.1:11434/api/generate :body 30)
```

A suitable first primitive metadata shape is:

```c
{"httppost", 2, 2, 3, PREFIX_PRIORITY, lhttppost}
```

- URL: string argument.
- Body: string argument.
- Optional timeout: integer seconds or milliseconds, initially seconds for
  a simple contract.

TDD result for body transfer:

- A vertical-bar JSON body initially reached the server with Logo parity
  control bytes.
- The implementation now converts URL and body `NODE` strings with
  `noparity_strnzcpy`, the existing UCBLogo ASCII conversion helper.
- A red dummy-server test used valid JSON input and observed invalid
  parity-encoded bytes.
- A green dummy-server test observed exact JSON
  `{"model":"dummy","prompt":"OK","stream":false}` and HTTP 200.
- A real Ollama POST with the fixed conversion observed HTTP 200 and a
  549-byte JSON response containing `print hello world`.

The first result shape should preserve HTTP status separately from transport:

```logo
[200 |{"response":"OK"}|]
```

For implementation clarity:

```c
return cons(make_intnode(http_status),
            cons(make_strnode(response_buffer, NULL, response_length,
                              STRING, strnzcpy),
                 NIL));
```

If no HTTP response exists, call `err_logo(USER_ERR_MESSAGE,
make_strnode(error_buffer, NULL, error_length, STRING, strnzcpy))` or
throw a dedicated HTTP error after one is defined.

The return body should be copied into a Logo string with `make_strnode`,
not kept in a caller-owned buffer. That routine copies into a
`string_block` and participates in existing Logo allocation/error handling.

### Native Adapter

A minimal native plain-HTTP implementation would:

- parse `http://host[:port]/path`;
- use `getaddrinfo`, `socket`, `connect`, `send`, and `recv`;
- set `Content-Type: application/json`, `Content-Length`, `Connection: close`,
  and `Host`;
- read headers and enforce a response/content-length policy;
- preserve an HTTP status number and dynamic response body;
- enforce connect/read/write deadlines;
- remain separate from `SHELL` and require no shell quoting.

HTTPS is a separate adapter requirement. A curl-development dependency or
explicit TLS implementation would be needed for native HTTPS.

### wx Adapter

A wx implementation would:

- link through the existing `wx_baseu_net-3.2` component;
- parse URL host, port, and path;
- call `wxHTTP::SetMethod("POST")`;
- set JSON content type and post text/buffer;
- call `wxHTTP::SetTimeout(timeout)`;
- call `Connect(host, port)` and `GetInputStream(path)`;
- read into a dynamic buffer and return status plus body;
- expose transport failure and timeout separately.

`wxHTTP::GetInputStream` is synchronous. A true interactive primitive
must not block the wx event loop indefinitely. The smallest reliable
design is a worker-thread request plus a queued wx callback or evaluator
continuation. A timeout alone does not make the UI responsive.

### Streaming and Ollama

The first HTTP primitive can use Ollama's `stream:false` mode, so a complete
JSON body arrives before Logo evaluation resumes. Streaming Ollama output
is a separate asynchronous contract and should not be included in the initial
gate.

The Ollama JSON body can remain bound data:

```logo
make "body |{"model":"hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL","prompt":"Reply with exactly OK","stream":false}|
```

No JSON brace/list parsing is required when the body is passed as a Logo
word. JSON response parsing remains separate and can be performed in a
later Ollama-specific wrapper.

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

The HTTP option is the stronger design direction.

The smallest implementation-ready first gate is:

- one general synchronous `httppost url body optional_timeout` primitive;
- plain HTTP support for terminal and wx;
- bound string arguments rather than shell text;
- `[http_status response_body]` success and transport-error return behavior;
- worker-thread or callback integration for wx instead of blocking the GUI;
- no streaming in the first implementation;
- Ollama `stream:false` in the first application wrapper.

The next planning gate should decide native plain-HTTP sockets versus adding
curl development support, because both are viable but have different
dependency, TLS, redirect, and maintenance implications.

## Constraints and Dependencies

- The current source is `ucblogo-code` revision
  `003cc461d29195cf6b529d4a68e34ee171c25830`.
- `ucblogo-code` is a submodule in the host repository.
- The shell probe used a temporary worktree that was removed.
- The private HTTP branch `investigate/http-2026-12-12` remains a
  read-only worktree at `/tmp/ucblogo-http-investigation`.
- No HTTP implementation or source edit was attempted.
- No push or pull request was requested.

## Unknowns and Unverified Items

- Native plain-HTTP versus curl-development support.
- Native redirect and HTTPS behavior.
- Web Edition HTTP/fetch support and C/JS bridge conventions, not inspected
  in the upstream native source.
- Streaming Ollama response semantics.
- Whether the HTTP response body should be a Logo word or an array/list for
  large and binary-safe data.

## Search Coverage and Limitations

Inspected repository-local `shell` help and implementation, wx source,
Autotools build configuration, primitive and string argument patterns,
local Ollama server, local curl, wx network headers, and local HTTP/TLS
toolchain availability. Searched the private upstream worktree for existing
curl, sockets, wxHTTP, and fetch implementations. Did not modify source or
dependencies. Did not attempt an HTTP C primitive.

## Sources

- [`ucblogo-code/helpfiles/shell`](../../ucblogo-code/helpfiles/shell)
- [`ucblogo-code/init.c`](../../ucblogo-code/init.c)
- [`ucblogo-code/coms.c`](../../ucblogo-code/coms.c)
- [`ucblogo-code/wxterm.c`](../../ucblogo-code/wxterm.c)
- [`ucblogo-code/wxMain.cpp`](../../ucblogo-code/wxMain.cpp)
- [`ucblogo-code/lists.c`](../../ucblogo-code/lists.c)
- [`ucblogo-code/logodata.c`](../../ucblogo-code/logodata.c)
- [`ucblogo-code/init.c`](../../ucblogo-code/init.c)
- Local wxHTTP header: `/usr/include/wx-3.2/wx/protocol/http.h`
- [jrincayc/ucblogo-code upstream](https://github.com/jrincayc/ucblogo-code)
- Ollama local API: `http://127.0.0.1:11434`

<!-- Co-authored by GitHub Copilot <223556219+Copilot@users.noreply.github.com> -->
