# UCBLogo Copilot

If you develop UCBLogo, this is a practical command center for the whole
project. It puts VS Code, GitHub Copilot, native builds, WebAssembly builds,
browser tests, and UCBLogo's source in one workspace, so you can move between
the terminal, wxWidgets, the browser, and Node.js without piecing together
unrelated instructions or searching for the right files.

You do not need to use Copilot or AI tools to get value from this setup.
The host workspace also provides documented build recipes, repeatable test
commands, VS Code configuration, and a clear map between UCBLogo source and
the host automation that surrounds it. It is especially useful when you want
a fresh developer machine to become productive quickly, work consistently
across Linux and macOS or Windows, and test a change in more than one edition
of UCBLogo.

`ucblogo-copilot` is the host development workspace for working on UCBLogo.
It combines repository automation, VS Code configuration, CI helpers, tests,
reports, and documentation with the UCBLogo source in a Git submodule.

UCBLogo supports two established native distributions and two Web Edition
distributions:

- wxWidgets desktop application
- Unix terminal command-line application
- Node.js terminal application built from WebAssembly
- Browser application built from WebAssembly

For everyday UCBLogo language and library development, use the
[`ucblogo-code`](ucblogo-code/) submodule. Use this host repository for VS
Code, Copilot, wrapper scripts, host-level tests, workflows, reports, and
cross-repository automation.

## Table Of Contents

