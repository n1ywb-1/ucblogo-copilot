# UCBLogo Agent User Manual

The UCBLogo Agent is an optional local AI assistant for people who already
know UCBLogo. It runs a chat model through Ollama, sends the model's Logo
source to UCBLogo, and returns the result.

This manual is for people who have never used an AI model before. It assumes
that you know basic UCBLogo concepts such as `print`, procedures, `repeat`,
`:variables`, lists, and turtle commands.

## What The Agent Can Do

The agent:

- runs a local Ollama model on your computer;
- looks up bundled UCBLogo help text for individual Logo words;
- executes UCBLogo source in the Unix terminal backend;
- optionally sends UCBLogo source to a live wxWidgets window on Linux/X11;
- saves a timestamped Markdown chat log for every conversation;
- keeps readline prompt history for the terminal chat;
- displays model, token, latency, and Ollama context information; and
- blocks shell and filesystem primitives unless you explicitly enable them.

The agent is a separate tool from UCBLogo itself. You can use UCBLogo normally
whether or not you install Ollama or use this script.

## High-Level Data Flow

The agent sits between the person, the language model, and UCBLogo. Ollama
does not execute Logo directly: it returns ordinary text or, in chat mode, a
tool call, and the agent sends executable source to the selected Logo backend.

```mermaid
flowchart TD
    U["Person<br/>prompt or dictated text"]
    A["logo-agent.py<br/>validate, route, and log"]
    O["Ollama /api/chat or /api/generate"]
    L["UCBLogo<br/>terminal process<br/>or wx window"]

    U -->|prompt| A
    A -->|chat history and tools, or stateless generate prompt| O
    O -->|source, prose, or tool call| A
    A -->|run_logo call| L
    L -->|output or dribble| A
    A -->|tool result| O
    O -->|final reply| A
    A -->|answer| U
```

With the default URL, Ollama is local at `http://localhost:11434/api/chat`.
Auto mode uses `/api/generate` for `--verbosity source` and `/api/chat` for
terse or verbose responses. A custom `--ollama-url` changes which Ollama host
or endpoint receives requests. The UCBLogo executable remains local in both
backends.

Use `--ollama-api generate` for stateless source or prose generation on
every verbosity mode, or `--ollama-api chat` to keep function/tool calling
enabled. Use repeatable `--generate-stop TEXT` options to stop generated
output at a known marker. Source mode does not send tool schemas and emits
source directly for the host agent to execute.

## Using The Agent As Assistive Technology

The agent can be used as a text interface for "talking to the turtle." It does
not contain a microphone or a speech recognizer. Instead, it accepts text
entered by:

- keyboard;
- an operating-system speech-to-text feature;
- a copy-and-paste communication aid;
- an on-screen keyboard;
- or another local input application.

When a speech or accessibility tool produces text, use that text as the agent
prompt. The local Ollama model can translate the request into UCBLogo source,
test it, and report or draw the result. Speech recognition services are
separate from Ollama: check the privacy settings of your speech service if
spoken text must remain on the same computer.

### Example: Talk To The Turtle

Use the terminal backend for a text or arithmetic result:

```sh
python3 scripts/logo-agent.py \
  --logo-bin "/absolute/path/to/ucblogo" \
  --prompt "Print 3 plus 4." \
  --verbosity source \
  --num-predict 128
```

Use the Linux/X11 wx backend for a graphic turtle:

```sh
python3 scripts/logo-agent.py \
  --backend wx \
  --wx-bin "/absolute/path/to/ucblogo" \
  --prompt "clearscreen setpc 1 repeat 4 [fd 80 rt 90]" \
  --verbosity source \
  --num-predict 128
```

The speech-to-text phrase could be:

```text
Draw a square 100 turtle steps on each side. Clear the drawing first.
```

The agent may translate that request to:

```logo
clearscreen
repeat 4 [forward 100 right 90]
```

