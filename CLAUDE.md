# Rules for Claude in this repo

- **This repo is public, and everything pushed is permanent**, on any branch. If you are unsure whether something may
  be published, ask first.
- Never push to `main`. Work on a `claude/*` branch and open a pull request, which the owner merges.
- Never commit secrets, private addresses, host names, personal details, or anything about the machines or network this
  code runs on. Keep that in settings outside the repo.
- Never commit datasets, checkpoints or model weights.
- Clear notebook outputs before every commit: `python3 tools/repo_check.py --clear-notebooks`.
- Workflows use GitHub-hosted runners only, with a read-only token, no secrets, and Actions pinned to a commit SHA. The one
  exception is the publish job in `.github/workflows/docs.yml`, which may write to GitHub Pages and nothing else.
- Handbook pages in `docs/` follow the templates in `templates/` (`python3 tools/docs_check.py`). Public pages say what a
  reader needs in general terms, never which machines are used here. Set `tested` only after following the page to the end.
- Every claim on a page needs a source that was opened and read, or a measurement made here. Set `checked` only after checking
  every claim again. Numbers that come from code in this repo are made again in `tests/test_handbook_numbers.py`.
- Run `git config core.hooksPath .githooks` after cloning, and never skip the hook or weaken a check to get a commit in.
