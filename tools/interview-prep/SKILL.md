---
name: interview-prep
description: Practise answers to common interview questions ("tell me about yourself", "a project you're proud of", "a conflict with a colleague", "a time you failed") using the stories behind a candidate's CV. Ask one question at a time, score the answer, show the structure that fits the question, and tie the answer to a line on the CV. Use for mock interviews, interview prep for a specific role, or mapping stories to questions and finding gaps. Uses the cv-tailor workspace and its achievement bank.
---

# Interview prep

An interviewer holding a CV will ask for the stories behind it. The bank keeps those stories in `stories`, each tied to CV lines through `entries`. This skill adds `interview.questions` and `interview.answers`, which map questions to evidence and record what the candidate has practised.

Read `references/structures.md` for the answer shapes and `references/rubric.md` for the scoring anchors, probes and market notes before the first question.

## Commands

Use the cv-tailor workspace, the directory containing `bank.yaml`. From the project root, `interview` below stands for `python3 tools/interview-prep/scripts/interview.py --workspace bank`. Change `bank` if your workspace lives elsewhere. The script needs PyYAML.

| Command | What it does |
|---|---|
| `interview lint` | Checks question and answer IDs, kinds, capabilities and families, source links, partial-answer gaps, and practice records. Traces figures in angles and beats to their cited stories, entries and views, and figures in story obstacles and lessons to their entries. Prints coverage. |
| `interview map [--job J] [--recipe R] [--caps a,b] [--kind k]` | Prints the questions, their answers and the CV lines behind them, then the reverse map and gaps. With `--recipe`, the reverse map uses that version’s lines; otherwise it includes entries rated 7 or more and any lower-rated entries referenced by the selected questions. `--job` uses the posting’s `family`; `--caps` prioritises questions testing the specified capabilities. |
| `interview next [--job J] [--caps a,b] [--kind k] [--question id]` | Shows the coach’s card: phrasing, probes, shape and mapped evidence. Unless a question ID is supplied, selects the first never practised in the filtered order, then the lowest-scored, then the longest ago. |
| `interview check --src ids [--kind k] [file]` | Checks an answer from a file or stdin. Estimates spoken time at 150 words a minute, checks figures against the cited IDs and phrases against `letter.never`, and reports “I” versus “we” and hedges. Unknown sources, untraced figures and excluded phrases cause exit 1; warnings alone do not. |

## The bank for interviews

**Questions** (`interview.questions`) have an `id`, `ask`, `kind`, `tests` and `source`. Add `also` for alternate phrasings, `probes` for follow-up questions, `caps` from `taxonomy.caps`, and `families` when a question is specific to one or more role families (`pm`, `consulting`, `fde`). Omit `families` for a question that applies across roles. Keep questions in roughly the order they are asked. Add recurring, experience-based questions; situational hypotheticals, cases and “why us” need different preparation.

**Answers** (`interview.answers`) each connect a `question` ID to a `story` ID (whose `entries` link back to CV lines) or directly to `entries` while no story exists. Add `views` if a stated position or motivation helps. Use `fit: strong` when the evidence can answer the question as it stands, or `fit: partial` when a beat is missing. In the latter case, `missing` says what is needed and ends with a question for the candidate. The `angle` says what to bring out and only restates the bank. Once practised, record `practised` (date), `beats` (one line per beat, in the candidate’s own words), `scores` (the six rubric dimensions, 1 to 4), and `next` (the one thing to work on).

**Stories** use the cover-letter skill’s shared schema. Interview prep can add `obstacle` (who pushed back and why, the risk or the setback) and `learned` (what the candidate took from it or would do differently). Confirm both with the candidate. Conflict, influence and growth questions often turn on these fields.

## Workflow I: a practice session

**Set up.** Agree a drill or prep for a specific application. For an application, use the saved posting in `jobs/` and its fit read and requirements table (cv-tailor Workflow A). Take the capabilities of the three most important requirements, then run `interview map --job <job> --recipe <recipe> --caps <caps>` to see the questions, the CV version the interviewer will have, and the gaps. Five questions is a good length, unless the candidate names a different set.

For each question:

1. **Ask.** Run `interview next` with the session filters and read the card. Ask the question alone, as an interviewer would. Do not show the story, angle or shape before the first answer. The candidate can type an answer or say it aloud and paste the transcript. If a beat is missing, ask one natural follow-up before assessing.
2. **Assess.** Run `interview check --src <story,entry,view-ids> --kind <kind> <answer-file>` on the transcript. Score the six dimensions and apply the two gates (truth to the CV and bank; length) in `references/rubric.md`. Give the verdict, one thing that worked, and the two or three changes that matter most; quote the candidate’s words. Flag any discrepancy in figure, title, date or scope first and give the bank’s version.
3. **Show the shape.** Name the shape from `references/structures.md` and recut the answer into its beats, with a time split. Use the candidate’s words and facts. For a missing beat, ask what would fill it. Ask for a second take and compare the scores in one line.
4. **Connect to the CV.** Name the CV line the answer backs and its entry in the bank.
   - If the story is already in the bank, confirm it is the one the candidate told. Add the new details to `with`, `call`, `obstacle` or `learned`. Add or correct figures through cv-tailor Workflow B, at the real scope and with the base.
   - If the story is new, ask which CV line it backs and link that entry when writing the story. If it backs none, ask whether it belongs on the CV. If so, create an achievement through cv-tailor Workflow B, then link it. In either case link the question to the evidence in `interview.answers`.
   - If the answer contradicts the CV or bank, settle which is correct before saving anything.
   Read every new or changed story back to the candidate. It is `verified` only after confirmation; otherwise use `needs-confirm`. Lint will not let a practised answer cite a `needs-confirm` source.
5. **Record.** Update `practised`, `beats`, `scores`, and `next` from the second take. Run `interview lint`; if a story changed, also run the cover-letter skill’s lint. If an achievement changed, run `cv lint`. Then ask the next question.

**Report** the questions, stories, verdicts and scores (first take → second take), what the bank gained, at most five open questions tied to the answers and CV lines they would strengthen, and what to practise next. If an achievement changed, rebuild the CVs through cv-tailor. In a version-controlled workspace, commit the bank and any rebuilt output the project tracks.

## Workflow M: the map and its gaps

When the candidate asks which stories answer which questions or what is missing, run `interview map` (with `--job` and `--recipe` for an application). Propose answers the bank can back, using verified facts only and `fit: partial` with `missing` when a beat is short. Turn gaps into questions for the next session. A CV line rated 7 or more with no story is a gap: expect an interviewer to ask about it.

## Coaching rules

- **One question per message**, then wait. Be direct and brief. Adapt the style to the intended interview; use the country or employer notes only where relevant.
- **Do not write the candidate’s answer.** Recut their words; ask a question for the missing beat. Model a line only if asked and only from the bank.
- **The CV’s rules hold in the room.** Do not invent or round up figures, titles, dates, team sizes, client or employer details. Give the figure at its actual scope and base. Name the candidate’s contribution without taking credit for the team’s work.
- **Respect the candidate’s standing exclusions.** Apply the workspace’s recorded confidentiality and disclosure decisions, including `letter.never`, when coaching and recording an answer. Do not prompt for, write or record details the candidate has chosen to keep private.
- **Aim for two stories per kind.** `map` flags any story used in at least five answers. Practise a second story instead of relying on the same achievement for every question.
- **Keep beats, not a script.** The candidate keeps an outline and uses their own words in the room.
