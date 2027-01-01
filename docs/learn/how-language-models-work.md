---
type: learn
description: What a language model does when it writes, and how training makes it better at guessing the next piece of text.
time: 8 min read
checked: 1 January 2027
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

Press **Next** to follow one guess. The numbers are real: they come from our
[next-character experiment](../experiments/next-character.md), which guesses one letter at a time.

<div class="walk" data-scene="letters" data-frames="writing" markdown>

1. **Look back.** The model reads the text so far. This tiny one sees only the last three letters, which are underlined.
   A large model sees thousands of words.
2. **Score every option.** It gives each possible next letter a chance. After " be", a space is most likely. The five best options are shown.
3. **Pick one.** Here the space wins. Usually there is some luck in the pick, because always taking the top option gives
   dull text that repeats itself.[^dull]
4. **Add it and start again.** The space is now part of the text. The model looks at the last three letters again and gets
   new chances.
5. **Keep going.** After 60 more rounds you can read words, a name in capitals and a new line, but no meaning. A bigger
   model that sees more text does the same thing much better.

</div>

Real language models don't guess letters. They guess **tokens**, which are whole words or parts of words. Each token has a
number, because a model can only calculate with numbers.

### Learning: guess, compare, adjust

A new model knows nothing, so every option gets the same chance. Training then repeats one small correction many times:
guess the next letter, compare the guess with the real one, and nudge the model's numbers to be a little less wrong.

The **loss** says how wrong the guesses are. It is the average surprise at the real next letter. Zero would mean certain and
right every time, so lower is better.

Watch a tiny model learn what follows the letter "t":

<div class="walk" data-scene="letters" data-frames="learning" markdown>

1. **Before training.** All 65 characters get the same chance, 1.5% each. The loss is 4.17, which is what blind guessing gives.
2. **After 1 round.** It has seen that "h" often follows "t", and has moved a little in that direction.
3. **After 10 rounds.** "h" and the space have pulled ahead. The loss is falling fast.
4. **After 100 rounds.** It knows the common pairs, such as "th" and "to". Most of the progress is made.
5. **After 1,000 rounds.** Ten times as much training changed little. With only one letter to look at, this model can't get
   much better. To improve, it needs to see more text at once.

</div>

Nobody has to label the text. The right answer is always what really came next, so any text can be used for training.

### Checking: use text it has never seen

A model can do well by memorising its training text. To catch that, some text is kept aside and never trained on. If the
loss keeps falling on the training text but rises on the kept text, the model is memorising. This is called **overfitting**.

## Try it

This is the same tiny model, running in your browser. It learned from Shakespeare and sees only the last three letters.
Type something, or let it write:

<div class="next-letter" data-start="The king" markdown>

This box needs JavaScript. You can run the same model yourself with the
[next-character experiment](../experiments/next-character.md).

</div>

Try a name such as "Juliet", then something Shakespeare never wrote, such as "pizza". What does it do when it has never seen
your letters?

## Check yourself

??? question "Why does a model that only guesses the next token seem to know facts?"

    Guessing well often needs the fact. To finish "The capital of France is", the best guess is "Paris". Researchers
    found that models do pick up facts like this from ordinary text.[^facts] But nothing in the training checks whether a
    sentence is true, so a model can also be confidently wrong.

??? question "The training loss is falling. Is the model getting better?"

    You can't tell from that alone. Look at the loss on the text that was kept aside. If that falls too, the model is
    learning something that carries over to new text.

??? question "What is the loss of a model that guesses blindly among 4,096 tokens?"

    About 8.3, the natural logarithm of 4,096. A new model should start near there.[^start] If yours starts much higher,
    something is wrong before training has begun.

## Next

Read [where five million numbers go](five-million-numbers.md) to see what is inside the model that makes these guesses.

## Sources

[^dull]: Holtzman and others, [The Curious Case of Neural Text Degeneration](https://arxiv.org/abs/1904.09751), 2019.
[^facts]: Petroni and others, [Language Models as Knowledge Bases?](https://arxiv.org/abs/1909.01066), 2019.
[^start]: Measured: a new model with the settings of our first model started at 8.37 on random tokens, in PyTorch 2.16.

The numbers in both animations and in the box are made by
[`demo.py`](https://github.com/Prabhakar-cg/llm-lab/blob/main/experiments/next_character/demo.py) from the experiment's text.