- [Repository layout](#repository-layout)
- [Supported development platforms](#supported-development-platforms)
- [Prerequisites](#prerequisites)
- [Initial setup](#initial-setup)
- [Choose a development target](#choose-a-development-target)
- [Native terminal quick start](#native-terminal-quick-start)
- [wxWidgets quick start](#wxwidgets-quick-start)
- [UCBLogo local AI agent user manual](docs/logo-agent-user-manual.md)
- [UCBLogo local AI agent man page](docs/logo-agent.1)
- [Web Edition quick start](#web-edition-quick-start)
- [Working in VS Code](#working-in-vs-code)
- [Host repository workflows](#host-repository-workflows)
- [Development workflow](#development-workflow)
- [Testing and CI](#testing-and-ci)
- [Troubleshooting](#troubleshooting)
- [License and upstreams](#license-and-upstreams)

## Repository Layout

| Location | Repository or branch | Purpose |
| --- | --- | --- |
| [`ucblogo-copilot/`](.) | Host workspace; optional fork, normally `main` | VS Code configuration, Copilot setup, scripts, host tests, workflows, reports, and documentation |
| [`ucblogo-code/`](ucblogo-code/) | Git submodule or direct upstream clone | C/C++, Logo libraries, help, tests, documentation, native builds, and Web Edition sources |

`ucblogo-code/` contains several branches in the same submodule repository.
They are not separate submodules:

| Submodule branch | Purpose |
| --- | --- |
| `master` | Normal upstream baseline for native and general UCBLogo changes |
| `integration` | Incremental Web Edition integration staging branch |
| `wasm` | Frozen Web Edition source snapshot and integration reference |

The `wasm` branch is frozen; do not treat it as an ongoing development
branch or add major new work to it. It remains a buildable source inventory
for evidence and incremental upstream integration. New Web Edition development
begins after upstream integration is complete, with a separately approved
branch and workflow.

When working from forks, define remotes explicitly:

- Host `origin`: `https://github.com/<your-user>/ucblogo-copilot`
- Host `upstream`: the maintainer host repository you contribute to
- Submodule `origin`: `https://github.com/<your-user>/ucblogo-code`
- Submodule `upstream`: `https://github.com/jrincayc/ucblogo-code`

Do not assume that every submodule branch contains every build file. In
particular, `integration` does not contain the Web Edition
`package.json`, `package-lock.json`, `shell.html`, or `pre.js`; those files are
present on `wasm`.

The host and submodule have separate Git histories and normally need separate
commits. A host commit can add the submodule as a gitlink only after the
submodule commit is ready to be captured.

## Supported Development Platforms

The following matrix describes repository-provided workflows, not a promise
that every combination has passed on every developer machine.

| Target | Linux / Unix | macOS | Windows |
| --- | --- | --- | --- |
| Native terminal | GNU Make and GCC/Clang | Xcode command-line tools and GNU Autotools | MSYS2/MINGW32 |
| wxWidgets | GNU/Linux packages and Xvfb | Homebrew or wxWidgets source | MSYS2/MINGW32 plus `makefile.msys` |
| Web Edition | Emscripten, npm, and supported browsers | Emscripten and Apple development tools | Emscripten in a supported shell/MSYS2 |
| Node WebAssembly | Supported | Supported | Supported in a compatible shell |

The repository CI workflows provide the strongest Linux evidence:

- [Host CI](.github/workflows/ci.yaml)
- [Native distribution release workflow](.github/workflows/cd.yaml)
- [Web deployment workflow](.github/workflows/deploy-web.yaml)

For Web Edition work, test every supported browser and mobile platform
available to the developer:

| Platform | Supported coverage |
| --- | --- |
| Desktop | Chrome, Firefox, Safari, and Edge |
| Mobile | Android Chrome and iOS Safari |

Use real devices where possible. Headless browsers and device emulation are
useful development checks, but label them accurately and do not substitute
them for physical-device or native Safari coverage.

## Prerequisites

The tool sections below include download pages and installation commands. The
platform setup under [Initial setup](#initial-setup) gives copyable Linux
commands and starting points for macOS and Windows.

### Common tools

Install these for all development:

- [Git](https://git-scm.com/downloads)
- [GitHub account](https://github.com/signup)
- [Visual Studio Code](https://code.visualstudio.com/)
- [GitHub Copilot](https://github.com/features/copilot)
- [Python 3](https://www.python.org/downloads/)
- [ShellCheck](https://www.shellcheck.net/)
- [Node.js 20 or newer](https://nodejs.org/en/download)
- A terminal with Bash or a compatible POSIX shell
- A C/C++ compiler and debugger appropriate to the selected target

Fedora/DNF:

```sh
sudo dnf install -y git python3 nodejs npm shellcheck gcc gcc-c++ make
```

Debian/Ubuntu/APT:

```sh
sudo apt-get update
sudo apt-get install -y git python3 nodejs npm shellcheck build-essential g++
```

Use [VS Code downloads](https://code.visualstudio.com/download) on macOS and
Windows. Install Git and Node.js from their download pages, or use your
platform package manager. GitHub Copilot requires signing in to GitHub in VS
Code.

### Blog publishing tools

The optional Blogger converter requires
[Pandoc](https://pandoc.org/installing.html). Generate a clean HTML fragment
without document scaffolding, inline styles, or syntax-highlighter wrappers:

```sh
python3 scripts/bloggerhtml.py path/to/post.md \
  --output path/to/post.html
```

The converter is deterministic. Verify that a generated fragment is current
without rewriting it:

```sh
python3 scripts/bloggerhtml.py path/to/post.md \
  --output path/to/post.html \
  --check
```

### Native terminal tools

The native builds require:

- [GCC](https://gcc.gnu.org/) or [Clang](https://clang.llvm.org/)
- [GNU Make](https://www.gnu.org/software/make/) or an appropriate platform Make
- [Autoconf](https://www.gnu.org/software/autoconf/)
- [Automake](https://www.gnu.org/software/automake/)
- [Autoconf Archive](https://www.gnu.org/software/autoconf-archive/)
- [ncurses](https://invisible-island.net/ncurses/)
- [GNU Texinfo](https://www.gnu.org/software/texinfo/) only when building documentation

The Linux CI configuration is the best baseline for package names.

### wxWidgets tools

The desktop GUI build also requires:

- [wxWidgets](https://www.wxwidgets.org/downloads/)
- [GTK3](https://www.gtk.org/) development libraries on Linux
- [libnotify](https://gitlab.gnome.org/GNOME/libnotify)
- [Xvfb](https://gitlab.freedesktop.org/xorg/xserver) and Xauth for Linux headless smoke tests
- [Pillow](https://pypi.org/project/Pillow/) where Python image or smoke tools use it

Debian/Ubuntu:

```sh
sudo apt-get install -y \
  libwxgtk3.2-dev libgtk-3-dev libnotify-dev xvfb xauth python3-pil
```

Fedora:

```sh
sudo dnf install -y \
  wxGTK3-devel gtk3-devel libnotify-devel xorg-x11-server-Xvfb python3-pillow
```

macOS:

```sh
brew install wxwidgets
```

Windows:
Install [MSYS2](https://www.msys2.org/), open the MINGW32 shell, and install
the packages listed in [Windows](#windows). The repository's
[`makefile.msys`](ucblogo-code/makefile.msys) uses an MSYS2/MINGW wxWidgets
toolchain.

See [the host CI workflow](.github/workflows/ci.yaml) for Linux configuration
and [the distribution workflow](.github/workflows/cd.yaml) for macOS and
Windows build recipes.

### Web Edition tools

Use the repository's reproducible Web toolchain:

- [Node.js 20 or newer](https://nodejs.org/en/download)
- [npm](https://docs.npmjs.com/downloading-and-installing-node-js-and-npm)
- [Emscripten 4.0.5](https://emscripten.org/docs/getting_started/downloads.html),
  matching the current CI pin
- [Chrome](https://www.google.com/chrome/) or
  [Chromium](https://www.chromium.org/getting-involved/download-chromium/)
- [Firefox](https://www.mozilla.org/firefox/)
- [Edge](https://www.microsoft.com/edge)
- [Safari](https://developer.apple.com/safari/) on macOS or iOS

Fedora:

```sh
sudo dnf install -y nodejs npm python3 git
```

Debian/Ubuntu:

```sh
sudo apt-get update
sudo apt-get install -y nodejs npm python3 git
```

macOS:

```sh
brew install node python3 git
```

Windows:
Install [Node.js](https://nodejs.org/en/download), Git, Python 3, and
[MSYS2](https://www.msys2.org/) from their official download pages. Use the
shell appropriate to each build, and keep native MSYS2 paths separate from
PowerShell paths.

The Emscripten SDK provides `emcc`, `emconfigure`, `emmake`, and `emrun`.
The Web branch also includes a `package-lock.json`, so use `npm ci` for a clean,
reproducible dependency install.

The repository CI pins Emscripten 4.0.5 for reproducible builds. The
`wasm` branch's `webedition.md`
also describes a general prerequisite of Emscripten 4.5 or newer. Until the
workflow pin and source documentation are reconciled, use 4.0.5 for CI parity
and treat 4.5-plus as a separate upgrade validation, not an assumption that
the pinned build is unchanged.

## Initial Setup

### 1. Install VS Code and Copilot

1. Install Visual Studio Code.
2. Start VS Code and open the Extensions view.
3. Install GitHub Copilot and GitHub Copilot Chat.
4. Sign in to GitHub when VS Code prompts for authentication.
5. Open a repository only after the submodule and dependencies needed for that
   repository are available.

### 2. Install Git and configure GitHub access

Configure an identity and choose SSH or HTTPS for Git:

```sh
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global pull.rebase true
```

For SSH, make sure `ssh -T git@github.com` succeeds before cloning. For HTTPS,
use a Git credential manager or another supported GitHub authentication
method. Do not store passwords or tokens in repository files.

### 3. Clone the host and submodules

The simplest Logo-developer clone is the upstream UCBLogo repository:

Using SSH:

```sh
git clone git@github.com:jrincayc/ucblogo-code.git
cd ucblogo-code
```

Using HTTPS:

```sh
git clone https://github.com/jrincayc/ucblogo-code.git
cd ucblogo-code
```

That checkout is sufficient for C/C++, native terminal, wxWidgets, and direct
UCBLogo development. It is the default starting point for developers who do
not need the Copilot host repository.

To use the full `ucblogo-copilot` workspace, clone that repository upstream
and initialize its UCBLogo submodule:

```sh
git clone --recurse-submodules https://github.com/n1ywb-1/ucblogo-copilot.git
cd ucblogo-copilot
git submodule sync --recursive
git submodule update --init --recursive
```

SSH users can replace the host and submodule URLs with Git SSH URLs.

Fork setup is for contributors who intend to publish branches or open pull
requests:

```sh
git -C ucblogo-code remote rename origin upstream
git -C ucblogo-code remote add origin git@github.com:<your-user>/ucblogo-code.git
git remote rename origin upstream
git remote add origin git@github.com:<your-user>/ucblogo-copilot.git
```

If you cloned only upstream UCBLogo, add your private or public UCBLogo fork
as `origin` instead:

```sh
git remote rename origin upstream
git remote add origin git@github.com:<your-user>/ucblogo-code.git
```

Do not create or use a fork of `ucblogo-copilot` unless you are contributing
to the host automation, VS Code setup, or documentation.

Verify both repositories:

```sh
git status --short --branch
git submodule status
git -C ucblogo-code status --short --branch
```

The submodule normally starts on `integration`. Switch it for the selected
development target:

```sh
git -C ucblogo-code switch integration  # native terminal
git -C ucblogo-code switch wasm         # Web Edition
```

Use only the branch needed for the current task. Switching or advancing the
submodule creates host worktree changes until the host gitlink is staged
intentionally.

### 4. Platform package setup

#### Debian and Ubuntu

For native terminal builds:

```sh
sudo apt-get update
sudo apt-get install -y \
  build-essential autoconf automake autoconf-archive pkg-config \
  libncurses-dev
```

For wxWidgets builds, add:

```sh
sudo apt-get install -y \
  libwxgtk3.2-dev libgtk-3-dev libnotify-dev \
  xvfb xauth python3-pil
```

For optional generated documentation:

```sh
sudo apt-get install -y texinfo texlive-binaries texlive-latex-extra
```

The repository can also skip docs with `--disable-docs` during development.

#### Other Linux distributions

Install packages equivalent to `gcc/g++`, Make, Autoconf, Automake,
`autoconf-archive`, ncurses, pkg-config, and wxWidgets 3.2 plus GTK3. Package
names vary; consult the distribution package manager and the Linux CI
commands if a configure check cannot find wxWidgets macros or libraries.

#### Fedora and RPM-based distributions

For native terminal builds:

```sh
sudo dnf install -y \
  gcc gcc-c++ make autoconf automake autoconf-archive pkgconf-pkg-config \
  ncurses-devel texinfo texlive-scheme-basic
```

For wxWidgets builds, add:

```sh
sudo dnf install -y \
  wxGTK3-devel gtk3-devel libnotify-devel xorg-x11-server-Xvfb \
  python3-pillow
```

Package availability and names vary across Fedora releases and RPM-derived
distributions. Use `dnf search` to resolve an unavailable package name, and
prefer the distribution package that provides `wx-config` with GTK3 support.

#### macOS

Install Xcode command-line tools and Homebrew:

```sh
xcode-select --install
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install git autoconf autoconf-archive automake pkg-config
```

Install the development dependencies needed for the selected native target:

```sh
brew install ncurses wxwidgets
```

Then use Autoconf as in the native and wx examples below. The release workflow
uses pinned wxWidgets 3.2.9 and may build it from source for static macOS
packages.

#### Windows

The repository's Windows distribution workflow uses MSYS2 MINGW32:

```sh
pacman -Syu
```

Close and reopen the MSYS2 MINGW32 shell if the package manager requests it,
then install:

```sh
pacman -S --needed \
  git base-devel mingw-w64-i686-toolchain unzip
```

The release workflow builds wxWidgets 3.2.9 in the MINGW32 environment and
uses [`makefile.msys`](ucblogo-code/makefile.msys). Set `MINGW_BIN_DIR` and
`WX_DIR` to the actual toolchain and wxWidgets directories on the machine.

Native terminal builds are also possible in MSYS2 when the required ncurses
and Autotools packages are available. Keep Windows builds in an MSYS2 shell;
do not mix MSYS2, native PowerShell, and Cygwin compiler paths in one build
tree.

## Choose A Development Target

| Task | Submodule branch | Primary workflow |
| --- | --- | --- |
| Interpreter C/C++ or native Logo behavior | `integration` | Native terminal or wxWidgets build |
| wxWidgets UI or graphics behavior | `integration` | Native wxWidgets build under Xvfb or in a desktop session |
| Browser UI, SVG, `runjs`, PWA, or WebAssembly runtime | `wasm` | Read-only frozen snapshot built with Emscripten |
| Node/Wasm terminal behavior | `wasm` | Read-only frozen snapshot built with `ucblogo-node.js` |
| Host VS Code or wrapper automation | Host `main` | Node scripts and host test runners |

Native and Web build trees should not share objects or configuration. Before
switching profiles or targets, inspect the active `Makefile`, run `make clean`
while that target's generated Makefile is still valid, and reconfigure
afterward. When a stale or missing Makefile makes cleanup unsafe, use a fresh
out-of-tree or separate source copy.

## Contribution Workflows

There are two main ways to contribute to UCBLogo.

### Normal upstream development

Use this workflow for ordinary native or general UCBLogo changes:

1. Update and branch from the upstream/submodule `master` baseline.
2. Add focused source and test changes.
3. Build and test the affected native target.
4. Open a pull request from your submodule fork branch to
   `jrincayc/ucblogo-code:master`.
5. For host-only tooling or documentation, use the host repository fork and
   open a pull request to the host maintainer repository.

Keep one reviewable purpose per pull request. Do not mix unrelated cleanup,
Web port work, or native behavior changes into a normal upstream fix.

### Web Edition upstream integration

Web Edition integration is intentionally incremental:

1. Use the frozen `wasm` branch only as the source inventory for evidence.
2. Extract only a small, coherent capability or infrastructure change from
   `wasm`.
3. Start a fresh branch from the healthy upstream `master` integration line.
4. Port or adapt that change for native and shared compatibility as needed.
5. Add focused native/Web tests and verify the affected targets.
6. Open a small pull request upstream and preserve the exact scope in the PR.

Do not merge or cherry-pick the entire frozen `wasm` branch as one large
change. The integration plan calls for bite-sized PRs: shared
infrastructure and tests, then independent bug fixes, general improvements,
and later Web UI/runtime/PWA/deployment capabilities. Follow the approved
[WASM upstream integration plan](docs/plans/wasm-upstream-integration.md)
and do not create PRs or implementation branches without the approvals named
by that plan.

## Native Terminal Quick Start

Start from `ucblogo-code` on `integration`:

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

Run the terminal executable with the repository libraries:

```sh
LOGOLIB="$PWD/logolib" ./ucblogo
```

Run the native UnitTests suite:

```sh
LOGOLIB="$PWD/logolib" \
  timeout 120s \
  ./ucblogo "$PWD/tests/UnitTests.lg" - \
  -f "$PWD/logo-unit-test-results.txt" -x
```

Grade the result file locally:

```sh
node scripts/grade-logo-test-results.js "$PWD/logo-unit-test-results.txt"
```

The grader fails for missing or empty files, files with no Logo result lines,
and any `Failed`, `Error`, unknown, or malformed result. Pass multiple result
files to grade them together. Report the failing test names and diagnostic
lines, not only the overall build status.

This should be repeated from a fresh build after C/C++, memory-manager,
evaluator, parser, or library changes.

### AddressSanitizer build

Follow [`address-sanitizer.txt`](ucblogo-code/address-sanitizer.txt). One Linux-style
native configuration is:

```sh
CFLAGS="-O2 -g3 -fsanitize=address -fno-omit-frame-pointer" \
CXXFLAGS="-O2 -g3 -fsanitize=address -fno-omit-frame-pointer" \
./configure \
  --disable-wx \
  --disable-x11 \
  --enable-objects \
  --disable-docs
make
```

Add `-static-libasan` when it is needed by the local GCC toolchain and use GDB
breakpoints from `address-sanitizer.txt` for failures. ASan adds significant
runtime overhead and is not suitable for a normal production build.

## wxWidgets Quick Start

### Linux

From `ucblogo-code` on `integration`:

```sh
cd ucblogo-code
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

Run the executable interactively:

```sh
LOGOLIB="$PWD/logolib" ./ucblogo
```

Run the wx UnitTests suite under Xvfb:

```sh
LOGOLIB="$PWD/logolib" \
  timeout 120s \
  xvfb-run -e /dev/stdout --auto-servernum \
  ./ucblogo "$PWD/tests/UnitTests.lg" - \
  -f "$PWD/logo-unit-test-results.txt" -x
```

The wx build and smoke harness require a real wxWidgets/GTK environment.
Successful terminal or Node tests do not establish wx GUI behavior.

### macOS

The release workflow builds wxWidgets statically and passes its `wx-config`
path explicitly:

```sh
autoreconf --install
./configure \
  --enable-gitid \
  --with-wx-config="$WX_CONFIG_PATH" \
  --disable-docs
make
```

Set `WX_CONFIG_PATH` to the selected wxWidgets 3.2 build. To build the macOS
application bundle as in CI:

```sh
make -j2 ucblogo.dmg
```

### Windows

Open an MSYS2 MINGW32 shell. Set the actual wxWidgets and MinGW locations:

```sh
export MINGW_BIN_DIR="/mingw32/bin"
export WX_DIR="/path/to/wxWidgets-3.2.9"
mingw32-make -f makefile.msys \
  MINGW_BIN_DIR="$MINGW_BIN_DIR" WX_DIR="$WX_DIR" install_win
```

The Makefile is intentionally Windows/MSYS2-specific. Use
[`makefile.msys`](ucblogo-code/makefile.msys) and
[`winbuild.sh`](ucblogo-code/winbuild.sh) only in that environment.

## Web Edition Quick Start

Switch to the frozen Web snapshot for baseline builds and integration evidence:

```sh
git -C ucblogo-code switch wasm
cd ucblogo-code
test -f package.json
test -f package-lock.json
```

### Install Emscripten

Use the Emscripten 4.0.5 version pinned by the repository workflows:

```sh
git clone https://github.com/emscripten-core/emsdk.git "$HOME/emsdk"
cd "$HOME/emsdk"
./emsdk install 4.0.5
./emsdk activate 4.0.5
source ./emsdk_env.sh
```

Verify the tools from a new or activated shell:

```sh
emcc --version
command -v emconfigure
command -v emmake
command -v emrun
node --version
npm --version
```

Activate the SDK in each new shell. On macOS or Linux, source
`"$HOME/emsdk/emsdk_env.sh"` again. On Windows, use the emsdk shell or activation
script appropriate to the selected shell. Do not commit activated SDK
environment files or local SDK paths.

### Install Node dependencies and build

From `ucblogo-code`:

```sh
npm ci
npm run build:web
```

`npm run build:web` is the production Web build recipe. It reruns Autotools,
configures the Emscripten target, cleans the active target, regenerates help,
builds browser and Node outputs, and runs `make check`.

For the complete build plus source and browser suite:

```sh
npm test
```

Useful target-specific commands:

| Command | Purpose |
| --- | --- |
| `npm run build:web` | Cleanly build browser and Node/Wasm outputs |
| `npm run test:source` | Run source, Node-unit, runner, stage, and hook checks |
| `npm run test:logo:node` | Grade existing Logo tests in generated Node/Wasm |
| `npm run test:browser:smoke` | Run the one startup/welcome smoke case |
| `npm run test:browser:built` | Run the built-artifact TestCafe browser suite |
| `npm run test:browser` | Build, then run the built-artifact browser suite |
| `npm run test:lighthouse` | Run Lighthouse audits against existing artifacts |
| `npm run stage:web -- <target-dir>` | Copy and verify deployable Web artifacts |

Built-artifact commands assume the previous build succeeded and are not
rebuild commands. Run `npm run build:web` before `test:browser:smoke`,
`test:browser:built`, `test:logo:node`, or `test:lighthouse` unless a known-fresh
build is already on disk.

### Run in a browser or Node

Serve the build with Emscripten:

```sh
emrun --no-browser --port 8080 ucblogo.html
```

Open `http://localhost:8080/ucblogo.html`. The shared TestCafe runner can also
start and own a local server:

```sh
npm run test:browser:smoke
TESTCAFE_BROWSER=firefox npm run test:browser:built
node tests/acceptance/run-testcafe.js \
  --test 'Logo starts and displays its welcome message'
```

Run the generated Node target:

```sh
node ./ucblogo-node.js
```

### Browser test safety

Use a dedicated test runtime and preserve unsaved Logo work outside automation.
The browser suite reloads, replaces output, and terminates Logo runtimes. It
may also change settings or mock browser APIs.

Before trusting a browser result:

- verify `ucblogo.html`, loaders, Wasm, and library/help resources have the
  same build identity;
- reload the dedicated test page after rebuilding;
- bypass HTTP cache and disable the service worker during stale-artifact diagnosis;
- do not clear all site data as a test workaround;
- stop owned servers and browser processes after the run;
- inspect TestCafe JSON and individual failed cases rather than relying only
  on exit status.

While on `wasm`, use `tests/acceptance/README.md` in that branch for runner
options and browser settings. Browser integration documentation and branch
availability may change as upstream integration progresses.

## Working In VS Code

Open the host repository as the workspace:

```sh
code /path/to/ucblogo-copilot
```

VS Code configuration is layout-aware:

- [`.vscode/launch.json`](.vscode/launch.json) launches
  `ucblogo-code/ucblogo-node.js` and passes `ucblogo-code/tests/test.lg`.
- [`.vscode/c_cpp_properties.json`](.vscode/c_cpp_properties.json) supplies
  submodule source/include/browse paths plus Linux, Win32, DOS, and Emscripten
  IntelliSense profiles.
- [`.vscode/settings.json`](.vscode/settings.json) contains MSYS2, C/C++, shell,
  and Copilot terminal settings.
- `.vscode/browse.vc.db*` files are generated C/C++ browse caches and are not
  source.

The Node launch configuration requires the `wasm` submodule branch because
`ucblogo-node.js` and `tests/test.lg` do not exist on the native branches.
The launch configuration does not configure or build the executable; build
first, then use it for Node/Wasm debugging or source navigation.

Where the C/C++ extension needs platform include paths, update the host
configuration after activating the intended native or Emscripten toolchain.
Do not paste machine-specific SDK paths into source files or commits.

## Host Repository Workflows

Run host scripts from the host repository root.

### Build and stage help

```sh
node scripts/build-help.js --source ucblogo-code help-output
```

The scripts normally resolve `ucblogo-code` relative to the host scripts
directory. They do not silently fall back to the host repository when required
submodule sources are missing.

### Stage a Web deployment

```sh
node scripts/stage-web-deploy.js target-directory \
  --source ucblogo-code
```

To verify an embedded release version:

```sh
node scripts/stage-web-deploy.js target-directory \
  --source ucblogo-code \
  --expect-version pNN
```

Do not use staging for native branches unless they contain a complete Web
inventory.

### Format and check prose

```sh
node scripts/format-whitespace.js --changed
node scripts/format-whitespace.js --check --changed
```

The normalizer converts line endings, removes ordinary trailing whitespace,
and preserves the repository's final-newline behavior. Run it after Markdown
or prose edits.

### Inspect GitHub Actions

```sh
scripts/ci-run.sh watch
scripts/ci-run.sh failed
scripts/ci-run.sh log
```

The CI helper requires GitHub CLI authentication and defaults to the current
branch and `origin` repository.

### Run host layout tests

```sh
node --test scripts/grade-logo-test-results.test.js
node --test scripts/build-help-docs.test.js
node --test scripts/layout-source.test.js
node --test scripts/stage-web-deploy.test.js
node --test \
  scripts/format-whitespace.test.js \
  .github/hooks/format-whitespace.test.js \
  .github/hooks/guard-generated-files.test.js
```

## Development Workflow

### Where to make changes

| Change | Location |
| --- | --- |
| C/C++ interpreter or GC | `ucblogo-code/*.c`, `ucblogo-code/*.h` |
| Logo library | `ucblogo-code/logolib/` |
| Logo examples and unit tests | `ucblogo-code/tests/` |
| Help and manual | `ucblogo-code/helpfiles/`, `ucblogo-code/docs/ucblogo.texi`, `ucblogo-code/usermanual` |
| Web shell/runtime | `ucblogo-code/shell.html`, `pre.js`, `liblogo.js`, `webstartup.lg`, `Makefile.am` |
| wxWidgets UI | `ucblogo-code/wx*.cpp`, `ucblogo-code/wx*.h`, `ucblogo-code/TextEditor.cpp` |
| Host wrapper scripts/workflows | Host root |

For C/C++ object-lifetime, evaluator-register, GC, or allocator work, read
[the GC and memory instructions](.github/instructions/gc-memory.instructions.md)
before editing.

For browser acceptance fixtures or the shared runner, read
[the acceptance-test instructions](.github/instructions/acceptance-tests.instructions.md).

### Branch and commit workflow

1. Select the target and switch the submodule branch explicitly.
2. Create a submodule feature branch for interpreter, native, or Web changes:

   ```sh
   git -C ucblogo-code switch -c feature/change-name integration
   ```

3. Create a host feature branch for wrapper or documentation changes:

   ```sh
   git switch -c feature/host-change main
   ```

4. Keep native and Web object/configuration state isolated.
5. Write or select the narrowest failing test first.
6. Build and test the target described above.
7. Format the changed Markdown and check local links.
8. Review both repositories independently:

   ```sh
   git diff --stat
   git diff
   git -C ucblogo-code diff --stat
   git -C ucblogo-code diff
   git submodule status
   ```

9. Commit submodule changes in `ucblogo-code` first. Then stage only the
   intentional submodule gitlink change in the host repository.

Do not rewrite published history, push commits, open or merge pull requests,
or advance the submodule without explicit approval.

### Generated artifacts

Source recipes and source files are primary:

- fix `configure.ac`, `Makefile.am`, `package.json`, or source inputs;
- do not manually edit generated `ucblogo.html`, `ucblogo.js`,
  `ucblogo.wasm`, `sw.js`, or Workbox outputs;
- rebuild rather than copying stale generated artifacts;
- remove HTTP cache and service-worker state when diagnosing stale Web output;
- keep generated reports and screenshots out of source edits unless they are
  intentionally being updated.

The generated-artifact policy is described in
[`.github/instructions/generated-artifacts.instructions.md`](.github/instructions/generated-artifacts.instructions.md).

## Testing And CI

Use the smallest test that exercises the change, then broaden according to the
target.

| Change | Minimum validation |
| --- | --- |
| Markdown, scripts, hooks, or host layout | Host Node tests and Markdown whitespace/link checks |
| C parser/evaluator/GC/native behavior | Native terminal build plus UnitTests |
| Native memory bug | Native ASan build plus focused test or GDB reproduction |
| wxWidgets UI/graphics behavior | Linux wx build and wx smoke tests; desktop pass when possible |
| Web UI, SVG, PWA, storage, or browser bridge | Focused TestCafe fixture plus Chrome smoke |
| Web runtime, C/JS bridge, or Logo language | Node/Wasm suite plus relevant browser fixture |
| Web release | Full `npm test`, staging inventory verification, and Lighthouse where applicable |

The host CI workflow runs WebAssembly, wxWidgets, native terminal, and native
terminal-without-objects jobs. The distribution workflow builds Linux, macOS,
and Windows packages. The deploy workflow publishes `pNN` tags and supports
manual staging runs.

Browser validation guidance:

- Chrome Headless verifies Chrome behavior.
- Chrome emulation is not a physical Android or iOS device.
- Firefox, Edge, and Safari verification are separate from Chrome.
- Desktop Safari requires Safari on macOS or an equivalent native environment.
- iOS Safari should be tested on a physical iPhone or iPad where practical.
- Android Chrome should be tested on a real device or a clearly labeled
  Android emulation profile.
- A wx test pass does not replace desktop interaction checks.

## Troubleshooting

### The submodule is empty

Run:

```sh
git submodule sync --recursive
git submodule update --init --recursive
git -C ucblogo-code status --short --branch
```

Confirm that the submodule is at the branch needed for the task.

### A host script reports missing Web or native sources

Check the submodule branch and required files:

```sh
git -C ucblogo-code branch --show-current
git -C ucblogo-code status --short --branch
```

Native branches intentionally lack package and browser files. Switch to `wasm`
for Web source and build artifacts.

### `emcc`, `emconfigure`, or `emmake` is missing

Activate the SDK in the current shell:

```sh
source "$HOME/emsdk/emsdk_env.sh"
emcc --version
```

If the SDK is elsewhere, set `EMSDK` or activate the installation with the
emsdk's official script. Do not copy Emscripten binary paths into repository
source or VS Code settings.

### Native and Web objects conflict

Stop the build, preserve unrelated source changes, and clean under the active
generated Makefile:

```sh
make clean
emconfigure ./configure --enable-wasm
emmake make clean
emmake make
```

For a profile with stale or missing Makefiles, use a separate build tree rather
than guessing with generated outputs.

### Browser behavior differs from source

Rebuild with `npm run build:web`, reload a fresh dedicated test page, disable
HTTP cache, and bypass or disable the service worker for diagnosis. Do not edit
or restore `ucblogo.html`, `ucblogo.js`, `ucblogo.wasm`, or `sw.js` manually.
If uncertainty remains, restart only a task-owned server/browser and verify
the server root and artifact timestamps.

### npm dependencies fail or use the wrong package

Run npm commands only from `ucblogo-code` after switching to `wasm`:

```sh
test -f package.json
test -f package-lock.json
npm ci
```

Do not run Web npm scripts from the host root.

### Git status shows the submodule changed

This is expected after switching branches or making submodule commits. Review
it separately:

```sh
git submodule status
git -C ucblogo-code status --short --branch
git diff --submodule=log
```

The host gitlink must be advanced or restored only deliberately.

## License And Upstreams

UCBLogo is licensed under the GNU General Public License v3. See
[`ucblogo-code/LICENSE`](ucblogo-code/LICENSE).

The `ucblogo-copilot` host repository is licensed under the GNU Affero General
Public License v3. See [`LICENSE`](LICENSE).

- `ucblogo-copilot` repository/template:
  <https://github.com/n1ywb-1/ucblogo-copilot>
- Upstream UCBLogo: <https://github.com/jrincayc/ucblogo-code>
- Existing upstream README:
  [`ucblogo-code/README.md`](ucblogo-code/README.md)

Contributions should identify the target, submodule branch, host changes,
build profile, browser/platform, test commands, and known untested platforms.

<!-- Co-authored-by: GitHub Copilot <223556219+Copilot@users.noreply.github.com> -->
