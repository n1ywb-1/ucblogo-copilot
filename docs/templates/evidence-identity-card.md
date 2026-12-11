# Evidence Identity Card

```text
Evidence Identity Card
- Repository identity (exact owner/name):
- Worktree path (exact):
- Branch (exact):
- Host HEAD (exact):
- Host HEAD gitlink:
- Index gitlink:
- Submodule HEAD:
- Exact artifact or commit/hash:
- Target scope (exact files/hunks/stage):
- Target revision (exact SHA or hash):
- Commands/results:
- Checker/role:
- Verdict: PASS / FAIL / BLOCKED / N/A
- Approval state:
- Linked NCR or N/A:
- Timestamp (UTC or named timezone):
- Supersedes:
```

## Required host identity

- Repository exact owner/name
- Worktree exact absolute path
- Host branch or detached-HEAD state
- Host HEAD exact 40-character SHA
- Host porcelain status and dirty state
- Host HEAD gitlink for `ucblogo-code`
- Host index gitlink for `ucblogo-code`
- Submodule presence
- Submodule branch or detached-HEAD state
- Submodule HEAD exact 40-character SHA
- Submodule porcelain status and dirty state
- Submodule relation to the applicable host gitlink

## Required target identity

- Task ID and stage
- Target scope
- Checker/role
- Exact artifact paths
- Artifact regular-file status
- Artifact size in bytes
- Artifact SHA-256 over bytes
- Approval state
- Linked NCR or `N/A`
- UTC capture timestamp
- Superseding result or `None`

## Build/runtime fields

Required only when applicable:

- Exact configure invocation
- Build directory
- Config evidence paths and SHA-256 values
- Binary path, regular-file status, executable state, size, and SHA-256
- Report source paths and SHA-256 values
- Report paths and SHA-256 values

## Verdict semantics

- PASS: complete exact clean/matching applicable host, submodule, gitlink,
  artifact, configure, binary, and report identity.
- FAIL: a behavior disagreement against an otherwise complete exact capture.
- BLOCKED: missing or ambiguous tool/repository/submodule, dirty or mismatched
  identity, stale target or artifact, malformed timestamp, missing required
  evidence, or unresolved approval.
- N/A: an explicitly reasoned non-applicable field or check.

No stale PASS survives a changed target or revision. Add a correction that
names the prior result; do not rewrite historical evidence.
