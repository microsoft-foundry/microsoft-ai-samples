# Portraits and text

Test MAI-Image-2.7 where image models most often slip: faces, words on a picture, and objects placed where you asked.

> Adapted from the [model-releases](https://aka.ms/model-releases) repository, where these samples first appeared. We keep updating them here to support the latest MAI models.

## Notebook

| Notebook | What you'll learn |
| --- | --- |
| [portraits-and-text.ipynb](portraits-and-text.ipynb) | Portrait prompts · Rendering exact text · Placing objects in a scene · What to check in each |

## Before you begin

**Just reading?** The notebook starts in replay mode: it shows saved results from `examples/`, with no Azure, sign-in or cost.
To make your own, set `DEMO_MODE=live` in `.env` (or in the notebook's mode cell) and follow the steps below.

In live mode the notebook signs in **without a key**, using your Azure sign-in through `DefaultAzureCredential`.

1. Create a [Microsoft Foundry](https://ai.azure.com) project and deploy **MAI-Image-2.7**.
2. Ask for the **Foundry User** role on the project, then sign in: `az login`.
3. Copy `.env.example` to `.env` in this folder and fill in your project endpoint and deployment names.
4. Install the packages once, in the repo's `.venv`: `pip install -r requirements.txt`.

Pictures you make are saved in `output/` next to the notebook, which git ignores. Replay shows yours first, then the ones in `examples/`.

## Models used

| Model | Status | Used for |
| --- | --- | --- |
| [MAI-Image-2.7](https://ai.azure.com/catalog/models/MAI-Image-2.7) | Public preview | Every section |

Both APIs share one pixel budget: each side at least 768 px, and width × height at most 4,194,304 (2048 × 2048).

## References

- [Deploy and use MAI image models in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-mai-image?tabs=python): the generations and edits APIs, sign-in, and rate limits.
- [MAI model pricing](https://aka.ms/MAIModelPricing): today's price per picture.
- [`DefaultAzureCredential`](https://learn.microsoft.com/python/api/azure-identity/azure.identity.defaultazurecredential): how keyless sign-in finds your `az login`.
- [Generate and edit](../mai-image-generate-and-edit/): the basics of the generations and edits APIs.
