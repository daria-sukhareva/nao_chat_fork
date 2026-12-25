# Retrospective: confirmatory blocks 2 to 5, a second cap change, and judge temperature

**Date:** 2026-12-20
**Scope:** confirmatory blocks 2 to 5, raising the per-block cost cap, which model the study runs on,
and what newer models' handling of `temperature` means for measuring judge variation.
**Status:** blocks 1 to 5 are done and valid; block 6 (B) is next. No score has been read (section
5). Deviation 2 raised the per-block cap to $40.

This follows the [2026-12-19 retrospective](retrospective_2026-12-19.md).

---

## What we did

1. **Ran blocks 2 to 5** (D, A, A, D). Each ran 40 of 40 trials with no web calls, and each passed
   the harness's confirmatory checks against the arm manifest. Costs were $24.91, $27.41, $23.79 and
   $23.65. Five judge `metric_error`s so far (3 in block 2, 1 in block 3, 1 in block 5) are rejudged
   once after block 12, as section 6 says.
2. **Raised the per-block cap from $26 to $40** (deviation 2). Block 2 came within $1.09 of the $26
   cap, and a block over the cap is invalid and costs a full rerun. Decided after block 2 and before
   block 3, with no score read. The $470 stop and $500 budget did not change. Block 3 cost $27.41, so
   it would have been invalid under the old cap.
3. **Checked which model the run uses.** The run settings leave the model to the project default,
   so the check reads the model each trial recorded. Agent and judge are both
   `anthropic:claude-sonnet-4-6` on every trial of blocks 1 to 5, as section 5 requires.

## Sonnet 4.6 is two Sonnet generations old

The Models API dates Sonnet 4.6 to 2026-02-17. Sonnet 5 (2026-06-29) and Sonnet 5.5 (2026-09-28)
both came out before the preregistration was frozen on 2026-12-19. The run stays on 4.6: section 5
fixes the model, and switching mid-run would put a model change on top of the block order. The
whitepaper has to say why the study used 4.6 and that its results are for 4.6.

An exploratory add-on was discussed: blocks on Sonnet 5.5 after block 12, kept out of the
confirmatory analysis. It is not decided yet; see "Still open".

## Judge temperature

The preregistration has the judge at temperature 0. That works only because of how this container
is pinned, and newer models don't allow it at all.

**What the API allows**

- Sonnet 5.5 and the other current models accept `temperature`, `top_p` and `top_k` only at their
  default values. Any other value returns a 400 error.
- From API version `2026-10-21`, sending any sampling parameter is an error on every model,
  Sonnet 4.6 included.
- The container has Anthropic SDK 0.86.0 and DeepEval 4.2.3. The SDK sends API version
  `2023-06-01`, which still accepts temperature 0 on Sonnet 4.6. Upgrading the SDK would move the
  requests to the newer API version and break the judge.
- The agent is not affected: the project sets no sampling parameters, so nao sends none.

**Why the rule exists.** Anthropic's documentation states the rule but not its reason. Our reading:
extended thinking has long required the default temperature. With thinking on by default in the
newer models, that restriction now covers every request, and effort replaces sampling as the
setting you can change. Temperature 0 also never made outputs reproducible, because batching,
hardware and floating-point order make them vary anyway.

**What it means for judge variation**

- Our judge is already not deterministic at temperature 0. The study handles that by rejudging
  `metric_error`s once (section 6), and `nao evals rejudge` can rescore saved answers without the
  agent, so any spread between two judgings is judge noise, not agent noise.
- A replication on current models cannot set temperature 0. It would hold the judge steady by
  pinning everything else: judge model, rubric version, a structured score format and the effort
  level.
- In place of temperature 0, it would judge each answer several times and take the median or
  majority, then report the judge's spread as a measured number. At our costs, where the judge is
  about 60% of each trial, three judgments per answer would roughly double the cost of a block.
- Agreement with human raters (the blind sheets) stays the main check on the judge, ahead of
  whether the judge agrees with itself.

The whitepaper's limitations should say that the judge ran at temperature 0 on Sonnet 4.6, which
current models no longer allow, so a replication would use repeated judgments and report their
spread.

## What we learned

- **A dependency pin can be part of the design.** Temperature 0 is in the preregistration, but
  what keeps it working is SDK 0.86.0 sending an old API version. Nothing in the preregistration
  records that. The SDK and DeepEval versions stay frozen until the run and the rejudge are done.
- **"Defaults to the project setting" hides the model.** The result file's run config shows the
  model as null, so the per-trial record is the only reliable source. Check it on every block.
- **`--judge-model` defaults to the agent model.** Any run with a different agent model has to
  pass the judge model explicitly, or its scores are on a different scale.

## Decisions

1. Deviation 2: the per-block cap is $40 from block 3 on.
2. The confirmatory run stays on Sonnet 4.6 for agent and judge.
3. The Anthropic SDK and DeepEval stay pinned until after the rejudge.

## Still open

- Blocks 6 to 12, then the rejudge of every judge `metric_error`.
- The Sonnet 5.5 add-on: A only, or A and B; whether to add Sonnet 5.5 to nao's model list in
  `apps/backend/src/agents/provider-meta.ts` after block 12, which is outside the eval code; a
  smoke test on dev cases first; the budget (two blocks would pass the $470 stop). Any agreed plan
  goes in `run_log.md` before scores are read.
- The whitepaper: why the study used Sonnet 4.6, and the judge temperature limitation.
- Carried over from 2026-12-19: the third blind sheet, the analysis, re-rating sheet 1, and whether
  the dev references cut by start or end time.
