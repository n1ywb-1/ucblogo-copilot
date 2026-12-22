---
name: shellback-studio-color-theme
description: "Create, extend, and review Shellback Studio theme colors with color-blind-safe defaults. Use for palette design, CSS color tokens, semantic state colors, editor syntax colors, focus and selection colors, contrast review, and accessible theme integration."
argument-hint: "Describe the Shellback Studio color or theme task."
---

# Shellback Studio Color Theme

Use [the default theme stylesheet](../../../shellback-studio/theme-colors.css)
as the canonical source for Shellback Studio color tokens. The defaults are
based on Paul Tol's
[colour schemes](https://sronpersonalpages.nl/~pault/), which are designed for
color-blind readers, screen use, and print.

## Workflow

1. **Preserve the palette roles.**
   - Use the **bright** scheme for categorical marks, lines, and legends.
   - Use the **dark** scheme for colored foregrounds and controls on white or
     very light surfaces.
   - Use the **pale** scheme only behind dark text or as subtle highlighting.
   - Keep neutral, structural colors separate from categorical data colors.
2. **Prefer semantic tokens.** Components should consume roles such as
   `--shellback-color-focus`, `--shellback-color-danger`, or
   `--shellback-color-procedure` instead of selecting a raw palette color
   directly.
3. **Keep categorical ordering stable.** When a UI has multiple series, use the
   `--shellback-color-series-*` variables in numeric order so repeated views
   assign the same colors consistently.
4. **Make states accessible without color alone.** Pair selection, focus,
   success, warning, danger, and valid/invalid drag states with text, icons,
   borders, patterns, shape, position, or motion. Preserve explicit
   `forced-colors` behavior where the component already provides it.
5. **Check contrast in context.** Use dark semantic colors for text on pale or
   white backgrounds. Do not assume that a categorical color is safe for small
   text merely because the category palette is color-blind-safe.
6. **Keep the source reusable.** Put shared defaults in
   `shellback-studio/theme-colors.css`. Component styles may override a
   semantic token locally, but shared palette changes belong in the canonical
   stylesheet.
7. **Validate the exact artifact.** Run Prettier on the CSS and the prose
   formatter on this skill. For visual changes, also validate rendered focus,
   disabled, selected, warning, danger, and forced-color states in a browser.

## Integration

Consumers may import the stylesheet globally or copy its custom properties into
the host theme system. Web components should continue to expose semantic
component-level custom properties rather than requiring their hosts to know
every internal color use.

Do not convert every existing Shellback Studio hard-coded color during a palette
task unless the user explicitly requests component integration. Palette
creation and component migration are separate scopes.

<!-- Co-authored by GitHub Copilot. Scope: Shellback Studio color theme skill. Model and reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs available. Elapsed wall-clock time: 1m 1s (partial measured task interval). -->
