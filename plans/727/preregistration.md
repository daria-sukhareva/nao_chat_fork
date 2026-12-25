# Preregistration

**Status:** frozen 2026-12-19, at tag `metrics-tree-001-prereg` in the nao fork and in kwwhat.
Decided 2026-11-30; the changes since are logged in section 11, and the freeze record is section 12.
Nothing below may change before the analysis; a deviation is reported as one.

Already decided, and only restated here: the claims, arms and hypotheses (plan, "Claims" and
"Arms"); the minimum meaningful effect of 0.10 on the 0–1 Correctness scale, two-sided; 32 primary
cases (22 root cause, 3 no-change, 3 partial-period, 4 false-premise) and 8 lookups, 3 trials per
arm; the judge (full references, Correctness `fbda3f9f0f46`, Completeness `c493b2deacb0`, one
judgment per answer); the third blind sheet and its bar (plan, Phase 4).

---

## 1. Primary analysis and decision rule

The unit is the case. For each case and arm, average Correctness over its 3 trials; for each case,
take the paired difference B − A. The estimate is the mean of the 32 differences, with a 95%
interval from a case-level bootstrap (10,000 resamples, seed 20261125).

**Rule for C2:**

| Result                                               | Conclusion                    |
| ---------------------------------------------------- | ----------------------------- |
| Interval above 0 and estimate at least +0.10         | Meaningful improvement        |
| Interval above 0 and estimate below +0.10            | Improvement smaller than 0.10 |
| Interval inside −0.10 to +0.10                       | No meaningful effect          |
| Interval below 0                                     | Harm (reported as such)       |
| Any other interval (it includes 0 and crosses ±0.10) | Inconclusive                  |

Why: a bare "interval excludes 0" would call a +0.03 effect a win, and the study set 0.10 as the
smallest effect worth having. The dev pilot's B − A was −0.08, so harm is a live outcome, and the
rule has to name it.

Reported with the primary result: the per-stratum differences (root cause, no-change, partial,
false-premise), as description, not tests; B's tree read rate from `context_read`; the judge's
measured arm bias from the blind sheets.

## 2. C1: the instruments

Tested first, on the same 32 cases and the same rule for intervals.

- **Null control, N − A:** passes if the interval includes 0. A false positive (interval excluding 0) fails C1.
- **Positive control, D − A:** passes if the interval is below 0. On dev, D − A was −0.20 (standard
  error 0.084 over 13 cases), so 32 cases should detect it.

If C1 fails, C2 is reported as exploratory, with the reason (plan, Phase 6).

## 3. Multiplicity

- **The confirmatory tests are ordered:** C1 (N, then D) gates C2. C2 is one test of one endpoint,
  so it runs at 5% with no correction.
- **The guardrails are not claims.** Each is checked on its own, uncorrected, which makes a
  guardrail failure more likely, never less.
- **Everything else is exploratory** and labelled so: H3, per-stratum and per-case results, the
  RAG triad, any comparison not listed here.

## 4. Guardrails

Decided 2026-11-30:

| Guardrail                   | Passes if                                                                                                                                     |
| --------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| Completeness, 32 cases      | Lower bound of the B − A interval above −0.10. Reported with the judge's measured arm bias (+0.03 to +0.07 over both sheets), which favours B |
| Lookup Correctness, 8 cases | Lower bound of the B − A interval above −0.10. With 8 cases the interval is wide, so "not shown" is reported as that, not as harm             |
| Cost per trial              | B's mean is at most 1.5 times A's                                                                                                             |
| Latency per trial           | B's median is at most 1.5 times A's                                                                                                           |
| Error rate                  | At most 10% of trials in any arm, and B's at most 5 points above A's                                                                          |

A margin equal to the minimum meaningful effect keeps the scale consistent: B may lose less on a
guardrail than it must gain on the primary. If Completeness passes only because of the arm bias,
the report says so.

## 5. Run order

12 blocks, each one arm over all 40 cases with 1 trial, case order shuffled per
block. The 12 blocks (4 arms × 3 trials) run in an order drawn with seed 20261125, one block at a
time, on consecutive days with the same build. No result is looked at until all 12 are done.

