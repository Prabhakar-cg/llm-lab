"""Make the real numbers behind the animations in the handbook. Plain Python, no packages.

  python3 experiments/next_character/demo.py

Writes docs/data/next-letter.json (what follows every three letters, for the page where you can type) and
docs/data/walks.json (the steps of the two animations). The same text gives the same files every time.
"""
import json
import math
import random
from pathlib import Path

from run import count, load

OUT = Path(__file__).parents[2] / "docs" / "data"
LENGTH = 3  # characters of context that worked best in the experiment
TOP = 5


def shares(seen):
    """The likeliest next characters, each with its share in percent."""
    total = sum(seen.values())
    best = sorted(seen.items(), key=lambda item: (-item[1], item[0]))[:TOP]
    return [[char, round(100 * times / total, 1)] for char, times in best]


def writing(table, text="To be", letters=60, seed=1):
    """Frames for "how a model writes": look back, score, pick, add, repeat."""
    pick = random.Random(seed)

    def choose(text):
        seen = table[text[-LENGTH:]]
        return pick.choices(list(seen), seen.values())[0]

    first = choose(text)
    frames = [
        {"text": text, "look": LENGTH},
        {"text": text, "look": LENGTH, "bars": shares(table[text[-LENGTH:]])},
        {"text": text, "look": LENGTH, "bars": shares(table[text[-LENGTH:]]), "pick": first},
    ]
    text += first
    frames.append({"text": text, "look": LENGTH, "new": 1, "bars": shares(table[text[-LENGTH:]])})
    start = len(text)
    while len(text) < start + letters:
        text += choose(text)
    frames.append({"text": text, "new": letters})
    return frames


def learning(train, test, letter="t", stops=(0, 1, 10, 100, 1000), rate=20.0):
    """Frames for "how a model learns": the smallest trainable model, one letter of context, by gradient descent."""
    chars = sorted(set(train + test))
    ids = {char: i for i, char in enumerate(chars)}
    size = len(chars)

    def pairs(text):
        table = [[0] * size for _ in range(size)]
        for a, b in zip(text, text[1:]):
            table[ids[a]][ids[b]] += 1
        return table, len(text) - 1

    def guess(row):
        top = max(row)
        powers = [math.exp(score - top) for score in row]
        total = sum(powers)
        return [power / total for power in powers]

    def loss(scores, table, total):
        out = 0.0
        for row, times in zip(scores, table):
            out -= sum(n * math.log(p) for n, p in zip(times, guess(row)) if n)
        return round(out / total, 2)

    (seen, total), (unseen, unseen_total) = pairs(train), pairs(test)
    scores = [[0.0] * size for _ in range(size)]
    frames = []
    for step in range(max(stops) + 1):
        if step in stops:
            chances = guess(scores[ids[letter]])
            # always the same letters, the ones that win in the end, so that the bars can be compared
            wanted = [char for char, _ in shares({chars[j]: n for j, n in enumerate(seen[ids[letter]]) if n})]
            frames.append({"text": letter, "look": 1, "step": step, "loss": loss(scores, unseen, unseen_total),
                           "bars": [[char, round(100 * chances[ids[char]], 1)] for char in wanted]})
        for i in range(size):
            row_total = sum(seen[i])
            if row_total:
                chances = guess(scores[i])
                for j in range(size):
                    scores[i][j] += rate * (seen[i][j] - row_total * chances[j]) / total
    return frames


def main():
    text = load()
    cut = int(len(text) * 0.9)
    train, test = text[:cut], text[cut:]
    table = count(train, LENGTH)
    OUT.mkdir(exist_ok=True)

    def save(name, data):
        (OUT / name).write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n",
                                encoding="utf-8", newline="\n")

    save("walks.json", {"writing": writing(table), "learning": learning(train, test)})
    save("next-letter.json", {context: [value for pair in shares(seen) for value in (pair[0], round(pair[1]))]
                              for context, seen in table.items() if sum(seen.values()) >= 5})
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
