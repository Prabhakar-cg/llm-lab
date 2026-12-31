# llm-lab

train/fine tune models

## Before your first commit

This repo is public, so checks stop secrets, private details, notebook outputs and large files from being committed.
Turn them on once after cloning:

```sh
git config core.hooksPath .githooks
```

If a notebook is refused, clear its outputs with `python3 tools/repo_check.py --clear-notebooks`, then `git add` it again.
Installing [gitleaks](https://github.com/gitleaks/gitleaks) as well lets the check find secrets before they leave your machine.
