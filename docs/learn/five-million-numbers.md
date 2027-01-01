---
type: learn
description: What the parameters of a small language model are for, and how to count them yourself.
time: 10 min read
updated: 1 January 2027
---

# Where five million numbers go

## In short

The first model in this handbook is planned to have 5,114,624 numbers, called **parameters**. About three quarters sit in
five identical layers that work out what the text means. The rest turn tokens into numbers and back.

## Why it matters

The size of a model decides how much memory it needs, how long it trains and how much it can learn. If you can count the
parameters by hand, you understand what each part is for, and you can predict what a change will cost before you make it.

## How it works

### The settings

Five choices fix the size:

| Setting | Value | What it means |
|---|---:|---|
| Vocabulary | 4,096 | How many different tokens it knows |
| Width | 256 | How many numbers describe one token inside the model |
| Layers | 5 | How many times it reworks those numbers |
| Heads | 8 | How many things each layer can look for at once |
| Context | 512 | How many tokens it can see at a time |

### The path through the model

```mermaid
flowchart TB
  T["Tokens"] --> E["Look up 256 numbers<br/>for each token and position"]
  E --> A["Attention<br/>look back at earlier tokens"]
  subgraph L["One layer, repeated 5 times"]
    A --> M["MLP<br/>think about what was found"]
  end
  M --> O["Score all 4,096 tokens"]
```

- **Token table:** one row of 256 numbers for each token. Words used in similar ways end up with similar rows.
- **Position table:** one row for each of the 512 places, so that the model knows the order of the words.
- **Attention:** lets each token look back at earlier ones. In "Lily lost her ball, so she cried", it is how "she" can
  be connected to "Lily".
- **MLP:** two steps of plain arithmetic on each token by itself. It holds more parameters than any other part.
- **Scoring:** uses the token table again, backwards. Sharing it saves a million parameters.

### The count

| Part | Calculation | Parameters |
|---|---|---:|
| Token table | 4,096 × 256 | 1,048,576 |
| Position table | 512 × 256 | 131,072 |
| Attention, 5 layers | 5 × 4 × 256 × 256 | 1,310,720 |
| MLP, 5 layers | 5 × 8 × 256 × 256 | 2,621,440 |
| Scaling between steps | 5 × 2 × 256, plus 256 at the end | 2,816 |
| **Total** | | **5,114,624** |

The number of heads is missing from the count. Heads divide the 256 numbers between them, so more heads don't add any.

## Try it

Change one setting at a time and see what happens to the total. This needs only Python:

```python
def parameters(vocabulary=4096, width=256, layers=5, context=512):
    tables = (vocabulary + context) * width
    attention = 4 * width * width
    mlp = 8 * width * width
    scaling = 2 * width
    return tables + layers * (attention + mlp + scaling) + width

print(f"{parameters():,}")           # 5,114,624
print(f"{parameters(width=512):,}")  # 18,093,568
print(f"{parameters(layers=10):,}")  # 9,049,344
```

Doubling the width costs far more than doubling the layers, because the width is multiplied by itself.

## Check yourself

??? question "How much memory do the parameters take?"

    Each is usually stored in 4 bytes, so about 20 MB. Training needs several times that, because it also keeps
    notes on how to change each parameter, and the results of every layer for the text being read.

??? question "Why not make the context 100,000 tokens?"

    The position table would grow from 131,072 numbers to over 25 million, which is five times the whole model. Attention
    would also compare every token with every earlier one, so the work grows with the square of the length.

??? question "Is five million a lot?"

    No. Well-known chat models have billions. It is enough for one narrow job, though:
    [the TinyStories paper](https://arxiv.org/abs/2305.07759) found that models under 10 million parameters can write
    short, fluent stories when they are trained only on simple ones.

## Next

See how far you can get with no model at all in the [next-character experiment](../experiments/next-character.md).
