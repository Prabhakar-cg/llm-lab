---
type: learn
description: What a language model does when it writes, and how training makes it better at guessing the next piece of text.
time: 8 min read
updated: 1 January 2027
---

# How a language model works

## In short

A language model guesses the next small piece of text. To write a story, it guesses one piece, adds it to the text and
guesses again. Training is the work of making those guesses better.

## Why it matters

Chatbots, coding assistants and the small story model in this handbook all work this way. They differ in size, training
text and finishing work. Once you understand this loop, the rest of the handbook is detail about how to do it well.

## How it works

### Writing: guess, add, repeat

```mermaid
flowchart LR
  A["Text so far<br/>Once upon a"] --> B["Split into<br/>tokens"]
  B --> C["Model scores<br/>every possible<br/>next token"]
  C --> D["Pick one<br/>time"]
  D -->|"add it to the text"| A
```

1. The text is split into **tokens**: whole words or parts of words. Each token has a number, because a model can only
   calculate with numbers.
2. The model gives every token it knows a probability of coming next. After "Once upon a", "time" should score high and
   "spoon" should score low.
3. One token is picked. Always taking the top one gives dull, repetitive text, so there is usually a little chance involved.
4. The token joins the text and the loop starts again.

### Learning: guess, compare, adjust

A new model is filled with random numbers, so its guesses are random too. Training repeats four steps, many thousands of times:

```mermaid
flowchart LR
  A["Show it<br/>real text"] --> B["It guesses each<br/>next token"]
  B --> C["Measure how<br/>wrong it was<br/>(the loss)"]
  C --> D["Nudge every number<br/>to be less wrong"]
  D --> A
```

The **loss** is one number that says how surprised the model was by the real next token. Zero would mean that it was
certain and right every time. Lower is better, and you will watch this number fall while your model trains.

Nobody labels the text. The right answer is always the token that really came next, so any text can be used for training.

### Checking: use text it has never seen

A model can do well by memorising its training text. To catch that, some text is kept aside and never trained on. If the
loss keeps falling on the training text but rises on the kept text, the model is memorising. This is called **overfitting**.

## Try it

You can see guessing and overfitting without any AI software. The
[next-character experiment](../experiments/next-character.md) only counts letters, takes seconds to run, and shows both.

## Check yourself

??? question "Why does a model that only guesses the next token seem to know facts?"

    Guessing well often needs the fact. To finish "The capital of France is", the best guess is "Paris". The facts are a
    side effect of good guessing, which is also why a model can be confidently wrong.

??? question "The training loss is falling. Is the model getting better?"

    You can't tell from that alone. Look at the loss on the text that was kept aside. If that falls too, the model is
    learning something that carries over to new text.

??? question "What is the loss of a model that guesses blindly among 4,096 tokens?"

    About 8.3, the natural logarithm of 4,096. A new model should start near there. If yours starts much higher,
    something is wrong before training has begun.

## Next

Read [where five million numbers go](five-million-numbers.md) to see what is inside the model that makes these guesses.
