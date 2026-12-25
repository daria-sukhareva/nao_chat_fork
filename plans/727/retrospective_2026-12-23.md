# Retrospective: the confirmatory run finishes, a crashed block, and rejudging failed judgments

**Date:** 2026-12-23
**Scope:** confirmatory blocks 6 to 12, the block lost when Docker stopped, and the attempt to
rejudge the failed Faithfulness judgments: what failed, why we think it failed, and what we did.
**Status:** all 12 confirmatory blocks are done and valid. The section 6 rejudge is done
(deviation 4). No score has been read. Next are the third blind sheet and the analysis.

This follows the [2026-12-20 retrospective](retrospective_2026-12-20.md).

---

## What we did

1. **Ran blocks 6 to 12** (B, D, B, N, N, B, A). Every block ran 40 of 40 trials with no web calls,
   passed the harness's confirmatory checks against its arm manifest, and recorded Sonnet 4.6 as
   agent and judge on every trial. Block costs ranged from $23.24 to $31.87.
2. **Lost block 8 to a Docker crash** (deviation 3). Docker Desktop stopped partway through block 8. `nao evals` writes the results file and the ledger entry only when a block ends, so nothing
   was saved, and the attempt's API spend is not in the ledger. The agent's chats were in nao's
   database inside the container, which is not on a volume, and recreating the container removed
   them. They held answers only, never scores, and a partial block is not analyzed anyway. Block 8
   was rerun in full with the same seed.
3. **Checked skill use across A and N.** `load_skill` counts swing between blocks (32 in block 1,
   0 in blocks 9 and 10), because the agent also opens the skill file with `read`. Counting either
   route, every A and N block reaches the skill in 32 or 33 of 40 trials. That is process data, not
   a score, and it means N and A get the same context in practice.
4. **Rejudged the failed judgments** (deviation 4), described below.
5. **Wrote the PR description** for `feature/evals-pr` (PR 6): what the study is, the arms, the
   tests, how `nao evals` works, status and limitations.

## Rejudging the failed judgments

### What failed

After block 12, 15 of 480 trials had a failed judgment. All 15 were Faithfulness, one of the RAG
triad's referenceless metrics. Correctness and Completeness had no failures in any block, so C1,
C2 and the guardrails are unaffected. The RAG triad is exploratory (section 3).

- 11 failed because the judge returned invalid JSON.
- 4 failed with a connection error (blocks 8 and 11).

The failures were uneven across arms: A 1, N 0, B 7, D 7.

### What we tried, and why

1. **Treat them as missing.** Section 6 says a failed judgment is rejudged once and only then
   counted as missing. Since the RAG triad is exploratory, recording the 15 as missing without a
   rejudge was considered. It was dropped the same day: with B and D losing about 6% of their
   Faithfulness values and A and N almost none, which answers go missing could bias the exploratory
   Faithfulness comparison.
2. **Rejudge whole files.** `nao evals rejudge` rescores every answer in a file. Rejudging the six
   affected files in full would have cost about $60 and passed the $470 stop.
3. **Rejudge only the failed trials.** `plans/727/confirmatory/subset_for_rejudge.py` copies each
   affected file's failed trials into a `rejudge_input_*.json` file, keeping the run, config and
   provenance and adding the source file's sha256. The source files are unchanged, and each answer
   keeps its `answer_id`, so a rejudgment maps back to its trial. Each copy was rejudged once with
   the original judge, `--metrics rag --judge-repeats 1 --max-cost 5`, because the RAG suite is the
   smallest that contains Faithfulness. The analysis takes only Faithfulness from the rejudge.

### What happened

| Result                      | Count | Trials                                                                          |
| --------------------------- | ----- | ------------------------------------------------------------------------------- |
| Recovered                   | 6     | D block 2 E22; B block 8 E07, F4; B block 11 E15, L6, E07                       |
| Failed again (invalid JSON) | 7     | A block 3 L1; D block 2 E04, N3; D block 5 E04; D block 7 E01, L2; B block 8 L2 |
| Not rejudged (cost cap)     | 2     | D block 7 E21; B block 8 E04                                                    |

All 4 connection errors recovered. Only 2 of the 11 invalid-JSON failures did.

The rejudge cost $19.53, against an estimate of about $5. Faithfulness on a long answer costs $1 to
$2.80, and two of the six files reached their $5 cap before judging every answer. Rejudging the
last two would have taken the ledger close to the $470 stop, so they were left unjudged and count
as missing.

