# Writing a design: the extension point

A design is a Python module and a stylesheet. The build loads every `tools/cv-tailor/designs/*.py` at start-up and embeds every `tools/cv-tailor/assets/*.css` in every page. `tools/cv-design/scripts/new_design.py` writes a working pair; `designs/scrapbook.py` and `designs/tn-b.py` are finished plugins. In the rest of this page `<key>` is the design's key (`scrapbook`) and `<p>` is the short class prefix its stylesheet uses (`sb`).

## The module

```python
def register(cv):                       # `cv` is the build module (build_cv.py)
    cv.add_design(
        "<key>", "Title shown in the switcher",
        lambda m, brk: design(cv, m, brk),
        folder=None,                    # the design's folder in the output; default: the key
        fonts=[("Poppins", "600", "poppins-600.woff2")],   # (family, weight or range, file in bank/assets/fonts/display/)
    )

def design(cv, m, brk):                 # returns one string of HTML per A4 page
    ...
```

`add_design` refuses a key that is already registered. A syntax error or an exception in a design stops the build with a traceback (under `serve`, the page shows it). `serve` restarts when a design module changes and reloads when a stylesheet does.

## The model `m`

Built from the bank and the recipe. Strings that are HTML are already escaped (`**x**` is `<strong>`); anything read from `m["b"]` is raw and needs `cv.esc`.

| Key | What it is |
|---|---|
| `m["b"]` | the bank's raw `basics`, including `name`, `location`, `email`, `phone`, `education`, `languages`, `interests` and optional social links |
| `m["labels"]` | section names in the recipe's register: `profile`, `experience`, `skills`, `education`, `languages`, `interests`, `additional` |
| `m["headline"]`, `m["profile"]`, `m["status"]` | the recipe's title, the intro paragraph, and the one line under it (`""` when null); HTML |
| `m["contact"]` | HTML: location, phone, email and links as icon plus text, in `<span>`/`<a>` children of whatever element you give class `contact` (styled in `cv.css`: wrap it in `<p class="contact">`) |
| `m["contact_items"]` | individual HTML contact items for a stacked contact block, including optional extra social links |
| `m["avatar"]` | the portrait as a data URI, or `""` when the recipe has no photo or the file is missing. Use `cv._avatar(m, "cls")` rather than building the `<img>` |
| `m["roles"]` | the jobs as they print, a list of dicts (below). Use `cv._split(m, brk)` to get page 1 and page 2 |
| `m["skills"]` | `(label, html)` pairs from the recipe's `skills`; `m["skills_short"]` is the one-line list |
| `m["education"]` | `(degree, school, years)` HTML triples; `cv._edu(m)` renders them |
| `m["extras"]` | `(label, html)` for languages and interests (or one merged "Additional"), in the recipe's order |
| `m["numbers"]` | `(value, label)` pairs, the recipe's short set (four) |
| `m["numbers_pane"]` | `(value, label, company)` triples, the longer set, with the company each figure comes from |
| `m["figures"]`, `m["figures_style"]` | the pane figures as `{id, value, label, company, chart}` mappings; `chart` is optional raw metadata from the bank, and the style is `charts`, `live` or `plain` |
| `m["pages"]` | 1 or 2. For 1, return one sheet and put everything on it |
| `m["fonts"]`, `m["hand"]` | the name fonts the bank lists (`id → {label, path, thin}`) and whether the recipe wants the lettered name |
| `m["recipe"]`, `m["ws"]` | the recipe's dict and the workspace folder |

A job `r` in `m["roles"]`: `r["head"]` (company, note and title as `<div class="head">`), `r["ctx"]` (scope and context as `<p>`s, may be `""`), `r["body"]` (the bullets, groups or table as HTML), `r["d0"]` and `r["d1"]` (start and end), `r["span"]` ("Mar 2025 – present"), `r["company"]`, `r["title"]`, `r["note"]`, `r["context_txt"]`, `r["scope_txt"]`, and `r["cont"]` (true for the second half of a job that continues on page 2).

## Helpers on `cv`

