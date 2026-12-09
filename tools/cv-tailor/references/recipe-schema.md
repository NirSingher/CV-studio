# Recipe schema

A recipe is one CV version. Copy the closest file in `recipes/` and change what the job needs. The file name becomes the version's folder in the output.

```yaml
name: Growth Platform PM, Tidewater Commerce   # free text
headline: growth                    # key in bank.yaml → headlines
profile: growth                     # key in bank.yaml → profiles
voice: i                            # i | we | consulting | deployed | technical   (missing variants fall back to i)
labels: colloquial                  # formal | colloquial | consulting
style: ink                          # ink | plain; plain makes `plain` the default design
design: news-a                      # design shown first and exported by --pdf: blueprint | cards | news-a | scrapbook | tn-b | plain | one of your own
designs: [blueprint, news-a, plain] # optional: limit the designs offered in the switcher (default: every design)
numbers: [activation, seat-activation, invite, mau]   # keys in bank.yaml → numbers: the short set, four ids, for the numbers band (blueprint), the tiles (cards) and the side list (scrapbook)
numbers_pane: [activation, seat-activation, invite, mau, pricing, default-model, teacher-use, pilots]   # the newspaper and tall-name figures panels; start from bank.yaml → number_sets.<role>
skills_short: [Funnel and cohort analysis, ...]   # optional sidebar list (newspaper and tall name); omit to use the bank's list, [] to use the labelled skills below
compact: false                      # true tightens type and spacing; use for one-page versions
photo: true                         # false leaves the portrait out of every design
photo_position: classic             # optional: none starts with the photo hidden but lets readers reveal it
figures: charts                     # tall-name figures: charts (boxed sparklines) | live (illustrative curves) | plain (no box or chart)
kicker: true                        # newspaper: the "Curriculum vitae · place, month" line above the name; false removes it
status: Open to Senior Product roles in growth and platform   # one line under the intro; null hides it
pages: 2                            # 1 or 2
break_after: brindlewood            # preferred role to end page 1; each design may move it, or continue a role on page 2, to fit
aod_labels: [Achievement, Outcome, Drivers]   # column labels when a role uses structure: aod
name_style: hand                    # hand (default): vector lettering of the name in blueprint (and the multicolour name of scrapbook) when the bank lists name_fonts; text: plain type
name_font: caveat-brush             # key in bank.yaml → name_fonts shown first (the toolbar's Name menu lets a reader change it)
roles:                              # in display order
  - id: fernhollow                  # key in bank.yaml → roles
    structure: groups               # flat | groups | aod
    voice: we                       # optional per-role override
    hide_context: false             # hide the one-line company description
    hide_scope: false               # hide the scope subtitle
    scope: builder                  # optional: print the role's `scope_builder` line instead of `scope`
    groups:                         # structure: groups
      - label: Agent quality and tooling
        items: [fernhollow-eval-gate, fernhollow-default-model]
      - label: Growth, revenue and discovery
        aod: true                   # render this one group as an achievement/outcome/drivers table
        items: [fernhollow-activation, fernhollow-pricing]
  - id: brindlewood
    items: [brindlewood-seat-activation, brindlewood-eval-suite]   # structure: flat (default) or aod. Which bullets, not their order: the build orders them by `rating` (ties keep this order)
skills: [growth, data, hands-on]    # keys in bank.yaml → skills
sections: [additional]              # or [languages, interests]; [languages] leaves Interests out of every design
```

`voice: deployed` is the forward-deployed wording: the customer's problem, what the candidate built or ran, what changed. An entry without a `deployed` variant prints its `i` text.

`voice: technical` is the wording for readers who are engineers: engineer-type roles, and product roles at developer-infrastructure companies. It says what the candidate built, defined or decided and who built the rest, with the stack and the production terms named in the posting's words. It falls back to `i` too.

`voice: consulting` is client-impact wording; with it a role prints its `context_consulting` line when the bank has one.

Group labels are free text. A recipe's group labels are part of its framing: "Agent quality and tooling" and "Growth, revenue and discovery" for a general version, "Growth and activation" and "Strategy and lifecycle" for a growth role.

The build orders bullets by the bank's `rating`: for a flat role with more than four bullets, the three strongest open and the fourth-strongest closes where dependencies allow. Shorter roles run strongest first. Ties use recipe order to choose the opening and closing points. Groups stay in their listed order and are rated within each group. Set `after: <id>` on a bank entry to keep it behind its parent when both appear in the same list. The parent must belong to the same role and must not itself follow another entry. Run `order` to see the printed result.

## Designs

