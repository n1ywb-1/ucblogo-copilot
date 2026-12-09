---
name: blogger-publishing
description: "Prepare and update Blogger posts from Markdown with deterministic, Blogger-friendly HTML. Use for converting blog Markdown, updating a Blogger post, and verifying the published result."
argument-hint: "Markdown post path and Blogger post URL"
---

# Blogger Publishing

Use the host-side converter rather than invoking Pandoc directly:

```sh
python3 scripts/bloggerhtml.py path/to/post.md \
  --output path/to/post.html
```

The Markdown file is the source of truth. The generated HTML should be a
semantic fragment without a document wrapper, inline styles, or syntax
highlighting spans.

## Workflow

1. Edit the Markdown source, not the generated HTML.
2. Generate or verify the HTML:

   ```sh
   python3 scripts/bloggerhtml.py path/to/post.md \
     --output path/to/post.html
   python3 scripts/bloggerhtml.py path/to/post.md \
     --output path/to/post.html \
     --check
   ```

3. In Blogger, open the post editor and replace the body in HTML view with the
   generated fragment.
4. Switch to Compose view and check headings, lists, links, and code blocks.
5. Update the post, then reopen the public URL and verify the article content
   and links.

Never replace the post title, labels, permalink, search description, or
settings unless the user explicitly requests those changes. Use Blogger's
editor to upload and insert images; do not infer or invent hosted image URLs.

<!-- Co-authored by GitHub Copilot. Scope: Blogger publishing skill. Model: MAI Code 2; reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs. -->
