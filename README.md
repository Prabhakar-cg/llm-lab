# llm-lab

Learn how language models work by training and fine-tuning them.

**[Read the handbook](https://prabhakar-cg.github.io/llm-lab/)**: explanations, step-by-step runbooks, fixes and experiments.

| Folder | What is in it |
|---|---|
| `docs/` | The handbook's pages. [How to write one](docs/contribute/index.md) |
| `templates/` | The fixed template for each kind of page |
| `notebooks/` | Build and train the story model step by step, in five notebooks |
| `stories/` | The story model's code, which the notebooks and `train.py` use |
| `configs/` | One settings file for each training run |
| `experiments/` | Code behind the experiment pages |
| `tools/` | Checks that run before each commit and on GitHub |

## Before your first commit

This repo is public, so checks stop secrets, private details, notebook outputs and large files from being committed.
Turn them on once after cloning:

```sh
git config core.hooksPath .githooks
```

If a notebook is refused, clear its outputs with `python3 tools/repo_check.py --clear-notebooks`, then `git add` it again.
Installing [gitleaks](https://github.com/gitleaks/gitleaks) as well lets the check find secrets before they leave your machine.
