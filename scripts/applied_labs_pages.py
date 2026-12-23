"""Static learner views for the separately pinned applied-lab projects.

The guide format is deliberately limited to headings, paragraphs, simple lists,
fenced examples, and local links to an already validated inventory. Source is
displayed as text; these routes do not add a compiler or runnable JavaScript.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from html import escape
from pathlib import Path
from typing import Callable, Iterable

from verify_applied_labs import VERSION, Example, inspect_project, read_utf8, require, verify_catalog

INDEX = "workshops/applied-projects/index.html"
RELEASE = f"https://github.com/scarp-lang/scarp/releases/tag/v{VERSION}"
INLINE = re.compile(r"(`[^`\n]+`|\*\*[^*\n]+\*\*|\[[^\]\n]+\]\([^()\n]+\))")
LIST_ITEM = re.compile(r"(?:([-*]) |(\d+)\. )(.+)")
PageShell = Callable[[str, str, str, str, str], str]
Relative = Callable[[str, str], str]


@dataclass(frozen=True)
class Guide:
    language: str
    title: str
    summary: str
    body: tuple[str, ...]


@dataclass(frozen=True)
class Lab:
    example: Example
    english: Guide
    hindi: Guide

    def page(self, language: str) -> str:
        base = f"workshops/applied-projects/{self.example.key}/"
        return base + ("hi/index.html" if language == "hi" else "index.html")

    def download(self, member: str) -> str:
        return f"workshops/applied-projects/{self.example.key}/files/{member}"

    def members(self) -> tuple[str, ...]:
        files = sorted(p.name for p in (self.example.path / "src").iterdir())
        return ("scarp.project", "expected.stdout", *(f"src/{p}" for p in files), *self.example.tests)


def read_guide(path: Path, language: str) -> Guide:
    lines = tuple(read_utf8(path).decode().splitlines())
    require(bool(lines) and lines[0].startswith("# "), f"No guide title: {path}")
    title = lines[0][2:].strip()
    require(1 <= len(title) <= 135, f"Unexpected guide title length: {path}")
    before_problem = False
    summary = ""
    for line in lines[1:]:
        if before_problem and line.strip():
            summary = line.strip()
            break
        if line.startswith("## "):
            before_problem = True
    require(bool(summary) and not summary.startswith("#"), f"No guide summary: {path}")
    return Guide(language, title, summary, lines[1:])


def read_labs(root: Path) -> list[Lab]:
    directory = root / "tutorials" / "applied-labs-alpha6"
    projects = sorted(p for p in directory.iterdir() if p.is_dir())
    verify_catalog(directory, projects)
    return [
        Lab(inspect_project(project), read_guide(project / "README.md", "en"),
            read_guide(project / "README.hi.md", "hi"))
        for project in projects
    ]


def inline(value: str, resolve: Callable[[str], str | None]) -> str:
    rendered: list[str] = []
    cursor = 0
    for match in INLINE.finditer(value):
        rendered.append(escape(value[cursor:match.start()]))
        token = match[0]
        if token.startswith("`"):
            rendered.append(f"<code>{escape(token[1:-1])}</code>")
        elif token.startswith("**"):
            rendered.append(f"<strong>{escape(token[2:-2])}</strong>")
        else:
            title, target = token[1:-1].split("](", 1)
            href = resolve(target)
            require(href is not None, f"Unverified guide link: {target!r}")
            rendered.append(f'<a href="{escape(href, quote=True)}">{escape(title)}</a>')
        cursor = match.end()
    rendered.append(escape(value[cursor:]))
    return "".join(rendered)


def blocks(lines: Iterable[str], resolve: Callable[[str], str | None]) -> str:
    result: list[str] = []
    paragraph: list[str] = []
    code: list[str] | None = None
    active_list: str | None = None

    def flush() -> None:
        nonlocal active_list
        if paragraph:
            result.append(f"<p>{inline(' '.join(paragraph), resolve)}</p>")
            paragraph.clear()
        if active_list:
            result.append(f"</{active_list}>")
            active_list = None

    for line in lines:
        if code is not None:
            if line == "```":
                result.append(f"<pre><code>{escape(chr(10).join(code))}</code></pre>")
                code = None
            else:
                code.append(line)
            continue
        if line.startswith("```"):
            flush()
            require(line in ("```", "```text", "```scarp"), f"Unknown code fence {line!r}")
            code = []
            continue
        if not line.strip():
            flush()
            continue
        if line.startswith("## "):
            flush()
            result.append(f"<h2>{inline(line[3:], resolve)}</h2>")
            continue
        if line.startswith("### "):
            flush()
            result.append(f"<h3>{inline(line[4:], resolve)}</h3>")
            continue
        list_item = LIST_ITEM.fullmatch(line)
        if list_item:
            kind = "ul" if list_item[1] else "ol"
            if active_list != kind:
                flush()
                if kind == "ol" and list_item[2] != "1":
                    result.append(f'<ol start="{int(list_item[2])}">')
                else:
                    result.append(f"<{kind}>")
                active_list = kind
            result.append(f"<li>{inline(list_item[3], resolve)}</li>")
            continue
        if active_list:
            flush()
        paragraph.append(line.strip())

    require(code is None, "Unclosed guide code fence")
    flush()
    return "\n".join(result)


def render_index(labs: list[Lab], shell: PageShell, relative: Relative) -> str:
    cards = []
    for lab in labs:
        page_en = escape(relative(INDEX, lab.page("en")))
        page_hi = escape(relative(INDEX, lab.page("hi")))
        cards.append(
            f'<article class="lab-card" data-project-id="{escape(lab.example.key)}" '
            f'data-project-english="{escape(lab.english.title)}" data-project-hindi="{escape(lab.hindi.title)}" '
            f'data-project-hindi-summary="{escape(lab.hindi.summary)}">'
            f'<h2><a href="{page_en}">{escape(lab.english.title)}</a></h2>'
            f'<p data-project-summary>{escape(lab.english.summary)}</p><div class="applied-guide-actions">'
            f'<a href="{page_en}">English</a><a href="{page_hi}" lang="hi" hreflang="hi">हिन्दी</a>'
            f'<span>{len(lab.example.tests)} project tests</span></div></article>'
        )
    main = f"""<main id="main-content" class="container-wide lab-index" data-applied-project-index>
