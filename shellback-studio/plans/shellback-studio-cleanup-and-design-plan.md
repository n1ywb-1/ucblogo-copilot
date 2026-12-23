# Shellback Studio proof-of-concept plan

## Goal

Produce a working, reviewable Shellback Studio proof of concept as quickly as
possible, before trying to finish the visual design on static mockups. The proof
of concept is successful when a reviewer can load a real browser page, switch
among the six language/render projections, edit values, drag complete blocks in
Blocks mode, drag individual words in Ledger mode, see a single canonical
project update in every projection, and undo or reset the changes.

The proof of concept exists to test:

- Overall look and feel against the existing 3 x 2 design.
- The feel of block/subtree dragging, Ledger word swapping, snapping, and
  invalid drops.
- Data binding between one canonical `ProjectDoc`, all projections, and the
  sidebar.
- Whether the proposed mutation and history model is understandable in code
  and responsive in the browser.
- Which visual and interaction hypotheses should become the final design
  baseline.

The proof of concept deliberately does **not** execute Logo, connect to UCBLogo,
use a model or tutor, or provide production persistence.

## Approved technical direction

- Ship an embeddable `<shellback-studio>` component and a standalone demo app.
- Use TypeScript and Lit web components with semantic light-DOM HTML/CSS for the
  editor surface, including both Ledger and Blocks rendering. CSS shapes,
  borders, pseudo-elements, clipping, and real DOM controls form block hats,
  notches, C-mouths, connections, and nesting.
- Reserve SVG for the turtle graphics/output stage, not editor block structure.
  Do not introduce React, Canvas UI, or Blockly as a runtime.
- Keep one normalized, versioned `ProjectDoc` as the editable source of truth.
- Project that model into SnapScript, Logo, and S-expressions and render each in
  Ledger and Blocks modes.
- Keep UI state such as selection, focus, drag target, zoom, and sidebar controls
  outside `ProjectDoc`.
- Apply validated, immutable patch operations through one store. Components
  render from state; they do not independently modify the document.
- Keep execution, parsing, serialization, persistence, and tutor behavior behind
  interfaces, but use mock implementations for the proof of concept.
- Use the existing editorial palette and interaction vocabulary as hypotheses.
  The first visual diff baselines are review points, not permanent approvals.
- Preserve the current shellback repository and license cleanup work, but do not
  let repository curation block the first working browser slice.

## Scope

### In scope

- A reusable model package with `ProjectDoc`, node types, fixtures, patch
  operations, validation, selection state, and undo/redo.
