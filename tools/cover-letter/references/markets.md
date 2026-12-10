# Markets: whether to send a letter, and what it must do there

Where the job is decides whether a letter is read at all, what it is called, how long it is, how openly it states the candidate’s motivation, and what its close must say. Every letter names its market in its front matter (`market: nl`); `letter.py` reads the table below for the default form, the word and paragraph limits, and the share of the score its motivation carries, and gives the reviewer the market’s `reader` line so the letter is judged as a hiring manager there would judge it.

- **The market is where the hiring team sits**: the posting’s location; for a remote role, the country of the entity that hires, or else the company’s headquarters. An international company hiring in Amsterdam is read as `nl`.
- **The posting and the application form win.** A form that asks for a letter gets one, in any market; a form that says “CV only” gets none; a word limit on the form goes in `words`. Set `form` in the front matter when the form differs from the market’s default.
- **The letter is written in the posting’s language.** International tech companies hire in English almost everywhere; a letter in the local language follows that language’s conventions (the salutation, the sign-off, the register), noted per market below.
- **A market not in the table** is researched before the letter: the country’s public employment service or a university careers office first, a recruiter’s guide second. Add its row and its section with the sources and the date checked, then continue.

```yaml
forms:                          # the letter's shape; `words` in a letter's front matter overrides the range
  letter: {words: [250, 350], paragraphs: [3, 5]}
  short:  {words: [150, 250], paragraphs: [2, 4]}
  note:   {words: [40, 120], paragraphs: [1, 3]}   # the body of an email or a message, not an attachment
markets:                        # expected: usual | optional | rare; motivation: the share of the letter score, out of 100
  nl:
    name: the Netherlands
    called: motivatiebrief (motivation letter)
    expected: usual
    form: letter
    motivation: 20
    reader: "A Dutch hiring manager reads a motivatiebrief, a motivation letter: why this company and this role, said in one or two concrete sentences, then proof. Direct and plain; gushing, hype and long letters are skimmed. Collaboration matters in flat teams. The close states location, right to work and when the candidate can start."
  be:
    name: Belgium
    called: motivatiebrief or lettre de motivation
    expected: usual
    form: letter
    motivation: 20
    reader: "A Belgian hiring manager reads a motivation letter: why this company and this role, concretely, then proof matched to the posting. Polite and factual, a little more formal than in the Netherlands. The close states location, right to work and when the candidate can start."
  de:
    name: Germany
    called: Anschreiben
    expected: usual
    form: letter
    motivation: 20
    reader: "A German hiring manager reads an Anschreiben: the first two or three sentences say why this position and this company, the body matches the posting’s requirements with concrete examples, and the close restates the motivation briefly and gives the earliest start date. Formal and precise; stock openings and empty claims are discounted. One page."
  at:
    name: Austria
    called: Anschreiben or Motivationsschreiben
    expected: usual
    form: letter
    motivation: 20
    reader: "An Austrian hiring manager reads an Anschreiben as in Germany: motivation for this position and company up front, requirements matched with concrete examples, the earliest start date in the close. Formal; one page."
  ch:
    name: Switzerland
    called: Motivationsschreiben or lettre de motivation
    expected: usual
    form: letter
    motivation: 20
    reader: "A Swiss hiring manager reads a motivation letter: why this company and this role, requirements matched with concrete examples, precise and modest in tone, right to work and start date stated. One page."
  fr:
    name: France
    called: lettre de motivation
    expected: usual
    form: letter
    motivation: 20
    reader: "A French recruiter reads a lettre de motivation in three moves: what draws the candidate to this company (vous), what they bring (moi), what they would do together (nous). Specific to the company, never the CV retold; a formal register when written in French. One page."
  uk:
    name: the United Kingdom
    called: cover letter
    expected: usual
    form: letter
    motivation: 15
    reader: "A UK hiring manager reads a cover letter against the posting’s criteria: why this role and this organisation, evidence for each key requirement, a professional and concise tone. Right to work in the UK, or the need for sponsorship, stated plainly."
  ie:
    name: Ireland
    called: cover letter
    expected: usual
    form: letter
    motivation: 15
    reader: "An Irish hiring manager reads a cover letter as in the UK: why this role and organisation, evidence against the requirements, concise and professional, right to work stated."
  us:
    name: the United States
    called: cover letter
    expected: optional
    form: short
    motivation: 15
    reader: "A US hiring manager skims a short cover letter, often optional: it leads with the value the candidate brings to this team and one specific reason for this company. Confident and concrete; nothing personal beyond work (no age, photo or family)."
  il:
    name: Israel
    called: a short note in the email or message (cover letters are rarely read)
    expected: rare
    form: note
    motivation: 15
    reader: "An Israeli recruiter or hiring manager reads the CV, not cover letters. What gets read is a note of a few lines in the email or message: the role, two matching proofs, one real reason for this team, and a clear next step. Direct and informal, first names; anything longer goes unread. Location, relocation timing and work status stated early."
```