This changes the earlier plan to run N and D first. Running arms in separate stretches would let
anything that drifts over time (the model endpoint, load, the container) differ between A and B;
interleaving spreads it across arms. C1 is still analyzed first, but only once all blocks exist.

## 6. Exclusions

- **Every trial is kept.** A trial that errors, times out or returns no answer scores 0 on
  Correctness and Completeness in the primary analysis, and counts in the error rate. A
  sensitivity analysis without those trials is reported beside it.
- **Infrastructure failures:** a block that fails before producing answers (container crash, API
  outage) is rerun once, as a logged deviation. A partly completed block is kept as it is and
  completed by rerunning only its missing cases, also logged.
- **Judge failures:** an answer whose judgment fails to parse is rejudged once; if it still fails,
  it is missing, and reported.
- **Cases:** no case is dropped after the freeze, unless an SQL recheck shows its reference is
  wrong. Then it is dropped in every arm, logged, and the analysis is reported with and without it.

## 7. Stopping

- No interim look at B − A, and no early stop for success or futility.
- Each block runs with `--max-cost $12` (40 trials at about $0.21, with margin).
- The study stops if the cost ledger reaches $270 of the $300 budget, keeping $30 for the judge
  work after the run. A stopped study is reported as stopped, with what was completed.

## 8. The q031 skill fix

On dev, the shared skill flags q031's partial week but still calls a recovery (retrospective
2026-11-23, "Still open"). Decided 2026-11-30:

- **Freeze the skill as it is.** The skill is shared by A, B and N, so the q031
  failure affects every arm the same way and doesn't bias B − A. Another round of tuning costs dev
  trials and risks fitting the skill to dev cases. P2, a partial-period recovery case, measures
  the failure in the confirmatory set.
- Not chosen: one more change tying the recovery check to the verdict, tested on q031 with q019,
  q027 and q029 as guards (2 trials each, about $5), kept only if the guards don't move.

## 9. What is frozen and hashed

- **Context:** the tree, the root cause skill, `RULES.md` and arm B's rule, D's degradation, via each arm's
  `arm.json` from `build-arm.sh`, built from a clean commit.
- **Dataset:** `confirmatory/cases.jsonl` (40 cases), copied into each arm as
  `tests/evals/golden_dataset.jsonl`, and its sha256. It replaces the dev dataset in the
  confirmatory arms only (open decision 3); dev arms keep `golden_dataset.jsonl`.
- **Data:** the confirmatory seed (sha256 `60e2d349…`, generated from kwwhat's
  `demo/seeds/seeds_confirmatory/scenario.yml`), built with `START_PROCESSING_DATE=2026-01-01`, and
  the warehouse fingerprint in each case.
- **Judge:** rubric versions, judge model, one judgment per answer, DeepEval version.
- **Builds:** nao and kwwhat commits, the agent model ID, the run settings.

Checked at the freeze, before the tag:

- **Web search is off** in every arm's agent settings (off unless enabled in the project's
  settings). The scenario is in public kwwhat, so an agent with web access could find it. Runs
  don't record the setting, so it is checked in the UI before each block, and after the run no
  trial may contain a `web_search` or `web_fetch` tool call; none of the 164 dev runs did.
- **DuckDB versions are pinned and recorded** for every image that writes or reads the warehouse:
  duckdb-init and dbt (1.5.5), and chat-bi's Python `duckdb` and `@duckdb/node-api`. The case
  fingerprints use `hash()`, which can change between versions.
- **The warehouse opens the way the agent opens it:** every `fact_*` and `dim_*` table can be
  queried from `analytics.duckdb` without `RAW` attached, and nao's sync reports no errors.
- **The seed and the cases match:** the log file matches its `.sha256`, `check_seed.py` passes all
  78 checks, and `generate_cases.py` regenerates `cases.jsonl` byte-identical.

## 10. Already settled elsewhere

- The third blind sheet and its bar: plan, Phase 4.
- What the paper may and may not claim: plan, "Claims" and "Non-claims".

## 11. Changes before the freeze

Made after the decisions of 2026-11-30 and before any confirmatory trial. Retrospective
2026-12-19 gives the reasons.

