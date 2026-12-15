---
configs:
  - config_name: default
    data_files:
      - hf-phase1-teacher-corpus-v1.jsonl
task_categories:
  - text-generation
language:
  - en
tags:
  - ucblogo
  - sft
  - phase1
---

# UCBLogo Phase 1 Teacher Corpus

This is a 133-row public supervised fine-tuning dataset for experimental
Qwen3.5-4B UCBLogo post-training. It is distinct from the 28-row Phase 0
smoke dataset.

## Purpose

Every accepted row executed successfully in native UCBLogo and matched its
expected stdout oracle. The 35B teacher ran locally with Ollama thinking
disabled and the full teacher profile.

## Split

- 47 seed rows
- 86 validation rows
- 0 held-out rows

The 12 prompts in the frozen Phase 0 held-out suite are excluded.

## Identity

- Suite: `phase1-corpus-inventory-v1`
- Corpus: `phase1-teacher-corpus-v1`
- Teacher: `hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL`
- Dataset file: `hf-phase1-teacher-corpus-v1.jsonl`
- Dataset SHA-256:
  `04dd16c809633ac53ac1334d020afc057e694c7d3dd598284c8badadbe7a0e48`
- Accepted corpus SHA-256:
  `dfb68655be21ce78b5e98735cd099f72baa78eb0cd3005565de8386a6832f732`

## Human Review

Two Markdown-fenced teacher responses were replaced under Jeff Laughlin's
repair authority and re-executed in native UCBLogo. Brian Harvey's broader
curriculum review is pending; later review may produce a distinct corpus
revision rather than silently changing this dataset.

## Format

Each JSONL row contains:

- ShareGPT-style `messages`;
- `prompt_profile: "none"`;
- `source: "teacher"`;
- `verified: true`;
- stable prompt, split, difficulty, tag, and provenance metadata.

## Training Boundary

The cloud Job produces a raw PEFT LoRA adapter only. GGUF conversion, merge,
quantization, Ollama import, and evaluation run locally after the Job.
