# Copyright (c) Microsoft Corporation.
# Licensed under the MIT License.
"""Check MAI notebooks, and the README beside them, against the shared template.

    python check_notebooks.py samples/mai-image-generate-and-edit workshops/mai-multimodal-product-launch
    python check_notebooks.py path/to/one.ipynb --quiet

Exits with 1 if any check fails at error level. See ../SKILL.md for the rules.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

LICENSE = "Copyright (c) Microsoft Corporation."
KERNELSPEC = {"display_name": ".venv", "language": "python", "name": "python3"}
MAX_OUTPUT_KB, MAX_NOTEBOOK_MB = 600, 4
KEY_PATTERN = re.compile(r"_API_KEY\b|[\"']api-key[\"']|Ocp-Apim-Subscription-Key|AzureKeyCredential|subscription\s*=", re.I)
PIP_PATTERN = re.compile(r"^\s*[%!]\s*pip\b", re.M)
ENDPOINT_PATTERN = re.compile(r"https://(?!<)[a-z0-9][a-z0-9-]*\.(?:services\.ai|cognitiveservices|openai)\.azure\.com", re.I)
LOWER_WORDS = {"a", "an", "and", "as", "at", "by", "for", "from", "in", "into", "of", "on", "or", "the", "to", "with", "your", "you", "what", "how"}
SAVED_NOTE = "Saved outputs are compressed previews"


class Report:
    def __init__(self) -> None:
        self.errors = self.warnings = 0

    def add(self, level: str, where: str, code: str, message: str) -> None:
        if level == "error":
            self.errors += 1
        else:
            self.warnings += 1
        print(f"{level:7} {code}  {where}: {message}")


def text(cell: dict) -> str:
    source = cell.get("source", "")
    return "".join(source) if isinstance(source, list) else source


def output_text(output: dict) -> str:
    parts = [output.get("text", "")] + list(output.get("data", {}).values())
    return "".join("".join(p) if isinstance(p, list) else str(p) for p in parts)


def is_workshop(path: Path) -> bool:
    return "workshops" in path.parts


def check_notebook(path: Path, report: Report) -> None:
    where = str(path)
    nb = json.loads(path.read_text())
    cells = nb.get("cells", [])
    workshop = is_workshop(path)

    if not cells or LICENSE not in text(cells[0]):
        report.add("error", where, "NB001", "the first cell isn't the license")
    head = text(cells[1]) if len(cells) > 1 else ""
    banner = re.search(r'<img src="\./([^"]+\.svg)"', head)
    if not banner:
        report.add("error", where, "NB002", "the second cell has no SVG banner")
    elif not (path.parent / banner.group(1)).exists():
        report.add("error", where, "NB002", f"banner {banner.group(1)} doesn't exist")
    if not re.search(r"^# \S", head, re.M):
        report.add("error", where, "NB003", "the second cell has no H1 title")

    stem = re.sub(r"^\d{2}-", "", path.stem)
    if re.search(r"\d", stem):
        report.add("error", where, "NB004", f"file name '{path.name}' looks versioned; name the job instead")

    ids = [c.get("id") for c in cells]
    if None in ids or len(set(ids)) != len(ids):
        report.add("error", where, "NB008", "every cell needs a unique id (run the normalizer)")
    extra = set(nb.get("metadata", {})) - {"kernelspec", "language_info"}
    if extra:
        report.add("error", where, "NB008", f"extra notebook metadata: {sorted(extra)}")
    if nb.get("metadata", {}).get("kernelspec") != KERNELSPEC:
        report.add("error", where, "NB008", "kernelspec should be the repo .venv (run the normalizer)")
    if set(nb.get("metadata", {}).get("language_info", {})) - {"name"}:
        report.add("error", where, "NB008", "language_info should only name the language (run the normalizer)")

    headings: list[str] = []
    has_outputs = False
    biggest = 0
    for number, cell in enumerate(cells):
        body = text(cell)
        at = f"{where} [cell {number}]"
        if set(cell.get("metadata", {})) - {"tags"}:
            report.add("error", at, "NB008", f"cell metadata {sorted(cell['metadata'])} (run the normalizer)")
        if cell["cell_type"] == "markdown":
            headings += [h for _, h in re.findall(r"^(#{2,3}) (.+)$", body, re.M)]
            continue
        if PIP_PATTERN.search(body):
            report.add("error", at, "NB005", "installs packages in the notebook; use requirements.txt")
        if KEY_PATTERN.search(body):
            report.add("error", at, "NB006", "uses an API key; sign in with DefaultAzureCredential instead")
        if re.match(r"\s*##+ ", body):
            report.add("error", at, "NB007", "starts with a Markdown heading; move it to a Markdown cell")
        for output in cell.get("outputs", []):
            has_outputs = True
            content = output_text(output)
            biggest = max(biggest, len(content))
            if len(content) > MAX_OUTPUT_KB * 1024:
                report.add("error", at, "NB009", f"one output is {len(content) // 1024} KB (run the normalizer)")
            leaked = ENDPOINT_PATTERN.search(content)
            if leaked:
                report.add("error", at, "NB010", f"saved output shows a real endpoint ({leaked.group(0)[:40]}…)")

    size_mb = path.stat().st_size / 1024 / 1024
    if size_mb > MAX_NOTEBOOK_MB:
        report.add("warning", where, "NB009", f"notebook is {size_mb:.1f} MB")

    for heading in headings:
        words = re.sub(r"^[\d.]+\s*", "", heading).split()
        capped = [w for w in words[1:] if w.lower() in LOWER_WORDS and w[:1].isupper()]
        if capped:
            report.add("warning", where, "NB012", f"'{heading}' isn't sentence case")

    if workshop:
        return
    numbered = [h for h in headings if re.match(r"\d+\. ", h)]
    numbers = [int(h.split(".")[0]) for h in numbered]
    if numbers != list(range(1, len(numbers) + 1)):
        report.add("warning", where, "NB011", f"sections aren't numbered 1..N: {numbers}")
    names = [re.sub(r"^\d+\.\s*", "", h).lower() for h in numbered]
    if not names or names[0] != "before you begin":
        report.add("warning", where, "NB011", "the first section should be '1. Before you begin'")
    if names[-2:] != ["what you learned", "references"]:
        report.add("warning", where, "NB011", "end with 'What you learned' and 'References'")
    if has_outputs and SAVED_NOTE not in head:
        report.add("warning", where, "NB013", "add the saved-outputs note to the banner cell")


def check_readme(folder: Path, report: Report) -> None:
    readme = folder / "README.md"
    if not readme.exists():
        return
    body = readme.read_text()
    if body.startswith("---"):
        report.add("error", str(readme), "RD001", "YAML frontmatter renders as a table on GitHub; remove it")
    for target in re.findall(r"\]\((?!https?:|#|mailto:)([^)\s#]+)", body):
        if not (folder / target).exists():
            report.add("error", str(readme), "RD002", f"link to missing file: {target}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="+", type=Path, help="notebooks or folders")
    args = parser.parse_args()
    report = Report()
    notebooks: list[Path] = []
    folders: set[Path] = set()
    for path in args.paths:
        found = sorted(path.rglob("*.ipynb")) if path.is_dir() else [path]
        for nb in found:
            if ".ipynb_checkpoints" in nb.parts or "node_modules" in nb.parts or "output" in nb.parts:
                continue
            notebooks.append(nb)
            folders.add(nb.parent)
    for nb in notebooks:
        check_notebook(nb, report)
    for folder in sorted(folders):
        check_readme(folder, report)
    print(f"\n{len(notebooks)} notebooks · {report.errors} errors · {report.warnings} warnings")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
