#!/usr/bin/env python3
"""Tests for the Ollama model and workspace bootstrap helper."""

from __future__ import annotations

import json
import importlib.util
import os
import subprocess
import sys
import unittest
from pathlib import Path
from typing import Callable, cast
from unittest.mock import MagicMock, patch


SCRIPT = Path(__file__).with_name("bootstrap_ollama.py")
module_spec = importlib.util.spec_from_file_location(
    "bootstrap_ollama_test_module",
    str(SCRIPT),
)
if module_spec is None or module_spec.loader is None:
    raise RuntimeError("Could not load bootstrap_ollama.py for tests.")
module = importlib.util.module_from_spec(module_spec)
sys.modules[module_spec.name] = module
module_spec.loader.exec_module(module)
namespace = module.__dict__

BootstrapConfig = namespace["BootstrapConfig"]
ModelCatalog = namespace["ModelCatalog"]
NodeRole = namespace["NodeRole"]
ollama_cli_environment = cast(
    Callable[[str], dict[str, str]],
    namespace["ollama_cli_environment"],
)
normalize_ollama_host = cast(
    Callable[[str], str],
    namespace["normalize_ollama_host"],
)
parse_args = cast(
    Callable[..., object],
    namespace["parse_args"],
)
target_models = cast(
    Callable[[object], list[str]],
    namespace["target_models"],
)
list_installed_models = cast(
    Callable[[str], set[str]],
    namespace["list_installed_models"],
)
run_ollama = cast(
    Callable[..., subprocess.CompletedProcess[str]],
    namespace["run_ollama"],
)
ensure_ollama_ready = cast(
    Callable[[str], None],
    namespace["ensure_ollama_ready"],
)