Faithfulness now has 9 missing values: A 1, N 0, B 2, D 6.

### Why the JSON failures repeat: output limit, long context, temperature 0

**The judge's output limit.** Our judge wrapper calls Claude with `max_tokens` 4096
(`CLAUDE_JUDGE_MAX_TOKENS` in `judge.py`). DeepEval's Faithfulness makes several judge calls: it
extracts the truths in the retrieval context, extracts the claims in the answer, and then gives a
verdict per claim, each step as JSON. If one step's JSON is longer than 4096 tokens, the response
is cut off mid-JSON and DeepEval reports "invalid JSON".

The rejudge's token counts fit this. These are counts, not scores:

- Every answer that succeeded made 4 judge calls.
- Every answer that failed again stopped after 2 calls, having written 4,284 to 4,775 output
  tokens. That is about what one call at the 4096 cap plus one short call would produce.

This is a strong hint, not proof. The result file sums tokens per metric, not per call, so it
can't show that a single call stopped at the cap. Printing the judge's raw response and stop reason
for one failed answer would settle it.

**Long context makes it more likely.** The failed trials' retrieval context is much larger: a median
of about 241,000 characters, against about 93,000 for the rest. 10 of the 15 are in the top quarter
of all 480 trials by context size, and the L2 failures in blocks 7 and 8 sent the judge about 790,000
to 800,000 input tokens. More context means more truths to list, and a longer list
is more likely to pass the output limit. Context size is not the whole story, though: N3 and E01
failed with about 25,000 judge input tokens. The output limit looks like the cause, and long context the main
way to reach it.

**Temperature 0 makes the failure repeat.** At temperature 0 the judge gives nearly the same
response to the same prompt. An answer whose truths list ran past 4096 tokens once does so again,
so a single rejudge mostly reproduces the failure. A connection error is a network event, so it
recovered every time. Rejudging once helps with transient failures, not with a failure built into
the judge's settings.

**What this means for the results.** The missing Faithfulness values are not random. They come
from the answers with the most retrieved context, which are mostly in arm D. A Faithfulness
comparison can only cover the answers the judge could score, and it is reported with the missing
counts per arm and read as possibly biased. Correctness and Completeness are complete.

**What would fix it, after the study.** The judge settings are frozen until the analysis is done.
A later study could raise the judge's output limit for the RAG metrics, or have DeepEval cap how
many truths it extracts, and should record each judge call's stop reason so a cut-off response is
named as one. It could also check, before the run, how long the judge's JSON gets on the largest
contexts in the dev set.

## What we learned

- **A rejudge only fixes transient failures.** At temperature 0 a failure that comes from the
  judge's settings, such as an output limit, comes back the same way. Before planning a rejudge,
  check whether the failure is a network error or something the prompt and settings cause.
- **Estimate rejudge cost from the failed answers, not the average.** Failures cluster in the
  longest contexts, which are also the most expensive to judge. The $5 estimate used the average
  trial; the real cost was four times higher.
- **A harness that writes only at the end loses everything in a crash.** Writing each trial as it
  finishes would have saved most of block 8. That is a change to the eval code, so it waits until
  after the study.
- **Check where an app keeps its data before recreating a container.** nao's chat database was
  inside the container, and recreating it removed the only copy of block 8's answers. Here it
  didn't matter, but it should have been checked first.
- **Count each route to a file, not one tool.** `load_skill` alone suggested the skill was skipped
  in some blocks. Counting `read` on the skill file too showed it wasn't.

## Decisions

1. Deviation 3: block 8 rerun in full after the Docker crash.
2. Deviation 4: the 15 failed Faithfulness judgments were rejudged once from subset files; the 2
   the cost cap left unjudged, and the 7 that failed again, are missing.
3. The judge's settings are not changed before the analysis, though they cause most of the
   failures.

## Still open

- The third blind rating sheet, before anyone sees results.
- The preregistered analysis: C1, then C2, then the guardrails, then the exploratory results,
  with Faithfulness reported alongside its missing counts.
- Commit `run_log.md` and `subset_for_rejudge.py`.
- Check the Anthropic Console for today's spend, since the failed block 8 attempt is not in the
  ledger (about $454 so far).
- The Sonnet 5.5 add-on no longer fits under the $470 stop and needs its own budget.
- Carried over: the whitepaper's note on why the study used Sonnet 4.6, and the judge temperature
  limitation; re-rating sheet 1; whether the dev references cut by start or end time.
