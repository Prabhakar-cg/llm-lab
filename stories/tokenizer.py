"""Tokens: the pieces of text the model reads and writes.

learn_merges is byte pair encoding written out in plain Python, slow but short, to see how it works.
train does the same with the `tokenizers` library, fast enough for millions of stories.
"""
from collections import Counter
from pathlib import Path

TRAIN_STORIES = 200_000  # stories the tokenizer learns from; more changes little


def learn_merges(text, merges):
    """Byte pair encoding: start from single characters, then join the pair seen most often, again and again.

    Returns the pieces of the text after the merges, and the merges in the order they were learned.
    """
    words = Counter(text.split())
    pieces = {word: list(word) for word in words}
    learned = []
    for _ in range(merges):
        pairs = Counter()
        for word, times in words.items():
            for pair in zip(pieces[word], pieces[word][1:]):
                pairs[pair] += times
        if not pairs:
            break
        best = max(pairs, key=lambda pair: (pairs[pair], pair))  # the most common; ties go to the same one every time
        learned.append((best, pairs[best]))
        for word in words:
            old, new = pieces[word], []
            i = 0
            while i < len(old):
                if i + 1 < len(old) and (old[i], old[i + 1]) == best:
                    new.append(old[i] + old[i + 1])
                    i += 2
                else:
                    new.append(old[i])
                    i += 1
            pieces[word] = new
    return [pieces[word] for word in text.split()], learned


def path(folder, vocab_size):
    return Path(folder) / f"tokenizer-{vocab_size}.json"


def train(folder, vocab_size, stories=TRAIN_STORIES):
    """A byte-level BPE tokenizer learned from the first training stories. Saved next to the data."""
    from tokenizers import Tokenizer, decoders, models, pre_tokenizers, trainers

    from stories.data import END, read_stories, text_path

    out = path(folder, vocab_size)
    if out.exists():
        return Tokenizer.from_file(str(out))
    tokenizer = Tokenizer(models.BPE())
    # Byte-level: any text can be written with the 256 possible bytes, so no character is ever unknown
    tokenizer.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tokenizer.decoder = decoders.ByteLevel()
    trainer = trainers.BpeTrainer(vocab_size=vocab_size, special_tokens=[END], min_frequency=2,
                                  initial_alphabet=pre_tokenizers.ByteLevel.alphabet(), show_progress=False)
    tokenizer.train_from_iterator(read_stories(text_path(folder, "train"), limit=stories), trainer)
    if tokenizer.get_vocab_size() != vocab_size:
        raise SystemExit(f"The stories held only {tokenizer.get_vocab_size():,} tokens, not {vocab_size:,}: "
                         "ask for fewer, or learn from more stories.")
    tokenizer.save(str(out))
    return tokenizer


def load(folder, vocab_size):
    from tokenizers import Tokenizer

    found = path(folder, vocab_size)
    if not found.exists():
        raise SystemExit(f"No tokenizer at {found}. Run: python prepare.py --vocab {vocab_size}")
    return Tokenizer.from_file(str(found))
