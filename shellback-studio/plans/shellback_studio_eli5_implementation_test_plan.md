# Shellback Studio — ELI5 Implementation & Test Plan

Think of Shellback Studio like **LEGO instructions that can instantly turn into a comic book, a short note, or an outline—without ever rebuilding the LEGO castle.**

* **The LEGO Castle (Brain):** The **SnapScript AST** (`ProjectDoc`). One flat list of pieces stored in memory.
* **The Paint Jobs (6 Views):** **3 Languages** (`SnapScript`, `Snap Logo`, `Snap Lisp`) × **2 Styles** (`Ledger` rows or `Blocks` shapes). Drawn with **`lit-html`** directly in the page (no Blockly, no React, no Canvas).
* **The Invisible Engine (Muscle):** **UCBLogo Web Edition** running silently in the background. It gives you **60fps SVG turtle drawings**, **tail-call optimization** (so huge recursive programs don't crash), and your **existing PEG-generated SnapScript interpreter**.
* **The Voice Helper (Tutor):** **Shellback**. It reads the invisible **SnapScript** sentence attached to every piece, so screen readers and voice always work in every view.

---

## Step 1: Build the Single Toy Box (Data Model)
**What you're building:** One plain JavaScript object (`ProjectDoc`) that holds every piece of code by its own unique ID (`n_1`, `n_2`, etc.).

1. Create a folder `src/model/` with:
   * `types.ts` — the shapes from `shellback_data_model.md` (`ProjectDoc`, `AstNode`, `EditorUIState`, `AstPatchOp`).
   * `store.ts` — holds the current `ProjectDoc` and a single function `applyPatch(ops)`.
2. Every time `applyPatch(ops)` runs:
   * It moves, swaps, adds, or edits the node IDs.
   * It updates the `speakable` SnapScript sentence on the changed piece and its parents.
   * It saves a copy to an `undoStack` array.
   * It tells the screen to redraw.

**How to test it (5 minutes):**
* Write 3 tiny unit tests (no browser needed):
  1. Move `n_fd` inside `n_rep` -> check `n_rep.bodyIds` contains `n_fd`.
  2. Try to move `n_poly` inside its own child `n_rep` -> make sure it **refuses** (no infinite loops!).
  3. Change `n_4.value` from `"4"` to `"6"` -> check `n_rep.speakable` automatically becomes `"repeat 6 times"`.

---

## Step 2: One Recipe Card Generates Everything (Declarative Config)
**What you're building:** One `verbs.config.json` file that lists every command once, so you never type the same rule in three places.

1. List your starter verbs (`move_forward`, `turn_right`, `set_pen_color`, `repeat`, `define`, `plus`, `say`).
2. For each verb, fill in: `snapscript`, `snaplogo`, `snaplisp`, `ucblogo`, and `speakable`.
3. Write a tiny script `scripts/generate.ts` (or just a JS helper module) that reads `verbs.config.json` and creates:
   * **3 Printers:** functions that turn any AST node into `SnapScript`, `Snap Logo`, or `Snap Lisp`.
   * **The Palette list:** the buttons shown in the sidebar.
   * **Shellback's cheat sheet:** the exact list of valid verbs and slots.
4. Keep your **existing SnapScript PEG grammar** for turning typed SnapScript prose into `ProjectDoc` nodes.

**How to test it:**
* Feed your starter `poly` AST into all 3 printers and print the output to the console.
* Round-trip check: Print `poly` as SnapScript -> parse it back with your PEG grammar -> check that the tree matches.

---

## Step 3: Build the 3 × 2 Viewer with `lit-html`
**What you're building:** The visual page in **light DOM** (`createRenderRoot() { return this; }`) so screen readers and normal CSS work effortlessly.

1. **Ledger View (`ledger`):**
   * Flatten the AST into rows with a `depth` number (`0`, `1`, `2`...).
   * Alternate row colors (`#fbf8f1` parchment and `#f2ece0` newsprint).
   * Indent text using `padding-left: calc(16px + depth * 32px)`.
   * Draw thin vertical rails on the left: **Plum** for `define`, **Copper** for `repeat`.
2. **Blocks View (`blocks`):**
   * Render the **exact same `AstNode` IDs** using simple CSS + small inline `<svg>` hat/notch shapes.
   * For `Snap Lisp`, wrap nested items in rounded pills with parentheses.
3. **Mode Switcher:**
   * Add buttons (and `Alt+Shift+M`) that change `doc.view.language` and `doc.view.renderMode`.

**How to test it:**
* Load `poly` and click through all 6 combos (`SnapScript Ledger`, `SnapScript Blocks`, `Snap Logo Ledger`, `Snap Logo Blocks`, `Snap Lisp Ledger`, `Snap Lisp Blocks`).
* Confirm that **changing a number in one view** immediately shows the new number in the other 5 views.

---

## Step 4: Add Chunk Dragging, Word Swapping, & Inline Editing
**What you're building:** Pointer-based dragging (`pointerdown` / `pointermove` / `pointerup`) that feels snappy and never breaks HTML5 drag-and-drop.

1. **Copper Tab = Chunk Drag:** Grabbing the left tab (or `define`/`repeat`) picks up that node **and** all of its nested children. Show a floating label like `chunk: repeat (4 nodes)` and highlight `before` / `after` / `inside` drop targets.
2. **Bordered Word = Atom Swap:** Grabbing a single word/number (`size`, `4`, `90`) and dropping it on another atom calls `applyPatch([{ op: 'swap_nodes', ... }])`.
3. **Double-Click / Enter = Inline Edit:** Turn just that single word into `contenteditable="true"`. Save on `Enter` or blur; cancel on `Escape`.

**How to test it:**
* Drag the entire `repeat` chunk above or below `run poly` -> verify all 3 child lines move with it.
* Drag `define poly` onto its own `repeat` child -> verify nothing breaks and it refuses to drop.
* Double-click `4`, type `8`, press `Enter` -> verify the `speakable` live region says `"repeat 8 times"`.

---

## Step 5: Plug In the Invisible UCBLogo Engine
**What you're building:** A tiny bridge (`src/runtime/ucblogo-bridge.ts`) that hands your program to the hidden UCBLogo Web Edition Wasm runtime.

1. Convert `ProjectDoc` to your SnapScript string (or directly to UCBLogo using the verb table).
2. Send it to your **existing PEG-generated SnapScript interpreter** inside UCBLogo Wasm.
3. Let UCBLogo handle **tail-call optimization** and render its **60fps native SVG** straight into the `<div id="stage">` container.

**How to test it:**
* Click **Run** on `poly` -> verify the spiral draws smoothly in SVG.
* Run a deeply recursive test (e.g., `spiral 500` levels deep) -> verify it finishes without a stack overflow error.

---

## Step 6: Wire Up the Shellback Sidebar & Accessibility
**What you're building:** The dark archival sidebar (`#1f1c18`) with its own independent snippet picker.

1. Add a tiny `Script | Logo | Lisp` toggle inside the sidebar that only changes `doc.view.sidebarLanguage`.
2. Always render an `aria-live="polite"` box bound to `node.speakable` so screen readers always hear plain English SnapScript, even if the user is looking at `Snap Lisp Blocks`.
3. Add a **Landmark list** button for each `define`, `repeat`, and `run` row so keyboard users can jump straight to any chunk.
4. Make every Shellback suggestion return an `AstPatchOp[]` array so the user clicks **"Apply patch"** and can hit **Undo** if they don't like it.

**How to test it:**
* Switch the main editor to **Snap Lisp Blocks**, switch the sidebar to **Snap Logo**, and hover/focus a row -> verify the **ARIA-LIVE / SPEAKABLE** box still reads plain English SnapScript.
* Turn on a screen reader (VoiceOver on Mac or NVDA on Windows) and tab through 3 rows -> verify each row announces clearly without reading raw SVG paths or punctuation soup.
* Apply a Shellback patch, then press **Undo** -> verify the tree returns to its exact previous state.

---

## Final "Ready to Ship" Checklist
- [ ] All 6 views render from the **exact same `ProjectDoc`**.
- [ ] No Blockly, no React, no Canvas UI anywhere in the bundle.
- [ ] Dragging a container moves its entire subtree; dropping inside itself is blocked.
- [ ] Inline editing works on `Enter` / `Escape` / blur without losing focus on re-render.
- [ ] Deeply recursive SnapScript program runs via UCBLogo Wasm with 60fps SVG output.
- [ ] `aria-live` always speaks SnapScript regardless of the active visual mode.
