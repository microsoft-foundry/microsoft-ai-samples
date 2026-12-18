---
name: mai-notebook-template
description: Author, restyle, or check MAI sample and workshop notebooks against the repo's shared template and tone. Use when creating a new MAI notebook, refreshing one for a new model release, or validating notebooks before a commit. Includes a checker (template, keyless sign-in, metadata, output size, leaked resource names) and a normalizer (strips editor metadata, compresses saved outputs).
---

# mai-notebook-template

Every MAI notebook in this repo should look and read the same way, so a learner who has run one
knows how to run the next. This skill holds the template, the tone, and two scripts that keep
notebooks on it.

| Path | Purpose |
| --- | --- |
| [scripts/check_notebooks.py](./scripts/check_notebooks.py) | Checks notebooks and their README against the template. Exits with 1 on errors |
| [scripts/normalize_notebooks.py](./scripts/normalize_notebooks.py) | Strips editor metadata, adds cell IDs, compresses saved images and audio |

Both scripts run with the repo's `.venv` (they need Pillow, plus `ffmpeg` on the PATH for audio).

## Workflow

1. **Banner first.** Make a **1600 × 240 strip** with the [create-mai-svg-banners](../create-mai-svg-banners/SKILL.md)
   skill: a signpost with the notebook's title and question, not a poster. Add the spec to its `examples/` folder, save the SVG in the sample's existing `images/`
   folder (create it if there isn't one; don't add extra subfolders), and keep the wording version-neutral: name the job, not the model version.
2. **Write or restyle** the notebook to the template below.
3. **Run it**, live or in replay.
4. **Normalize, then check:**

   ```bash
   .venv/bin/python .github/skills/mai-notebook-template/scripts/normalize_notebooks.py samples/<sample>
   .venv/bin/python .github/skills/mai-notebook-template/scripts/check_notebooks.py samples/<sample>
   ```

   Fix every `error`. Read every `warning`, and fix it unless there's a reason not to.

## The template

### Cells, in order

| # | Cell | What goes in it |
| --- | --- | --- |
| 0 | License | `Copyright (c) Microsoft Corporation.` / `Licensed under the MIT License.` |
| 1 | Banner and title | The centered banner, `# Title` matching the banner, `> **The question this notebook answers?**`, a short intro, and the saved-outputs note |
| 2 | `## 1. Before you begin` | A table of what you need (Foundry project, deployments, the **Foundry User** role, `az login`), roughly how long it takes, and what it costs |
| 3 | `## 2. Set up` | One code cell: load `.env`, create `DefaultAzureCredential()`, read settings with a `setting()` helper that says how to fix a missing value |
| … | `## 3.` onward | One idea per section: a short intro, the code, then what to look for |
| n-1 | `## N. What you learned` | Three to five bullets, plus where to go next |
| n | `## N+1. References` | Links, each with a few words on why to open it |

The banner cell, exactly:

```markdown
<p align="center">
  <img src="./images/<name>.svg" alt="<Eyebrow> — <Title>: <Subtitle> Microsoft AI Samples" width="900" />
</p>

# <Title>

> **<The question this notebook answers?>**

<Two or three sentences: who it's for and what you'll make.>

> 🧪 **Saved outputs are compressed previews** from an earlier run. They're representative, not exact: your run will differ.
```

Workshops keep their own section numbering (`1.3 Before you start`) and replay mode, but follow
the same banner, title, tone, settings, and metadata rules.

### Settings and sign-in

- **Keyless only.** Use `DefaultAzureCredential()`. Image and REST calls send
  `Authorization: Bearer <token>` for the `https://cognitiveservices.azure.com/.default` scope.
  The Speech SDK takes
  `SpeechConfig(token_credential=credential, endpoint="https://<resource>.cognitiveservices.azure.com/")`.
  No API keys, `api-key` headers, or `Ocp-Apim-Subscription-Key`.
- **Derive what you can.** Work the Speech endpoint out from the Foundry endpoint's resource name
  instead of asking for a second setting.
- **`.env` next to the notebook**, with a committed `.env.example` that lists every setting with a
  comment. Deployment names come from `.env`, never hard-coded.
- **Dependencies in `requirements.txt`**, installed once. No `%pip` or `!pip` cells.

### Tone

- Write to the learner as *you*. Short sentences. Plain words before jargon, and explain jargon the
  first time it appears.
- Headings in sentence case: `## 3. Cut out a photo`, not `## 3. Cut Out A Photo`.
- Lead with the question a customer would ask, then answer it with a run.
- Be honest about limits: say what slipped in our run, and why it matters.
- A small, consistent set of callouts: 🔮 **Guess first**, 👀 **What to look for**,
  🧪 **Try it yourself**, 🐞 **Watch out**. Don't invent new ones.
- Keep version numbers out of file names, banners, and headings. Model names appear where the
  code uses them, and in the Before-you-begin table.

### Metadata and outputs

- Notebook metadata is only `kernelspec` (`.venv`, `python3`) and `language_info.name`. No Python
  patch versions, VS Code `language` tags, or execution timestamps. The normalizer does this.
- Saved outputs keep every result visible but stay light: images re-encoded as JPEG at most 1024 px
  on the long side, audio as mono MP3. Keep a notebook under about 4 MB.
- Saved outputs must not show resource names, endpoints, keys, or subscription IDs. Save outputs
  from a replay run, or with placeholder settings.

## Checker reference

| Code | Level | Rule |
| --- | --- | --- |
| NB001 | error | The first cell is the license |
| NB002 | error | The second cell has the banner, and the SVG exists |
| NB003 | error | The second cell has an H1 title |
| NB004 | error | No model version in the file name (an ordinal prefix like `01-` is fine) |
| NB005 | error | No `%pip` or `!pip` |
| NB006 | error | No API keys or key headers |
| NB007 | error | No Markdown heading inside a code cell |
| NB008 | error | Clean metadata, and every cell has a unique ID |
| NB009 | error / warning | One output over 600 KB is an error; a notebook over 4 MB is a warning |
| NB010 | error | No real resource endpoint in saved outputs |
| NB011 | warning | Samples: numbered sections, starting with Before you begin and ending with What you learned and References |
| NB012 | warning | Headings in sentence case |
| NB013 | warning | Samples with saved outputs have the saved-outputs note |
| RD001 | error | The README has no YAML frontmatter |
| RD002 | error | The README's relative links point to files that exist |
