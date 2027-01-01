"""How well can you guess the next character by counting alone?

Counts which character follows each short context in a training text, then measures the guesses on
text it has not seen. Plain Python, no packages. The write-up is docs/experiments/next-character.md.

  python3 experiments/next_character/run.py
"""
import hashlib
import math
import random
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

# Tiny Shakespeare, fixed to one commit so that everyone gets the same text
URL = "https://raw.githubusercontent.com/karpathy/char-rnn/6f9487a6fe5b420b7ca9afb0d7c078e37c1d1b4e/data/tinyshakespeare/input.txt"
SHA256 = "86c4e6aa9db7c042ec79f339dcb96d42b0075e16b8fc2e86bf0ca57e2dc565ed"
FILE = Path(__file__).parents[2] / "data" / "tinyshakespeare.txt"
LONGEST = 8  # characters of context
SMOOTH = 0.1  # added to every count, so that nothing is impossible


def load():
    if not FILE.exists():
        FILE.parent.mkdir(exist_ok=True)
        with urllib.request.urlopen(URL, timeout=60) as reply:
            FILE.write_bytes(reply.read())
    data = FILE.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise SystemExit(f"{FILE} is not the expected text. Delete it and run this again.")
    return data.decode()


def count(text, length):
    """For every context of this length: how often each character came next."""
    table = defaultdict(Counter)
    for i in range(length, len(text)):
        table[text[i - length:i]][text[i]] += 1
    return table


def loss(table, text, length, vocab):
    """Average of -ln(probability given to the character that really came next)."""
    total = 0.0
    for i in range(length, len(text)):
        seen = table.get(text[i - length:i], {})
        total -= math.log((seen.get(text[i], 0) + SMOOTH) / (sum(seen.values()) + SMOOTH * vocab))
    return total / (len(text) - length)


def write(table, length, start, size, seed=1):
    pick, out = random.Random(seed), start
    while len(out) < size:
        seen = table.get(out[len(out) - length:])
        if not seen:
            break
        out += pick.choices(list(seen), seen.values())[0]
    return out


def main():
    text = load()
    vocab = len(set(text))
    cut = int(len(text) * 0.9)
    train, test = text[:cut], text[cut:]
    print(f"{len(train):,} training characters, {len(test):,} test characters, {vocab} different characters")
    print(f"guessing blindly: loss {math.log(vocab):.2f}\n")
    print("context  train loss  test loss  contexts stored")
    samples = []
    for length in range(LONGEST + 1):
        table = count(train, length)
        print(f"{length:7}  {loss(table, train, length, vocab):10.2f}  {loss(table, test, length, vocab):9.2f}"
              f"  {len(table):15,}")
        if length in (1, 4):
            samples.append(f"\n--- written with {length} character(s) of context ---\n"
                           + write(table, length, "\nThe king", 200).strip())
    print("\n".join(samples))


if __name__ == "__main__":
    main()