| Helper | Use |
|---|---|
| `cv.esc(s)`, `cv.md(s)` | escape; escape and turn `**x**` into `<strong>x</strong>` |
| `cv._split(m, brk)` | `(page-1 roles, page-2 roles)`; `brk` is the index of the last role on page 1, `None` on a one-page recipe |
| `cv._role_box(r, cls="r")` | a job as `<article class="r [cont]"><header class="r-head">head and <p class="r-when"></header>ctx body</article>`; the shared box styles are in `assets/designs.css` |
| `cv._fact_rows(pairs)` | `<div><dt>label</dt><dd>text</dd></div>` rows for a `<dl>`, e.g. `cv._fact_rows(m["skills"])` |
| `cv._edu(m)` | the education entries as `<p>`s |
| `cv._closing_sections(m, tag, cls)` | languages and interests as one `<section>` each |
| `cv._avatar(m, cls)` | the portrait `<img>` (empty string without a photo) |
| `cv._foot(m, n)` | the page footer (`Name, CV` and `n of 2`); empty on one-page recipes. Call it as the last child of a two-page sheet |
| `cv.name_svg(font_path, lines, angle=, jitter=, colors=, attrs=, par=)` | the name as vector outlines; `colors=[…]` cycles colours per glyph. Returns `(svg, aspect)`. Always put a text copy of the name next to it |

## HTML and CSS conventions

- **Scope.** Everything in `assets/<key>.css` sits under `.d-<key>` (the build gives the design's `<main>` the classes `sheets d-<key>`; each page is `<article class="sheet">`), and the variables are set on `.d-<key>`. A rule outside it can change every other design.
- **The sheet.** `.sheet` is A4 with `overflow: hidden`, `display: flex; flex-direction: column`. Set its `padding` and `background`. Let your page body be `flex: 1 0 auto` so a page that is too full overflows and the fit check sees it; `.foot { margin-top: auto }` pushes the footer down.
- **Classes you get styled for free** (from `cv.css`): `contact` (flex row of icon items), `ic` (the line icon: set its `color`), `status` (a pill), `head`, `pos`, `scope`, `context`, `group` (a bullet group's label), `aod` (the achievement/outcome/drivers table), `foot`, `when`. Restyle them under `.d-<key>`; set `max-width: none` on `.scope`, `.context` and `.pos` if you give them a wide column.
- **The photo toggle** puts `ph-classic` or `ph-none` on `<body>`: `.ph-none .d-<key> .<p>-photo { display: none; }`, and make the layout close up without it.
- **The lettered name** needs this to stay real text for screen readers and PDF parsers:
  ```css
  .d-<key> .<p>-name .name-text { display: block; height: 0; overflow: visible; color: <the paper colour>; font-size: 20pt; line-height: 1; white-space: nowrap; }
  .d-<key> .<p>-name svg { display: block; width: 100%; height: 100%; overflow: visible; }
  ```
  with `<h1 class="<p>-name"><span class="name-text">Name</span>{svg}</h1>`.
- **Narrow screens.** Copy the `@media screen and (max-width: 235mm)` block of `scrapbook.css` or the starter: set `--z: 1.4` and the five `--text-*` print sizes on `.d-<key>`, `.sheet { zoom: 1.4; font-size: 9.15pt }`, stack the grids, hide a continued job's heading (`.r.cont > .r-head { display: none }`). Without the explicit `font-size`, text that inherits the body's size is 40% too large.
- **Scrollable strips.** Mark an intentional horizontal scroll region with `data-scroll-region="Accessible label"`. The toolbar script makes it a labelled, keyboard-focusable group when the selected design's region actually overflows.
- **Fonts.** Name the file in `register(…, fonts=[…])`; the build embeds it as base64, so the HTML is self-contained. Put the licence text next to the file.

## What a recipe does with it

`design: <key>` in a recipe makes it the version's own design (exported by `--pdf`); `designs: [a, b]` limits the switcher. Without `designs`, every design is built and offered when it fits. The folder in the output is `<out>/<recipe>/<folder>/<First>-<Last>-CV.pdf`. `build_cv.py cv … --designs <key>` builds only yours, and `preview.py <key>` does that and takes pictures.

## Mistakes seen

- A rule without `.d-<key>`: it restyles `plain` or the newspaper.
- `min-height: 0` or a fixed height on a page body: text is clipped and the fit check says `fits`.
- Content only in an absolutely positioned element, or text drawn in an image or SVG without a copy.
- A hand-picked colour that is 3:1 on the paper: run `palette.py --accent`.
- A page that fits only because bullets were removed from the recipe.
- Missing `font-size` under `zoom`: the phone page has two text sizes.
- Hard-coded words beyond decoration (a tagline, a skill bar): not on the bank, so not on the CV.
