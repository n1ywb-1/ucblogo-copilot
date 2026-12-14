---
name: local-code-agent
description: "Generate small code changes with the repository's local Ollama code-agent CLI. Use for framework-independent JavaScript, TypeScript, HTML, CSS, C, C++, Python, and shell snippets."
argument-hint: "Describe the code task, target language, and runtime."
---

# Local Code Agent

Use the local code-generation CLI when the task is small, repetitive, or
bounded and can benefit from local Ollama inference instead of Copilot cloud
tokens.

Run it from the repository root:

```sh
python3 scripts/code-agent.py "Write a browser ES-module wait function."
```

For the best results, specify the target language and runtime:

```sh
python3 scripts/code-agent.py \
  --language JavaScript \
  --runtime Browser \
  "Write an async loadJson function that checks response.ok."
```

For longer prompts, use a prompt file:

```sh
python3 scripts/code-agent.py \
  --prompt-file /absolute/path/task.txt \
  --language TypeScript \
  --runtime Browser
```

By default, the CLI requests source code only and strips one surrounding
Markdown fence. It does not execute generated code, write files, or run shell
commands. Treat generated code as untrusted output and validate it in tests
before editing or applying it.

The default prompt variant is `hybrid`: minimal prompts for ordinary tasks,
with an HTML/CSS-specific fragment contract. Override it only for an
experiment or a known task-specific need.

Use `--raw` only for protocol diagnosis. Do not feed raw unfiltered output
automatically into source files or shell execution.

Use another model only with `--model <exact-ollama-tag>`. Keep loopback Ollama
as the default; do not enable network access or credentials as part of code
generation.

For prompt tuning, use:

```sh
python3 scripts/tunecodeagent.py --variant compact
python3 scripts/tunecodeagent.py --variant all
```

Examples:

- JavaScript browser: `--language JavaScript --runtime Browser`
- Node.js: `--language JavaScript --runtime Node.js`
- Web Component: `--language JavaScript --runtime WebComponent`
- TypeScript: `--language TypeScript --runtime Browser`
- C++: `--language C++ --runtime C++17`
- Python: `--language Python --runtime CPython`

Prompt profiles are available for task-family routing:

- `browser-esm`
- `dom-aria`
- `node-cjs`
- `web-component`
- `html-css`
- `cpp`
- `python`

The CLI is an MVP. It does not execute tools, preserve conversation history,
apply patches, or verify generated code. Copilot should treat its stdout as a
draft and run the narrowest relevant syntax or behavior check.

<!-- Co-authored by GitHub Copilot. Scope: local code agent skill. Active model and reasoning-effort setting unavailable. -->
