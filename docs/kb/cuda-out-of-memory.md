---
type: kb
description: Training stops because the graphics card has no memory left. What uses it, and what to change first.
tested: never
checked: 1 January 2027
---

# CUDA out of memory

## Symptom

Training or a test stops with an error that starts like this:

```text
torch.OutOfMemoryError: CUDA out of memory. Tried to allocate ...
```

It often happens in the first few steps, or at the first check on the kept-aside text.

## Cause

The card had to hold more at once than it has room for. During training it holds the model, notes on how to change each
parameter, and the results of every layer for all the text in the batch. For a small model, the batch is usually the
largest part, and it grows with both the number of examples and their length.[^batch]

Another program may also be using the card. A notebook you forgot to close keeps its memory until it is shut down.

## Fix

Try these in order, and stop when it works.

1. **See who is using the card.** Run `nvidia-smi` and look at the list of processes. Close the ones you don't need, and
   shut down old notebooks.
2. **Halve the batch size.** Keep halving until it fits. To learn from the same amount of text per update, add up the
   results of several small batches first. This is called gradient accumulation.
3. **Shorten the context.** Half as many tokens took half as much memory for the results.[^batch]
4. **Use 16-bit numbers for most of the calculation.** In PyTorch, this is
   `torch.autocast`.[^amp] It cut the memory for the results by about a third.[^batch]

If the error says that a lot of memory is "reserved by PyTorch but unallocated", the free memory is in pieces that are
too small to use. Start your program with this setting, which PyTorch still marks as experimental:[^cuda]

```sh
PYTORCH_ALLOC_CONF=expandable_segments:True python train.py
```

The setting was called `PYTORCH_CUDA_ALLOC_CONF` before, and the error message may still use that name. Both work.[^cuda]

## Prevent it

- Test a new setup with a few steps, including one check on the kept-aside text, before you start a long run.
- Save checkpoints, so that a crash costs minutes and not hours.
- Keep the total loss as a plain number with `loss.item()`. Adding up `loss` itself keeps every step's results in memory.[^faq]

## Sources

[^batch]: Measured: in PyTorch 2.16 on a processor, with a model of 5 million parameters: 206 MB for 4 texts of 512 tokens, 103 MB for
    2 texts or for 256 tokens, and 142 MB with 16-bit numbers. On a card, the exact amounts differ.
[^amp]: PyTorch: [automatic mixed precision](https://docs.pytorch.org/tutorials/recipes/recipes/amp_recipe.html).
[^cuda]: PyTorch: [memory management on the card](https://docs.pytorch.org/docs/2.16/notes/cuda.html).
[^faq]: PyTorch: [frequently asked questions](https://docs.pytorch.org/docs/2.16/notes/faq.html).

The text of the error comes from PyTorch 2.16 itself. To test your card first, follow
[Check that PyTorch can use your GPU](../runbooks/check-your-gpu.md).
