# Approach

## Goal

A CV that can be retargeted per job in minutes without ever drifting from the facts: one bank of verified achievements, a small recipe for each version, and a build that checks every version fits its page.

The `.example` files in `bank/` describe a fictional candidate, Morgan Vale, with invented employers and figures. Copy them to the ignored local paths using the README's Quick start. Use those paths for a real bank.

## Principles

- **One source of truth.** Every sentence on every CV comes from `bank/bank.yaml`. Fix a fact once; every version inherits it on the next build.
- **Never invent.** No metric, title, date, team size or employer detail that the candidate did not state. Inferred wording is marked `needs-confirm` until they confirm it.
- **Results first.** A bullet opens with what changed and the number, then how. Responsibilities live in the role's scope line, not in bullets.
- **Exact numbers.** Figures are quoted with their base (6% to 19%, 9 of 14 pilots), not as "about 3x". A figure in a profile or a figures pane must restate a verified achievement.
- **Local norms.** Two pages, factual, tailored per application, location and contact on the first line, photo optional, readable by applicant tracking systems. Consulting: one page, plain, quantified, older roles compressed.
- **Machine-readable.** All text is real text in the PDF in a sensible reading order; the hand-lettered name has a text copy so parsers read it first. The plain design exists for portals that parse CVs into fields.

## The bank (`bank/bank.yaml`)

