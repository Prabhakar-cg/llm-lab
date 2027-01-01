"""The settings of one run. Each run has its own file in configs/, and anything it leaves out keeps the value below.

The values below are the 5M model: 5,114,624 parameters (docs/learn/five-million-numbers.md).
"""
import tomllib
from dataclasses import asdict, dataclass, fields, replace
from pathlib import Path

from stories import ROOT


@dataclass(frozen=True)
class Settings:
    name: str = "unnamed"            # the run's folder under runs/; the file name of its settings by default

    # The model
    vocab_size: int = 4096           # how many different tokens the tokenizer makes
    width: int = 256                 # numbers that describe one token inside the model
    layers: int = 5                  # blocks of attention + MLP
    heads: int = 8                   # attention heads in each layer; width must divide by it
    context: int = 512               # tokens the model sees at once
    attention: str = "by-hand"       # "by-hand": our own code; "fast": PyTorch's, same result, faster on a card

    # The training
    batch_size: int = 64             # pieces of text in one step
    steps: int = 20_000              # steps in the whole run
    learning_rate: float = 1e-3      # the largest step size, reached after the warm-up
    min_learning_rate: float = 1e-4  # the step size at the end
    warmup_steps: int = 500          # steps in which the step size grows from 0
    weight_decay: float = 0.1        # how strongly AdamW pulls weights back towards 0
    grad_clip: float = 1.0           # the longest a step's gradient may be
    precision: str = "bf16"          # "bf16": 16-bit for most arithmetic on a card that supports it; "fp32": 32-bit always
    seed: int = 1337                 # the same seed gives the same model and the same stories
    max_minutes: float = 0           # stop early after this time, 0 for no limit

    # What to write down
    log_every: int = 10              # steps between lines in the log
    eval_every: int = 500            # steps between checks on stories the model never trains on
    eval_batches: int = 20           # batches in each check
    sample_every: int = 2000         # steps between stories from the 10 openings
    checkpoint_every: int = 500      # steps between checkpoints
    temperature: float = 0.8         # in the sample stories: below 1 safer, above 1 wilder
    top_k: int = 40                  # in the sample stories: pick only from the best k tokens
    story_tokens: int = 200          # the longest sample story, in tokens

    # Where things are; relative to the repo
    data_dir: str = "data/tinystories"
    runs_dir: str = "runs"

    @property
    def run_dir(self) -> Path:
        return ROOT / self.runs_dir / self.name

    @property
    def data_path(self) -> Path:
        return ROOT / self.data_dir

    def check(self):
        problems = []
        if self.width % self.heads:
            problems.append(f"width {self.width} doesn't divide by heads {self.heads}")
        if self.attention not in ("by-hand", "fast"):
            problems.append('attention is "by-hand" or "fast"')
        if self.precision not in ("bf16", "fp32"):
            problems.append('precision is "bf16" or "fp32"')
        if self.vocab_size > 65_536:
            problems.append("vocab_size: tokens are stored in 16 bits, so at most 65,536")
        if not 0 <= self.warmup_steps < self.steps:
            problems.append("warmup_steps must be less than steps")
        if problems:
            raise ValueError("; ".join(problems))
        return self

    def as_dict(self):
        return asdict(self)


def load(path, **changes) -> Settings:
    """Read a settings file. Changes given here win, which is handy in a notebook: load(path, steps=100)."""
    path = Path(path)
    if not path.is_absolute() and not path.exists():
        path = ROOT / path
    with open(path, "rb") as file:
        values = tomllib.load(file)
    known = {field.name for field in fields(Settings)}
    unknown = sorted(set(values) - known) + sorted(set(changes) - known)
    if unknown:
        raise ValueError(f"{path.name}: unknown settings: {', '.join(unknown)}")
    values.setdefault("name", path.stem)
    return replace(Settings(**values), **changes).check()
