# Copyright (c) Microsoft Corporation.
# Licensed under the MIT License.
"""Promote a live run's results to committed replay examples.

    python promote_examples.py samples/<sample>/output samples/<sample>/examples
    python promote_examples.py samples/<sample>/output/01 samples/<sample>/examples/01

Live runs write to output/ (Git ignores it). Replay reads output/ first, then examples/, which is
committed. This replaces TARGET with a compact copy of SOURCE:

- PNG and JPEG pictures become WebP (quality 85), keeping transparency. If SOURCE has a run_log.json,
  pictures not named in it are skipped: the notebook made them locally, so replay rebuilds them.
- MP4 videos become a 540p copy. Files ending in -preview are skipped: replay makes its own.
- WAV audio becomes MP3 (96 kbps mono), unless the notebook needs the WAV (pass --keep-wav).
- Everything else, including run_log.json and JSON replies, is copied as it is.

Then re-run the notebook in replay mode, so its saved outputs come from TARGET.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

from PIL import Image


def promote(source: Path, target: Path, keep_wav: bool = False) -> int:
    if not source.is_dir() or not any(source.iterdir()):
        raise SystemExit(f"⚠️ Nothing in {source}. Run the notebook live first.")
    log_file = source / "run_log.json"
    log = json.loads(log_file.read_text(encoding="utf-8")) if log_file.exists() else {}
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    count = 0
    for path in sorted(source.rglob("*")):
        if path.is_dir():
            continue
        relative = path.relative_to(source)
        out = target / relative
        out.parent.mkdir(parents=True, exist_ok=True)
        suffix = path.suffix.lower()
        if suffix in (".png", ".jpg", ".jpeg"):
            if log and path.stem not in log:
                continue
            picture = Image.open(path)
            if not (picture.mode == "RGBA" and picture.getchannel("A").getextrema()[0] < 255):
                picture = picture.convert("RGB")
            picture.save(out.with_suffix(".webp"), "WEBP", quality=85, method=6)
        elif suffix == ".mp4":
            if path.stem.endswith("-preview"):
                continue
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-vf", "scale=-2:540",
                            "-c:v", "libx264", "-crf", "30", "-preset", "slow", "-c:a", "aac", "-b:a", "64k",
                            "-movflags", "+faststart", str(out)], check=True)
        elif suffix == ".wav" and not keep_wav:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-ac", "1", "-b:a", "96k",
                            str(out.with_suffix(".mp3"))], check=True)
        else:
            shutil.copy2(path, out)
        count += 1
    print(f"✅ {count} files: {source} → {target}. Now re-run the notebook in replay mode.")
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument("--keep-wav", action="store_true", help="copy WAV files as they are")
    args = parser.parse_args()
    promote(args.source, args.target, args.keep_wav)
