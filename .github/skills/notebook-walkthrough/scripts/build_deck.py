# Copyright (c) Microsoft Corporation.
# Licensed under the MIT License.
"""Build a presenter deck (reveal.js) from a notebook plus a speaker-notes YAML file.

The notebook is never changed. The YAML picks which cells go on each slide, in order, and
holds what the presenter says. The deck shows the outputs already saved in the notebook,
so run the notebook in replay mode first.

    python build_deck.py assets/walkthroughs/05-launch-video-campaign.yaml   # build, then check
    python build_deck.py assets/walkthroughs/*.yaml --check                  # check only

Every deck opens with a title slide (the notebook's banner and question) and closes with a
thank-you slide (a QR code to the repository and the notebook's "Next" link).
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import re
import sys
from html import escape
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
WORDS_PER_MINUTE = 150
SECTION = re.compile(r"^##\s+(\d+\.\d+)\b", re.MULTILINE)
REL_LINK = re.compile(r'(src="|href="|\]\()(\./|\.\./)([^")]+)')
DIVIDER = re.compile(r'<img[^>]*divider\.svg[^>]*>')
BANNER = re.compile(r'<img[^>]*src="([^"]*banners/[^"]+)"[^>]*>')
QUESTION = re.compile(r"^>\s*\*\*(.+?)\*\*\s*$", re.MULTILINE)
NEXT = re.compile(r"\*\*Next:\*\*\s*\[([^\]]+)\]")


def load(spec_path: Path) -> tuple[dict, Path, dict]:
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    nb_path = (spec_path.parent / spec["notebook"]).resolve()
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    return spec, nb_path, nb


def find_cell(nb: dict, ref: str) -> int | None:
    """A reference is a cell ID, or a heading such as '## 5.6' (matches the start of a heading line)."""
    ref = str(ref).strip()
    for i, cell in enumerate(nb["cells"]):
        if cell.get("id") == ref:
            return i
    if ref.startswith("#"):
        for i, cell in enumerate(nb["cells"]):
            if cell["cell_type"] == "markdown" and any(
                line.startswith(ref) for line in "".join(cell["source"]).splitlines()
            ):
                return i
    return None


def entries(slide: dict) -> list[dict]:
    return [item if isinstance(item, dict) else {"cell": item} for item in slide.get("cells", [])]


def count_words(text: str) -> int:
    return len(re.findall(r"[\w'’$%-]+", text or ""))


def fingerprint(spec_path: Path, nb_path: Path) -> str:
    digest = hashlib.sha256()
    for path in (spec_path, nb_path, HERE / "deck.css", HERE / "deck.js", Path(__file__)):
        digest.update(path.read_bytes())
    return digest.hexdigest()[:16]


def deck_path(spec_path: Path, spec: dict) -> Path:
    return spec_path.parent / spec.get("deck", spec_path.with_suffix(".html").name)


def check(spec_path: Path) -> int:
    """Print problems and the spoken length. Returns the number of errors."""
    errors = 0
    spec, nb_path, nb = load(spec_path)
    label = spec_path.name

    def report(kind: str, message: str) -> None:
        nonlocal errors
        print(f"  {'❌' if kind == 'error' else '⚠️ '} {label}: {message}")
        errors += kind == "error"

    used: set[int] = set()
    total_words = count_words(spec.get("title_notes")) + count_words(spec.get("closing_notes"))
    if not (spec.get("title_notes") or "").strip():
        report("warning", "no title_notes: add what you say on the opening slide")
    for n, slide in enumerate(spec.get("slides", []), 1):
        if not entries(slide):
            report("error", f"slide {n} lists no cells")
        for entry in entries(slide):
            index = find_cell(nb, entry["cell"])
            if index is None:
                report("error", f"slide {n}: no cell matches {entry['cell']!r}")
                continue
            used.add(index)
            cell = nb["cells"][index]
            wants_output = entry.get("reveal") == "output" or entry.get("show") == "output"
            if wants_output and cell["cell_type"] != "code":
                report("error", f"slide {n}: {entry['cell']!r} is markdown, so it has no output to show")
            elif wants_output and not cell.get("outputs"):
                report("warning", f"slide {n}: {entry['cell']!r} has no saved output. Run the notebook in replay mode first")
        notes = slide.get("notes") or ""
        if not notes.strip():
            report("warning", f"slide {n} has no speaker notes")
        total_words += count_words(notes)

    skipped = {str(s).strip() for s in spec.get("skip", [])}
    for i, cell in enumerate(nb["cells"]):
        match = SECTION.search("".join(cell["source"])) if cell["cell_type"] == "markdown" else None
        if match and i not in used and f"## {match.group(1)}" not in skipped:
            report("warning", f"section {match.group(1)} isn't on any slide. Add it, or list '## {match.group(1)}' under skip")

    minutes = total_words / WORDS_PER_MINUTE
    target = float(spec.get("minutes", 5))
    print(f"  ⏱️  {label}: {len(spec.get('slides', [])) + 2} slides (with title and thanks), {total_words} words of notes, "
          f"about {minutes:.1f} min spoken (target {target:g})")
    if minutes > target * 1.1:
        report("warning", f"the notes run over the {target:g}-minute target. Trim them")

    deck = deck_path(spec_path, spec)
    if not deck.exists():
        report("warning", f"no deck yet: run without --check to build {deck.name}")
    elif f'content="{fingerprint(spec_path, nb_path)}"' not in deck.read_text(encoding="utf-8", errors="ignore"):
        report("warning", f"{deck.name} is out of date: rebuild it")
    return errors


def rebase(text: str, nb_dir: Path, deck_dir: Path) -> str:
    """Rewrite ./ and ../ links so they still resolve from the deck's folder."""

    def fix(match: re.Match) -> str:
        target = (nb_dir / (match.group(2) + match.group(3))).resolve()
        return match.group(1) + Path(os.path.relpath(target, deck_dir)).as_posix()

    return REL_LINK.sub(fix, text)


