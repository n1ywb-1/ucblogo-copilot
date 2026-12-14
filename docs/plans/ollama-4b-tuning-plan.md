# Ollama 4B Hardware Tuning Plan

## Scope

Tune only `hf.co/unsloth/Qwen3.5-4B-GGUF:UD-Q4_K_XL` for this
cycle. Use `/api/generate` with the exact prompt `print hello world`
through the existing Logo agent.

Do not modify [scripts/logo-agent.py](/home/jeff/ucblogo-copilot/scripts/logo-agent.py)
unless measured evidence proves that the agent cannot express or record a
required Ollama setting. Do not edit
[scripts/bootstrap_ollama.py](/home/jeff/ucblogo-copilot/scripts/bootstrap_ollama.py)
as part of this experiment.

The baseline runs upstream-master UCBLogo in native terminal mode, detached at
`003cc461d29195cf6b529d4a68e34ee171c25830`, with wx and objects disabled.
The Logo agent uses `--no-persistent-logo` for each run so the PTY process
path is not part of the Ollama benchmark.

## Hardware Baseline

The machine is CPU-only with an Intel i7-10510U, 8 logical processors,
4 physical cores, 8 MiB L3 cache, 39 GiB RAM, and no NVIDIA GPU.
The Ollama service currently sets:

- `OLLAMA_CONTEXT_LENGTH=32768`
- `OLLAMA_KEEP_ALIVE=-1`
- `OLLAMA_FLASH_ATTENTION=1`
- `OLLAMA_KV_CACHE_TYPE=q8_0`
- HTTP host `127.0.0.1:11434`

## Baseline Driver

The separate `scripts/tune_ollama_logo.py` driver will:

1. Snapshot hardware, Ollama version, service environment, systemd override,
   model Modelfile, and loaded-model state.
2. Unload every currently loaded model before starting.
3. Run the existing Logo agent with:
   `--ollama-api generate --verbosity source --prompt "print hello world"`.
4. Keep Logo-agent sampling and execution settings fixed.
5. Repeat a small fixed run count.
6. Verify `ollama ps` and unload the 4B model after each run.
7. Reuse existing Logo-agent chat and trajectory logs.
8. Append only tuning-specific hardware, configuration, model-load, and
   backup/recovery evidence to a JSONL tuning ledger.

## Baseline Metrics

- Wall time and Logo-agent process duration.
- Ollama load, prompt evaluation, generation, and total durations.
- Prompt/output token counts and tokens per second.
- `done` and `done_reason`.
- Logo execution status and exact output.
- Memory availability before and after.
- Loaded context, processor type, model size, and unload/reload behavior.

No Ollama setting or model setting will change before the 4B baseline is
presented for review.

## Post-Training Data Contract

The tuning ledger is append-only JSONL with a stable `schema_version`.
Every record identifies the run, model, prompt, Ollama and Logo sampling
settings, hardware/configuration fingerprints, loaded-model state, timestamps,
process result, and paths to the existing Logo-agent chat and trajectory
logs. Responses, Ollama token counters, Logo outcomes, and retry evidence stay
in those existing agent-owned logs rather than being duplicated in the tuning
ledger.

The ledger and agent logs use explicit IDs and relative/absolute paths that
remain linkable after the run directory is moved or archived. The JSON
structure is intended to serve both as benchmark evidence and as future
post-training data: prompt, response/oracle, execution outcome, configuration,
hardware, and resource timing are separable and machine-readable.

## Optimization Gate

Tune one dimension at a time only after baseline review:

- service context size;
- KV cache type;
- flash attention;
- CPU thread count;
- keep-alive;
- request `num_ctx` and `num_predict`;
- model-local settings only where a Modelfile or derived model is appropriate.

Each candidate requires a snapshot, backup, diff, matched run set, and
comparison to the prior candidate. No change will be made by assumption.

No discrete GPU or CUDA/ROCm acceleration is configured or assumed for this
CPU-only host. Integrated Intel graphics will not be enabled without
hardware-driver evidence.

## Validation

- Unit tests for model sequencing and ledger behavior.
- Strict `mypy` for changed Python files.
- Dry-run execution that proves unload/load sequencing and logging without
  making service changes.
- Three real 4B baseline runs with `ollama ps` verification.
- User review before the first optimization setting is changed.
