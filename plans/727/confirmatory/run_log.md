# Confirmatory run log: metrics-tree-001

Preregistration: [`preregistration.md`](../preregistration.md), frozen at tag
`metrics-tree-001-prereg` (nao fork `e184ed42`, kwwhat `1d504eb`).

## Block order

Section 5 fixes the seed, 20261125, but not the procedure. Drawn 2026-12-19, before the first
block, by shuffling the 12 blocks listed in the plan's arm order (A, B, N, D, three each):

```python
import random
blocks = [arm for arm in "ABND" for _ in range(3)]
random.Random(20261125).shuffle(blocks)
# ['N', 'D', 'A', 'A', 'D', 'B', 'D', 'B', 'N', 'N', 'B', 'A']
```

Each block's case order is shuffled with `--seed`, set to 20261125 plus the block number, so every
block's order can be reproduced.

## Per block

1. Build the arm: `build-arm.sh --confirmatory <arm> ~/github/kwwhat/demo/chat-bi ~/github/kwwhat/demo/chat-bi/arm`.
2. Rebuild and restart chat-bi on the confirmatory warehouse; the sync must report no errors.
3. Check in the UI that web search is off.
4. Run the block:

```bash
docker exec -it demo-confirmatory-chat-bi-1 sh -c 'cd /app/kwwhat && nao evals \
  --experiment metrics-tree-001 --arm-manifest /kwwhat/demo/chat-bi/arm.json \
  --block <n> --seed <20261125 + n> --repeats 1 --max-cost 40 --confirmatory -u <login>'
```

5. Check `run.confirmatory` is valid and no trial called `web_search` or `web_fetch`. Don't read
   scores until all 12 blocks are done (section 5).

## Blocks

| Block | Arm | Seed     | Date       | Results file                       | Cost    | Valid | Notes                                                                                                            |
| ----- | --- | -------- | ---------- | ---------------------------------- | ------- | ----- | ---------------------------------------------------------------------------------------------------------------- |
| 1     | N   | 20261126 | 2026-12-19 | evals_results_20261219_215330.json | $12.26  | no    | stopped at the $12 cap after 23 of 40 trials; see deviation 1; rerun below                                       |
| 1     | N   | 20261126 | 2026-12-20 | evals_results_20261220_004208.json | $22.16  | yes   | rerun, deviation 1; 40/40 trials, no errors, no web calls                                                        |
| 2     | D   | 20261127 | 2026-12-20 | evals_results_20261220_031233.json | $24.91  | yes   | 40/40 trials, no web calls; 3 failed Faithfulness judgments, rejudged (deviation 4)                              |
| 3     | A   | 20261128 | 2026-12-20 | evals_results_20261220_135012.json | $27.41  | yes   | 40/40 trials, no web calls, cap $40 (deviation 2); 1 failed Faithfulness judgment, rejudged (deviation 4)        |
| 4     | A   | 20261129 | 2026-12-20 | evals_results_20261220_163509.json | $23.79  | yes   | 40/40 trials, no errors, no web calls                                                                            |
| 5     | D   | 20261130 | 2026-12-20 | evals_results_20261220_190337.json | $23.65  | yes   | 40/40 trials, no web calls; 1 failed Faithfulness judgment, rejudged (deviation 4)                               |
| 6     | B   | 20261131 | 2026-12-20 | evals_results_20261220_231408.json | $26.27  | yes   | 40/40 trials, no errors, no web calls                                                                            |
| 7     | D   | 20261132 | 2026-12-21 | evals_results_20261221_014821.json | $26.28  | yes   | 40/40 trials, no web calls; 3 failed Faithfulness judgments, rejudged (deviation 4)                              |
| 8     | B   | 20261133 | 2026-12-21 | none                               | unknown | no    | Docker Desktop stopped during the run; no results file or ledger entry was written; see deviation 3; rerun below |
| 8     | B   | 20261133 | 2026-12-22 | evals_results_20261222_122449.json | $31.87  | yes   | rerun, deviation 3; 40/40 trials, no web calls; 4 failed Faithfulness judgments, rejudged (deviation 4)          |
| 9     | N   | 20261134 | 2026-12-22 | evals_results_20261222_153209.json | $24.37  | yes   | 40/40 trials, no errors, no web calls                                                                            |
| 10    | N   | 20261135 | 2026-12-23 | evals_results_20261223_014147.json | $23.47  | yes   | 40/40 trials, no errors, no web calls                                                                            |
| 11    | B   | 20261136 | 2026-12-23 | evals_results_20261223_140757.json | $26.32  | yes   | 40/40 trials, no web calls; 3 failed Faithfulness judgments, rejudged (deviation 4)                              |
| 12    | A   | 20261137 | 2026-12-23 | evals_results_20261223_223827.json | $23.24  | yes   | 40/40 trials, no errors, no web calls                                                                            |

Spend before block 1: about $121 of $300. Stop at $270 (section 7), raised by deviation 1.

## Deviations

1.  **Cost cap and budget (2026-12-19).** Section 7 set `--max-cost $12` from about $0.21 a trial,
    which counted the agent only. Block 1 cost $0.205 a trial for the agent and $0.328 for the
    judge, $0.53 in all, so it stopped at the cap after 23 of 40 trials and is invalid. A full
    block costs about $21.50, and 12 blocks would bring the ledger to about $391. Decided before any
    score was read: raise `--max-cost` to $26 per block, raise the stop from $270 to $470 and the
    budget from $300 to $500, still keeping $30 for the judge work after the run. Block 1 is rerun
    in full with the same seed, because `nao evals` can't run only the missing cases; the partial
    file is kept and not analyzed. Design, cases, arms and analysis are unchanged.
