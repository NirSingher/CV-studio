---
name: cover-letter
description: Write a cover letter for a specific job from the candidate’s achievement bank, then improve it through independent reviews that know only the posting, CV and letter. Adapt to the market’s form, length, tone, salutation and close. Ask for the candidate’s motivation before drafting and verify the evidence. Use for cover letters, motivation letters, motivatiebrieven, Anschreiben, application notes, “why us” responses and reviews. Requires the cv-tailor skill and its workspace.
---

# Cover letter

Start with a tailored CV. The letter tells what a CV bullet cannot: a decision and its trade-off, how the candidate got others involved, and why this company and role matter to them. Before drafting, read `references/writing.md` for the craft, `references/markets.md` for the market and form, and `references/motivation.md` for how to ask for and record the candidate’s own reason.

## Workspace and commands

A cv-tailor workspace has `bank.yaml`, `jobs/` and `recipes/`. Add `stories`, `views` and `letter` to the bank, and keep each letter in `letters/<job>.md`. Use PyYAML for the CLI and Playwright with Chromium to export and check the PDF. Without Playwright, `build` still writes HTML and text and reports that it could not check the PDF.

```sh
python3 tools/cover-letter/scripts/letter.py --workspace bank --out out/letters --cvs out check bank/letters/lumen-harbour-staff-pm-agent-platform.md
```

Below, `letter` stands for the command through the `--cvs out` option, and `<letter>` is the source file path.

| Command | What it does |
|---|---|
| `letter check <letter>` | Checks market, form, length, sourcing on every paragraph, numbers present in those sources, verified evidence, company-specific motivation, company named in the opening, logistics, curly quotes, banned phrases and the bank’s `never` list. Also warns about weak words, long sentences, paragraph count, repeated CV lines and too many sentences starting with “I”. Returns 1 on errors. |
| `letter build <letter> [--round N] [--run R]` | Checks and writes HTML, text and a one-page PDF. Returns 2 on overflow. `--round N` also saves the draft and the source for that round. |
| `letter brief rubric <letter>` | Prints the round 0 reviewer brief with the posting, CV and output paths filled in. |
| `letter brief score <letter> --round N --reviewer a\|b [--run R]` | Prints one reviewer’s brief with the market, word limit, score weights and file paths. |
| `letter rounds <letter> [--run R]` | Shows the rubric, CV-alone baseline, reviews averaged per round, best round, and the proposed changes ranked by points, with the running score, word count and unresolved facts. Defaults to the latest run. |
| `letter lint` | Checks the bank’s stories, views and letter settings, the market table, and every letter in the workspace. |

Output under `out/letters/<letter>/` by default when using the command above:

```text
index.html, <Name>-Cover-Letter.pdf, <Name>-Cover-Letter.txt
review/rubric.md, review/cv.md                # round 0; shared by runs
review/run-<R>/round-<N>.txt                   # what the reviewers read
review/run-<R>/round-<N>-a.md, round-<N>-b.md   # independent reviews
review/run-<R>/round-<N>.source.md             # restorable source
review.md                                      # writer’s triage and CV notes
```

`<Name>` comes from `basics.name`, with spaces replaced by hyphens, as in CV exports. The letter directory is named for the source file’s stem. `--cvs` points to the CV output directory; the brief uses `<recipe>/<design>/<Name>-CV.pdf`, preferring `plain` unless the letter specifies `cv_design`. Without output options the default CV directory is `<workspace>/out`, and the default letter directory is `<workspace>/out/letters`.

## The bank for letters

- **`stories`**: `id`, `status`, `source`, `entries` (achievement IDs), `situation`, `call` (decision and trade-off), `with` (who and how), `result` and `shows`. Figures in the result must be present in the linked achievements. One proof paragraph usually tells one story.
- **`views`**: `id`, `status`, `source`, `text`, and `kind: view` or `kind: motivation`. A reason for a particular company and role also has `job: <job id>`; a general motivation may omit `job` and supplement, not replace, the job-specific one. `caps` is useful for reuse.
- **`letter`**: `logistics` (location, right to work, availability and travel as applicable), `sign_off`, `never` (strings no letter may contain), `good_enough` (default 75), `cv_lines_free` (default 3) and `cv_line_penalty` (default 5 per additional repeated line).

Only verified achievements, stories and views can be cited. Record questions under `missing` for entries that still need confirmation. If the bank has few stories relevant to the job, use cv-tailor Workflow C to identify candidates, then ask up to five questions at a time. Review suggestions that need missing evidence also become questions, not wording changes. Record new answers through cv-tailor Workflow B.

## The letter source

Example based on the fictional Lumen Harbour posting:

```markdown
---
job: lumen-harbour-staff-pm-agent-platform  # file in jobs/ without .md
recipe: default                            # file in recipes/ without .yaml
company: Lumen Harbour
role: Staff Product Manager, Agent Platform # optional; defaults to the posting title
to: Dear Lumen Harbour team,
market: uk                                 # references/markets.md
form: letter                               # optional: letter | short | note
words: [250, 350]                           # optional: application form limit overrides market defaults
date: 2026-11-13                            # optional
cv_design: plain                            # optional: choose an exact PDF design for review
sign_off: Kind regards,                     # optional: defaults to letter.sign_off
---

Lumen Harbour puts evaluations and observability in the same remit as the agent runtime. At Fernhollow, I used real agent failures to decide what could ship, and I want to make that evidence useful to the people running agents. <!-- src: job, motivation-lumen-harbour, story-lumen-platform -->
```

