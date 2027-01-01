---
description: The stages of this handbook, from a small model built from scratch to an assistant that uses tools.
---

# The route

There are four stages and an optional fifth. Each one ends with something that works, and uses what the one before it taught you.

<div class="stages" markdown>

1.  **Build a small model from scratch**

    Train a model with about five million numbers in it until it writes simple children's stories.
    Done when it writes readable stories and you can explain each part.

2.  **Let a model look things up**

    Give a ready-made model this handbook to search before it answers. This is called retrieval-augmented
    generation, or RAG. Done when its answers are correct and name the page they came from.

3.  **Teach a ready-made model something new**

    Continue the training of an existing model on a few hundred examples of your own. This is called fine-tuning.
    Done when it beats the original on 50 questions it has never seen.

4.  **Let a model use tools**

    Build an agent that finds the right runbook, checks the state of a system and suggests the next step.
    Done when it helps with a real task and changes nothing without your approval.

5.  **Optional: train a bigger one**

    Train the first model again at six times the size, at any point after stage 1. Done when you can show what the extra size gained and what it cost.

</div>

## Where it stands

Stage 1 is being written. Four explanations, a [first experiment](experiments/next-character.md), the five training
notebooks and the runbook [Train the story model](runbooks/train-the-story-model.md) are ready. The model hasn't been
trained on a card yet, so there are no results to show. Pages for later stages appear when their stage starts.

## Why this order

Looking things up comes before fine-tuning because it gives you something useful sooner. It also shows which mistakes
are left over, and those are the ones worth fixing with training.