def section_title(nb: dict, index: int) -> str | None:
    """The '## ' heading of the section a cell belongs to: the nearest one at or above it."""
    for cell in reversed(nb["cells"][: index + 1]):
        if cell["cell_type"] == "markdown":
            for line in "".join(cell["source"]).splitlines():
                if line.startswith("## "):
                    return line[3:].strip()
    return None


def header_cell(title: str) -> dict:
    """The fixed slide header: the gradient rule, then the section title, at the same spot on every slide."""
    return {"cell_type": "markdown", "metadata": {"slideshow": {"slide_type": "slide"}},
            "source": f'<div class="wt-header"><div class="wt-rule"></div><div class="wt-title">{escape(title)}</div></div>'}


def notes_cell(text: str | None) -> list[dict]:
    text = (text or "").strip()
    return [{"cell_type": "markdown", "metadata": {"slideshow": {"slide_type": "notes"}}, "source": text}] if text else []


def notebook_text(nb: dict) -> str:
    return "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "markdown")


def repo_url(start: Path) -> str | None:
    """The repository's web address, from the git remote 'origin'."""
    for folder in (start, *start.parents):
        config = folder / ".git" / "config"
        if config.is_file():
            match = re.search(r'\[remote "origin"\][^\[]*?url\s*=\s*(\S+)', config.read_text(encoding="utf-8"))
            if not match:
                return None
            url = re.sub(r"^git@([^:]+):", r"https://\1/", match.group(1))
            return re.sub(r"\.git$", "", url)
    return None


def series_name(nb_path: Path) -> str | None:
    """The H1 of the README beside the notebook, such as the workshop's name."""
    readme = nb_path.parent / "README.md"
    if readme.is_file():
        match = re.search(r"^#\s+(.+)$", readme.read_text(encoding="utf-8"), re.MULTILINE)
        return match.group(1).strip() if match else None
    return None


