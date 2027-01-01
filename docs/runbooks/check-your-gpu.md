---
type: runbook
description: Make sure that the driver, PyTorch and your NVIDIA graphics card work together before you train a model.
time: 15 min, plus a large download
tested: never
---

# Check that PyTorch can use your GPU

## Purpose

Find out whether your graphics card is ready for training. Do this once on a new computer, and again after you change the
driver or PyTorch. Without it, training can quietly run on the processor and take many times longer.

## What you need

| Need | Details |
|---|---|
| **Hardware** | An NVIDIA graphics card. 8 GB of memory is plenty for the first model in this handbook. |
| **Software** | Linux, or Windows with WSL. The NVIDIA driver, Python 3.11 or newer, and about 10 GB of free disk space. |
| **Access** | Permission to install software on the computer. |
| **Knowledge** | You can open a terminal and run a command. |

No NVIDIA card? You can still read every page and run the experiments marked as needing only Python.

## Steps

### Step 1: See whether the driver finds the card

```sh
nvidia-smi
```

!!! success "You should see"

    A table with the name of your card, the driver version and how much memory is in use.

### Step 2: Make a separate place for Python packages

```sh
python3 -m venv ~/ai-env
source ~/ai-env/bin/activate
```

!!! success "You should see"

    `(ai-env)` at the start of your command line.

### Step 3: Install PyTorch

Choose your system on the [PyTorch install page](https://pytorch.org/get-started/locally/) and run the command it gives
you. On Linux it is usually this one:

```sh
pip install torch
```

!!! success "You should see"

    A line that starts with `Successfully installed` and includes `torch`.

### Step 4: Ask PyTorch whether it sees the card

```sh
python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```

!!! success "You should see"

    `True`, followed by the name of your card.

### Step 5: Do some real work on it

Save this as `gpu_check.py`, then run `python gpu_check.py`:

```python
import time
import torch

def seconds(device):
    a = torch.randn(4096, 4096, device=device)
    a @ a                                  # the first run includes start-up work
    if device == "cuda":
        torch.cuda.synchronize()           # wait for the card to finish
    start = time.perf_counter()
    for _ in range(10):
        a @ a
    if device == "cuda":
        torch.cuda.synchronize()
    return time.perf_counter() - start

cpu, gpu = seconds("cpu"), seconds("cuda")
print(f"processor {cpu:.2f} s, graphics card {gpu:.2f} s, {cpu / gpu:.0f} times faster")
```

!!! success "You should see"

    One line with both times. The graphics card should be clearly faster.

## Check it worked

Steps 4 and 5 both finished without an error, and the card was faster than the processor. You are ready to train.

## Undo it

This removes PyTorch and everything else you installed in step 3. It doesn't touch the driver.

```sh
deactivate
rm -r ~/ai-env
```

## If something goes wrong

| What you see | What to do |
|---|---|
| `nvidia-smi: command not found` | The driver is missing. Install it from your system's packages or from NVIDIA, restart, and begin again at step 1. |
| Step 4 prints an error about CUDA not being available or enabled | You may have a version of PyTorch without graphics card support, or a driver that is too old for it. Repeat step 3 with the exact command from the install page. |
| `CUDA out of memory` | Another program is using the card. See [CUDA out of memory](../kb/cuda-out-of-memory.md). |
