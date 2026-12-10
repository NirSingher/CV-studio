---
name: interview-prep
description: Practise answers to common interview questions ("tell me about yourself", "a project you're proud of", "a conflict with a colleague", "a time you failed") using the stories behind a candidate's CV. Ask one question at a time, score the answer, show the structure that fits the question, and tie the answer to a line on the CV. Use for mock interviews, interview prep for a specific role, mapping stories to questions and finding gaps, or adding or refining catalog questions, alternate forms, probes, scoring anchors and calibration examples. Uses the cv-tailor workspace and its achievement bank.
---

# Interview prep

An interviewer holding a CV will ask for the stories behind it. The bank keeps those stories in `stories`, each tied to CV lines through `entries`. This skill adds `interview.questions` and `interview.answers`, which map questions to evidence and record what the candidate has practised.

Read `references/structures.md` for the answer shapes and `references/rubric.md` for the scoring anchors, probes and market notes before the first question.

## Commands

Use the cv-tailor workspace, the directory containing `bank.yaml`. From the project root, `interview` below stands for `python3 tools/interview-prep/scripts/interview.py --workspace bank`. Change `bank` if your workspace lives elsewhere. The script needs PyYAML.

| Command | What it does |
|---|---|
| `interview lint` | Checks the question schema, interview role taxonomy and job tags, answer links and practice records. Traces figures in angles and beats to their cited stories, entries and views, and figures in story obstacles and lessons to their entries. Prints coverage. |
| `interview map [--job J] [--roles a,b] [--recipe R] [--caps a,b] [--kind k]` | Prints the questions, their answers and the CV lines behind them, then the reverse map and gaps. With `--recipe`, the reverse map uses that version’s lines; otherwise it includes entries rated 7 or more and any lower-rated entries referenced by the selected questions. Without `--job` or `--roles`, maps the full question catalog, subject to `--kind`. |
| `interview next [--job J] [--roles a,b] [--caps a,b] [--kind k] [--question id] [--form-turn N]` | Shows a coach-only card: the selected form to ask, the other forms, probes, scoring anchors, any calibration examples, the answer shape and mapped evidence. By default selects from behavioral questions: first never practised in the filtered order, then lowest-scored, then longest ago. `--question` requests that card directly. `--form-turn` is the nonnegative count of prior asks for this question (0 for the first); it cycles through the forms in order. Without it, the CLI samples a form. |
| `interview check --src ids [--kind k] [file]` | Checks an answer from a file or stdin. Estimates spoken time at 150 words a minute, checks figures against the cited IDs and phrases against `letter.never`, and reports “I” versus “we” and hedges. Unknown sources, untraced figures and excluded phrases cause exit 1; warnings alone do not. |
| `interview validate-question draft.yaml [--question id]` | Checks a single YAML question mapping, requiring both `examples.good` and `examples.bad`. An addition needs an unused bank ID; a refinement must use the existing question ID named by `--question`. It does not write to the bank or judge whether the forms, probes and examples work together. |

For `map` and `next`, `--job` reads the optional `interview_roles` list in the posting’s `jobs/*.md` front matter; if the posting has no list, it selects behavioral questions only. `--roles a,b` overrides the posting’s list, not its CV `family`. A role selection includes behavioral questions plus questions tagged with **any** selected role. Use `--caps` to put questions testing those capabilities first and `--kind` to limit the answer shape.

## The bank for interviews

**Questions** (`interview.questions`) are reusable prompts answerable from experience, including the opening pitch. Use Workflow Q to author them. Keep questions in roughly the order they are asked. Situational hypotheticals, cases and standalone “why us” questions need different preparation.

- `id`: stable across refinements so answer links stay intact. `kind`: one of the nine shapes in `references/structures.md`. Optional `caps`: capabilities from `taxonomy.caps`.
- `tags`: either `[behavioral]` alone or one or more role IDs from `taxonomy.interview_roles`, which maps role IDs to nonblank descriptions. Role tags are alternative audiences, not requirements that must all apply.
- `forms`: two or three distinct, nonblank phrasings that ask for the same evidence. `probes`: a nonempty list of nonblank follow-up questions.
- `rubric`: a nonempty map keyed by the dimensions with question-specific anchors: `fit`, `structure`, `ownership`, `decision`, `evidence` and `reflection`. Each included dimension has `good` and `bad` lists of nonblank, observable signals. Both lists must be nonempty. The global scale, gates and verdict still apply.
- `source`: a nonblank record of where the question came from. Optional `examples`: nonempty `good` and `bad` lists of short, fictional or anonymized answer excerpts. Both lists are required to validate a draft. They calibrate the question, not the candidate.

