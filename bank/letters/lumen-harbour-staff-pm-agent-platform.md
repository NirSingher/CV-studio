---
job: lumen-harbour-staff-pm-agent-platform
recipe: default
company: Lumen Harbour
role: Staff Product Manager, Agent Platform
to: Dear Lumen Harbour team,
market: uk
---

Lumen Harbour puts evaluations and observability in the same remit as the agent runtime. At Fernhollow, I used real agent failures to decide what could ship. I’d like to make that evidence useful to the engineers running agents as well, so they can decide what to ship or roll back without having to reconstruct a failure from scratch. <!-- src: job, motivation-lumen-harbour, story-lumen-platform -->

At Fernhollow, customers were losing trust after agent regressions. Rather than wait for the next incident to tell us what had broken, I chose 340 recorded production runs and worked with the ML engineers to define how to score them. We replayed those runs on every build and blocked deployments that failed the gate. Customers saw 2 regressions in Q4, down from 9 in Q2 2025. <!-- src: story-lumen-platform -->

For the Agent Platform, I’d start by asking design partners to show us a recent failed run and walk us through how they diagnosed it. That would give the runtime and evaluation teams a common case to work from. The first release decision I’d want the teams to agree on is which failures should block a change to a default, and which belong in a warning that developers can investigate themselves. The same cases would help us check whether a warning gives the developer enough context to act. <!-- src: job, story-lumen-platform -->

I’m based in Manchester and can work in the UK without sponsorship. I’d be happy to walk through what I’d look for in those first design partner sessions and how I’d turn the findings into a shortlist of cases for the regression gate. <!-- src: logistics, job -->
