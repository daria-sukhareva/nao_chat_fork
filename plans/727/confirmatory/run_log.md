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
  --block <n> --seed <20261125 + n> --repeats 1 --max-cost 12 --confirmatory -u <login>'
```

5. Check `run.confirmatory` is valid and no trial called `web_search` or `web_fetch`. Don't read
   scores until all 12 blocks are done (section 5).

## Blocks

| Block | Arm | Seed     | Date | Results file | Cost | Valid | Notes |
| ----- | --- | -------- | ---- | ------------ | ---- | ----- | ----- |
| 1     | N   | 20261126 |      |              |      |       |       |
| 2     | D   | 20261127 |      |              |      |       |       |
| 3     | A   | 20261128 |      |              |      |       |       |
| 4     | A   | 20261129 |      |              |      |       |       |
| 5     | D   | 20261130 |      |              |      |       |       |
| 6     | B   | 20261131 |      |              |      |       |       |
| 7     | D   | 20261132 |      |              |      |       |       |
| 8     | B   | 20261133 |      |              |      |       |       |
| 9     | N   | 20261134 |      |              |      |       |       |
| 10    | N   | 20261135 |      |              |      |       |       |
| 11    | B   | 20261136 |      |              |      |       |       |
| 12    | A   | 20261137 |      |              |      |       |       |

Spend before block 1: about $121 of $300. Stop at $270 (section 7).
