"""The TinyStories stories: download them, read them, and store them as tokens.

The files are fixed to one version of the dataset and checked by their SHA-256, so everyone trains on the same text.
"""
import hashlib
import json
import time
import urllib.request
from pathlib import Path

import numpy as np
import torch

REPO = "https://huggingface.co/datasets/roneneldan/TinyStories"
REVISION = "f54c09fd23315a6f9c86f9dc80f725de7d8f9c64"  # the dataset's version on 1 January 2027
# The second version, written by GPT-4 only. The authors kept their own "valid" file aside, and so do we.
FILES = {
    "train": ("TinyStoriesV2-GPT4-train.txt", 2_227_753_162,
              "6418d412de72888f52b5142c761ac21a582f7d1166f0bfbdb5f03ccfdec90443"),
    "valid": ("TinyStoriesV2-GPT4-valid.txt", 22_502_601,
              "6874bae9a4c1a4e7edcf0e53b86c17817e9cf881fc75ff2368da457b80c0585d"),
}
END = "<|endoftext|>"  # what separates two stories in the files, and the token that ends each story
CHUNK = 1 << 20


def text_path(folder, split):
    return Path(folder) / FILES[split][0]


def tokens_path(folder, split, vocab_size):
    return Path(folder) / f"{split}-{vocab_size}.tokens"


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        while block := file.read(16 * CHUNK):
            digest.update(block)
    return digest.hexdigest()


def download(folder, split):
    """Download one file, or finish an interrupted download. Does nothing if the right file is already there."""
    name, size, expected = FILES[split]
    path = text_path(folder, split)
    if path.exists() and path.stat().st_size == size:
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(".part")
    have = part.stat().st_size if part.exists() else 0
    request = urllib.request.Request(f"{REPO}/resolve/{REVISION}/{name}", headers={"Range": f"bytes={have}-"})
    shown = time.monotonic()
    with urllib.request.urlopen(request, timeout=60) as reply, open(part, "ab" if reply.status == 206 else "wb") as out:
        have = have if reply.status == 206 else 0
        while block := reply.read(CHUNK):
            out.write(block)
            have += len(block)
            if time.monotonic() - shown > 10:
                print(f"{name}: {have / 1e6:,.0f} of {size / 1e6:,.0f} MB")
                shown = time.monotonic()
    if sha256(part) != expected:
        part.unlink()
        raise SystemExit(f"{name} is not the expected file, so it was deleted. Run this again.")
    part.rename(path)
    print(f"{name}: done, {size / 1e6:,.0f} MB")
    return path


def read_stories(path, limit=None):
    """One story at a time, without the separators and the spaces around them. Reads the file in parts."""
    count, rest = 0, ""
    with open(path, encoding="utf-8", errors="replace") as file:
        while block := file.read(CHUNK):
            *done, rest = (rest + block).split(END)
            for story in done:
                if story := story.strip():
                    yield story
                    count += 1
                    if limit and count >= limit:
                        return
    if rest := rest.strip():
        yield rest


def encode(folder, split, tokenizer, batch=2000):
    """Turn every story into tokens, each story followed by the end token, and store them as one long list.

    Each token is stored in 2 bytes (uint16), so the list can be read straight from the disk without loading it.
    """
    vocab_size = tokenizer.get_vocab_size()
    out = tokens_path(folder, split, vocab_size)
    if out.exists() and out.with_suffix(".json").exists():
        return out
    end = tokenizer.token_to_id(END)
    part, stories, total, started = out.with_suffix(".part"), 0, 0, time.monotonic()
    with open(part, "wb") as file:
        pending = []

        def flush():
            nonlocal stories, total
            for encoding in tokenizer.encode_batch(pending):
                ids = np.array(encoding.ids + [end], dtype=np.uint16)
                file.write(ids.tobytes())
                total += len(ids)
            stories += len(pending)
            pending.clear()

        for story in read_stories(text_path(folder, split)):
            pending.append(story)
            if len(pending) == batch:
                flush()
                if stories % (batch * 100) == 0:
                    print(f"{split}: {stories:,} stories, {total:,} tokens, {time.monotonic() - started:,.0f} s")
        flush()
    part.rename(out)
    facts = {"stories": stories, "tokens": total, "vocab_size": vocab_size, "seconds": round(time.monotonic() - started)}
    out.with_suffix(".json").write_text(json.dumps(facts, indent=1) + "\n", encoding="utf-8")
    print(f"{split}: {stories:,} stories, {total:,} tokens")
    return out


def load_tokens(folder, split, vocab_size):
    """The stored tokens, read from the disk when they are used, so 1 GB of them doesn't fill the memory."""
    return np.memmap(tokens_path(folder, split, vocab_size), dtype=np.uint16, mode="r")


def batch(tokens, batch_size, context, generator):
    """Random pieces of text: x is what the model reads, y is the same text one token later, which it must guess."""
    starts = torch.randint(len(tokens) - context - 1, (batch_size,), generator=generator).tolist()
    rows = torch.from_numpy(np.stack([tokens[start:start + context + 1] for start in starts]).astype(np.int64))
    return rows[:, :-1], rows[:, 1:]
