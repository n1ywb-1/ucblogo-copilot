---
name: local-code-agent
description: "Generate and evaluate small snippets with the repository's local Ollama code-agent CLI. Use for measured JavaScript, TypeScript, DOM, Web Component, HTML/CSS, C++, and Python tasks; use C and shell generation experimentally with telemetry."
argument-hint: "Describe the code task, target language, and runtime."
---

# Local Code Agent

Use the local code-generation CLI when the task is small, repetitive, or
bounded and can benefit from local Ollama inference instead of Copilot cloud
tokens. The current default model is strongest and best measured for small
JavaScript, TypeScript, DOM, Web Component, HTML/CSS, C++, and Python tasks.
Treat C, shell, and other language use as experimental until enough local
telemetry establishes a reliable task family.

Before use, verify that loopback Ollama is running and the exact configured
model is installed. If Ollama or the model is unavailable, report the failure;
do not silently fall back to a cloud model, network endpoint, or different
local model.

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
or with the narrowest relevant syntax and behavior checks before editing or
applying it.

The default prompt variant is `hybrid`: minimal prompts for ordinary tasks,
with dedicated HTML/CSS and Python contracts. Override it only for an
experiment or a known task-specific need.

Use `--raw` only for protocol diagnosis. Do not feed raw unfiltered output
automatically into source files or shell execution.

Use another model only with `--model <exact-ollama-tag>`. Use only the default
loopback Ollama endpoint. Do not pass a non-loopback `--ollama-url`, enable
network access, configure credentials, or send secrets and sensitive repository
content as generation input. The accepted `--ollama-url` option is an
implementation capability, not authorization to use a remote endpoint.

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

For an explicit task-family contract, pass a prompt profile:

```sh
python3 scripts/code-agent.py \
  --prompt-profile python \
  --language Python \
  --runtime CPython \
  "Write a function that flattens a list by one level."
```

Available profiles are:

- `browser-esm`
- `dom-aria`
- `node-cjs`
- `web-component`
- `html-css`
- `cpp`
- `python`
- `generic`

An explicit profile supplies the task contract and takes precedence over
automatic `hybrid` routing. Use `auto` for normal routing. Use `generic` only
when no dedicated family contract fits and record the experiment.

After every generation attempt, collect a compact local telemetry record in
the current task notes or an approved repository-local telemetry ledger.
Record the timestamp, language, runtime, prompt variant, prompt profile, exact
model tag, input and output lengths or token counts when available, elapsed
time, syntax-check result, behavior-check result, whether the output was
applied, and a short failure category or validation note. Do not record raw
prompts, raw source, credentials, personal data, or sensitive code in
telemetry. Use these records to separate supported task families from
experimental failures and to guide prompt, profile, and model tuning.

The CLI is an MVP. It does not execute tools, preserve conversation history,
apply patches, or verify generated code. Copilot should treat its stdout as a
draft and run the narrowest relevant syntax or behavior check.

<!-- Co-authored by GitHub Copilot. Scope: local code agent skill. Active model
and reasoning-effort setting unavailable. Elapsed time: 1m 6s at the final
QA check, measured from 2026-12-14T12:47:05-05:00. Energy (kWh) and CO2:
unavailable; no measured data or defensible estimation inputs available. -->
