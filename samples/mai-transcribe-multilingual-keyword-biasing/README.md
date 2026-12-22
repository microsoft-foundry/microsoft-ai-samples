# Keywords in any language with MAI Transcribe

Get product names and jargon spelled your way in noisy, multilingual audio, then measure how accuracy falls as noise rises.

> Adapted from the [model-releases](https://aka.ms/model-releases) repository, where these samples first appeared. We keep updating them here to support the latest MAI models.

## Notebooks

| Notebook | The question it answers | What you'll do |
| --- | --- | --- |
| [01-keywords-in-any-language.ipynb](./01-keywords-in-any-language.ipynb) | Can MAI Transcribe 2.5 spell your product names right, in whatever language your callers speak? | Run a baseline across formats and language settings, compare clean and verbatim transcripts, add keyword hints, and let the model detect Spanish |
| [02-noise-benchmark.ipynb](./02-noise-benchmark.ipynb) | How much accuracy does MAI Transcribe 2.5 lose as background noise gets louder? | Mix one clip with four kinds of noise at fixed levels, score every transcript with WER and CER, and plot where accuracy falls off |

Each notebook runs on its own. The clips in [`data/`](./data/) are deliberately hard contact-centre recordings: rain, room noise, a café, whispering and far-away speech, plus one in Spanish. One more, `product names - support call.mp3`, is a 13-second message made with MAI Voice that names made-up products, so notebook 01 can show keyword hints fixing spellings a model can't know.

The benchmark scores against [`data/reference/transcripts.json`](./data/reference/transcripts.json), the words spoken in the clean clip. There's no script for that recording, so it's a corrected transcript; notebook 02 explains how it was made and how to write one for your own clips.

## How to run them

**Replay mode**, the default, needs no Azure: install the packages (`pip install -r requirements.txt`) and run a notebook. It shows saved results from one of our live runs, in [`examples/01/`](./examples/01/) and [`examples/02/`](./examples/02/). To make your own, set `DEMO_MODE` to `live` (in each notebook's first code cell, or in `.env`). Live results go to `output/01/` and `output/02/`, which you shouldn't commit.

## Before you begin (live mode)

1. **A Microsoft Foundry project** in a region that serves MAI-Transcribe, such as East US. Check the [Speech region table](https://learn.microsoft.com/azure/ai-services/speech-service/regions?tabs=llmspeech). MAI Transcribe comes with the Foundry resource, so there's nothing to deploy.
2. **The Foundry User role** on that Foundry resource, for your own account.
3. **Sign in** with `az login`. The notebooks are keyless: they use `DefaultAzureCredential`, so there's no API key to copy.
4. **Install** the packages: `pip install -r requirements.txt`.
5. **Settings:** copy `.env.example` to `.env` next to the notebooks, set `DEMO_MODE=live` and `MICROSOFT_FOUNDRY_ENDPOINT`. The notebooks work out the Speech address from it.

MAI Transcribe 2.5 is in public preview and costs $0.10 per hour of audio; see [Speech pricing](https://aka.ms/SpeechPricing) for current prices.

## Models used

| Model | Used for |
| --- | --- |
| [MAI-Transcribe-2.5](https://ai.azure.com/catalog/models/MAI-Transcribe-2.5) | Batch transcription in 65 languages, with up to 10,000 keyword hints and clean or verbatim style (both notebooks) |

You call it through Azure Speech's fast transcription REST API (`transcriptions:transcribe`, API version `2025-10-15`), naming the model in the request's `enhancedMode` block. Two things to know: `locales` takes **one** language at most (leave it out to let the model detect the language, including speech that switches between languages), and `modelOptions` belongs inside `enhancedMode`.

## References

- [MAI-Transcribe in Azure Speech](https://learn.microsoft.com/azure/ai-services/speech-service/mai-transcribe): request fields for keyword hints, styles and locales, and the current limits.
- [MAI Transcribe 2.5 announcement](https://microsoft.ai/news/mai-transcribe-2-5/): what's new in this release, and Microsoft's published benchmarks.
- [Speech service regions](https://learn.microsoft.com/azure/ai-services/speech-service/regions?tabs=llmspeech): where MAI-Transcribe is served.
- [jiwer](https://github.com/jitsi/jiwer): the library notebook 02 uses for WER and CER.
- [Speakers and noise](../mai-transcribe-diarization-and-noise/README.md): the sibling sample on speaker labels and word timings.
