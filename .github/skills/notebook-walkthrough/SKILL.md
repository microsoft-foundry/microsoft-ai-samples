---
name: notebook-walkthrough
description: Build presenter decks with speaker notes from Jupyter notebooks, for instructor-led workshops and short recorded walkthroughs. Each slide shows one section of the notebook (markdown, code, then its saved output), with a fixed header, a generated title slide, and a thank-you slide with a QR code to the repository. Use when asked to make a walkthrough, presenter deck, slides or speaker notes for a notebook, or to check that existing walkthroughs still match their notebooks.
---

# notebook-walkthrough

Turn a notebook into a reveal.js deck that a presenter can talk over, one section at a time,
like a narrated notebook walkthrough. The notebook is never changed: a YAML file beside the
deck picks the cells for each slide and holds what the presenter says. The deck shows the
outputs already saved in the notebook, so **run the notebook in replay mode first**. Nothing
runs while you present.

## What's here

| Path | Purpose |
| --- | --- |
| [scripts/build_deck.py](./scripts/build_deck.py) | Builds the deck from a notebook and its notes, then checks the notes. `--check` only checks |
| [scripts/deck.css](./scripts/deck.css) | The MAI-inspired theme: parchment, walnut and teal, large type for 1080p recording |
| [scripts/deck.js](./scripts/deck.js) | Fits each slide to the frame, and adds the transitions |
| [requirements.txt](./requirements.txt) | `nbconvert`, `pyyaml` and `segno` (for the QR code) |

## Where the files go

Put walkthroughs in the `assets/walkthroughs/` folder beside the notebooks, one pair per notebook:

```
<folder>/assets/walkthroughs/05-launch-video-campaign.yaml   # notes: you edit this
<folder>/assets/walkthroughs/05-launch-video-campaign.html   # deck: built, and committed
```

Commit both. The deck is self-contained apart from the notebook's `assets/` images and reveal.js,
which loads from a CDN.

## Every deck, by default

- **A title slide**, generated: the README's H1 beside the notebook as a small label, the notebook's
  banner (or, without one, its title and bold question), and "A 5-minute walkthrough" (from `minutes`).
- **A fixed header** on every content slide: the gradient rule and the section title (the nearest
  `## ` heading) always sit at the same point. The notebook's own divider and heading line are
  removed from the cells so they don't repeat. Code slides take their section's title.
- **Fit to frame.** A slide taller than 720 px shrinks the content under the header, so nothing
  scrolls on camera. Below about 70% the text gets small: split the slide or use `max_lines`.
- **A thank-you slide**, generated: a QR code to the repository (from the git remote `origin`),
  "Every notebook runs in replay mode", and the notebook's `**Next:** [...]` link.
- **Motion, kept light:** the title and thank-you slides zoom in and their parts rise in turn.
  Content slides fade; the header stays still and only its title changes. Fragments fade up.
  Viewers with *reduce motion* set see no animation.

## 1. Write the notes

```yaml
notebook: ../../05-launch-video-campaign.ipynb   # relative to this YAML file
title: "05 · Make the launch film"              # browser tab title
minutes: 5                                       # target talk length; the check warns if notes run over
skip: ["## 5.2", "## 5.11", "## 5.12"]          # sections you leave out on purpose

title_notes: |
  What you say on the title slide.

closing_notes: |
  What you say on the thank-you slide.

slides:
  - cells: ["## 5.1"]                            # a heading: the markdown cell whose line starts with it
    notes: |
      What you say on this slide.

  - cells:
      - {cell: "c7f9c2c2", reveal: output}       # a cell ID: code first, output on the next keypress
      - {cell: "7c0a16c2", fragment: true}       # appears on the next keypress
    notes: |
      ...
```

Each slide lists cells by **ID** or by **heading** (`"## 5.6"`). Options per cell:

| Option | Effect |
| --- | --- |
| `show: code` / `show: output` | Show only the code, or only the saved output |
| `reveal: output` | Show the code, then its output on the next keypress |
| `fragment: true` | The cell appears on the next keypress |
| `max_lines: 12` | Show the first 12 lines of code, then "… N more lines in the notebook" |

Per slide, `title:` overrides the header title. At the top level, `question`, `series`, `repo` and
`next` override what the title and thank-you slides read from the notebook, README and git remote.

**Writing good notes:** about 150 words a minute, so a 5-minute deck has about 700 words across
15 slides. Say what the slide shows and why it matters, point at one thing to look at, and keep
the honest limits the notebook states. Draft from the notebook's own text, then read it aloud.

## 2. Build and check

From the repository root:

```bash
.venv/bin/python -m pip install -r .github/skills/notebook-walkthrough/requirements.txt   # once
.venv/bin/python .github/skills/notebook-walkthrough/scripts/build_deck.py <folder>/assets/walkthroughs/<name>.yaml
.venv/bin/python .github/skills/notebook-walkthrough/scripts/build_deck.py <folder>/assets/walkthroughs/*.yaml --check
```

The check reports:

- ❌ cells that no longer match an ID or heading, and `reveal`/`show: output` on markdown cells
- ⚠️ code cells with no saved output, slides without notes, sections not on any slide (and not in `skip`), notes over the target length, and decks out of date with their notebook or notes

Rebuild whenever the notebook or its saved outputs change. **Look at the slides before you
commit**, in a browser or with a headless one, and fix slides that shrink too far.

## 3. Present

Serve the repository root, not just the notebook's folder: decks can link to shared files
outside it, such as pictures in `data/`.

```bash
python -m http.server 8000
```

Open `http://localhost:8000/<folder>/assets/walkthroughs/<name>.html` in Chrome or Edge. Press **S** for
the speaker view (current and next slide, notes, timer), **F** for full screen, **→** or **Space**
to move on, **Esc** for the overview, **B** to blank the screen. Record only the slides window.

## Not yet

An auto-narrated video (MAI Voice reading the notes, captions from MAI Transcribe, assembled with
FFmpeg) is planned. The deck already exposes `window.Reveal`, so a headless browser can drive it.
