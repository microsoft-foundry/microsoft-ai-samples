# Keywords in any language with MAI Transcribe

Get product names and jargon spelled your way in noisy, multilingual audio, then measure how accuracy falls as noise rises.

> Originally created by [Nitya Narasimhan](https://github.com/nitya) in [microsoft-foundry/model-releases](https://github.com/microsoft-foundry/model-releases/tree/e2d0f011d2f735ae018cfbd61a43393e0b992380/models/microsoft-ai/mai-transcribe-1.5).

## Notebooks

| Notebook | The question it answers | What you'll do |
| --- | --- | --- |
| [01-keywords-in-any-language.ipynb](./01-keywords-in-any-language.ipynb) | Can MAI Transcribe 2.5 spell your product names right, in whatever language your callers speak? | Run a baseline across formats and language settings, compare clean and verbatim transcripts, add keyword hints, and let the model detect Spanish |
| [02-noise-benchmark.ipynb](./02-noise-benchmark.ipynb) | How much accuracy does MAI Transcribe 2.5 lose as background noise gets louder? | Mix one clip with four kinds of noise at fixed levels, score every transcript with WER and CER, and plot where accuracy falls off |

Each notebook runs on its own. The clips in [`data/`](./data/) are deliberately hard contact-centre recordings: rain, room noise, a café, whispering and far-away speech, plus one in Spanish. Results are saved under `output/`, which you shouldn't commit.

The benchmark scores against `data/reference/transcripts.json`, which you write yourself: notebook 02 shows how. Without it, the sweep still reports speed, but not accuracy.

## Before you begin

1. **A Microsoft Foundry project** in a region that serves MAI-Transcribe, such as East US. Check the [Speech region table](https://learn.microsoft.com/azure/ai-services/speech-service/regions?tabs=llmspeech). MAI Transcribe comes with the Foundry resource, so there's nothing to deploy.
2. **The Foundry User role** on that Foundry resource, for your own account.
3. **Sign in** with `az login`. The notebooks are keyless: they use `DefaultAzureCredential`, so there's no API key to copy.
4. **Install** the packages: `pip install -r requirements.txt`.
5. **Settings:** copy `.env.example` to `.env` next to the notebooks and set `MICROSOFT_FOUNDRY_ENDPOINT`. The notebooks work out the Speech address from it.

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
