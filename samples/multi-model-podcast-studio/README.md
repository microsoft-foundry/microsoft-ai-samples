# Foundry podcast studio

Turn model cards and release announcements into short narrated episodes, with every claim checked against its source before it's voiced.

> Adapted from the [model-releases](https://aka.ms/model-releases) repository, where these samples first appeared. We keep updating them here to support the latest MAI models.

Every week brings new model announcements, and nobody has time to read them all. This scenario turns each one into
a two-minute narrated deck: slides drawn for the topic, a voice reading them, captions that follow along, and a link
from every claim back to the sentence it came from. One model can't do all of that well, and one model shouldn't
check its own work, so it mixes models from three families, each with one job.

## Notebooks

| Notebook | What you build | What breaks, and how you fix it |
| --- | --- | --- |
| [01-primer-podcast-model-cards.ipynb](01-primer-podcast-model-cards.ipynb) | Two hosts, Harper and Grant, walk through the model cards of MAI-Voice-2.1, MAI-Transcribe-2.5, and MAI-Image-2.7-Flash, with a player that shows the card line behind each claim | Product names come back misspelled in the transcript. You find the cause in the word-level differences and fix it with a phrase list |
| [02-release-notes-radio.ipynb](02-release-notes-radio.ipynb) | A narrated deck for the newest announcement from each model family, every bullet linked to its source, and a radio page that lists the episodes | The writer invents a number. The grounding check catches it, you tighten the instructions, and the slide passes. The player page is checked before it's shared |

Each notebook runs on its own. Both follow the same loop: build the smallest working path, look at the evidence,
break one thing on purpose, diagnose it, and fix it. The [appendix](appendix-hosted-agent.md) sketches how to turn
the pipeline into a hosted agent you can prompt.

### Which announcements?

Notebook 02 reads [`assets/ANNOUNCEMENTS.md`](assets/ANNOUNCEMENTS.md), keeps the newest announcement for each
family, and makes `EPISODE_COUNT` episodes (3 by default). Nothing in the code names an announcement, so the
episodes follow the list. The bundled list is a snapshot, and the notebook tells you how old its newest row is.
Add rows for this week's releases, or point the optional `ANNOUNCEMENTS_FILE` setting at your own list.

## Two ways to run it

| Mode | What it does | Needs |
| --- | --- | --- |
| `replay` (the default) | Shows saved results from one of our runs, in `examples/01/` and `examples/02/` | The packages and FFmpeg: no Azure, no sign-in, no cost |
| `live` | Calls the models, and saves every result in `output/01/` and `output/02/` | Everything in the list below |

Set `DEMO_MODE` to `live` in `.env`, or in the first code cell of a notebook, to make your own results. Replay
reads your `output/` first, then `examples/`. Either way, the checks in code, the joined audio, and the players
are worked out again from the saved results.

## Before you begin

These steps are for live mode. For replay, `pip install -r requirements.txt` is all you need, plus FFmpeg on your
`PATH`, which the notebooks use to join the audio.

1. **A Microsoft Foundry project** in a region with MAI voices and MAI-Transcribe. Speech runs on the same resource,
   so you need no separate Speech setting.
2. **Deployments** for each job: Microsoft-Decision-1.1, MAI-Image-2.7, MAI-Image-2.7-Flash, and (for notebook 02)
   a chat model for the writer, such as GPT-6 Sol. MAI-Voice-2.1 and MAI-Transcribe-2.5 need no deployment.
   Deployment names can't contain "Microsoft", so name the Decision deployment `Decision-1.1`, as `.env.example` expects.
3. **Sign in, keyless.** Run `az login`, and make sure you have the **Foundry User** role on the Foundry resource.
   The notebooks use `DefaultAzureCredential`, and no API keys.
4. **Settings.** Copy [`.env.example`](.env.example) to `.env` next to the notebooks and fill in the endpoint and
   the deployment names.
5. **Packages.** `pip install -r requirements.txt`, once.

Several of these models are in preview. Check each model card for its current status, and check the pricing page
before you budget. At list prices when we wrote this, one episode costs a few cents: narration is \$22 per 1M
characters, captions \$0.10 per hour of audio (MAI-Transcribe-2.5, in public preview), and images about \$35 per 1,000 for MAI-Image-2.7 and
\$10 per 1,000 for Flash. The writer and the checker are billed per token. Each notebook prints the cost of its run.

## Models used

| Job | Model | Family |
| --- | --- | --- |
| Score paragraphs, check each claim against its source | [Microsoft-Decision-1.1](https://ai.azure.com/catalog/models/Microsoft-Decision-1.1) | Microsoft |
| Draft slides and narration | [GPT-6 Sol](https://ai.azure.com/catalog/models/gpt-6-sol), or any chat model you deploy as the writer | OpenAI |
| Cover art | [MAI-Image-2.7](https://ai.azure.com/catalog/models/MAI-Image-2.7) | MAI |
| Slide and chapter art | [MAI-Image-2.7-Flash](https://ai.azure.com/catalog/models/MAI-Image-2.7-Flash) | MAI |
| Narration, with two prebuilt hosts | [MAI-Voice-2.1](https://ai.azure.com/catalog/models/MAI-Voice-2.1) | MAI |
| Captions, word timing, and speaker labels | [MAI-Transcribe-2.5](https://ai.azure.com/catalog/models/MAI-Transcribe-2.5) | MAI |

Each job reads its deployment name from `.env`, so swapping the model behind a job is a one-line change. Transcription is one keyless REST call to Azure Speech, with `"timestamps": "word"` so every word comes back with its time. The steps
pass only JSON, audio, and images to each other, which is what lets models from different families work together.

```mermaid
flowchart TB
    A["Announcements list<br/>newest post per family"]:::src
    B["Fetch the post<br/>number every paragraph"]:::code
    C{{"Microsoft-Decision-1.1<br/>which paragraphs deserve a slide?<br/>what kind of slide?"}}:::ms
    D["GPT-6 Sol<br/>drafts slides and narration<br/>each bullet cites paragraph numbers"]:::oai
    E{{"Microsoft-Decision-1.1<br/>is every slide supported<br/>by the paragraphs it cites?"}}:::ms
    H["A person decides<br/>edit, redraft, or drop"]:::human
    ART["MAI-Image-2.7-Flash<br/>slide art<br/>MAI-Image-2.7 for the cover"]:::mai
    VOICE["MAI-Voice-2.1<br/>narration"]:::mai
    TR["MAI-Transcribe-2.5<br/>captions and slide timing"]:::mai
    CODE["GPT-6 Sol<br/>writes the player page<br/>once, from the deck format"]:::oai
    REV{{"Microsoft-Decision-1.1<br/>is this code safe to run?"}}:::ms
    OUT["Narrated deck<br/>audio · slides · captions · sources"]:::out

    A --> B --> C --> D --> E
    E -->|"supported"| ART
    E -->|"supported"| VOICE
    E -->|"not supported or unsure"| H
    H -.->|"redraft"| D
    VOICE --> TR
    CODE -.-> REV
    ART --> OUT
    TR --> OUT
    REV -.-> OUT

    classDef ms fill:#DCEBFA,stroke:#2A7FBA,color:#10324F
    classDef oai fill:#DDF2E3,stroke:#3E8E5A,color:#123D22
    classDef mai fill:#EADDF7,stroke:#7F3FBF,color:#2D1450
    classDef human fill:#FBE0E3,stroke:#D7263D,color:#5C0F1B
    classDef code fill:#EEEEEE,stroke:#5C6B7A,color:#25303B
    classDef src fill:#FFF1D6,stroke:#F2A541,color:#5A3A00
    classDef out fill:#FFE4D6,stroke:#E4572E,color:#5A2200
```

Purple boxes are MAI models, blue is Microsoft-Decision-1.1, green is the writer, red is a person, and grey is plain
code. The dotted path on the right runs once to produce the player page, which is checked before anyone opens it.

## Guardrails and limits

- **Every claim cites its source**, and the player links each one to the sentence it came from.
- **A second model checks the first.** Microsoft-Decision-1.1 judges each claim against its source and can answer
  "cannot tell". Plain code backs it up by checking that every cited paragraph exists and every number appears in it.
- **A person handles the doubtful ones.** The Microsoft-Decision-1.1 card says it isn't designed to be the sole
  automated decision-maker for consequential decisions. Here it decides what a person needs to look at.
- **The checks reduce mistakes; they don't remove them.** Probabilities shift a little between runs. Keep a person
  in the loop for anything you publish.
- **Announcements are marketing copy.** An episode repeats what the post says; it doesn't verify the claims. Some
  sites block automated requests, and the notebook says so when a post can't be read.
- **Voices are synthetic.** The player says so. The notebooks use prebuilt voices and never voice cloning.
- **Generated code is untrusted code.** Pages are checked for network requests and dynamic code, and all text is
  escaped before it goes into a page.

## References

- [MAI voices in Azure Speech](https://learn.microsoft.com/azure/ai-services/speech-service/mai-voices): prebuilt voices, styles, and gated features.
- [Deploy and use MAI image models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-image?tabs=python): the image API and its limits.
- [Deploy and use Microsoft Decision models](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision): question types and response shapes.
- [Speakers and noise sample](../mai-transcribe-diarization-and-noise/README.md): speaker labels, word timestamps, and phrase lists in more depth.
- [Model cards primer](https://github.com/microsoft-foundry/model-releases/blob/e2d0f011d2f735ae018cfbd61a43393e0b992380/docs/primers/model-cards.md): how to read a card before you rely on a model.
- [Decision models primer](https://github.com/microsoft-foundry/model-releases/blob/e2d0f011d2f735ae018cfbd61a43393e0b992380/docs/primers/decision-models.md): choice, score, and yes-or-no questions, and when to use them.
- [Appendix: from this scenario to a hosted agent](appendix-hosted-agent.md): a design for a service that returns a finished video.
