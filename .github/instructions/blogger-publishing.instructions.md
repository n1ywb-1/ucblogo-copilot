---
description: "Keep Blogger Markdown, generated HTML, and the deterministic converter aligned."
applyTo:
  - "**/*-blog.md"
  - "**/*-blog.html"
  - "scripts/bloggerhtml.py"
  - "scripts/testbloggerhtml.py"
---

# Blogger Publishing

- Treat `*-blog.md` as the source and `*-blog.html` as generated output.
- Generate Blogger fragments only with `scripts/bloggerhtml.py`.
- Keep output semantic and theme-compatible: no document wrapper, inline
  styles, syntax-highlighter spans, or generated `<h1>` duplicate of the
  Blogger post title.
- Run the converter's `--check` mode after generation.
- Preview in Blogger Compose view before updating a post.
- Preserve the existing title, permalink, labels, search description, and
  settings unless the user explicitly requests changes.
- Upload title cards and other images through Blogger; do not hand-write
  hosted image URLs.

<!-- Co-authored by GitHub Copilot. Scope: Blogger publishing instructions. Model: MAI Code 2; reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs. -->
