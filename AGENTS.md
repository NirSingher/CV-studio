# CV studio: instructions for agents

This repository builds tailored CVs, cover letters, and interview prep from an achievement bank. A CV recipe selects from the bank; a build tool renders each version in several designs. The data in `bank/` is a fictional example (Morgan Vale, invented employers and numbers). Replace it with verified evidence for a real candidate.

## Where things are

| Path | What it is |
|---|---|
| `bank/bank.yaml` | Every achievement, profile, headline, figure and open question. The only place facts live. |
| `bank/recipes/*.yaml` | One recipe per CV version. |
| `bank/jobs/*.md` | Job descriptions: the ones versions were tailored to and the ones collected for reviews. |
| `bank/assets/` | Fonts, the optional portrait, optional contact icons. |
| `tools/cv-tailor/` | The `cv-tailor` skill: `SKILL.md`, `references/`, the build tool `scripts/build_cv.py`, CSS in `assets/`, designs of your own in `designs/`. |
| `tools/cv-design/` | The `cv-design` skill: make or restyle a design by iterating over design features and the feel the person wants. `SKILL.md`, `references/`, and the scripts `new_design.py`, `preview.py`, `palette.py`. |
| `tools/cover-letter/`, `bank/letters/` | Draft a letter against verified bank evidence, check it, render it, and prepare independent review briefs. |
| `tools/interview-prep/` | Map interview questions to bank evidence and coach one answer at a time. |
| `artifacts/cvs/` | Generated site and PDFs, committed. `<recipe>/<design>/<First>-<Last>-CV.pdf`. Never edit by hand. |
| `docs/approach.md` | How the system works and why. |

The skills are linked at `.omp/skills/` and `.claude/skills/`: `cv-tailor`, `cv-design`, `cover-letter`, and `interview-prep`.

## When someone brings a job

Read `tools/cv-tailor/SKILL.md` and follow Workflow A. `tools/cv-tailor/references/screening.md` says what each kind of role wants already proven and what a screener rewards. The order is fixed:

1. Save the posting in `bank/jobs/`.
2. Check the hard filters and give a fit read (strong, reachable, stretch, blocked) before any wording.
3. Map each requirement, in the posting's words, to verified bank entries or mark it GAP.
4. Compose a recipe that puts the proof for the top three requirements in the top third of page 1.
5. Build, fix the fit, report coverage, and ask at most five questions, each tied to a CV line.

To change or add a fact, follow Workflow B in the skill: edit the bank, never a rendered CV.

## Cover letters and interview prep

Read `tools/cover-letter/SKILL.md` before drafting a letter. Start with the tailored CV, get the candidate’s motivation in their own words, and cite the source of each paragraph.

Read `tools/interview-prep/SKILL.md` before practice. Ask one question cold, score the answer, then map newly confirmed evidence back to the bank. Don’t supply an answer for the candidate.

For a new catalog question, use Workflow Q in the interview skill. Validate the draft and calibrate the anchors with fictional or anonymized excerpts, not personal answer records.

## When someone wants their own design

Read `tools/cv-design/SKILL.md` and follow its loop: interview for the feel in at most three short rounds, turn it into the fourteen design features, scaffold with `new_design.py`, fix the colours with `palette.py`, and iterate with `preview.py` pictures, changing at most three features a round. A design changes how the CV looks, never what it says; it lives in `tools/cv-tailor/designs/<key>.py` and `assets/<key>.css` and is not allowed to edit `build_cv.py` or a rendered file. Run the skill's gates (fit, real text, contrast, photo toggle, phone, fonts) before calling it done.

## Commands

Python needs PyYAML, fontTools, Brotli and Playwright. With `uv`:

```
alias cv='uv run -q --with pyyaml --with fonttools --with brotli --with playwright==1.65.2 python tools/cv-tailor/scripts/build_cv.py'
cv lint  --workspace bank
cv serve --workspace bank --out artifacts/cvs --port 8765     # live site, rebuilds on every change
cv all   --workspace bank --out artifacts/cvs --pdf-all       # one full build
cv rank  --workspace bank --jd bank/jobs/<file>.md
cv order --workspace bank [bank/recipes/<file>.yaml]          # each job's bullets in print order, with their ratings
```

Chromium for Playwright is installed once with `uv run --with playwright==1.65.2 playwright install chromium`.

## Rules

- Never invent or round up a metric, title, date, team size, client or employer detail. An entry is `verified` only when the candidate stated the fact themselves. If a line needs a fact the bank lacks, ask.
- State each figure at its real scope, with its base where known. A claim whose terms are unclear is printed in its plainest form and kept out of profiles and figure sets.
- Titles are the ones the candidate held and must match LinkedIn. Years are counted from the dates on the page.
- The candidate's standing decisions (a client never named, a reason for leaving never given, a figure kept off the page) stand until they change them.
- Questions to the candidate: few, specific, each tied to the CV line it would change. No placeholders on the CV while waiting.
- Curly apostrophes and quotes in CV prose.
- Under each job the bullets open with three strong points and close with a strong one. The build orders them by the `rating` on each bank entry (1 to 10); change a rating, not a recipe's order.

## Before you finish

- `lint` passes, and each version you touched fits its own design (the build prints the page counts; exit code 2 means overflow).
- Run `letter.py --workspace bank lint` and `interview.py --workspace bank lint` when their bank sections change (scripts under the matching `tools/` directory).
- `artifacts/cvs/` is rebuilt and committed together with the bank, recipe and job description that produced it.
- A gap you closed is removed from `gaps` in the bank; a new one is added.