## How each field is used

- `form` sets the length and the paragraph count `check` holds the letter to; the front matter may override it (`form: short` when a Dutch form marks the letter optional, `form: letter` when an Israeli posting asks for one).
- `motivation` is the share of the letter score its motivation carries; the rubric’s proofs share the rest. Every market weighs it, because a letter that cannot say why this company reads as one of a hundred. `references/motivation.md` is how to ask for, record and write the candidate’s motivation.
- `reader` goes into the scoring brief, so each reviewer reads as a hiring manager in that market.
- `expected: rare` means the skill tells the candidate that a letter is not usual there before writing one (step 2 of Workflow L).

## The Netherlands (`nl`)

- **What it is.** The motivatiebrief, literally a motivation letter: recruiters read it for why this candidate wants this company and this role (TU Delft Career Days; Nationale Vacaturebank). Usually three to five short paragraphs.
- **Length.** 250 to 350 words; recruiters read on a phone between meetings, so it fits one screen. A form that marks the letter optional still gets one, as `form: short` (150 to 250 words): a sharp 200 words can distinguish the candidate from the people who sent none.
- **Motivation.** One or two concrete sentences, in the hook or the fit paragraph, that a reader can check: what they are building that the candidate wants to work on and why. “I’m passionate about your innovative culture” gets skimmed.
- **Tone.** Direct, plain, without hype. Teams are flat and consensus-driven: name the collaborators and make the candidate’s part clear.
- **Close.** Location, right to work or need for sponsorship, when the candidate can start (`letter.logistics.availability`); travel only when the posting asks. A hiring manager who has to guess may pass.
- **Salutation and sign-off.** “Dear Anna,” when the posting or a public page names the hiring manager; otherwise “Dear Lumen Harbour team,” or the team the posting names. Never “Dear Sir/Madam” or “To whom it may concern”. “Kind regards,” then the name.
- **Language.** English for international companies; Dutch only when the posting is in Dutch, and then the CV’s fit read has already flagged it.

## Belgium (`be`)

As the Netherlands, with two differences: the register is a notch more formal, and the language follows the posting (Dutch in Flanders, French in Wallonia and often Brussels, English at international companies). A French-language letter follows the French conventions below.

## Germany (`de`), Austria (`at`) and Switzerland (`ch`)

- **What it is.** The Anschreiben (Motivationsschreiben in Austria and Switzerland). Many German companies still expect one; some online portals drop it, so the posting decides (Bundesagentur für Arbeit).
- **Structure.** The first two or three sentences say why this position and this company: the motivation comes first, with no “hiermit bewerbe ich mich”. The body ties the company to the candidate (how they came to it, any contact with its products) and matches the posting’s requirements with concrete examples. The close restates the motivation in one or two sentences, asks for an interview, and gives the earliest start date (Bundesagentur für Arbeit).
- **Length.** One page: the `letter` form.
- **Close.** The earliest start date. A salary expectation (Gehaltsvorstellung) only when the posting asks for one, and only a figure the candidate gave for that role.
- **Register.** Formal and precise; Switzerland a notch more modest. A German-language letter uses “Sie”, opens “Sehr geehrte Frau …,” or “Sehr geehrtes …-Team,” and signs off “Mit freundlichen Grüßen” (`sign_off` in the front matter). An English letter to an international team keeps the English conventions.

