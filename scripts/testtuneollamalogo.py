#!/usr/bin/env python3
"""Tests for the Ollama 4B Logo-agent tuning driver."""

from __future__ import annotations

import importlib.util
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Callable, cast
from unittest.mock import MagicMock, patch


SCRIPT = Path(__file__).with_name("tune_ollama_logo.py")
module_spec = importlib.util.spec_from_file_location(
    "tune_ollama_logo_test_module",
    str(SCRIPT),
)
if module_spec is None or module_spec.loader is None:
    raise RuntimeError("Could not load tune_ollama_logo.py for tests.")
module = importlib.util.module_from_spec(module_spec)
sys.modules[module_spec.name] = module
module_spec.loader.exec_module(module)
namespace = module.__dict__

TuningConfig = namespace["TuningConfig"]
MODEL = cast(str, namespace["MODEL"])
normalize_ollama_url = cast(
    Callable[[str], str],
    namespace["normalize_ollama_url"],
)
parse_args = cast(
    Callable[..., object],
    namespace["parse_args"],
)
fetch_loaded_models = cast(
    Callable[[str], list[dict[str, object]]],
    namespace["fetch_loaded_models"],
)
build_agent_command = cast(
    Callable[..., tuple[list[str], Path, Path]],
    namespace["build_agent_command"],
)
run_baseline = cast(
    Callable[[object], Path],
    namespace["run_baseline"],
)
create_thread_variant = cast(
    Callable[[object, Path], str],
    namespace["create_thread_variant"],
)
write_summary = cast(
    Callable[[Path, object], Path],
    namespace["write_summary"],
)
write_context_chart = cast(
    Callable[[Path, list[dict[str, object]]], tuple[Path, Path]],
    namespace["write_context_chart"],
)
resolve_tuning_request_settings = cast(
    Callable[..., tuple[float, float, int, int]],
    namespace["resolve_tuning_request_settings"],
)


