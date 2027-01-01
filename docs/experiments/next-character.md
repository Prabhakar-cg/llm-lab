---
type: experiment
description: A model that only counts letters, and how more context first helps it and then makes it memorise.
run: 1 January 2027
checked: 1 January 2027
---

# Guess the next character by counting

## Question

How well can you guess the next character by counting what followed before? And does looking further back always help?

## Setup

There is no neural network here. The program counts which character came after each short piece of text, and uses the
counts as its guess. That makes it a fair starting line: a real model should beat it.

| Setting | Value |
|---|---|
| Text | Tiny Shakespeare,[^text] 1,115,394 characters, 65 of them different |
| Used for counting | The first 90% |
| Kept aside for testing | The last 10% |
| Context | 0 to 8 characters |
| Added to every count | 0.1, so that nothing is treated as impossible |
| Hardware | Any computer; about 10 seconds on one processor core |

The **loss** is the average surprise at the character that really came next. Lower is better. Guessing blindly among 65
characters gives 4.17.

Before you read on, make a guess: how many characters of context will work best on new text? One, three, or all eight?

## Result

Three characters of context gave the best result on new text, with a loss of **1.78**.

| Characters of context | Loss on counted text | Loss on new text | Contexts stored |
|---:|---:|---:|---:|
| 0 | 3.31 | 3.35 | 1 |
| 1 | 2.45 | 2.48 | 65 |
| 2 | 1.91 | 2.05 | 1,380 |
| **3** | **1.54** | **1.78** | **11,228** |
| 4 | 1.39 | 1.79 | 48,539 |
| 5 | 1.38 | 2.05 | 133,293 |
| 6 | 1.45 | 2.44 | 264,623 |
| 7 | 1.54 | 2.86 | 413,620 |
| 8 | 1.63 | 3.24 | 559,503 |

With one character of context, it writes noise with the right rhythm:

```text
The king bl thin wilande n.
Bye hano t hed wicouk'l esch is gs d hthernghatathan ckee tnth hado
```

With four, it writes mostly real words that mean nothing together:

```text
The king worse.

ANGELO:
Death
Have me the prevail'd,
My comfort, which be for that that you
```

## What it showed

- **A little context helps a lot.** Going from none to three characters cut the loss on new text almost in half.
- **More context turns into memorising.** With eight characters, the program stores over half a million contexts. Half of
  the time, new text has eight characters that aren't among them, so it has nothing to go on.[^unseen] This is overfitting,
  visible in one table.
- **Counting can't share what it learns.** To this program, "the cat" and "the dog" have nothing in common. A neural
  network can treat them as similar, and that is the main reason to build one.

The loss on the counted text also rises a little after five characters. That comes from the 0.1 added to every count, which
matters more when a context was seen only once or twice. With 0.001 it keeps falling, to 0.42 at eight characters.

These losses are per character. The story model will work with whole tokens, so its loss can't be compared with these.

## Repeat it

You need Python 3.11 or newer and an internet connection for the first run, which downloads 1 MB of text.

```sh
git clone https://github.com/Prabhakar-cg/llm-lab.git
cd llm-lab
python3 experiments/next_character/run.py
```

The text and the random choices are fixed, so you should get the same table. The code is in
[`experiments/next_character/run.py`](https://github.com/Prabhakar-cg/llm-lab/blob/main/experiments/next_character/run.py).

## Sources

[^text]: The [file](https://github.com/karpathy/char-rnn/tree/master/data/tinyshakespeare) from Andrej Karpathy's char-rnn project. The
    program checks that it is exactly the same file.
[^unseen]: Measured: 49.7% of the eight-character contexts in the new text. With three characters it is 1.4%.
