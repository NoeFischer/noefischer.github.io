#!/usr/bin/env python3
"""Deterministic checks for the rules in CLAUDE.md.

Usage:
    python3 scripts/check_site.py source        # checks on the Markdown sources and templates
    python3 scripts/check_site.py built public  # checks on a finished `hugo build` in ./public

Each check prints one line per problem as `path: message`. The script exits
with status 1 if any problem was found, so CI stops before deploying.
"""

import re
import sys
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
EM_DASH = "\u2014"
SNAKE_CASE = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$")
DATE_WITH_TIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?([+-]\d{2}:\d{2}|Z)$")

# Research note format, from CLAUDE.md.
NOTE_SECTIONS = ["Key insights", "Where sources disagree", "Recommendations", "Sources"]
NOTE_WORDS = (600, 1000)
NOTE_TLDR_SENTENCES = (2, 3)
NOTE_INSIGHTS = (5, 8)
NOTE_RECOMMENDATIONS = (4, 7)

problems = []


def problem(path, message):
    problems.append(f"{Path(path).relative_to(ROOT) if Path(path).is_absolute() else path}: {message}")


def split_front_matter(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not match:
        problem(path, "no YAML front matter between --- lines")
        return {}, text
    # BaseLoader keeps every value as a string, so dates are checked as written.
    return yaml.load(match.group(1), Loader=yaml.BaseLoader) or {}, match.group(2)


def all_keys(mapping):
    for key, value in mapping.items():
        yield key
        if isinstance(value, dict):
            yield from all_keys(value)


def words(text):
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)  # keep link text, drop URLs
    return re.findall(r"[\w'’.-]+", text)


def sentences(text):
    text = re.sub(r"\b(e\.g|i\.e|etc|vs)\.", "x", text)
    return [s for s in re.split(r"(?<=[.!?])[\"”)]?\s+", text.strip()) if s]


def check_page(path):
    front, body = split_front_matter(path)
    is_index = path.name == "_index.md"

    for key in all_keys(front):
        if not SNAKE_CASE.match(key):
            problem(path, f"front matter key '{key}' is not snake_case")

    if str(front.get("draft", "")).lower() == "true":
        problem(path, "draft: true is not allowed, publish directly")

    if not front.get("title"):
        problem(path, "front matter has no title")
    if not is_index and path != CONTENT / "about.md":
        if not front.get("description"):
            problem(path, "front matter has no description")
        date = front.get("date", "")
        if not DATE_WITH_TIME.match(date):
            problem(path, f"date '{date}' must include a time and offset, e.g. 2026-12-12T16:28:00+01:00")
        else:
            parsed = datetime.fromisoformat(date.replace("Z", "+00:00"))
            if parsed > datetime.now(timezone.utc):
                problem(path, f"date {date} is in the future, Hugo will not publish it")

    section = path.parent.name
    if section == "notes" and not is_index and "written_with_claude" in front:
        problem(path, "notes get written_with_claude from the cascade in notes/_index.md, do not set it")
    if section == "posts" and str(front.get("written_with_claude", "")).lower() == "true":
        problem(path, "posts do not get the Claude line")
    if section == "notes" and not is_index:
        check_research_note(path, body)


def section_bodies(path, body):
    """Split a note into its intro and its level-2 sections, and check their order."""
    parts = re.split(r"^## (.+)$", body, flags=re.M)
    intro, found = parts[0], dict(zip(parts[1::2], parts[2::2]))
    headings = parts[1::2]
    if headings != NOTE_SECTIONS:
        problem(path, f"sections must be exactly {NOTE_SECTIONS}, found {headings}")
    return intro, found


def in_range(path, label, value, bounds):
    low, high = bounds
    if not low <= value <= high:
        problem(path, f"{label} is {value}, must be {low} to {high}")


def check_research_note(path, body):
    intro, sections = section_bodies(path, body)

    tldr = re.match(r"^\s*\*\*TL;DR:\*\*\s*(.+?)\s*$", intro, re.S)
    if not tldr:
        problem(path, "must start with a **TL;DR:** paragraph")
    else:
        in_range(path, "TL;DR sentence count", len(sentences(tldr.group(1))), NOTE_TLDR_SENTENCES)

    blocks = re.split(r"^(?=\*\*\d+\. )", sections.get("Key insights", ""), flags=re.M)
    insights = [re.match(r"^\*\*(\d+)\. (.+?)\*\*(.*)$", block, re.S) for block in blocks]
    insights = [match for match in insights if match]
    in_range(path, "number of key insights", len(insights), NOTE_INSIGHTS)
    numbers = [int(match.group(1)) for match in insights]
    if numbers != list(range(1, len(numbers) + 1)):
        problem(path, f"key insights must be numbered 1, 2, 3, ..., found {numbers}")
    for match in insights:
        number, headline, text = match.groups()
        if len(sentences(headline)) != 1:
            problem(path, f"key insight {number}: the bold insight must be one sentence")
        if not re.search(r"\([^()]+\)", text):
            problem(path, f"key insight {number}: must name its sources in parentheses")

    steps = re.findall(r"^\d+\. \*\*.+$", sections.get("Recommendations", ""), re.M)
    in_range(path, "number of recommendations", len(steps), NOTE_RECOMMENDATIONS)
    for number, step in enumerate(steps, 1):
        if not re.search(r"\([^()]+\)|\*\(ours\)\*", step):
            problem(path, f"recommendation {number}: attribute it to a source or mark it *(ours)*")

    entries = [line for line in sections.get("Sources", "").splitlines() if line.strip()]
    if not entries:
        problem(path, "Sources list is empty")
    for entry in entries:
        if not re.match(r"^- .+, \[.+\]\(https://[^)\s]+\) \(([^()]*\d{4}[a-z]?|undated)\): \S.*$", entry):
            problem(path, f"source line must be '- Author, [Title](https://...) (year): what it adds', got: {entry[:80]}")

    counted = intro + "".join(sections.get(name, "") for name in NOTE_SECTIONS[:-1])
    in_range(path, "word count without Sources", len(words(counted)), NOTE_WORDS)


