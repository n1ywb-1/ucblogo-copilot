# Local Code Agent Prompt Tuning Report

Date: 2026-12-14

Model: `hf.co/sylvester-francis/typescript-slm-1.5b-full:Q4_K_M`

## Scope

The measured suite contains eight tiny framework-independent tasks:

- Browser JavaScript Promise
- Browser JSON fetch
- Node.js CommonJS Promise
- DOM/ARIA toggle
- Web Component
- HTML/CSS fragment
- C++17 sum-even function
- Python flatten-once function

The benchmark used 2048 context tokens, 128 default output tokens, 256 output
tokens for HTML/CSS and Web Component tasks, temperature 0.05, top-p 0.9,
and the same Ollama API and CPU-only host.

## Results

| Variant | Passes | Pass rate | Median elapsed | Median generation throughput |
|---|---:|---:|---:|---:|
| Baseline | 5/8 | 62.5% | 9.82 s | 7.41 tok/s |
| Compact | 5/8 | 62.5% | 8.24 s | 7.80 tok/s |
| Minimal | 6/8 | 75.0% | 9.08 s | 5.41 tok/s |
| Family | 5/8 | 62.5% | 10.18 s | 7.13 tok/s |
| Hybrid | 8/8 | 100.0% | 9.77 s | 6.75 tok/s |

The final hybrid run passed every suite task. It used minimal prompts for
ordinary JavaScript, C++, and Web Component tasks, and dedicated HTML/CSS and
Python contracts for tasks that benefited from explicit output structure.

## Final Hybrid Per-Task Times

| Task | Elapsed | Tokens generated | Result |
|---|---:|---:|---|
| Browser wait | 5.06 s | 22 | Pass |
| Browser loadJSON | 7.79 s | 50 | Pass |
| Node wait | 4.03 s | 24 | Pass |
| DOM/ARIA | 7.17 s | 45 | Pass |
| Web Component | 12.68 s | 96 | Pass |
| HTML/CSS | 23.73 s | 173 | Pass |
| C++ sum-even | 9.94 s | 64 | Pass |
| Python flatten | 9.77 s | 70 | Pass |

## Default

Set the code-agent default prompt variant to `hybrid`. Explicit
`--prompt-variant` and `--prompt-profile` values remain available for
experiments and task-specific use.

The benchmark is noisy because CPU memory/load and already-loaded Ollama
models can change throughput. Report repeat rates with the same host state
before interpreting small differences.

<!-- Co-authored by GitHub Copilot. Scope: local code agent prompt tuning report. Active model and reasoning-effort setting unavailable. -->