**Answers** (`interview.answers`) each connect a `question` ID to a `story` ID (whose `entries` link back to CV lines) or directly to `entries` while no story exists. Add `views` if a stated position or motivation helps. Use `fit: strong` when the evidence can answer the question as it stands, or `fit: partial` when a beat is missing. In the latter case, `missing` says what is needed and ends with a question for the candidate. The `angle` says what to bring out and only restates the bank. Once practised, record `practised` (date), `beats` (one line per beat, in the candidate’s own words), `scores` (the six rubric dimensions, 1 to 4), and `next` (the one thing to work on).

**Stories** use the cover-letter skill’s shared schema. Interview prep can add `obstacle` (who pushed back and why, the risk or the setback) and `learned` (what the candidate took from it or would do differently). Confirm both with the candidate. Conflict, influence and growth questions often turn on these fields.

## Workflow I: a practice session

**Set up.** Agree a drill (behavioral by default, or scoped with `--roles`) or prep for a specific application. For an application, use the saved posting in `jobs/` and its fit read and requirements table (cv-tailor Workflow A). Take the capabilities of the three most important requirements, then run `interview map --job <job> --recipe <recipe> --caps <caps>` to see the questions, the CV version the interviewer will have, and the gaps. Use `--roles` if the intended audience differs from the posting’s tags or the posting has none. Five questions is a good length, unless the candidate names a different set.

For each question:

1. **Ask.** Run `interview next` with the session filters. To revisit a question, use `--question <id> --form-turn <number of prior asks>` if the count is known; otherwise let the CLI sample. Send only the selected form, as an interviewer would. Keep the other forms, anchors, examples, probes, story, angle and shape to yourself until the first answer. The candidate can type an answer or say it aloud and paste the transcript. If a beat is missing, ask at most one neutral probe before assessing.
2. **Assess.** Run `interview check --src <story,entry,view-ids> --kind <kind> <answer-file>` on the transcript. Score all six dimensions using the question-specific anchors where present and the global rubric elsewhere. Apply the two gates (truth to the CV and bank; length) in `references/rubric.md`. Give the verdict, one thing that worked, and the two or three changes that matter most. Quote the candidate’s words against the anchors; if evidence is missing, say what was missing. Flag any discrepancy in figure, title, date or scope first and give the bank’s version.
3. **Show the shape.** Name the shape from `references/structures.md` and recut the answer into its beats, with a time split. Use the candidate’s words and facts. For a missing beat, ask what would fill it. Ask for a second take and compare the scores in one line.
4. **Connect to the CV.** Name the CV line the answer backs and its entry in the bank.
   - If the story is already in the bank, confirm it is the one the candidate told. Add the new details to `with`, `call`, `obstacle` or `learned`. Add or correct figures through cv-tailor Workflow B, at the real scope and with the base.
   - If the story is new, ask which CV line it backs and link that entry when writing the story. If it backs none, ask whether it belongs on the CV. If so, create an achievement through cv-tailor Workflow B, then link it. In either case link the question to the evidence in `interview.answers`.
   - If the answer contradicts the CV or bank, settle which is correct before saving anything.
   Read every new or changed story back to the candidate. It is `verified` only after confirmation; otherwise use `needs-confirm`. Lint will not let a practised answer cite a `needs-confirm` source.
5. **Record.** Update `practised`, `beats`, `scores`, and `next` from the second take. Run `interview lint`; if a story changed, also run the cover-letter skill’s lint. If an achievement changed, run `cv lint`. Then ask the next question.

**Report** the questions, stories, verdicts and scores (first take → second take), what the bank gained, at most five open questions tied to the answers and CV lines they would strengthen, and what to practise next. If an achievement changed, rebuild the CVs through cv-tailor. In a version-controlled workspace, commit the bank and any rebuilt output the project tracks.

