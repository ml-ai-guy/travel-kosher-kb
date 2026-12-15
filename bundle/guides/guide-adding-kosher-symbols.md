---
type: GuideSection
title: "How to add a kosher symbol"
description: "Convention for KosherSymbol entries (only invented demonstration entries so far): file bundle/symbols/symbol-<issuer>.md, an English summary, an Also known as line with the symbol's names and letters in local scripts, the Hebrew ruling on whether the symbol may be relied on under ## Ruling, and its territories under ## Applies to."
tags: [guide, convention, kosher-symbol, hechsher]
status: draft
generated: {by: "agent:travel-kosher-converter/1", at: "2026-11-30"}
sources:
  - {id: travel-kosher-kb, title: "travel-kosher-kb repository: entry conventions", resource: "https://github.com/ml-ai-guy/travel-kosher-kb"}
---
English summary: how to add a KosherSymbol entry, one entry per kosher certification mark (hechsher) a traveller may find on a package abroad, saying whether the Rabbi's team relies on it and for what. The only entries so far are invented marks kept for demonstration.

Also known as: kosher symbol, kosher certification, kosher mark, kosher logo, hechsher, hechsherim, הכשר, הכשרים, סמל כשרות, תעודת כשרות, symbole casher, certification casher, sello kosher, certificación kosher, Koscher-Siegel, Koscherzeichen

## Where it goes

- Folder: `bundle/symbols/`. Filename: `symbol-<issuer>.md`, ASCII, lower case, words joined by hyphens, named after the certifying body or its usual short name (for example `symbol-<agency-short-name>.md`). The `symbol-` prefix keeps the ID unique across the whole bundle.
- Add a line for it to `bundle/symbols/index.md`: `* [Title](symbol-<issuer>.md) - <description>`.
- Never rename or delete an entry once it is on `main`; retire it in place with `status: deprecated` (for example when an agency closes).

## Frontmatter

- `type: KosherSymbol`, `title` (the agency's name and the mark), `description` (one sentence that says whether the mark may be relied on and with what conditions), `tags`.
- `status: draft`. An agent never writes `verified`; a person on the team approves anything that states or changes a ruling.
- `generated: {by: "agent:<name>/<version>", at: YYYY-MM-DD}` when an agent wrote it.
- `sources`: where the ruling comes from: the guide (`id: guide-2024`, with page) or the Rabbi's team (person or issue, and the date).
- `ruling_state`: one of `pending`, `relied-on`, `relied-on-with-conditions`, `not-relied-on`. An answering agent reads this field to decide what to tell a traveller. Only a person on the team moves it away from `pending`.
- `stale_after: YYYY-MM-DD` is recommended: agencies change their standards and their supervisors.

## Required body

1. A line starting `English summary (not the ruling):` that states the ruling in English with every condition and exception of the Hebrew (for example which product kinds the mark is relied on for, dairy or meat, Pesach).
2. A line starting `Also known as:` with the agency's full name and short name in Hebrew, its transliteration, English, French, Spanish and German forms, the letters or words printed in the mark, and the spellings in local scripts where it is used (Cyrillic, Greek, Arabic, Thai, Chinese, Japanese and so on). Describe the mark's look in words (for example "a U inside a circle"), because pictures are not published yet.
3. `## Ruling`: the ruling in Hebrew, copied exactly from its source, with the source's own footnotes under it. Do not paraphrase. If the text is copied from the guide, add `KosherSymbol` to the checked types in `tools/kb/verbatim.py` (with a test) before the first entry.
4. `## Applies to`: a link to each territory where the mark is found (`../territories/global.md` if everywhere) and to the categories it is relied on for in `../categories/`. If no category fits, add one to `tools/data/categories.tsv` and run `just gen-graph`.

While `ruling_state` is `pending` there is no ruling to copy: the English summary says that the team has not yet ruled and that the mark must not be presented as accepted or rejected, and `## Ruling` holds only the line `No ruling recorded yet.`

## Sections for recognising the mark in a photo

A traveller may send a photo of a package, so the entry also says how to tell the mark from others:

- `## How to recognise it`: the text printed in the mark in its own script, its outline in words, its variants, where it usually sits on a package and whether it needs a close-up.
- `## Letters beside the mark` (only when the agency prints suffixes): a table of the suffixes the agency prints beside its mark and what each means, with the source of the table.
- `## Do not confuse with`: marks and brand wording that look similar and are not this mark.
- `## Seen on` (optional): packages where the mark was observed. A sighting does not say the product is kosher.

The three `symbol-demo-*` entries are invented marks kept for demonstration; they show the layout and are not rulings.

Optional: `## Broader ruling`, `## Background` (links to guide sections), `## Pictures` (see [How to add pictures](guide-adding-pictures.md)).

## Before the pull request

Run `just check`; it must pass. Related conventions: [How to add an ingredient](guide-adding-ingredients.md), [How to add a brand](guide-adding-brands.md), [How to add a product](guide-adding-products.md), and the overview in [How this knowledge base is organised](getting-started.md).
