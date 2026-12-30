# Copyright (c) Microsoft Corporation.
# Licensed under the MIT License.
"""Normalize MAI notebooks: clean metadata, add cell ids, and compress saved images and audio.

    python normalize_notebooks.py samples/mai-image-generate-and-edit
    python normalize_notebooks.py path/to/one.ipynb --dry-run

Saved outputs stay visible, as smaller previews: images become JPEG (long side at most 1024 px),
WAV audio becomes mono MP3. A file is only re-encoded when that saves at least 20%, so running
this twice doesn't keep lowering quality.
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import re
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

from PIL import Image

KERNELSPEC = {"display_name": ".venv", "language": "python", "name": "python3"}
LONG_SIDE, QUALITY, MIN_BYTES = 1024, 72, 30_000
DATA_URI = re.compile(r"data:(image/(?:png|jpeg|webp)|audio/(?:x-wav|wav|wave))\s*;base64,([A-Za-z0-9+/=\s]+)")


def smaller_image(raw: bytes) -> tuple[str, bytes] | None:
    """Return ('image/jpeg', bytes) if a re-encode saves at least 20%."""
    if len(raw) < MIN_BYTES:
        return None
    picture = Image.open(io.BytesIO(raw))
    if picture.mode in ("RGBA", "LA", "P"):
        rgba = picture.convert("RGBA")
        picture = Image.new("RGB", rgba.size, "white")
        picture.paste(rgba, mask=rgba.getchannel("A"))
    picture = picture.convert("RGB")
    picture.thumbnail((LONG_SIDE, LONG_SIDE))
    buffer = io.BytesIO()
    picture.save(buffer, "JPEG", quality=QUALITY, optimize=True)
    new = buffer.getvalue()
    return ("image/jpeg", new) if len(new) < 0.8 * len(raw) else None


def smaller_audio(raw: bytes) -> tuple[str, bytes] | None:
    """Return ('audio/mpeg', bytes) for WAV audio, if ffmpeg is installed and it saves at least 20%."""
    if len(raw) < MIN_BYTES or not shutil.which("ffmpeg"):
        return None
    with tempfile.TemporaryDirectory() as folder:
        source, target = Path(folder) / "in.wav", Path(folder) / "out.mp3"
        source.write_bytes(raw)
        done = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(source), "-ac", "1", "-b:a", "64k", str(target)])
        if done.returncode or not target.exists():
            return None
        new = target.read_bytes()
    return ("audio/mpeg", new) if len(new) < 0.8 * len(raw) else None


def shrink(mime: str, raw: bytes) -> tuple[str, bytes] | None:
    return smaller_audio(raw) if mime.startswith("audio") else smaller_image(raw)


def shrink_uris(content: str) -> str:
    def replace(match: re.Match) -> str:
        found = shrink(match.group(1), base64.b64decode(re.sub(r"\s", "", match.group(2))))
        if not found:
            return match.group(0)
        mime, new = found
        return f"data:{mime};base64,{base64.b64encode(new).decode()}"

    return DATA_URI.sub(replace, content)


def normalize_output(output: dict) -> None:
    data = output.get("data", {})
    for mime in [m for m in data if m in ("image/png", "image/jpeg")]:
        raw = base64.b64decode("".join(data[mime]) if isinstance(data[mime], list) else data[mime])
        found = smaller_image(raw)
        if found:
            del data[mime]
            data[found[0]] = base64.b64encode(found[1]).decode()
    for mime in [m for m in data if m.startswith("text/html") or m == "text/plain"]:
        value = data[mime]
        joined = "".join(value) if isinstance(value, list) else value
        if "base64," in joined:
            new = shrink_uris(joined)
            if new != joined:
                data[mime] = new


def normalize(path: Path, dry_run: bool) -> tuple[int, int]:
    before = path.read_text()
    nb = json.loads(before)
    nb["metadata"] = {"kernelspec": KERNELSPEC, "language_info": {"name": "python"}}
    seen: set[str] = set()
    for cell in nb["cells"]:
        cell["metadata"] = {k: v for k, v in cell.get("metadata", {}).items() if k == "tags"}
        if not cell.get("id") or cell["id"] in seen:
            cell["id"] = uuid.uuid4().hex[:8]
        seen.add(cell["id"])
        for output in cell.get("outputs", []):
            normalize_output(output)
    nb["nbformat"], nb["nbformat_minor"] = 4, max(nb.get("nbformat_minor", 5), 5)
    after = json.dumps(nb, indent=1, ensure_ascii=False) + "\n"
    if after != before and not dry_run:
        path.write_text(after)
    return len(before), len(after)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--dry-run", action="store_true", help="report sizes without writing")
    args = parser.parse_args()
    for path in args.paths:
        for nb in sorted(path.rglob("*.ipynb")) if path.is_dir() else [path]:
            if {".ipynb_checkpoints", "node_modules", "output"} & set(nb.parts):
                continue
            before, after = normalize(nb, args.dry_run)
            print(f"{nb}: {before / 1024:,.0f} KB → {after / 1024:,.0f} KB")


if __name__ == "__main__":
    main()