The text appears in the agent conversation. A terminal request returns text,
while a wx request draws in the UCBLogo window. The same spoken or dictated
intent can therefore be expressed as ordinary Logo, with the result checked in
the appropriate backend.

To keep terminal execution authoritative and also send the same complete Logo
source to a wx turtle display, enable the render mirror:

```sh
python3 scripts/logo-agent.py \
  --logo-bin "/absolute/path/to/terminal-ucblogo" \
  --wx-bin "/absolute/path/to/wx-ucblogo" \
  --wx-mirror \
  --prompt "Draw a flower with 36 short curved petals." \
  --verbosity source \
  --num-predict 128
```

The terminal interpreter still supplies the result, retry decision, and
trajectory outcome. After a successful terminal execution, the agent writes
the exact complete source to a file polled by wx. The wx bootstrap enters Logo
`FULLSCREEN` mode, runs everything, and restores `FULLSCREEN`; it sends no
ACK/NAK and its text output is ignored. This uses Logo's own fullscreen
graphics view, not an operating-system fullscreen window.

Use `--wx-mirror-dir PATH` when you want the handoff file in a particular
directory. The mirror requires a working X11 display, which can be supplied
with `--wx-display` or by launching the command under Xvfb for unattended use.

### Accessibility Patterns

For a screen reader or terminal reader:

- use the terminal backend;
- keep `--verbosity verbose` or `--verbosity terse` instead of source-only
  output;
- keep chat logging enabled and read the Markdown log after a run; and
- use the actual UCBLogo output as the result, not only the model's summary.

For a user with limited fine-motor ability:

- use operating-system dictation or an on-screen keyboard;
- keep an interactive session open so each request is a short sentence;
- use `--prompt` and a shortcut or script for frequent requests; and
- avoid `--allow-dangerous-logo`, which adds unnecessary risk.

For a user with low vision:

- use the wx turtle window for graphics;
- increase the UCBLogo text size and operating-system display scale;
- keep `--verbosity verbose` when a text description is helpful; and
- use chat and dribble logs to review exact commands.

For a user who needs predictable wording:

- use `--verbosity source` for short, source-focused answers;
- name the procedure, size, and pen state in each request;
- ask for the final turtle position and heading when it matters; and
- use a small model or a shorter prompt if speech-to-text output is noisy.

The agent is an assistive interface, not a medical or safety device. A local
model can misunderstand speech, numbers, units, or ambiguous words. Verify
the generated Logo and result before using a drawing for navigation, learning
assessment, physical equipment, or any safety-sensitive purpose.

## Safety And Limits

Start with the default restrictions. Shell, editor, transcript, library-path,
and filesystem primitives are blocked, including `shell`, `load`, `save`,
`erasefile`, `openwrite`, `dribble`, `editfile`, and `seteditor`.

Do not use `--allow-dangerous-logo` unless you understand the command and
accept the risk. A model can produce source that affects files or processes
when that option is enabled.

With the default `http://localhost:11434/api/chat` endpoint, Ollama and UCBLogo
run locally. The agent accepts a custom `--ollama-url`, however, and sends the
prompt, generated source, tool results, and following conversation turns to
that configured endpoint. Verify the server and privacy policy before using a
nonlocal URL. Chat and wx dribble files are stored on your computer.

## Choose A Model First

A model has to fit in memory and support tool calls reliably. The default
model in `scripts/logo-agent.py` is:

```text
hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL
```

This is a 35-billion-parameter model in a 17 GB example local installation.
It is not the smallest or fastest choice. Use it only if a model
recommendation and your system memory confirm that it is appropriate.

If you have never selected a model, ask Google AI, ChatGPT, or another
model-recommendation service for help. Copy the prompt below into the service
and fill in every bracketed field.

### Model Recommendation Prompt

