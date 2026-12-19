# Retrospective: seed reproduction, seed layout, a DuckDB pin and an arm redesign

**Date:** 2026-12-19
**Scope:** the confirmatory seed's reproducibility, its new home in kwwhat, rebasing the study branch
onto the driver metrics fixes, a DuckDB version break found while rerunning the demo, and a redesign
of the arms so that only the tree's links differ between A and B.
**Status:** kwwhat `exp/metric_tree` rebased onto #211, #216 and #217, with the DuckDB pins. The
redesign is committed in the nao fork and passed a dev check ($6.32). Not yet frozen.

This follows the [2026-11-30 retrospective](retrospective_2026-11-30.md).

---

## What we did

1. **Rebased the study branch.** kwwhat PR #211 (driver metrics: `new_drivers_count`,
   `active_identified_drivers`, `approximate_anonymous_active_drivers`, `active_drivers_upper_bound`)
   merged to `staging` on Dec 7. `exp/metric_tree` was rebased onto it and force-pushed with a lease
   on the old head. Every arm now sees the new metrics.
2. **Tested that the seed reproduces.** The confirmatory log file was regenerated from a clean kwwhat
   checkout at the generator commit `622e28b`. It came out byte-identical (sha256 `60e2d349…`), as did
   the three reference CSVs and all 22 work files (driver pools, auth list, per-charger series). It
   needs Python 3.12, `ocpp==2.1.0`, `websockets==16.0` and port 9000, and takes 3.5 minutes.
3. **Moved the seeds into one layout in kwwhat:**
    - `demo/seeds/seeds_dev/` holds the demo's seed, still the default.
    - `demo/seeds/seeds_confirmatory/` holds `scenario.md` (prose), `scenario.yml` (the same as data),
      the reference CSVs, the log file's `.sha256` and its own `.gitignore`.
    - `demo/seeds/generate_seed.py` is a generic engine that reads a `scenario.yml`.
    - When a seed folder has a `scenario.yml` but no log file, duckdb-init generates it on the first
      start. On every start it checks the file against the `.sha256` and stops on a mismatch.
    - The YAML version reproduces the same bytes, on the host and in Docker.
    - The log file lost `_14d` from its name in both folders. The raw table keeps
      `ocpp_1_6_synthetic_logs_14d`, because `dbt_project.yml` sets it for every target and is one of
      the three kwwhat files the agent sees.
4. **Pinned DuckDB.** Rerunning the demo with `--build` rebuilt the init image with DuckDB 2.0.1,
   because it installed `duckdb` unpinned. The dbt image, three weeks old, has 1.5.5 and couldn't open
   the file ("version number 999"). Both images are now pinned to `duckdb==1.5.5`, with
   `dbt-duckdb==1.11.0`. The dev build passes: 31 models, 370 data tests, 110 unit tests.
