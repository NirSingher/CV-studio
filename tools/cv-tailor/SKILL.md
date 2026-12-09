---
name: cv-tailor
description: Tailor a CV to a specific job from an achievement bank. Read the posting for what it wants already proven, check the hard filters, pick the verified achievements a screener for that role rewards, build the version, and ask the candidate only for the facts that are missing. Use this whenever the user shares a job description, vacancy link or company, says "tailor my CV", "make a version for X", "which bullets fit this role", "am I a fit", "what am I missing for this job", or asks for a product, consulting, forward deployed, growth, team-voice or structured version. Also use it to add or correct achievements and figures, apply the candidate's answers to open questions, review the CVs against a set of postings, or mine notes and chats for new achievements.
---

# CV tailor

This skill is an engine; the candidate's data lives in a **workspace** folder. In this repository that is `bank/`, which holds a fictional example (Morgan Vale, invented employers and numbers). To use the tool for a real CV, replace the contents of `bank/` with your own bank, recipes, jobs and assets and keep the structure.

```
bank/
  bank.yaml            every achievement, profile, headline, label set, skills line, figure and open question
  recipes/*.yaml       one recipe per CV version (which entries, in which voice, in which design)
  jobs/*.md            job descriptions: the ones versions were tailored to and the ones collected for reviews
  assets/              fonts, avatar.jpg (optional photo), icons/ (optional overrides for the generic contact glyphs)
  out/                 default output folder (not committed); pass --out to build elsewhere, as this repository does with artifacts/cvs
```

Find the workspace by looking for `bank.yaml` (ask once if there are several).

From the project root: `python3 tools/cv-tailor/scripts/build_cv.py <cmd> --workspace bank [--out artifacts/cvs]`.

Output is one folder per version, and every PDF has the same file name: `<out>/<recipe>/index.html` holds the design switcher and `<out>/<recipe>/<design>/<Name>-CV.pdf` holds the PDF. The name comes from `basics.name`, with spaces replaced by hyphens. The design folder is `blueprint`, `cards`, `newspaper`, `scrapbook`, `tall-name`, `plain` or one of your own (see the `cv-design` skill). Change the bank, a recipe or the tool, never the generated output.

| Command | What it does |
|---|---|
| `cv bank/recipes/x.yaml --pdf` | Builds one version in every design (`blueprint`, `cards`, newspaper broadsheet `news-a`, `scrapbook`, tall name `tn-b`, `plain` for application portals, and any of your own), fit-checks each, puts the ones that fit behind a Design switcher in the page, exports the PDF of the recipe's design. `--pdf-all` exports every design that fits; `--designs a,b` limits them. Exit code 2 means the recipe's design overflows. |
| `all --pdf-all` | Builds every recipe, the bank page (`<out>/achievement-bank/index.html`) and the index of versions (`<out>/index.html`), and removes the folder of any version whose recipe is gone. |
| `serve` | Builds everything with PDFs, serves the output folder at `http://localhost:8765/`, and rebuilds when the bank, a recipe, an asset or the tool changes. Open pages reload themselves and show the error when a build fails. Use it while editing. |
| `rank --jd job.md` | Scores bank entries against a job description and lists capabilities the job stresses that have no verified evidence. A starting point, not a decision. |
| `order [recipe]` | Lists each role's bullets in the order the build prints them, with their ratings, and notes a role where groups or a bullet that follows another keep a strong point from the opening or the close. |
| `bank` | Regenerates the bank page only. |
| `lint` | Catches unknown ids, missing fields and broken recipe references. |

Needs PyYAML, and fontTools for the hand-lettered name in `blueprint` and `scrapbook`. Fit checks and PDFs need Playwright (`pip install playwright && playwright install chromium`); without it, say the fit is unchecked. To make a design of your own, or restyle one, use the `cv-design` skill.

## What a tailored CV has to do

A posting is a list of things the employer wants **already proven**. The tailored CV puts verified proof of the three things the role weighs most in the top third of page 1, in the posting's own words, at the scope the proof really has, and says nothing the bank cannot back.