def cover_cell(spec: dict, nb: dict, nb_path: Path, deck: Path) -> dict:
    """The opening slide: the notebook's banner, its question, and the series it belongs to."""
    text = notebook_text(nb)
    banner = BANNER.search(text)
    question = spec.get("question") or (QUESTION.search(text).group(1) if QUESTION.search(text) else "")
    series = spec.get("series", series_name(nb_path))
    minutes = spec.get("minutes", 5)
    parts = ['<div class="wt-cover">']
    if series:
        parts.append(f'<div class="wt-eyebrow">{escape(series)}</div>')
    if banner:
        src = rebase(f'src="{banner.group(1)}"', nb_path.parent, deck.parent)
        parts.append(f'<img class="wt-cover-banner" {src} alt=""/>')
    else:
        parts.append(f'<div class="wt-cover-title">{escape(spec.get("title", nb_path.stem))}</div>')
    # The banner's subtitle already asks a short version of the question, so show it only without a banner.
    if question and (not banner or spec.get("question")):
        parts.append(f'<div class="wt-cover-question">{escape(question)}</div>')
    parts.append(f'<div class="wt-cover-meta">A {minutes:g}-minute walkthrough</div></div>')
    return {"cell_type": "markdown", "metadata": {"slideshow": {"slide_type": "slide"}}, "source": "".join(parts)}


def thanks_cell(spec: dict, nb: dict, nb_path: Path) -> dict:
    """The closing slide: thanks, a QR code to the repository, and what to open next."""
    import segno

    url = spec.get("repo", repo_url(nb_path.parent))
    following = spec.get("next") or (NEXT.search(notebook_text(nb)).group(1) if NEXT.search(notebook_text(nb)) else "")
    parts = ['<div class="wt-thanks"><div class="wt-thanks-title">Thank you</div><div class="wt-thanks-body">']
    if url:
        qr = segno.make(url, error="m").svg_data_uri(scale=10, border=2, dark="#2E4D4D", light="#FEF9ED")
        parts.append(f'<img class="wt-qr" src="{qr}" alt="QR code for {escape(url)}"/>')
    parts.append('<div class="wt-thanks-text"><div class="wt-thanks-lead">Try it yourself</div>')
    if url:
        parts.append(f'<div class="wt-thanks-url">{escape(re.sub(r"^https?://", "", url))}</div>')
    parts.append('<div class="wt-thanks-hint">Every notebook runs in replay mode, with no Azure needed.</div>')
    if following:
        parts.append(f'<div class="wt-thanks-next">Next: {escape(following)}</div>')
    parts.append("</div></div></div>")
    return {"cell_type": "markdown", "metadata": {"slideshow": {"slide_type": "slide"}}, "source": "".join(parts)}