5. **Added the rest of the driver split to the semantic layer** (kwwhat #216): `new_drivers`,
   `returning_drivers` (`active_identified_drivers` − `new_drivers`) and `visits_per_driver`. They
   match an independent SQL count on the dev warehouse in every week. New and returning are
   network-wide only; a location split fails in MetricFlow instead of returning a wrong number.
6. **Redesigned the arms.** See below.
7. **Fixed uptime for the agent** (kwwhat #217). Setting up the dev check showed that chat-bi
   couldn't query `fact_uptime_daily`: the view reached the raw source at query time through
   `latest_ocpp_log_ts()`, and chat-bi doesn't attach `RAW`. Eight dev runs of Nov 23 hit the error.
   The author also saw a second fault: ending open commission spans at the newest raw log counts
   unprocessed time as up whenever the pipeline lags. Open spans now end at `int_status_changes`'
   watermark, the one the downtime models share; it advances every run even with no downtime.
   Uptime is unchanged on both seeds, and the 40 confirmatory cases regenerate byte-identical.
8. **Ran a dev check of the redesign** on the dev seed, with #217: q025, q027 and q030, 2 trials each
   on the new A and B, $6.32 (agent $2.12, judge $4.19). See below.

## The dev check

| Case | A, Correctness | B, Correctness | B read the tree | Read the root cause skill |
| ---- | -------------- | -------------- | --------------- | ------------------------- |
| q025 | 0.6, 0.9       | 0.9, 0.7       | 2/2             | A 2/2, B 2/2              |
| q027 | 0.5, 0.1       | 0.8, 0.8       | 2/2             | A 2/2, B 2/2              |
| q030 | 0.5, 0.3       | 0.3, 0.4       | 2/2             | A 0/2, B 2/2              |

- **Mechanics pass:** no errors, no `RAW` failures, each arm served its manifest, B read the tree in
  every trial.
- **Two trials per cell can't compare arms.** q027 leans to B, as in the pilot; q025 is even.
- **q030 fails the same way in both arms.** Every answer said there were no anonymous visits; the
  reference has them rising from 10 to 33, all failed plug-ins. The agents counted drivers over
  successful visits only, where anonymous is 0, and generalized. B also read a "collapse in new
  drivers" (40 to 3) as the cause; that is mostly the dev seed's history starting Oct 1, the
  truncated-history effect the shared skill warns about.
- **A didn't load the root cause skill on q030.** The question ("Did more drivers charge
  successfully…") reads as a lookup, so the shared driver guidance never reached it.
- **Not tuned.** The skill is frozen so it isn't fitted to dev cases (preregistration, section 8).
  The confirmatory driver cases (E07, L7, F4) carry both counts in their references and measure
  this failure there.
- Pilot means on these cases are not comparable: they were judged with earlier references and
  rubrics.

## The redesign

**Why.** The semantic layer now publishes every driver count that arm B's `count-active-drivers`
skill used to compute. Deciding where the skill's remaining content belonged raised the real
question: what is under test? The author's answer: the metrics tree's contribution is the **links**
between metrics. Metric definitions belong to everyone, and so does the method of reasoning about a
change. Before, B differed from A in three things at once (a tree that also held definitions, a
B-only skill with definitions and reasoning rules, and a rule), so a B − A effect couldn't be
attributed to the links.

**Before:**

| Arm | Root cause skill | Metrics tree                               | `count-active-drivers` | Rule to the tree | Role                                        |
| --- | ---------------- | ------------------------------------------ | ---------------------- | ---------------- | ------------------------------------------- |
| D   | no               | no                                         | no                     | no               | Positive control: the demo before the study |
| A   | yes              | no                                         | no                     | no               | Baseline                                    |
| N   | yes              | no                                         | no                     | no               | Null control, a copy of A                   |
| B   | yes              | links, definitions, domain checks, mapping | yes                    | yes              | Treatment: the bundle                       |

**After:**

| Arm | Semantic layer definitions | Root cause skill, with driver counting | Metrics tree: links only | Rule to the tree | Role                                        |
| --- | -------------------------- | -------------------------------------- | ------------------------ | ---------------- | ------------------------------------------- |
| D   | yes                        | no                                     | no                       | no               | Positive control: the demo before the study |
| A   | yes                        | yes                                    | no                       | no               | Baseline                                    |
| N   | yes                        | yes                                    | no                       | no               | Null control, a copy of A                   |
| B   | yes                        | yes                                    | yes                      | yes              | Treatment: the links                        |

Built arms confirm it: A and B differ in exactly two files, `docs/metrics_tree.md` and the rule line
in `RULES.md`.

**What moved:**

- **Out of the tree** (191 to 125 lines): the definitions of charge attempts, visits, successful
  visits, the success rates, active drivers, visits per driver, commissioned minutes and uptime, all
  of which `marts.yml` and the semantic layer already define; and the domain checks, which the root
  cause skill's step 1 covers. Kept: the tree and its edge types, demand against supply, the
  cross-branch couplings, the guardrails, the mapping to semantic metrics, and the definitions of
  the metrics that exist only in the tree (`try_again`, `switch_charger`, `call_support`,
  `availability`, `free_port_minutes`). Dropped with nowhere to go, equally for every arm:
  "`Unavailable` isn't down" and "connector 0 faulted means the whole charger".
- **Into the shared root cause skill** from `count-active-drivers`: use the semantic driver metrics;
  new and returning are network-wide, with a SQL pattern for one location that keeps `first_seen_ts`
  network-wide; don't add distinct counts across sub-periods or segments; anonymous counts are an
  upper bound, so check the mix before reading demand; truncated history makes old drivers look new;
  and, in step 5, the driver-mix check weighted by visits. The location query was run on the dev
  warehouse, and its per-location new drivers sum to 57 against 41 network-wide, which is the
  double-count the skill warns about.
- **Deleted:** `count-active-drivers` and its validation reference. Its period and SLA preamble is
  covered by step 1, and its boundary table by the semantic metrics.

**What it costs.** C2 now asks a narrower question: do the links help when definitions and reasoning
are equal? That is easier to attribute and closer to what the tree claims to add. A, N and B change
from the dev pilot, so the dev results are history, not baselines; they were exploratory anyway. The
root cause skill changes, so it is frozen again at the new version; section 8 of the preregistration
(no further tuning for q031) stands. D is unchanged.

## What we learned

**An unpinned dependency is a study variable.** A one-line Dockerfile edit forced a rebuild, and the
rebuild silently moved DuckDB up a major version. It failed loudly this time. A quieter version
change would be worse: the case fingerprints use DuckDB's `hash()`, which isn't guaranteed to stay
the same across versions, so the same rows could stop matching their cases. Everything that writes or
reads the warehouse has to be pinned before the freeze:

| Image                 | DuckDB                   | Status                          |
| --------------------- | ------------------------ | ------------------------------- |
| duckdb-init           | 1.5.5                    | now pinned                      |
| dbt                   | 1.5.5                    | now pinned                      |
| chat-bi (nao), Python | 1.5.1                    | built image; storage compatible |
| chat-bi (nao), Node   | `@duckdb/node-api` 1.4.4 | `^1.4.4-r.1` in nao's backend   |

**One hash is a record, not a reproduction.** The seed manifest had one sha256 and a generator commit,
and nothing had checked that the two still produce each other. Regenerating took 3.5 minutes and
would have found a problem in time to fix it. It found none, so the whitepaper can say the seed is
reproducible from the generator.

**A safety rule should be checked against the code that enforces it.** The scenario was kept out of
kwwhat because "kwwhat is synced into the agent's context". The code says otherwise:

- nao copies only the files in the repo's `include` list (three files) into the agent's project;
- the agent's file tools are confined to the project folder (`toRealPath`);
- web search and web fetch are off unless a project setting enables them, and no dev trace used them.

So the answer key can sit in kwwhat. The residual risk is the web: kwwhat is public, so an agent
with web access could find `scenario.md`. That makes "web search off" a freeze check.

**Where content lives decides what an arm comparison measures.** The driver skill was B-only because
it began as treatment content. Once its counts became semantic metrics, what remained was
definitions and reasoning, which A needs as much as B. Sorting each piece of context into "links",
"definitions" or "method" before assigning it to arms makes the treatment one thing.

**A check script that attaches what the agent can't hides the agent's failures.** `check_seed.py`
and `generate_cases.py` attach `RAW`, so every uptime number they produced was right, while the
agent couldn't query the table at all. Checks should open the warehouse the way the agent does, or
at least one check should.

**Names drift from content.** "14d" described the dev seed when it had 14 days. It has had about 50
since, and the confirmatory seed has about 60. Renaming the file was free. Renaming the table isn't,
because the name is shared configuration.

## Decisions

1. Rebase onto #211 before the freeze, so all arms see the corrected driver metrics.
2. The confirmatory seed lives in kwwhat as prose, YAML and a generic engine, and is generated when
   missing, with a checksum gate.
3. Keep the table name `ocpp_1_6_synthetic_logs_14d`.
4. Stay on DuckDB 1.5.5 for the study. Moving to 2.0.1 now would mean upgrading chat-bi's
   `@duckdb/node-api` in nao, rebuilding every image and warehouse, and recomputing the case
   fingerprints, all as a change before the freeze.
5. Add `new_drivers`, `returning_drivers` and `visits_per_driver` to the semantic layer (#216).
6. Redesign the arms: definitions and the reasoning method are shared, and B adds only the tree's
   links and its rule. `count-active-drivers` is removed. The changes are logged in the
   preregistration, section 11.

## Still open

- **Reminder: move to DuckDB 2.0.1 after the confirmatory run.** All of these move together:
  duckdb-init, dbt (with a `dbt-duckdb` release that supports 2.x), and nao's `@duckdb/node-api` and
  the chat-bi image's Python `duckdb`. Then rebuild the warehouses and rerun the dbt tests. The study
  fingerprints don't need recomputing if the move waits until after the analysis.
- **Optionally rename the raw table** to drop `_14d`, after the study, together with every target's
  raw table.
- **Done after the dev check:** `confirmatory_scenario.md` updated for the kwwhat layout and the
  reproduction, the old `confirmatory/generate_seed.py` removed, and four freeze checks added to
  the preregistration (section 9): web search off, DuckDB versions pinned, the warehouse opened the
  way the agent opens it, and the seed and cases matching.
- **Then the freeze,** the confirmatory run, the third blind sheet, the first sheet's re-rating (due
  since about Dec 8), and checking whether the dev references cut by start or end time.
