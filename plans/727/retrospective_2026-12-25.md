# Retrospective: the third blind sheet and re-rating sheet 1

**Date:** 2026-12-25
**Scope:** drawing the third blind rating sheet from the confirmatory run, making the re-rating copy
of sheet 1, and the order in which the author rates them.
**Status:** both sheets are drawn and committed blank with their keys (`f073de360`, not pushed).
Rating has not started. No score has been read.

This follows the [2026-12-23 retrospective](retrospective_2026-12-23.md).

---

## Why the judge is checked again

C2 rests on one number, the judge's Correctness score for each answer. The study can only claim a
difference between B and A if that judge orders answers the way a person would, and doesn't favour
one arm. Sheets 1 and 2 were used to choose the judge for the confirmatory run, so they can't also
test it: a judge picked because it fit two sheets will look good on those two sheets. Phase 4 of the
plan, fixed before the freeze, therefore asks for a third sheet of answers nobody has rated, drawn
from the confirmatory run itself.

Phase 4 also asks for a second pass on sheet 1 after at least two weeks. The judge is compared with
one rater, the author, and there is no second person. How far the author agrees with themselves sets
a ceiling on how far the judge can be expected to agree with them. Without it, a low correlation
could mean a poor judge or an inconsistent rater, and there would be no way to tell which.

## What we did

1. **Drew the third blind sheet** (`judge_validation/rating_sheet_2026-12-25.md`, items T01 to
   T30). The rules fixed in Phase 4: 30 root-cause answers from the confirmatory run, 15 from A and
   15 from B, drawn with a fixed seed, with arm labels and tool traces removed, rated on the same
   scales before the judge's scores are opened. The choices Phase 4 left open, decided today before
   drawing:
    - **Seed 20261125**, the study seed.
    - **One A and one B answer for each of 15 cases.** The seed picks 15 of the 22 root-cause cases,
      then one of the three trials per arm for each. With every case once in each arm, a hard or easy
      case can't make the arm bias look larger or smaller. Drawing 15 A and 15 B answers
      independently could have put different cases in each arm.
    - **The full confirmatory references**, the text the judge scored against, so the author and
      the judge rate against the same thing.
    - **Answers verbatim** except that citation tags are reduced to their numbers, as on sheet 2.
      One answer (T25) names the metrics tree and so gives away its arm. It is kept as written, as
      on sheet 1, and flagged `arm_hint_in_text` in the key, so the fit can be reported with and
      without it.
2. **Wrote the key without reading it.** `rating_key_2026-12-25.json` holds each item's arm, block,
   trial and the judge's Correctness and Completeness scores and reasons. The script
   (`confirmatory/make_rating_sheet.py`) copies them from the results files and prints only the item
   count, so nobody has seen a score.
3. **Made the re-rating copy of sheet 1** (`judge_validation/rerating_sheet_2026-12-25.md`, items
   V01 to V20). The same 20 answers and short references, reshuffled with seed 20261225, renamed so
   the R numbers don't show, on sheet 1's 0 to 10 scales, with the first pass's scores and notes
   removed. The key maps each V item to its R item and holds no scores. Made by
   `judge_validation/reshuffle_sheet.py`. Sheet 1 was rated on 2026-11-24, so the gap is over four
   weeks, more than the two the plan asks for.
4. **Committed both sheets blank, with their keys**, before any rating, so the history shows the
   draw came first.

## What happens next, and why in this order

50 ratings in all: 20 on the re-rating sheet, then 30 on the third sheet.

**Re-rating first.** It is a second look at answers the author has already rated. Doing it before
the new sheet keeps the new answers, which come from a later dataset with longer references, from
shifting how they read the old ones. While rating, they don't open sheet 1 or its key.

**Then the third sheet.** Its key stays closed until all 30 items are rated.

**After both are rated:**