- The components listed in [Web component inventory](#web-component-inventory),
  with a dedicated live preview/demo page for each.
- All six combinations of SnapScript, Logo, and S-expression text with Ledger
  and Blocks rendering.
- Mock `poly` and other small projects that exercise nesting, calls, literals,
  multiple roots, long labels, Unicode, and invalid mutation attempts.
- Inline atom editing, Ledger word swapping, Blocks whole-block moves,
  before/after/inside block snapping, invalid-drop rejection, focus retention,
  undo, redo, and reset.
- Property-based data binding, deterministic custom events, and a visible
  diagnostic view of the current model in preview pages.
- Component unit tests, browser visual diffs, integration tests, full-app visual
  diffs, and final acceptance tests.
- Basic keyboard, focus, reduced-motion, high-contrast, and accessible-name
  coverage required to make the interaction testable by real users.
- A standalone `demo/` experience that demonstrates the complete proof of
  concept without UCBLogo or a network service.

### Out of scope

- Executing Logo or connecting the editor to UCBLogo Web Edition.
- Implementing or integrating SnapScript PEG, UCBLogo bridges, WASM runtime,
  turtle graphics, output, pause/stop, or tail-call behavior.
- AI tutor behavior, proposal generation, model configuration, or tutor network
  calls.
- Production `.sbx` persistence, URL sharing, accounts, cloud services, or
  synchronization.
- Blockly integration, Snap! code reuse, or importing third-party editor code.
- Performance claims such as 60fps until browser evidence supports them.
- Completing packaging, publishing, submodule conversion, or upstream branch
  creation unless needed to keep the proof of concept reproducible.

## Delivery rules

1. Build one thin vertical slice at a time. A slice is not complete until its
   component pages, model behavior, component tests, browser test, and visual
   baselines are green.
2. Prefer a visible, interactive increment over another written specification.
3. Keep the first implementation small enough to review: a deterministic model,
   one canonical mock project, the six projections, and one mutation path per
   slice.
4. Use test-first changes. Write the observable model or browser expectation
   before implementing the behavior.
5. Record new visual behavior as a baseline only after a human reviews the
   rendered screenshot. Updating a baseline is a design decision, not a routine
   fix.
6. Do not defer a test because the visual component is “just a demo.” Every
   shipped component and every preview page is covered.
7. Keep each increment independently runnable. A failing later experiment must
   not hide a working earlier proof-of-concept demo.
8. Do not expand into runtime integration when a model, binding, drag, or focus
   defect remains.

## POC acceptance definition

The proof of concept is ready for design review only when all of the following
are demonstrated in the standalone demo:

- [ ] A reviewer can load the demo without a backend, credentials, WASM build, or
      UCBLogo checkout.
- [ ] One `ProjectDoc` drives all six language/render combinations.
- [ ] Switching language or render mode preserves selection and the underlying
      node IDs.
- [ ] Changing an atom in one view updates the same atom in all other views.
- [ ] A Blocks drag moves the whole block or subtree and shows a ghost, valid
      before/after/inside targets, and the final snap position.
- [ ] A self-drop or cycle-producing move is rejected visibly and leaves the
      model unchanged.
- [ ] A Ledger word drag previews compatible word targets and swaps values
      atomically without moving the surrounding row or subtree.
- [ ] Double-click, `Enter`, keyboard edit completion, `Escape`, and blur produce
      a predictable inline-edit transaction and preserve focus.
- [ ] The sidebar follows the selected node independently of the main projection
      mode and exposes plain-language text for the same selection.
- [ ] Undo restores the exact previous canonical model; redo reapplies it; reset
      restores the deterministic mock fixture.
- [ ] The model observer and public events expose the same committed revision
      and contain no transient drag or focus state.
- [ ] The assembled demo passes the component, integration, visual, keyboard, and
      final acceptance gates in [Test strategy](#test-strategy).
- [ ] The reviewed visual baselines represent desktop, narrow desktop, and mobile
      layouts and the primary drag/edit states.

## Canonical data and binding contract

### `ProjectDoc`

The canonical document is an immutable value with:

- `schemaVersion`.
- Project metadata such as `id`, `name`, and `updatedAt`.
- `nodesById`, a normalized map of nodes.
- `rootIds`, the ordered root node IDs.
- Stable node IDs and node kinds for definitions, containers, commands, calls,
  literals, and comments.
- Child references by ID rather than nested mutable UI objects.
- Source metadata and unsupported/provenance fields when needed for later
  codecs.

The proof of concept intentionally supports a small, useful language surface.
The initial fixtures cover:

- `to poly of size with angle`.
- `repeat 4`.
- `move size steps`.
- `right 90 degrees`.
- `pen down` and `pen up`.
- `poly of 80 with 90`.
- `say text ... end text`.
- Literal text, numbers, identifiers, and one Unicode label.

### UI state

Selection, hovered node, focused atom, drag state, snap candidate, mode,
scroll position, sidebar selection, and open inline editor are separate from
`ProjectDoc`. They must not appear in model snapshots or public change events.

### Store and mutation protocol

The store owns:

- `document`.
- `revision`.
- `selection` and the rest of the UI state.
- `undoStack` and `redoStack`.
- A validated transaction function.

The proof of concept implements these atomic operations first:

- `set_atom`: validate and replace one literal/identifier value.
- `swap_atoms`: swap two compatible atom slots.
- `move_node`: place a node before, after, or inside a valid container.
- `reset_project`: replace the document with a copied fixture.

Every mutation:

1. Validates referenced IDs, node ownership, parentage, cycle prevention, and
   target compatibility before changing state.
2. Produces one immutable next document and one incremented revision.
3. Emits an accepted or rejected transaction result with a stable reason code.
4. Preserves focus and selection when the referenced node still exists.
5. Clears redo history on a successful new mutation.

### Public data binding

`<shellback-studio>` and `<shellback-editor>` support:

- A `.project` property that accepts a complete `ProjectDoc`.
- A `readonly` boolean property.
- An `initialProject` fallback for the standalone demo.
- A `shellback-project-change` event containing the committed document, revision,
  and applied patch operations.
- A `shellback-selection-change` event for host-owned navigation.
- A `shellback-mutation-rejected` event with a human-readable message and stable
  reason code.

Assigning a new `.project` value is an external-state replacement. It selects no
node by default, clears transient drag state, and retains the selection only if
the selected ID remains valid. Event handlers never mutate the event detail.

## Web component inventory

The inventory below is the expected first shipping component set. Internal
helpers may be extracted later, but each listed custom element is independently
demonstrable and tested.

### `<shellback-studio>`

**Responsibility**

Public orchestration component and embeddable app. Owns the editor store instance,
toolbar, sidebar, live region, project binding, and app-level reset/undo/redo.

**Preview page**

`demo/components/shellback-studio.html` shows:

- An embedded component bound to the canonical `poly` fixture.
- An empty/skeleton project and a long-content project.
- External controls that replace `.project`, toggle `readonly`, and display
  emitted events and the latest `revision`.

**Acceptance criteria**

- Accepts and replaces `.project` without retaining stale nodes or drag state.
- Emits one project-change event for each accepted transaction, and none for
  rejected transactions or transient pointer movement.
- Preserves the component contract when embedded in a host page with unrelated
  CSS.
- Renders at 1440 x 900, 1024 x 768, and 390 x 844 without clipped controls or
  horizontal page overflow.
- Provides named landmark regions for editor, toolbar, sidebar, and status.
- Unit tests cover property replacement, read-only behavior, event detail
  immutability, and reset/undo/redo wiring.
- Visual diffs cover populated, empty, selected, narrow, and mobile states.

### `<shellback-editor>`

**Responsibility**

Renders the six-projection editor surface and coordinates selection, mode,
editing, drag intent, and the currently active view.

**Preview page**

`demo/components/shellback-editor.html` shows all six projections for the same
live mock store, with buttons that mutate the document externally while the
editor remains mounted.

**Acceptance criteria**

- Re-renders from node identity and does not replace focus when an unrelated node
  changes.
- Language and mode changes use the same `ProjectDoc` and preserve valid
  selection.
- External project replacement updates every visible node in the next render.
- A read-only editor displays the full project but disables mutation entry
  points.
- Keyboard tree navigation and `aria-selected` state are consistent across
  projections.
- Unit tests cover six-mode rendering, external replacement, selection retention,
  and read-only mutation blocking.
- Visual diffs cover all six default projections and a selected nested node.

### `<shellback-editor-toolbar>`

**Responsibility**

Controls projection language, render mode, undo, redo, reset, and a compact
status showing the active revision.

**Preview page**

`demo/components/shellback-editor-toolbar.html` demonstrates enabled, disabled,
undoable, redoable, focused, and narrow layouts.

**Acceptance criteria**

- Exposes a semantic toolbar and native controls with visible focus.
- The selected language and render mode match the controlled properties.
- Undo/redo/reset emit intent events and never mutate the project themselves.
- Disabled states are exposed to assistive technology and visual styling.
- Unit tests cover every event, disabled controls, and keyboard activation.
- Visual diffs cover desktop, narrow, hovered, focused, disabled, and
  revision-changed states.

### `<shellback-ledger-view>`

**Responsibility**

Renders a normalized tree as nested Ledger hunks and rows. DOM nesting is the
hierarchy: a hunk owns its connected bar and contains its rows and child hunks.
Individual rows, words, and atoms retain independent drag intents.

**Preview page**

`demo/components/shellback-ledger-view.html` includes shallow, deep, long-name,
Unicode, selected, word-dragging, compatible-target, incompatible-target, and
reduced-motion fixtures in all three languages.

**Acceptance criteria**

- Every rendered row maps to one stable node ID and reports its depth and
  container role.
- Alternating paper bands and line gutters remain stable while nested hunk DOM
  provides indentation and connected rail geometry.
- Long labels wrap or truncate by an explicit rule without obscuring the gutter,
  handle, focus ring, or target markers.
- Hovering/focusing/changing selection does not reorder rows or shift line
  numbers.
- Word target classes are derived from validated compatible-slot candidates
  rather than raw pointer position alone.
- A Ledger hunk bar is a semantic ≥44px chunk target with cap, foot, symbol,
  label, focus, and valid/invalid snap state. It is not color-only.
- A whole Ledger row can emit a single-line drag; descendant rows do not move
  with it.
- Unit tests cover flattening, closing rows, depth, selection, and target
  attributes for the three languages.
- Visual diffs cover all three languages, deep nesting, focus, word ghost,
  compatible targets, incompatible targets, and mobile width.

### `<shellback-blocks-view>`

**Responsibility**

Renders the same model with block hats, C-mouths, nested pills, semantic
connections, selection, focus, and snapping affordances.

**Preview page**

`demo/components/shellback-blocks-view.html` includes definition, repeat,
call, literal-only, deep nesting, selected, and drag-target examples in all
three languages.

**Acceptance criteria**

- Uses the same stable node IDs and mutation intent as the ledger view.
- Nested block geometry follows the canonical parent/child relationships.
- Hats, C-mouths, pills, labels, and connectors retain readable contrast and
  non-color selection cues.
- A block drag reports the whole subtree size and exposes valid snap geometry.
- At mobile width, horizontal content remains inside the editor's deliberate
  scroll region and never expands the page.
- Unit tests cover stable attributes, nesting, selected state, and language
  rendering.
- Visual diffs cover all three languages, nested definition/repeat, focused
  atom, active drag, valid drop, invalid drop, and mobile scroll state.

### `<shellback-atom>`

**Responsibility**

Displays and edits a literal or identifier with pointer drag, keyboard entry,
inline editing, cancellation, and compatibility feedback.

**Preview page**

`demo/components/shellback-atom.html` shows number, identifier, text, Unicode,
long, selected, compatible, incompatible, editing, invalid, disabled, and
read-only states.

**Acceptance criteria**

- Emits an edit-start intent on double-click or `Enter`.
- Commits once on `Enter` or blur, cancels on `Escape`, and never commits an
  unchanged value.
- Keeps a predictable accessible name in display and editing states.
- Preserves selection and focus after a committed rerender.
- Emits typed atom-drag intent while pointer movement remains below the drag
  threshold.
- Rejects incompatible swaps through the store result rather than merely changing
  local DOM text.
- Unit tests cover all display types, commit, cancel, blur, no-op, invalid input,
  focus, read-only, and compatibility states.
- Visual diffs cover display, focus, editing, compatible target, incompatible
  target, invalid value, and narrow width.

### `<shellback-ledger-hunk>`

**Responsibility**

Represents one nested Ledger scope and owns its connected `<shellback-ledger-bar>`.
The light DOM child structure is the canonical visual hierarchy: the hunk
contains its header row, child rows, and nested child hunks.

**Preview page**

`demo/components/shellback-ledger-row.html` demonstrates nested procedure and
repeat hunks using actual nested DOM.

**Acceptance criteria**

- The hunk is a semantic group with one bar for the complete connected scope.
- The bar emits chunk drag events up; node ID, label, rail, selected, snap state,
  and read-only flow down as properties.
- The bar hit target is at least 44px wide and exposes text/symbol/safe-shape
  feedback in addition to color.
- Nested hunks compose from DOM structure rather than absolute overlay
  bookkeeping.
- Valid and invalid snapping have non-color labels and different outline shapes.

### `<shellback-ledger-bar>`

**Responsibility**

Renders the full-height connected rail, cap, foot, `↕` cue, ≥44px hit target,
and snap state for one hunk. It has no knowledge of row layout or model trees.

**Acceptance criteria**

- Emits `shellback-ledger-bar-chunk-drag-start`.
- Keyboard and pointer/touch activation produce the same intent.
- Read-only state disables the drag path.
- Uses native button semantics and exposes a speakable chunk label.

### `<shellback-ledger-row>`

**Responsibility**

Represents one canonical node as a Ledger `treeitem`. It is the direct parent of
`<shellback-atom>`, owns row-level semantics and presentation, and translates
atom events into node/field-scoped row events.

**Preview page**

`demo/components/shellback-ledger-row.html` shows definition, repeat, command,
call, Unicode, selected, nested, read-only, word-dragging, compatible targets,
incompatible targets, and all three language projections.

**Acceptance criteria**

- The custom element itself is a focusable `treeitem` with `aria-level`,
  `aria-selected`, `aria-posinset`, and a speakable name.
- It renders a right-justified, zero-padded line-number target on the left,
  expression, and one or more
  `<shellback-atom>` word/value elements from controlled node data. It owns no
  ancestry rail.
- Atom commits are forwarded once with node ID and field identity; the row
  never mutates the canonical model.
- Row selection, keyboard focus, read-only state, language projection, atom word
  dragging, and compatible/incompatible target state are observable and
  host-controlled.
- The line-number gutter and the entire row can start a single-line move. The
  row never emits a chunk move; the owning hunk bar does.
- Unit tests cover semantic attributes, atom forwarding, selection, read-only
  propagation, nesting, and drop state.
- Visual diffs cover desktop, incompatible word target, nested rows, Unicode,
  selected, focused, stable selection geometry, and mobile scroll states.

### `<shellback-drag-overlay>`

**Responsibility**

Renders the pointer-following ghost, subtree/atom count, snap label, and motion
reduction behavior. It is presentation-only; a drag controller owns mutation
calculation.

**Preview page**

`demo/components/shellback-drag-overlay.html` lets a reviewer position chunk and
atom overlays and toggle before, after, inside, rejected, pointer, and
touch-sized variants without performing a real drag.

**Acceptance criteria**

- Ghost content is non-interactive and excluded from the accessibility tree.
- Chunk ghosts report their subtree count; atom ghosts show the dragged value.
- The overlay never captures pointer events and cannot prevent target hit
  testing.
- Position clamping keeps the ghost within the viewport.
- Invalid and disabled snap states have a non-color cue.
- Reduced-motion mode removes trailing/scale animation but not state feedback.
- Unit tests cover chunk/atom labels, labels for snap positions, clamping, and
  reduced-motion attributes.
- Visual diffs cover atom, chunk, each snap position, rejection, and viewport
  edge clamping.

### `<shellback-sidebar>`

**Responsibility**

Shows the selected node, its plain-language explanation, independent snippet
projection controls, diagnostics, landmarks, and mock proposal controls.

**Preview page**

`demo/components/shellback-sidebar.html` demonstrates no selection, selected
leaf, selected container, warnings, narrow collapsed layout, and independently
chosen sidebar modes.

**Acceptance criteria**

- The sidebar's language and render controls do not change the main editor.
- Selecting a node updates its detail without resetting the sidebar's own view
  preferences.
- Plain-language, diagnostic, and patch information are visually and
  semantically distinct.
- Long content remains scrollable without moving the editor.
- Unit tests cover independent mode state, selection changes, empty state, and
  diagnostic messaging.
- Visual diffs cover empty, leaf, container, warning, both render modes, narrow,
  and mobile states.

### `<shellback-snippet-preview>`

**Responsibility**

Renders a selected node or small node set in a compact Ledger or Blocks
projection with configurable language and an explicit `speakable` summary.

**Preview page**

`demo/components/shellback-snippet-preview.html` includes leaf, container,
empty, long, and invalid fixture snippets across six modes.

**Acceptance criteria**

- Uses the canonical projection functions rather than duplicating text
  formatting.
- A snippet selection outside the supplied document renders a defined error state.
- The component remains read-only and never registers drag/edit mutation
  handlers.
- The speakable text remains available regardless of language or visual mode.
- Unit tests cover all six modes, missing IDs, empty snippets, and read-only
  behavior.
- Visual diffs cover all six modes plus empty and error states.

### `<shellback-landmarks>`

**Responsibility**

Lists navigable program landmarks such as definitions, containers, and top-level
calls, with synchronized selection and focus.

**Preview page**

`demo/components/shellback-landmarks.html` shows shallow and deeply nested
projects, duplicate labels, selection, focus, and an empty project.

**Acceptance criteria**

- Landmark labels are unique in context even when user-authored names repeat.
- Activating a landmark emits the target node ID without mutating the model.
- Selection from the editor updates the corresponding landmark if one exists.
- Keyboard focus moves predictably to the target after the host handles the
  event.
- Unit tests cover generated labels, duplicate names, stale IDs, and event
  payloads.
- Visual diffs cover empty, populated, nested, selected, focused, and mobile
  states.

### `<shellback-announcer>`

**Responsibility**

Provides the polite, deterministic announcement channel for selection, accepted
edits, rejected mutations, mode changes, and undo/redo.

**Preview page**

`demo/components/shellback-announcer.html` includes a visible diagnostic mirror
that is present only on the demo page, plus controls for each announcement
category.

**Acceptance criteria**

- Coalesces rapid pointer movement and announces no raw drag coordinates.
- Announces one transaction result for each accepted or rejected commit.
- Allows the same message to be announced again after an intervening interaction.
- Does not announce transient node hover or uncommitted editor keystrokes.
- Exposes no duplicate live regions in the assembled app.
- Unit tests cover message replacement, repeat messages, priority, and no-op
  events.
- Visual diffs confirm the component is visually hidden in the real app and that
  the demo's diagnostic mirror is readable.

## Dragging and snapping model

Dragging is a store transaction preview, not a direct DOM rearrangement. Its
meaning depends on render mode:

- **Blocks mode:** complete blocks/subtrees move and snap before, after, or
  inside valid block containers, like Snap!/Blockly-style construction.
- **Ledger mode:** individual words/atoms move between compatible slots, a whole
  row moves as one line, and a connected hunk bar moves that hunk and its
  descendants as a chunk.

### Chunk drag

- In Blocks mode, starts from a block/handle after the pointer threshold.
- In Ledger mode, starts from the owning `<shellback-ledger-hunk>`'s full-height
  bar. Nested hunk DOM defines the exact subtree ownership.
- Carries the node ID, immutable subtree IDs, pointer origin, and projected ghost
  label.
- Computes `before`, `after`, or `inside` candidates from semantic block/hunk
  geometry.
- Rejects descendants, unknown IDs, non-container `inside` targets, and no-op
  positions.
- On drop, sends one `move_node` patch. Pointer cancel or rejection creates no
  model revision.
- A successful drop updates every projection from the one committed model.

### Atom drag

- Starts from `<shellback-atom>` after the pointer threshold is crossed in Ledger
  mode.
- Carries the node ID, field ID, word kind, current value, and pointer origin.
- Only exposes targets with compatible slot kinds.
- Sends one `swap_atoms` patch on a valid drop.
- Does not allow partial swaps or stale target IDs.

### Ledger line drag

- Starts from the line-number gutter or any non-interactive area of the Ledger
  row.
- Carries only that statement ID, not its nested descendants.
- Snaps line ordering while preserving DOM hunk ownership.

### Pointer, touch, and keyboard parity

- Pointer and touch use the same mode-specific intent and hit-test types.
- A keyboard cut/move/drop design is represented in the store test suite before
  the POC is accepted, even if the UI starts with simpler keyboard equivalents
  such as select, move before, move after, and move inside actions.
- Focus returns to the moved atom/block or the nearest surviving ancestor after
  rerender.

## Preview and mock-data requirements

Every shipped component has:

- One static route under `demo/components/`.
- At least two live examples bound to copied mock data.
- One control that mutates the bound property so the preview proves data binding.
- Visible state controls for relevant modes, read-only, focus, and error states.
- A JSON/model inspector that shows canonical state, revision, and emitted
  events.
- A reset button that restores the exact fixture.
- A fixed, deterministic viewport for its visual test and additional responsive
  variants where layout is meaningful.

`demo/components/index.html` links every component page. `demo/index.html` is the
assembled proof-of-concept entry point rather than the only component showcase.

The primary mock fixtures are:

- `poly-small`: the shortest recognizable nesting example.
- `poly-complete`: definition, repeat, commands, arguments, call, and output.
- `wide-and-long`: wrapping, Unicode, long identifiers, and many siblings.
- `invalid-targets`: disconnected and cycle-producing test setup, never a valid
  canonical project exposed as accepted state.
- `empty-project`: zero roots and no selection.

## Test strategy

### Model unit tests

Use deterministic, browser-independent TypeScript tests for:

- Document validation and fixture validity.
- Stable node lookup and root ordering.
- `set_atom`, `swap_atoms`, and every move position.
- Cycle prevention, self-drop, unknown IDs, incompatible slots, and no-op
  rejection.
- Immutable inputs and event details.
- Undo, redo, reset, revision changes, and focus/selection retention.
- Projection consistency across every supported node kind and language.

Property-style sequences are required for model history and move validation so
random-looking operation chains never create duplicate ownership or cycles.

### Component unit tests

Use TypeScript Mocha and Chai tests for DOM component contracts in a
deterministic DOM environment. Use TypeScript TestCafe fixtures for behavior
that requires a real browser. Every shipped custom element must have:

- A default render test.
- Property-to-DOM binding and DOM-to-event tests.
- Accepted and rejected user-action tests.
- Keyboard, focus, and accessible-name tests.
- Read-only/disabled tests when applicable.
- Responsive assertions for overflow and control visibility.
- Visual-diff coverage for the states listed in its acceptance criteria.

Visual component tests load that component's dedicated preview route, wait for
`document.fonts`, animation settlement, and a stable `data-ready` marker before
capturing. Baselines must not depend on cursor position, wall-clock time, random
IDs, or live external resources.

### Integration tests

Browser integration tests cover combinations that cross component boundaries:

1. Set `.project`; observe identical canonical nodes in all six projections.
2. Switch projection; selection and inline editor state survive by node ID.
3. Commit an edit; assert the event, sidebar, all six projections, and history
   revision update together.
4. Perform a Blocks chunk move, then verify its structure in Ledger.
5. Perform a Ledger atom swap, then verify its values in Blocks.
6. Reject a self-drop/cycle and assert model, revision, focus, and history do not
   change.
7. Trigger undo/redo and verify all views return to exact canonical fixtures.
8. Switch the sidebar independently from the main editor.
9. Activate a landmark and verify selection/focus in the active view.
10. Reload the assembled mock demo and compare its reset state to the canonical
    fixture.

### Visual regression suite

Use TestCafe for deterministic preview-page capture and later full-app
acceptance. Visual screenshot comparison runs compare the current image with
reviewed baselines and fail on changed pixels outside an explicitly documented
tolerance. The screenshot runner is separate from semantic Mocha/Chai unit tests;
a passing screenshot is not a substitute for an assertion about model or
accessibility behavior.

Minimum visual matrix:

- Desktop Chromium: 1440 x 900.
- Narrow desktop Chromium: 1024 x 768.
- Mobile Chromium emulation: 390 x 844.
- High-contrast/reduced-motion Chromium states for active interaction controls.

The POC visual suite captures:

- Every component preview in its declared states.
- The six assembled projections.
- Main toolbar and sidebar states.
- Inline edit.
- Chunk drag with each snap state.
- Atom drag with compatible/incompatible targets.
- Accepted/rejected mutation feedback.
- Empty, populated, and long-content projects.

Firefox and iPad Safari visual/interaction coverage is a post-POC matrix item
unless a drag behavior is browser-specific and needs earlier diagnosis.

### Final acceptance test

The final acceptance test runs only against the assembled standalone demo:

1. Start from a fresh page and verify the expected canonical revision.
2. Select SnapScript Ledger and edit a repeat count.
3. Verify the new value in SnapScript, Logo, and S-expression projections.
4. Switch to Ledger/Blocks and preserve selection.
5. In Blocks mode, move a repeat subtree before, after, and inside valid targets.
6. Attempt a descendant/self block drop and confirm the explicit rejection
   message.
7. Swap two compatible atoms and attempt one incompatible swap.
8. Verify sidebar speech, landmark navigation, undo, and redo.
9. Reset and compare the entire model inspector to the fixture.
10. Compare final desktop, narrow, and mobile app screenshots to reviewed
    baselines.
11. Inspect the browser console for uncaught errors and accessibility runner
    findings.

The final acceptance test must not depend on UCBLogo, a server API, network model
calls, or generated WASM files.

## Agile delivery increments

### Increment 0: Make the scaffold truthful and testable

**Value**

A clean page and reusable fixtures replace the counter sample, so each subsequent
slice has a deterministic runtime and evidence path.

**Work**

- Remove the counter's sample behavior.
- Add the model interfaces, `poly-small` fixture, and preview index.
- Add browser-independent tests, component tests, and screenshot runner scripts.
- Add one placeholder `<shellback-editor>` with a model inspector.
- Add `npm` commands for `test:unit`, `test:integration`, `test:visual`, and
  `test:acceptance`.

**Exit gate**

The preview index and an empty editor load, the fixture is validated, baseline
capture is reproducible, and no UCBLogo dependency is imported.

### Increment 1: Render and bind the six views

**Value**

The existing 3 x 2 concept becomes visible, clickable code based on one model.

**Work**

- Implement projection functions and the Ledger/Blocks components.
- Add toolbar mode controls and the assembled editor.
- Render `poly-complete` in all six views.
- Replace `.project` externally and observe every view update.

**Exit gate**

All six views pass semantic and visual component tests. Selection follows node
identity. The assembled demo is suitable for the first look-and-feel review.

### Increment 2: Inline edit and atom swapping

**Value**

The viewer becomes a real projectional editor before complex subtree dragging is
introduced.

**Work**

- Implement `<shellback-atom>`, edit validation, commit/cancel, and focus
  restoration.
- Implement `set_atom` and `swap_atoms`.
- Bind sidebar detail and announcements to committed results.

**Exit gate**

Editing or swapping one atom updates all projections and the sidebar, while
cancelled and invalid edits do not change the revision.

### Increment 3: Chunk dragging and snapping

**Value**

The highest-risk interaction becomes tangible for iterative UX review.

**Work**

- Add semantic hit testing and `move_node`.
- Implement Blocks chunk drag and Ledger word drag, target compatibility, and
  mode-specific snapping/feedback.
- Add cycle prevention and rejected-drop explanation.
- Test pointer, touch emulation, cancellation, and focus after drop.

**Exit gate**

All drag acceptance scenarios pass. The model remains valid through property
tests, and reviewed drag-state screenshots capture each visual feedback state.

### Increment 4: Integrated shell, sidebar, and history

**Value**

The POC behaves like a coherent application rather than a collection of
components.

**Work**

- Implement `<shellback-studio>`, sidebar, landmarks, announcer, undo/redo, reset,
  and the embedded binding API.
- Add mock project chooser and event/model inspector.
- Run the full integration and visual app matrices.

**Exit gate**

The [POC acceptance definition](#poc-acceptance-definition) passes, and the full
demo has no dependence on code execution.

### Increment 5: Evidence-driven design review and hardening

**Value**

Observed behavior replaces speculative design details with reviewed baselines
and concrete next steps.

**Work**

- Run the final desktop/narrow/mobile acceptance tests.
- Record a short browser interaction review: what feels clear, slow, ambiguous,
  or visually noisy.
- Fix POC defects before discussing feature expansion.
- Update the design specification from reviewed baselines and measured browser
  behavior.
- Separate “ship now,” “revise,” and “defer” decisions for every component.

**Exit gate**

A human approves or requests revisions to the working POC. Runtime work starts
only in a later plan after this gate.

## Enabling repository cleanup

Repository cleanup continues alongside the POC, but only where it unblocks
iteration:

1. Remove or replace scaffold-only README, Storybook, demo, and counter tests as
   each POC surface takes ownership of them.
2. Consolidate duplicate design artifacts after the working POC demonstrates
   which visual surface is authoritative.
3. Keep third-party and host-wrapper cleanup separate from component behavior.
4. Record and preserve unrelated host work; do not stage it with Shellback work.
5. Complete AGPL-3.0-only metadata, the public submodule conversion, and
   reference-only submodule work only after they no longer compete with the
   shortest POC path.
6. Establish the UCBLogo branch boundary after the POC design review, not before.
   No UCBLogo source or generated WASM artifact is required for this plan.

## Expected deliverables

- A runnable standalone Shellback Studio POC demo.
- A reusable `<shellback-studio>` embed contract.
- The tested web component set defined above, each with a separate live preview
  page and visual baselines.
- A normalized, versioned `ProjectDoc`, validated patch protocol, and immutable
  history behavior.
- Six coordinated projections with atom editing, Blocks chunk movement, Ledger
  word movement, and snap feedback.
- A sidebar, landmark navigation, live announcements, and event/model
  inspectors bound to the same canonical state.
- Unit, visual, integration, and final acceptance commands and their committed
  baselines.
- A reviewed list of design decisions supported by screenshots and interactions.
- A follow-on runtime plan that is intentionally absent from this POC.

## Risks and review questions

- The visual baseline can accidentally become an approved design. Every first
  baseline update must name the reviewer and design question it resolves.
- A broad component split can slow delivery. Components are extractable only when
  they have an observable contract; do not create wrappers without a preview or
  test requirement.
- Drag target geometry may differ substantially between Ledger and Blocks. The
  semantic intent and patch protocol must stay shared while hit testing remains
  view-specific.
- Pointer hit testing and focus restoration can conflict during rerenders. The
  POC must assert surviving node IDs and focus after every accepted move.
- DOM mutation order can produce visual drift without model drift. Visual and
  semantic tests are both required.
- Static text projections are not codecs. The POC deliberately avoids promising
  full SnapScript, Logo, or S-expression round-tripping.
- The initial component set may prove too coarse or too fine. The increment 5
  review may consolidate components, but it must preserve the public embedding
  contract and all acceptance behavior.
- Accessibility must be tested before the interaction is polished into an
  uncorrectable pointer-only pattern. Keyboard equivalents and semantic
  announcements are acceptance concerns, not later cleanup.

<!-- Co-authored by GitHub Copilot. Scope: Shellback Studio proof-of-concept plan. Model and reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs available. Elapsed wall-clock time: 3m 37s. -->
