---
type: runbook
description: One sentence that says what the reader will have done. Search shows it.
time: 15 min
tested: never
checked: 1 January 2027
---

# Do one thing

## Purpose

What this does, and when to use it.

## What you need

| Need | Details |
|---|---|
| **Hardware** | In general terms, such as "an NVIDIA card with 8 GB of memory". Never describe your own machines. |
| **Software** | Names and lowest versions.[^source] |
| **Access** | Accounts or permissions. |
| **Knowledge** | What the reader should be able to do already. |

## Steps

### Step 1: Start with a verb

```sh
one-command --at-a-time
```

!!! success "You should see"

    What tells the reader that this step worked.

## Check it worked

One check for the whole runbook.

## Undo it

How to get back to where the reader began. If that isn't possible, say so here and before the step that can't be undone.

## If something goes wrong

| What you see | What to do |
|---|---|
| The exact message | The fix, or a link to a KB article |

## Sources

[^source]: Link to the paper or the official documentation that the claim comes from. For your own numbers, start with
    "Measured:", "Tested:" or "Calculated:" and say how.
