# noefischer.github.io

Personal site of Noé Fischer, built with [Hugo](https://gohugo.io) and published to GitHub Pages at <https://noefischer.github.io/>.

There is no external theme. The layouts live in `layouts/` and the styles in `static/assets/styles.css`.

## Structure

```
.
├── hugo.toml                       # Site config: title, menu, feeds, params
├── content/
│   ├── _index.md                   # Home page intro line
│   ├── about.md                    # About page
│   ├── posts/                      # Essays
│   │   ├── _index.md
│   │   └── <slug>.md
│   └── notes/                      # Research notes, written with Claude
│       ├── _index.md               # Sets written_with_claude for everything below
│       └── <slug>.md
├── layouts/
│   ├── baseof.html                 # Shared page shell
│   ├── home.html                   # Home page: intro and latest items
│   ├── section.html                # Section pages (/posts/, /notes/, ...)
│   ├── page.html                   # Single posts, notes and the about page
│   ├── 404.html                    # Not found page
│   ├── rss.xml                     # All RSS feeds, with full content
│   └── _partials/                  # head, nav, footer, attribution, page_list
├── static/assets/                  # styles.css and images, served at /assets/
├── scripts/check_site.py           # Automated checks, run in CI before deploying
└── .github/workflows/hugo.yml      # Check, build and deploy to GitHub Pages
```

## Add a post

Create `content/posts/<slug>.md`:

```markdown
---
title: My post title
date: 2026-12-12T16:28:00+01:00
description: One sentence shown in lists and in the page description.
---

Write the post in Markdown here.
```

Pushing it to `main` publishes it. To keep a file unpublished for now, add `draft: true` to its front matter: drafts are not built and do not appear in feeds.

You can also let Hugo create the file for you: `hugo new content posts/<slug>.md`.

## Add a note

Create `content/notes/<slug>.md` with the same front matter as a post.

Every page under `content/notes/` automatically gets `written_with_claude: true` through the `cascade` in `content/notes/_index.md`. That shows the line "Research notes, written with Claude, edited by Noé" on the page and at the top of its RSS item. You do not need to add anything to the note itself. The text of that line is set in `hugo.toml` as `claude_attribution`.

Notes are the working space: a note is published while it is still being reviewed and refined. When it is finished, promote it to a post.

## Promote a note to a post

1. Move the file: `git mv content/notes/<slug>.md content/posts/<slug>.md`.
2. In its front matter:
   - add `aliases: ["/notes/<slug>/"]`, so the old note URL redirects to the post,
   - set `date` to the time of promotion.
3. Push to `main`.

The post appears as a new item in `/posts/index.xml` and `/index.xml`, and the note disappears from `/notes/`. Posts do not show the Claude line: it only appears under `content/notes/`.

## RSS feeds

Feeds contain the full content of each item.

| Feed | Contents |
| --- | --- |
| `/index.xml` | Everything from posts and notes |
| `/posts/index.xml` | Posts |
| `/notes/index.xml` | Notes |

Every page links the site-wide feed and the feed of its own section in `<head>`, so feed readers like NetNewsWire can discover them from any page URL.

## Preview locally

Install Hugo (extended edition, version 0.146 or newer; CI uses 0.172.1), for example with `brew install hugo`. Then run:

```bash
hugo server
```

and open <http://localhost:1313>. The page reloads when you save a file. To include drafts in the preview, run `hugo server --buildDrafts`.

To check a full production build, run `hugo build`. The output goes to `public/`, which is ignored by git.

## Checks

`scripts/check_site.py` checks the rules in `CLAUDE.md` that a script can decide. It runs in two parts:

| Command | What it checks |
| --- | --- |
| `python3 scripts/check_site.py source` | Front matter: title, description, date with time and offset, no future dates, no `draft: true`, snake_case keys, the Claude line only through the notes cascade. No em dashes in content or README. snake_case CSS classes and template variables. Research note format: TL;DR of 2 to 3 sentences, the four sections in order, 5 to 8 numbered key insights with sources in parentheses, 4 to 7 recommendations that are attributed or marked *(ours)*, source lines with author, linked title and year, 600 to 1000 words without the sources. |
| `python3 scripts/check_site.py built public` | The three feeds are RSS 2.0 with complete items and one item per page. Every internal link and asset in the built pages exists. |

To run them locally (needs Python 3 and PyYAML):

```bash
python3 scripts/check_site.py source
```

```bash
hugo build --panicOnWarning && python3 scripts/check_site.py built public
```

What a script cannot decide stays a manual review: whether each claim matches its source, whether every source was really opened, whether own views stay out of the summary sections, and whether the wording is short and plain.

## Deploy

Deployment runs through GitHub Actions (`.github/workflows/hugo.yml`):

- Every pull request runs the checks and builds the site, so a problem shows up as a failed check before merging. Pull requests are never deployed.
- Every push to `main` runs the checks, builds the site and deploys it to GitHub Pages. If a check or the build fails, nothing is deployed.
- You can also start a run by hand from the Actions tab.

One time setup: in the repository on GitHub, go to Settings > Pages and set Source to "GitHub Actions".

To update Hugo in CI, change `HUGO_VERSION` in the workflow file.
