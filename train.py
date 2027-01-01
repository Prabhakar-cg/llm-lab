"""Train the story model: python train.py configs/5m-5min.toml

Runs from any folder, so a background job can start it as: python llm-lab/train.py llm-lab/configs/5m-full.toml
See stories/train.py for what it writes, and docs/runbooks/train-the-story-model.md for how to use it.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(line_buffering=True)  # each line shows in a job's log at once, not at the end
from stories.train import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