## France (`fr`)

- **What it is.** The lettre de motivation, still expected by most employers, though tech start-ups often skip it when the form does.
- **Structure.** Vous, moi, nous: why this company interests the candidate (specific to it), what they bring (proof), what they would do together (the fit and the first months) (1jeune1solution, a government service; JobTeaser).
- **Register.** A French-language letter is formal: “Madame, Monsieur,” when no name is known, and a formal closing sentence. An English letter keeps the English conventions.

## The United Kingdom (`uk`) and Ireland (`ie`)

- **What it is.** The cover letter, often requested alongside the CV and read against the posting’s criteria.
- **Structure.** Why this role and this organisation, then evidence for the key requirements, three or four paragraphs on one page.
- **Close.** Right to work, or the need for sponsorship, stated plainly: an international candidate who leaves it out leaves the main question open (Prospects).
- **Salutation and sign-off.** A name where known; otherwise the team. “Kind regards,” suits a tech company; “Yours sincerely,” to a named person in a formal letter.

## The United States (`us`)

- **What it is.** A cover letter, often optional. Many hiring managers still read the ones they get, so a short, specific one helps (Resume Genius survey).
- **Length.** Short: the `short` form, 150 to 250 words.
- **Structure.** Lead with what the candidate would bring to this team, one story with its number, one specific reason for this company, and a plain close.
- **Never.** Personal details beyond work: age, photo, family, nationality beyond the right to work.

## Israel (`il`)

- **Usually no letter.** Israeli recruiters read the CV; most do not read cover letters, and hiring runs on referrals and short direct messages (ApplyDjinn; Metaintro). Before writing one, the skill tells the candidate so.
- **What gets read instead.** A note of a few lines in the email body or the message to the recruiter, hiring manager or the person making the referral: the role, two matching proofs, one real reason for this team, and a clear next step or question (ApplyDjinn: “role, relevant project, measurable outcome, and one specific question”). That is the `note` form: 40 to 120 words, one to three paragraphs, sent as text with the CV attached.
- **A full letter** only when the posting asks for one (then `form: letter`), or for direct outreach to a senior manager where the note would be too thin.
- **Tone.** Direct and informal: first names (“Hi Dana,”), no ceremony, no flattery. English is normal at tech companies.
- **Close.** Location, relocation timing and work status, stated early so nobody has to infer whether the candidate can start (ApplyDjinn).

## Sources

Checked 8 December 2026.

- Bundesagentur für Arbeit, “Das perfekte Anschreiben: Kurz, klar & überzeugend!” (2026): https://www.arbeitsagentur.de/vor-ort/zav/working-and-living-in-germany/newsletter-iss/02-2026/anschreiben
- TU Delft Career Days, “Opbouw van een motivatiebrief”: https://dcd.tudelft.nl/nl/blog/opbouw-van-een-motivatiebrief
- Nationale Vacaturebank, “In zes stappen naar een sterke motivatiebrief”: https://www.nationalevacaturebank.nl/carriere/motivatiebrief/motivatiebrief-voorbeeld/in-zes-stappen-een-sterke-motivatiebrief
- 1jeune1solution (French government), “Conseils pour rédiger votre lettre de motivation”: https://www.1jeune1solution.gouv.fr/articles/conseils-pour-rediger-votre-lettre-de-motivation
- JobTeaser, “Quelle structure donner à sa lettre de motivation ?”: https://www.jobteaser.com/fr/advices/structure-lettre-motivation
- Prospects, “How to write a cover letter” and “Cover letter by an international graduate”: https://www.prospects.ac.uk/careers-advice/cvs-and-cover-letters/cover-letters
- Resume Genius, hiring-manager survey on cover letters: https://resumegenius.com/faq/do-employers-read-cover-letters
- ApplyDjinn, “Finding a tech job in Israel”: https://applydjinn.com/guides/israel
- Metaintro, “Do Israeli Companies Want a Cover Letter?” (December 2025): https://www.metaintro.com/blog/israeli-companies-cover-letters-2026