| Design | Look | Best for |
|---|---|---|
| `blueprint` | Framed grid in cobalt on grid paper: the name hand-lettered in two staggered lines beside a profile box with the portrait, a contact strip, experience in the wide column and skills in the side column, and a "By the numbers" band of four figures at the foot of page 1. Page 2 continues the experience and puts education, languages and interests in the side column. | General versions and technical employers |
| `cards` | Plum on cream: a header card with the portrait and a plain upright name, a row of four number tiles, the profile card, and each job on its own card with a tinted heading and room around it. Skills, education and the closing sections sit on cards at the end. | Employers that read a CV as a set of short proofs |
| `scrapbook` | Peach paper: a taped, tilted polaroid of the portrait, "Hello! I’m", the name in multicolour hand lettering, the profile in a mono face, a yellow contact chip, jobs in the main column with diamond bullets and the side column on the right with wavy-underlined headings. | Creative fields and warm, personal applications |
| `tn-b` | Tall name: upward lettering beside the experience, an optional round portrait, a framed contact list, and a company-labelled figures panel on page 2. Output folder: `tall-name`. | Direct sharing when the layout and figures are part of the read |
| `news-a` | Newspaper broadsheet: nameplate with the portrait beside the name, dateline with contact details, headline and lede with a drop cap, slim career strip, experience in two newspaper columns, and an "in figures" pane grouped by company. | Growth and design-minded companies |
| `plain` | Single column, conventional, no decoration, no photo | Application portals that parse the CV into fields, consulting one-pagers |

The designs keep the name and CV copy as real text. Hand-lettered names use outlines with a text copy underneath; the tall name rotates real text. The page toolbar switches design, picks the name font for the hand-lettered designs, and shows or hides the photo; Save as PDF prints what is on screen. Every build fit-checks each design when Playwright is installed. Designs that fit appear in the switcher; ones that do not are listed as unavailable. Pages fill before breaking: when a job does not fit whole, its first bullets stay on page 1 and the rest continue on page 2.

On a screen narrower than 235 mm (a phone or a tablet in portrait), the sheets become one reading column; the experience continues without a second heading. The toolbar scrolls away with the page. Tall name uses an upright masthead on these screens, touch-sized contact links and a keyboard-accessible horizontal strip for boxed figures. None of this affects the A4 print layout.

## Role headings

Each role in `bank.yaml → roles` has `company`, optional `note` (shown after the company, such as "(formerly Loomstack)" or "(now part of Kestrel Group)"), `title`, `dates`, `context` (one line describing the company) and optional `scope` (one line on the candidate's remit, shown as a subtitle under the title, before the context). Recipes can hide either with `hide_context` or `hide_scope`. A role may hold other scope lines as `scope_<key>`; a recipe prints one with `scope: <key>` on that role. The example's Fernhollow has `scope_builder`, which says the role includes hands-on building: the title stays the one the candidate holds and the line under it carries the rest.

## Contact

The header shows location, phone, email and optional `basics.linkedin` and `basics.github` URLs. Tall name can also show optional `basics.whatsapp` and `basics.instagram` URLs. Links retain their clickable destination in HTML and PDF; the visible text omits the scheme. Use the built-in generic glyphs or supply a licensed `assets/icons/<field>.svg` for a contact icon.

## Figures

Each entry in `bank.yaml → numbers` restates a verified achievement (`from`) and carries `id`, `value`, `label`, `kind` and `fits`. A figure is printed with the company it comes from, taken from that achievement's role, not with a category: a label such as "B2B" invites a reader to skip the figures outside their own category. `kind` (`b2b`, `selfserve`, `growth`, `ops`) stays in the bank to help balance a set. `number_sets` holds a starting set per target role. Never add a figure that is not already a verified achievement, and give its base (from 6% to 19%), not a bare multiplier.

The recipe's `numbers` (the first four) fill the numbers band of `blueprint`, the tiles of `cards` and the list in `scrapbook`. `numbers_pane` fills the newspaper's panel (up to three figures per company) and the tall-name panel (up to eight entries in recipe order).

Tall name supports three treatments: `figures: charts` (default) boxes figures with an optional sparkline; `figures: live` gives step and growth lines deterministic, illustrative drift and labels them as illustrative; `figures: plain` omits both boxes and charts. The lines are not measured time series, and `live` does not fetch or update data. Neither `figures` nor `chart` affects the other built-in designs.

An optional `chart` mapping on a bank number controls its SVG:

| `type` | Fields |
|---|---|
| `step` | `a` and `b` for the endpoints; optional `al` and `bl` for endpoint labels and `event` for a release label |
| `growth` | optional `start` and `end` period labels and `bl` for the end value; the curve shows the shape, not a measured series |
| `ring` | `pct` for a reported share |

Omit `chart` to show the figure without an SVG.
