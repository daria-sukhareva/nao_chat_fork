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

| Block | Arm | Seed     | Date       | Results file                       | Cost   | Valid | Notes                                                                                            |
| ----- | --- | -------- | ---------- | ---------------------------------- | ------ | ----- | ------------------------------------------------------------------------------------------------ |
| 1     | N   | 20261126 | 2026-12-19 | evals_results_20261219_215330.json | $12.26 | no    | stopped at the $12 cap after 23 of 40 trials; see deviation 1; rerun below                       |
| 1     | N   | 20261126 | 2026-12-20 | evals_results_20261220_004208.json | $22.16 | yes   | rerun, deviation 1; 40/40 trials, no errors, no web calls                                        |
| 2     | D   | 20261127 | 2026-12-20 | evals_results_20261220_031233.json | $24.91 | yes   | 40/40 trials, no web calls; 3 judge metric_errors, rejudged after block 12                       |
| 3     | A   | 20261128 | 2026-12-20 | evals_results_20261220_135012.json | $27.41 | yes   | 40/40 trials, no web calls, cap $40 (deviation 2); 1 judge metric_error, rejudged after block 12 |
| 4     | A   | 20261129 |            |                                    |        |       |                                                                                                  |
| 5     | D   | 20261130 |            |                                    |        |       |                                                                                                  |
| 6     | B   | 20261131 |            |                                    |        |       |                                                                                                  |
| 7     | D   | 20261132 |            |                                    |        |       |                                                                                                  |
| 8     | B   | 20261133 |            |                                    |        |       |                                                                                                  |
| 9     | N   | 20261134 |            |                                    |        |       |                                                                                                  |
| 10    | N   | 20261135 |            |                                    |        |       |                                                                                                  |
| 11    | B   | 20261136 |            |                                    |        |       |                                                                                                  |
| 12    | A   | 20261137 |            |                                    |        |       |                                                                                                  |

Spend before block 1: about $121 of $300. Stop at $270 (section 7), raised by deviation 1.

## Deviations

1. **Cost cap and budget (2026-12-19).** Section 7 set `--max-cost $12` from about $0.21 a trial,
   which counted the agent only. Block 1 cost $0.205 a trial for the agent and $0.328 for the
   judge, $0.53 in all, so it stopped at the cap after 23 of 40 trials and is invalid. A full
   block costs about $21.50, and 12 blocks would bring the ledger to about $391. Decided before any
   score was read: raise `--max-cost` to $26 per block, raise the stop from $270 to $470 and the
   budget from $300 to $500, still keeping $30 for the judge work after the run. Block 1 is rerun
   in full with the same seed, because `nao evals` can't run only the missing cases; the partial
   file is kept and not analyzed. Design, cases, arms and analysis are unchanged.
2. **Per-block cap raised to $40 (2026-12-20).** Block 2 (D) cost $24.91, $1.09 under the $26
   cap, with the judge at $17.15. A block over the cap is invalid and costs a full rerun. Decided
   after block 2 and before block 3 ran, with no score read: `--max-cost` is $40 from block 3 on.
   The stop stays at $470 and the budget at $500; the cap only guards a single block. Block 3 cost
   $27.41, so it would have been invalid under the old cap.
