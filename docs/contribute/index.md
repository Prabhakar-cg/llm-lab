---
description: The four page templates of this handbook, and the rules for writing and publishing a page.
---

# Write a page

Every page is one of four kinds, and each kind has a fixed template. Readers always find the same thing in the same
place, and a search or an assistant can too.

| The reader asks | Write a | Folder |
|---|---|---|
| "What is this?" | [Learn page](#learn) | `docs/learn` |
| "How do I do this?" | [Runbook](#runbook) | `docs/runbooks` |
| "Why did this break?" | [KB article](#kb-article) | `docs/kb` |
| "What happens if?" | [Experiment](#experiment) | `docs/experiments` |

## From idea to published page

1. Copy the template into its folder and give the file a short name, such as `read-a-loss-curve.md`.
2. Fill in every section. Keep the headings and their order.
3. Add the page to `nav` in `zensical.toml`, and to the list on the section's own page.
4. [Preview it on your computer](../runbooks/run-this-site.md).
5. Check it with `python3 tools/docs_check.py`.
6. Open a pull request. The page goes live a few minutes after the merge.

## Keep people reading

These habits come from research on how people learn from text and pictures:

- **Let the reader set the pace.** People remember and use more when an explanation comes in parts.[^parts] Our animations
  wait for the reader and never start by themselves.
- **Animate what changes.** Animation helps a little more than still pictures on average.[^animation] Use it for things that
  happen in steps, and a table or a picture for the rest.
- **Give them something to try.** In one study, people who explored a working model scored higher on a quiz than people who
  read a blog post or watched videos about it.[^try]
- **Ask questions.** Answering from memory teaches more than reading the same text again.[^questions] That is why every
  Learn page ends with questions, and every experiment asks for a guess first.
- **Leave out decoration.** Interesting but unrelated details make people learn less.[^details]

## Rules

- **Every claim has a source.** Link the original paper or the official documentation, and read it first. For our own
  numbers, say how they were measured.
- **Numbers are made again by the checks.** If a page shows results from code in this repo, add a test that runs the code
  and compares them. See `tests/test_handbook_numbers.py`.
- **Set `checked` only after checking every claim on the page.** After 180 days, the check reminds you to do it again.
- **Nothing private.** Say what a reader needs, such as "a card with 8 GB of memory". Never name your own machines,
  addresses or accounts.
- **Tested means followed.** Set `tested` only after following the page from start to finish, and say on what in
  `tested_on`. Until then it stays `never`, and the page says so.
- **Real results only.** Numbers come from a run that happened. If something is an estimate, call it one.
- **Plain words.** Explain a new term where it first appears.

## Templates

### Learn

````markdown
--8<-- "templates/learn.md"
````

### Runbook

````markdown
--8<-- "templates/runbook.md"
````

### KB article

````markdown
--8<-- "templates/kb.md"
````

### Experiment

````markdown
--8<-- "templates/experiment.md"
````

## Sources

[^parts]: Rey and others, [A Meta-analysis of the Segmenting Effect](https://doi.org/10.1007/s10648-018-9456-4), 2019: 56 studies, small to
    medium effects.
[^animation]: Berney and Bétrancourt, [Does animation enhance learning?](https://archive-ouverte.unige.ch/unige:92234), 2016: 61 studies,
    an average effect of 0.23, which is small.
[^try]: [Transformer Explainer](https://poloclub.github.io/papers/26-chi-transformer-explainer.pdf), 2026: 90 people, tested right
    afterwards, by the team that made the tool.
[^questions]: Adesope and others, [Rethinking the Use of Tests](https://education.wsu.edu/documents/2018/01/rethinking-use-tests.pdf/),
    2017: an average effect of 0.51 compared with reading again, which is medium.
[^details]: Washington State University, [Seductive details inhibit learning](https://news.wsu.edu/press-release/2020/03/19/seductive-details-inhibit-learning),
    2020: 58 studies with more than 7,500 students.
