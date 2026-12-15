#!/usr/bin/env python3
"""Run the frozen 133-row Phase 1 SFT Job on Hugging Face."""

# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "torch==2.11.0",
#     "torchvision==0.26.0",
#     "torchaudio==2.11.0",
#     "transformers==5.2.0",
#     "trl==0.22.2",
#     "unsloth==2026.12.8",
#     "unsloth_zoo==2026.12.6",
#     "datasets==4.6.0",
#     "huggingface_hub==1.33.0",
#     "tensorboard==2.22.0",
#     "torchcodec==0.7.0",
#     "torchao==0.18.0",
#     "triton==3.6.0",
# ]
# ///

from __future__ import annotations

import argparse
import hashlib
import os
import sys
from collections.abc import Iterable
from pathlib import Path
from typing import Protocol, Sequence, cast


DATASET_ID = "n1ywb-1/ucblogo-4b-phase1-v1"
DATASET_FILENAME = "hf-phase1-teacher-corpus-v1.jsonl"
BASE_MODEL = "unsloth/Qwen3.5-4B"
OUTPUT_REPO = "n1ywb-1/ucblogo-4b-phase1-v1-adapter"
BASE_MODEL_REVISION = "3764fa359b9082ea5a1e4a5e3ac3aaf6e9671636"
DATASET_SHA256 = (
    "04dd16c809633ac53ac1334d020afc057e694c7d3dd598284c8badadbe7a0e48"
)
EXPECTED_ROW_COUNT = 133


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse the Phase 1 training arguments."""
    parser = argparse.ArgumentParser(
        description="Run the frozen 133-row Qwen3.5-4B Phase 1 LoRA Job.",
    )
    parser.add_argument("--dataset", default=DATASET_ID)
    parser.add_argument("--dataset-sha256", default=DATASET_SHA256)
    parser.add_argument("--base-model", default=BASE_MODEL)
    parser.add_argument(
        "--base-model-revision",
        default=BASE_MODEL_REVISION,
    )
    parser.add_argument("--output-repo", default=OUTPUT_REPO)
    parser.add_argument("--max-seq-length", type=int, default=2048)
    parser.add_argument("--num-epochs", type=int, default=2)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--gradient-accumulation", type=int, default=4)
    parser.add_argument("--learning-rate", type=float, default=2e-4)
    parser.add_argument("--lora-r", type=int, default=16)
    parser.add_argument("--lora-alpha", type=int, default=16)
    parser.add_argument("--seed", type=int, default=3407)
    return parser.parse_args(argv)


def validate_phase1_dataset_rows(
    rows: Iterable[object],
) -> dict[str, int]:
    """Validate and count the frozen Phase 1 training dataset."""
    split_counts = {"seed": 0, "validation": 0}
    row_count = 0
    for row in rows:
        row_count += 1
        if not isinstance(row, dict):
            raise ValueError("Dataset row must be an object.")
        if row.get("prompt_profile") != "none":
            raise ValueError(
                "Dataset row is not marked prompt_profile=none."
            )
        split = row.get("split")
        if split not in split_counts:
            raise ValueError(
                "Held-out or unknown split found in Phase 1 dataset."
            )
        if row.get("verified") is not True:
            raise ValueError("Unverified dataset row found.")
        split_counts[str(split)] += 1
    if row_count != EXPECTED_ROW_COUNT:
        raise ValueError(
            f"Expected exactly {EXPECTED_ROW_COUNT} Phase 1 rows, "
            f"found {row_count}.",
        )
    if split_counts != {"seed": 47, "validation": 86}:
        raise ValueError(
            "Dataset split counts differ from the frozen Phase 1 corpus.",
        )
    return split_counts


class TextProcessingClass(Protocol):
    """Minimal tokenizer surface used before and during SFT."""

    def apply_chat_template(
        self,
        messages: object,
        **kwargs: object,
    ) -> object:
        """Render or tokenize one chat conversation."""


def select_text_processing_class(
    processing_class: object,
) -> TextProcessingClass:
    """Return the tokenizer nested in a multimodal processor, if present."""
    nested_tokenizer: object | None = getattr(
        processing_class,
        "tokenizer",
        None,
    )
    return cast(
        TextProcessingClass,
        nested_tokenizer or processing_class,
    )


def frozen_args() -> dict[str, object]:
    """Return the immutable Phase 1 argument contract."""
    return {
        "dataset": DATASET_ID,
        "dataset_sha256": DATASET_SHA256,
        "base_model": BASE_MODEL,
        "base_model_revision": BASE_MODEL_REVISION,
        "output_repo": OUTPUT_REPO,
        "max_seq_length": 2048,
        "num_epochs": 2,
        "batch_size": 1,
        "gradient_accumulation": 4,
        "learning_rate": 2e-4,
        "lora_r": 16,
        "lora_alpha": 16,
        "seed": 3407,
    }


def actual_args(args: argparse.Namespace) -> dict[str, object]:
    """Return parsed arguments in the contract's shape."""
    return {
        "dataset": args.dataset,
        "dataset_sha256": args.dataset_sha256,
        "base_model": args.base_model,
        "base_model_revision": args.base_model_revision,
        "output_repo": args.output_repo,
        "max_seq_length": args.max_seq_length,
        "num_epochs": args.num_epochs,
        "batch_size": args.batch_size,
        "gradient_accumulation": args.gradient_accumulation,
        "learning_rate": args.learning_rate,
        "lora_r": args.lora_r,
        "lora_alpha": args.lora_alpha,
        "seed": args.seed,
    }