<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="{escape(relative(INDEX, 'index.html'))}">Home</a>
<span>/</span><span aria-current="page">Applied projects</span></nav>
<header class="page-heading">
<p class="eyebrow">STANDALONE PROJECTS · <a href="{RELEASE}">Scarp v{VERSION}</a></p>
<h1>Applied Scarp projects</h1>
<p class="lead">Read a rule, predict the output, and run an independent project on your computer.
Compare your result with its exact fixture and explain what each test proves.</p>
<p lang="hi">नियम पढ़ें, आउटपुट का अनुमान लगाएँ और अपने कंप्यूटर पर प्रोजेक्ट चलाएँ।</p>
<p>These projects are separate from the historical numbered course. Nothing runs in the browser.</p>
</header>
<div class="applied-filter" data-project-filter hidden>
<label for="applied-query">Filter projects <span lang="hi"> / प्रोजेक्ट खोजें</span></label>
<div class="applied-filter-fields">
<input id="applied-query" type="search" autocomplete="off" spellcheck="false"
    aria-controls="applied-project-results" placeholder="Try: receipt or रसीद">
<button type="button" data-clear-project-filter>Clear filter</button></div>
<p role="status" aria-live="polite"></p></div>
<p data-project-filter-empty hidden>Try a different title or topic.
<span lang="hi">कोई और शीर्षक या विषय खोजें।</span></p>
<section class="lab-grid" id="applied-project-results" aria-label="Applied projects">{"".join(cards)}</section>
<script src="{escape(relative(INDEX, 'applied-project-filter.js'))}" defer></script></main>"""
    return shell(INDEX, "Applied Scarp projects", "Independent bilingual Scarp applications", main, "lab-layout")


def render_lab(lab: Lab, guide: Guide, shell: PageShell, relative: Relative) -> str:
    page = lab.page(guide.language)
    members = lab.members()
    is_hindi = guide.language == "hi"
    labels = {
        "index": "प्रोजेक्ट सूची" if is_hindi else "Applied projects",
        "files": "चलाने योग्य फ़ाइलें" if is_hindi else "Runnable project files",
        "hint": "नाम के साथ फ़ोल्डर बनाए रखें और उसी में Scarp चलाएँ।"
                if is_hindi else "Keep the named paths together and run Scarp from the project directory.",
        "download": "डाउनलोड" if is_hindi else "Download",
    }
    targets = {
        "../README.md": INDEX,
        "README.md": lab.page("en"),
        "README.hi.md": lab.page("hi"),
        **{member: lab.download(member) for member in members},
    }

    def resolve(target: str) -> str | None:
        destination = targets.get(target)
        return relative(page, destination) if destination is not None else None

    guide_html = blocks(guide.body, resolve)
    sources = []
    for name in members:
        value = read_utf8(lab.example.path / name, allow_empty=name == "expected.stdout").decode()
        href = escape(relative(page, lab.download(name)))
        sources.append(
            f'<details class="applied-file"><summary><code>{escape(name)}</code></summary>'
            f'<p><a href="{href}" download>{labels["download"]} {escape(name)}</a></p>'
            f'<pre><code>{escape(value)}</code></pre></details>'
        )
    alt = lab.page("en" if is_hindi else "hi")
    alt_language = "en" if is_hindi else "hi"
    alt_label = "English" if is_hindi else "हिन्दी"
    main = f"""<main id="main-content" class="container-wide lab-index">
<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="{escape(relative(page, INDEX))}">{labels['index']}</a>
<span>/</span><span aria-current="page">{escape(guide.title)}</span></nav>
<article lang="{guide.language}" class="applied-project">
<header class="page-heading"><p class="eyebrow"><a href="{RELEASE}">Scarp v{VERSION}</a></p>
<h1>{escape(guide.title)}</h1>
<a href="{escape(relative(page, alt))}" lang="{alt_language}" hreflang="{alt_language}">{alt_label}</a>
</header>
<div class="applied-guide">{guide_html}</div>
<section class="run-panel applied-source"><h2>{labels['files']}</h2>
<p>{labels['hint']}</p>{"".join(sources)}</section>
</article></main>"""
    return shell(page, guide.title, guide.summary, main, "lab-layout applied-layout")


def write(root: Path, destination: Path, shell: PageShell, relative: Relative) -> list[str]:
    labs = read_labs(root)
    pages = [(INDEX, render_index(labs, shell, relative))]
    for lab in labs:
        for guide in (lab.english, lab.hindi):
            pages.append((lab.page(guide.language), render_lab(lab, guide, shell, relative)))
        for member in lab.members():
            target = destination / lab.download(member)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(read_utf8(lab.example.path / member, allow_empty=member == "expected.stdout"))
    for route, markup in pages:
        file = destination / route
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(markup, encoding="utf-8", newline="\n")
    return [route for route, _ in pages]
