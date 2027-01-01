---
type: learn
description: What the parameters of a small language model are for, and how to count them yourself.
time: 10 min read
checked: 1 January 2027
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

Follow one piece of text through the model. Press **Next**, or click a box:

<div class="walk" data-repeat="Steps 2 and 3 are one layer. The model goes through them 5 times." markdown>

1. **Look up** *1,179,648 numbers*<br>Each token gets its own row of 256 numbers from the token table, plus a
   row for its position, so that the model knows the order of the words.[^position] Words used in similar ways end up with
   similar rows.[^similar]
2. **Attention** *1,310,720 numbers*<br>Each token looks back at the earlier ones and takes what it needs. In
   "Lily lost her ball, so she cried", this is how "she" can be connected to "Lily".
3. **MLP** *2,621,440 numbers*<br>Each token is worked on by itself, in two steps of arithmetic with a smooth
   on-off rule between them.[^mlp] More than half of the model is here.
4. **Score** *no extra numbers*<br>The result is compared with every row of the token table. The closer the match,
   the higher that token's chance of coming next. Using the same table twice saves a million numbers.[^tied]

</div>

### The count

| Part | Calculation | Parameters |
|---|---|---:|
| Token table | 4,096 × 256 | 1,048,576 |
| Position table | 512 × 256 | 131,072 |
| Attention, 5 layers | 5 × 4 × 256 × 256 | 1,310,720 |
| MLP, 5 layers | 5 × 8 × 256 × 256 | 2,621,440 |
| Scaling between steps | 5 × 2 × 256, plus 256 at the end | 2,816 |
| **Total** | | **5,114,624** |

The number of heads is missing from the count. Heads divide the 256 numbers between them, so more heads don't add any.[^heads]

We built this model in PyTorch, in [`stories/model.py`](https://github.com/Prabhakar-cg/llm-lab/blob/main/stories/model.py),
and counted: 5,114,624, with 8 heads and with 4, 16 or any other number that divides 256.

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

    Each is usually stored in 4 bytes, so about 20 MB. Training needs far more. It also keeps three
    notes of the same size for each parameter, and the results of every layer. For 64 pieces of text at once, those
    results took about 3.3 GB.[^memory]

??? question "Why not make the context 100,000 tokens?"

    The position table would grow from 131,072 numbers to over 25 million, which is five times the whole model. Attention
    would also compare every token with every earlier one, so the work grows with the square of the length.[^square]

??? question "Is five million a lot?"

    No. GPT-3, from 2020, already had 175 billion.[^gpt3] It is enough for one narrow job, though: models under 10 million
    parameters can write short, fluent stories when they are trained only on simple ones.[^stories]

## Next

Read [how text becomes tokens](tokens.md), the first step of the path above.

## Sources

[^position]: Vaswani and others, [Attention Is All You Need](https://arxiv.org/abs/1706.03762), 2017, section 3.5.
[^similar]: Mikolov and others, [Efficient Estimation of Word Representations in Vector Space](https://arxiv.org/abs/1301.3781), 2013.
[^mlp]: The same [2017 paper](https://arxiv.org/abs/1706.03762), section 3.3, with an on-off rule. Ours uses the smoother
    [GELU](https://arxiv.org/abs/1606.08415).
[^tied]: Press and Wolf, [Using the Output Embedding to Improve Language Models](https://arxiv.org/abs/1608.05859), 2016.
[^heads]: The same [2017 paper](https://arxiv.org/abs/1706.03762), section 3.2.2.
[^memory]: Measured: in PyTorch 2.16 with 32-bit numbers and the AdamW optimizer: 51 MB for each text of 512 tokens.
[^square]: The same [2017 paper](https://arxiv.org/abs/1706.03762), table 1.
[^gpt3]: Brown and others, [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165), 2020.
[^stories]: Eldan and Li, [TinyStories](https://arxiv.org/abs/2305.07759), 2023.
