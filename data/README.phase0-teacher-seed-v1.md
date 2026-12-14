---
configs:
  - config_name: default
    data_files:
      - hf-phase0-teacher-seed-v1.jsonl
task_categories:
  - text-generation
language:
  - en
tags:
  - ucblogo
  - sft
  - smoke-test
---

# UCBLogo Phase 0 Teacher Seed Smoke Dataset

This is a 28-row public smoke dataset for an experimental Qwen3.5-4B
supervised fine-tuning run. It is not a production training corpus.

## Purpose

The rows are verified UCBLogo instruction/assistant examples. The source
teacher was `hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL`, running locally
with Ollama thinking disabled and the full teacher profile. Each accepted row
also matched its executable stdout oracle in native UCBLogo.

## Split

- 16 seed rows
- 12 validation rows
- 0 held-out rows

The 12 held-out prompts from the frozen calibration suite are deliberately
excluded.

## Format

Each JSONL row contains:

- `messages`: ChatML-style `role`/`content` pairs
- `prompt_profile: "none"`: no system prompt was used for the target profile
- `source: "teacher"`
- `verified: true`
- stable prompt metadata

## Provenance

- Suite: `phase0-calibration-v1`
- Suite SHA-256:
  `339358cc4f1d154d5ad81f680bd9bcddb986c79144305d7a529b7f87dc646cdb`
- Corpus SHA-256:
  `a402de79a3f023fa67e95e307c13bb8375d04ed3c07c4d5e0dbef3994550dfe3`
- Calibration manifest:
  `data/phase0-teacher-seed-v1-manifest.json`

## Baseline

The starting 4B no-prompt baseline matched 6/40 prompts. The protocol-only
minimal-prompt baseline matched 8/40. The 35B teacher matched 40/40.

## License And Safety

Verify model and dataset license requirements before redistribution or
derivative publication. Do not enable dangerous UCBLogo primitives.