```text
I need a local Ollama model for a UCBLogo programming assistant.

My computer:
- Operating system: [Linux distribution and version, macOS version, or Windows version plus WSL distribution]
- CPU: [make, model, and core count]
- System RAM: [amount in GB]
- GPU: [make and model, or "none"]
- GPU VRAM: [amount in GB, or "none"]
- Free disk space: [amount in GB]
- Python version: [output of python3 --version in the environment that will run the agent]
- Ollama version: [output of ollama --version]
- UCBLogo target: [Linux or macOS terminal, or Linux wxWidgets/X11]

The agent is scripts/logo-agent.py. It supports Ollama's native
`/api/generate` endpoint for source-oriented bulk generation and `/api/chat`
streaming for function/tool-call trajectories. It needs a model that can:

- follow exact UCBLogo dialect rules;
- call a get_logo_help tool for primitive syntax;
- call a run_logo tool for testing;
- return complete procedures with TO and END on separate lines;
- use :name for variables and "word for literal words;
- use PRINT or SHOW for results;
- repair code after an actual UCBLogo error; and
- keep responses brief and avoid shell or filesystem primitives.

Please recommend three Ollama model tags that are available through
`ollama pull`. Rank them for:

1. my memory and disk limits;
2. reliable tool/function calling;
3. UCBLogo coding accuracy;
4. response speed;
5. RAM or VRAM fitting with room for the operating system.

Do not recommend a cloud-only API. Do not recommend a model that is likely to
leave less than 2 GB of system RAM free, and do not count my GPU VRAM as
free if Ollama will be using CPU memory on this machine.

For each recommendation, give:
- the Ollama pull command;
- approximate download size;
- approximate RAM or VRAM use;
- a short reason why it fits this UCBLogo workload;
- the risk of weak tool-call support; and
- a smaller fallback model.

Prefer a stable, commonly available Ollama model tag. If tool calling is
uncertain for a tag, say so explicitly.
```

## Install Ollama

Keep Ollama running while using the agent. Ollama normally serves a local API
at `http://localhost:11434`.

### Linux

Use the official Ollama Linux installer:

```sh
curl -fsSL https://ollama.com/install.sh | sh
```

Verify it:

```sh
ollama --version
curl --fail http://localhost:11434/api/tags
```

If Ollama is not running, start it in a separate terminal:

```sh
ollama serve
```

Leave that terminal open while the agent runs.

### macOS

Install Ollama with Homebrew:

```sh
brew install --cask ollama
```

Alternatively, download the macOS application from
<https://ollama.com/download>.

Open the Ollama application once, verify the command, and leave it running:

```sh
ollama --version
ollama list
```

### Windows

In PowerShell or Command Prompt, install Ollama:

```powershell
winget install Ollama.Ollama
```

Close and reopen the terminal after installation. Start Ollama through the
Windows application or verify it in a terminal:

```powershell
ollama --version
ollama list
```

The official Windows installer is also available at
<https://ollama.com/download>.

Installing Ollama on Windows does not make the current agent script a native
Windows program. `logo-agent.py` imports Unix
`termios` and uses `select`/pseudo-terminal process control. Run the agent and
build UCBLogo inside a Unix-like environment such as WSL, or use Linux or
macOS. Do not pass a native `ucblogo.exe` path to the Python script unless you
have separately verified a compatible Unix process environment.

## Get A Model

Replace `MODEL-TAG` with the exact Ollama tag recommended by your system
check or model-recommendation service:

```sh
ollama pull MODEL-TAG
ollama list
```

Test the model once:

```sh
ollama run MODEL-TAG
```

At the model prompt, type `print "hello`? That text is an Ollama prompt, not
UCBLogo source. Use a plain sentence instead:

```text
Explain UCBLogo variables in one sentence.
```

Type `/bye` to leave the model prompt.

To keep the model out of the agent until its first request, skip `ollama run`.
The agent calls Ollama automatically.

You can load and test the script's default model with:

```sh
ollama pull hf.co/unsloth/Qwen3.5-35B-A3B-GGUF:UD-Q3_K_XL
```

Use that only after the model fits your machine. The agent uses this tag by
default, so passing `--model` is optional.