class BootstrapOllamaTests(unittest.TestCase):
    """Exercise model selection and Ollama host consistency."""

    def test_normalizes_http_and_https_hosts(self) -> None:
        """Normalize hosts for both HTTP and Ollama CLI use."""
        self.assertEqual(
            normalize_ollama_host("http://127.0.0.1:11434/"),
            "http://127.0.0.1:11434",
        )
        self.assertEqual(
            normalize_ollama_host("https://ollama.example.test"),
            "https://ollama.example.test",
        )

    def test_rejects_invalid_host_url(self) -> None:
        """Reject hosts without an HTTP(S) scheme and authority."""
        with self.assertRaises(ValueError):
            normalize_ollama_host("127.0.0.1:11434")
        with self.assertRaises(ValueError):
            normalize_ollama_host("ftp://127.0.0.1:11434")
        with self.assertRaises(ValueError):
            normalize_ollama_host("http://127.0.0.1:notaport")
        with self.assertRaises(ValueError):
            normalize_ollama_host("http://127.0.0.1:0")
        with self.assertRaises(ValueError):
            normalize_ollama_host("http://bad host:11434")

    def test_cli_environment_matches_http_host(self) -> None:
        """Supply the same host to Ollama HTTP and CLI operations."""
        environment = ollama_cli_environment(
            "http://127.0.0.1:11434/",
        )
        self.assertEqual(
            environment["OLLAMA_HOST"],
            "http://127.0.0.1:11434",
        )

    def test_cli_environment_preserves_https_host(self) -> None:
        """Preserve HTTPS scheme for Ollama CLI operations."""
        environment = ollama_cli_environment(
            "https://ollama.example.test/",
        )
        self.assertEqual(
            environment["OLLAMA_HOST"],
            "https://ollama.example.test",
        )

    def test_role_selects_expected_models(self) -> None:
        """Select the correct model tiers for each node role."""
        catalog = ModelCatalog()
        dev = BootstrapConfig(role=NodeRole.DEV, catalog=catalog)
        worker = BootstrapConfig(role=NodeRole.WORKER, catalog=catalog)
        teacher = BootstrapConfig(role=NodeRole.TEACHER, catalog=catalog)
        all_nodes = BootstrapConfig(role=NodeRole.ALL, catalog=catalog)

        self.assertEqual(
            target_models(dev),
            ["hf.co/unsloth/Qwen3.5-9B-GGUF:UD-Q4_K_XL"],
        )
        self.assertEqual(
            target_models(worker),
            ["hf.co/unsloth/Qwen3.5-4B-GGUF:UD-Q4_K_XL"],
        )
        self.assertEqual(
            target_models(teacher),
            ["hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL"],
        )
        self.assertEqual(
            target_models(all_nodes),
            [
                "hf.co/unsloth/Qwen3.5-9B-GGUF:UD-Q4_K_XL",
                "hf.co/unsloth/Qwen3.5-4B-GGUF:UD-Q4_K_XL",
                "hf.co/unsloth/Qwen3.5-9B-GGUF:UD-Q5_K_XL",
                "hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL",
            ],
        )

    def test_catalog_preserves_curator_and_documents_precision_tier(self) -> None:
        """Keep 35B and 9B Q5 in the catalog without automatic cleanup."""
        catalog = ModelCatalog()
        self.assertEqual(
            catalog.model_35b_curator,
            "hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL",
        )
        self.assertEqual(
            catalog.model_9b_precision,
            "hf.co/unsloth/Qwen3.5-9B-GGUF:UD-Q5_K_XL",
        )

    def test_all_role_main_pulls_exact_four_models(self) -> None:
        """All-role orchestration pulls every managed model tier."""
        with (
            patch.object(module, "ensure_ollama_ready") as ensure_ready,
            patch.object(module, "prepare_workspace") as prepare_workspace,
            patch.object(module, "pull_models") as pull_models,
            patch.object(module, "run_ollama") as run_ollama,
        ):
            status = cast(Callable[..., int], module.main)(
                [
                    "--role",
                    "all",
                    "--work-root",
                    "/tmp/ucblogo-test-root",
                    "--ollama-host",
                    "http://127.0.0.1:11434",
                ],
            )

        self.assertEqual(status, 0)
        ensure_ready.assert_called_once_with(
            "http://127.0.0.1:11434",
        )
        prepare_workspace.assert_called_once()
        pull_models.assert_called_once_with(
            "http://127.0.0.1:11434",
            [
                "hf.co/unsloth/Qwen3.5-9B-GGUF:UD-Q4_K_XL",
                "hf.co/unsloth/Qwen3.5-4B-GGUF:UD-Q4_K_XL",
                "hf.co/unsloth/Qwen3.5-9B-GGUF:UD-Q5_K_XL",
                "hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL",
            ],
        )
        run_ollama.assert_called_once_with(
            "http://127.0.0.1:11434",
            ["list"],
        )

    def test_parse_args_accepts_values_and_environment(self) -> None:
        """Parse role values and honor the WORK_ROOT environment."""
        work_root = os.environ.get("WORK_ROOT")
        try:
            os.environ["WORK_ROOT"] = "/tmp/ucblogo-test-root"
            config = parse_args(["--role", "worker"])
            role = cast(object, getattr(config, "role"))
            root = cast(Path, getattr(config, "work_root"))
            self.assertEqual(role, NodeRole.WORKER)
            self.assertEqual(
                root,
                Path("/tmp/ucblogo-test-root"),
            )
        finally:
            if work_root is None:
                os.environ.pop("WORK_ROOT", None)
            else:
                os.environ["WORK_ROOT"] = work_root

    def test_parse_args_rejects_unknown_role(self) -> None:
        """Reject unknown role names at argument parsing."""
        with self.assertRaises(SystemExit):
            parse_args(["--role", "unknown"])

    @patch("subprocess.run")
    def test_list_installed_models_uses_consistent_host(
        self,
        mock_run: MagicMock,
    ) -> None:
        """Pass the normalized CLI host when listing installed models."""
        mock_run.return_value = subprocess.CompletedProcess(
            args=["ollama", "list"],
            returncode=0,
            stdout=(
                "NAME             ID           SIZE      MODIFIED\n"
                "model-a:latest   abc123       1 GB      1 minute ago\n"
            ),
            stderr="",
        )

        installed = list_installed_models(
            "http://127.0.0.1:11434",
        )

        self.assertEqual(installed, {"model-a:latest"})
        kwargs = mock_run.call_args.kwargs
        self.assertEqual(
            kwargs["env"]["OLLAMA_HOST"],
            "http://127.0.0.1:11434",
        )

    @patch("subprocess.run")
    def test_run_ollama_invokes_pulled_model(
        self,
        mock_run: MagicMock,
    ) -> None:
        """Run Ollama operations through the shared host-aware helper."""
        mock_run.return_value = subprocess.CompletedProcess(
            args=["ollama", "pull", "model-a"],
            returncode=0,
            stdout="",
            stderr="",
        )

        run_ollama(
            "http://127.0.0.1:11434",
            ["pull", "model-a"],
        )

        mock_run.assert_called_once()
        args = mock_run.call_args.args[0]
        self.assertEqual(args, ["ollama", "pull", "model-a"])
        kwargs = mock_run.call_args.kwargs
        self.assertEqual(kwargs["check"], True)
        self.assertEqual(
            kwargs["env"]["OLLAMA_HOST"],
            "http://127.0.0.1:11434",
        )

    def test_ensure_ollama_ready_accepts_models_list(self) -> None:
        """Accept a valid Ollama tags response."""
        response = MagicMock()
        response.read.return_value = json.dumps(
            {"models": []},
        ).encode("utf-8")
        response_context = MagicMock()
        response_context.__enter__.return_value = response
        mock_urlopen = MagicMock(return_value=response_context)
        mock_run = MagicMock()

        with patch.object(
            namespace["shutil"],
            "which",
            return_value="/usr/bin/ollama",
        ), patch.object(
            module,
            "urlopen",
            mock_urlopen,
        ), patch.object(
            module,
            "run_ollama",
            mock_run,
        ):
            ensure_ollama_ready("http://127.0.0.1:11434/")

        mock_urlopen.assert_called_once_with(
            "http://127.0.0.1:11434/api/tags",
            timeout=5.0,
        )

    def test_ensure_ollama_ready_rejects_invalid_models_value(self) -> None:
        """Reject a tags response whose models field is not a list."""
        response = MagicMock()
        response.read.return_value = json.dumps(
            {"models": {}},
        ).encode("utf-8")
        response_context = MagicMock()
        response_context.__enter__.return_value = response
        mock_urlopen = MagicMock(return_value=response_context)
        mock_run = MagicMock()

        with patch.object(
            namespace["shutil"],
            "which",
            return_value="/usr/bin/ollama",
        ), patch.object(
            module,
            "urlopen",
            mock_urlopen,
        ), patch.object(
            module,
            "run_ollama",
            mock_run,
        ):
            with self.assertRaises(RuntimeError):
                ensure_ollama_ready("http://127.0.0.1:11434")


if __name__ == "__main__":
    unittest.main()
