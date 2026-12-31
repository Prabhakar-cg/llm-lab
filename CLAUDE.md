# Rules for Claude in this repo

- **This repo is public, and everything pushed is permanent**, on any branch. If you are unsure whether something may
  be published, ask first.
- Never push to `main`. Work on a `claude/*` branch and open a pull request, which the owner merges.
- Never commit secrets, private addresses, host names, personal details, or anything about the machines or network this
  code runs on. Keep that in settings outside the repo.
- Never commit datasets, checkpoints or model weights.
- Clear notebook outputs before every commit: `python3 tools/repo_check.py --clear-notebooks`.
- Workflows use GitHub-hosted runners only, with a read-only token, no secrets, and Actions pinned to a commit SHA.
- Run `git config core.hooksPath .githooks` after cloning, and never skip the hook or weaken a check to get a commit in.
