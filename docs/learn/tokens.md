---
type: learn
description: How a tokenizer cuts text into pieces and numbers them, and how byte pair encoding chooses the pieces.
time: 8 min read
checked: 1 January 2027
---

# How text becomes tokens

## In short

A model can only calculate with numbers, so a **tokenizer** cuts text into pieces called **tokens** and gives each one a
number. Common words get a token of their own, and rare words are built from smaller pieces. The pieces are found by
joining the pair that appears most often, again and again.

## Why it matters

The tokenizer decides how much text fits into the model's view, how big its token table is, and which words it finds
hard. The 5M model has 4,096 tokens and sees 512 at a time. Change the tokenizer, and both the size and the loss of the
model change with it.

## How it works

### Three ways to cut text

| Cut into | How many different pieces | Problem |
|---|---|---|
| Characters | about 100 | A sentence becomes long, so the model must look far back |
| Words | hundreds of thousands | Every new name or typo is unknown |
| Pieces of words | a few thousand | A middle way, and no word is ever unknown |

Language models cut text into pieces of words. The usual way to choose the pieces is **byte pair encoding**, or BPE.
It comes from data compression, and was first used for words in machine translation.[^bpe]

### Byte pair encoding

Start with single characters. Count which two pieces stand next to each other most often, and join them into a new
piece. That join is called a **merge**. Repeat until you have as many pieces as you want.

Here are the first four merges for the sentence "the cat sat on the mat and the cat ate the rat". Press **Next**:

<div class="walk" markdown>

1. **Merge 1** *'a' + 't', seen 6 times*<br>"at" is in cat, sat, mat, ate and rat, with "cat" twice. It becomes one piece.
2. **Merge 2** *'t' + 'h', seen 4 times*<br>Four times "the". Now "th" is one piece.
3. **Merge 3** *'th' + 'e', seen 4 times*<br>The new piece joins again: "the" is now a single token.
4. **Merge 4** *'c' + 'at', seen 2 times*<br>"cat" is whole. "and" and "on" are still single letters, because their pairs are rare here.

</div>

A real tokenizer does the same on hundreds of thousands of stories, and the common words of the stories become whole
tokens. Each token is then given a number, and the model only ever sees those numbers.

### Bytes, so that nothing is unknown

All text is stored as bytes, and there are only 256 different ones. A tokenizer that starts from bytes instead of
characters can write any text at all, even text in a script it never saw, at worst with one token per byte. GPT-2
introduced this, as **byte-level** BPE.[^bytes]

The story model's tokenizer starts from the 256 bytes, adds one special token that marks the end of a story, and learns
3,839 merges, for 4,096 tokens in all.[^ours]

## Try it

Run BPE yourself with the repo's plain-Python version. Change the sentence or the number of merges:

```sh
python3 -c "from stories.tokenizer import learn_merges; print(learn_merges('the cat sat on the mat', 3))"
```

Run it from the repo's folder. It needs no packages.

## Check yourself

??? question "Why not give every word its own token?"

    The token table needs one row for each token. With hundreds of thousands of words, the table alone would be much
    larger than the rest of the model, and rare words would be seen too seldom to learn. Any word not in the list would
    also be unknown.

??? question "A story has a name the tokenizer never saw. What happens?"

    It is cut into smaller pieces that it does know, down to single bytes if needed. The model can still read and write
    it, it just takes more tokens.

??? question "Half the tokens: what happens to the loss per token?"

    Probably lower, because each token holds less text, so there is less to guess each time. That doesn't make the
    model better. To compare models with different tokenizers, compare the loss per character instead. The story
    model's experiment with 2,048 tokens measures both.

## Next

Read [how attention works](attention.md): how the tokens, once they are numbers, use each other.

## Sources

[^bpe]: Sennrich and others, [Neural Machine Translation of Rare Words with Subword Units](https://arxiv.org/abs/1508.07909), 2016.
[^bytes]: Radford and others, [Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf),
    2019, section 2.2.
[^ours]: Tested: the tokenizer that `stories/tokenizer.py` makes with the `tokenizers` library 0.23.3 has 3,839 merges and 4,096 tokens.
    It was tested on made-up stories, because the real ones could not be downloaded where the code was written.