| Section | What it holds |
|---|---|
| `taxonomy` | Capability tags (`caps`) and role-fit tags (`fits`) used to rank entries against a job |
| `basics` | Name, contact, location, languages, interests, education |
| `labels` | Section names per register: formal, colloquial, consulting |
| `name_fonts` | The fonts the hand-lettered name can use (blueprint and cards), as files in `assets/fonts/name/` |
| `headlines`, `profiles` | Alternative titles and intro paragraphs, each tagged with the roles they fit |
| `roles` | Per employer: company, `note` (formerly / now part of), title, dates, `context` (what the company is), `scope` (the candidate's remit, shown as a subtitle) and optional `scope_<key>` lines a recipe picks with `scope: <key>` |
| `achievements` | 27 entries in the example. Each has variants (`i` first person, `we` team voice, `consulting`, `deployed` for forward deployed roles, `technical` for readers who are engineers, `aod` achievement/outcome/drivers), tags (`caps`, `mode`, `fits`, `keywords`), a `status`, a `rating` from 1 to 10 for how strong the point is on a CV, and what is `missing` |
| `numbers` | 16 figures. Each restates one achievement (`from`) and is printed with that achievement's company. `kind` (b2b, selfserve, growth, ops) helps balance a set and is not printed |
| `number_sets` | A starting set of figures per target role |
| `skills`, `skills_short` | Skill lines (label + text) and one-line skill items |
| `gaps` | Open questions; answering one closes a hole that target roles screen for |

Status in the example: 24 verified, 2 needs-confirm, 1 needs-number.

### Writing an entry

Start with `i`: verb first, outcome and number early, at most two lines on A4, numbers in `**bold**`. Add `we`, `consulting` and `aod` when the entry will be used in those versions. `verified` only when the candidate stated the fact and the number themselves.

## Recipes (`bank/recipes/*.yaml`)

A recipe picks a headline, profile, voice, label register, which entries appear under each role (flat list, named groups, or an achievement/outcome/drivers table), the figures to feature, the skills lines, the design and the page count. Schema: `tools/cv-tailor/references/recipe-schema.md`. Role archetypes and what each target screens for: `tools/cv-tailor/references/archetypes.md`.

The three examples:

| Recipe | Written for | Design |
|---|---|---|
| `default` | A staff-level AI platform role (`jobs/lumen-harbour-staff-pm-agent-platform.md`) | blueprint |
| `growth-platform` | A growth role (`jobs/tidewater-commerce-senior-pm-growth-platform.md`) | newspaper |
| `ai-delivery-consulting` | A consulting firm, one page (`jobs/palisade-reed-ai-delivery-consultant.md`) | plain |

## Build

`build_cv.py` turns bank + recipe into finished HTML pieces, lays them out in each design, and fit-checks every design in headless Chromium. It chooses where page 1 ends per design: the recipe's preferred break, then every role boundary, then splitting a role's bullets across pages, and it pulls bullets back onto page 1 when they fit so pages do not end in white space. Designs that fit appear in the page's switcher; `--pdf` exports the recipe's design and `--pdf-all` every design that fits.

Output is a folder per version and, inside it, a folder per design; every PDF is named `<First>-<Last>-CV.pdf`. `serve` builds into `bank/out/` by default, serves it at `http://localhost:8765/` and rebuilds on changes to the bank, a recipe, an asset or the tool. `artifacts/cvs/` is reserved for the tracked fictional demo.

## Designs

| Key | Design | Use |
|---|---|---|
| `blueprint` | Cobalt line-work on grid paper: hand-lettered name beside a profile box, wide experience column, side column of skills, a band of four figures | General versions |
| `cards` | Plum on cream: header card with a plain upright name, number tiles, each job on its own card with room around it | Employers that read a CV as a set of short proofs |
| `news-a` | Newspaper broadsheet: nameplate, lede, career strip, two-column experience, figures pane | Growth and design-minded companies |
| `scrapbook` | Taped polaroid, "Hello! I’m", multicolour lettered name, mono profile, diamond bullets | Creative fields, warm and personal applications |
| `plain` | Single column, no decoration | Application portals that parse CVs, consulting one-pagers |

The hand-lettered name of `blueprint` (and the multicolour name of `scrapbook`) is drawn from a vector name font (`name_fonts`), tilted glyph by glyph, with a text copy of the name underneath. The cards design keeps a plain upright name on purpose.

### Designs of your own

A design is a Python module in `tools/cv-tailor/designs/` and a stylesheet in `tools/cv-tailor/assets/`; the build loads every one without being edited (`add_design` in `build_cv.py`). The `cv-design` skill (`tools/cv-design/`) makes them: a short interview about the feel, fourteen design features to choose, a working starter, colours found with Colormind and The Color API and checked for contrast, and a preview script that shows the page, the page without a photo and a phone-width page after every round. Scrapbook is the first design built this way.

## Tailoring a version to a job

A posting lists what the employer wants already proven. The full workflow is `tools/cv-tailor/SKILL.md`, Workflow A; what each role family screens for is in `tools/cv-tailor/references/screening.md`.

1. Save the job description in `bank/jobs/`.
2. Check the hard filters first (years, managing product managers, degree, language, domain, production code) and give a fit read: strong, reachable, stretch or blocked. Filters are named, not hidden, and wording cannot fix one.
3. Table the requirements in the posting's words: the proof that employer would expect, and the verified entries that give it or GAP.
4. `rank --jd` for a first ordering, then judgement on the three requirements the job weighs most.
5. Copy the closest recipe; create a new version only when the evidence differs. Put the proof for the top three in the top third of page 1 and choose the figures that employer measures. The build orders each job's bullets by their rating in the bank: the three strongest open, the fourth closes. `order` shows the result.
6. Build, fix the fit by dropping the lowest-ranked items first.
7. Report the fit read and coverage per requirement, and ask for the missing facts: at most five questions, each tied to a CV line.

## Decisions

- One file name for every PDF, `<First>-<Last>-CV.pdf`, in a folder per version and design, so a file sent to an employer never names the variant.
- Figures carry the company they come from, not a category. A label such as "B2B" invites a reader to skip figures outside their own category; a company name ties the number to a job on the page.
- A figure is stated at its real scope: one onboarding step, not the funnel; a pilot count beside the conversion rate. A claim whose terms are unclear is printed in its plainest form and kept off the profile and the figures until it is clarified.
- The page does not shrink to fit: a design that overflows is left out of the switcher, and a recipe whose own design overflows fails the build with exit code 2.
- Fonts are open-licence only (Literata for text, Archivo Black, Montserrat and Playfair Display for the newspaper, Caveat Brush, Kalam and Permanent Marker for the lettered name, Poppins and DM Mono for the scrapbook); each licence sits beside its font file.
- The cards design carries a plum accent chosen with the palette tool (Colormind and The Color API suggested the lilac, thistle and plum family for its cream paper), deepened to 7:1 or more; its name and title are plain upright type, and its pages keep wide margins and a clear gap between cards, which costs about one bullet per page compared with a dense layout.
