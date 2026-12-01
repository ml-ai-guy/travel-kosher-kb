---
type: Guide
title: "How this knowledge base is organised"
description: "Start page: what each folder holds, how files are named (<category>-<territory> for rulings, -global meaning abroad, never Israel), the rule that the most specific ruling governs, and how to report a wrong or missing answer with the issue forms."
tags: [starter, guide, conventions]
status: draft
generated: {by: "agent:travel-kosher-converter/1", at: "2026-11-30"}
sources:
  - {id: travel-kosher-kb, title: "travel-kosher-kb repository: entry conventions", resource: "https://github.com/ml-ai-guy/travel-kosher-kb"}
---
This knowledge base holds the kashrut and Shabbat guidance for Israelis travelling abroad from the guide "כשרות בחו״ל" (2024 edition) by Rabbi Oren Duvdevani, head of the Tzohar kashrut system, with Part 2 on Shabbat abroad by Rabbi David Stav and Rabbi Avraham Stav (Tzohar), published with their permission. The Hebrew of every ruling is the guide's own text, copied exactly; the English beside it is a summary written by an agent and is never the ruling. Every entry is a draft that the Rabbi's team has not yet reviewed one by one.

Also known as: getting started, start here, how to use, conventions, כשרות בחו"ל, kashrut abroad, kosher travel, kosher abroad, שבת בחו"ל, Shabbat abroad, Tzohar, צהר

## Folders

- [Rulings](../rulings/index.md) (`bundle/rulings/`): one decision for one category in one territory, only where the guide rules. The `## Ruling` section is the guide's Hebrew with its footnotes; `## Applies to` links the territory and the category; `## Broader ruling` links the next broader rulings; `## Background` links the guide section that explains it.
- [Guides](index.md) (`bundle/guides/`): the guide's explanations and background (`guide-…`), and these pages on how the knowledge base works.
- [Territories](../territories/index.md) (`bundle/territories/`): every country, the country groups the guide rules on (for example the EU, Eastern Europe, the Far East, Latin America), the continents and `global`. Each links to the wider territories it belongs to.
- [Categories](../categories/index.md) (`bundle/categories/`): the products and topics rulings are filed by (milk, bread, beer, fish, kashering, flights, Shabbat in a hotel …). Each links to its broader category.
- [Fish species](../fish/index.md) (`bundle/fish/`): every species on the guide's list of kosher fish, with Hebrew, English and Spanish names.
- [Ingredients](../ingredients/index.md), [Kosher symbols](../symbols/index.md), [Brands](../brands/index.md) and [Products](../products/index.md): empty in this version; how to add them is in [How to add an ingredient](guide-adding-ingredients.md), [How to add a kosher symbol](guide-adding-kosher-symbols.md), [How to add a brand](guide-adding-brands.md), [How to add a product](guide-adding-products.md) and [How to add pictures](guide-adding-pictures.md).

## Naming

- A ruling is named `<category>-<territory>`, for example `milk-eu`, `bread-italy`, `shabbat-elevator-global`. A rule the guide gives without naming a place is `<category>-global`.
- `global` means abroad (חו"ל), wherever the traveller is outside Israel. This knowledge base does not answer questions about keeping kosher or Shabbat in Israel; Israel is a territory only so that the map of countries is complete.
- A place the guide gives no rule for has no ruling file; the known gaps are listed for the Rabbi's team in `eval/not-covered.md` in the repository.
- Other entries carry a prefix: `guide-` for guide sections, `fish-` for fish species, and later `ingredient-`, `symbol-`, `brand-` and `product-`. Territories and categories use the bare English name (`portugal`, `dairy`).

## Which ruling governs

The most specific ruling on both graphs, territory and category, governs. Broader rulings give context. When two rulings are equally specific, both apply and the answer should say so (they are listed in [eval/ties.md](https://github.com/ml-ai-guy/travel-kosher-kb/blob/main/eval/ties.md)).

## Reporting a wrong or missing answer

Open an issue in the repository (https://github.com/ml-ai-guy/travel-kosher-kb/issues/new/choose) with one of its three issue forms:

- **Wrong answer**: the knowledge base gave an incorrect or outdated answer. Give the question you asked, the answer you received, what the answer should say and how you know.
- **Missing knowledge**: the knowledge base could not answer, or has no document on the subject. Give the question you asked, what is missing and where the knowledge can be found.
- **Update**: a document is out of date because something has changed (for example a product's recipe or a kosher agency). Name the document, what changed, the source of the change and, if it is not yet in force, the date it takes effect.

Do not include passwords, keys or personal data. A maintainer reviews each issue; an agent may then propose the change as a pull request, and a person on the Rabbi's team approves anything that states or changes a ruling.
