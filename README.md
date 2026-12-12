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
└── .github/workflows/hugo.yml      # Build and deploy to GitHub Pages
```

## Add a post

Create `content/posts/<slug>.md`:

```markdown
---
title: My post title
date: 2026-12-12
description: One sentence shown in lists and in the page description.
---

Write the post in Markdown here.
```

Pushing it to `main` publishes it. To keep a file unpublished for now, add `draft: true` to its front matter: drafts are not built and do not appear in feeds.

You can also let Hugo create the file for you: `hugo new content posts/<slug>.md`.

## Add a note

Create `content/notes/<slug>.md` with the same front matter as a post.

Every page under `content/notes/` automatically gets `written_with_claude: true` through the `cascade` in `content/notes/_index.md`. That shows the line "Research notes, written with Claude, edited by Noé" on the page and at the top of its RSS item. You do not need to add anything to the note itself. The text of that line is set in `hugo.toml` as `claude_attribution_notes`.

Notes are the working space: a note is published while it is still being reviewed and refined. When it is finished, promote it to a post.

## Promote a note to a post

1. Move the file: `git mv content/notes/<slug>.md content/posts/<slug>.md`.
2. In its front matter:
   - add `written_with_claude: true`, so the post keeps a visible Claude line ("Written with Claude, edited by Noé", set in `hugo.toml` as `claude_attribution_other`),
   - add `aliases: ["/notes/<slug>/"]`, so the old note URL redirects to the post,
   - set `date` to the day of promotion.
3. Push to `main`.

The post appears as a new item in `/posts/index.xml` and `/index.xml`, and the note disappears from `/notes/`.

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

## Deploy

Deployment runs through GitHub Actions (`.github/workflows/hugo.yml`):

- Every pull request builds the site, so a broken build shows up as a failed check before merging. Pull requests are never deployed.
- Every push to `main` builds the site and deploys it to GitHub Pages.
- You can also start a run by hand from the Actions tab.

One time setup: in the repository on GitHub, go to Settings > Pages and set Source to "GitHub Actions".

To update Hugo in CI, change `HUGO_VERSION` in the workflow file.