2.  **Per-block cap raised to $40 (2026-12-20).** Block 2 (D) cost $24.91, $1.09 under the $26
    cap, with the judge at $17.15. A block over the cap is invalid and costs a full rerun. Decided
    after block 2 and before block 3 ran, with no score read: `--max-cost` is $40 from block 3 on.
    The stop stays at $470 and the budget at $500; the cap only guards a single block. Block 3 cost
    $27.41, so it would have been invalid under the old cap.
3.  **Block 8 interrupted (2026-12-21).** Docker Desktop stopped while block 8 (B) was running.
    `nao evals` writes the results file and the ledger entry only at the end, so nothing from the
    attempt was saved and its API spend is not in the ledger. It is not a cost or validity stop and
    no score was read. As in deviation 1, block 8 is rerun in full with the same seed and arm.
4.  **Failed judgments rejudged from subset files (2026-12-23).** After block 12, 15 of 480 trials
    had a failed judgment, all in Faithfulness: 11 returned invalid JSON and 4 had a connection error
    (blocks 8 E07 and F4, block 11 E15 and E07). Correctness and Completeness have no failures, so C1,
    C2 and the guardrails are unaffected. Section 6 rejudges a failed judgment once, but
    `nao evals rejudge` rescores every answer in a file, and rejudging the six affected files in full
    would cost about $60 and pass the $470 stop. Decided after block 12 and before any score was
    read: `subset_for_rejudge.py` copies each affected file's failed trials into
    `rejudge_input_<source timestamp>.json`, keeping its run, config and provenance and adding the
    source's sha256; the source files are unchanged. Each copy is rejudged once with the original
    judge: `nao evals rejudge <copy> --metrics rag --judge-repeats 1`, since the RAG suite is the
    smallest that contains Faithfulness. The analysis takes only Faithfulness from the rejudge,
    matched by `answer_id`, and the other two RAG metrics keep their original scores. A Faithfulness
    value that fails again is missing, and missing values are reported per arm. Treating the 15 as
    missing without a rejudge was considered the same day and dropped, because the failures are
    uneven across arms (A 1, N 0, B 7, D 7).

Trials rejudged under deviation 4:

| Arm | Block | Trials           |
| --- | ----- | ---------------- |
| A   | 3     | L1               |
| B   | 8     | E07, F4, L2, E04 |
| B   | 11    | E15, L6, E07     |
| D   | 2     | E04, E22, N3     |
| D   | 5     | E04              |
| D   | 7     | E01, L2, E21     |

Outcome (2026-12-23). The six rejudges cost $19.53 with the Sonnet 4.6 judge, against an estimate
of about $5, because Faithfulness on a long answer costs $1 to $2.80. Two of them reached their $5
cap before judging every answer. The two answers left unjudged are not rejudged, so that the ledger
stays under the $470 stop; they count as missing, like the answers that failed again. No score was
read.

| Result                      | Count | Trials                                                                          |
| --------------------------- | ----- | ------------------------------------------------------------------------------- |
| Recovered                   | 6     | D block 2 E22; B block 8 E07, F4; B block 11 E15, L6, E07                       |
| Failed again (invalid JSON) | 7     | A block 3 L1; D block 2 E04, N3; D block 5 E04; D block 7 E01, L2; B block 8 L2 |
| Not rejudged (cost cap)     | 2     | D block 7 E21; B block 8 E04                                                    |

All four connection errors recovered; 2 of the 11 invalid-JSON failures did. With the judge at
temperature 0, an answer that broke the judge's JSON once mostly breaks it again, so the 9 missing
Faithfulness values are not random: by arm, A 1, N 0, B 2, D 6. Faithfulness results are reported
with these counts, and read as possibly biased toward the answers the judge could score.
Correctness and Completeness are complete.

## Exploratory add-on: arm B on Sonnet 5.5

Decided 2026-12-20, after block 5 and before any score was read. Not part of the confirmatory
analysis (sections 5 and 9 are unchanged).

- **Question:** does a newer, cheaper model give better answers, and how much does the judge vary
  at default temperature?
- **Run:** one block of arm B after block 12 and the section 6 rejudge, seed 20261138, with agent
  and judge both `anthropic:claude-sonnet-5-5`, the judge at the model's default temperature, and an
  updated Anthropic SDK.
- **Order:** the SDK upgrade and the nao changes for Sonnet 5.5 happen only after the confirmatory
  run and its rejudge, so blocks 6 to 12 run on the frozen code.
- **Separating answers from judge:** changing agent and judge together mixes better answers with a
  different judge. Two `nao evals rejudge` runs on the 5.5 block's results file, which rescore the
  saved answers without calling the agent, separate them:
    1. **Answer quality:** rejudge once with `-j anthropic:claude-sonnet-4-6 --judge-repeats 1`, at
       temperature 0 as in the confirmatory run. This puts the 5.5 answers on the same scale as the
       4.6 B blocks. The new SDK rejects temperature 0, so this runs in the pinned confirmatory image.
    2. **Judge variation:** rejudge with `-j anthropic:claude-sonnet-5-5 --judge-repeats 3` at default
       temperature. The spread across the three judgments of each answer is the judge's variation,
       apart from the agent's.