Read `references/screening.md` before choosing entries. It holds what each role family (product, consulting, forward deployed) screens for, what a screener rewards and distrusts, the requirements that recur across postings with the kind of entry that proves each, and the hard filters to check first.

## Workflow A: tailor the CV to a job

1. **Get the job description.** Pasted text or a file is best. LinkedIn and most careers sites block automated reading; the employer's own applicant-tracking page (Greenhouse, Ashby, Lever, Workday) usually reads. Never work from a posting you could not open. Save it as `jobs/<company>-<role>.md` with front matter: `title`, `source_url`, `location`, `posted`, `extracted_on`, `source_status`, `family` (`pm`, `consulting` or `fde`).
2. **Check the hard filters first**: years in product, years managing product managers, degree, language, domain, current production code, right to work, travel. The candidate's side of each is in the bank and the dates on the page; `references/screening.md` lists the filters to look for. Give a fit read: **strong** (the top requirements have verified evidence), **reachable** (no blocking filter, one or two requirements need proof), **stretch** (a central requirement has no evidence) or **blocked** (a stated filter fails). Wording cannot fix a filter. If the read is blocked, say so and stop unless the candidate still wants the version.
3. **Build the requirements table**, one row per requirement in the posting's own words: must-have or nice-to-have; capability tag from `bank.yaml → taxonomy.caps`; the proof this employer would expect (a number, a scope, a named artefact, a customer setting); the verified entry ids that give it, or **GAP**.
4. **Rank.** Run `rank --jd`, then apply judgement: the script counts words, you weigh what the job cares about. Name the three requirements the role weighs most. Its success measures, its first responsibilities and anything it repeats are the best signals.
5. **Pick the base recipe** with `references/archetypes.md`. Create a new recipe only when the evidence differs: other entries, another order, other figures, another profile. A difference of framing (team voice, casual labels, group names) is an option on an existing recipe, not a new version.
6. **Compose the version** in `recipes/<company>-<role>.yaml` (schema in `references/recipe-schema.md`):
   - `headline`: a title the candidate holds plus the role's domain. Never a self-given label such as "leader".
   - `profile`: at most three results, the ones that answer the top three requirements.
   - Order: the proof for the top three requirements within the top third of page 1. The build orders the bullets under each job by their `rating` in the bank: the three strongest open, the fourth closes, the rest sit between. Equal ratings keep the recipe's order; groups keep theirs and are ordered inside. A recipe chooses which bullets a job gets, not their order. If this employer needs another bullet to lead, raise that entry's rating only if it is stronger whatever the job; otherwise say so to the candidate. An entry that refers to another carries `after: <id>` and prints right after it. Run `order` to see the result.
   - `voice`: `i` by default; `consulting` for consulting firms; `deployed` for forward deployed and deployment-strategist roles; `technical` for engineer-type roles and for product roles read by engineers (developer infrastructure, databases); `we` when the posting stresses team credit.
   - `numbers` and `numbers_pane`: choose the figures this employer measures, starting from `bank.yaml → number_sets`. Give the number's source and scope. Use `figures: plain` for a tall-name panel without charts, or `figures: live` for explicitly labelled illustrative curves. `kicker: false` removes the newspaper's edition line.
   - Their vocabulary: if the posting uses another word for something the candidate did, add or edit a variant in `bank.yaml` that uses their word. The fact does not change.
7. **Build and fix the fit.** Keep `serve` running while editing, or run `cv … --pdf-all`. Two pages by default; one page, plain, for consulting and for forward deployed. If the recipe's design overflows, drop the lowest-rated items first, never the top-three evidence; then hide a scope or context line; then shorten wording; then use `sections: [additional]` or `[languages]`. A design that does not fit stays out of the switcher, which is fine unless it is the recipe's design.
8. **Report**: the fit read with each hard filter; the coverage table (requirement, entry ids or **GAP**); which file to send where (`plain` to any application portal, another design to a person); and anything the application form asks for beyond the CV (a profile URL, a note, a project description).
9. **Ask for what is missing.** At most five questions in one batch. Tie each to the CV line it would change and say what changes with the answer. The candidate often has no access to dashboards from past employers: a figure they would state in an interview is enough, with "about" where it is approximate. Do not put placeholders on the CV while waiting.
10. When the candidate answers, run Workflow B, rebuild, show what changed, and commit the job description, the recipe, the bank and the rebuilt output together.

