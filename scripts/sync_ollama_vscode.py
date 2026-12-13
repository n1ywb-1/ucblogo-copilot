#!/usr/bin/env python3
import json
import shutil
import urllib.request
from pathlib import Path

PROVIDER_NAME = "Whip The Ollama"

SERVERS = {
    "Box-1": "http://localhost:11434",
    "Box-2": "http://192.168.1.172:11434",
}

CONFIG_PATH = Path.home() / ".config/Code/User/chatLanguageModels.json"


def friendly_name(box: str, tag: str) -> str:
    # Turn "hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL" -> "Box-1 - Qwen3.5-35B-A3B (UD-Q3_K_XL)"
    clean = tag.split("/")[-1]
    if ":" in clean:
        base, quant = clean.split(":", 1)
        base = base.replace("-GGUF", "").replace("-gguf", "")
        return f"{box} - {base} ({quant})"
    return f"{box} - {clean}"


def fetch_models(box: str, base_url: str) -> list[dict]:
    with urllib.request.urlopen(f"{base_url}/api/tags", timeout=5) as resp:
        data = json.load(resp)

    models = []
    for m in data.get("models", []):
        tag = m["name"]
        if "embed" in tag.lower():
            continue
        models.append({
            "id": tag,
            "name": friendly_name(box, tag),
            "url": f"{base_url}/v1/chat/completions",
            "toolCalling": True,
            "vision": False,
            "maxInputTokens": 32768,
            "maxOutputTokens": 8192,
        })
    return models


def main():
    if not CONFIG_PATH.exists():
        raise SystemExit(f"Config not found: {CONFIG_PATH}")

    shutil.copy2(CONFIG_PATH, CONFIG_PATH.with_suffix(".json.bak"))
    entries = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

    # Remove standalone Box-1 / Box-2 groups from earlier test runs
    entries = [
        e for e in entries
        if not (isinstance(e, dict) and e.get("name") in SERVERS)
    ]

    all_models = []
    for box, url in SERVERS.items():
        try:
            fetched = fetch_models(box, url)
            all_models.extend(fetched)
            print(f"Synced {len(fetched)} models from {box} ({url})")
        except Exception as exc:
            print(f"Warning: could not reach {box} ({url}): {exc}")

    target = next(
        (e for e in entries if isinstance(e, dict) and e.get("name") == PROVIDER_NAME),
        None,
    )

    if target is None:
        raise SystemExit(
            f'Provider "{PROVIDER_NAME}" not found in {CONFIG_PATH}. '
            "Create it first via Chat: Manage Language Models -> Custom Endpoint."
        )

    # Inject models while keeping existing apiKey (${input:chat.lm.secret...}) intact
    target["models"] = all_models

    CONFIG_PATH.write_text(
        json.dumps(entries, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f'Updated "{PROVIDER_NAME}" with {len(all_models)} models in {CONFIG_PATH}')


if __name__ == "__main__":
    main()