def validate_args(args: argparse.Namespace) -> None:
    """Reject any argument that differs from the approved frozen package."""
    expected = frozen_args()
    received = actual_args(args)
    mismatches = [
        name
        for name, expected_value in expected.items()
        if received[name] != expected_value
    ]
    if mismatches:
        raise ValueError(
            "Phase 1 arguments differ from frozen invariants: "
            + ", ".join(mismatches)
        )


def main(argv: Sequence[str] | None = None) -> int:
    """Validate the dataset and run the Phase 1 training Job."""
    args = parse_args(argv)
    try:
        validate_args(args)
    except ValueError as exc:
        raise SystemExit(f"ERROR: {exc}") from exc
    try:
        import torch  # type: ignore[import-not-found]
        from datasets import load_dataset  # type: ignore[import-not-found]
        from huggingface_hub import (  # type: ignore[import-not-found]
            create_repo,
            hf_hub_download,
        )
        from trl import SFTConfig, SFTTrainer  # type: ignore[import-not-found]
        from unsloth import FastLanguageModel  # type: ignore[import-not-found]
    except ImportError as exc:
        print(
            f"ERROR: Missing Phase 1 training dependency: {exc}",
            file=sys.stderr,
        )
        return 1

    if not torch.cuda.is_available():
        print("ERROR: CUDA GPU is required for training.", file=sys.stderr)
        return 1
    if not torch.cuda.is_bf16_supported():
        print("ERROR: bf16 is required for this package.", file=sys.stderr)
        return 1
    token = os.environ.get("HF_TOKEN")
    if not token:
        print(
            "ERROR: HF_TOKEN must be provided as a Job secret.",
            file=sys.stderr,
        )
        return 1

    local_dataset = hf_hub_download(
        repo_id=args.dataset,
        repo_type="dataset",
        filename=DATASET_FILENAME,
        revision="main",
    )
    downloaded_sha256 = hashlib.sha256(
        Path(local_dataset).read_bytes(),
    ).hexdigest()
    if downloaded_sha256 != args.dataset_sha256:
        print(
            "ERROR: Downloaded dataset SHA-256 mismatch: "
            f"expected {args.dataset_sha256}, got {downloaded_sha256}.",
            file=sys.stderr,
        )
        return 1

    dataset = load_dataset(
        "json",
        data_files={"train": str(local_dataset)},
        split="train",
    )
    try:
        validate_phase1_dataset_rows(dataset)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.base_model,
        revision=args.base_model_revision,
        max_seq_length=args.max_seq_length,
        load_in_4bit=False,
        load_in_16bit=True,
    )
    text_processing_class = select_text_processing_class(tokenizer)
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
        """Convert one ShareGPT row to no-prompt training text."""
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
        text = text_processing_class.apply_chat_template(
            conversation,
            tokenize=False,
            add_generation_prompt=False,
        )
        if not isinstance(text, str):
            raise ValueError("Tokenizer did not produce text.")
        return {"text": text}

    formatted = dataset.map(format_row)
    output_dir = Path("/tmp/ucblogo-phase1-v1")
    output_dir.mkdir(parents=True, exist_ok=True)
    trainer = SFTTrainer(
        model=model,
        processing_class=text_processing_class,
        train_dataset=formatted,
        args=SFTConfig(
            output_dir=str(output_dir),
            per_device_train_batch_size=args.batch_size,
            gradient_accumulation_steps=args.gradient_accumulation,
            num_train_epochs=args.num_epochs,
            learning_rate=args.learning_rate,
            warmup_steps=1,
            logging_steps=1,
            dataset_text_field="text",
            max_length=args.max_seq_length,
            bf16=True,
            fp16=False,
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
    model.push_to_hub(args.output_repo, token=token)
    tokenizer.push_to_hub(args.output_repo, token=token)
    print(
        "SUCCESS: Pushed Phase 1 LoRA adapter to "
        f"https://huggingface.co/{args.output_repo}",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
