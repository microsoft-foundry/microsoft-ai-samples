# Expressive and multilingual speech with MAI voices

Direct the style of a MAI voice, then test it across languages, mixed-language sentences, and long scripts.

> Adapted from the [model-releases](https://aka.ms/model-releases) repository, where these samples first appeared. We keep updating them here to support the latest MAI models.

## Notebooks

| Notebook | The question it answers | What you'll do |
| --- | --- | --- |
| [01-direct-expressive-delivery.ipynb](./01-direct-expressive-delivery.ipynb) | How do you steer the style of a MAI voice? | Make a plain baseline, compare styles and their strength, direct a short scene, and hear it again from the faster Flash model |
| [02-test-multilingual-long-form.ipynb](./02-test-multilingual-long-form.ipynb) | Can one MAI voice narrate long scripts in many languages? | Hear one welcome in five languages, mix two languages in one sentence, and build a long narration from pieces |

Each notebook runs on its own, in one of two modes:

- **Replay** (the default) plays saved audio from one of our runs, in `examples/01/` and `examples/02/`. You don't need Azure: just install the packages and run the cells.
- **Live** calls the MAI voices and saves your audio as MP3 files in `output/01/` and `output/02/`, which Git ignores. Set `DEMO_MODE=live` in `.env`, or `DEMO_MODE = "live"` in the notebook's mode cell.

## Before you begin

Replay mode only needs step 4. For live mode, you need all of these:

1. **A Microsoft Foundry project** in a region that offers MAI voices. Check the [Speech region table](https://learn.microsoft.com/azure/ai-services/speech-service/regions). MAI voices come with the Foundry resource, so there's nothing to deploy.
2. **The Foundry User role** on that Foundry resource, for your own account.
3. **Sign in** with `az login`. The notebooks are keyless: they use `DefaultAzureCredential`, so there's no API key to copy.
4. **Install** the packages: `pip install -r requirements.txt`.
5. **Settings:** copy `.env.example` to `.env` next to the notebooks, set `MICROSOFT_FOUNDRY_ENDPOINT`, and set `DEMO_MODE=live`. The notebooks work out the Speech address from the endpoint.

MAI voices are in public preview, with no service-level agreement, so don't use them for production workloads yet. Speech is billed per character; see [Speech pricing](https://azure.microsoft.com/pricing/details/speech/).

## Models used

| Model | Used for |
| --- | --- |
| [MAI-Voice-2.1](https://ai.azure.com/catalog/models/MAI-Voice-2.1) | Expressive speech, multilingual voices, and long narration (both notebooks) |
| [MAI-Voice-2.1-Flash](https://ai.azure.com/catalog/models/MAI-Voice-2.1-Flash) | The lower-latency comparison in notebook 01 |

A voice is a persona plus a model, such as `en-US-Ethan:MAI-Voice-2.1`. Each persona supports its own list of styles, so check the [voice table](https://learn.microsoft.com/azure/ai-services/speech-service/mai-voices) before you swap one in. Instant voice cloning is a limited-access feature that needs approval and consent safeguards, so it isn't covered here.

## References

- [MAI voices in Azure Speech](https://learn.microsoft.com/azure/ai-services/speech-service/mai-voices): voices, styles, locales, SSML controls, and preview status.
- [MAI-Voice-2.1 at Microsoft AI](https://microsoft.ai/models/mai-voice-2-1/): what the model is for and how it was built.
- [Introducing MAI-Voice-2](https://microsoft.ai/news/mai-voice-2/): the earlier release, with language and code-switching examples.
- [Speech synthesis with the Speech SDK](https://learn.microsoft.com/azure/ai-services/speech-service/get-started-text-to-speech): SDK set-up, audio output, and result handling.
- [Azure Speech SDK samples](https://github.com/Azure-Samples/cognitive-services-speech-sdk): more examples across languages.
- [Speech pricing](https://azure.microsoft.com/pricing/details/speech/): current per-character prices.