## Workflow M: the map and its gaps

When the candidate asks which stories answer which questions or what is missing, run `interview map`: use `--job` and `--recipe` for an application, `--roles` for a named audience or an override, or neither `--job` nor `--roles` for the full catalog. Propose answers the bank can back, using verified facts only and `fit: partial` with `missing` when a beat is short. Turn gaps into questions for the next session. A CV line rated 7 or more with no story is a gap: expect an interviewer to ask about it.

## Workflow Q: add or refine a catalog question

Work through the draft with the author. Do not edit the bank just because a question came up in an interview.

1. **Start from what was asked.** Ask for the observed wording, where the author heard or read it, and what evidence a good answer would give. Record the provenance in `source` without sensitive names or details; label recalled wording as recalled. Search the catalog for the same intent. Keep the existing ID if the question still asks for the same evidence; draft a new question if that changes, so existing answers stay attached to the intended prompt.
2. **Agree on the role boundary.** Ask which roles should see it and what evidence makes the question specific to those roles. A disagreement question that works across roles stays `[behavioral]` even if it came from a specialist interview. Use role IDs only when a strong answer needs evidence specific to those audiences. Don’t mix `behavioral` with role tags.
3. **Draft the forms, probes and anchors.** Ask the author for two or three equivalent forms and the follow-ups an interviewer would use to recover a missing beat without giving the answer away. Keep the same scope, past experience and evidence in each form; rewrite or split out any form that introduces a different requirement. Choose a `kind` and any relevant `caps`. Ask what the interviewer would actually hear in a strong answer and in a plausible but weaker one. Put those observations under each relevant dimension’s `good` and `bad` anchors, not labels such as “good judgment.” See the worked contrast in `references/rubric.md`.
4. **Request calibration excerpts.** Ask for at least one short strong excerpt and one plausible weak excerpt that attempts the question but misses a key signal. Use fictional or anonymized excerpts only. Strip names, employers, customers, identifying details and confidential figures without losing the contrast. Store them in `examples.good` and `examples.bad`, never in `stories`, `interview.answers`, achievements or other candidate evidence. If real experience is worth recording, handle it separately through Workflow I and cv-tailor Workflow B.
5. **Validate the draft.** Save the complete question mapping to a temporary YAML file and run `interview validate-question draft.yaml` against the working bank. For a refinement use `interview validate-question draft.yaml --question <existing-id>` and keep that ID in the draft. After the schema passes, assess **every strong and weak excerpt against every form**. Quote what meets or misses the intended anchors. The strong excerpts should show the same signals, and the weak ones should miss them in the same way, whichever form was asked. Judge the targeted signals, not the timing or full verdict of a short excerpt. Check that the probes can recover missing evidence without suggesting what to say. If the calibration changes across forms or the probes lead the answer, revise and retest.
6. **Approve, then save.** Show the proposed entry and the calibration judgment for each form. Get explicit approval of that version before changing `interview.questions`. If the author asks for revisions, validate and show it again before saving. Save only the approved entry, preserve the ID on refinements, and run `interview lint`. Leave existing answer links, practice scores, stories and CV evidence untouched.

## Coaching rules

- **One question per message**, then wait. Be direct and brief. Adapt the style to the intended interview; use the country or employer notes only where relevant.
- **Do not write the candidate’s answer.** Recut their words; ask a question for the missing beat. Model a line only if asked and only from the bank.
- **The CV’s rules hold in the room.** Do not invent or round up figures, titles, dates, team sizes, client or employer details. Give the figure at its actual scope and base. Name the candidate’s contribution without taking credit for the team’s work.
- **Respect the candidate’s standing exclusions.** Apply the workspace’s recorded confidentiality and disclosure decisions, including `letter.never`, when coaching and recording an answer. Do not prompt for, write or record details the candidate has chosen to keep private.
- **Aim for two stories per kind.** `map` flags any story used in at least five answers. Practise a second story instead of relying on the same achievement for every question.
- **Keep beats, not a script.** The candidate keeps an outline and uses their own words in the room.
