# Shellback Studio

Shellback Studio is a proof-of-concept projectional editor for browser-based
programming. The first shippable component is the controlled
`<shellback-atom>` editor.

## Atom component

```html
<script type="module">
  import 'shellback-studio/shellback-atom.js';
</script>

<shellback-atom label="Repeat count" kind="number" value="4"></shellback-atom>
```

The atom does not own canonical project state. It renders controlled properties
and emits these host-observable events:

- `shellback-atom-edit-start`
- `shellback-atom-commit`
- `shellback-atom-cancel`

Double-click or press Enter to edit, commit with Enter or blur, and cancel with
Escape. Number, identifier, text, Unicode, read-only, and externally invalid
states are supported.

## Ledger row component

`<shellback-ledger-hunk>` owns one connected chunk bar and contains nested hunks
and `<shellback-ledger-row>` elements. The DOM hierarchy is the code hierarchy.
`<shellback-ledger-row>` is the direct parent of `<shellback-atom>` and renders
one semantic `treeitem` with a line number, language projection, words/atoms,
and a right-margin line target.

Ledger movement has three distinct levels:

- `<shellback-atom>` and plain word buttons move individual words/values.
- The row and its 44px right-margin cue move one line.
- The hunk's full-height 44px connected bar moves/snaps the complete chunk.

Tap or click the row gutter to toggle line selection. Tap or click the hunk
rail to toggle selection of the complete chunk. Rail drags still emit drag
intents without selecting the hunk. A selected hunk highlights all contained
expression rows and collapses their internal row borders into one boundary.

Bars use semantic controls, cap/foot geometry, thick touch rails, text labels,
and distinct snap outlines so chunk and snap states do not rely on color
alone.

Line-number text stays pinned to the Ledger's left margin. Each interactive
gutter widens by one hunk rail at each nesting level. Chunk rails use a
thicker colored bar as the touch target, without an additional drag icon.
The Ledger keeps intrinsic content width: the demo stacks its inspector at
68rem, and horizontal scrolling appears only when the rows genuinely exceed
the available pane width.

Repeatedly tapping a line toggles its selection. Hierarchical selection color
is optional and defaults to off in the demo. When enabled, a selected line
uses the darkest selection tone; its containing hunk and each outer hunk use
progressively lighter tones. Plain word text keeps a 1.6-pixel
canvas-colored halo while hierarchy coloring is active.

```html
<script type="module">
  import 'shellback-studio/shellback-ledger-row.js';
</script>

<shellback-ledger-row></shellback-ledger-row>
```

Set its `node`, `language`, `depth`, `lineNumber`, and visual-state properties.
Atom commits are forwarded as `shellback-ledger-row-atom-commit` with `nodeId`
and `field` added to the detail. The row remains controlled and does not mutate
the project. Atom drag starts are forwarded as
`shellback-ledger-row-word-drag-start`.

## Theme

The demos load the [default light theme](./theme-colors.css), based on
[Paul Tol's color schemes](https://sronpersonalpages.nl/~pault/). To use it in
your app, import `shellback-studio/theme-colors.css` with your bundler, or serve
the stylesheet and load it with a `<link rel="stylesheet">`. Components retain
their built-in color fallbacks if you omit the stylesheet.

The `shellback-theme` cascade layer keeps the defaults below ordinary,
unlayered app styles. To customize a region, set semantic
`--shellback-color-*` properties on its container; child components inherit
them, including across shadow roots. For example:

```css
.lesson-editor {
  --shellback-color-selection: #eeeebb;
  --shellback-color-selection-border: #775500;
}
```

Set `data-shellback-theme="default"` on a nested container to restore the
default tokens there. Keep focus outlines, status labels, and other non-color
cues when overriding colors, and verify contrast on the actual backgrounds.

## Live demo

Install dependencies and start the local preview:

```sh
npm install
npm start
```

Open:

- `http://localhost:8091/demo/` for the current Ledger Row component demo.
- `http://localhost:8091/demo/components/shellback-ledger-row.html` for the
  dedicated row preview.
- `http://localhost:8091/demo/components/shellback-atom.html` for the Atom
  preview.

The preview binds multiple atoms to visible mock data, displays emitted events,
and supports external property updates, validation toggling, and reset.
The inspector's **Read code** controls use the standard Web Speech API. The
reader speaks the selected line, selected hunk, or the full Ledger in DOM
order, with an optional **Speak line numbers** toggle plus pause and stop
controls. `speak()` runs synchronously from the trusted **Read code** click.
The demo caches installed voices from `getVoices()` and `voiceschanged`; if
the operating system has not exposed a speech voice, it reports that setup
requirement instead of attempting an untrusted asynchronous read.
It leaves both `utterance.voice` and `utterance.lang` unset by default so the
browser uses its localized system default, matching the UCBLogo Web Edition
speech bridge. The voice menu assigns a voice only after an explicit choice.

The default SnapScript Ledger projection is backed by
[`demo/poly.snap`](./demo/poly.snap). Its procedure, repeat, call, text
literal, and green-flag script are validated against the authoritative
Accessible Script PEG grammar in `snap-agent`.

## Testing

Shellback uses TypeScript throughout. Mocha and Chai cover deterministic
component contracts; TestCafe covers real-browser behavior and visual states.

```sh
npm run test:unit
npm run test:browser:atom
npm run test:browser:row
npm run test:visual
```

The TestCafe commands follow the UCBLogo Web Edition pattern and accept
`TESTCAFE_APP_URL` to use an already-running demo server. Visual tests compare
desktop, focused, editing, invalid, and mobile screenshots with reviewed
baselines.

## GitHub Pages

Build the self-contained demo site with:

```sh
npm run pages:build
```

The result is written to `pages/`. The current demo-only root links to
`pages/demos/`, but the deployment script only replaces the selected mount
directory. A future application can keep its own root build and merge the
demos beneath it with:

```sh
npm run clean
npx tsc
node dist/scripts/build-pages.js \
  --target ../app-site \
  --mount demos
```

The TypeScript staging script bundles Lit, rewrites demo-local asset paths,
verifies every local HTML reference, and writes `.nojekyll`. Existing
application files outside the chosen mount remain untouched. Omit
`--root-index` so the application, rather than the demos, owns the site root.

## Development formatting

The Husky pre-commit hook runs ESLint and Prettier on staged TypeScript, HTML,
and JSON. The host Copilot post-tool and stop hooks run the same targeted
formatting after agent edits, without scanning generated output or preliminary
design artifacts under `plans/`.

<!-- Co-authored by GitHub Copilot. Scope: Shellback Studio atom, Ledger row, hunk, and bar implementation and demos. Model and reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs available. Elapsed wall-clock time: 1h 17m (partial measured implementation interval). -->
<!-- Co-authored-by GitHub Copilot. Scope: Shellback Studio GitHub Pages deployment. Model: mai-code-2; reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs available. Elapsed wall-clock time: 7m 41s (partial measured task interval). -->
<!-- Co-authored-by GitHub Copilot. Scope: Shellback Studio Ledger gutter and drag-thumb layout. Model: mai-code-2; reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs available. Elapsed wall-clock time: 10m 31s (partial measured task interval). -->
