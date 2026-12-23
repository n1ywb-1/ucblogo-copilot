# Shellback Studio — Design Specification (v1.1)

**Status:** Approved Baseline  
**UI Layer:** `lit-html` (Light DOM, keyed templates, native SVG/HTML; zero React, zero Canvas UI)  
**Canonical Representation:** Normalized **SnapScript AST** (`ProjectDoc`)  
**Runtime Kernel:** **UCBLogo Web Edition** (C / Emscripten / Wasm) — *hidden execution engine & extension language*  
**Visual Matrix:** **3 UI Languages** (`SnapScript`, `Snap Logo`, `Snap Lisp`) × **2 Render Modes** (`Ledger`, `Blocks`)

---

## 1. Core Design Decisions

1. **UCBLogo stays under the hood.** UCBLogo Web Edition provides three critical capabilities that make it worth keeping as the silent kernel:
   * **60fps native SVG graphics** out of the box.
   * **Proper tail call optimization (TCO)** for heavily recursive Snap programs.
   * **Your existing PEG-generated SnapScript interpreter** already running in UCBLogo.
2. **No separate "text mirror" in the sidebar.** The workspace itself projects the active language and render mode over the same keyed AST nodes.
3. **3 × 2 UI Matrix:**
   * **SnapScript** — accessible natural-language prose (default workspace language & always-in-memory speakable shadow layer).
   * **Snap Logo** — concise Logo-derived phrasing for word/sentence play and classic Snap ergonomics.
   * **Snap Lisp** — parenthesized S-expressions for structural editing, AST diffs, and tutor patches.
   * Each language renders in either **Ledger Mode** (editorial archival striping + cumulative depth indentation + nesting rails) or **Blocks Mode** (light-DOM SVG hats, C-mouths, and nested pills).

---

## 2. Visual & Interaction Design (Approved Editorial Palette)

* **Archival Ledger Striping:** Alternating warm parchment (`#fbf8f1`) and newsprint (`#f2ece0`) rows with a fixed line-number gutter (`#e9e2d2`), iron-gall ink (`#231f1b`), and muted prepositions (`#756c60`).
* **Hierarchy Without Busyness:**
  * Cumulative depth indentation (`padding-left: calc(16px + depth * 32px)`).
  * Thin semantic nesting rails: **Plum (`#6e3b52`)** for procedure definitions, **Copper (`#b4652a`)** for control loops/scopes, and **Verdigris (`#1f5c52`)** for commands, active snap targets, and focus.
* **Two-Tier Drag-and-Drop:**
  * **Chunk Drag:** Grabbing the copper left tab (`.chunk-handle`) or container keyword (`define`/`repeat`) drags the entire nested subtree with a floating row-count ghost, indented `before`/`after` snap lines, and `inside` container drop strips.
  * **Atom Drag:** Grabbing any bordered word/expression token swaps values between compatible slots.
  * **Inline Edit:** Double-click or `Enter` edits a single atom in place; `Escape` cancels.

---

## 3. Canonical Data Model & Always-In-Memory Accessibility

The **SnapScript AST** (`shellback_data_model.md`) is the single source of truth:
* Flat normalized `nodes: Record<NodeId, AstNode>` map + `rootIds: NodeId[]` for O(1) lookup, keyed `lit-html` updates, and atomic `AstPatchOp[]` undo/redo.
* **Always-In-Memory Speakable Layer:** Every AST node maintains a `speakable` SnapScript string recomputed on mutation. Screen readers (`aria-label`, `aria-live="polite"`), TTS, and Shellback explanations always read from this canonical layer regardless of the active visual mode.
* **Independent Sidebar Snippet Picker:** Inside the Shellback sidebar, users can independently toggle snippet rendering between `Script`, `Logo`, and `Lisp` in either `Ledger` or `Blocks` mode while preserving speakability.

---

## 4. Declarative Code-Generation Pipeline

To maximize iteration speed, a single declarative verb/grammar manifest drives every layer:

* **SnapScript (PEG Grammar):** Reuse the existing PEG grammar that already compiles to the UCBLogo SnapScript interpreter.
* **Snap Lisp:** Trivially parsed with a small recursive-descent reader validated against the same verb manifest.
* **Snap Logo:** Table-driven parser keyed off each verb's `arity` and `logo` head (arbitrary legacy Logo delegates to the UCBLogo Wasm kernel).
* **Generated Outputs:** All 3 language printers, `speakable` shadow formatters, Lit block/ledger slot templates, sidebar palette entries, and Shellback's tool/schema manifest.

---

## 5. Phased Implementation Plan

1. **Phase 1 — Lit Core & 3 × 2 Renderer:** Port the approved prototype to `lit-html` light DOM over `ProjectDoc` with `Ledger` and `Blocks` views for `SnapScript`, `Snap Logo`, and `Snap Lisp`.
2. **Phase 2 — Declarative Codec & PEG Integration:** Wire the existing SnapScript PEG grammar and verb manifest into bidirectional printers and the `speakable` recomputer.
3. **Phase 3 — UCBLogo Wasm Bridge:** Connect the AST patch pipeline to the hidden UCBLogo Web Edition runtime with 60fps SVG stage output and TCO execution.
4. **Phase 4 — Shellback Tutor & Serialization:** Add the AST-aware Shellback agent drawer (independent snippet picker + diff patch previews), `.sbx` serialization, and URL snapshot sharing.
