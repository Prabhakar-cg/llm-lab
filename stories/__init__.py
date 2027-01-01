"""A small language model that writes children's stories, built from scratch in plain PyTorch.

The notebooks in notebooks/ explain every part. The same code runs long trainings as background jobs:

  python prepare.py                       # download the stories and turn them into tokens, once
  python train.py configs/5m-5min.toml    # train; one settings file for each run

The handbook page "Train the story model" walks through it: https://prabhakar-cg.github.io/llm-lab/
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
