---
type: runbook
description: Run a copy of this handbook on your own computer, to read it offline or preview a page you are writing.
time: 5 min
tested: 1 January 2027
tested_on: Ubuntu 24.04 with Python 3.13
checked: 1 January 2027
---

# Run this handbook on your computer

## Purpose

Read the handbook without an internet connection, or see how a page you are writing will look before you publish it.

## What you need

| Need | Details |
|---|---|
| **Hardware** | Any computer. No graphics card is needed. |
| **Software** | Linux, macOS, or Windows with WSL. Git, and Python 3.11 or newer. |
| **Access** | An internet connection for the first three steps. No GitHub account is needed. |
| **Knowledge** | You can open a terminal and run a command. |

## Steps

### Step 1: Get the files

```sh
git clone https://github.com/Prabhakar-cg/llm-lab.git
cd llm-lab
```

!!! success "You should see"

    A new folder called `llm-lab`. Your terminal is now inside it.

### Step 2: Make a separate place for Python packages

```sh
python3 -m venv .venv
source .venv/bin/activate
```

!!! success "You should see"

    `(.venv)` at the start of your command line.

### Step 3: Install the site builder

```sh
pip install --require-hashes -r requirements-docs.txt
```

!!! success "You should see"

    A line that starts with `Successfully installed` and includes `zensical`.

### Step 4: Start the site

```sh
zensical serve
```

!!! success "You should see"

    A line with the address `http://localhost:8000`. The command keeps running; leave it open.

### Step 5: Open it

Go to <http://localhost:8000/llm-lab/> in your browser.

!!! success "You should see"

    The home page of this handbook. If you change a file in `docs`, the page updates by itself.[^serve]

## Check it worked

Search for "overfitting" on your copy. It should find the page about how a language model works.

## Undo it

Press ++ctrl+c++ in the terminal to stop the site. To remove it completely, delete the folder:

```sh
deactivate
cd ..
rm -rf llm-lab
```

## If something goes wrong

| What you see | What to do |
|---|---|
| `ensurepip is not available` | On Ubuntu or Debian, run `sudo apt install python3-venv` and repeat step 2. |
| `Address already in use` | Another program uses port 8000. Run `zensical serve -a localhost:8001` and open that port instead. |
| `zensical: command not found` | The terminal is new. Go to the folder and run `source .venv/bin/activate` again. |

## Sources

[^serve]: Tested: every command on this page, and the automatic update, with Zensical 0.1.8.
