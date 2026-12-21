# Speakers and noise with MAI Transcribe

Label who spoke when in recorded audio, then add noise until the transcript starts to slip.

> Adapted from the [model-releases](https://aka.ms/model-releases) repository, where these samples first appeared. We keep updating them here to support the latest MAI models.

## Notebooks

| Notebook | The question it answers | What you'll do |
| --- | --- | --- |
| [speakers-and-noise.ipynb](./speakers-and-noise.ipynb) | Can MAI Transcribe 2.5 tell who spoke when, and how does it hold up as the audio gets noisier? | Check a clip, get speaker labels and word timings, compare clean and verbatim transcripts, and transcribe the clip at three noise levels |

The audio comes from the sibling sample's [`data/`](../mai-transcribe-multilingual-keyword-biasing/data/) folder.

## How to run it

**Replay mode**, the default, needs no Azure: install the packages (`pip install -r requirements.txt`) and run the notebook. It shows saved results from one of our live runs, in [`examples/`](./examples/). To make your own, set `DEMO_MODE` to `live` (in the notebook's first code cell, or in `.env`). Live results go to `output/`, which you shouldn't commit.

## Before you begin (live mode)

1. **A Microsoft Foundry project** in a region that serves MAI-Transcribe, such as East US. Check the [Speech region table](https://learn.microsoft.com/azure/ai-services/speech-service/regions?tabs=llmspeech). MAI Transcribe comes with the Foundry resource, so there's nothing to deploy.
2. **The Foundry User role** on that Foundry resource, for your own account.
3. **Sign in** with `az login`. The notebook is keyless: it uses `DefaultAzureCredential`, so there's no API key to copy.
4. **Install** the packages: `pip install -r requirements.txt`.
5. **Settings:** copy `.env.example` to `.env` next to the notebook, set `DEMO_MODE=live` and `MICROSOFT_FOUNDRY_ENDPOINT`. The notebook works out the Speech address from it.

MAI Transcribe 2.5 is in public preview and costs $0.10 per hour of audio; see [Speech pricing](https://aka.ms/SpeechPricing) for current prices. Speaker labels support shorter recordings than plain transcription during preview, so transcribe long files without them.

## Models used

| Model | Used for |
| --- | --- |
| [MAI-Transcribe-2.5](https://ai.azure.com/catalog/models/MAI-Transcribe-2.5) | Batch transcription in 65 languages, with speaker labels, word timings, and clean or verbatim style |

You call it through Azure Speech's fast transcription REST API (`transcriptions:transcribe`, API version `2025-10-15`), naming the model in the request's `enhancedMode` block. Word timings come back only when you ask for them with `"modelOptions": {"timestamps": "word"}` inside `enhancedMode`.

## References

- [MAI-Transcribe in Azure Speech](https://learn.microsoft.com/azure/ai-services/speech-service/mai-transcribe): request fields for diarization, timestamps, styles and locales, and the current limits.
- [MAI Transcribe 2.5 announcement](https://microsoft.ai/news/mai-transcribe-2-5/): what's new in this release, and Microsoft's published benchmarks.
- [Speech service regions](https://learn.microsoft.com/azure/ai-services/speech-service/regions?tabs=llmspeech): where MAI-Transcribe is served.
- [Keywords in any language](../mai-transcribe-multilingual-keyword-biasing/README.md): the sibling sample on keyword hints, languages, and a scored noise benchmark.