## Workflow B: add or update evidence

- **New achievement**: add an entry with id `<role>-<slug>`. Write `i` first: verb first, the outcome and number early, at most two lines on A4, numbers in `**bold**`. Add `we`, `consulting`, `deployed`, `technical` and `aod` when the entry is likely to be used in those versions. Tag `caps`, `mode`, `fits`, `keywords`. Give it a `rating` from 1 to 10 on the scale at the top of `bank.yaml`: how strong the point is on a CV, whatever the job.
- **State a figure at its real scope.** Give the base and the result (6% to 19%) in place of a bare multiplier; say what it covers (one onboarding step, free users, enterprise accounts); give the volume or period when known (in a quarter, across 70 accounts). A figure in a profile or a figures pane must restate a verified entry.
- **Use the verb the candidate can defend.** "Helped take" when another team closed the result; "ran", "shipped" or "defined" for their own work. A reader will ask what they did.
- **A claim whose terms are unclear** is printed in its plainest form, kept out of profiles and figure sets, and gets a question in `gaps`.
- **Status**: `verified` only when the candidate stated the fact and number themselves; `needs-number` when the outcome is not quantified; `needs-confirm` when you inferred any part. Put what would strengthen it in `missing`.
- **Answered gap**: update the entry, set its status, and delete the gap from `gaps`.
- When a fact changes, change every variant of the entry, the figure that restates it, and any profile that quotes it.
- Run `lint`, then rebuild so every version inherits the change.

## Workflow C: mine sources for achievements

Use when the candidate points at notes, chat exports, performance reviews, a tracker, Slack or docs. If you can spawn subagents, run three in parallel, one per lens, each returning candidate entries in the bank schema with the source quote attached:

1. **Craft and capabilities**: which capability tags each piece of work proves.
2. **Outcomes and metrics**: every number, with where it came from.
3. **Keywords**: the vocabulary recruiters and applicant tracking systems use for this work.

Merge, remove duplicates (same role and same outcome), mark everything `needs-confirm`, and ask the candidate to confirm before anything becomes `verified`. Without subagents, do the passes in sequence.

## Workflow D: review the CVs against a set of postings

Use when the candidate asks for a review or brings several postings at once.

1. Save every posting under `jobs/` as in Workflow A, step 1.
2. Give each a fit read (Workflow A, step 2) and list the requirements that recur, with how many postings name each.
3. For each recurring requirement, state the evidence on the CV today and the change that would prove it better. Rank changes by how many postings they help.
4. Raise questions only for facts the candidate is likely to have, each tied to an entry or a CV line.

## Rules that protect the CV

- **Never invent** a metric, title, date, team size, client or employer detail, and never round one up. If a better bullet needs a fact the bank lacks, ask.
- **Titles are the ones the candidate held** and must match their LinkedIn profile. When a role did more than its title says, a `scope_<key>` line under the title says so (`scope: builder`).
- **Years come from the dates on the page.** Recompute them before quoting them.
- **Team voice** credits the team and keeps the candidate's own part visible ("Led…", "Defined…, the team then…").
- **Achievement / outcome / drivers**: achievement is what changed (about 8 words), outcome is the measurable result, drivers are what the candidate did to cause it. If a driver is an inference, mark the entry `needs-confirm`.
- **Local norms**: check the market's conventions for page count, photo and personal data, and follow them. Two pages is the default; one page, plain, no photo for consulting firms and for forward deployed and deployment-strategist roles. Flag a master's-degree or language requirement when the posting has one.
- **Portals get the plain design.** Its reading order survives text extraction; the multi-column designs do not always.
- **Typography**: curly apostrophes and quotes in prose.
- The build's fit check decides whether a version is done. A version that overflows is not delivered.

## Decisions the candidate has made

A candidate sets rules that outlast one job: a former client that is never named, a reason for leaving that never appears, a figure that stays off the page. Record each in the project (for example in a `docs/decisions.md`), apply it to every version, and leave it in force until the candidate changes it.