- **The author's consistency**, from the re-rating: how closely the second pass matches the first,
  item by item. The paper reports it as intra-rater reliability, and it is the ceiling to read the
  judge's agreement against.
- **The judge's fit**, from the third sheet, against the bar fixed in Phase 4:
    - Correctness counts as fit for the primary metric if its rank correlation with the author is
      at least 0.5, and its arm bias (mean error on B answers minus mean error on A answers) is
      within ±0.1.
    - If either fails, C2 is reported as exploratory, whatever its result.
    - Completeness is reported with its measured arm bias, as a guardrail, with no pass bar.

The fit verdict comes before the C1 and C2 results are opened, so it can't be shaped by them.

## What a second rater would change

There is no second rater: the author is the only person available. This section records what that
costs, so the whitepaper can state the limitation plainly. With one rater the check shows whether
the judge agrees with the author. A second rater would also show whether it agrees with how people
in general would score these answers.

**Agreement between people, not only within one.** The re-rating measures how consistent the author
is with themselves. A second rater would measure how far two people agree, which shows whether the
scales and references are clear enough for someone else to apply them the same way, or whether the
scores partly reflect one person's habits. The usual measures are a weighted kappa, an ICC or
Krippendorff's alpha, each with an interval.

**A relative bar for the judge.** The current bar is fixed: rank correlation of at least 0.5. With
two raters the natural bar is relative: the judge is good enough if it agrees with each person
about as well as the two agree with each other. If the raters reach only 0.6, a judge at 0.55 is
nearly as good as a person; if they reach 0.9, the same 0.55 is poor. With one rater, the re-rating
stands in for that ceiling, but it measures consistency, not whether the rating task is clear.

**Less of the author's own bias.** This is what matters most. The author wrote the tree, the cases
and the references, and hopes B wins. Even blind, B answers may be recognisable by their style
(T25 names the tree), and could be rated differently. The measured arm bias is the judge against the
author, so any lean in the author's own ratings is built into it and can't be seen. A second rater
who knows the domain but didn't write the tree and doesn't know the hypothesis would expose it: if
the author's ratings favour B relative to theirs, that shows. The plan already lists "one person
wrote the tree, the cases, and the labels" as a confirmed threat; a second rater is the main thing
that would reduce it.

**Better labels to judge against.** Where two raters disagree, their scores are averaged or the
disagreement is settled by discussion, and the judge is checked against that combined label, which
is less noisy than either person alone. The disagreements also point to unclear references and weak
spots in the scales.

**How it would have run.** The second rater trains on the dev sheets, the two agree how to apply
the scales, each rates the same 30 answers without discussing them, and they then compare, settle
disagreements, and report agreement before and after settling. The re-rating would still be worth
doing, but would matter less.

**What the study does instead.** The cases and references are generated by rule from the data, not
written by hand; the sheets are blind and shuffled; the re-rating measures the author's
consistency; the answers and labels are published so others can re-rate them; and the whitepaper
states the single rater as a limitation. Adding a rater later could only be exploratory, since the
preregistration fixes the bar as the author against the judge.

## Decisions

1. The third sheet pairs one A and one B answer per case, seed 20261125, full confirmatory
   references.
2. T25 is kept verbatim and flagged, not removed or edited.
3. The re-rating keeps sheet 1's short references and 0 to 10 scales, so the two passes are rated
   on the same terms.
4. Rating order: re-rating sheet, then the third sheet, then the analysis.

## Still open

- Rate the re-rating sheet, then the third sheet.
- Push `f073de360` so the draw has a public timestamp from before rating.
- Commit this retrospective.
- The preregistered analysis: judge fit, then C1, then C2, then the guardrails, then the
  exploratory results, with Faithfulness reported alongside its missing counts.
- Carried over: the Console check for the failed block 8 attempt, the Sonnet 5.5 add-on's budget,
  the whitepaper's notes on Sonnet 4.6 and judge temperature, and whether the dev references cut by
  start or end time.