## Prepare The Repository

Get the host repository and its UCBLogo submodule:

```sh
git clone --recurse-submodules https://github.com/n1ywb-1/ucblogo-copilot.git
cd ucblogo-copilot
git submodule sync --recursive
git submodule update --init --recursive
```

Python 3.10 or newer is required by the agent's type syntax. The script uses
only Python standard-library modules, but some of those modules are Unix-only.
The current as-built script supports Linux and macOS terminal use, plus
Linux/X11 wx use. Native Windows Python is not supported.

## Build Or Locate UCBLogo

The agent needs an executable UCBLogo binary. Pass its absolute path with
`--logo-bin` for the terminal backend or `--wx-bin` for the wx backend.
Relative paths are not reliable because the terminal backend runs UCBLogo
from a temporary working directory.

The two backends currently have different UCBLogo source requirements:

| Backend | Required UCBLogo build |
| --- | --- |
| Terminal | A normal, compatible UCBLogo terminal build. No special branch is required. |
| wxWidgets on Linux/X11 | Build from [`n1ywb-1/copilot/dribble-flush-sync`](https://github.com/n1ywb-1/ucblogo-code/tree/copilot/dribble-flush-sync), which contains the per-line dribble flush/sync support used by the agent. |

The terminal backend starts one persistent headless UCBLogo process and
reuses it across requests in the same agent session. Use
`--no-persistent-logo` to start a fresh process for each `run_logo` call.
The wx backend watches a persistent dribble transcript to retrieve output from
the live GUI. Standard UCBLogo branches may buffer dribble data, so their wx
output can appear missing or stale to the agent. The published branch above
includes the required
[`Flush and sync dribble output per line`](https://github.com/n1ywb-1/ucblogo-code/commit/1587d39731d800f6c0a193376d25a10153b0fda6)
patch.

### Unix Terminal On Linux

Use a normal UCBLogo checkout for the terminal backend. For example, from the
host repository root on a standard source branch:

```sh
cd ucblogo-code
autoreconf --install
./configure \
  --disable-wx \
  --disable-x11 \
  --enable-objects \
  --enable-gitid \
  --disable-docs
make regenerate-help-index
make
```

The executable is then:

```text
/absolute/path/to/ucblogo-copilot/ucblogo-code/ucblogo
```

The repository's macOS setup is in the
[main README](../README.md#native-terminal-quick-start). Follow the macOS
build package instructions and use the resulting absolute executable path.

Native Windows terminal execution is not supported by the current agent
script. To use Windows hardware, run the agent, Python, and a Linux UCBLogo
build inside WSL, then configure `--ollama-url` as needed so WSL can reach the
chosen Ollama endpoint.

You can set the binary once instead of repeating `--logo-bin`:

```sh
export UCBLOGO_BIN="/absolute/path/to/ucblogo"
```

### wxWidgets On Linux

The wx backend requires the published dribble branch. Clone it separately so
you do not replace the branch or working tree used for ordinary terminal or
interpreter development:

```sh
git clone --branch copilot/dribble-flush-sync \
  https://github.com/n1ywb-1/ucblogo-code.git \
  ucblogo-code-wx-agent
cd ucblogo-code-wx-agent
```

Install the wxWidgets and X11 tools described in
[README.md](../README.md#wxwidgets-quick-start), then build UCBLogo with wx
enabled:

```sh
autoreconf --install
./configure \
  --enable-wx \
  --enable-objects \
  --enable-gitid \
  --disable-docs
grep -Eq '^#define HAVE_WX 1$' config.h
make regenerate-help-index
make
```

The clone URL and branch are explicit so the resulting wx build includes the
dribble flush/sync patch. Switching back to an ordinary `master` or upstream
branch removes that patch unless it has been merged there.

The agent's wx backend uses `xdotool` and an X11 display. It is a Linux/X11
feature in this script. The current persistent GUI/dribble integration does
not support macOS or Windows.

Set the wx binary once:

```sh
export UCBLOGO_WX_BIN="/absolute/path/to/ucblogo-code/ucblogo"
```

### Experimental wx Limitations

The wx backend is an experimental Linux/X11 integration. Use it for
supervised drawing sessions and keep the Chat log and wx dribble as evidence.

- Window focus and keyboard injection are based on `xdotool`. The agent checks
  the active window, but focus can change after a check and text from
  `xdotool` can arrive outside UCBLogo. Do not run the agent unattended, and
  watch the live window while it sends source.
- A retry can replay earlier wx source lines. If a later line fails, a later
  attempt may repeat successful earlier procedures or drawing commands. Inspect
  the chat log and the live drawing before continuing.
- Source normalization may alter backslash-escaped whitespace in a quote word.
  The structural validator checks the normalized source path for some
  malformed responses, but it is not an UCBLogo parser.
- `Close` synchronizes and deactivates the host-side dribble copy, but it does
  not reliably send `nodribble`. The UCBLogo window may continue dribbling
  until the window or UCBLogo process closes. The dribble file remains useful
  as session evidence.
- Incremental wx dribble reads can split a UTF-8 character between polls.
  Split characters may appear as replacement characters in captured output
  until a complete poll can be decoded.

These limitations are specific to wx. The Unix terminal backend does not use
`xdotool` or a wx dribble, although model-generated source may still have Logo
syntax or semantic errors.

## Run A Terminal First Example

From the host repository root, run:

```sh
python3 scripts/logo-agent.py \
  --logo-bin "/absolute/path/to/ucblogo" \
  --prompt "Print 3 plus 4." \
  --verbosity terse
```

The model should generate a small UCBLogo instruction, the agent should
execute it, and the result should end with `7`.

Abridged output from the default persistent terminal run has this shape:

```text
[Attempt 1/5 - Running Logo]
print 3 + 4

Logo output:
7

Qwen: 7
```

The persistent interpreter's startup and shutdown text is consumed while the
agent establishes or closes the session, so the per-turn output contains the
command result rather than a fresh UCBLogo welcome banner on every request.
Pass `--no-persistent-logo` if you specifically want the earlier fresh-process
behavior, including the interpreter's normal startup and shutdown text.

Use `--prompt` for one request and then exit. Omit `--prompt` for an interactive
chat:

```sh
python3 scripts/logo-agent.py \
  --logo-bin "/absolute/path/to/ucblogo"
```

Type `exit` or press Ctrl+C to leave.

To use a model you selected:

```sh
python3 scripts/logo-agent.py \
  --model "MODEL-TAG" \
  --logo-bin "/absolute/path/to/ucblogo"
```

## Terminal Session Files

Terminal chat logs are Markdown files. The default location is:

```text
~/.cache/ucblogo-agent/chats/
```

Choose another location with:

```sh
python3 scripts/logo-agent.py \
  --logo-bin "/absolute/path/to/ucblogo" \
  --chat-log-dir "/absolute/path/to/chat-logs"
```

Disable chat logging with `--no-chat-log`.

Prompt history is kept at:

```text
~/.cache/ucblogo-agent/history
```

Use `--no-history` to disable prompt history. Use `--history-file` to choose
another history file.

By default, the terminal backend keeps one UCBLogo interpreter for the agent
session, so procedures and variables can remain available across requests. It
does not create a terminal dribble file. Pass `--no-persistent-logo` to start
and exit a separate interpreter for every `run_logo` call. The persistent wx
backend creates dribbles as described below.

## Run A wxWidgets First Example

The wx backend requires Linux/X11, `xdotool`, and a visible UCBLogo window.
From the host repository root:

```sh
export UCBLOGO_WX_BIN="/absolute/path/to/ucblogo-code/ucblogo"
python3 scripts/logo-agent.py \
  --backend wx \
  --wx-bin "$UCBLOGO_WX_BIN" \
  --prompt "Draw a square with 100-unit sides."
```

If UCBLogo is already running, the agent attaches to the visible
`Berkeley Logo` window. Otherwise it starts the wx executable.

The example sends Logo lines similar to:

```logo
clearscreen
repeat 4 [forward 100 right 90]
```

The live wx window used during manual verification looks like this:

![Live wx UCBLogo window drawing a 100-unit square](../screenshots/logo-agent/wx-square-live-window.png)

The live window starts a dribble, clears the graphics, enters the square
procedure, and leaves the turtle at the starting position:

```text
? dribble "/tmp/logo-agent-live-wx.log
? clearscreen
? repeat 4 [forward 100 right 90]
```

The agent's persistent dribble is normally stored in:

```text
~/.cache/ucblogo-agent/dribbles/
```

Choose another directory with:

```sh
python3 scripts/logo-agent.py \
  --backend wx \
  --wx-bin "/absolute/path/to/ucblogo" \
  --dribble-dir "/absolute/path/to/dribbles"
```

The agent prints both session file paths when it starts:

```text
Chat log: /home/user/.cache/ucblogo-agent/chats/ucblogo-chat-20261211-232921.md
wx dribble: /home/user/.cache/ucblogo-agent/dribbles/ucblogo-session-20261211-232921.log
```

The wx dribble and chat log are recoverable evidence. Keep them with a bug
report or test result.

## Change Response Style

The default response style is `terse`:

```text
--verbosity terse
```

Use source-only mode when you want only UCBLogo source:

```text
--verbosity source
```

Without an explicit `--num-predict`, source mode is limited to 32 generated
tokens; terse and verbose modes use 512. A one-line source request is a good
fit for the source default, but complete multi-line procedures may need a
larger explicit value such as `--num-predict 128`.

Use verbose mode for explanation and test guidance:

```text
--verbosity verbose
```

Source-only mode is intended for direct execution. The agent strips an
optional Markdown fence and validates balanced Logo lists and procedures
before running the source.

## Useful Command Options

| Option | Meaning |
| --- | --- |
| `--model MODEL` | Ollama model tag |
| `--prompt TEXT` | Send one request and exit |
| `--verbosity {source,terse,verbose}` | Response style |
| `--ollama-api {auto,chat,generate}` | Request API; auto uses generate for source |
| `--generate-stop TEXT` | Repeatable `/api/generate` stop marker |
| `--backend {terminal,wx}` | Execution backend |
| `--logo-bin PATH` | Absolute Unix terminal executable |
| `--no-persistent-logo` | Start a fresh terminal interpreter for every tool call |
| `--wx-bin PATH` | Absolute wx executable |
| `--wx-display DISPLAY` | X11 display, such as `:99` |
| `--wx-mirror` | Run terminal execution with a blind wx render mirror |
| `--wx-mirror-dir PATH` | Directory for the wx source handoff |
| `--dribble-dir PATH` | wx dribble directory |
| `--chat-log-dir PATH` | Markdown chat-log directory |
| `--no-chat-log` | Disable Markdown chat logs |
| `--no-history` | Disable readline prompt history |
| `--history-file PATH` | Custom readline history file |
| `--temperature NUMBER` | Sampling temperature, default `0.05` |
| `--top-p NUMBER` | Nucleus sampling, default `0.9` |
| `--num-ctx NUMBER` | Ollama context size, default `8192` |
| `--num-predict NUMBER` | Maximum generated tokens; source default `32`, prose default `512` |
| `--logo-timeout NUMBER` | Terminal execution timeout in seconds |
| `--ollama-timeout NUMBER` | Ollama response timeout in seconds |
| `--think` | Ask the model to use thinking/reasoning mode |
| `--allow-dangerous-logo` | Enable shell/filesystem primitives |

Run all options with:

```sh
python3 scripts/logo-agent.py --help
```

## Troubleshooting

### Ollama Refuses To Connect

Check the service:

```sh
curl --fail http://localhost:11434/api/tags
ollama ps
```

Start `ollama serve` in a separate terminal on Linux or macOS, or launch the
Ollama application on macOS or Windows.

### No Model Is Loaded

Pull and list the model:

```sh
ollama pull MODEL-TAG
ollama list
```

Pass the exact tag with `--model`.

### UCBLogo Is Reported Missing

Use an absolute, executable path:

```sh
python3 scripts/logo-agent.py --help
ls -l "/absolute/path/to/ucblogo"
test -x "/absolute/path/to/ucblogo"
```

For the terminal backend, set `UCBLOGO_BIN` or pass `--logo-bin`. For wx,
set `UCBLOGO_WX_BIN` or pass `--wx-bin`.

### The wx Window Does Not Start

The wx backend requires Linux and X11. Verify that:

```sh
echo "$DISPLAY"
command -v xdotool
xdotool search --onlyvisible --name "Berkeley Logo"
```

If `xdotool` is missing, install it and the wx GTK dependencies. If no
`Berkeley Logo` window appears, open UCBLogo manually and rerun the agent.

### The Model Repeats An Error

The agent stops after five attempts if it has not reached a final answer.
Read the actual UCBLogo error in the terminal or chat log. Then make the
request more precise:

```text
In UCBLogo, define a procedure named square :n that outputs :n * :n.
Print the result for 7. Test it with run_logo and explain the result.
```

### The Model Uses The Wrong Word Syntax

Try:

- `--verbosity verbose` for a detailed dialect explanation;
- a better tool-calling model;
- a smaller, precise request; or
- `--num-ctx 16384` if the model repeatedly loses context.

If a procedure is unbalanced or a response has a syntax error, the agent
should refuse or correct it before execution.

## Live Example Evidence

The repository includes one verified wx screenshot:

- [wx square screenshot](../screenshots/logo-agent/wx-square-live-window.png)

The first terminal verification produced:

- [fresh-process terminal chat log](examples/logo-agent/terminal-chat.md),
  equivalent to the current `--no-persistent-logo` behavior
- [wx dribble transcript](examples/logo-agent/wx-dribble.log)

These are examples from a live run, not generated mock output.

## Run The Agent Tests

From the host repository root:

```sh
python3 scripts/testlogoagent.py
```

The tests cover CLI options, Logo source validation, Ollama chat and generate
handling, chat logs, terminal binary discovery, wx dribble behavior, the
terminal-to-wx render handoff, and safety checks.

## Appendix: Detailed Data Flow

This expanded view shows the individual tool calls, execution branches, and
local evidence files that are combined in the high-level diagram near the
beginning of the manual.

```mermaid
flowchart TD
    User[Person] -->|prompt| Agent[logo-agent.py]
    Agent -->|chat history/tools or stateless generate prompt| Ollama[Ollama /api/chat or /api/generate]
    Ollama -->|source, prose, or tool call| Agent

    Agent -->|validate and run Logo source| Backend{Execution backend}
    Backend -->|terminal| Terminal[Persistent or fresh UCBLogo process]
    Terminal -.->|complete successful source| WxMirror[Optional wx render mirror]
    Backend -->|Linux X11 wx| Wx[wx UCBLogo window and xdotool]
    Terminal -->|stdout and errors| Agent
    WxMirror -.->|turtle rendering only| Render[Logo FULLSCREEN canvas]
    Wx -->|dribble transcript| Agent

    Agent -->|get_logo_help word| Help[Bundled UCBLogo help]
    Help -->|help text| Agent

    Agent -->|tool result and conversation| Ollama
    Agent -->|answer, status, and statistics| User
    Agent -->|chat log and prompt history| Files[Local session files]
    Wx -->|transcript copy| Files
```

<!-- Co-authored-by: GitHub Copilot. Scope: Logo agent user manual audit and wx render-mirror prototype. Model: MAI Code 2 for the prior audit; current update identity unavailable; reasoning-effort unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs available. Elapsed wall-clock time: partial 00:12:00. -->
