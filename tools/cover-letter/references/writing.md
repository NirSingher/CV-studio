# Writing the letter

A letter answers three questions: why this role, why this candidate, and what proves the fit. Use it to tell what the CV cannot: a decision and what it was chosen over, how the candidate worked with others, and why this particular company and role. `references/markets.md` explains what changes by country; `references/motivation.md` explains how to ask for the candidate’s own reason.

## Length

Body text: `letter` 250–350 words, `short` 150–250, `note` 40–120. The market sets the default, but the application form wins. Set `words` in front matter to override the range, and `form` when the required form differs. Keep paragraphs short enough to skim on a phone.

## Structure

| Part | Length | What it does | What to avoid |
|---|---|---|---|
| Hook | 1–2 sentences | Names a particular thing the company is building or facing and ties it to the candidate’s work or a view they hold | A stock opening, title restated, praise for the culture |
| Motivation | 1–2 sentences in the hook or fit | Gives the candidate’s own reason for this company and role, citing the verified job-specific motivation view | Enthusiasm, perks, an invented reason or a reason for leaving the current job |
| Proof | 1–2 short paragraphs | Shows the situation, decision, collaborators and result with its base and scope, and how it relates to the role | The CV in paragraph form, a list of employers or adjectives |
| Fit | 2–3 sentences | Says how the candidate would start the work in the posting’s terms | A vague promise or what the role does for the candidate |
| Close | 1–2 sentences | States the details a recruiter in that market needs, then offers to talk through a concrete part of the work | Ceremony or flattery |

## Tone

- **Direct.** Show an artifact, trade-off or result instead of claiming to be exceptional. The checker refuses stock openings, self-given labels and hype, and warns on weaker language.
- **Collaborative.** Name who worked together and distinguish the candidate’s contribution. It matters especially in consensus-driven teams. The reviewer scores it as `together`.
- **Specific to them.** Describe a first step for the hiring team and a separate reason the candidate wants to take it. Neither substitutes for the other.
- **Use the posting’s language.** Follow that language’s register and salutation conventions; do not treat English norms as universal.

## Company knowledge

Name one specific thing: a recent launch, their product, a market problem or something the posting clearly says they are working on. Connect it to something the candidate did. Prefer the posting (`src: job`), then a primary company source checked that day. Source extra facts in front matter (`facts` with the fact, URL and checked date) and cite them with `src: fact:<id>`. Check the changelog before calling an announced feature “next”. Avoid memory, speculation and third-party summaries.

## Practical details

The close gives the details the market expects: location, right to work and when the candidate can start in a Dutch letter; earliest start in Germany; location, relocation timing and work status early in an Israeli note. Cite `logistics`, taken from `letter.logistics` and the bank’s basics. Do not guess or use placeholders; include travel only if the posting asks and the candidate has said what is possible.

Use a name only when the posting or a public page identifies the recipient. Otherwise address the company or team. In English, avoid “Dear Sir/Madam” and “To whom it may concern”. Set `letter.sign_off` in the bank and override it in front matter to suit the language or form (e.g. “Mit freundlichen Grüßen”, or “Thanks,” for an informal note).

## Evidence by role family

The reviewer writes their rubric from the posting, not this table. It illustrates the kinds of evidence a CV rarely has room for. The cv-tailor screening reference covers what each family screens for.

| Family | What a letter can add |
|---|---|
| Product, senior to principal | A judgment under ambiguity: what the candidate chose, why, and how they brought engineering, design and go-to-market along without authority |
| Engineer or builder | A technical choice: the problem, constraints, trade-off, what broke, how the candidate fixed it, and the stack where relevant |
| Forward deployed or deployment strategist | A customer’s problem taken to something running, and the outcome the candidate owned |
| Consulting | Client impact measured in cost, time or another result, and how the candidate got decision-makers to agree |

## Common mistakes

- Retelling the CV. `check` detects eight words in a row from a CV line. By default, up to three lines may repeat, each further one costs five points. Keep the numbers but tell the decision behind them instead.
- Swapping a company name into a generic letter, writing a long or overly formal letter, or taking a whole paragraph on what the role does for the candidate.
- Skipping a letter when it is optional but read, or writing a full letter where a short note is customary. Consult the market guide and the form.
- Stating a number without its base or bigger than its source. Give the scope, timeframe and what was measured.
- Claiming a result that neither document can support. Give its full base and the candidate’s part, or choose a result the CV carries. Do not add details the candidate has chosen not to disclose.
