---
type: learn
description: How attention lets each word in a text use the words before it, in four steps you can calculate by hand.
time: 12 min read
checked: 1 January 2027
---

# How attention works

## In short

Attention lets each token take information from the tokens before it. Each token asks a question, every earlier token
offers an answer, and the token takes a mix of the answers that fit its question best. It is the one place in the model
where tokens share anything.

## Why it matters

Without attention, a model could only guess the next word from the word before it, like the
[counting experiment](../experiments/next-character.md). Attention is what lets "she" connect to "Lily" ten words back.
It is also the part whose cost grows fastest with longer texts. When you understand it, you can tell why a model can
only see so much text at once.

## How it works

### Questions and answers

Each token turns its 256 numbers into three new sets of numbers, with three matrices that training adjusts:[^paper]

- a **query**: what this token is looking for
- a **key**: what this token has to offer, to be compared with the others' queries
- a **value**: what this token passes on when it is chosen

### Four steps

Follow one token, "she", in "Lily lost her ball, so she". Press **Next**, or click a box:

<div class="walk" markdown>

1. **Score** *query × key*<br>Multiply the query of "she" with the key of every token so far, and add up each result.
   A large score means a good fit. Divide by the square root of the numbers in a key, so that wide models don't
   get huge scores.[^scale]
2. **Hide the future** *score of minus infinity*<br>Tokens after "she" get a score of minus infinity. When the model
   writes, those words don't exist yet, so it must not learn to use them.[^mask]
3. **Share out** *softmax*<br>Turn the scores into shares that add up to 1. The largest score gets the largest
   share, and minus infinity gets nothing.
4. **Mix** *share × value*<br>Take each token's value times its share, and add them up. If "Lily" had the largest
   share, the result is mostly what "Lily" offered. This is what "she" carries into the rest of the model.

</div>

All four steps in one line, as the paper writes it, where *d* is the number of values in each key:[^paper]

```text
attention(Q, K, V) = softmax(Q Kᵀ / √d) V
```

### Many heads

One set of shares can look for one thing at a time. So the 256 numbers of each token are split into 8 groups of 32,
called **heads**, and each head does its own attention. One head might follow names, another the last verb. What the
heads find is put back together and mixed by one more matrix. Splitting adds no parameters.[^heads]

### What it costs

Every token is scored against every earlier token. Twice the text means twice as many tokens, each with twice as many
to score: four times the work.[^square] This is why a model has a fixed **context**: the 5M model sees 512 tokens at a
time, and forgets anything before them.

## Try it

This is step 1 to 4 for three tokens with two numbers each, in plain Python. Change a key and see the shares move:

```python
import math

queries = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]
keys    = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]
values  = [[10.0, 0.0], [0.0, 10.0], [5.0, 5.0]]

def attention(token):
    scores = [sum(q * k for q, k in zip(queries[token], keys[other])) / math.sqrt(2) for other in range(token + 1)]
    powers = [math.exp(score) for score in scores]
    shares = [power / sum(powers) for power in powers]
    mixed = [sum(share * value[i] for share, value in zip(shares, values)) for i in range(2)]
    return [round(share, 2) for share in shares], [round(number, 2) for number in mixed]

for token in range(3):
    print(token, *attention(token))
# 0 [1.0] [10.0, 0.0]
# 1 [0.33, 0.67] [3.3, 6.7]
# 2 [0.25, 0.25, 0.5] [5.0, 5.0]
```

The first token can only look at itself. The second fits itself better than the first, so it takes two thirds of its own
value. The last one fits itself best, because its query matches its own key more than the others.

In [notebook 3](https://github.com/Prabhakar-cg/llm-lab/blob/main/notebooks/03-model.ipynb) you write the same four steps
in PyTorch, for whole batches at once, and check them against PyTorch's own attention.

## Check yourself

??? question "What happens to the shares if every score is the same?"

    Every earlier token gets the same share, and the result is the plain average of their values. Attention then has
    no preference, which is how a new, untrained model starts.

??? question "Why can't you just let the model see the next token during training and hide it later?"

    It would learn to copy the next token instead of guessing it. Its training loss would be nearly zero, and it would
    fail completely when writing, where the next token doesn't exist.

??? question "A model sees 512 tokens. How much more work is attention for 2,048 tokens?"

    Four times the tokens, so 16 times the scores to work out. The rest of the model only grows four times.

## Next

Follow the runbook [Train the story model](../runbooks/train-the-story-model.md) to train a model that uses it.

## Sources

[^paper]: Vaswani and others, [Attention Is All You Need](https://arxiv.org/abs/1706.03762), 2017, section 3.2.1 and equation 1.
[^scale]: The same [paper](https://arxiv.org/abs/1706.03762), section 3.2.1: large scores push softmax to where its gradients are tiny.
[^mask]: The same [paper](https://arxiv.org/abs/1706.03762), section 3.2.3.
[^heads]: The same [paper](https://arxiv.org/abs/1706.03762), section 3.2.2. Calculated: in our model, 4 and 16 heads both give 5,114,624 parameters.
[^square]: The same [paper](https://arxiv.org/abs/1706.03762), table 1.
