#!/usr/bin/env python3
"""Run the one-pass 28-row Phase 0 smoke training job on Hugging Face."""

# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "torch==2.8.0",
#     "torchvision",
#     "torchaudio==2.8.0",
#     "transformers==5.2.0",
#     "trl==0.22.2",
#     "unsloth",
#     "unsloth_zoo",
#     "datasets",
#     "huggingface_hub[hf_transfer]",
#     "tensorboard",
#     "torchcodec==0.7.0",
#     "torchao==0.16.0",
#     "xformers==0.0.32.post2",
#     "triton>=3.3.0",
# ]
# ///

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Sequence


DATASET_ID = "n1ywb-1/ucblogo-4b-phase0-smoke-v1"
BASE_MODEL = "unsloth/Qwen3.5-4B"
OUTPUT_REPO = "n1ywb-1/ucblogo-4b-phase0-smoke-v1-adapter"


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse the smoke-training arguments."""
    parser = argparse.ArgumentParser(
        description="Run one verified 28-row Qwen3.5-4B LoRA smoke job.",
    )
    parser.add_argument("--dataset", default=DATASET_ID)
    parser.add_argument("--base-model", default=BASE_MODEL)
    parser.add_argument("--output-repo", default=OUTPUT_REPO)
    parser.add_argument("--max-seq-length", type=int, default=2048)
    parser.add_argument("--num-epochs", type=int, default=1)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--gradient-accumulation", type=int, default=4)
    parser.add_argument("--learning-rate", type=float, default=2e-4)
    parser.add_argument("--lora-r", type=int, default=16)
    parser.add_argument("--lora-alpha", type=int, default=16)
    parser.add_argument("--seed", type=int, default=3407)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Validate dataset and run the first smoke training attempt."""
    args = parse_args(argv)
    try:
        import torch  # type: ignore[import-not-found]
        from datasets import load_dataset  # type: ignore[import-not-found]
        from huggingface_hub import create_repo  # type: ignore[import-not-found]
        from trl import SFTConfig, SFTTrainer  # type: ignore[import-not-found]
        from unsloth import FastLanguageModel  # type: ignore[import-not-found]
    except ImportError as exc:
        print(f"ERROR: Missing smoke-training dependency: {exc}", file=sys.stderr)
        return 1

    if not torch.cuda.is_available():
        print("ERROR: CUDA GPU is required for smoke training.", file=sys.stderr)
        return 1
    token = os.environ.get("HF_TOKEN")
    if not token:
        print("ERROR: HF_TOKEN must be provided as a Job secret.", file=sys.stderr)
        return 1

    dataset = load_dataset(args.dataset, split="train")
    if len(dataset) != 28:
        print(
            f"ERROR: Expected exactly 28 smoke rows, found {len(dataset)}.",
            file=sys.stderr,
        )
        return 1
    for row in dataset:
        if row.get("prompt_profile") != "none":
            print("ERROR: Dataset row is not marked prompt_profile=none.", file=sys.stderr)
            return 1
        if row.get("split") not in {"seed", "validation"}:
            print("ERROR: Held-out or unknown split found in smoke dataset.", file=sys.stderr)
            return 1
        if row.get("verified") is not True:
            print("ERROR: Unverified dataset row found.", file=sys.stderr)
            return 1

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.base_model,
        max_seq_length=args.max_seq_length,
        load_in_4bit=False,
        load_in_16bit=True,
    )
    model = FastLanguageModel.get_peft_model(
        model,
        r=args.lora_r,
        target_modules=[
            "q_proj",
            "k_proj",
            "v_proj",
            "o_proj",
            "gate_proj",
            "up_proj",
            "down_proj",
        ],
        lora_alpha=args.lora_alpha,
        lora_dropout=0,
        bias="none",
        use_gradient_checkpointing="unsloth",
        random_state=args.seed,
        max_seq_length=args.max_seq_length,
    )

    def format_row(row: dict[str, object]) -> dict[str, str]:
        """Convert one ShareGPT row to a no-prompt text prompt."""
        messages = row.get("messages")
        if not isinstance(messages, list):
            raise ValueError("Dataset row has invalid messages.")
        conversation: list[dict[str, str]] = []
        for message in messages:
            if not isinstance(message, dict):
                raise ValueError("Dataset row has invalid message.")
            role = message.get("from")
            value = message.get("value")
            if role not in {"human", "gpt"} or not isinstance(value, str):
                raise ValueError("Dataset row has invalid ShareGPT message.")
            conversation.append({
                "role": "user" if role == "human" else "assistant",
                "content": value,
            })
        text = tokenizer.apply_chat_template(
            conversation,
            tokenize=False,
            add_generation_prompt=False,
        )
        if not isinstance(text, str):
            raise ValueError("Tokenizer did not produce text.")
        return {"text": text}

    formatted = dataset.map(format_row)
    output_dir = Path("/tmp/ucblogo-phase0-smoke")
    output_dir.mkdir(parents=True, exist_ok=True)
    trainer = SFTTrainer(
        model=model,
        processing_class=tokenizer,
        train_dataset=formatted,
        dataset_text_field="text",
        max_seq_length=args.max_seq_length,
        args=SFTConfig(
            output_dir=str(output_dir),
            per_device_train_batch_size=args.batch_size,
            gradient_accumulation_steps=args.gradient_accumulation,
            num_train_epochs=args.num_epochs,
            learning_rate=args.learning_rate,
            warmup_steps=1,
            logging_steps=1,
            bf16=torch.cuda.is_bf16_supported(),
            fp16=not torch.cuda.is_bf16_supported(),
            optim="adamw_8bit",
            seed=args.seed,
            save_strategy="no",
            report_to=[],
        ),
    )
    trainer.train()
    create_repo(
        args.output_repo,
        repo_type="model",
        private=False,
        exist_ok=True,
        token=token,
    )
    model.push_to_hub(
        args.output_repo,
        token=token,
    )
    tokenizer.push_to_hub(
        args.output_repo,
        token=token,
    )
    print(
        f"SUCCESS: Pushed smoke LoRA adapter to "
        f"https://huggingface.co/{args.output_repo}",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
