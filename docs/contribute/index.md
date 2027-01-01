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

## Rules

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
