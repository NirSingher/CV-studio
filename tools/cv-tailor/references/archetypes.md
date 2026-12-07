# Role archetypes

Use this to pick a base recipe and to know what each kind of employer screens for. The `fits` tags are the ones in `bank.yaml → taxonomy.fits`; the recipes and entry ids are those of the example bank in `bank/` (the fictional Morgan Vale). With your own bank, keep the table and replace the entries.

| Archetype (`fits` tag) | Examples | Base recipe | Headline | Profile | Lead with | Screens for | Known hard filters |
|---|---|---|---|---|---|---|---|
| devtools | AI coding assistants, agent frameworks, developer platforms | `default` | `devtools` | `ai-builder` | `fernhollow-eval-gate`, `brindlewood-acceptance-ab`, `brindlewood-eval-suite`, `fernhollow-run-replay` | coding agents used personally, evals, latency and cost, telemetry, SQL and Python, enterprise governance, retention | Years of product or engineering experience stated as a minimum |
| platform | Platform and infrastructure products, internal developer platforms | `default` | `ai-leader` | `ai-builder` | `fernhollow-eval-gate`, `brindlewood-extension-api`, `ostrander-migration` | adoption paths, change management with engineers, golden paths, developer-experience metrics | |
| staff-pm | Any staff or senior individual-contributor AI PM role | `default` | `ai-leader` | `ai-builder` | the biggest numbers first | owning outcomes, ambiguity, data self-sufficiency, cross-functional leadership | 7+ or 10+ years in product at staff level |
| head-of-product | Head of product, product lead | `default` | `ai-leader` | `ai-builder` | `fernhollow-pricing`, `brindlewood-mentoring`, `quillon-team-lead`, `quillon-growth-from-zero` | activation, a commercial number, leading product managers, judging AI quality | Years leading PMs; the example has coached but not managed them |
| growth | Growth platform, activation, monetisation | `growth-platform` | `growth` | `growth` | `fernhollow-activation`, `brindlewood-seat-activation`, `quillon-invite-loop`, `fernhollow-pricing` | funnel and cohort analysis, A/B tests with guardrails, lifecycle, referral loops, instrumentation | Years in a growth-focused environment |
| consulting | AI strategy and delivery consultancies | `ai-delivery-consulting` | `consulting` | `consulting` | `fernhollow-pilots`, `ostrander-explainability`, `ostrander-cost`, `brindlewood-eval-suite` | quantified client impact, structured thinking, executive communication, AI governance | A master's degree or a named language at some firms |
| regulated | Lending, insurance, health, audit | `default` with `profile: consulting` | `consulting` | `consulting` | `ostrander-explainability`, `ostrander-approval-path`, `ostrander-cost` | trust, human in the loop, auditability, privacy | Domain experience |
| forward-deployed | Forward-deployed engineer, deployment strategist | `ai-delivery-consulting` with `voice: deployed` | `forward-deployed` | `forward-deployed` | `fernhollow-run-replay`, `fernhollow-pilots`, `fernhollow-eval-gate` | building that reached customers, pilots and proofs of value, customer-facing delivery, evals and RAG, travel | Engineer-type roles need current production code |

A framing difference (team voice, casual labels, other group names) is an option on a base recipe, not a new version: copy the recipe and set `voice: we`, a different `profile`, `labels: colloquial`, or other group labels (see `recipe-schema.md`).

## Themes every target shares

End-to-end ownership of outcomes; hands-on depth with AI systems; activation and retention numbers; data self-sufficiency; a commercial number; people leadership; enterprise governance and trust; discovery and clear specs. The bank's `gaps` hold the questions that would close the remaining holes.

## Numbers to feature per target role (`bank.yaml → number_sets`)

| Set | Figures | Why |
|---|---|---|
| `default` | `activation`, `eval-gate`, `pilots`, `seat-activation`, `acceptance`, `data-cost`, `explain`, `mau` | A spread across roles and kinds of result |
| `growth-platform` | `activation`, `seat-activation`, `invite`, `mau`, `pricing`, `default-model`, `teacher-use`, `pilots` | Funnel, activation, referral and conversion evidence |
| `consulting` | `pilots`, `explain`, `data-cost`, `rekey`, `seat-activation`, `quote-time` | Client impact in money, time and trust |

A recipe copies a set into `numbers` (the first four) and `numbers_pane`, then reorders for the job.