def deck_cells(spec: dict, nb: dict, nb_path: Path, deck: Path) -> list[dict]:
    cells: list[dict] = [cover_cell(spec, nb, nb_path, deck), *notes_cell(spec.get("title_notes"))]
    for n, slide in enumerate(spec["slides"]):
        first_index = find_cell(nb, entries(slide)[0]["cell"])
        title = slide.get("title", section_title(nb, first_index))
        if title:
            cells.append(header_cell(title))
        for position, entry in enumerate(entries(slide)):
            cell = copy.deepcopy(nb["cells"][find_cell(nb, entry["cell"])])
            cell.pop("attachments", None)
            metadata = cell["metadata"] = {}
            cell["source"] = "".join(cell["source"])
            if cell["cell_type"] == "markdown":
                # The header already shows the divider and the section title, so drop them from the cell.
                kept = [line for line in cell["source"].splitlines()
                        if not DIVIDER.search(line) and not (title and line.strip() == f"## {title}")]
                cell["source"] = rebase("\n".join(kept).strip(), nb_path.parent, deck.parent)
            else:
                lines = cell["source"].splitlines()
                limit = entry.get("max_lines")
                if limit and len(lines) > limit:
                    cell["source"] = "\n".join(lines[:limit] + [f"# … {len(lines) - limit} more lines in the notebook"])
                show = entry.get("show", "both")
                metadata["tags"] = {"code": ["wt-hide-output"], "output": ["wt-hide-input"]}.get(show, [])
            if position == 0 and not title:
                slide_type = "slide"
            elif position == 0:
                slide_type = "-"
            else:
                slide_type = "fragment" if entry.get("fragment") else "-"
            metadata["slideshow"] = {"slide_type": slide_type}
            cells.append(cell)
            if cell["cell_type"] == "code" and entry.get("reveal") == "output" and cell.get("outputs"):
                # Show the code first, then the output on the next keypress.
                output_only = copy.deepcopy(cell)
                cell["outputs"] = []
                output_only["metadata"] = {"tags": ["wt-hide-input"], "slideshow": {"slide_type": "fragment"}}
                cells.append(output_only)
        cells.extend(notes_cell(slide.get("notes")))
    cells.append(thanks_cell(spec, nb, nb_path))
    cells.extend(notes_cell(spec.get("closing_notes")))
    for i, cell in enumerate(cells):
        cell["id"] = f"wt-{i}"
    return cells


def build(spec_path: Path) -> Path:
    import nbformat
    from nbconvert import SlidesExporter
    from traitlets.config import Config

    spec, nb_path, nb = load(spec_path)
    deck = deck_path(spec_path, spec)
    # reads() joins line lists back into strings, as nbconvert expects.
    deck_nb = nbformat.reads(json.dumps({**nb, "cells": deck_cells(spec, nb, nb_path, deck)}), as_version=4)

    config = Config()
    config.TagRemovePreprocessor.enabled = True
    config.TagRemovePreprocessor.remove_input_tags = {"wt-hide-input"}
    config.TagRemovePreprocessor.remove_all_outputs_tags = {"wt-hide-output"}
    exporter = config.SlidesExporter
    exporter.exclude_input_prompt = True
    exporter.exclude_output_prompt = True
    exporter.reveal_scroll = False
    exporter.reveal_width = "1280"
    exporter.reveal_height = "720"
    exporter.reveal_transition = "fade"
    exporter.reveal_number = "c/t"
    html, _ = SlidesExporter(config=config).from_notebook_node(deck_nb)

    title = spec.get("title", nb_path.stem)
    head = (f'<meta name="walkthrough-source" content="{fingerprint(spec_path, nb_path)}">\n'
            f"<title>{title} · walkthrough</title>\n"
            f"<style>\n{(HERE / 'deck.css').read_text(encoding='utf-8')}\n</style>\n</head>")
    html = re.sub(r"<title>.*?</title>", "", html, count=1, flags=re.S).replace("</head>", head, 1)
    # Expose Reveal so a script (or the browser console) can drive the deck.
    html = html.replace("function(Reveal, RevealNotes){", "function(Reveal, RevealNotes){ window.Reveal = Reveal;", 1)
    # Start every slide at the top (reveal.js centers by default), so the header sits at one fixed point.
    html = html.replace("controls: true,", "controls: true,\n            center: false,", 1)
    html = html.replace("</body>", f"<script>\n{(HERE / 'deck.js').read_text(encoding='utf-8')}\n</script>\n</body>", 1)
    deck.write_text(html, encoding="utf-8")
    return deck


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("specs", nargs="+", type=Path, help="speaker-notes YAML files")
    parser.add_argument("--check", action="store_true", help="check only; don't build")
    args = parser.parse_args()
    errors = 0
    for spec_path in args.specs:
        if not args.check:
            deck = build(spec_path)
            print(f"  ✅ {deck} ({deck.stat().st_size / 1e6:.1f} MB)")
        errors += check(spec_path)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
