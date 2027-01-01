---
type: kb
description: Training stops because the graphics card has no memory left. What uses it, and what to change first.
tested: never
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
largest part, and it grows with both the number of examples and their length.

Another program may also be using the card. A notebook you forgot to close keeps its memory until it is shut down.

## Fix

Try these in order, and stop when it works.

1. **See who is using the card.** Run `nvidia-smi` and look at the list of processes. Close the ones you don't need, and
   shut down old notebooks.
2. **Halve the batch size.** Keep halving until it fits. To learn from the same amount of text per update, add up the
   results of several small batches first. This is called gradient accumulation.
3. **Shorten the context.** Half as many tokens needs about half as much memory, or less.
4. **Use 16-bit numbers for most of the calculation.** In PyTorch, this is `torch.autocast`.

If the error says that a lot of memory is "reserved by PyTorch but unallocated", the free memory is in pieces that are
too small to use. Start your program with this setting, which PyTorch still marks as experimental:

```sh
PYTORCH_ALLOC_CONF=expandable_segments:True python train.py
```

## Prevent it

- Test a new setup with a few steps, including one check on the kept-aside text, before you start a long run.
- Save checkpoints, so that a crash costs minutes and not hours.
- Keep the total loss as a plain number with `loss.item()`. Adding up `loss` itself keeps every step's results in memory.

## More

- [PyTorch: how it manages memory on the card](https://docs.pytorch.org/docs/2.16/notes/cuda.html)
- [Check that PyTorch can use your GPU](../runbooks/check-your-gpu.md)
