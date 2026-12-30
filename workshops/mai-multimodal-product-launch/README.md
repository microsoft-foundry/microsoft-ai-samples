<img src="./assets/banners/00-set-the-stage.svg" alt="MAI Models · Multimodal Product Launch — One tent, one launch: What can MAI models do for a real product launch? Microsoft AI Samples" width="100%" />

---

# Multimodal Multi-model Product Launch with MAI Models

> **What can Microsoft AI (MAI) models do for a real product launch — and which model fits each job?**

**Contoso Outdoors** is a fictitious retailer of camping gear that is currently relaunching its **TrailMaster X4** tent. In this hands-on workshop, you'll reimagine their website and build out the whole launch kit using Microsoft AI (MAI) models on Microsoft Foundry, using Github Copilot for coding assistance. Here's what we'll do:

- Create posters and ads with **MAI-Image**
- Create a radio spot with **MAI-Voice**
- Check transcripts with **MAI-Transcribe**
- Build a new storefront with a **MAI-Code-** model
- Create a launch film using MAI images with a video model from **fal**
- Get a go/no-go check of everything the kit says with **Microsoft Decision 1.1**.

The workshop is structured as a set of notebooks - each focused on showcasing a specific model capability and answering the typical questions a customer or developer might have in that context. When a model is available in _standard_ and _Flash_ versions, we try both and identify patterns to help us decide when to use each effectively.


## The notebooks

| # | Notebook | The question | Models |
| --- | --- | --- | --- |
| 00 | [Set the stage](./00-set-the-stage.ipynb) | What can MAI models do for a real product launch? | None. The story, the launch kit, and how to use this workshop |
| 01 | [Build the launch kit](./01-build-launch-kit.ipynb) | How can MAI-Image-2.7 models support a real product launch? | MAI-Image-2.7, MAI-Image-2.7-Flash |
| 02 | [Give it a voice](./02-give-it-a-voice.ipynb) | How can MAI Voice 2.1 models give a launch its voice? | MAI Voice 2.1, MAI Voice 2.1 Flash |
| 03 | [Hear your customers](./03-hear-your-customers.ipynb) | How can MAI Transcribe 2.5 turn launch audio into answers? | MAI Transcribe 2.5 |
| 04 | [Refresh the storefront](./04-refresh-the-storefront.ipynb) | Can a coding model turn our napkin sketch into a website? | The latest MAI Code Flash model in GitHub Copilot (MAI Code 2 Flash in December 2026) |
| 05 | [Make the launch film](./05-launch-video-campaign.ipynb) | Can our launch pictures, a voice and captions become a 10-second teaser? | LTX 2.5 Fast (fal) with MAI-Image-2.7, MAI Voice 2.1 and MAI Transcribe 2.5 |
| 06 | [Ready for launch?](./06-ready-for-launch.ipynb) | Before launch, how do we check everything we made, fast and cheaply, with a person on the doubtful ones? | Microsoft Decision 1.1, compared with a chat model (gpt-6.2-sol) on latency and tokens |
| 99 | [Learner guide](./99-learner-guide.ipynb) | How do I build multi-model, multimodal AI? | **Vision:** MAI-Image-2.7 and 2.7-Flash · **Speech:** MAI Voice 2.1, MAI Transcribe 2.5 and MAI Transcribe 2 Streaming · **Video:** LTX 2.5 Fast from fal · **Decisions:** Microsoft Decision 1.1 · **Code:** MAI Code 2 in GitHub Copilot. Annotated requests, settings, prompting guides and a debugging playbook. Runs without Azure |

Each notebook is self-contained, but together they create a cohesive narrative for an enterprise retail scenario. The images from _01_ become a radio ad in _02_, which gets checked with transcription in _03_. We make all these available in a new launch page in _04_ then combine them into a captioned launch film in _05_ - and check every claim in our launch kit in _06_ before we ship.

**The Learner Guide** in _99_ is a developer manual that helps you understand what happened behind the scenes by walking through the various exercises using our _replay_ examples from a previous run. Review it before or after a workshop run, to build your intuition.

