---
type: GuideSection
title: "How to add pictures"
description: "Convention for pictures (none yet, and not published yet): files in assets/<entry-id>/ beside the bundle folder, added in the same pull request as their entry, referenced under a ## Pictures heading; text stays the answer and the picture helps find a product on the shelf."
tags: [guide, convention, pictures]
status: draft
generated: {by: "agent:travel-kosher-converter/1", at: "2026-11-30"}
sources:
  - {id: travel-kosher-kb, title: "travel-kosher-kb repository: entry conventions", resource: "https://github.com/ml-ai-guy/travel-kosher-kb"}
---
English summary: how to add a picture to an entry, for example the package of a product or a kosher symbol. Pictures are not published yet: only `.md` files under `bundle/` reach the knowledge base today, so a picture is kept in the repository for the day it can be served. Version 1 has no pictures. This page fixes the convention so nobody invents another.

Also known as: picture, pictures, photo, photograph, image, package photo, label photo, תמונה, תמונות, צילום, צילום אריזה, photo, image, foto, imagen, Bild, Foto

## Why pictures

A picture is there to help a traveller find the product on the shelf, especially where the label is not in Latin script. The text of the entry is always the answer: every fact a picture shows (the name as printed, the kosher symbol, the E-numbers that matter) must also be written in the entry, in its `Also known as:` line and its English summary.

## Where pictures go

- In a folder `assets/<entry-id>/` at the root of the repository, beside `bundle/` (not inside it). `<entry-id>` is the entry's filename without `.md`, for example `assets/product-<brand>-<product>/`.
- File names: short, ASCII, lower case, hyphens, saying what is shown (`front.jpg`, `back-label.jpg`, `kosher-symbol.png`). Use `.jpg` or `.png`, large enough to read the label and small enough to review (under about 1 MB).
- Add the pictures in the same pull request as their entry, never on their own.
- Only pictures you may share: your own photos of a package or label. No people, no faces, no receipts or personal details.

## How the entry refers to them

Under a `## Pictures` heading at the end of the entry, one line per picture with a short caption in English, linking with a relative path from the entry's folder, for example from `bundle/products/`:

```
## Pictures

- ![Front of the package](../../assets/product-<brand>-<product>/front.jpg)
```

## Not published yet

The knowledge base publishes only Markdown files under `bundle/`, so these pictures are not served to the chat today. How they will reach travellers is decided later; until then the `## Pictures` section only records them. See also [How to add a product](guide-adding-products.md), [How to add a kosher symbol](guide-adding-kosher-symbols.md) and [How this knowledge base is organised](getting-started.md).