End every paragraph with `<!-- src: ... -->`, within the paragraph, not on its own after a blank line. The IDs can be achievements, stories, views, `job`, `logistics`, `basics`, `role:<key>`, `profile:<key>` or `fact:<id>`. A story includes the evidence of its linked achievements; an achievement includes its role. To cite a primary company source beyond the posting, add an item to front matter `facts:` with `id`, `fact`, `source` (its HTTP URL) and `checked` (date last checked). Source comments are stripped from the output.

## Workflow L: a letter for a job

1. **Start from a tailored CV.** Use cv-tailor Workflow A: save the posting, check the hard filters and fit, and build the selected CV with a PDF. A letter cannot fix a failed hard filter; if blocked, stop unless the candidate still wants one. Read the application form for a named recipient, a word limit, whether the letter is required and any actual question it asks. Answer that question instead of sending a generic letter.
2. **Choose the market and form.** Use the hiring team’s location; for remote roles use the hiring entity’s country or its headquarters if needed. Read the table and relevant market section. If letters are rare and the form does not ask for one, say so and offer a `note` or no letter. If the letter is optional but usually read, choose `short`; if requested where letters are rare, use `letter`. Research an unlisted market before adding a row and section with sources and the date checked. The posting and application form override the defaults.
3. **Round 0.** Create the source with its front matter. Give `letter brief rubric` to a fresh reviewer as the whole task. They first write a rubric from the posting alone, then score the CV alone. Read both outputs and run `letter rounds`. The rubric is frozen. The highest-weight must-haves the CV scores below 3 are the main targets for the letter.
4. **Ask for the motivation before drafting.** Look for a verified `kind: motivation` view with `job: <job>`. If it is missing, verify the company facts for the hook and use `references/motivation.md` to ask the candidate, in one message with at most five questions. Record their answer, show the tightened wording and plan the evidence while waiting. The letter cannot be built without the job-specific view.
5. **Plan down the gaps.** Rank the proofs by weight × (4 − CV score). For each, find the strongest verified story, entry or view, or mark it GAP. Choose a company fact for the hook, the candidate’s stated reason for wanting this role here, one proof story (two at most) showing a decision and result, a concrete first step for this team, and the market’s expected close. A gap is a question, not a vaguer claim. Prefer the posting or a primary source checked today; a promised launch may already have shipped.
6. **Draft round 1.** Follow the writing and market references. Run `letter check`, resolve errors and fix or deliberately accept warnings, then `letter build <letter> --round 1`.
7. **Review independently.** Give the two `letter brief score` outputs to fresh reviewers, one each, at the same time. Neither sees the bank, the plan, earlier rounds or the other review. They score proofs, motivation and craft, flag credibility issues and give the changes they would need to reach 100. Use `letter rounds` to average them. If isolated reviews are unavailable, explain the limitation and give the candidate the briefs for fresh chats with just the listed documents.
8. **Triage, then change the letter only.** In `review.md`, work through the path to 100 most points first. Apply changes backed by verified evidence or requiring no new fact. Ask for missing facts and any new motivation rather than inventing them; motivation under 3 takes priority. Decline changes that violate verified scope or disclosure preferences, cost a higher-weight proof or cannot fit. Record CV suggestions separately for cv-tailor. Do not copy the rubric’s keywords to raise a score. Check the letter and build the next round before repeating step 7.
9. **Stop and restore the best round.** Stop at 100; after five rounds; when the letter is good enough and remaining changes all need new facts; or when two rounds in a row improve neither score nor verdict and every blocker needs a candidate answer. Good enough is a net score at or above `letter.good_enough`, every craft criterion at least 3, motivation at least 3, and no flags. If it is still under the bar, say so and send only with the candidate’s agreement. If a last-minute correction changes the letter, review it again if a round remains. Restore the best round’s `.source.md` if needed and `letter build` without `--round` for the files to send.
10. **Report the result.** Give the letter as text, the rounds table with what changed each time, the verdict and why, the best round’s path to 100 with score and word count for verified changes and changes that need new facts, and the CV notes. Ask at most five questions in value order (motivation under 3 first), each tied to the sentence it would change. PDF is for an attachment or upload; TXT is for a form field or email body.
11. **When the candidate answers**, verify and record the new evidence through cv-tailor Workflow B, close the gaps and start a new run from the best version using `--run 2` (or the next number). Keep round 0 and restart the numbered drafts at 1.

## Evidence and disclosure

- Every fact traces to the bank, the posting or a checked primary company source. Keep every figure at its actual scope with its base; never invent or round up metrics, titles, dates, team sizes or employer details.
- The letter agrees with the CV and respects the candidate’s decisions on what not to disclose. Use `letter.never` for phrases the checker should reject.
- The motivation is the candidate’s own. It explains a pull toward the company and role, not a reason to leave an employer. Never supply a reason on the candidate’s behalf.
- Follow the posting and application form first, then the market guidance. Keep curly apostrophes and quotes in the prose. Leave out unknown facts; use no placeholders in a delivered letter.
