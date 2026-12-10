---
name: cv-design
description: Create your own CV design for the CV studio build tool by iterating over design features and the feel the person wants. Use when the user says "design my own CV", "I want a CV that feels like…", "make a new template or layout", "restyle the CV", "something like this reference", or wants different colours, typography, name treatment or spacing for a design. Not for changing what the CV says (that is the cv-tailor skill): a design arranges the same words, it never changes them.
---

# Create your own CV design

A **design** is one way to arrange the pieces the build already made from the bank and a recipe: the name, the headline, the profile, the jobs, the skills, the figures. You define a feel, turn it into concrete design features, build a first page, look at it, and change one decision at a time until it feels right. The words and facts never change; they come from `bank/bank.yaml`.

A design is two files, loaded without editing the build tool:

```
tools/cv-tailor/designs/<key>.py     arranges the pieces into A4 sheets and registers itself (register(cv) → cv.add_design(...))
tools/cv-tailor/assets/<key>.css     its styles, every rule under .d-<key>
```

`tools/cv-tailor/designs/scrapbook.py` and `assets/scrapbook.css` are a finished example of the same mechanism. The blueprint, cards, newspaper and plain designs are the other references (`build_cv.py`, `assets/designs.css`, `assets/news.css`, `assets/cv.css`).

## Tools

All from the project root. Python needs the same packages as the build: `uv run -q --with pyyaml --with fonttools --with brotli --with playwright==1.65.2 python <script>`.
On a fresh CV studio checkout, follow the README's Quick start to copy the example inputs before previewing a design.

| Script | What it does |
|---|---|
| `tools/cv-design/scripts/new_design.py <key> "<title>" [--feel "…"]` | Writes the two files from a working starter (name and contact on top, profile, figures, jobs left, side column right). The first build already shows a page. |
| `tools/cv-design/scripts/preview.py <key> [--recipe default]` | Builds one recipe in your design (even while it overflows), prints the fit line, and writes `page-1.png`, `page-2.png`, `nophoto-1.png`, `phone-top.png`, `phone.png` and the PDF into `/tmp/cv-preview`, plus the first lines of the PDF text. **Look at the images after every round.** |
| `tools/cv-design/scripts/palette.py --paper "#hex" [--card "#hex"] [--accent "#hex"]` | Asks Colormind and The Color API for colours that go with your paper colour, makes each text-safe (WCAG contrast, default 4.5:1), derives a soft tint, and prints the CSS variables. With `--accent` it only checks a colour you chose. |
| `build_cv.py serve --workspace bank --port 8780` | The live site in `bank/out/`: it reloads when the design's Python or CSS changes, so you can keep a browser open while you edit. |

## The loop

1. **Find the feel (ask, do not guess).** Run the interview below in at most three short rounds. Offer concrete either/or choices rather than open questions; use the `ask` tool when you have it. Write the answers down as a brief in the design's docstring (the starter has the fields).
2. **Turn the feel into features.** Walk `references/design-features.md` (fourteen features, each with the options and the knob that sets it here) and `references/feel-to-features.md` (feels mapped to bundles of features). Choose a value for every feature, in one table, and show it to the person before building: "calm and editorial means a narrow measure, a serif display face, one muted accent, hairline rules, no boxes. Right?"
3. **Pick the nearest existing design** to learn from (`scrapbook.py` for a head-and-columns layout with decoration, `designs.css` for boxes and cards, `news.css` for a dense multi-column page) and read its code before writing yours.
4. **Scaffold, then colour first.** `new_design.py`, then fix the palette with `palette.py` for the paper colour you chose and put the variables at the top of the CSS. Colour carries most of the feel; settle it before spacing.
5. **Iterate.** Run `preview.py`, read the PNGs, and change **at most three features per round**. After each render tell the person what changed and ask one question: closer or further from the feel, and what is the one thing that feels off. When they are unsure, show two variants side by side (build each under its own key, delete the loser).
6. **Run the gates** below. A design that looks right but fails a gate is not done.
7. **Finish.** Point a recipe at it (`design: <key>` or list it under `designs:`), run `lint`, and rebuild (`build_cv.py all --workspace bank --pdf-all`). For a design shipped with CV studio, add it to the README's table and commit the design files. If you update the public demo, commit only fictional `.example` inputs and output generated from them. Keep personal recipes and builds local.

## The interview

Round 1, purpose (two or three questions): who reads it and how (a person on paper or screen, an applicant tracking system, both); the field and the level (a design studio and a bank want different pages); one thing it must do (get a skim-reader to the numbers, show personality, look dependable). Ask whether there is a CV, a website, a poster or a brand whose feel they like, and have them show it. From a reference, note the features (layout, type, colour, shapes, density) and reproduce the feel, never the artwork, a proprietary font or a logo.

Round 2, feel (three or four either/or questions, each with a picture or a sentence): quiet or loud; warm or cool; sharp edges or soft; dense or airy; a plain name or a lettered one; a photo or none; one colour or several. Then three adjectives. Map them with `feel-to-features.md`.

Round 3, after the first render: what is the first thing your eye goes to; what feels too much; what feels missing. Never ask a question you can answer by looking at the page.

## Gates (every design, before it is done)

- **Fit.** `preview.py` says `fits` for the two-page recipes in `bank/recipes/`, and the one-page path (`pages: 1`) builds, even if it overflows: say by how much. A page never shrinks to fit: the sheet stays A4 and the fit check measures it.
- **Real text.** `pdftotext` of the PDF shows the name first or early, the profile, every job and every figure. Nothing is an image of text; the lettered name has a text copy under it (copy the `.name-text` pattern).
- **Contrast.** Every text colour reaches 4.5:1 on its background (3:1 for text of 18 pt or bold 14 pt and larger). Check with `palette.py --accent`. Decoration may be lighter.
- **Photo toggle.** With the Photo box off (`nophoto-1.png`) the page closes up without a hole.
- **Phone.** `phone.png` and `phone-top.png`: one column in reading order, text at a size you can read (16 px or more), no sideways scroll (`preview.py` says so).
- **Print.** Backgrounds and tints survive printing (`print-color-adjust: exact` is already set for every sheet); no shadow or colour is the only thing carrying meaning.
- **Fonts.** Open-licence fonts only, shipped as woff2 under `bank/assets/fonts/display/` with their licence text beside them; never a font you merely have installed.
- **Words.** The design adds no claim, number or label that is not on the CV. Section names come from the bank's labels; a heading the design adds ("By the numbers", "Hello! I’m") is decoration and must be true to the page.
- **Quotes and dashes.** Curly apostrophes and quotes in any text the design adds.
- **Lint and build.** `lint` passes and `all --pdf-all` builds without an error.

## Rules

- Change the design's files only: `designs/<key>.py`, `assets/<key>.css`, fonts. Do not edit `build_cv.py` for a design; if the extension point lacks something, say what, and add it to the tool separately.
- Scope every CSS rule under `.d-<key>` and every variable on `.d-<key>`: nothing may leak into the other designs.
- Never edit a file under `artifacts/`; rebuild it.
- Never put skill percentages, star ratings or bars of "proficiency" on a CV: they claim a number the bank cannot back.
- Keep a short record of the decisions in the module docstring (feel, layout, type, colour, photo) and update it when a decision changes.