| Date       | Change                                                                                                                                                                                                                                                                                                                          | Arms affected              |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------- |
| 2026-12-07 | kwwhat #211: `known_drivers_count` renamed `new_drivers_count` (it counted new drivers); `active_identified_drivers`, `approximate_anonymous_active_drivers`, `active_drivers_upper_bound` added                                                                                                                                | all (semantic layer)       |
| 2026-12-19 | kwwhat #216: `new_drivers`, `returning_drivers`, `visits_per_driver` added                                                                                                                                                                                                                                                      | all (semantic layer)       |
| 2026-12-19 | Redesign: the definitions and the reasoning method are shared, and only the tree's links differ. `count-active-drivers` removed from B; its rules for counting drivers added to the shared root cause skill; the tree cut to its links and the definitions of tree-only metrics. C2 now speaks to the links, not the bundle     | A, N, B (D unchanged)      |
| 2026-12-19 | The root cause skill is frozen at its redesigned version. Section 8's decision stands: no further tuning for q031                                                                                                                                                                                                               | A, N, B                    |
| 2026-12-19 | Seed files moved to `demo/seeds/seeds_confirmatory/` and generated from `scenario.yml`; the bytes are unchanged (sha256 `60e2d349…`, reproduced twice)                                                                                                                                                                          | none (same data)           |
| 2026-12-19 | DuckDB pinned to 1.5.5 in the init and dbt images, the version the warehouse and the case fingerprints were built with                                                                                                                                                                                                          | none (same build)          |
| 2026-12-19 | kwwhat #217: open commission spans end at `int_status_changes`' watermark, not the latest raw log. `fact_uptime_daily` can now be queried without the raw catalog, which the agent's SQL couldn't do since #202 (Nov 19, so the dev pilot was affected). Uptime unchanged on both seeds; the 40 cases regenerate byte-identical | all (SQL access to uptime) |

## 12. Freeze record

Frozen 2026-12-19, before any confirmatory trial. The tag `metrics-tree-001-prereg` marks this
commit in the nao fork and kwwhat's `exp/metric_tree` at `1d504eb`.

| Item                                 | Value                                                                              |
| ------------------------------------ | ---------------------------------------------------------------------------------- |
| Experiment                           | `metrics-tree-001`, 12 blocks (4 arms × 3 trials) in the seeded order              |
| Agent and judge model                | `anthropic:claude-sonnet-4-6`; judge at temperature 0, one judgment per answer     |
| DeepEval                             | 4.2.3                                                                              |
| Dataset                              | `confirmatory/cases.jsonl`, sha256 `82c9012a5428…`, 40 cases                       |
| Seed                                 | `demo/seeds/seeds_confirmatory/`, log file sha256 `60e2d349…`, 808,718 rows        |
| Build                                | `START_PROCESSING_DATE=2026-01-01`; 31 models, 370 data tests, 111 unit tests pass |
| DuckDB                               | duckdb-init and dbt 1.5.5; nao Python `duckdb` 1.5.1, `@duckdb/node-api` 1.4.4-r.1 |
| Arms (`build-arm.sh --confirmatory`) | see below                                                                          |

| Arm  | `RULES.md`     | `root-cause-analysis.md` | `metrics_tree.md` | Dataset        |
| ---- | -------------- | ------------------------ | ----------------- | -------------- |
| A, N | `107ee639a937` | `1859c3346cdd`           |                   | `82c9012a5428` |
| B    | `6f6bf2bd068e` | `1859c3346cdd`           | `db896b013cd3`    | `82c9012a5428` |
| D    | `296de2344177` |                          |                   | `82c9012a5428` |

Freeze checks (section 9), on the warehouse built from kwwhat `1d504eb`:

- The log file matches its `.sha256`; `check_seed.py` passes 78 of 78; `generate_cases.py`
  regenerates `cases.jsonl` byte-identical.
- All 14 `fact_*` and `dim_*` tables can be queried without `RAW` attached.
- DuckDB versions as above: pinned in the demo Dockerfiles, locked in nao's `uv.lock` and
  `bun.lock`.
- Web search: checked in the UI before each block, and no `web_search` or `web_fetch` call may
  appear in any trial.