class TuneOllamaLogoTests(unittest.TestCase):
    """Exercise host snapshots and single-model baseline sequencing."""

    def test_normalizes_ollama_host(self) -> None:
        """Normalize HTTP hosts and reject credentials or queries."""
        self.assertEqual(
            normalize_ollama_url("http://127.0.0.1:11434/"),
            "http://127.0.0.1:11434",
        )
        with self.assertRaises(ValueError):
            normalize_ollama_url("ftp://127.0.0.1:11434")
        with self.assertRaises(ValueError):
            normalize_ollama_url("http://user@127.0.0.1:11434")
        with self.assertRaises(ValueError):
            normalize_ollama_url("http://127.0.0.1:11434/api/ps")

    def test_parse_args_fixed_to_default_4b_scope(self) -> None:
        """Keep three fixed baseline runs and the 4B model by default."""
        config = parse_args([])
        model = cast(str, getattr(config, "model"))
        runs = cast(int, getattr(config, "runs"))
        prompt = cast(str, getattr(config, "prompt"))
        dry_run = cast(bool, getattr(config, "dry_run"))
        num_ctx = cast(int, getattr(config, "num_ctx"))
        self.assertEqual(model, MODEL)
        self.assertEqual(runs, 3)
        self.assertEqual(prompt, "print hello world")
        self.assertFalse(dry_run)
        self.assertEqual(num_ctx, 4096)

    def test_parse_args_rejects_invalid_run_count(self) -> None:
        """Reject non-positive run counts."""
        with self.assertRaises(SystemExit):
            parse_args(["--runs", "0"])

    def test_parse_args_accepts_context_sweep(self) -> None:
        """Enable the fixed 1K through 32K matched sweep."""
        config = parse_args(["--context-sweep"])
        context_sweep = cast(
            bool,
            getattr(config, "context_sweep"),
        )
        self.assertTrue(context_sweep)

    def test_parse_args_loads_complete_run_config(self) -> None:
        """Load future tuning settings from one reusable JSON artifact."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory)
            prompts_path = directory / "prompts.jsonl"
            prompts_path.write_text(
                '{"prompt":"print hello world"}\n',
                encoding="utf-8",
            )
            run_config_path = directory / "run-config.json"
            run_config_path.write_text(
                json.dumps({
                    "schema_version": 1,
                    "run_name": "top-p-1.00",
                    "prompts_file": prompts_path.name,
                    "runs": 1,
                    "output_root": ".",
                    "temperature": 0.05,
                    "top_p": 1.0,
                    "num_ctx": 4096,
                    "num_predict": 512,
                    "dataset_tag": "top-p-tuning",
                    "agent_version": "commit-under-test",
                }),
                encoding="utf-8",
            )

            config = parse_args(["--run-config", str(run_config_path)])

            self.assertEqual(
                cast(str | None, getattr(config, "run_name")),
                "top-p-1.00",
            )
            self.assertEqual(
                cast(Path | None, getattr(config, "prompts_file")),
                prompts_path.resolve(),
            )
            self.assertEqual(cast(float, getattr(config, "top_p")), 1.0)
            self.assertEqual(
                cast(Path, getattr(config, "output_root")),
                directory.resolve(),
            )
            self.assertEqual(
                cast(Path | None, getattr(config, "run_config_path")),
                run_config_path.resolve(),
            )
            self.assertEqual(
                cast(
                    dict[str, object],
                    getattr(config, "explicit_overrides"),
                ),
                {
                    "temperature": 0.05,
                    "top_p": 1.0,
                    "num_ctx": 4096,
                    "num_predict": 512,
                },
            )

    def test_parse_args_rejects_nonfinite_run_config_number(self) -> None:
        """Reject non-finite JSON sampling values before a model run."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            run_config_path = Path(temporary_directory) / "run-config.json"
            run_config_path.write_text(
                '{"schema_version":1,"run_name":"invalid","top_p":NaN}\n',
                encoding="utf-8",
            )

            with self.assertRaises(SystemExit):
                parse_args(["--run-config", str(run_config_path)])

    def test_request_settings_use_config_and_explicit_override(self) -> None:
        """Load 4B request defaults and permit explicit run values."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            config_path = Path(temporary_directory) / "ollama.json"
            config_path.write_text(
                json.dumps({
                    "default": {
                        "temperature": 0.05,
                        "top_p": 0.9,
                        "num_ctx": 8192,
                        "num_predict": 512,
                    },
                    "models": {
                        MODEL: {
                            "temperature": 0.05,
                            "top_p": 0.9,
                            "num_ctx": 4096,
                            "num_predict": 512,
                        },
                    },
                }),
                encoding="utf-8",
            )
            settings = resolve_tuning_request_settings(
                MODEL,
                MODEL,
                None,
                None,
                None,
                None,
                config_path,
            )
            override_settings = resolve_tuning_request_settings(
                MODEL,
                MODEL,
                0.2,
                0.8,
                2048,
                256,
                config_path,
            )

        self.assertEqual(settings, (0.05, 0.9, 4096, 512))
        self.assertEqual(override_settings, (0.2, 0.8, 2048, 256))

    def test_parse_args_accepts_four_thread_variant(self) -> None:
        """Derive the 4-thread model name from hardware direction."""
        config = parse_args(["--num-thread", "4"])
        model = cast(str, getattr(config, "model"))
        num_thread = cast(int | None, getattr(config, "num_thread"))
        self.assertEqual(model, "ucblogo-4b-t4")
        self.assertEqual(num_thread, 4)

    def test_create_thread_variant_writes_modelfile(self) -> None:
        """Create a one-change derived Ollama model from the 4B base."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            modelfile = Path(temporary_directory) / "Modelfile"
            config = TuningConfig(
                model="ucblogo-4b-t4",
                base_model=MODEL,
                num_thread=4,
                prompt="print hello world",
                runs=3,
                ollama_url="http://127.0.0.1:11434",
                output_root=Path(temporary_directory),
                dry_run=False,
                context_sweep=False,
                model_config_path=Path("/tmp/ollama.json"),
                summarize_run=None,
                agent_path=Path("/tmp/logo-agent.py"),
                temperature=0.05,
                top_p=0.9,
                num_ctx=8192,
                num_predict=512,
            )
            with patch.object(
                module,
                "run_command",
                return_value=subprocess.CompletedProcess(
                    args=[],
                    returncode=0,
                    stdout="",
                    stderr="",
                ),
            ) as mock_run:
                modelfile_text = create_thread_variant(
                    config,
                    modelfile,
                )

        self.assertIn(f"FROM {MODEL}", modelfile_text)
        self.assertIn("PARAMETER num_thread 4", modelfile_text)
        args = mock_run.call_args.args[0]
        self.assertIn("ucblogo-4b-t4", args)

    def test_fetch_loaded_models_uses_api_ps(self) -> None:
        """Decode `/api/ps` model records."""
        response = MagicMock()
        response.read.return_value = json.dumps(
            {
                "models": [
                    {
                        "name": "model-a",
                        "size": 100,
                        "context_length": 8192,
                    }
                ]
            }
        ).encode("utf-8")
        response_context = MagicMock()
        response_context.__enter__.return_value = response

        with patch.object(
            module.urllib.request,
            "urlopen",
            return_value=response_context,
        ) as mock_urlopen:
            models = fetch_loaded_models("http://127.0.0.1:11434")

        self.assertEqual(models[0]["name"], "model-a")
        args = mock_urlopen.call_args.args
        self.assertTrue(args[0].full_url.endswith("/api/ps"))

    def test_build_agent_command_uses_generate_and_fixed_prompt(self) -> None:
        """Preserve the exact endpoint, mode, and prompt contract."""
        config = TuningConfig(
            model=MODEL,
            base_model=MODEL,
            num_thread=None,
            prompt="print hello world",
            runs=3,
            ollama_url="http://127.0.0.1:11434",
            output_root=Path("/tmp/tuning"),
            dry_run=False,
            context_sweep=False,
            model_config_path=Path("/tmp/ollama.json"),
            summarize_run=None,
            agent_path=Path("/tmp/logo-agent.py"),
            temperature=0.05,
            top_p=0.9,
            num_ctx=8192,
            num_predict=512,
        )
        command, trajectory, chat_directory = build_agent_command(
            config,
            Path("/tmp/tuning-run"),
            2,
        )
        self.assertIn("--ollama-api", command)
        api_index = command.index("--ollama-api")
        self.assertEqual(command[api_index + 1], "generate")
        self.assertIn("--no-persistent-logo", command)
        prompt_index = command.index("--prompt")
        self.assertEqual(command[prompt_index + 1], "print hello world")
        self.assertTrue(str(trajectory).endswith("run-002.jsonl"))
        self.assertTrue(str(chat_directory).endswith("chats"))

    def test_build_agent_command_supports_prompt_suite_config(self) -> None:
        """Use suite, binary, and artifact paths from a run config."""
        config = TuningConfig(
            model=MODEL,
            base_model=MODEL,
            num_thread=None,
            prompt="Prompt suite: prompts.jsonl",
            runs=1,
            ollama_url="http://127.0.0.1:11434",
            output_root=Path("/tmp/tuning"),
            dry_run=True,
            context_sweep=False,
            model_config_path=Path("/tmp/ollama.json"),
            summarize_run=None,
            agent_path=Path("/tmp/logo-agent.py"),
            temperature=0.05,
            top_p=1.0,
            num_ctx=4096,
            num_predict=512,
            prompts_file=Path("/tmp/prompts.jsonl"),
            logo_binary=Path("/tmp/ucblogo"),
            dataset_tag="top-p-tuning",
            agent_version="candidate-commit",
        )

        command, _trajectory, _chat_directory = build_agent_command(
            config,
            Path("/tmp/tuning-run"),
            1,
        )

        self.assertIn("--prompts-file", command)
        self.assertNotIn("--prompt", command)
        self.assertIn("/tmp/prompts.jsonl", command)
        self.assertIn("--logo-bin", command)
        self.assertIn("/tmp/ucblogo", command)
        self.assertEqual(
            command[command.index("--dataset-tag") + 1],
            "top-p-tuning",
        )
        self.assertEqual(
            command[command.index("--agent-version") + 1],
            "candidate-commit",
        )

    def test_context_chart_writes_csv_and_svg(self) -> None:
        """Write a machine-readable and visual context comparison."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            sweep_directory = Path(temporary_directory)
            summaries = [
                {
                    "num_ctx": 1024,
                    "runs": 5,
                    "successes": 5,
                    "mean_wall_seconds": 40.0,
                    "median_wall_seconds": 40.0,
                    "min_wall_seconds": 39.0,
                    "max_wall_seconds": 41.0,
                    "wall_seconds": [39.0, 40.0, 40.0, 40.0, 41.0],
                    "run_directory": "/tmp/context-1024",
                },
            ]
            csv_path, svg_path = write_context_chart(
                sweep_directory,
                summaries,
            )
            csv_text = csv_path.read_text(encoding="utf-8")
            svg_text = svg_path.read_text(encoding="utf-8")

        self.assertIn("num_ctx,runs,successes", csv_text)
        self.assertIn("1024,5,5", csv_text)
        self.assertIn("<svg", svg_text)
        self.assertIn("1K", svg_text)

    def test_dry_run_creates_ledger_and_no_agent_runs(self) -> None:
        """Create evidence paths and plan each run without executing models."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            config = TuningConfig(
                model=MODEL,
                base_model=MODEL,
                num_thread=None,
                prompt="print hello world",
                runs=2,
                ollama_url="http://127.0.0.1:11434",
                output_root=Path(temporary_directory),
                dry_run=True,
                context_sweep=False,
                model_config_path=Path("/tmp/ollama.json"),
                summarize_run=None,
                agent_path=Path("/tmp/logo-agent.py"),
                temperature=0.05,
                top_p=0.9,
                num_ctx=8192,
                num_predict=512,
            )
            with (
                patch.object(
                    module,
                    "snapshot_hardware",
                    return_value={"cpu": "test"},
                ),
                patch.object(
                    module,
                    "snapshot_ollama",
                    return_value={"version": "test"},
                ),
                patch.object(
                    module,
                    "run_command",
                    return_value=subprocess.CompletedProcess(
                        args=[],
                        returncode=0,
                        stdout="",
                        stderr="",
                    ),
                ),
            ):
                run_directory = run_baseline(config)

            ledger = run_directory / "tuning-ledger.jsonl"
            self.assertTrue(ledger.is_file())
            lines = ledger.read_text(encoding="utf-8").splitlines()
            records = [json.loads(line) for line in lines]
            events = [record["event"] for record in records]
            self.assertIn("tuning_started", events)
            self.assertIn("planned_run", events)
            self.assertEqual(events.count("planned_run"), 2)
            self.assertIn("summary_created", events)
            composed_path = run_directory / "composed-model-config.json"
            self.assertTrue(composed_path.is_file())

    def test_dry_run_preserves_run_config_artifact(self) -> None:
        """Persist the source manifest and fingerprint with the run."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory)
            prompts_path = directory / "prompts.jsonl"
            prompts_path.write_text(
                '{"prompt":"print hello world"}\n',
                encoding="utf-8",
            )
            source_config = directory / "source-run-config.json"
            source_config.write_text(
                json.dumps({
                    "schema_version": 1,
                    "run_name": "configured-dry-run",
                    "prompts_file": prompts_path.name,
                    "output_root": ".",
                    "dry_run": True,
                }, indent=2) + "\n",
                encoding="utf-8",
            )
            config = parse_args(["--run-config", str(source_config)])
            with (
                patch.object(
                    module,
                    "snapshot_hardware",
                    return_value={"cpu": "test"},
                ),
                patch.object(
                    module,
                    "snapshot_ollama",
                    return_value={"version": "test"},
                ),
            ):
                run_directory = run_baseline(config)

            artifact = run_directory / "run-config.json"
            self.assertEqual(
                artifact.read_bytes(),
                source_config.read_bytes(),
            )
            ledger_record = json.loads(
                (run_directory / "tuning-ledger.jsonl")
                .read_text(encoding="utf-8")
                .splitlines()[0]
            )
            self.assertEqual(
                ledger_record["run_config_artifact_path"],
                str(artifact),
            )
            self.assertEqual(
                ledger_record["run_config_sha256"],
                hashlib.sha256(source_config.read_bytes()).hexdigest(),
            )

    def test_summary_reuses_agent_trajectory_and_chat_paths(self) -> None:
        """Summarize outcomes without copying agent response data."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            run_directory = Path(temporary_directory)
            trajectory = run_directory / "run-001.jsonl"
            chat_directory = run_directory / "chats"
            chat_directory.mkdir()
            chat = chat_directory / "chat.md"
            chat.write_text(
                (
                    "```text\n"
                    "prompt_eval_count: 12\n"
                    "eval_count: 3\n"
                    "wall_latency_seconds: 1.25\n"
                    "```\n"
                ),
                encoding="utf-8",
            )
            trajectory.write_text(
                json.dumps({
                    "outcome": {
                        "status": "success",
                        "final_stdout": "hello world",
                    }
                }) + "\n",
                encoding="utf-8",
            )
            ledger = run_directory / "tuning-ledger.jsonl"
            ledger.write_text(
                json.dumps({
                    "event": "tuning_started",
                    "model": "ucblogo-4b-t4",
                    "base_model": MODEL,
                    "num_thread": 4,
                    "runs": 5,
                    "sampling": {
                        "temperature": 0.0,
                        "top_p": 0.9,
                        "num_ctx": 4096,
                        "num_predict": 32,
                    },
                }) + "\n" +
                json.dumps({
                    "event": "baseline_run",
                    "run_number": 1,
                    "agent_returncode": 0,
                    "trajectory_path": str(trajectory),
                    "chat_log_directory": str(chat_directory),
                    "chat_log_path": str(chat),
                }) + "\n",
                encoding="utf-8",
            )
            config = TuningConfig(
                model=MODEL,
                base_model=MODEL,
                num_thread=None,
                prompt="print hello world",
                runs=1,
                ollama_url="http://127.0.0.1:11434",
                output_root=run_directory,
                dry_run=False,
                context_sweep=False,
                model_config_path=Path("/tmp/ollama.json"),
                summarize_run=None,
                agent_path=Path("/tmp/logo-agent.py"),
                temperature=0.05,
                top_p=0.9,
                num_ctx=8192,
                num_predict=512,
            )
            summary = write_summary(run_directory, config)
            text = summary.read_text(encoding="utf-8")

        self.assertIn("hello world", text)
        self.assertIn("ucblogo-4b-t4", text)
        self.assertIn("num_thread: `4`", text)
        self.assertIn("num_ctx: `4096`", text)
        self.assertIn("num_predict: `32`", text)
        self.assertIn("Temperature: `0.0`", text)
        self.assertIn("Planned runs: `5`", text)
        self.assertIn("12", text)
        self.assertIn("| 3 |", text)
        self.assertIn("1.250", text)


if __name__ == "__main__":
    unittest.main()
