# Retrospective: confirmatory cases and preregistration

**Date:** 2026-11-30
**Scope:** the 40 confirmatory cases, generated from the confirmatory warehouse and reviewed by the
author one by one; the preregistration decisions.
**Status:** cases and preregistration committed (`e03355309`). Not yet frozen or tagged. No paid
agent or judge calls today, apart from the author's checks in the chat UI.

This follows the [2026-11-27 retrospective](retrospective_2026-11-27.md).

---

## What we did

1. **Generated the cases.** `confirmatory/generate_cases.py` writes 40 cases (22 root cause, 3
   no-change, 3 partial-period, 4 false-premise, 8 lookups) from the built warehouse. The cause and
   its scope come from the scenario; every number comes from SQL; questions are drawn from the
   templates with seed 20261125.
2. **Drafted the preregistration** with a recommendation per section. The author took every
   recommendation (`preregistration.md`).
3. **Reviewed the cases.** The author found JSON hard to review, so each case was read out as a
   question and an answer, with the planted scenario beside it, and the author accepted or changed
   it before the next.
4. **Started chat-bi on the confirmatory data** for the author's own checks, under the compose
   project `demo-confirmatory`, with the existing image tagged rather than rebuilt.

## What we learned

**A reference computed by SQL can still be wrong.** The numbers were queried, but the sentences
around them were written from the scenario, and some of them said what was planted rather than
what the data shows. Reading the cases out found five:

| Case | The reference said                          | The data shows                                                             |
| ---- | ------------------------------------------- | -------------------------------------------------------------------------- |
| L6   | Faulted minutes "spread across the network" | 4,136 of 6,629 on CH-133                                                   |
| E11  | "The failed attempts were" failed plug-ins  | 34 of 35, and 7 of 8 the week before                                       |
| E08  | Token rejections explain the drop           | Failed visits without an idTag also rose, 6 to 24, and can't be attributed |
| E21  | The same                                    | 12 to 37                                                                   |
| E05  | Visits outside the outage hours "held"      | 132 to 109, within chance but a visible fall                               |

Two more were stated loosely and checked before the author saw them (E12 "no retry", E18 "both
chargers"). The fix that worked: every claim that isn't a number is an assertion in the script, so a
sentence the data doesn't support stops generation. This is the facts-source decision of 2026-11-26
applied to prose: the scenario gives the cause, the warehouse gives everything else, including the
words "all", "held" and "none".

**References must follow the agent's conventions, not the author's.** The semantic model sets
`visit_end_ts` and `charge_attempt_stop_ts` as default time dimensions, "since a visit's outcome is
known only once it ends". The references and the seed checks cut by start time. Nobody looked until
a question about attempts per visit led to the semantic model. Switching changed 10 of 40 cases,
mostly by 1 or 2; E14's morning visits went from 25 to 20, and N2's day pair changed. A judge would
have penalized an agent for following its own documentation. Before computing references, read how
the agent is told to compute the same thing.

**Words carry causes the data doesn't show.** Two of the author's changes were of this kind:
"lost its connection" became "went offline", because a charger goes offline for many reasons, and
E12's "not because the charger faulted" became "not because of downtime", because the data shows no
downtime, not the absence of a fault. Both phrasings came from knowing what was planted. Only
someone who knows the domain reads them as claims.

**A metric with two valid definitions needs both in the reference.** Arm B's
`count-active-drivers` skill counts each anonymous visit as a driver, as an upper bound; A and D
count identified drivers only. L7, E07 and F4 gave only the identified count, so B's correct numbers
would have read as contradictions. This is the q030 problem of 2026-11-24 again. Where an arm's
context defines a metric differently, the reference gives both counts.

**The author adds what a careful answer would say.** E16's "It isn't a weekend pattern", E20's
attempts per visit and L5's first-attempt and troubled split each close a gap where a plausible
answer was neither supported nor contradicted. These came from reading as an operator, not from the
scenario.

**Hand patches don't survive.** Docker had stopped; the dev chat-bi container was gone, and with it
the rubric copied into it by hand on 2026-11-27. Nothing was lost that the freeze doesn't rebuild,
but a run on that container would have needed the patch reapplied. The confirmatory run uses only
images built from a clean commit.

## Decisions

From the preregistration (`preregistration.md`), all as recommended:

1. **Decision rule for C2:** meaningful improvement needs the interval above 0 and an estimate of at
   least +0.10; harm, no meaningful effect and inconclusive are named.
2. **Controls:** N − A passes if its interval includes 0, D − A if its interval is below 0. They gate
   C2, which then needs no correction.
3. **Guardrails:** Completeness and lookup Correctness margins of −0.10; cost and median latency at
   most 1.5 times A's; errors at most 10% per arm.
4. **Run order:** 12 interleaved blocks in a seeded order, replacing "N and D first", so drift over
   time doesn't fall on one arm.
5. **Exclusions and stopping:** errored trials score 0 and stay in; one rerun for a block that fails
   before answering; no interim look; stop at $270 of $300.
6. **q031:** the skill is frozen as it is. It is shared by every arm but D, so its failure doesn't
   bias B − A.
7. **Dataset:** `confirmatory/cases.jsonl` replaces the dev dataset in the confirmatory arms only.

From the review: the wording rules above ("went offline"; state what the data shows; both driver
counts), "token" kept as the term, E13 kept without CH-133's weekly range, and visits and attempts
cut by end and stop time throughout.

## Still open

- **The freeze:** rebuild the four arms from a clean commit with the confirmatory dataset; rebuild
  the chat-bi image from a clean nao commit and start it on the confirmatory volume; check the
  warehouse against the case fingerprints; tag before the first trial. Stop the review container
  first (it runs arm D on an untagged image).
- **The confirmatory run,** 12 blocks, about $100.
- **The third blind sheet,** 30 answers from the run.
- **Re-rate the first sheet** from about Dec 8, for intra-rater reliability.
- **Dev references:** the dev cases were written before the time-dimension finding; whether they cut
  by start or end time hasn't been checked. They are dev only, so this affects the pilot record, not
  the confirmatory result.
