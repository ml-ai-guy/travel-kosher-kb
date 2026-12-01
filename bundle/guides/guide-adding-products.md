---
type: GuideSection
title: "How to add a product"
description: "Convention for Product entries (not yet used): file bundle/products/product-<brand>-<product>.md with a stale_after date because recipes change, an English summary, an Also known as line with local-script names and the E-numbers on the label, the Hebrew ruling under ## Ruling, its territories and category under ## Applies to, and its brand under ## Broader ruling."
tags: [guide, convention, product]
status: draft
generated: {by: "agent:travel-kosher-converter/1", at: "2026-11-30"}
sources:
  - {id: travel-kosher-kb, title: "travel-kosher-kb repository: entry conventions", resource: "https://github.com/ml-ai-guy/travel-kosher-kb"}
---
English summary: how to add a Product entry, one entry per product (one item a traveller can pick off a shelf) that the Rabbi's team rules on. Version 1 of the knowledge base has no Product entries; the products the guide names stay inside the rulings where the guide prints them. This page fixes the convention so the first Product entry follows it.

Also known as: product, food product, item, grocery, supermarket product, מוצר, מוצרים, מוצר מזון, סופרמרקט, produit, producto, Produkt, Lebensmittel

## Where it goes

- Folder: `bundle/products/`. Filename: `product-<brand>-<product>.md`, ASCII, lower case, words joined by hyphens (for example `product-<brand>-instant-coffee.md`). The `product-` prefix keeps the ID unique across the whole bundle.
- Add a line for it to `bundle/products/index.md`: `* [Title](product-<brand>-<product>.md) - <description>`.
- Never rename or delete an entry once it is on `main`; retire it in place with `status: deprecated` (for example when the product is withdrawn or its recipe changes and the ruling no longer holds).

## Frontmatter

- `type: Product`, `title` (brand and product name as printed), `description` (one sentence with the ruling and its conditions), `tags`.
- `stale_after: YYYY-MM-DD` is required: recipes change, so a product ruling must be checked again. Use the date the label was checked plus at most one year, unless the Rabbi's team says otherwise. A stale entry is still served, so keep the date honest.
- `status: draft`. An agent never writes `verified`; a person on the team approves anything that states or changes a ruling.
- `generated: {by: "agent:<name>/<version>", at: YYYY-MM-DD}` when an agent wrote it.
- `sources`: where the ruling comes from: the guide (`id: guide-2024`, with page) or the Rabbi's team (person or issue, and the date the label was checked).

## Required body

1. A line starting `English summary (not the ruling):` that states the ruling in English with every condition and exception of the Hebrew (which flavour or size, made in which country, which kosher symbol must be printed, dairy or parve, Pesach).
2. A line starting `Also known as:` with the product name in Hebrew, as printed in Latin letters, and in every local script it is sold under (Cyrillic, Greek, Arabic, Thai, Chinese, Japanese and so on), the generic name in English, French, Spanish and German, and the E-numbers on its label that matter to the ruling (for example `E120`, `E471`).
3. `## Ruling`: the ruling in Hebrew, copied exactly from its source, with the source's own footnotes under it. Do not paraphrase. If the text is copied from the guide, add `Product` to the checked types in `tools/kb/verbatim.py` (with a test) before the first entry.
4. `## Applies to`: a link to each territory where the ruling holds (`../territories/global.md` if everywhere) and to the category in `../categories/`. If no category fits, add one to `tools/data/categories.tsv` and run `just gen-graph`.
5. `## Broader ruling`: a link to the product's brand entry in `../brands/` if there is one, and to the category-and-territory rulings in `../rulings/` that it narrows. The product's own ruling is the most specific one and governs.

Optional: `## Background`, `## Pictures` (see [How to add pictures](guide-adding-pictures.md): a picture of the package helps a traveller find the product on the shelf, especially where the script is not Latin).

## Before the pull request

Run `just check`; it must pass. Related conventions: [How to add a brand](guide-adding-brands.md), [How to add an ingredient](guide-adding-ingredients.md), [How to add a kosher symbol](guide-adding-kosher-symbols.md), and the overview in [How this knowledge base is organised](getting-started.md).
