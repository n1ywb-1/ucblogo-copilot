# Component and Interaction Rules

These rules describe how Shellback Studio components are built. Deviations need
user approval.

## Architecture

- Write components in TypeScript with Lit. Put the class in `src/PascalName.ts`
  and the `customElements.define` call in `src/kebab-name.ts`, then export the
  class and its detail types from `src/index.ts`.
- The DOM hierarchy is the code hierarchy: hunks contain hunks and rows, and
  rows contain atoms and word buttons.
- Ledger rows render into light DOM (`createRenderRoot()` returns `this`) so
  that hunks, tests, and themes can reach them. Atoms and bars are standalone
  custom elements with their own styles.
- Components are **controlled**. They render properties and never mutate the
  project model. User actions emit bubbling, composed `CustomEvent`s named
  `shellback-<component>-<intent>` with typed detail interfaces, such as
  `shellback-ledger-row-word-commit`. The host owns the canonical state and
  decides whether to apply each intent.
- Keep validation in pure exported functions, such as
  `validateShellbackLedgerWordTokens`, so unit tests can cover it without a
  browser. Validation is spec-based for the supported node kinds; extend the
  specs rather than adding ad hoc parsing in event handlers.

## Words, editing, and validation

- Every visible token is a word, including Logo and S-expression punctuation
  such as `[`, `]`, `(`, and `)`. SnapScript calls have no punctuation words.
- Words are edited like input fields: double-click with a mouse or double-tap
  on touch. While editing, Enter or blur commits and Escape cancels. Atoms
  also start editing with Enter, but on a plain word button Enter or Space
  starts a keyboard drag. Plain words have no keyboard edit path yet; treat
  that as a known accessibility gap when designing new interactions.
- A syntactically invalid edit stays visible as an uncommitted draft with
  `aria-invalid="true"`, a text status message, and a non-color outline or
  pattern until the user repairs or cancels it. Never commit invalid syntax.
- Drag and snap is an atomic swap. Preview the drop target while dragging and
  apply the swap only when **both** resulting rows are valid. A rejected
  target shows a refusal cue (`data-word-drop-state`, a text label, and a
  shape or pattern change) and emits a rejected event instead of snapping.

## Accessibility and styling

- Use native buttons and inputs first; add ARIA roles, such as `treeitem`,
  only where native semantics fall short.
- Make interactive targets at least 44 by 44 CSS pixels, including drag bars
  and line targets.
- Never use color alone for a state. Pair focus, selection, valid, invalid,
  and drop states with text, icons, borders, outline shapes, or patterns.
- Consume semantic `--shellback-color-*` tokens with built-in fallbacks, and
  add a `@media (forced-colors: active)` block for every new state. See the
  [color theme skill](../../shellback-studio-color-theme/SKILL.md).
- Prefer modern CSS such as cascade layers, `:has()`, `color-mix()`, logical
  properties, and container queries when the supported browsers handle them.

## Lit gotchas

- `?aria-invalid=${cond}` renders an empty string, not `"true"`. Use
  `aria-invalid=${cond ? 'true' : nothing}` for `aria-*` states.
- For drag previews, resolve the target under the pointer with
  `document.elementFromPoint` on each move. On touch, `event.target` stays on
  the element where the pointer started.
- Satisfy the repository ESLint rules (`default-case`, `no-nested-ternary`,
  `no-void`, `no-case-declarations`, `no-use-before-define`) instead of
  disabling them. Use an interface to break circular helper references.

<!-- Co-authored by GitHub Copilot. Scope: Shellback Studio front-end workflow skill. Model and reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs available. -->