<br/>

## Getting Started

The repository is configured with a **dev container** which can be activated in the cloud (with GitHub Codespaces) or on a local device (with Docker Desktop). **We recommend using GitHub Codespaces** for the fastest start.

- [Fork the repo](https://github.com/microsoft-foundry/microsoft-ai-samples/fork) to your GitHub profile
- Create codespace on main - from your forked repo
- Wait for the codespace to load in browser - you should see a VS Code session
- Wait for the VS Code session to be active - you should see a terminal prompt

This gives you a pre-configured container with all dependencies pre-installed and a `.venv` environment that you can use as the default kernel selection in notebooks.

> **Using your own machine** (alternative) <br/>
> If you want to setup the environment manually, you will need to install the dependencies and configure your environment yourself using these steps:
>  - First, make sure you have Python 3.11+ and Node.js (latest) available locally
>  - Then, run the following commands from the repo root
> 
>   ```bash
>   python3 -m venv .venv
>   .venv/bin/python -m pip install -r workshops/mai-multimodal-product-launch/requirements.txt
>   ```

<br/>

## Replay now, Run live later

Notebooks _01, 02, 03, 05 and 06_ show **pre-run** results that are associated with our `DEMO_MODE=replay` state. You can clear the notebooks and re-run them anytime with this flag, to get reproducible results from saved example state. This is great for doing demos or for getting a sense for how the code works without having access to Azure subscriptions or live model deployments.

Each notebook header shows two times:

- **Review time** - how long it takes to read through the saved results.
- **Run time** - how long a fresh live run takes, including rate-limit waits.

The individual cells should show time taken for that specific cell to execute based on stored results in examples.

<br/>

## Run it live

You can also choose to run the notebooks against live model deployments to get real-time outputs from your own project. Just follow the steps below - and note that live runs will require an active Azure subscription and have real costs based on the model pricing and tokens used in your specific run.

1. **Sign in.** Authenticate with Azure from your local terminal.

   ```
   az login --use-device-code
   ```

2. **Deploy.**  Run setup scripts to deploy resources.

   ```
   cd workshops/mai-multimodal-product-launch
   bash infra/setup.sh
   ```
3. Follow instructions to complete setup
   - It checks if your `.env` already specifies existing infra (`FOUNDRY_ACCOUNT_NAME` and `AZURE_RESOURCE_GROUP`). If so, it will reuse that (no new resource created).
   - If the `.env` is not setup, it will list existing resources found in your subscription and give you the option to pick one to reuse.
   - If nothing is selected, it will create a new resource and project and deploy all required models, also assigning required roles for access.
   - By the end of the run, you should have a `.env` that specifies the resource group, foundry project, model deployments and other configuration information.
   - Note: we only need to deploy image models, decision models and video models. The voice and transcription models come with the Foundry resource by default.

4. **Switch to live.** by updating state to use `DEMO_MODE=live`.
   - **Set per notebook** Update this in the "Before you start" section within each notebook.
   - **Set across notebooks** Add `DEMO_MODE=live` to `.env` to set this as default for all notebooks. The mode cell will override this if it has a different value.
5. **Run the cells in order** with **Shift + Enter**. This lets you understand what each cell does and process the outcomes in a way that builds intuition.
5. **Clean up** when you're finished! Delete the resources to avoid unexpected costs.

   ```
   bash infra/teardown.sh
   ```

<br/>

> **Setup Help:** Use the guidance in this section if you are running the setup script. 

| Setting | Default | Change it with |
| --- | --- | --- |
| Region | `eastus` | `AZURE_LOCATION=<region> bash infra/setup.sh` |
| Resource group | `rg-mai-multimodal-product-launch` | `AZURE_RESOURCE_GROUP=<name> bash infra/setup.sh` |
| Use an existing Foundry resource, create nothing | Asks | Pick it from the list, or set `FOUNDRY_ACCOUNT_NAME` and `AZURE_RESOURCE_GROUP` in `.env` or your shell |

> ♻️ **Already have a Foundry resource?** When you pick it, or `FOUNDRY_ACCOUNT_NAME` is set, `setup.sh` creates nothing. It checks that the `MAI-Image-2.7` and `MAI-Image-2.7-Flash` deployments exist (set `MODEL_IMAGE_HERO` and `MODEL_IMAGE_BULK` if yours have other names) and writes `.env`. Don't run `teardown.sh` on a shared resource group: it deletes the whole group.

> 🌎 **Region:** `eastus` offers every MAI model this workshop uses: image, voice and transcription. Other regions may lack some of them. For example, `westus` has no MAI voices, and `westus3` has no MAI image models. See [Speech regions](https://learn.microsoft.com/azure/ai-services/speech-service/regions) and the Foundry model catalog.

> **Other dependencies**. 

- **Notebook 04** -  builds a website, so running it live also needs **Node.js** and npm, plus GitHub Copilot in VS Code. 
- **Notebook 05** - needs a **fal video model** deployment, such as LTX 2.5 Fast, named in `.env` as `MODEL_VIDEO` (deploy it in the Foundry portal; `setup.sh` finds it), and **FFmpeg**, which the dev container includes. 
- **Notebook 06** -  needs a **Microsoft-Decision-1.1** deployment, named in `.env` as `MODEL_DECISION` (default `Decision-1.1`: deployment names can't contain "Microsoft"), and, for its latency comparison, a chat model deployment named as `MODEL_CHAT` (default `gpt-6.2-sol`; leave it empty to skip the comparison). 
- The readiness check in notebook 00 tells you what's missing.

> **Outputs**

- Your pictures, audio and site files are saved under `output/`, which Git ignores. 
- Replay mode shows yours first, then ours from `examples/`.

> **Refresh replay examples from your outputs** (for maintainers): 

- Run a notebook live
- Then `python infra/promote_examples.py 01` copies `output/01/` into `examples/01/`, with pictures as WebP and transparency kept. 
- Re-run the notebook in replay mode, with `.env` moved aside so no resource names are saved, and commit `examples/` and the notebook together.

<br/>

## Teach it: walkthrough decks

Running this as an instructor-led workshop, or recording a short video? Each notebook can have a **walkthrough deck**: slides built from the notebook's own cells and saved results, one section at a time, with **speaker notes** for about 5 minutes of talk. Nothing runs during the talk, so there are no spinners or rate limits on screen, and you don't need Azure.

| Notebook | Deck | Speaker notes | Talk |
| --- | --- | --- | --- |
| 00 · Set the stage | [00-set-the-stage.html](./assets/walkthroughs/00-set-the-stage.html) | [00-set-the-stage.yaml](./assets/walkthroughs/00-set-the-stage.yaml) | about 3 minutes |
| 01 · Build the launch kit | [01-build-launch-kit.html](./assets/walkthroughs/01-build-launch-kit.html) | [01-build-launch-kit.yaml](./assets/walkthroughs/01-build-launch-kit.yaml) | about 5 minutes |
| 02 · Give it a voice | [02-give-it-a-voice.html](./assets/walkthroughs/02-give-it-a-voice.html) | [02-give-it-a-voice.yaml](./assets/walkthroughs/02-give-it-a-voice.yaml) | about 5 minutes |
| 03 · Hear your customers | [03-hear-your-customers.html](./assets/walkthroughs/03-hear-your-customers.html) | [03-hear-your-customers.yaml](./assets/walkthroughs/03-hear-your-customers.yaml) | about 5 minutes |
| 05 · Make the launch film | [05-launch-video-campaign.html](./assets/walkthroughs/05-launch-video-campaign.html) | [05-launch-video-campaign.yaml](./assets/walkthroughs/05-launch-video-campaign.yaml) | about 5 minutes |
| 06 · Ready for launch? | [06-ready-for-launch.html](./assets/walkthroughs/06-ready-for-launch.html) | [06-ready-for-launch.yaml](./assets/walkthroughs/06-ready-for-launch.yaml) | about 5 minutes |

04 has no deck yet: its steps happen in GitHub Copilot, and we're rethinking how to show them.

**Present a deck:**

1. You must be running in a devcontainer or virtual environment with Python enabled.
1. **Serve the repository,** so the deck can load its banners, cards and the shared product pictures in `data/`. From the repo root:

   ```bash
   python -m http.server 8000
   ```
1. **Open the deck** in Chrome or Edge, for example http://localhost:8000/workshops/mai-multimodal-product-launch/assets/walkthroughs/05-launch-video-campaign.html. In Codespaces, open port 8000 from the **Ports** tab. The deck loads reveal.js from the web, so you need an internet connection.
1. **Turn on speaker notes:** press **S** and allow the pop-up. The speaker view shows the current slide, the next one, your notes and a timer. Keep it on your screen, and share or record the slides window.
1. **Present.** **→** or **Space** moves on. On code slides, the code shows first and its output appears on the next press. **F** goes full screen, **Esc** shows every slide, and **B** blanks the screen.

Every deck opens with a title slide and closes with a thank-you slide, with a QR code to this repository and what to open next.

> **Change what you say,** or **add a deck for another notebook,** 

- First. edit the YAML file: each slide lists the cells to show and the notes to read. 
- Then rebuild:
   ```bash
   .venv/bin/python .github/skills/notebook-walkthrough/scripts/build_deck.py workshops/mai-multimodal-product-launch/assets/walkthroughs/05-launch-video-campaign.yaml
   ```
- Rebuild after a notebook changes, too, so the deck shows its latest saved results. 

The build also checks the notes: cells that no longer exist, sections the deck skips, and whether the talk fits in 5 minutes. See the [notebook-walkthrough skill](../../.github/skills/notebook-walkthrough/SKILL.md) for every option.

<br/>

## Usage Notes (Dec 2026)

| Note | What it means for you |
| --- | --- |
| **Release status varies** | MAI-Image-2.7 and Flash are in public preview in Foundry. MAI Voice 2.1 and Flash are in preview, and the MAI-Code Flash model in Copilot may be too. Check the model cards before production promises |
| **Every run is different** | Your pictures and audio won't match ours. Judge them with each section's checklist, not by matching ours |
| **Text and speech are English-first** | Have a native speaker check other languages |
| **One model isn't from Microsoft** | The video model in 05 is served by fal, outside Microsoft, under [fal's terms](https://fal.ai/legal). Microsoft's product terms and data protection addendum don't cover that part. Send only pictures you're allowed to share |
| **Speed claims are Microsoft's** | Microsoft says Decision 1.1 is *"50x faster and 79x cheaper than GPT-6.1 Sol"*, on its own tasks. Notebook 06 measures one small run of its own against a different chat model; treat that as a demo, not a benchmark |
| **A decision model judges, a person decides** | Decision 1.1 returns labels and probabilities, not reasons. 06 sends the doubtful answers to a person, and shouldn't be the only check on anything that matters |
| **You pay per use** | Per picture, per character spoken, per hour transcribed, per second of video and per token. See [MAI pricing](https://aka.ms/MAIModelPricing) and [Speech pricing](https://aka.ms/SpeechPricing) |

<br/>

## Folder Structure

| Path | What it is |
| --- | --- |
| `00-…ipynb` to `06-…ipynb` | The notebooks |
| `requirements.txt` | The Python packages these notebooks need |
| `.env.example` | Every setting the notebooks read. `infra/setup.sh` creates `.env` from it |
| `infra/` | `main.bicep`, `setup.sh` and `teardown.sh`: everything Azure needs for this workshop |
| `assets/` | Banners, section cards, the napkin sketches, and `walkthroughs/`: presenter decks and their speaker notes |
| `examples/` | Saved results from our runs, used in replay mode |
| `output/` | Your own results from live runs. Git ignores it |

The product catalog (manuals, photos and prices) lives in the shared [Contoso Retail dataset](../../data/contoso-retail/README.md), so other samples can reuse it. Contoso Outdoors is a made-up company; its product data comes from [Azure-Samples/contoso-web](https://github.com/Azure-Samples/contoso-web) (MIT).
