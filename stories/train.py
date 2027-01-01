"""Train the story model with the settings of one run. Goes on from the newest checkpoint after a stop or a crash.

  python train.py configs/5m-5min.toml

Writes everything into runs/<name>/: checkpoint.pt, model.pt at the end, metrics.jsonl, stories-<step>.txt and
the TensorBoard log.
"""
import json
import math
import os
import signal
import sys
import time
from contextlib import nullcontext
from dataclasses import replace
from pathlib import Path

import torch

from stories import data, settings as settings_file, tokenizer as tokens
from stories.model import StoryModel, count

OPENINGS = Path(__file__).with_name("openings.txt")
SEPARATOR = "\n\n---\n\n"  # between two stories in stories-<step>.txt
STOPPED = 143  # the exit code after a stop signal (128 + 15): a restart goes on, a finished run doesn't


def device_and_precision(settings):
    if torch.cuda.is_available():
        bf16 = settings.precision == "bf16" and torch.cuda.is_bf16_supported()
        return "cuda", torch.autocast("cuda", dtype=torch.bfloat16) if bf16 else nullcontext()
    return "cpu", nullcontext()  # 16-bit on the processor is slower, not faster


def learning_rate(settings, step):
    """Warm up in a straight line, then fall along half a cosine wave to the lowest rate."""
    if step < settings.warmup_steps:
        return settings.learning_rate * (step + 1) / settings.warmup_steps
    done = (step - settings.warmup_steps) / max(1, settings.steps - settings.warmup_steps)
    low = settings.min_learning_rate
    return low + (settings.learning_rate - low) * 0.5 * (1 + math.cos(math.pi * min(1.0, done)))


def optimizer_for(model, settings, device):
    """AdamW. Weight decay only for the matrices and tables, not for the LayerNorm scales."""
    matrices = [p for p in model.parameters() if p.dim() >= 2]
    scales = [p for p in model.parameters() if p.dim() < 2]
    groups = [{"params": matrices, "weight_decay": settings.weight_decay}, {"params": scales, "weight_decay": 0.0}]
    return torch.optim.AdamW(groups, lr=settings.learning_rate, betas=(0.9, 0.95), fused=device == "cuda")


def batch_generator(settings, step):
    """The batch of each step depends only on the seed and the step, so a run that goes on sees what it would have."""
    return torch.Generator().manual_seed(settings.seed * 1_000_003 + step)


@torch.no_grad()
def evaluate(model, tokens_by_split, settings, device, precision):
    """The average loss on the same pieces of text each time: on training text, and on stories it never trains on."""
    model.eval()
    losses = {}
    for split, tokens_ in tokens_by_split.items():
        generator = torch.Generator().manual_seed(settings.seed + 7)
        total = 0.0
        for _ in range(settings.eval_batches):
            x, y = data.batch(tokens_, settings.batch_size, settings.context, generator)
            with precision:
                total += model(x.to(device), y.to(device))[1].item()
        losses[split] = total / settings.eval_batches
    model.train()
    return losses


@torch.no_grad()
def write_stories(model, tokenizer, settings, device):
    """One story from each of the 10 openings, with the same random choices each time."""
    model.eval()
    end = tokenizer.token_to_id(data.END)
    generator = torch.Generator(device=device).manual_seed(settings.seed)
    stories = []
    for opening in OPENINGS.read_text(encoding="utf-8").splitlines():
        ids = torch.tensor([tokenizer.encode(opening).ids], device=device)
        out = model.write(ids, settings.story_tokens, settings.temperature, settings.top_k, end, generator)
        stories.append(tokenizer.decode([t for t in out[0].tolist() if t != end]))
    model.train()
    return stories


def save(path, content):
    """Write to a temporary file first, so that a power cut never leaves half a checkpoint."""
    part = path.with_suffix(".part")
    torch.save(content, part)
    os.replace(part, path)


class Log:
    """One JSON line per entry in metrics.jsonl, and the same in TensorBoard if it is installed."""

    def __init__(self, folder, quiet=False):
        self.file = open(folder / "metrics.jsonl", "a", encoding="utf-8")
        self.quiet = quiet
        try:
            from torch.utils.tensorboard import SummaryWriter
            self.board = SummaryWriter(str(folder))
        except ImportError:
            self.board = None

    def numbers(self, step, **values):
        self.file.write(json.dumps({"step": step, **values}) + "\n")
        self.file.flush()
        if self.board:
            for name, value in values.items():
                self.board.add_scalar(name, value, step)

    def text(self, step, name, value):
        if self.board:
            self.board.add_text(name, value, step)

    def say(self, line):
        if not self.quiet:
            print(line, flush=True)

    def close(self):
        if self.file.closed:
            return
        self.file.close()
        if self.board:
            self.board.close()


