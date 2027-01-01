---
type: kb
description: Git refuses a commit because a notebook still holds output. Why this repo does that, and the one command that fixes it.
tested: 1 January 2027
tested_on: Ubuntu 24.04 with Python 3.13
checked: 1 January 2027
---

# A notebook is refused when you commit

## Symptom

`git commit` stops and names a notebook:

```text
lesson.ipynb: 1 cell(s) still hold output; run: python3 tools/repo_check.py --clear-notebooks
```

On GitHub, the `checks` job fails with the same message.

## Cause

A notebook file stores everything its cells printed, next to the code. That can include folder names, addresses and data
you didn't mean to publish. This repo is public, so its check refuses notebooks that still hold output or cell numbers.[^check]

## Fix

1. Save and close the notebook, so that your editor doesn't write the output back.
2. Clear the output. Replace `lesson.ipynb` with your file:

    ```sh
    python3 tools/repo_check.py --clear-notebooks lesson.ipynb
    ```

3. Add the file again and commit:

    ```sh
    git add lesson.ipynb
    git commit
    ```

Your code stays as it is. Only the output is removed, and you get it back by running the notebook.

## Prevent it

Clear the output before you run `git add`. If you want to keep a result, [write it up as an experiment](../contribute/index.md#experiment).

Turn the check on in every new copy of the repo, so that it stops you before anything leaves your computer:

```sh
git config core.hooksPath .githooks
```

## Sources

[^check]: The rule is in [`tools/repo_check.py`](https://github.com/Prabhakar-cg/llm-lab/blob/main/tools/repo_check.py). Tested: the
    message and the fix on this page, with a notebook made for it.
