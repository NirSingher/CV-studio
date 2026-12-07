# What a job wants proven, and what a screener rewards

Use this to decide which achievements lead a tailored CV. It condenses what recruiters, hiring managers and applicant-tracking filters reward for three role families: product, consulting, and forward deployed. The entry ids in the tables belong to the example bank in `bank/` (the fictional Morgan Vale); in your own bank they are your own strongest entries for the same requirement.

## Any CV

- **The first screen takes seconds and reads the top of page one**: title, years, employers, one or two results. Put the proof for the role's top three requirements there.
- **A bullet is a result with its base and what the candidate did**: "accomplished X, as measured by Y, by doing Z". A percentage needs the number it stands on (6% to 19%, 9 of 14 pilots); a reader asks whether it is a big deal.
- **Scope sits inside the bullet or the role's scope line**: team size, users, customers, who the candidate reported to.
- **Every line survives an interview question and matches LinkedIn.** One rounded-up number costs the trust the others earn.
- **Short stints and gaps are read as a pattern unless a note explains them**; a company note such as "(now part of Kestrel Group)" does that for an acquisition.
- **Screeners distrust**: responsibility lists, self-given labels ("leader"), skill lists with nothing behind them, multipliers without a base, management claimed by someone who did not manage, confidential company figures.
- **Application forms filter before anyone reads**: right to work, location, years, and a yes-or-no on a named requirement.

## By role family

| | Product (senior, staff, AI) | Consulting | Forward deployed and deployment strategist |
|---|---|---|---|
| Screens for | Growing scope; what shipped and what it moved (adoption, retention, revenue, with base and period); evals and agents in production; prototyping by hand; influence without authority | Client impact in money, time or percentage; structured problem solving; leadership; executive audiences, workshops, business cases and roadmaps as things the candidate did | Building that reached customers, plus a customer outcome the candidate owned; pilots and proofs of value; evals, RAG, agents; explaining to executives and engineers; travel |
| Lead with (example bank) | `fernhollow-eval-gate`, `brindlewood-seat-activation`, `fernhollow-activation`, `fernhollow-default-model`, `ostrander-cost` | `fernhollow-pilots`, `ostrander-explainability`, `ostrander-cost`, `brindlewood-eval-suite` | `fernhollow-run-replay`, `fernhollow-pilots`, `fernhollow-eval-gate`, `ostrander-explainability` |
| Format | Two pages; summary of one to three sentences; working links | One page, single column, no photo; `voice: consulting` | One page, plain; first person; stack named where it is true; `voice: deployed` |
| Base recipe | `default`, or `growth-platform` for growth | `ai-delivery-consulting` | copy `ai-delivery-consulting` and set `voice: deployed` |

## Requirements that recur, and the proof for each

| Requirement | Proof in the example bank | If the posting stresses it and the proof is thin |
|---|---|---|
| Customer or client delivery: pilots, proofs of value, design partners | `fernhollow-pilots` (9 of 14 pilots became annual contracts), `ostrander-approval-path` | Ask what the candidate delivered, to whom, on the customer side |
| Executive audiences, workshops | `ostrander-approval-path` (a sign-off path agreed with compliance, legal and lenders) | Ask for workshops or executive presentations the candidate ran |
| Agents in production | `fernhollow-eval-gate`, `fernhollow-default-model`, `fernhollow-run-replay` | Ask what the agent could do and which parts the candidate specified |
| Revenue, a commercial number, ROI | `fernhollow-pricing`, `brindlewood-seat-activation`, `ostrander-cost` | Ask for the revenue or cost figure with its base |
| People management or mentoring | `brindlewood-mentoring`, `quillon-team-lead` | A filter on managing product managers is met only by real reports: say so |
| Hands-on building, prototyping, own SQL or Python | `fernhollow-run-replay`, `fernhollow-feedback-pipeline`, the `hands-on` skills line | Ask which project the candidate would walk through |
| Adoption | `brindlewood-seat-activation`, `quillon-growth-from-zero` | Ask for usage numbers after launch |
| Governance, traceability, human in the loop | `ostrander-explainability`, `ostrander-approval-path` | |
| Evals and judging AI quality | `fernhollow-eval-gate`, `brindlewood-eval-suite` | |
| Experiments, A/B tests | `brindlewood-acceptance-ab`, `fernhollow-activation` | Ask for the hypothesis and the guardrail |
| Cost and latency | `ostrander-cost`, `fernhollow-default-model` | |

## Hard filters to check first

| Filter | Seen in | Where the example candidate stands (Morgan, December 2026) |
|---|---|---|
| Years in product | 5+ to 10+ | About ten, counted from the role dates (Product Lead from September 2016) |
| Years managing product managers | 2 to 5 at head-of-product roles | Coached three product managers without being their manager; no reports. A filter on managing PMs is not met |
| Degree | A master's at consulting firms; computer science at engineering-leaning roles | B.Sc. Computer Science and B.A. Cognitive Science; no master's |
| Language | A named language at some consulting postings | English and Spanish |
| Right to work | Asked on forms, stated at remote roles | UK citizen |
| Current production code | Engineer-type forward deployed roles | Writes and ships Python and TypeScript tooling at the current employer (`scope: builder`); last engineering title ended in 2016 |
| Years of software engineering | 5+ at engineer-type roles | Five years with the title Software Engineer (2011 to 2016); code shipped in product roles since. Met on titles only for roles that count it |
| Prior consulting | Large consulting firms | None |
| Domain | Fintech, health, commerce, developer tools | Developer tools, AI agents, lending, education |
| Travel | Percentages at vendor forward deployed roles | Ask per role |

A fit read comes from this table before any wording: **strong**, **reachable**, **stretch** or **blocked**. Name each filter and where the candidate stands; wording cannot fix one.

## What the application asks for beyond the CV

Check the form, not only the posting: a profile URL and a described project, a short note on why this product, a workflow screenshot or a short written case, an optional technical project, a limit on applications per year, a motivation letter.
