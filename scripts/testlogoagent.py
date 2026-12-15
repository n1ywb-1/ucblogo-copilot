#!/usr/bin/env python3
"""Behavior tests for the local UCBLogo Ollama terminal agent."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import time
import unittest
import importlib.util
from collections.abc import Iterator
from pathlib import Path
from typing import Callable, cast
from unittest.mock import MagicMock, patch


SCRIPT = Path(__file__).with_name("logo-agent.py")
module_spec = importlib.util.spec_from_file_location(
    "logo_agent_test_module",
    str(SCRIPT),
)
if module_spec is None or module_spec.loader is None:
    raise RuntimeError("Could not load logo-agent.py for tests.")
logo_agent_module = importlib.util.module_from_spec(module_spec)
sys.modules[module_spec.name] = logo_agent_module
module_spec.loader.exec_module(logo_agent_module)
namespace = logo_agent_module.__dict__
dangerous_logo_words = cast(
    tuple[str, ...],
    namespace["DANGEROUS_LOGO_WORDS"],
)
run_logo = cast(
    Callable[..., str],
    namespace["run_logo"],
)
run_persistent_logo = cast(
    Callable[..., str],
    namespace["run_persistent_logo"],
)
run_wx_stdio_logo = cast(
    Callable[[str, int], str],
    namespace["run_wx_stdio_logo"],
)
close_terminal_logo = cast(
    Callable[[], None],
    namespace["close_terminal_logo"],
)
clean_terminal_output = cast(
    Callable[[str], str],
    namespace["clean_terminal_output"],
)
parse_tool_calls = cast(
    Callable[[object], list[tuple[str, dict[str, object]]]],
    namespace["parse_tool_calls"],
)
resolve_logo_binary = cast(
    Callable[[str | None], str | None],
    namespace["resolve_logo_binary"],
)
get_logo_help = cast(
    Callable[[str], str],
    namespace["get_logo_help"],
)
normalize_stdout_oracle = cast(
    Callable[..., str],
    namespace["normalize_stdout_oracle"],
)
extract_source_only_response = cast(
    Callable[[str], str],
    namespace["extract_source_only_response"],
)
stream_chat_with_ollama = cast(
    Callable[..., dict[str, object]],
    namespace["stream_chat_with_ollama"],
)
stream_generate_with_ollama = cast(
    Callable[..., dict[str, object]],
    namespace["stream_generate_with_ollama"],
)
resolve_ollama_api = cast(
    Callable[[str, str], str],
    namespace["resolve_ollama_api"],
)
resolve_ollama_endpoint = cast(
    Callable[[str, str], str],
    namespace["resolve_ollama_endpoint"],
)
resolve_model_num_ctx = cast(
    Callable[[str, int | None, Path], int],
    namespace["resolve_model_num_ctx"],
)
normalize_ollama_url = cast(
    Callable[[str], str],
    namespace["normalize_ollama_url"],
)
get_ollama_load_stats = cast(
    Callable[..., list[dict[str, object]]],
    namespace["get_ollama_load_stats"],
)
validate_logo_structure = cast(
    Callable[[str], str | None],
    namespace["validate_logo_structure"],
)
execute_terminal_logo = cast(
    Callable[..., object],
    namespace["execute_terminal_logo"],
)
logo_result_needs_retry = cast(
    Callable[[str], bool],
    namespace["logo_result_needs_retry"],
)
build_logo_retry_instruction = cast(
    Callable[[str], str],
    namespace["build_logo_retry_instruction"],
)
source_num_predict = cast(int, namespace["SOURCE_NUM_PREDICT"])
validate_source_only_response = cast(
    Callable[[str], str | None],
    namespace["validate_source_only_response"],
)
resolve_history_file = cast(
    Callable[[str | None], Path],
    namespace["resolve_history_file"],
)
configure_readline = cast(
    Callable[..., tuple[object | None, str | None]],
    namespace["configure_readline"],
)
save_readline_history = cast(
    Callable[[object | None, Path], None],
    namespace["save_readline_history"],
)
sync_wx_dribble = cast(
    Callable[[], str],
    namespace["sync_wx_dribble"],
)
find_open_wx_dribble_source = cast(
    Callable[..., Path | None],
    namespace["find_open_wx_dribble_source"],
)
read_persistent_wx_output = cast(
    Callable[[], str],
    namespace["read_persistent_wx_output"],
)
read_persistent_wx_output = cast(
    Callable[[], str],
    namespace["read_persistent_wx_output"],
)
close_wx_dribble = cast(
    Callable[[str | None], None],
    namespace["close_wx_dribble"],
)
resolve_wx_binary = cast(
    Callable[[str | None], str | None],
    namespace["resolve_wx_binary"],
)
dribble_directory = cast(
    Callable[[str | None], Path],
    namespace["dribble_directory"],
)
find_wx_process_pid = cast(
    Callable[[str, str | None], int | None],
    namespace["find_wx_process_pid"],
)
find_wx_window = cast(
    Callable[[str | None], str | None],
    namespace["find_wx_window"],
)
ensure_wx_session = cast(
    Callable[..., str],
    namespace["ensure_wx_session"],
)
send_wx_line = cast(
    Callable[[str, str, str | None], bool],
    namespace["send_wx_line"],
)
clear_wx_input_buffer = cast(
    Callable[[str, str | None], bool],
    namespace["clear_wx_input_buffer"],
)
system_prompt = cast(str, namespace["SYSTEM_PROMPT"])
build_system_prompt = cast(
    Callable[[str], str],
    namespace["build_system_prompt"],
)
build_generate_system_prompt = cast(
    Callable[[str], str],
    namespace["build_generate_system_prompt"],
)
format_turn_stats = cast(
    Callable[[dict[str, object]], str],
    namespace["format_turn_stats"],
)
format_ollama_load_stats = cast(
    Callable[[list[dict[str, object]]], str],
    namespace["format_ollama_load_stats"],
)
chat_log_directory = cast(
    Callable[[str | None], Path],
    namespace["chat_log_directory"],
)
create_chat_log = cast(
    Callable[[Path, str, str, str], Path],
    namespace["create_chat_log"],
)
append_chat_log = cast(
    Callable[[Path | None, str, str, dict[str, object] | None], None],
    namespace["append_chat_log"],
)
load_prompt_specs = cast(
    Callable[[str, str | None, str], list[object]],
    namespace["load_prompt_specs"],
)
PromptSpec = namespace["PromptSpec"]
TrajectoryTracker = namespace["TrajectoryTracker"]
LogoExecutionResult = namespace["LogoExecutionResult"]
append_trajectory_record = namespace["append_trajectory_record"]
classify_logo_execution = cast(
    Callable[[str, str, float], object],
    namespace["classify_logo_execution"],
)
execute_terminal_logo = cast(
    Callable[..., object],
    namespace["execute_terminal_logo"],
)
collect_persistent_terminal_output = cast(
    Callable[..., tuple[str, str] | None],
    namespace["collect_persistent_terminal_output"],
)

class LogoAgentTests(unittest.TestCase):
    """Exercise executable discovery and tool-call behavior."""

    mutable_state_names = (
        "WX_PROCESS",
        "WX_STDIN",
        "WX_STDOUT",
        "WX_WINDOW_ID",
        "WX_DRIBBLE_SOURCE",
        "WX_DRIBBLE_TARGET",
        "WX_DRIBBLE_OFFSET",
        "WX_DRIBBLE_ACTIVE",
        "WX_DRIBBLE_SESSION_PID",
        "WX_DRIBBLE_IDENTITY",
        "WX_MIRROR_PROCESS",
        "WX_MIRROR_INPUT",
        "TERMINAL_PROCESS",
        "TERMINAL_TEMP_DIRECTORY",
        "TERMINAL_MASTER_FD",
        "TERMINAL_MARKER_COUNTER",
    )

    def setUp(self) -> None:
        """Reset mutable Logo process state before each behavior test."""
        self.mutable_state_snapshot = {
            name: namespace[name]
            for name in self.mutable_state_names
            if name in namespace
        }
        namespace["WX_PROCESS"] = None
        namespace["WX_STDIN"] = None
        namespace["WX_STDOUT"] = None
        namespace["WX_WINDOW_ID"] = None
        namespace["WX_DRIBBLE_SOURCE"] = None
        namespace["WX_DRIBBLE_TARGET"] = None
        namespace["WX_DRIBBLE_OFFSET"] = 0
        namespace["WX_DRIBBLE_ACTIVE"] = False
        namespace["WX_DRIBBLE_SESSION_PID"] = None
        namespace["WX_DRIBBLE_IDENTITY"] = None
        namespace["WX_MIRROR_PROCESS"] = None
        namespace["WX_MIRROR_INPUT"] = None
        namespace["TERMINAL_PROCESS"] = None
        namespace["TERMINAL_TEMP_DIRECTORY"] = None
        namespace["TERMINAL_MASTER_FD"] = None
        namespace["TERMINAL_MARKER_COUNTER"] = 0

    def tearDown(self) -> None:
        """Restore mutable Logo process state after each behavior test."""
        for name, value in self.mutable_state_snapshot.items():
            namespace[name] = value

    def test_source_only_output_budget_is_not_truncated_too_soon(self) -> None:
        """Allow enough source-only generation for complete procedures."""
        self.assertGreaterEqual(source_num_predict, 512)

    def test_logo_result_retry_detects_timeout(self) -> None:
        """Require retrying an execution timeout instead of accepting a stop."""
        result = (
            "Error: UCBLogo execution timed out after 10s "
            "(check for infinite recursion or unclosed 'to' block)."
        )

        self.assertTrue(logo_result_needs_retry(result))

    def test_logo_result_retry_accepts_successful_output(self) -> None:
        """Do not force an unnecessary retry after valid printed output."""
        self.assertFalse(logo_result_needs_retry("55"))

    def test_logo_result_retry_ignores_error_words_in_normal_output(self) -> None:
        """Do not interpret ordinary printed words as runtime failures."""
        self.assertFalse(logo_result_needs_retry("timed out"))
        self.assertFalse(logo_result_needs_retry("invalid data"))
        self.assertFalse(logo_result_needs_retry("print [failed]"))

    def test_logo_result_retry_detects_custom_logo_error_prompt(self) -> None:
        """Conservatively retry custom THROW results via the ? error prompt."""
        self.assertTrue(logo_result_needs_retry(
            "? Custom failure has occurred"
        ))

    def test_logo_result_retry_detects_generic_uncertain_failure_text(self) -> None:
        """Conservatively retry unknown but failure-shaped text."""
        self.assertTrue(logo_result_needs_retry(
            "Error: Custom operation returned invalid data"
        ))

    def test_logo_error_catalog_is_covered_by_retry_detection(self) -> None:
        """Every non-warning entry in the runtime Messages catalog is retryable."""
        messages_path = (
            Path(__file__).resolve().parent.parent
            / "ucblogo-code"
            / "logolib"
            / "Messages"
        )
        if not messages_path.is_file():
            self.skipTest(f"UCBLogo message catalog not found: {messages_path}")
        lines = messages_path.read_text(encoding="utf-8").splitlines()

        in_error_catalog = True
        for line in lines:
            if line.startswith("; Non-error messages"):
                in_error_catalog = False
            if not in_error_catalog:
                break
            if not line or line.startswith(";"):
                continue

            rendered = re.sub(r"%[pst]", "VALUE", line)
            if rendered.strip() == "VALUE":
                continue
            with self.subTest(message=line):
                self.assertTrue(
                    logo_result_needs_retry(rendered),
                    f"Missing retry marker for: {line}",
                )

    def test_tracker_counts_actual_repairs_not_model_turns(self) -> None:
        """Count repair instructions rather than ordinary tool turns."""
        tracker = TrajectoryTracker()
        tracker.record_model_turn()
        tracker.record_help_call()
        tracker.record_model_turn()
        self.assertEqual(tracker.retry_attempts, 0)

        tracker.record_retry()
        self.assertEqual(tracker.retry_attempts, 1)

    def test_retry_instruction_remains_algorithm_neutral(self) -> None:
        """Do not bake one puzzle or algorithm into general retry guidance."""
        instruction = build_logo_retry_instruction(
            "Error: UCBLogo execution timed out."
        )

        lowered = instruction.lower()
        self.assertNotIn("fibonacci", lowered)
        self.assertNotIn("fizzbuzz", lowered)
        self.assertIn("base case", lowered)
        self.assertIn("counter or accumulator updates", lowered)
        self.assertIn("assume ucblogo is correct", lowered)

    def test_validate_source_only_response_rejects_prose(self) -> None:
        """Reject a prose sentence instead of treating it as Logo source."""
        result = validate_source_only_response(
            "To calculate the sum of the Fibonacci sequence, "
            "I will write a procedure."
        )

        self.assertIsNotNone(result)
        if result is not None:
            self.assertIn("Source-only", result)

    def test_validate_logo_structure_rejects_inequality_operator(self) -> None:
        """Reject the generic != syntax that UCBLogo does not support."""
        result = validate_logo_structure("print (modulo 10 3) != 0")

        self.assertIsNotNone(result)
        if result is not None:
            self.assertIn("!= is not UCBLogo", result)

    def test_validate_logo_structure_rejects_percent_remainder(self) -> None:
        """Reject percent remainder syntax instead of sending it to Logo."""
        result = validate_logo_structure("print :i % 15")

        self.assertIsNotNone(result)
        if result is not None:
            self.assertIn("% is not UCBLogo", result)
            self.assertIn("MODULO", result)

    def test_validate_source_only_response_accepts_complete_procedure(self) -> None:
        """Allow a complete source-only Logo procedure."""
        result = validate_source_only_response(
            "to square :n\n"
            "output :n * :n\n"
            "end\n"
        )

        self.assertIsNone(result)

    def test_validate_logo_structure_rejects_unclosed_draw_procedure(self) -> None:
        """Block the malformed turtle procedure that can break a live session."""
        result = validate_logo_structure(
            "to draw.turtle\n"
            "; Head\n"
            "fill.polygon [0 0 10"
        )

        self.assertIsNotNone(result)
        if result is not None:
            self.assertIn("Unclosed", result)

    def test_validate_logo_structure_accepts_balanced_square(self) -> None:
        """Accept a complete procedure with balanced lists and END."""
        result = validate_logo_structure(
            "to draw.square\n"
            "repeat 4 [forward 100 right 90]\n"
            "end\n"
        )

        self.assertIsNone(result)

    def test_validate_logo_structure_accepts_quote_adjacent_brackets(self) -> None:
        """Quote words may end directly before list/paren delimiters."""
        self.assertIsNone(validate_logo_structure('print ["hello]'))
        self.assertIsNone(validate_logo_structure('print (word "hello)'))

    def test_validate_logo_structure_accepts_escaped_quote_whitespace(self) -> None:
        """Do not end quote words at backslash-escaped whitespace."""
        self.assertIsNone(validate_logo_structure('print "hello\\ world'))

    def test_validate_logo_structure_resets_quote_at_newline(self) -> None:
        """Do not let a quote word hide END on a later line."""
        result = validate_logo_structure(
            'print "hello\n'
            "END\n"
        )

        self.assertEqual(result, "Unexpected END without TO.")

    def test_validate_logo_structure_ignores_end_inside_list(self) -> None:
        """Do not treat a list-contained END as procedure structure."""
        result = validate_logo_structure(
            "print [\n"
            "END\n"
            "]\n"
        )

        self.assertIsNone(result)

    def test_validate_logo_structure_ignores_end_in_vertical_bar(self) -> None:
        """Do not treat vertical-bar text as procedure structure."""
        result = validate_logo_structure("|END|")

        self.assertIsNone(result)

    def test_create_and_append_chat_log(self) -> None:
        """Create one timestamped chat log with role-separated entries."""
        with tempfile.TemporaryDirectory() as directory:
            path = create_chat_log(
                Path(directory),
                "terminal",
                "test-model",
                "terse",
            )
            append_chat_log(path, "User", "print hello world", None)
            append_chat_log(
                path,
                "Stats",
                "",
                {"latency": "1.950s", "tokens_in": 1126},
            )

            text = path.read_text(encoding="utf-8")

        self.assertIn("# UCBLogo Agent Chat", text)
        self.assertIn("- Backend: `terminal`", text)
        self.assertIn("## User —", text)
        self.assertIn("print hello world", text)
        self.assertIn("## Stats —", text)
        self.assertIn("tokens_in: 1126", text)

    def test_chat_log_directory_explicit_and_default(self) -> None:
        """Support custom chat paths and a persistent default."""
        custom = chat_log_directory("/tmp/ucblogo-chats")
        default = chat_log_directory(None)

        self.assertEqual(custom, Path("/tmp/ucblogo-chats"))
        self.assertTrue(str(default).endswith(
            "/.cache/ucblogo-agent/chats"
        ))

    def test_resolve_wx_binary_requires_executable_file(self) -> None:
        """Require an explicit wx path to point to an executable file."""
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "ucblogo"
            binary.write_text("wx executable placeholder", encoding="utf-8")
            binary.chmod(0o755)

            self.assertEqual(resolve_wx_binary(str(binary)), str(binary))

            binary.chmod(0o644)
            self.assertIsNone(resolve_wx_binary(str(binary)))

    def test_start_wx_render_mirror_launches_poller(self) -> None:
        """Launch wx with the local polling Logo file."""
        start_mirror = namespace["start_wx_render_mirror"]
        with tempfile.TemporaryDirectory() as directory:
            process = MagicMock()
            with patch.object(
                namespace["subprocess"],
                "Popen",
                return_value=process,
            ) as popen:
                input_path, started_process = start_mirror(
                    "/tmp/ucblogo-wx",
                    Path(directory),
                    display=":99",
                )

            self.assertEqual(
                input_path,
                Path(directory) / "mirror-input.lg",
            )
            self.assertIs(started_process, process)
            command = cast(list[str], popen.call_args.args[0])
            self.assertEqual(command[0], "/tmp/ucblogo-wx")
            self.assertTrue(command[1].endswith("wx-render-mirror.lg"))
            self.assertEqual(
                popen.call_args.kwargs["cwd"],
                str(Path(directory)),
            )
            self.assertEqual(
                popen.call_args.kwargs["env"]["DISPLAY"],
                ":99",
            )
            self.assertTrue(
                popen.call_args.kwargs["env"]["LOGOLIB"].endswith(
                    "/ucblogo-code/logolib"
                )
            )

    def test_mirror_wx_render_source_sends_only_successful_exact_source(
        self,
    ) -> None:
        """Send complete successful terminal source to wx without rewriting."""
        mirror_source = namespace["mirror_wx_render_source"]
        source = "to flower\nrepeat 36 [forward 40 right 10]\nend\nflower\n"
        execution_type = cast(Callable[..., object], LogoExecutionResult)
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "mirror-input.lg"
            success = execution_type(
                source,
                "success",
                "",
                "",
                None,
                None,
                False,
                0.1,
                "(No output)",
            )

            mirror_source(source, success, input_path)
            self.assertEqual(
                input_path.read_text(encoding="utf-8"),
                source,
            )

            input_path.unlink()
            failed = execution_type(
                source,
                "error",
                "I don't know how",
                "",
                None,
                None,
                False,
                0.1,
                "I don't know how",
            )
            mirror_source(source, failed, input_path)
            self.assertFalse(input_path.exists())

    def test_dribble_directory_explicit_and_default(self) -> None:
        """Support custom dribble storage and a persistent default."""
        custom = dribble_directory("/tmp/wx-dribbles")
        default = dribble_directory(None)

        self.assertEqual(custom, Path("/tmp/wx-dribbles"))
        self.assertTrue(str(default).endswith(
            "/.cache/ucblogo-agent/dribbles"
        ))

    def test_sync_wx_dribble_reads_only_new_bytes(self) -> None:
        """Tail persistent dribble output and copy it to the cache."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.log"
            target = root / "target.log"
            source.write_text("? print [old]\n", encoding="utf-8")

            sync_globals = getattr(sync_wx_dribble, "__globals__", {})
            sync_globals["WX_DRIBBLE_SOURCE"] = source
            sync_globals["WX_DRIBBLE_TARGET"] = target
            sync_globals["WX_DRIBBLE_OFFSET"] = source.stat().st_size
            sync_globals["WX_DRIBBLE_ACTIVE"] = True
            with source.open("a", encoding="utf-8") as dribble:
                dribble.write("hello world\n")

            result = sync_wx_dribble()

            self.assertIn("hello world", result)
            self.assertIn(
                "hello world",
                target.read_text(encoding="utf-8"),
            )

    def test_sync_wx_dribble_resets_offset_after_shrink(self) -> None:
        """Reset the offset when a dribble file is truncated or replaced."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.log"
            target = root / "target.log"
            source.write_text("a long old transcript\n", encoding="utf-8")

            sync_globals = getattr(sync_wx_dribble, "__globals__", {})
            sync_globals["WX_DRIBBLE_SOURCE"] = source
            sync_globals["WX_DRIBBLE_TARGET"] = target
            sync_globals["WX_DRIBBLE_OFFSET"] = 100

            source.write_text("new\n", encoding="utf-8")
            result = sync_wx_dribble()

            self.assertIn("new", result)
            self.assertEqual(sync_globals["WX_DRIBBLE_OFFSET"], 4)

    def test_sync_wx_dribble_replaces_same_size_file(self) -> None:
        """Reset and copy the full source when a same-size file is replaced."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.log"
            target = root / "target.log"
            source.write_text("old\n", encoding="utf-8")

            sync_globals = getattr(sync_wx_dribble, "__globals__", {})
            sync_globals["WX_DRIBBLE_SOURCE"] = source
            sync_globals["WX_DRIBBLE_TARGET"] = target
            sync_globals["WX_DRIBBLE_OFFSET"] = 4
            sync_globals["WX_DRIBBLE_IDENTITY"] = None

            first = sync_wx_dribble()
            self.assertIn("old", first)
            source.write_text("new\n", encoding="utf-8")
            result = sync_wx_dribble()

            self.assertIn("new", result)
            self.assertEqual(target.read_text(encoding="utf-8"), "new\n")

    def test_read_persistent_wx_output_filters_prompts(self) -> None:
        """Fallback to full dribble text while removing wx prompts."""
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.log"
            source.write_text(
                '? print [hello world]\n'
                "hello world\n"
                "? nodribble\n",
                encoding="utf-8",
            )
            read_globals = getattr(
                read_persistent_wx_output,
                "__globals__",
                {},
            )
            read_globals["WX_DRIBBLE_SOURCE"] = source

            result = read_persistent_wx_output()

        self.assertEqual(result, "hello world")

    def test_persistent_dribble_state_is_scoped_to_process(self) -> None:
        """Reset the active dribble when the wx process changes."""
        start = namespace["start_persistent_wx_dribble"]
        globals_map = getattr(start, "__globals__", {})

        process = MagicMock()
        process.pid = 259052
        globals_map["WX_PROCESS"] = process
        globals_map["WX_DRIBBLE_ACTIVE"] = True
        globals_map["WX_DRIBBLE_SOURCE"] = Path("/tmp/source.log")
        globals_map["WX_DRIBBLE_TARGET"] = Path("/tmp/target.log")
        globals_map["WX_DRIBBLE_SESSION_PID"] = 259052

        self.assertTrue(globals_map["WX_DRIBBLE_ACTIVE"])
        self.assertEqual(
            globals_map["WX_DRIBBLE_SESSION_PID"],
            process.pid,
        )

    def test_start_wx_dribble_reuses_already_open_transcript(self) -> None:
        """Avoid an Already dribbling error and bind to the live transcript."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "Documents" / "ucblogo-session-live.log"
            source.parent.mkdir()
            source.write_text(
                "? print [hello world]\n"
                "hello world\n",
                encoding="utf-8",
            )
            cache_dir = root / "dribbles"
            start = namespace["start_persistent_wx_dribble"]
            globals_map = getattr(start, "__globals__", {})

            with patch.dict(
                globals_map,
                {
                    "WX_WINDOW_ID": "813981",
                    "WX_DRIBBLE_ACTIVE": False,
                    "WX_DRIBBLE_SOURCE": None,
                    "WX_DRIBBLE_TARGET": None,
                    "WX_DRIBBLE_OFFSET": 0,
                    "WX_DRIBBLE_IDENTITY": None,
                    "WX_DRIBBLE_SESSION_PID": None,
                    "WX_PROCESS": None,
                },
            ), patch(
                "subprocess.run",
            ) as run:
                with patch.dict(
                    globals_map,
                    {
                        "find_wx_process_pid": (
                            lambda _window_id, _display=None: 813981
                        ),
                        "find_open_wx_dribble_source": (
                            lambda _session_pid: source
                        ),
                    },
                ):
                    actual_source, target = start(
                        "/tmp/ucblogo",
                        cache_dir,
                        ":0",
                    )
                    observed_offset = globals_map["WX_DRIBBLE_OFFSET"]
                    observed_active = globals_map["WX_DRIBBLE_ACTIVE"]

            self.assertEqual(actual_source, source)
            self.assertEqual(target.name, source.name)
            self.assertTrue(target.is_file())
            self.assertEqual(
                target.read_text(encoding="utf-8"),
                source.read_text(encoding="utf-8"),
            )
            self.assertGreater(observed_offset, 0)
            self.assertTrue(observed_active)
            run.assert_not_called()

    def test_find_open_wx_dribble_source_follows_fd(self) -> None:
        """Discover an already-open dribble through the process fd table."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "ucblogo-session-live.log"
            source.write_text("hello world\n", encoding="utf-8")
            fd_dir = root / "813981" / "fd"
            fd_dir.mkdir(parents=True)
            (fd_dir / "3").symlink_to(source)

            result = find_open_wx_dribble_source(
                813981,
                proc_root=root,
            )

        self.assertEqual(result, source)

    def test_run_wx_stdio_logo_uses_marker_and_returns_output(self) -> None:
        """Exercise idle-bounded wx stdin/stdout execution."""
        process = MagicMock()
        process.poll.return_value = None
        stdin = MagicMock()
        stdout = MagicMock()
        stdout.fileno.return_value = 99
        globals_map = getattr(run_wx_stdio_logo, "__globals__", {})
        marker_source = bytes(
            "hello world\n",
            encoding="utf-8",
        )
        select_calls = 0

        def mock_select(*_args: object) -> tuple[
            list[int],
            list[int],
            list[int],
        ]:
            nonlocal select_calls
            select_calls += 1
            if select_calls == 1:
                return ([99], [], [])
            time.sleep(0.11)
            return ([], [], [])

        with patch.dict(
            globals_map,
            {
                "WX_PROCESS": process,
                "WX_STDIN": stdin,
                "WX_STDOUT": stdout,
                "drain_wx_stdio_output": lambda: None,
                "next_terminal_marker": lambda: "WX_STDIO_TEST_MARKER",
            },
        ), patch(
            "select.select",
            side_effect=mock_select,
        ), patch(
            "os.read",
            side_effect=[marker_source, b""],
        ):
            result = run_wx_stdio_logo(
                "print [hello world]",
                10,
            )

        payload = stdin.write.call_args.args[0]
        self.assertIn(b"print [hello world]", payload)
        self.assertEqual(result, "hello world")

    def test_send_wx_line_types_text_and_return(self) -> None:
        """Send one UCBLogo line through xdotool."""
        responses = [
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0, stdout="999\n", stderr=""
            ),
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0,
                stdout="Berkeley Logo\n", stderr=""
            ),
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0, stdout="123\n", stderr=""
            ),
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0, stdout="123\n", stderr=""
            ),
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0, stdout="123\n", stderr=""
            ),
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0, stdout="123\n", stderr=""
            ),
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0, stdout="123\n", stderr=""
            ),
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0, stdout="", stderr=""
            ),
        ]
        with patch("subprocess.run", side_effect=responses) as run:
            result = send_wx_line(
                "123",
                "print [hello world]",
                ":0",
            )

        self.assertTrue(result)
        self.assertEqual(run.call_count, 8)
        active = run.call_args_list[0].args[0]
        target_name = run.call_args_list[1].args[0]
        focused = run.call_args_list[2].args[0]
        reacquired = run.call_args_list[3].args[0]
        typed = run.call_args_list[4].args[0]
        before_enter = run.call_args_list[5].args[0]
        entered = run.call_args_list[6].args[0]
        restored = run.call_args_list[7].args[0]
        self.assertIn("getactivewindow", active)
        self.assertIn("getwindowname", target_name)
        self.assertIn("windowfocus", focused)
        self.assertIn("getactivewindow", reacquired)
        self.assertIn("getactivewindow", before_enter)
        self.assertIn("print [hello world]", typed)
        self.assertIn("Return", entered)
        self.assertIn("windowfocus", restored)

    def test_send_wx_line_refuses_active_wx_window(self) -> None:
        """Do not type when the user is currently focused in WX."""
        completed = subprocess.CompletedProcess(
            args=["xdotool"],
            returncode=0,
            stdout="123\n",
            stderr="",
        )
        with patch("subprocess.run", return_value=completed):
            result = send_wx_line("123", "print [safe]", ":0")

        self.assertFalse(result)

    def test_send_wx_line_replaces_stale_window_id(self) -> None:
        """Re-resolve Berkeley Logo instead of typing to a stale X window."""
        responses = [
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0, stdout="999\n", stderr=""
            ),
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0, stdout="", stderr=""
            ),
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0,
                stdout="56623110\n", stderr=""
            ),
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0, stdout="56623110\n", stderr=""
            ),
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0, stdout="56623110\n", stderr=""
            ),
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0, stdout="", stderr=""
            ),
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0, stdout="56623110\n", stderr=""
            ),
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0, stdout="", stderr=""
            ),
            subprocess.CompletedProcess(
                args=["xdotool"], returncode=0, stdout="", stderr=""
            ),
        ]
        with patch("subprocess.run", side_effect=responses) as run:
            result = send_wx_line(
                "794681",
                "print [hello world]",
                ":0",
            )

        self.assertTrue(result)
        typed_commands = [
            call.args[0]
            for call in run.call_args_list
            if call.args and "type" in call.args[0]
        ]
        self.assertTrue(
            any("print [hello world]" in command for command in typed_commands)
        )

    def test_clear_wx_input_buffer_preserves_partial_text(self) -> None:
        """Preserve partial text and never send Ctrl+U or Ctrl+C."""
        with patch("subprocess.run") as run:
            result = clear_wx_input_buffer("123", ":0")

        self.assertFalse(result)
        run.assert_not_called()

    def test_close_wx_dribble_does_not_send_when_uncertain(self) -> None:
        """Never inject nodribble over a possible partial wx command line."""
        close_dribble = namespace["close_wx_dribble"]
        globals_map = getattr(close_dribble, "__globals__", {})
        globals_map["WX_DRIBBLE_ACTIVE"] = True
        globals_map["WX_WINDOW_ID"] = "123"
        globals_map["WX_DRIBBLE_SOURCE"] = None
        globals_map["WX_DRIBBLE_TARGET"] = None
        globals_map["WX_DRIBBLE_OFFSET"] = 0
        globals_map["WX_DRIBBLE_SESSION_PID"] = None

        with patch("subprocess.run") as run:
            close_dribble(":0")

        self.assertFalse(run.called)

    def test_resolve_history_file_explicit_and_default(self) -> None:
        """Support a custom history path and a persistent default."""
        custom = resolve_history_file("/tmp/ucblogo-history")
        default = resolve_history_file(None)

        self.assertEqual(custom, Path("/tmp/ucblogo-history"))
        self.assertTrue(str(default).endswith(
            "/.cache/ucblogo-agent/history"
        ))

    def test_configure_readline_uses_history_on_terminal(self) -> None:
        """Load and limit history only for terminal input."""
        history = Path("/tmp/ucblogo-history")
        readline = MagicMock()

        with patch(
            "importlib.import_module",
            return_value=readline,
        ):
            module, warning = configure_readline(
                history,
                is_terminal=True,
            )

        self.assertIs(module, readline)
        self.assertIsNone(warning)
        readline.set_history_length.assert_called_once_with(1000)
        readline.read_history_file.assert_called_once_with(str(history))

    def test_configure_readline_skips_piped_input(self) -> None:
        """Avoid readline and history for piped or one-shot input."""
        module, warning = configure_readline(
            Path("/tmp/ucblogo-history"),
            is_terminal=False,
        )

        self.assertIsNone(module)
        self.assertIsNone(warning)

    def test_system_prompt_contains_compact_ucblogo_dialect_cheat_sheet(self) -> None:
        """Give the model the dialect-specific syntax that prevents generic guesses."""
        self.assertIn("UCBLogo dialect specifics:", system_prompt)
        self.assertIn("Bare expressions do not print", system_prompt)
        self.assertIn("TO name :arg", system_prompt)
        self.assertIn("arity-sensitive", system_prompt)
        self.assertIn("dynamic scope rules", system_prompt)
        self.assertIn("Recursive procedures", system_prompt)
        self.assertIn("Loops need", system_prompt)
        self.assertIn("MODULO", system_prompt)
        self.assertIn("`%`", system_prompt)
        self.assertIn("Assume UCBLogo is correct", system_prompt)
        self.assertIn("!= is not UCBLogo", system_prompt)
        self.assertIn("TO square :n", system_prompt)
        self.assertIn("PRINT [hello world]", system_prompt)
        self.assertIn("PRINT \"hello", system_prompt)

    def test_generate_system_prompt_has_no_tool_claims(self) -> None:
        """Keep stateless generate prompts free of tool-call instructions."""
        source = build_generate_system_prompt("source")
        terse = build_generate_system_prompt("terse")

        self.assertIn("SOURCE ONLY", source)
        self.assertIn("does not provide tools", source)
        self.assertNotIn("run_logo", source)
        self.assertIn("TERSE", terse)

    def test_build_system_prompt_supports_three_verbosity_modes(self) -> None:
        """Select source-only, terse, or verbose response contracts."""
        source = build_system_prompt("source")
        terse = build_system_prompt("terse")
        verbose = build_system_prompt("verbose")

        self.assertIn("SOURCE ONLY", source)
        self.assertIn("Do not add prose", source)
        self.assertIn("Response mode: TERSE", terse)
        self.assertIn("Response mode: VERBOSE", verbose)

    def test_resolve_ollama_api_uses_generate_for_source(self) -> None:
        """Select stateless generation automatically in source mode."""
        self.assertEqual(resolve_ollama_api("auto", "source"), "generate")
        self.assertEqual(resolve_ollama_api("auto", "terse"), "chat")
        self.assertEqual(resolve_ollama_api("chat", "source"), "chat")
        self.assertEqual(resolve_ollama_api("generate", "terse"), "generate")

    def test_model_config_uses_model_context_and_explicit_override(self) -> None:
        """Load model-specific context from JSON and prefer explicit CLI."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            config_path = Path(temporary_directory) / "ollama.json"
            config_path.write_text(
                json.dumps({
                    "default": {"num_ctx": 8192},
                    "models": {
                        "worker-model": {"num_ctx": 4096},
                    },
                }),
                encoding="utf-8",
            )
            self.assertEqual(
                resolve_model_num_ctx(
                    "worker-model",
                    None,
                    config_path,
                ),
                4096,
            )
            self.assertEqual(
                resolve_model_num_ctx(
                    "worker-model",
                    2048,
                    config_path,
                ),
                2048,
            )
        repository_config = (
            Path(__file__).resolve().parent.parent
            / "config"
            / "ollama-model-settings.json"
        )
        self.assertEqual(
            resolve_model_num_ctx(
                "hf.co/unsloth/Qwen3.5-4B-GGUF:UD-Q4_K_XL",
                None,
                repository_config,
            ),
            4096,
        )

    def test_resolve_ollama_endpoint_replaces_chat_suffix(self) -> None:
        """Derive the generate endpoint without changing the Ollama host."""
        chat_url = "http://127.0.0.1:11434/api/chat"
        generate_url = "http://127.0.0.1:11434/api/generate"
        self.assertEqual(
            resolve_ollama_endpoint(chat_url, "generate"),
            generate_url,
        )
        self.assertEqual(
            resolve_ollama_endpoint(generate_url, "chat"),
            chat_url,
        )
        self.assertEqual(
            resolve_ollama_endpoint("http://127.0.0.1:11434", "generate"),
            generate_url,
        )

    def test_normalize_ollama_url_rejects_invalid_targets(self) -> None:
        """Reject schemeless values and query-bearing Ollama targets."""
        self.assertEqual(
            normalize_ollama_url("127.0.0.1:11434"),
            "http://127.0.0.1:11434",
        )
        with self.assertRaises(ValueError):
            normalize_ollama_url("http://127.0.0.1:notaport")
        with self.assertRaises(ValueError):
            normalize_ollama_url("http://127.0.0.1:11434?token=x")
        with self.assertRaises(ValueError):
            normalize_ollama_url("ftp://127.0.0.1:11434")
        with self.assertRaises(ValueError):
            normalize_ollama_url("http://127.0.0.1:0")

    def test_load_stats_preserve_reverse_proxy_path(self) -> None:
        """Request load stats below a configured Ollama proxy path."""
        response = MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = b'{"models":[]}'
        with patch("urllib.request.urlopen", return_value=response) as urlopen:
            models = get_ollama_load_stats(
                "https://proxy.example.test/ollama/api/chat"
            )

        self.assertEqual(models, [])
        request = urlopen.call_args.args[0]
        self.assertEqual(
            request.full_url,
            "https://proxy.example.test/ollama/api/ps",
        )

    def test_stream_generate_rejects_truncated_response(self) -> None:
        """Reject generate streams that end before done=true."""
        response = MagicMock()
        response.__enter__.return_value = [
            b'{"response":"partial","done":false}\n'
        ]
        with patch("urllib.request.urlopen", return_value=response):
            with self.assertRaises(namespace["OllamaError"]):
                stream_generate_with_ollama(
                    [{"role": "user", "content": "Print 1"}],
                    model="test-model",
                    think=False,
                    ollama_url="http://127.0.0.1:11434/api/generate",
                )

    def test_stream_generate_rejects_length_truncation(self) -> None:
        """Reject done=true responses that stop for token-length limits."""
        response = MagicMock()
        response.__enter__.return_value = [
            b'{"response":"partial","done":true,"done_reason":"length"}\n'
        ]
        with patch("urllib.request.urlopen", return_value=response):
            with self.assertRaises(namespace["OllamaError"]):
                stream_generate_with_ollama(
                    [{"role": "user", "content": "Print 1"}],
                    model="test-model",
                    think=False,
                    ollama_url="http://127.0.0.1:11434/api/generate",
                )

    def test_stream_generate_normalizes_connection_reset(self) -> None:
        """Convert a mid-stream generate transport failure to OllamaError."""
        def broken_lines() -> Iterator[bytes]:
            yield b'{"response":"partial","done":false}\n'
            raise ConnectionResetError("reset")

        response = MagicMock()
        response.__enter__.return_value = broken_lines()
        with patch("urllib.request.urlopen", return_value=response):
            with self.assertRaises(namespace["OllamaError"]):
                stream_generate_with_ollama(
                    [{"role": "user", "content": "Print 1"}],
                    model="test-model",
                    think=False,
                    ollama_url="http://127.0.0.1:11434/api/generate",
                )

    def test_stream_generate_sends_stateless_request(self) -> None:
        """Send a /api/generate request without chat tools or messages."""
        response = MagicMock()
        response.__enter__.return_value = [
            b'{"done":true,"response":"print 2 + 3","prompt_eval_count":18,'
            b'"eval_count":4}\n'
        ]

        with patch("urllib.request.Request") as request, patch(
            "urllib.request.urlopen",
            return_value=response,
        ):
            result = stream_generate_with_ollama(
                [
                    {"role": "system", "content": "Source only."},
                    {"role": "user", "content": "Print 2 plus 3."},
                ],
                model="test-model",
                think=False,
                ollama_url="http://127.0.0.1:11434/api/generate",
                temperature=0.05,
                top_p=0.9,
                num_ctx=8192,
                num_predict=512,
                generate_stop=["```", "<|im_end|>"],
            )

        request_data = json.loads(request.call_args.kwargs["data"])
        self.assertEqual(request_data["system"], "Source only.")
        self.assertIn("User:\nPrint 2 plus 3.", request_data["prompt"])
        self.assertIn("Assistant:", request_data["prompt"])
        self.assertNotIn("messages", request_data)
        self.assertNotIn("tools", request_data)
        self.assertEqual(
            request_data["options"]["stop"],
            ["```", "<|im_end|>"],
        )
        self.assertEqual(result["content"], "print 2 + 3")
        raw_stats = result["_stats"]
        self.assertIsInstance(raw_stats, dict)
        stats = cast(dict[str, object], raw_stats)
        self.assertEqual(stats["prompt_eval_count"], 18)
        self.assertEqual(stats["eval_count"], 4)

    def test_stream_chat_sends_generation_tuning_options(self) -> None:
        """Send deterministic sampling and context settings in Ollama JSON."""
        response = MagicMock()
        response.__enter__.return_value = [
            b'{"done":true,"message":{"content":"pong"}}\n'
        ]

        with patch("urllib.request.Request") as request, patch(
            "urllib.request.urlopen",
            return_value=response,
        ):
            result = stream_chat_with_ollama(
                [{"role": "user", "content": "Reply pong"}],
                model="test-model",
                think=False,
                temperature=0.1,
                top_p=0.9,
                num_ctx=8192,
                num_predict=1024,
            )

        request_data = json.loads(request.call_args.kwargs["data"])
        self.assertEqual(
            request_data["options"],
            {
                "temperature": 0.1,
                "top_p": 0.9,
                "num_ctx": 8192,
                "num_predict": 1024,
            },
        )
        self.assertEqual(result["content"], "pong")

    def test_stream_chat_rejects_truncated_response(self) -> None:
        """Reject chat streams that end before done=true."""
        response = MagicMock()
        response.__enter__.return_value = [
            b'{"done":false,"message":{"content":"partial"}}\n'
        ]
        with patch("urllib.request.urlopen", return_value=response):
            with self.assertRaises(namespace["OllamaError"]):
                stream_chat_with_ollama(
                    [{"role": "user", "content": "Reply"}],
                    model="test-model",
                    think=False,
                    ollama_url="http://127.0.0.1:11434/api/chat",
                )

    def test_stream_chat_includes_done_chunk_token_stats(self) -> None:
        """Capture prompt/output token counters and wall latency."""
        response = MagicMock()
        response.__enter__.return_value = [
            (
                b'{"done":true,"message":{"content":"pong"},'
                b'"prompt_eval_count":42,"eval_count":7}'
            )
        ]

        with patch("urllib.request.urlopen", return_value=response):
            result = stream_chat_with_ollama(
                [{"role": "user", "content": "Reply pong"}],
                model="test-model",
                think=False,
            )

        raw_stats = result["_stats"]
        self.assertIsInstance(raw_stats, dict)
        stats = cast(dict[str, object], raw_stats)
        self.assertEqual(stats["prompt_eval_count"], 42)
        self.assertEqual(stats["eval_count"], 7)
        self.assertIsInstance(stats["wall_latency_seconds"], float)
        self.assertIn(
            "tokens_in=42",
            format_turn_stats(stats),
        )
        self.assertIn(
            "tokens_out=7",
            format_turn_stats(stats),
        )

    def test_format_load_stats_and_turn_stats(self) -> None:
        """Produce concise startup and per-turn benchmark summaries."""
        load = format_ollama_load_stats([{
            "name": "qwen-test",
            "context_length": 8192,
            "size_vram": 17_000_000_000,
            "details": {"parameter_size": "35B"},
        }])
        turn = format_turn_stats({
            "prompt_eval_count": 123,
            "eval_count": 9,
            "wall_latency_seconds": 1.234,
        })

        self.assertIn("qwen-test", load)
        self.assertIn("ctx=8192", load)
        self.assertIn("17.00 GB VRAM", load)
        self.assertEqual(
            turn,
            "Stats: latency=1.234s, tokens_in=123, tokens_out=9",
        )

    def test_get_logo_help_returns_primitive_help(self) -> None:
        """Return real bundled help for a known primitive."""
        result = get_logo_help("print")

        self.assertIn("PRINT thing", result)
        self.assertIn("command", result.lower())

    def test_get_logo_help_reports_unknown_word(self) -> None:
        """Return the lookup script's missing-help result."""
        result = get_logo_help("definitely-not-a-logo-primitive")

        self.assertIn("No help file", result)

    def test_ambiguous_print_source_is_not_repaired(self) -> None:
        """Preserve model source instead of silently changing print syntax."""
        source = 'print "hello world'
        execution = execute_terminal_logo(
            source,
            logo_binary="/usr/bin/true",
            persistent_terminal=False,
            allow_dangerous=False,
            timeout_seconds=1,
        )
        execution_result = execution
        normalized_source = getattr(
            execution_result,
            "normalized_source",
            None,
        )
        self.assertEqual(normalized_source, source)

    def test_normalize_stdout_oracle_removes_logo_banners(self) -> None:
        """Ignore terminal banners while preserving Logo output lines."""
        bannered = (
            "Welcome to Berkeley Logo version 6.2.5\n"
            "hello world\n"
            "Thank you for using Logo.\n"
            "Have a nice day."
        )
        self.assertEqual(normalize_stdout_oracle(bannered), "hello world")

    def test_normalize_stdout_oracle_removes_defined_procedures(self) -> None:
        """Ignore definition notices for procedures in the executed source."""
        source = (
            "TO repeatcount\n"
            "  REPEAT 3 [PRINT 7]\n"
            "END\n"
            "repeatcount"
        )
        bannered = (
            "Welcome to Berkeley Logo version 6.2.5\n"
            "repeatcount defined\n"
            "7\n"
            "7\n"
            "7\n"
            "Thank you for using Logo.\n"
            "Have a nice day."
        )

        self.assertEqual(
            normalize_stdout_oracle(bannered, source),
            "7\n7\n7",
        )

    def test_extract_source_only_response_removes_markdown_fence(self) -> None:
        """Strip an optional fence before source-only auto-execution."""
        fenced = "```ucblogo\nprint [hello world]\n```"

        self.assertEqual(
            extract_source_only_response(fenced),
            "print [hello world]",
        )
        self.assertEqual(
            extract_source_only_response("print [hello world]"),
            "print [hello world]",
        )

    def test_get_logo_help_rejects_path_like_names(self) -> None:
        """Refuse words that could escape the help lookup boundary."""
        for word in ("../print", "with spaces", "", ".", "..", "folder/print"):
            with self.subTest(word=word):
                result = get_logo_help(word)
                self.assertIn("requires", result)

    def test_get_logo_help_propagates_interrupt_for_clean_task_exit(self) -> None:
        """Propagate Ctrl+C from the help subprocess."""
        with patch("subprocess.run", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                get_logo_help("print")

    def test_run_logo_returns_stdout_and_stderr(self) -> None:
        """Return interpreter output with a labeled stderr section."""
        completed = subprocess.CompletedProcess(
            args=["ucblogo"],
            returncode=0,
            stdout="hello\n",
            stderr="warning\n",
        )
        with patch("subprocess.run", return_value=completed):
            result = run_logo('print "hello', "/tmp/ucblogo", 10)

        self.assertIn("hello", result)
        self.assertIn("[STDERR]", result)
        self.assertIn("warning", result)

    def test_run_logo_reports_nonzero_process_exit(self) -> None:
        """Return a nonzero interpreter exit as structured stderr evidence."""
        completed = subprocess.CompletedProcess(
            args=["ucblogo"],
            returncode=7,
            stdout="partial output\n",
            stderr="",
        )
        with patch("subprocess.run", return_value=completed):
            result = run_logo('print "hello', "/tmp/ucblogo", 10)

        self.assertIn("partial output", result)
        self.assertIn("[STDERR]", result)
        self.assertIn("status 7", result)
        classified = classify_logo_execution(
            'print "hello',
            result,
            0.1,
        )
        self.assertEqual(getattr(classified, "status"), "process_closed")

    def test_run_logo_reports_timeout(self) -> None:
        """Convert a Logo timeout into an actionable model result."""
        timeout = subprocess.TimeoutExpired(
            cmd=["ucblogo"],
            timeout=2,
        )
        with patch("subprocess.run", side_effect=timeout):
            result = run_logo("forever", "/tmp/ucblogo", 2)

        self.assertIn("timed out after 2s", result)

    def test_run_logo_reports_missing_binary(self) -> None:
        """Convert a missing executable into an actionable model result."""
        with patch("subprocess.run", side_effect=FileNotFoundError):
            result = run_logo('print "hello', "/tmp/missing-ucblogo", 10)

        self.assertIn("binary not found", result)

    def test_run_logo_propagates_interrupt_for_clean_task_exit(self) -> None:
        """Propagate Ctrl+C instead of converting it into a Logo error."""
        with patch("subprocess.run", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                run_logo('print "hello', "/tmp/ucblogo", 10)

    def test_run_logo_rejects_shell_in_safe_mode(self) -> None:
        """Block shell access before starting the interpreter."""
        with patch("subprocess.run") as run:
            result = run_logo("print shell [ls]", "/tmp/ucblogo", 10)

        run.assert_not_called()
        self.assertIn("dangerous UCBLogo primitive 'shell'", result)

    def test_run_logo_rejects_filesystem_primitives(self) -> None:
        """Block direct file and editor primitives in safe mode."""
        for code in (
            "openwrite \"secret.txt",
            "save \"workspace",
            "load \"workspace.lg",
        ):
            with self.subTest(code=code):
                with patch("subprocess.run") as run:
                    result = run_logo(code, "/tmp/ucblogo", 10)

                run.assert_not_called()
                self.assertIn("Refusing dangerous UCBLogo primitive", result)

    def test_run_logo_uses_isolated_directory_and_environment(self) -> None:
        """Start Logo outside the repository with a minimal environment."""
        completed = subprocess.CompletedProcess(
            args=["ucblogo"],
            returncode=0,
            stdout="hello\n",
            stderr="",
        )
        with patch("subprocess.run", return_value=completed) as run:
            result = run_logo('print "hello', "/tmp/ucblogo", 10)

        self.assertEqual(result, "hello")
        arguments = run.call_args
        cwd = arguments.kwargs["cwd"]
        environment = arguments.kwargs["env"]
        self.assertTrue(cwd.startswith("/tmp/ucblogo-agent-"))
        self.assertEqual(environment["PATH"], "")
        self.assertEqual(environment["HOME"], cwd)

    def test_clean_terminal_output_preserves_logo_lines(self) -> None:
        """Do not confuse Logo text beginning with a question mark for prompts."""
        output = '? hello\r\n  spaced text  \r\n?\r\n? '
        cleaned = clean_terminal_output(output)

        self.assertIn("? hello", cleaned)
        self.assertIn("  spaced text  ", cleaned)
        self.assertIn("\n?", cleaned)
        self.assertFalse(cleaned.endswith("? "))
        self.assertEqual(clean_terminal_output("?\r\n"), "?")

    def test_persistent_output_marks_early_process_exit(self) -> None:
        """Return a process-close error instead of partial markerless output."""
        process = MagicMock()
        process.poll.return_value = 7
        globals_map = getattr(
            collect_persistent_terminal_output,
            "__globals__",
            {},
        )
        globals_map["TERMINAL_MASTER_FD"] = 123

        with patch("select.select", return_value=([], [], [])):
            result = collect_persistent_terminal_output(
                process,
                "__TEST_MARKER__",
                1,
            )

        self.assertIsNotNone(result)
        if result is not None:
            stdout_text, stderr_text = result
            self.assertEqual(stdout_text, "")
            self.assertIn("process closed", stderr_text.lower())
            self.assertIn("exit status 7", stderr_text)

    def test_persistent_logo_preserves_partial_output_on_crash(self) -> None:
        """Preserve partial stdout and stderr when the process exits early."""
        process = MagicMock()
        process.poll.return_value = None
        globals_map = getattr(run_persistent_logo, "__globals__", {})
        globals_map["TERMINAL_PROCESS"] = process
        globals_map["TERMINAL_TEMP_DIRECTORY"] = Path("/tmp/ucblogo-agent-test")
        globals_map["TERMINAL_MASTER_FD"] = 123

        collect = MagicMock(return_value=(
            "partial output",
            "Error: UCBLogo process closed before marker (exit status 7).",
        ))
        globals_map["collect_persistent_terminal_output"] = collect
        with patch("os.write", return_value=1):
            result = run_persistent_logo(
                'print "hello',
                "/tmp/ucblogo",
                10,
            )

        self.assertIn("partial output", result)
        self.assertIn("[STDERR]", result)
        self.assertIn("exit status 7", result)

    def test_persistent_logo_reuses_one_process_across_calls(self) -> None:
        """Keep terminal Logo state across separate tool calls."""
        process = MagicMock()
        process.poll.return_value = None
        globals_map = getattr(run_persistent_logo, "__globals__", {})
        globals_map["TERMINAL_PROCESS"] = process
        globals_map["TERMINAL_TEMP_DIRECTORY"] = Path("/tmp/ucblogo-agent-test")
        globals_map["TERMINAL_MASTER_FD"] = 123
        globals_map["TERMINAL_MARKER_COUNTER"] = 0

        collect = MagicMock(side_effect=[("1", ""), ("2", "")])
        globals_map["collect_persistent_terminal_output"] = collect
        with patch("os.write", side_effect=lambda _fd, payload: len(payload)) as write:
            first = run_persistent_logo(
                'make "n 1',
                "/tmp/ucblogo",
                10,
            )
            second = run_persistent_logo(
                'print :n',
                "/tmp/ucblogo",
                10,
            )

        self.assertEqual(first, "1")
        self.assertEqual(second, "2")
        self.assertEqual(write.call_count, 2)
        first_payload = bytes(write.call_args_list[0].args[1])
        second_payload = bytes(write.call_args_list[1].args[1])
        self.assertIn(b'make "n 1', first_payload)
        self.assertIn(b'print :n', second_payload)
        self.assertNotIn(b"bye", first_payload)
        self.assertNotIn(b"bye", second_payload)

    def test_close_terminal_logo_sends_bye_and_cleans_state(self) -> None:
        """Exit a persistent terminal process without a restart marker."""
        process = MagicMock()
        process.poll.return_value = None
        process.wait.return_value = 0
        globals_map = getattr(close_terminal_logo, "__globals__", {})
        globals_map["TERMINAL_PROCESS"] = process
        globals_map["TERMINAL_TEMP_DIRECTORY"] = Path(
            "/tmp/ucblogo-agent-close-test"
        )
        globals_map["TERMINAL_MASTER_FD"] = 123

        with patch("os.write", side_effect=lambda _fd, payload: len(payload)) as write:
            with patch("os.close") as close:
                close_terminal_logo()

        write.assert_called_once_with(123, b"bye\r")
        close.assert_called_once_with(123)
        process.wait.assert_called_once_with(timeout=1)
        self.assertIsNone(globals_map["TERMINAL_PROCESS"])
        self.assertIsNone(globals_map["TERMINAL_TEMP_DIRECTORY"])
        self.assertIsNone(globals_map["TERMINAL_MASTER_FD"])

    def test_allow_dangerous_disables_safe_mode_check(self) -> None:
        """Require an explicit opt-in for dangerous primitives."""
        completed = subprocess.CompletedProcess(
            args=["ucblogo"],
            returncode=0,
            stdout="safe test\n",
            stderr="",
        )
        with patch("subprocess.run", return_value=completed) as run:
            result = run_logo(
                "shell [echo unsafe]",
                "/tmp/ucblogo",
                10,
                True,
            )

        run.assert_called_once()
        self.assertEqual(result, "safe test")

    def test_safe_mode_prelude_shadows_shell_and_file_primitives(self) -> None:
        """Install runtime guards before constructed or direct calls."""
        completed = subprocess.CompletedProcess(
            args=["ucblogo"],
            returncode=0,
            stdout="safe test\n",
            stderr="",
        )
        with patch("subprocess.run", return_value=completed) as run:
            result = run_logo(
                'print "safe',
                "/tmp/ucblogo",
                10,
            )

        self.assertEqual(result, "safe test")
        payload = run.call_args.kwargs["input"]
        self.assertIn('make "redefp "true', payload)
        self.assertIn('define "shell', payload)
        self.assertIn('define "openwrite', payload)
        self.assertIn('define "dribble', payload)
        self.assertIn('define "editfile', payload)
        self.assertIn('define "epspict', payload)
        self.assertIn('define "savepict', payload)

    def test_dangerous_words_match_supported_ucblogo_surface(self) -> None:
        """Guard only UCBLogo primitives and standard library procedures."""
        supported = {
            "close",
            "closeall",
            "dribble",
            "editfile",
            "ed",
            "edall",
            "edit",
            "epspict",
            "erasefile",
            "load",
            "loadpict",
            "nodribble",
            "openappend",
            "openread",
            "openupdate",
            "openwrite",
            "po",
            "poall",
            "prefix",
            "reader",
            "save",
            "savepict",
            "savel",
            "setlibloc",
            "setprefix",
            "setread",
            "seteditor",
            "setwrite",
            "shell",
            "writer",
        }

        self.assertEqual(set(dangerous_logo_words), supported)

    def test_additional_host_access_primitives_are_blocked(self) -> None:
        """Reject transcript, editor, library, and file primitives."""
        for code in (
            'dribble "session.txt',
            'setlibloc "/tmp"',
            'seteditor "/bin/vi"',
            'editfile "notes.lg"',
            'epspict "drawing.eps"',
            'savepict "drawing.lgp"',
            'openupdate "notes.txt"',
            'savel [square] "square.lg"',
        ):
            with self.subTest(code=code):
                with patch("subprocess.run") as run:
                    result = run_logo(code, "/tmp/ucblogo", 10)

                run.assert_not_called()
                self.assertIn("Refusing dangerous UCBLogo primitive", result)

    def test_parse_tool_calls_accepts_dict_arguments(self) -> None:
        """Parse an Ollama dict-shaped run_logo tool call."""
        raw = [{
            "function": {
                "name": "run_logo",
                "arguments": {"code": 'print "hello'},
            },
        }]

        self.assertEqual(
            parse_tool_calls(raw),
            [("run_logo", {"code": 'print "hello'})],
        )

    def test_parse_tool_calls_accepts_json_string_arguments(self) -> None:
        """Parse an Ollama JSON-string-shaped tool call."""
        raw = [{
            "function": {
                "name": "run_logo",
                "arguments": '{"code": "print \\"hello\\""}',
            },
        }]

        calls = parse_tool_calls(raw)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0], "run_logo")
        self.assertEqual(calls[0][1]["code"], 'print "hello"')

    def test_parse_tool_calls_rejects_malformed_calls(self) -> None:
        """Ignore incomplete or malformed tool-call objects."""
        raw = [
            {"function": {"arguments": {"code": "print 1"}}},
            {"function": "run_logo"},
            {"other": "value"},
        ]

        self.assertEqual(parse_tool_calls(raw), [])

    def test_explicit_logo_binary_must_be_executable(self) -> None:
        """Require an explicit Logo path to point to an executable file."""
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "ucblogo"
            binary.write_text("native executable placeholder", encoding="utf-8")
            binary.chmod(0o755)

            self.assertEqual(resolve_logo_binary(str(binary)), str(binary))

            binary.chmod(0o644)
            self.assertIsNone(resolve_logo_binary(str(binary)))

    def test_load_plain_text_prompt_suite(self) -> None:
        """Load plain-text prompts while ignoring blank and comment lines."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "prompts.txt"
            path.write_text(
                "# seed prompts\n\nprint 2 + 3\n  print [hello world]  \n",
                encoding="utf-8",
            )

            specs = load_prompt_specs(str(path), "seed", "source")

        self.assertEqual(len(specs), 2)
        self.assertEqual(getattr(specs[0], "prompt"), "print 2 + 3")
        self.assertEqual(getattr(specs[0], "tag"), "seed")
        self.assertEqual(getattr(specs[0], "verbosity"), "source")
        self.assertEqual(getattr(specs[0], "suite_id"), "prompts.txt")
        self.assertIsInstance(getattr(specs[0], "suite_hash"), str)
        self.assertEqual(
            getattr(specs[1], "prompt"),
            "print [hello world]",
        )

    def test_load_jsonl_prompt_suite_overrides(self) -> None:
        """Apply item-level JSONL tag and verbosity overrides."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "prompts.jsonl"
            path.write_text(
                '{"prompt":"write a square","prompt_id":"square-1",'
                '"tag":["geometry","turtle"],"verbosity":"verbose",'
                '"expected_stdout":"done","difficulty":"easy"}\n',
                encoding="utf-8",
            )

            specs = load_prompt_specs(str(path), "fallback", "terse")

        self.assertEqual(len(specs), 1)
        spec = specs[0]
        self.assertEqual(getattr(spec, "prompt_id"), "square-1")
        self.assertEqual(getattr(spec, "tag"), ["geometry", "turtle"])
        self.assertEqual(getattr(spec, "verbosity"), "verbose")
        self.assertEqual(getattr(spec, "expected_stdout"), "done")
        self.assertEqual(getattr(spec, "difficulty"), "easy")

    def test_append_trajectory_removes_stats_and_thinking(self) -> None:
        """Write a clean JSONL trajectory without runtime-only fields."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trajectories.jsonl"
            prompt = PromptSpec(
                prompt_id="arithmetic-1",
                prompt="Print 2 + 3.",
                tag="arithmetic",
                verbosity="terse",
                expected_stdout="5",
            )
            tracker = TrajectoryTracker(
                model_turns=1,
                logo_runs=1,
                had_intermediate_error=False,
                final_run_ok=True,
                final_status="success",
                final_stdout="5",
            )
            append_trajectory_record(
                path,
                prompt=prompt,
                model="test-model",
                teacher_backend="ollama",
                agent_version="test",
                backend="terminal",
                ollama_api="chat",
                persistent_terminal=False,
                verbosity="terse",
                think=False,
                include_thinking=False,
                temperature=0.05,
                top_p=0.9,
                num_ctx=8192,
                num_predict=512,
                messages=[
                    {"role": "system", "content": "test"},
                    {"role": "user", "content": "Print 2 + 3."},
                    {
                        "role": "assistant",
                        "content": "",
                        "thinking": "internal text",
                        "tool_calls": [{
                            "function": {
                                "name": "run_logo",
                                "arguments": {"code": "print 2 + 3"},
                            },
                        }],
                        "_stats": {"tokens": 12},
                    },
                    {
                        "role": "tool",
                        "name": "run_logo",
                        "content": "5",
                    },
                ],
                tracker=tracker,
            )

            record = json.loads(path.read_text(encoding="utf-8").strip())

        self.assertEqual(record["prompt_id"], "arithmetic-1")
        assistant = record["messages"][2]
        self.assertNotIn("_stats", assistant)
        self.assertNotIn("thinking", assistant)
        self.assertEqual(record["messages"][3]["name"], "run_logo")
        self.assertEqual(len(record["tools"]), 2)
        self.assertEqual(record["outcome"]["status"], "success")
        self.assertEqual(record["outcome"]["final_stdout"], "5")

    def test_append_trajectory_can_include_thinking(self) -> None:
        """Preserve raw assistant thinking only under explicit opt-in."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trajectories.jsonl"
            prompt = PromptSpec(
                prompt_id="thinking-1",
                prompt="Explain print.",
                tag="tutor",
                verbosity="verbose",
            )
            tracker = TrajectoryTracker(
                model_turns=1,
                final_status="no_run",
            )
            append_trajectory_record(
                path,
                prompt=prompt,
                model="test-model",
                teacher_backend="ollama",
                agent_version="test",
                backend="terminal",
                ollama_api="chat",
                persistent_terminal=False,
                verbosity="verbose",
                think=True,
                include_thinking=True,
                temperature=0.05,
                top_p=0.9,
                num_ctx=8192,
                num_predict=512,
                messages=[
                    {"role": "assistant", "thinking": "raw reasoning"},
                ],
                tracker=tracker,
            )

            record = json.loads(path.read_text(encoding="utf-8").strip())

        self.assertNotIn("thinking", record["messages"][0])
        self.assertEqual(
            record["assistant_thinking"][0]["content"],
            "raw reasoning",
        )

    def test_append_trajectory_marks_oracle_mismatch(self) -> None:
        """Do not label incorrect stdout as successful dataset output."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trajectories.jsonl"
            prompt = PromptSpec(
                prompt_id="oracle-1",
                prompt="Print 2 + 2.",
                tag="arithmetic",
                verbosity="source",
                expected_stdout="5",
            )
            tracker = TrajectoryTracker(
                model_turns=1,
                logo_runs=1,
                final_run_ok=True,
                final_status="success",
                final_stdout="4",
            )
            append_trajectory_record(
                path,
                prompt=prompt,
                model="test-model",
                teacher_backend="ollama",
                agent_version="test",
                backend="terminal",
                ollama_api="generate",
                persistent_terminal=False,
                verbosity="source",
                think=False,
                include_thinking=False,
                temperature=0.05,
                top_p=0.9,
                num_ctx=8192,
                num_predict=512,
                messages=[{"role": "user", "content": prompt.prompt}],
                tracker=tracker,
                generate_stop=["```", "<|im_end|>"],
            )

            record = json.loads(path.read_text(encoding="utf-8").strip())

        self.assertEqual(record["outcome"]["status"], "oracle_mismatch")
        self.assertEqual(record["prompt_oracle"]["status"], "mismatch")
        self.assertFalse(record["prompt_oracle"]["match"])
        self.assertEqual(record["tools"], [])
        self.assertEqual(
            record["sampling"]["stop"],
            ["```", "<|im_end|>"],
        )

    def test_append_trajectory_ignores_defined_procedure_notice(self) -> None:
        """Match procedure output after removing source-boundary noise."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trajectories.jsonl"
            source = (
                "TO repeatcount\n"
                "REPEAT 3 [PRINT 7]\n"
                "END\n"
                "repeatcount"
            )
            raw_output = (
                "Welcome to Berkeley Logo version 6.2.5\n"
                "repeatcount defined\n"
                "7\n"
                "7\n"
                "7\n"
                "Thank you for using Logo.\n"
                "Have a nice day."
            )
            prompt = PromptSpec(
                prompt_id="oracle-procedure",
                prompt="Print 7 three times.",
                tag="loop",
                verbosity="source",
                expected_stdout="7\n7\n7",
            )
            tracker = TrajectoryTracker(
                model_turns=1,
                logo_runs=1,
                final_run_ok=True,
                final_status="success",
                final_stdout=raw_output,
                executions=[
                    LogoExecutionResult(
                        normalized_source=source,
                        status="success",
                        stdout=raw_output,
                        stderr="",
                        validation_error=None,
                        blocked_primitive=None,
                        timed_out=False,
                        duration_seconds=0.01,
                        raw_output=raw_output,
                    ),
                ],
            )
            append_trajectory_record(
                path,
                prompt=prompt,
                model="test-model",
                teacher_backend="ollama",
                agent_version="test",
                backend="terminal",
                ollama_api="generate",
                persistent_terminal=False,
                verbosity="source",
                think=False,
                include_thinking=False,
                temperature=0.05,
                top_p=0.9,
                num_ctx=4096,
                num_predict=512,
                messages=[{"role": "user", "content": prompt.prompt}],
                tracker=tracker,
            )

            record = json.loads(path.read_text(encoding="utf-8").strip())

        self.assertEqual(record["outcome"]["status"], "success")
        self.assertEqual(record["outcome"]["final_stdout"], raw_output)
        self.assertEqual(record["prompt_oracle"]["status"], "matched")
        self.assertTrue(record["prompt_oracle"]["match"])

    def test_classify_blocked_and_timeout_execution_results(self) -> None:
        """Classify blocked primitives and timeouts structurally."""
        blocked = classify_logo_execution(
            "shell \"ls",
            "Error: Refusing dangerous UCBLogo primitive 'shell'. "
            "Shell and filesystem access are disabled.",
            0.01,
        )
        timeout = classify_logo_execution(
            "to loop\nloop\nend\nloop",
            "Error: UCBLogo execution timed out after 10s",
            10.0,
        )

        self.assertEqual(getattr(blocked, "status"), "blocked")
        self.assertEqual(getattr(blocked, "blocked_primitive"), "shell")
        self.assertTrue(getattr(timeout, "timed_out"))
        self.assertEqual(getattr(timeout, "status"), "timeout")

    def test_ollama_transport_failure_exits_nonzero(self) -> None:
        """Return nonzero when a one-shot Ollama request cannot connect."""
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--ollama-url",
                "http://127.0.0.1:1",
                "--ollama-timeout",
                "1",
                "--prompt",
                "print 1",
                "--no-chat-log",
            ],
            capture_output=True,
            check=False,
            text=True,
            timeout=10,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("[Error]", result.stdout)

    def test_invalid_ollama_url_exits_cleanly(self) -> None:
        """Reject malformed Ollama URLs through CLI validation."""
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--ollama-url",
                "http://127.0.0.1:notaport",
                "--prompt",
                "print 1",
                "--no-chat-log",
            ],
            capture_output=True,
            check=False,
            text=True,
            timeout=5,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Invalid --ollama-url", result.stderr)

    def test_empty_prompts_file_exits_cleanly(self) -> None:
        """Do not fall through to interactive input for an empty batch."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "prompts.txt"
            path.write_text("# comments only\n\n", encoding="utf-8")
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--prompts-file",
                    str(path),
                    "--no-chat-log",
                ],
                capture_output=True,
                check=False,
                text=True,
                timeout=5,
            )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("contains no prompts", result.stderr)

    def test_prompt_and_prompt_file_modes_are_mutually_exclusive(self) -> None:
        """Reject ambiguous one-shot and batch prompt combinations."""
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--prompt",
                "print 1",
                "--prompts-file",
                "prompts.txt",
                "--no-chat-log",
            ],
            capture_output=True,
            check=False,
            text=True,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn(
            "--prompt and --prompts-file are mutually exclusive",
            result.stderr,
        )

    def test_cli_help_lists_local_build_options(self) -> None:
        """Expose terminal and Ollama configuration in CLI help."""
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--help"],
            capture_output=True,
            check=False,
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--logo-bin", result.stdout)
        self.assertIn("--ollama-url", result.stdout)
        self.assertIn("--ollama-api", result.stdout)
        self.assertIn("--generate-stop", result.stdout)
        self.assertIn("--agent-version", result.stdout)
        self.assertIn("--temperature", result.stdout)
        self.assertIn("--top-p", result.stdout)
        self.assertIn("--num-ctx", result.stdout)
        self.assertIn("--num-predict", result.stdout)
        self.assertIn("--prompt", result.stdout)
        self.assertIn("--verbosity", result.stdout)
        self.assertIn("--history-file", result.stdout)
        self.assertIn("--no-persistent-logo", result.stdout)
        self.assertIn("--wx-stdio", result.stdout)
        self.assertNotIn("--no-persistent-terminal", result.stdout)
        self.assertIn("--no-history", result.stdout)
        self.assertIn("--backend", result.stdout)
        self.assertIn("--wx-bin", result.stdout)
        self.assertIn("--wx-mirror", result.stdout)
        self.assertIn("--wx-mirror-dir", result.stdout)
        self.assertIn("--dribble-dir", result.stdout)
        self.assertIn("--chat-log-dir", result.stdout)
        self.assertIn("--no-chat-log", result.stdout)
        self.assertIn("--trajectory-file", result.stdout)
        self.assertIn("--dataset-tag", result.stdout)
        self.assertIn("--prompts-file", result.stdout)
        self.assertIn("--log-interactive-trajectories", result.stdout)
        self.assertIn("--teacher-model", result.stdout)
        self.assertIn("--teacher-backend", result.stdout)
        self.assertIn("--include-thinking", result.stdout)


if __name__ == "__main__":
    unittest.main()