def check_no_em_dashes():
    for path in sorted(CONTENT.rglob("*.md")) + [ROOT / "README.md"]:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if EM_DASH in line:
                problem(path, f"line {number} has an em dash")


def check_snake_case_names():
    css = (ROOT / "static/assets/styles.css").read_text(encoding="utf-8")
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\{[^}]*\}", "{}", css)  # keep selectors only
    for name in sorted(set(re.findall(r"\.([A-Za-z_][\w-]*)", css))):
        if not SNAKE_CASE.match(name):
            problem("static/assets/styles.css", f"CSS class '{name}' is not snake_case")
    for path in sorted((ROOT / "layouts").rglob("*.*")):
        text = path.read_text(encoding="utf-8")
        for value in re.findall(r'class="([^"{]*)"', text):
            for name in value.split():
                if not SNAKE_CASE.match(name):
                    problem(path, f"CSS class '{name}' is not snake_case")
        for name in sorted(set(re.findall(r"\$([A-Za-z_]\w*)", text))):
            if not SNAKE_CASE.match(name):
                problem(path, f"template variable '${name}' is not snake_case")


def check_source():
    for path in sorted(CONTENT.rglob("*.md")):
        check_page(path)
    check_no_em_dashes()
    check_snake_case_names()


def check_feed(public, relative, expected_items):
    path = public / relative
    if not path.exists():
        problem(relative, "feed is missing")
        return
    try:
        rss = ElementTree.parse(path).getroot()
    except ElementTree.ParseError as error:
        problem(relative, f"feed is not well-formed XML: {error}")
        return
    channel = rss.find("channel")
    if rss.tag != "rss" or rss.get("version") != "2.0" or channel is None:
        problem(relative, "feed is not RSS 2.0 with a channel")
        return
    for field in ("title", "link", "description"):
        if not (channel.findtext(field) or "").strip():
            problem(relative, f"channel has no {field}")
    items = channel.findall("item")
    if len(items) != expected_items:
        problem(relative, f"feed has {len(items)} items, expected {expected_items}")
    for item in items:
        title = item.findtext("title") or "(no title)"
        for field in ("title", "link", "guid", "pubDate", "description"):
            if not (item.findtext(field) or "").strip():
                problem(relative, f"item '{title}' has no {field}")
        try:
            parsedate_to_datetime(item.findtext("pubDate") or "")
        except (TypeError, ValueError):
            problem(relative, f"item '{title}' has an invalid pubDate")
        if urlparse(item.findtext("link") or "").scheme != "https":
            problem(relative, f"item '{title}' link is not an absolute https URL")


def check_internal_links(public):
    """Every link and asset path inside the site must exist in the build."""
    for page in sorted(public.rglob("*.html")):
        html = page.read_text(encoding="utf-8")
        for url in re.findall(r'(?:href|src)="?([^" >]+)', html):
            parsed = urlparse(url)
            if parsed.scheme in ("mailto", "tel") or (parsed.netloc and parsed.netloc != "noefischer.github.io"):
                continue
            if not parsed.path:
                continue  # same-page anchor
            target = public / parsed.path.lstrip("/") if parsed.path.startswith("/") else page.parent / parsed.path
            if not (target.is_file() or (target / "index.html").is_file()):
                problem(page.relative_to(public), f"broken internal link {url}")


def check_built(public):
    public = Path(public).resolve()
    notes = [p for p in (CONTENT / "notes").glob("*.md") if p.name != "_index.md"]
    posts = [p for p in (CONTENT / "posts").glob("*.md") if p.name != "_index.md"]
    check_feed(public, "index.xml", len(notes) + len(posts))
    check_feed(public, "posts/index.xml", len(posts))
    check_feed(public, "notes/index.xml", len(notes))
    check_internal_links(public)


def main():
    if sys.argv[1:2] == ["source"]:
        check_source()
    elif sys.argv[1:2] == ["built"] and len(sys.argv) == 3:
        check_built(sys.argv[2])
    else:
        sys.exit(__doc__)
    for line in problems:
        print(line)
    print(f"{len(problems)} problem(s) found" if problems else "All checks passed")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
