---
type: GuideSection
title: "How to add a brand"
description: "Convention for Brand entries (not yet used): file bundle/brands/brand-<name>.md with a stale_after date because recipes change, an English summary, an Also known as line with the brand's spellings in local scripts, the Hebrew ruling under ## Ruling, and its territories and category under ## Applies to."
tags: [guide, convention, brand]
status: draft
generated: {by: "agent:travel-kosher-converter/1", at: "2026-11-30"}
sources:
  - {id: travel-kosher-kb, title: "travel-kosher-kb repository: entry conventions", resource: "https://github.com/ml-ai-guy/travel-kosher-kb"}
---
English summary: how to add a Brand entry, one entry per brand whose products the Rabbi's team rules on as a whole (for example "every plain bread of this bakery chain"). Version 1 of the knowledge base has no Brand entries: the brand names the guide gives (for example in the bread table) stay inside the rulings where the guide prints them. This page fixes the convention so the first Brand entry follows it.

Also known as: brand, brand name, manufacturer, maker, מותג, מותגים, יצרן, marque, fabricant, marca, fabricante, Marke, Hersteller

## Where it goes

- Folder: `bundle/brands/`. Filename: `brand-<name>.md`, ASCII, lower case, words joined by hyphens, the brand as printed in Latin letters (transliterate a brand printed only in another script). The `brand-` prefix keeps the ID unique across the whole bundle.
- Add a line for it to `bundle/brands/index.md`: `* [Title](brand-<name>.md) - <description>`.
- Never rename or delete an entry once it is on `main`; retire it in place with `status: deprecated`.

## Frontmatter

- `type: Brand`, `title` (the brand as printed), `description` (one sentence with the ruling and its conditions), `tags`.
- `stale_after: YYYY-MM-DD` is required: recipes and suppliers change, so a brand ruling must be checked again. Use the date the information was checked plus at most one year, unless the Rabbi's team says otherwise. A stale entry is still served, so keep the date honest.
- `status: draft`. An agent never writes `verified`; a person on the team approves anything that states or changes a ruling.
- `generated: {by: "agent:<name>/<version>", at: YYYY-MM-DD}` when an agent wrote it.
- `sources`: where the ruling comes from: the guide (`id: guide-2024`, with page) or the Rabbi's team (person or issue, and the date checked).

## Required body

1. A line starting `English summary (not the ruling):` that states the ruling in English with every condition and exception of the Hebrew (which product lines, which countries' factories, which kosher symbol must be printed, and so on).
2. A line starting `Also known as:` with the brand in Hebrew letters, as printed in Latin letters, and in every local script it is printed in (Cyrillic, Greek, Arabic, Thai, Chinese, Japanese and so on), plus the manufacturer's name if it differs.
3. `## Ruling`: the ruling in Hebrew, copied exactly from its source, with the source's own footnotes under it. Do not paraphrase. If the text is copied from the guide, add `Brand` to the checked types in `tools/kb/verbatim.py` (with a test) before the first entry.
4. `## Applies to`: a link to each territory where the ruling holds (`../territories/global.md` if everywhere) and to the category in `../categories/`. If no category fits, add one to `tools/data/categories.tsv` and run `just gen-graph`.

Optional: `## Broader ruling` (links to the category-and-territory rulings in `../rulings/` that the brand ruling narrows, for example a bread ruling for the country), `## Background`, `## Pictures` (see [How to add pictures](guide-adding-pictures.md)). Products of the brand link to it from their own entries (see [How to add a product](guide-adding-products.md)).

## Before the pull request

Run `just check`; it must pass. Related conventions: [How to add an ingredient](guide-adding-ingredients.md), [How to add a kosher symbol](guide-adding-kosher-symbols.md), and the overview in [How this knowledge base is organised](getting-started.md).
