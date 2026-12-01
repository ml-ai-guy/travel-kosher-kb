---
type: GuideSection
title: "How to add an ingredient"
description: "Convention for Ingredient entries (not yet used): file bundle/ingredients/ingredient-<name>.md, an English summary, an Also known as line with local-script spellings and E-numbers, the Hebrew ruling under ## Ruling and its territories and category under ## Applies to."
tags: [guide, convention, ingredient]
status: draft
generated: {by: "agent:travel-kosher-converter/1", at: "2026-12-01"}
sources:
  - {id: travel-kosher-kb, title: "travel-kosher-kb repository: entry conventions", resource: "https://github.com/ml-ai-guy/travel-kosher-kb"}
---
English summary: how to add an Ingredient entry, one entry per ingredient or additive a traveller reads on a label (for example an emulsifier, a gelatine, a colouring). Version 1 of the knowledge base has no Ingredient entries; this page fixes the convention so the first one follows it.

Also known as: ingredient, additive, food additive, E-number, E number, רכיב, רכיבים, תוסף מזון, מספר E, ingrédient, additif, ingrediente, aditivo, Zutat, Zusatzstoff

## Where it goes

- Folder: `bundle/ingredients/`. Filename: `ingredient-<english-name>.md`, ASCII, lower case, words joined by hyphens (for example `ingredient-mono-and-diglycerides.md`). The `ingredient-` prefix keeps the ID unique across the whole bundle.
- Add a line for it to `bundle/ingredients/index.md`: `* [Title](ingredient-<english-name>.md) - <description>`.
- Never rename or delete an entry once it is on `main`; retire it in place with `status: deprecated`.

## Frontmatter

- `type: Ingredient`, `title` (the English name), `description` (one sentence that carries the ruling's conditions), `tags`.
- `status: draft`. An agent never writes `verified`; a person on the team approves anything that states or changes a ruling.
- `generated: {by: "agent:<name>/<version>", at: YYYY-MM-DD}` when an agent wrote it.
- `sources`: where the ruling comes from. For the guide: `{id: guide-2024, title: "כשרות בחו״ל, 2024 edition, page N", resource: "urn:sha256:797da3268f46451e49acc5fe4f4f0bd32560a198f148ac89f2c3cf487bdbe6e7"}`. For a ruling given by the Rabbi's team after the guide, name the person or issue and the date.
- `stale_after` is optional for ingredients (an additive does not change); use it when the ruling depends on how something is made today.

## Required body

1. A line starting `English summary (not the ruling):` that states the ruling in English with every condition, exception and hedge of the Hebrew.
2. A line starting `Also known as:` with the Hebrew name, its transliteration, English, French, Spanish and German names, the spellings in local scripts where travellers meet the label (Cyrillic, Greek, Arabic, Thai, Chinese, Japanese and so on), and every E-number that names it (for example `E471`). Keyword search reads only the title and the body, so every name a traveller may type or read must be on this line.
3. `## Ruling`: the ruling in Hebrew, copied exactly from its source, with the source's own footnotes under it. Do not paraphrase. If the text is copied from the guide, add `Ingredient` to the checked types in `tools/kb/verbatim.py` (with a test) before the first entry, so the verbatim check covers it.
4. `## Applies to`: a link to each territory (`../territories/global.md` when no place is named) and to the category in `../categories/`. If no category fits, add one to `tools/data/categories.tsv` and run `just gen-graph`.

Optional: `## Broader ruling` (links to the category-and-territory rulings in `../rulings/` that the ingredient ruling narrows), `## Background` (links to guide sections), `## Pictures` (see [How to add pictures](guide-adding-pictures.md)).

## Before the pull request

Run `just check`; it must pass. Related conventions: [How to add a kosher symbol](guide-adding-kosher-symbols.md), [How to add a brand](guide-adding-brands.md), [How to add a product](guide-adding-products.md), and the overview in [How this knowledge base is organised](getting-started.md).
