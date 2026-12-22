# Copyright (c) Microsoft Corporation.
# Licensed under the MIT License.
"""Promote your live results to the shared replay examples.

    python infra/promote_examples.py 01          # output/01 -> examples/01
    python infra/promote_examples.py 01 02 03    # several notebooks at once

Live runs write to output/NN/ (Git ignores it). Replay reads output/NN/ first, then examples/NN/,
which is committed. This copies a live run into examples/NN/, replacing what's there:
pictures become WebP (transparency kept), audio and the rest are copied as they are, along with
run_log.json. Then re-run the notebook in replay mode so its saved outputs match.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

WORKSHOP = Path(__file__).resolve().parent.parent


def promote(number: str) -> None:
    source, target = WORKSHOP / "output" / number, WORKSHOP / "examples" / number
    log_file = source / "run_log.json"
    if not source.is_dir() or not any(source.iterdir()):
        raise SystemExit(f"⚠️ Nothing in {source.relative_to(WORKSHOP)}. Run notebook {number} live first.")
    log = json.loads(log_file.read_text()) if log_file.exists() else {}
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    count = 0
    for path in sorted(source.iterdir()):
        if path.is_dir() or path.name == "run_log.json":
            continue
        if path.suffix.lower() == ".png":
            if log and path.stem not in log:
                continue  # Made locally from other pictures (like the 1.16 layouts), so replay rebuilds it
            picture = Image.open(path)
            if not (picture.mode == "RGBA" and picture.getchannel("A").getextrema()[0] < 255):
                picture = picture.convert("RGB")
            picture.save(target / f"{path.stem}.webp", "WEBP", quality=85, method=6)
        elif path.suffix.lower() == ".mp4":
            if path.stem.endswith("-preview"):
                continue  # The notebook makes its own small preview in replay
            # Replay only needs a small copy: 540p, compressed. The full video stays in output/.
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-vf", "scale=-2:540",
                            "-c:v", "libx264", "-crf", "30", "-preset", "slow", "-c:a", "aac", "-b:a", "64k",
                            "-movflags", "+faststart", str(target / path.name)], check=True)
        else:
            shutil.copy2(path, target / path.name)
        count += 1
    if log:
        (target / "run_log.json").write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n")
    print(f"✅ {count} files: output/{number} → examples/{number}. Now re-run notebook {number} in replay mode.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for arg in sys.argv[1:]:
        promote(arg.zfill(2))
