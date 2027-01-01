---
type: runbook
description: Download the stories, train the 5M model on an NVIDIA card, first for 5 minutes and then in full, and read its stories.
time: 1 h of your time, plus the full run, which runs by itself
tested: never
checked: 1 January 2027
---

# Train the story model

## Purpose

Train the first model of this handbook, with 5,114,624 parameters, until it writes short children's stories. Use this
runbook to run the training. To learn what each part does, work through the five notebooks in `notebooks/` instead:
they use the same code, and explain it step by step.

The first run lasts 5 minutes. It proves that everything works and measures how long the full run will take on your card.

## What you need

| Need | Details |
|---|---|
| **Hardware** | An NVIDIA graphics card. 8 GB of memory should be plenty.[^memory] About 5 GB of free disk space.[^disk] |
| **Software** | Linux, or Windows with WSL. Git, Python 3.11 or newer, and PyTorch that can use your card: follow [Check that PyTorch can use your GPU](check-your-gpu.md) first. |
| **Access** | An internet connection for the 2.2 GB download. No account is needed.[^data] |
| **Knowledge** | You can run commands in a terminal, and start a program that keeps running after you close it. |

No card? Every step works on a processor, but the full run would take far too long to be useful.

## Steps

<div class="walk" markdown>

1. **Get the code** *step 1*<br>The repo, and the few packages it needs on top of PyTorch.
2. **Prepare the stories** *step 2*<br>Download them, learn a tokenizer, and turn every story into numbers, once.
3. **Train for 5 minutes** *step 3*<br>The real model and settings, stopped early. It says how long the full run will take.
4. **Start the full run** *step 4*<br>In the background, so that nothing has to stay open. It saves a checkpoint every 500 steps.
5. **Watch it** *step 5*<br>The loss on stories it has never seen should keep falling.
6. **Read its stories** *step 6*<br>The same 10 openings, written at each stage of training.

</div>

### Step 1: Get the code

Use the Python environment from [Check that PyTorch can use your GPU](check-your-gpu.md), which already has PyTorch.

```sh
git clone https://github.com/Prabhakar-cg/llm-lab.git
cd llm-lab
pip install -r requirements.txt
```

!!! success "You should see"

    A line that starts with `Successfully installed` and includes `tokenizers` and `tensorboard`.

### Step 2: Prepare the stories

```sh
python prepare.py
```

It downloads 2.2 GB, checks the files' fingerprints, learns the tokenizer and stores every story as tokens. This can
take from minutes to an hour, and prints its progress. If it stops, run it again: it goes on where it was.

!!! success "You should see"

    The last line says `ready:` and the name of the folder. Before it, the number of stories and tokens in each file.

### Step 3: Train for 5 minutes

```sh
python train.py configs/5m-5min.toml
```

!!! success "You should see"

    First a line with `5,114,624 parameters on cuda`. If it says `on cpu`, stop it with ++ctrl+c++ and go back to
    [Check that PyTorch can use your GPU](check-your-gpu.md).

    Every 250 steps, a line with the loss on training text and on unseen stories. Both start near 8.3 and should fall
    fast. At the end: how many tokens a second it trained, and how many hours all 20,000 steps would take at that speed.

### Step 4: Start the full run

Start it so that it keeps running after you close the terminal. On Linux:

```sh
nohup python train.py configs/5m-full.toml > runs/5m-full.log 2>&1 &
```

If your computer has a job system, use that instead. The run saves a checkpoint every 500 steps. Started again after
a crash or a stop, it goes on from the newest one. On a stop signal it saves first, and ends with exit code 143, so
that a job system knows it didn't finish.

!!! success "You should see"

    `tail runs/5m-full.log` shows a line with `20,000 steps`, and after a few minutes the first loss.

### Step 5: Watch it

```sh
tensorboard --logdir runs
```

Open the address it prints. The **valid** curve is the loss on stories the model never trains on.

!!! success "You should see"

    Curves for both runs. The valid loss falls quickly at first, then more and more slowly. It should not rise.

### Step 6: Read its stories

When `runs/5m-full/` has a `model.pt`, the run is done. Its stories are in the `stories-<step>.txt` files, one for
each of the 10 openings in `stories/openings.txt`:

```sh
cat runs/5m-full/stories-20000.txt
```

Then open `notebooks/05-results.ipynb` to compare the stories, try other temperatures, and compare runs.

!!! success "You should see"

    10 short stories in simple English, one after each opening. Expect some mistakes in meaning; the grammar should
    mostly be right.

## Check it worked

`runs/5m-full/result.json` exists, its `valid_loss` is far below 8.3, and the stories read like simple stories.

## Undo it

Everything is in the repo's folder. Delete the run with `rm -r runs/5m-full`, or the whole folder, with the 2.2 GB of
stories, with `rm -r llm-lab`.

## If something goes wrong

| What you see | What to do |
|---|---|
| `torch.OutOfMemoryError: CUDA out of memory` | See [CUDA out of memory](../kb/cuda-out-of-memory.md). Set a smaller `batch_size` in a copy of the settings file, with another file name. |
| `... is not the expected file, so it was deleted` | The download was damaged. Run `python prepare.py` again. |
| `No tokenizer at ...` | Step 2 didn't finish. Run `python prepare.py` again. |
| `... was made with other settings` | A run with this name was started with other settings. Give the settings file another name, or delete its folder in `runs/`. |
| `... is finished already` | The run is done. To train it again, delete its folder in `runs/`. |
| The loss stops falling, or jumps up | Look at the learning rate. Compare with the `lr-too-high` experiment in `configs/`. |

## Sources

[^memory]: Measured: in PyTorch 2.16 on a processor, the 5M model used about 51 MB for each piece of 512 tokens, so about 3.3 GB for
    the 64 pieces of one step. On a card the exact amount differs, and it has not been measured yet.
[^disk]: Calculated: 2.25 GB for the two text files. The tokens take 2 bytes each, and a token holds at least one character, so at
    most 2.25 GB more; in practice much less, because most tokens hold several characters.
[^data]: [TinyStories](https://huggingface.co/datasets/roneneldan/TinyStories) on Hugging Face, by Eldan and Li,
    [2023](https://arxiv.org/abs/2305.07759). Shared under the [CDLA-Sharing-1.0](https://cdla.dev/sharing-1-0/) licence.