def train(settings, quiet=False):
    """Train one run to the end, or until the time limit or a stop signal. Returns what happened, as a dict."""
    folder = settings.run_dir
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / "model.pt").exists():
        print(f"{settings.name} is finished already. To train it again, delete {folder}")
        return json.loads((folder / "result.json").read_text(encoding="utf-8"))

    torch.manual_seed(settings.seed)
    device, precision = device_and_precision(settings)
    tokenizer = tokens.load(settings.data_path, settings.vocab_size)
    tokens_by_split = {split: data.load_tokens(settings.data_path, split, settings.vocab_size)
                       for split in ("train", "valid")}
    model = StoryModel.from_settings(settings).to(device)
    optimizer = optimizer_for(model, settings, device)

    step, seconds = 0, 0.0
    checkpoint = folder / "checkpoint.pt"
    if checkpoint.exists():
        saved = torch.load(checkpoint, map_location=device, weights_only=True)
        if saved["settings"] != settings.as_dict():
            raise SystemExit(f"{checkpoint} was made with other settings. Give this run another name, or delete it.")
        model.load_state_dict(saved["model"])
        optimizer.load_state_dict(saved["optimizer"])
        step, seconds = saved["step"], saved["seconds"]
    (folder / "settings.json").write_text(json.dumps(settings.as_dict(), indent=1) + "\n", encoding="utf-8")

    log = Log(folder, quiet)
    parameters = count(model)["total"]
    log.say(f"{settings.name}: {parameters:,} parameters on {device}, " +
            (f"going on from step {step:,}" if step else f"{settings.steps:,} steps"))

    stop = []
    before = signal.signal(signal.SIGTERM, lambda *_: stop.append("stop signal"))
    try:
        return _loop(settings, folder, device, precision, tokenizer, tokens_by_split, model, optimizer, step, seconds,
                     log, parameters, stop)
    finally:
        signal.signal(signal.SIGTERM, before)
        log.close()


def _loop(settings, folder, device, precision, tokenizer, tokens_by_split, model, optimizer, step, seconds, log,
          parameters, stop):
    checkpoint = folder / "checkpoint.pt"

    def keep():
        save(checkpoint, {"model": model.state_dict(), "optimizer": optimizer.state_dict(), "step": step,
                          "seconds": seconds, "settings": settings.as_dict()})

    def check_and_write():
        losses = evaluate(model, tokens_by_split, settings, device, precision)
        log.numbers(step, train_check=losses["train"], valid=losses["valid"])
        log.say(f"step {step:>6,}: loss {losses['train']:.3f} on training text, {losses['valid']:.3f} on unseen stories")
        return losses

    model.train()
    started, tokens_per_step, losses = time.monotonic() - seconds, settings.batch_size * settings.context, None
    window = time.monotonic()
    while step < settings.steps and not stop:
        rate = learning_rate(settings, step)
        for group in optimizer.param_groups:
            group["lr"] = rate
        x, y = data.batch(tokens_by_split["train"], settings.batch_size, settings.context,
                          batch_generator(settings, step))
        x, y = x.to(device, non_blocking=True), y.to(device, non_blocking=True)

        with precision:
            _, loss = model(x, y)              # 1. guess, and measure how wrong
        optimizer.zero_grad(set_to_none=True)  # 2. forget the last step's gradients
        loss.backward()                        # 3. work out which way each parameter should move
        norm = torch.nn.utils.clip_grad_norm_(model.parameters(), settings.grad_clip)
        optimizer.step()                       # 4. move them a little
        step += 1
        seconds = time.monotonic() - started

        if step % settings.log_every == 0 or step == 1:
            speed = tokens_per_step * (settings.log_every if step > 1 else 1) / max(1e-9, time.monotonic() - window)
            window = time.monotonic()
            log.numbers(step, loss=loss.item(), learning_rate=rate, grad_norm=norm.item(), tokens_per_second=speed)
        if step % settings.eval_every == 0:
            losses = check_and_write()
        if step % settings.sample_every == 0:
            stories = write_stories(model, tokenizer, settings, device)
            (folder / f"stories-{step}.txt").write_text(SEPARATOR.join(stories) + "\n", encoding="utf-8")
            log.text(step, "stories", SEPARATOR.join(stories))
        if step % settings.checkpoint_every == 0:
            keep()
        if settings.max_minutes and seconds > 60 * settings.max_minutes:
            stop.append("time limit")

    keep()
    if stop and stop[0] == "stop signal":  # the job system gives 60 seconds: save, and leave the checks for the next start
        log.say(f"stopped at step {step:,}; the checkpoint is saved, and the next start goes on from it")
        sys.exit(STOPPED)
    if step % settings.eval_every:
        losses = check_and_write()
    stories = write_stories(model, tokenizer, settings, device)
    (folder / f"stories-{step}.txt").write_text(SEPARATOR.join(stories) + "\n", encoding="utf-8")
    speed = step * tokens_per_step / max(1e-9, seconds)
    result = {"name": settings.name, "parameters": parameters, "device": device, "steps": step, "minutes": seconds / 60,
              "tokens_per_second": speed, "train_loss": losses["train"], "valid_loss": losses["valid"],
              "stopped_by": stop[0] if stop else None}
    log.say(f"{step:,} steps in {seconds / 60:.1f} minutes, {speed:,.0f} tokens a second")
    if stop:
        full = settings.steps * tokens_per_step / speed / 3600
        log.say(f"stopped by the time limit; all {settings.steps:,} steps would take about {full:.1f} hours at this speed")
    save(folder / "model.pt", {"model": model.state_dict(), "settings": settings.as_dict()})
    (folder / "result.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    return result


def load_model(run, device="cpu"):
    """A trained model and its settings, from runs/<name>/model.pt, or from the newest checkpoint if it isn't done."""
    folder = run if isinstance(run, Path) else settings_file.Settings().run_dir.parent / run
    path = folder / "model.pt" if (folder / "model.pt").exists() else folder / "checkpoint.pt"
    saved = torch.load(path, map_location=device, weights_only=True)
    settings = replace(settings_file.Settings(), **saved["settings"])
    model = StoryModel.from_settings(settings).to(device)
    model.load_state_dict(saved["model"])
    return model.eval(), settings


def main(args):
    if len(args) != 1:
        print(__doc__)
        return 2
    train(settings_file.load(args[0]))
    return 0
