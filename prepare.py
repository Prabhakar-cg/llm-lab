"""Get the stories ready for training, once: download, learn a tokenizer, turn every story into tokens.

  python prepare.py              # for the 5M model: a vocabulary of 4,096 tokens
  python prepare.py --vocab 2048 # another vocabulary, for an experiment

Downloads 2.2 GB, and needs about 4 GB of disk space in all. Safe to run again: it skips what is done, and finishes an
interrupted download.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(line_buffering=True)  # each line shows in a job's log at once, not at the end
from stories import data, tokenizer  # noqa: E402
from stories.settings import Settings  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--vocab", type=int, default=Settings.vocab_size, help="tokens in the vocabulary")
    args = parser.parse_args()
    folder = Settings().data_path
    for split in ("valid", "train"):
        data.download(folder, split)
    print("learning the tokenizer")
    tokens = tokenizer.train(folder, args.vocab)
    for split in ("valid", "train"):
        data.encode(folder, split, tokens)
    print(f"ready: {folder}")


if __name__ == "__main__":
    main()
