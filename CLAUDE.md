# Notes for Claude

- Publish directly: new posts and notes are written without `draft: true` and go to `main` (via a PR that gets merged right away). Do not leave content as drafts.
- No em dashes anywhere in content or README.
- Use snake_case for custom names (front matter params, template variables, CSS classes).
- Do not add the "written with Claude" line to notes by hand: everything under `content/notes/` gets it automatically through the cascade in `content/notes/_index.md`.
- Only link to sources you have actually opened, or at least confirmed to exist. Never guess a URL.
- Check before pushing: `hugo build` runs without warnings and the feeds (`/index.xml`, `/posts/index.xml`, `/notes/index.xml`) are valid RSS.
