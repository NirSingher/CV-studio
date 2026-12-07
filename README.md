# CV studio

One **achievement bank**, many **tailored CV versions**, four **designs**, and a build tool that turns them into fit-checked HTML and PDF. Every fact lives once, in `bank/bank.yaml`; a small recipe per version picks from it; the build checks each version fits its page.

The data here is a **fictional example**: Morgan Vale, invented employers (Fernhollow, Brindlewood Software, Ostrander Risk, Quillon Learning, Halyard Logistics) and invented figures. It shows every feature of the tool. Replace `bank/` with your own bank to build your own CV.

| blueprint | cards | newspaper | plain |
|---|---|---|---|
| <img src="docs/img/blueprint.png" alt="Blueprint design, page 1" width="200"> | <img src="docs/img/cards.png" alt="Index cards design, page 1" width="200"> | <img src="docs/img/newspaper.png" alt="Newspaper design, page 1" width="200"> | <img src="docs/img/plain.png" alt="Plain design, one page" width="200"> |

To tailor the CV to a job, follow Workflow A in `tools/cv-tailor/SKILL.md`. Agents start from `AGENTS.md`, which both Claude Code and omp load on their own.

## What is here

```
CV-studio/
  README.md                 this file
  AGENTS.md                 instructions for agents: where things are, the tailoring order, commands, rules (CLAUDE.md imports it)
  .omp/RULES.md             the few rules that stay in force through a long session and reach subagents
  .omp/skills, .claude/skills   links to tools/cv-tailor, so the skill loads as `cv-tailor`
  docs/
    approach.md             how the system works: principles, the bank, recipes, designs, build, tailoring
  bank/                     the workspace: everything that is content
    bank.yaml               achievements, figures, profiles, headlines, skills, open gaps
    recipes/*.yaml          one file per CV version: which entries, which voice and design
    jobs/*.md               the job descriptions the three versions were written for (fictional)
    assets/                 portrait placeholder and open-licence fonts, each with its licence
    out/                    default build output (not committed); the live site builds into artifacts/cvs instead
  tools/cv-tailor/          the build tool, also usable as a Claude or omp skill
    SKILL.md                workflows: tailor to a job, add evidence, mine sources, review against postings; rules
    scripts/build_cv.py     bank + recipe → HTML (all designs, with a switcher) → fit check → PDF; `serve` runs the live site
    assets/*.css            base, shared, newspaper, and blueprint and cards styles
    references/             recipe schema, role archetypes with figure sets, and screening.md: what each role family wants proven
  artifacts/cvs/            the site and the PDFs: a folder per version and design
```

## Quick start

```bash
pip install pyyaml fonttools brotli playwright
playwright install chromium

# from the project root
python3 tools/cv-tailor/scripts/build_cv.py lint --workspace bank
python3 tools/cv-tailor/scripts/build_cv.py serve --workspace bank --out artifacts/cvs           # live site: http://localhost:8765/
python3 tools/cv-tailor/scripts/build_cv.py all --workspace bank --out artifacts/cvs --pdf-all   # one build of every version
python3 tools/cv-tailor/scripts/build_cv.py cv bank/recipes/default.yaml --workspace bank --out artifacts/cvs --pdf-all
python3 tools/cv-tailor/scripts/build_cv.py rank --workspace bank --jd bank/jobs/tidewater-commerce-senior-pm-growth-platform.md
python3 tools/cv-tailor/scripts/build_cv.py order --workspace bank bank/recipes/default.yaml     # each job's bullets in print order, with their ratings
```

`serve` builds every version with its PDFs, serves the output folder, and rebuilds when the bank, a recipe, an asset or the tool changes. Open pages reload on their own and show the error when a build fails. Without `--out`, output lands in `bank/out/`.

```
artifacts/cvs/
  index.html                              every version, how each design fits, links to the PDFs
  achievement-bank/index.html             the bank as a browsable table
  <version>/index.html                    the version with a design switcher and Save as PDF
  <version>/<design>/Morgan-Vale-CV.pdf   design: blueprint, cards, newspaper or plain
```

Every PDF carries the same file name, so a file you send never names the employer or the variant; the folder tells you which one it is.

## Tailoring to a job

A posting lists what the employer wants already proven. The order of work, in full in `tools/cv-tailor/SKILL.md`:

1. Save the posting in `bank/jobs/`.
2. Check the hard filters (years, managing product managers, degree, language, production code) and give a fit read: strong, reachable, stretch or blocked. Wording cannot fix a filter.
3. Map each requirement, in the posting's words, to verified bank entries, or mark it GAP.
4. Write a recipe that puts the proof for the top three requirements in the top third of page 1, with the figures that employer measures.
5. Build, fix the fit, and send plain to portals, another design to a person.
6. Ask the candidate only for missing facts: at most five questions, each tied to a CV line.

`tools/cv-tailor/references/screening.md` holds what product, consulting and forward deployed roles screen for, the requirements that recur with the kind of entry that proves each, and the filters to check first.

## CV versions in the example

| Recipe and folder in artifacts/cvs | Purpose | Design |
|---|---|---|
| `default` | A general senior AI product role, written for a staff-level agent-platform posting | blueprint |
| `growth-platform` | Growth: written for a growth-platform posting | newspaper |
| `ai-delivery-consulting` | One page for a consulting firm | plain |

Each folder holds every design that fits, for example `default/blueprint/` for a person's inbox and `default/plain/` for a portal.

## Designs

| Key | Design | Use |
|---|---|---|
| `blueprint` | **Blueprint**: cobalt line-work on grid paper; the name hand-lettered in two staggered lines beside a profile box, experience in the wide column, skills in the side column, a band of four figures at the foot of page 1 | General versions |
| `cards` | **Index cards**: forest green on cream; a header card, a row of four number tiles, each job on its own card | Employers that read a CV as a set of short proofs |
| `news-a` | **Newspaper broadsheet**: nameplate with the portrait beside the name, lede, slim career strip, experience in two columns, "in figures" pane | Growth and design-minded companies |
| `plain` | **Plain**: one column, no decoration | Application portals that parse CVs, consulting one-pagers |

Every design keeps every word as real text in the PDF. Upload the plain design to application portals: its reading order survives every text extractor tried, which the multi-column designs do not always manage.

## Your own bank

Keep the structure and replace the content: `bank/bank.yaml` (the header comment documents every field), `bank/recipes/`, `bank/jobs/`, and the portrait at `bank/assets/avatar.jpg` (drop the file to build without a photo). Optional `bank/assets/icons/linkedin.svg` and `github.svg` replace the generic contact glyphs. Run `lint` after every change.

To use the tool as a skill elsewhere, copy `tools/cv-tailor/` into the skills folder of your agent.

## Fonts

Text is set in Literata. The newspaper uses Archivo Black, Montserrat and Playfair Display; the lettered name of blueprint and cards uses Caveat Brush, Kalam or Permanent Marker. All are open-licence fonts (SIL Open Font License; Permanent Marker is Apache 2.0). Each licence sits beside its font file under `bank/assets/fonts/`.

## Ground rules

Never invent a metric, title, date or team size. Every figure restates a verified achievement. Bullets lead with the result. Two pages by default, one for consulting. Details in `docs/approach.md`.
