# Notes for Claude

- No drafts: new posts and notes are written without `draft: true`. They go into a PR that Noé reviews, and they are refactored there (restructure, do not just append sections). Merge only when Noé explicitly says so.
- No em dashes anywhere in content or README.
- Use snake_case for custom names (front matter params, template variables, CSS classes).
- Dates include the time (e.g. `2026-12-12T16:28:00+01:00`) so that pieces published on the same day list newest first. Never use a time in the future: Hugo does not publish future-dated pages.
- Workflow: new pieces start as notes in `content/notes/`. When Noé says a note is done, promote it to a post as described in README.md ("Promote a note to a post"): move the file, add an alias for the old URL, set the date to the promotion day. Posts do not get the Claude line.
- Do not add the "written with Claude" line to notes by hand: everything under `content/notes/` gets it automatically through the cascade in `content/notes/_index.md`.
- Research notes: Noé gives a topic. Research it (prefer personal blogs and newsletters by practitioners, read each source in full), then summarise what the sources say. Keep own views out of the summary sections; they belong only in Recommendations. Format, about 600 to 1000 words: a 2 to 3 sentence TL;DR; 5 to 8 key insights, each a bold one-sentence insight plus 2 to 3 plain sentences, attributed to its sources in parentheses; a short "Where sources disagree" section; a "Recommendations" section with 4 to 7 numbered, actionable steps (attribute steps that come from sources, mark own suggestions with *(ours)*, and do chime in where the sources leave a gap); a "Sources" list with author, linked title, year and one line on what it adds. Keep sentences short and words plain. Check every claim against the source text before opening the PR.
- Only link to sources you have actually opened, or at least confirmed to exist. Never guess a URL.
- Check before pushing: `hugo build` runs without warnings and the feeds (`/index.xml`, `/posts/index.xml`, `/notes/index.xml`) are valid RSS.
