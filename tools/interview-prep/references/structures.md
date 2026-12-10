# Answer shapes

Every story answer is STARR underneath: situation, task, action, result, reflection. STARR, with the reflection, is the competency interview Dutch employers use most and Dutch universities teach (University of Twente, Intermediair, Leiden); Amazon asks candidates to use STAR, and US federal structured interviews are built on it (Amazon, OPM). What changes from one kind of question to the next is which beat carries the weight. The sources are listed in `rubric.md`.

## Rules for every shape

1. **Headline first.** One sentence that names the story and its result, so the interviewer knows where it goes and can steer (StrategyCase: open with a three-sentence summary, then expand).
2. **Time on what you did.** About 20% situation, 10% task, 60% action, 10% result (MIT). Do not dwell on the situation (Leiden).
3. **“I” for your part, the team named for theirs.** Employers want to hear your own contribution in a team story (Leiden); interviewers are trained to probe every “we did” (OPM). Dutch interviewers also listen for how you worked with the team (IamExpat), so the team stays in the story: “I drafted the checklist; the shift leads ran the trial.”
4. **One real decision, with the alternative you ruled out.** A list of activities is not a decision (Aced, the senior bar).
5. **The result with its base and scope, as the bank states it.** Amazon asks for metrics where they apply.
6. **Close on the reflection.** What changed, what you learned, what you would do differently: STARR's second R, and the probe every structured interviewer has ready (OPM). A senior answer closes on an insight that carries over, not only a metric (Aced).
7. **Length.** A first telling of 1.5 to 3 minutes, then the interviewer probes (MIT: 2 to 3 minutes; CoPilot: 1.5 to 2). A pitch: 60 to 90 seconds, up to two minutes at senior level (Huru).

## Where the beats come from in the bank

| Beat | Bank field |
|---|---|
| Situation, stakes | `story.situation`; the role's `context` and `scope` |
| Task (your remit) | the role's `scope`; `story.situation` |
| The call | `story.call`: what you decided and what you ruled out |
| Actions and people | `story.call`, `story.with` |
| Obstacle | `story.obstacle`: who pushed back and why, the risk, the setback |
| Result | `story.result`, restating the figures of its `entries` |
| Reflection | `story.learned` |

A shape whose weight sits on a field the story lacks (a conflict with no `obstacle`, a failure with no `learned`) is why an answer is `partial`. Only the candidate can supply those details.

## The shapes

### pitch: “Tell me about yourself”

| Beat | Time | Says |
|---|---|---|
| Now | about 20 s | The current role and scope, and one result |
| Before | about 40 s | The thread through your earlier roles, one relevant result per stop at most |
| Next | about 20 s | What you want to do next, and why this role |

The interviewer picks the thread for the next question, so the results named here are the stories you must have ready. Trap: reciting the CV, which the interviewer already holds, or ending anywhere but on this role (Huru). The “next” beat needs your own motivation: a coach should ask, not supply one.

### impact: a project you’re proud of, end to end, the most complex

Headline → situation and stakes (why it mattered) → your task → **the call**, with the alternative → two or three actions you took → result with base and scope → reflection (why it mattered, what you would change).

Weight on the call and the actions. For “end to end”, the arc is the point: where the problem came from, how success was defined before launch, the path to launch, what happened after. For “most complex”, how you broke it into parts. Trap: a team story told in “we”, or a list of activities with no decision in it.

### ownership: took ownership, tight deadline, nobody asked, AI in your work

Headline → **the risk**: what would have happened if nobody acted → why you stepped in → the plan, and what you cut → actions → result → reflection.

The risk is what makes stepping in matter; StrategyCase calls it the outcome expectation. Trap: no cost of doing nothing, or not saying what you left out to make the date.

### decision: data, trade-off, incomplete information, said no, how you knew it worked

The decision in one line → the options on the table → the evidence and where it came from → **the call, and what you gave up** → the guardrail or the condition that would have reversed it → result → reflection.

Name the tension, weigh the cost of being wrong in each direction, and commit with a condition for reversing; “I'll monitor it closely” is not one (Aced). Trap: data as decoration, with no alternative it ruled out.

### conflict: a colleague, a manager, conflicting priorities

Headline: who (by role) and about what → **their position, stated fairly, and why it was reasonable** → your position and your evidence → what you did (listened, brought data, proposed a test, raised it in the open) → the outcome: whose position changed, including yours → how they worked together after → reflection.

Weight on stating the other side fairly and on how it was resolved. Trap: the other person as a villain, a misunderstanding passed off as a conflict, or no resolution. Names stay out; roles are enough.

### influence: convinced people without authority, worked across functions

What you wanted and why → who had to agree, and **their objection in their terms** → how you moved them (evidence, a trial, a reframe in their terms) → what you gave up or changed in your own position → result → reflection.

Trap: “I convinced them” with no how. Vagueness about how you changed their minds is the mistake that sinks this dimension in McKinsey's interview (StrategyCase, Connection).

### growth: failed, was wrong, critical feedback, weakness

**Own it in the first sentence** → short context → your part, without blame → what it cost → what you did about it → what you learned → **proof of change**: a later moment when you did it differently.

- Feedback: the feedback near word for word and from whom (by role) → your first reaction → what you changed → how you know it worked.
- Weakness: a real one, not a strength in disguise → when it last showed → what you do about it → evidence that it works.

Amazon asks how candidates have “succeeded, failed and grown”; dodging the setback, or owning it with no learning, sinks McKinsey's Growth dimension (StrategyCase). Trap: a failure that was someone else's, or no proof of change.

### people: helped someone grow, changed how a team works, raised the quality bar

Who (by role) and where they started → what they needed, or what had to change → **what you did, specifically** (coaching, training, a standard, automation) → who resisted or what was hard → where they got to (a role, an output, a quality measure) → reflection.

Trap: talking about the analysis instead of the people (StrategyCase, Leadership).

### customer: an insight that changed the product, a difficult customer, winning trust

Who the customer was (a segment or a role if names are confidential) → what they said or did, and how you checked it was more than one voice → what you concluded and changed → the result for them, then for the business → reflection.

Trap: a customer quote with nothing changed after it.

## Consulting: one story, probed

McKinsey's Personal Experience Interview spends 10 to 20 minutes on one story and probes it hard (“What exactly did you say, and why?”). StrategyCase's SCORE (situation, complication, outcome expectation, remedial actions, end result) is the same shape with the risk named and about 80% of the time on the actions. For a consulting firm, practise fewer questions and probe each one for ten minutes; the dimensions and the bank's questions that answer them are in `rubric.md`.
