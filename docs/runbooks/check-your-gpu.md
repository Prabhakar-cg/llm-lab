---
type: runbook
description: Make sure that the driver, PyTorch and your NVIDIA graphics card work together before you train a model.
time: 15 min, plus a large download
tested: never
checked: 1 January 2027
---

# Check that PyTorch can use your GPU

## Purpose

Find out whether your graphics card is ready for training. Do this once on a new computer, and again after you change the
driver or PyTorch. Without it, training can quietly run on the processor and take many times longer.

## What you need

| Need | Details |
|---|---|
| **Hardware** | An NVIDIA graphics card. 8 GB of memory is plenty for the first model in this handbook. |
| **Software** | Linux, or Windows with WSL. The NVIDIA driver, Python 3.11 or newer, and about 10 GB of free disk space.[^needs] |
| **Access** | Permission to install software on the computer. |
| **Knowledge** | You can open a terminal and run a command. |

No NVIDIA card? You can still read every page and run the experiments marked as needing only Python.

## Steps

Each step tests one more part, so the step that fails tells you where the problem is:

<div class="walk" markdown>

1. **Driver** *step 1*<br>The driver is the program that lets other programs talk to the card. If this fails, nothing after it can work.
2. **Own place** *step 2*<br>A separate folder for Python packages. If you break something in it, you delete the folder and start again.
3. **PyTorch** *step 3*<br>The library that does the calculations. It brings its own copy of the NVIDIA libraries it needs.
4. **Connection** *step 4*<br>PyTorch asks the driver for the card. This is where a missing driver or the wrong PyTorch version shows up.
5. **Real work** *step 5*<br>The same multiplication on the processor and on the card. Only this proves that the card does the work.

</div>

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
| Step 4: `Found no NVIDIA driver on your system` | PyTorch is fine, but it can't find the driver. Go back to step 1. |
| Step 4: another error | You may have a PyTorch version without graphics card support, or a driver that is too old for it. Repeat step 3 with the exact command from the install page. |
| `CUDA out of memory` | Another program is using the card. See [CUDA out of memory](../kb/cuda-out-of-memory.md). |

## Sources

[^needs]: PyTorch's [install page](https://pytorch.org/get-started/locally/) asks for Python 3.11 or newer. Measured: PyTorch 2.16 and
    what it brings along took 5.5 GB on Linux.

The commands in steps 3 and 4 were run with PyTorch 2.16 on a computer without an NVIDIA card, which gave the "no driver"
message above. The results with a card are what we expect, and have not been seen yet.
