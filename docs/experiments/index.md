---
description: What was tried, with which settings, what came out and what it showed.
---

# Experiments

Each page has one question, the exact settings and the real result, including results that disappoint.

| Experiment | Short answer | You need |
|---|---|---|
| [Guess the next character by counting](next-character.md) | Three characters of context work best. More context only memorises. | Python only |

Next, once the story model is trained: 2 layers instead of 5, half the vocabulary, and a learning rate that is too
high. Their settings are ready in `configs/`.
