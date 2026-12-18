# Contributing

This project welcomes contributions and suggestions. Most contributions require you to agree to a Contributor License Agreement (CLA) declaring that you have the right to, and actually do, grant us the rights to use your contribution. For details, visit [https://cla.microsoft.com](https://cla.microsoft.com/).

When you submit a pull request, a CLA-bot will automatically determine whether you need to provide a CLA and decorate the PR appropriately (e.g., label, comment). Simply follow the instructions provided by the bot. You will only need to do this once across all repositories using our CLA.

This project has adopted the [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/). For more information see the [Code of Conduct FAQ](https://opensource.microsoft.com/codeofconduct/faq/) or contact [opencode@microsoft.com](mailto:opencode@microsoft.com) with any additional questions or comments.

## Writing a sample or workshop

Every notebook in this repo follows one template, so a learner who has run one knows how to run the next. Before you open a pull request:

1. **Make a banner** with the [create-mai-svg-banners](.github/skills/create-mai-svg-banners/SKILL.md) skill. Name the job, not the model version.
2. **Follow the template and tone** in the [mai-notebook-template](.github/skills/mai-notebook-template/SKILL.md) skill: one question per notebook, keyless sign-in, settings in `.env`, plain language, and honest limits.
3. **Normalize and check** your notebooks:

   ```bash
   .venv/bin/python .github/skills/mai-notebook-template/scripts/normalize_notebooks.py samples/<your-sample>
   .venv/bin/python .github/skills/mai-notebook-template/scripts/check_notebooks.py samples/<your-sample>
   ```

   Fix every error before you submit.
