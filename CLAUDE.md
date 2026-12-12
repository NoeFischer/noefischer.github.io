# Notes for Claude

- No drafts: new posts and notes are written without `draft: true`. They go into a PR that Noé reviews, and they are refactored there (restructure, do not just append sections). Merge only when Noé explicitly says so.
- No em dashes anywhere in content or README.
- Use snake_case for custom names (front matter params, template variables, CSS classes).
- Workflow: new pieces start as notes in `content/notes/`. When Noé says a note is done, promote it to a post as described in README.md ("Promote a note to a post"): move the file, add an alias for the old URL, set the date to the promotion day. Posts do not get the Claude line.
- Do not add the "written with Claude" line to notes by hand: everything under `content/notes/` gets it automatically through the cascade in `content/notes/_index.md`.
- Only link to sources you have actually opened, or at least confirmed to exist. Never guess a URL.
- Check before pushing: `hugo build` runs without warnings and the feeds (`/index.xml`, `/posts/index.xml`, `/notes/index.xml`) are valid RSS.
