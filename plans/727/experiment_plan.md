# Eval Experiment Plan

Plan for a public whitepaper on measuring context changes with `nao evals`, for
[getnao/nao#727](https://github.com/getnao/nao/issues/727). Revised 2026-11-24. This is
a map, not a contract: it goes stale when the agent, data, or context changes.

Builds on the [Correctness plan](https://github.com/getnao/nao/blob/4b02276f449ef35256cf9b04b06afcceb67b1d24/plans/727/correctness_plan.md)
and the [RAG triad plan](https://github.com/getnao/nao/blob/4b02276f449ef35256cf9b04b06afcceb67b1d24/plans/727/rag_triad_plan.MD)
from [PR #1092](https://github.com/getnao/nao/pull/1092). The PR has no maintainer reply
to its design questions, so nothing here may imply that nao endorses this work.

Tags: `Confirmed` (read from an artifact), `Assumed` (safe default, override it),
`Needs decision`, `Not yet measurable`.

---

## Settled decisions (2026-11-05)

- **Scope:** the code stays in the fork and is not proposed upstream.
- **System under test:** `kwwhat/demo/chat-bi`, run in Docker on an image built from this branch.
- **Agent model:** `anthropic:claude-sonnet-4-6`, pinned for the whole study.
- **Judge model:** the same model as the agent. Self-preference bias is a stated limitation
  in the whitepaper (see threats).
- **Budget:** $300 for agent and judge calls across the whole study, pilot included (raised from
  $200 on 2026-11-25; the cost ledger showed $108.09 spent by then).
- **Rule text and tree path:** approved as drafted below.
- **Rule compliance is out of scope (2026-11-07).** Whether answers follow `RULES.md`
  (terminology, percentages and pp, the glance table, fully qualified tables) is a different
  construct from diagnostic quality, and needs its own eval. A synthetic check showed that no
  judge metric in this study detects a rule violation: an answer with every "visit" replaced by
  "session" scored the same as the original under both Correctness rubrics and Completeness. The
  whitepaper must say that rule compliance wasn't measured, so it can't claim the tree leaves rule
  following unchanged. Reading the tree is still checked, as a manipulation check, from
  `context_read`.

---

## Claims

The paper makes two claims, in dependency order. The second is uninterpretable without
the first.

- **C1, measurement validity:** these instruments detect a known context degradation
  and stay quiet when nothing changed.
- **C2, effect:** on this project, for an agent that already has the metric definitions (the
  semantic layer) and a root cause skill, adding the metrics tree, which links the metrics, and a
  rule pointing to it changes the quality of root cause answers by a stated amount, with
  uncertainty. Redesigned 2026-12-19 (retrospective 2026-12-19): definitions and the method of
  reasoning are shared by every arm, so only the links differ.

**Construct** `Needs decision`: quality of root cause answers. The issue and PR define
the broader construct as following configured context even when the number is right,
so the paper must say which one each result speaks to.

**Population** `Assumed`: single-turn questions from an EV network operator against the
kwwhat demo project.

### Hypotheses

Every comparison is paired by case. The minimum meaningful effect for C2 is 0.10 on the 0–1
Correctness scale (decided 2026-11-24, open decision 1). The guardrail margins, the false-positive
bound, and the multiplicity rule are set in the preregistration (Phase 5).

| ID  | Hypothesis                                                                                         | Comparison     | Metric                                             | Type                  |
| --- | -------------------------------------------------------------------------------------------------- | -------------- | -------------------------------------------------- | --------------------- |
| C1  | The instruments stay quiet when nothing changed and detect a known degradation                     | N vs A, D vs A | Correctness, Completeness                          | Confirmatory          |
| C2  | Adding the tree bundle changes root cause answer quality by at least the minimum meaningful effect | B vs A         | Correctness, root cause cases                      | Confirmatory, primary |
| H3  | Paired changes in the RAG triad track paired changes in Correctness and Completeness               | B vs A, D vs A | Faithfulness, ContextualRelevancy, AnswerRelevancy | Exploratory           |

C1 is tested first: if it fails, C2 is not reported as a finding (Phase 6). C2 is two-sided,
so a drop would be reported too. C2 also reports its guardrails (Completeness and lookup
Correctness must not regress beyond their margins; cost, latency, and error rate must stay
within limits) and how often B's agent read the tree, from `context_read`.

**H3 is exploratory.** It tests the assumption behind the referenceless plan in PR #1092,
rather than taking it as given. It is analyzed and reported, but not preregistered as a test
and not counted in the multiplicity rule, so a result can suggest a follow-up study but can't
support a claim. Its metrics vary within an answer as much as between answers (retrospective
2026-11-07), so a confirmatory test would need several judge repetitions per answer.

**Non-claims:** other projects, other domains, real operator traffic (the data is
synthetic: the dev seed covers Oct 1 to Nov 19, 2025, the confirmatory seed Jan 5 to Mar 4, 2026), multi-turn use, chart rendering, or any part of the treatment on
its own. Exact numeric correctness stays with `nao test`.

---

## Arms

| Arm | Context                                                                    | Purpose                                  |
| --- | -------------------------------------------------------------------------- | ---------------------------------------- |
| A   | Current context + root cause skill                                         | Baseline                                 |
| B   | Current context + root cause skill + metrics tree + rule                   | Treatment: the tree's links              |
| N   | A, run as a separate block                                                 | Null control: false-positive rate for C1 |
| D   | The demo before the experiment: A without the root cause skill or its rule | Positive control: sensitivity for C1     |

`study/common/agent/skills/root-cause-analysis.md` is shared by all arms and is the only root cause
procedure; it was moved out of the tree with its domain and tree references removed. C2
therefore measures what the tree's domain structure adds beyond a general method. It says nothing about adding the
tree to a project without that skill. The skill is tuned on dev cases only, then frozen.

`Confirmed`: there is no relevance filter. Every skill's name and description, and arm B's
rule, are always in the system prompt. The tree and skill bodies enter only when the agent
chooses to `read` them, and then in full. C2 therefore compares A with B as assigned,
whether or not an answer read the tree, and the read rate is reported as a treatment check.

`Confirmed`: the skill loader only finds `.md` files directly in `agent/skills/`
(`services/skill.ts`). Until 2026-12-19 arm B also carried `agent/skills/count-active-drivers.md`.
The redesign removed it: its counts are semantic metrics now (kwwhat #211, #216), and its rules
for counting drivers moved to the shared root cause skill. The tree keeps only the links and the
definitions of metrics that exist nowhere else.

**Rule text** `Assumed` draft, one line added to `RULES.md`:

> For questions about why a metric changed or what drives it, read `docs/metrics_tree.md`
> and use it as the structure for your analysis.

Each arm's files are in [`study/`](study/README.md), and `study/build-arm.sh` assembles them.
The tree, both skills, the rule text, and the degradations are frozen and hashed before any run.

---

## Metric roles

| Metric                        | Role                                          | Used for                                                                                                                                                       |
| ----------------------------- | --------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Correctness, root cause cases | Primary (same generic rubric as lookup cases) | Decides C2, once its rubric and references pass validation                                                                                                     |
| Completeness                  | Guardrail                                     | B must not lose coverage of what the reference requires; the non-inferiority margin is set in the preregistration. Reported with its measured arm bias (below) |
| Correctness, lookup cases     | Guardrail                                     | The treatment must not break what already works                                                                                                                |
| Faithfulness                  | Troubleshooting; exploratory proxy under H3   | When Correctness is low: did the answer go beyond or against what the agent saw?                                                                               |
| ContextualRelevancy           | Troubleshooting; exploratory proxy under H3   | When Correctness is low: did the agent pull the wrong or unfocused evidence?                                                                                   |
| AnswerRelevancy               | Troubleshooting; exploratory proxy under H3   | When Correctness is low: did the answer address a different question?                                                                                          |
| Cost, latency, error rate     | Guardrails                                    | Limits are set in the preregistration                                                                                                                          |

---

## Threats to validity

| Threat                                                                                                                                                                                                                                       | Status      | Control                                                                                                                                                                                                                                       |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| q015–q017 entered the dataset in the same commit as the tree (`9f0a7fff`), by the tree's author, so the cases may favor the treatment                                                                                                        | `Confirmed` | All 12 current cases become dev only; the confirmatory set is authored independently of the tree                                                                                                                                              |
| q015–q017 compare a ~2.3-day week with a full week; an agent following the root cause skill's step 1 may be penalized for flagging it                                                                                                        | `Confirmed` | Recheck the references; a correct completeness caveat must not lose points                                                                                                                                                                    |
| ContextualRelevancy is coupled to the treatment: when the agent reads the tree, the whole ~20 KB file is scored as context                                                                                                                   | `Assumed`   | Troubleshooting only; never an endpoint                                                                                                                                                                                                       |
| Faithfulness is coupled to the treatment: the tree adds context that can support more claims, and B can also lose support (below)                                                                                                            | `Assumed`   | Troubleshooting only; never an endpoint; report how often the tree was read                                                                                                                                                                   |
| The RAG judge sees every tool result except the tools in `NON_EVIDENCE_TOOLS` (`tool_calls.py`), with SQL results cut to the 40 rows the agent sees and `read_query_result` in full. The system prompt, including `RULES.md`, is not in it   | `Confirmed` | Capture all tool output in the record; state what the judge saw; a claim backed only by the system prompt counts as unsupported                                                                                                               |
| The judge is the same model as the agent, so it may prefer its own answers; `judge.py` also sets no temperature                                                                                                                              | `Confirmed` | Accepted as a limitation and disclosed. Both arms' answers come from the same model, so the bias should mostly cancel in the A–B difference (`Assumed`); checked against human labels on dev; temperature pinned; rejudging variance measured |
| Rubric wording penalizes rule-following answers ("unsupported additions"; audit F2); rule compliance itself is out of scope                                                                                                                  | `Confirmed` | Separate fact and coverage criteria (open decision 4, done); rule compliance is left to its own eval and named as unmeasured in the whitepaper                                                                                                |
| Correctness penalizes omissions by 0.1 to 0.2 although its rubric says not to (measured 2026-11-08), so an arm that writes shorter answers also loses some Correctness                                                                       | `Confirmed` | Disclosed as a limitation with the measured size; Completeness reported alongside Correctness, so a drop in both can be read as coverage                                                                                                      |
| One person wrote the tree, the cases, and the labels, and no second person is available                                                                                                                                                      | `Confirmed` | Rule-generated cases, SQL-computed references, blinded re-rating, published labels, disclosure; reported as a limitation                                                                                                                      |
| References go stale; the seed changed on 2026-11-03                                                                                                                                                                                          | `Confirmed` | Hash the data snapshot in every record; freeze before the baseline                                                                                                                                                                            |
| The warehouse changes with the build date: `int_charger_commissioned_daily.sql` uses the current date, so `fact_uptime_daily` grows daily and open-ended uptime drifts (99.87% to 99.91% for q005's old "full history")                      | `Confirmed` | A fixed `as_of` date in the seed extension; fixed date ranges in every question; fingerprints on every table a reference uses, filtered when the table grows                                                                                  |
| The current seed holds about one phenomenon, so its cases aren't independent                                                                                                                                                                 | `Confirmed` | Extend the seed with independent root cause types before generating the confirmatory set (Phase 3)                                                                                                                                            |
| The root cause skill and the trap rules share an author, so absolute scores can be inflated by teaching to the test                                                                                                                          | `Confirmed` | Report differences between arms, not absolute scores; check headroom on dev; publish the skill                                                                                                                                                |
| The published demo gave the agent no table metadata: its three-part include patterns matched nothing, and with two-part patterns nao's DuckDB sync failed because catalog `analytics` and schema `ANALYTICS` were ambiguous                  | `Confirmed` | Resolved by renaming the dbt schema to `MARTS` (demo profiles, `nao_config.yaml`, `RULES.md`, SQL tests, `active_drivers.sql`), identically in every arm. The paper describes the renamed setup, not the published demo                       |
| Arms can show the agent different table previews: `nao sync` writes `preview.md` with `LIMIT 10` and no `ORDER BY`, and the demo syncs on every container start (found 2026-11-07: 8 previews differed between two runs with identical data) | `Confirmed` | `nao evals compare` tolerates and reports it only when the data checksums match; the whitepaper states it as an uncontrolled difference in example rows                                                                                       |
| Result depends on one synthetic project                                                                                                                                                                                                      | `Confirmed` | State it in the claim; a second project would be a replication, not part of this study                                                                                                                                                        |
| Searching across metrics and subgroups                                                                                                                                                                                                       | `Assumed`   | One preregistered primary endpoint; everything else labeled exploratory; multiplicity rule stated                                                                                                                                             |

---

## Order of work

Each phase consumes the previous phase's artifact. Exit criteria must be met before the
next phase starts.

### Phase 0: Instrumentation (`braintrust-design-eval-instrumentation`), next

Detailed in the [instrumentation plan](instrumentation_plan.md).

`Confirmed`: `retrieval_context` is saved, and `AgentRunResult` already holds every tool
call. Missing, and impossible to add to a finished run:

- arm label, repetition index, and block id;
- hashes of the dataset, `RULES.md`, the tree, the semantic model, and the data snapshot;
- `nao` commit, system prompt hash, and tool manifest;
- all tool calls and untruncated results, separate from what the judge was shown;
- a repeat option on `nao evals`, and rejudging of saved answers without rerunning the agent.

**Exit:** one case (q016) reconstructed from its record alone, on both arms.

### Phase 1: Objective and behavior spec (`braintrust-define-eval-objective`, `braintrust-write-agent-behavior-spec`)

Settle the construct, the primary endpoint, and the expected behavior of a root cause
answer, drawing on `RULES.md` and the root cause skill.

**Exit:** the objective card and a versioned `BEHAVIOR.md`.

### Phase 2: Criteria (`braintrust-elicit-eval-criteria`, `braintrust-map-eval-evidence`)

Write generic score bands with anchored examples, and a guide for authoring case
references, including traps such as a partial-period comparison. Map each construct to
observable signals and gaming paths.

**Exit:** score bands and a reference guide someone other than the author could apply.

### Phase 3: Dataset (`braintrust-build-eval-dataset`, `braintrust-size-eval-dataset`)

- Keep the current 12 cases as the dev set. All 12 were rechecked by SQL against the current
  seed on 2026-11-08 and carry `source`, `label_provenance`, and `data_fingerprint`
  (retrospective 2026-11-08). They were written from questions the agent failed, so they can't
  support a claim.
- **The current seed holds about one phenomenon** (`Confirmed`, 2026-11-08): 139 visits over
  14 days, one location, two chargers. CH-002 fails every visit with ConnectorLockFailure,
  CH-001 succeeds on every visit, and every change in the success rate is a mix shift between
  them. A set generated from it would be one case asked many ways, with an effective sample near
  one. Root cause types, from the data model's own breakdown (visits, attempts, errors; uptime,
  offline, faulted), not from the tree:

    | #   | Root cause type                                   | In the current seed?                   |
    | --- | ------------------------------------------------- | -------------------------------------- |
    | 1   | Persistent port fault plus a mix shift            | Yes, throughout (q015–q018)            |
    | 2   | Offline outage (NoHeartbeat) lowering uptime      | Yes: 1,080 minutes, 4 ports, 3 days    |
    | 3   | Fault onset: a charger's own success rate falls   | No: CH-002 is broken from day one      |
    | 4   | Driver or auth-side failures                      | No: auth is confounded with charger    |
    | 5   | Demand change, reliability unchanged              | No: about 10 visits every day          |
    | 6   | Partial period or incomplete data (trap)          | Yes: the week of Oct 13                |
    | 7   | No real change, noise on small numbers (negative) | Yes: daily rates of 0–40% on 10 visits |
    | 8   | False premise in the question (negative)          | Can be built                           |
    | 9   | Undefined metric, ask or refuse (negative)        | Yes: q002                              |

- **Decided 2026-11-08: extend the seed** with scenarios for types 3–5, generated by rule from
  a source independent of the tree, such as the OCPP 1.6 error and status taxonomy in
  `dim_error_codes`. Real operator traffic is already a non-claim, so synthetic scenarios don't
  weaken the paper. Constraints:
    - Add new locations, chargers, or periods, and leave LOC-001 between Oct 1 and Oct 14, 2025
      untouched, so the dev references stay valid.
    - Replace the current date in `int_charger_commissioned_daily.sql` with a fixed `as_of` date.
      Today `fact_uptime_daily` grows by a row per port per day, so open-ended uptime drifts and the
      run-level data checksum differs between days.
    - Re-verify every dev reference and fingerprint after the extension.
- Generate the confirmatory set by a preregistered rule rather than by choosing cases:
  for example, every metric and adjacent period pair above a stated change size, with
  references computed by SQL. Every question has a fixed date range. Keep the answers unseen
  until the confirmatory run.
- Generate traps by rule too. Coverage is computed per period by SQL; where a period is
  partial, the reference says so and that the raw change can't be read as a trend. Measure
  headroom on dev, because the skill may already pass most traps.
- Pilot on dev only to estimate agent and judge variance, then size the confirmatory
  set and repetitions (at least 3 runs per case per arm).
- **Sized 2026-11-24** from the 13-case dev pilot on A and B (retrospective 2026-11-23, "The
  sizing math"): to detect 0.10 on Correctness, paired B − A, two-sided α = 0.05 at 80% power,
  the confirmatory set needs about **32 cases × 3 trials** per arm. Trial noise is about 80% of
  the per-case difference variance and judge noise about 0.02, so each answer is judged once.
  Every block, A, B, N and D, is 32 × 3, because N and D are compared with A just as B is: 384
  trials, about $81 of the $300 budget. Each block runs with `--max-cost` of about $25. The
  estimate rests on 13 dev cases, so it is rough.

**Exit:** a frozen, hashed confirmatory set, a datasheet, and a sizing rationale with
its assumptions.

### Phase 4: Scorers and human reference (`braintrust-write-eval-scorer`, `braintrust-design-human-eval-review`, `braintrust-validate-eval-scorer`)

- Keep one generic Correctness definition for all cases: `evaluation_steps` plus GEval's
  `rubric` score bands. Include both in `GEvalRubric.version()`. Extra claims that don't
  contradict the reference aren't penalized, because the judge can't see tool output.
- Write each reference as a short natural-language answer, derived from the data and never
  from the tree. The rubric must not encode the tree, or arm B would win by construction.
- **Reference style, decided 2026-11-24, superseded 2026-11-27** (see "Judge for the confirmatory
  run" in Phase 4). References are back to the full verified account: the cause first, the
  misleading reading named, the data limits stated, in the asked period. The short style below
  is kept as a record. It stated
    1. the main claim first;
    2. the one number that supports it;
    3. the case's misleading reading and data limits, as negations the judge can score against
       ("not LOC-001 recovering", "the data doesn't show why").

    Incidental detail (exact times, secondary counts, label names, decompositions) goes in the
    case's `notes`, which the judge doesn't see. Keep a detail when correct answers commonly state
    the same fact another way (daily against period, per charger against network), or the judge
    reads the other form as a contradiction. Rejudging the 104 pilot answers showed the style
    leaves B − A unchanged (−0.08 long, −0.09 short) and keeps the traps; it raises Completeness
    toward its ceiling (35 of 104 trials at 0.9 or above, against 9), which is accepted.

- A wrong diagnosis is caught because it contradicts a required claim, so each reference
  states the facts that rule out the likely wrong diagnoses. In q018, "each charger's own
  success rate stayed the same" contradicts any answer that says CH-002 got worse.
- Run Faithfulness in DeepEval's default mode, which counts only claims the context
  contradicts. Strict mode (`penalize_ambiguous_claims=True`, planned on 2026-11-05) was
  dropped on 2026-11-08, for three reasons (retrospective 2026-11-07, "Rule compliance"):
    - It failed the best q018 answer so far, at 0.57 to 0.70 against a 0.7 threshold, and two
      of its three reasons called the correct conclusion a contradiction.
    - Its one fair catch, generalizing beyond the queried days, is also visible in default
      mode's reasons.
    - Its drop was the same on an unmodified answer as on the rule-breaking fakes it was
      tested with, so it didn't detect what it was tested for.
- The RAG triad (Faithfulness, ContextualRelevancy, AnswerRelevancy) is for troubleshooting:
  it splits a low Correctness score into wrong evidence, an ungrounded answer, or an answer to
  a different question. If all three are fine, good evidence was read wrongly, which only
  Correctness can catch. Its scores are not endpoints and not compared between arms in the
  claim, so they need no human-label validation. When one is used to explain a failure, read
  its per-claim reasons and check them against the context: the Faithfulness judge misread
  dates in long contexts with repeated values (retrospective 2026-11-07).
- Report answers that pass Correctness but fail Faithfulness, since that is where invented
  additions would show up.
- No Quantification scorer (planned 2026-11-05, dropped 2026-11-08). The references' required
  claims carry the values, so a vague or missing value already loses Completeness and a wrong
  one loses Correctness. A separate scorer would measure the same thing a third time, add a
  comparison to the multiplicity rule, reward longer answers, and need its own validation.
- Rule compliance is out of scope (see settled decisions).
- One rater, so report intra-rater reliability and call it that; it is not inter-rater
  agreement. Rate a shuffled sample with arm labels and tool traces removed, then re-rate
  it after a gap of at least two weeks.
- Agreement with an LLM judge is scorer validation, not a second human rater.
- Report scorer agreement with uncertainty, severity confusion, and blind spots.
- Publish answers and labels so that others can re-rate them.
- Separate Correctness from Completeness (open decision 4). Done 2026-11-07 as rubric
  `0015f7a322a7`, and checked on five saved q018 answers. Rechecked 2026-11-08 with rubric
  `fbda3f9f0f46`: omissions still leak into Correctness, and this is left as a known
  limitation (see open decision 4, "Remaining issues").
- Calibrate thresholds here; every current threshold is a placeholder.
- **Correctness checks claims against case facts (2026-11-25).** The first blind rating
  (retrospective 2026-11-24) found the judge couldn't penalise false claims the short reference
  doesn't mention, and the author ruled that such claims cost points. Each case now carries
  `facts`, verified statements the judge gets as DeepEval's `context`: the network topology by
  period, the data range, how anonymous visits are recorded, and the case's full verified account.
  The rubric (`5044f3e626cf`) penalises claims that contradict the reference or the facts, and
  says a fact left out costs nothing. For the confirmatory set, the facts are generated by the same
  rule as the cases. The change is validated on a second blind sheet of answers the author hasn't
  rated. Facts are optional: a case without them is judged against its
  reference alone, and confirmatory mode doesn't require them. Facts name a thing in each form a
  correct answer may use where that makes sense, such as an error code with its `failure_reason`
  label; the rubric is not changed for this. **Withdrawn 2026-11-27:** on the second blind sheet
  this judge did worst of the three (see below). The `facts` field stays in the code but cases
  don't carry it, and the rubric no longer reads it.
- **Completeness keeps its rubric (2026-11-25).** In the first blind rating the judge scored B's
  coverage about 0.2 higher than A's relative to the author, under both reference styles. The
  rubric is not changed; Completeness stays a guardrail and is reported with that bias, so a
  non-inferiority result for B is weaker than it looks.

- **Judge for the confirmatory run (2026-11-27; retrospective 2026-11-27).** Long references with rubric `fbda3f9f0f46`,
  the judge the dev pilot ran with. The author rated two blind sheets of 20 answers; Correctness
  against the author:

    | Judge                      | Same band, sheet 2 | Same band, both | Rank correlation, sheet 2 | Rank correlation, both | Arm bias, both |
    | -------------------------- | ------------------ | --------------- | ------------------------- | ---------------------- | -------------- |
    | Long references            | 7                  | 14 of 40        | 0.70                      | 0.62                   | −0.10          |
    | Short references           | 6                  | 13 of 40        | 0.42                      | 0.41                   | −0.07          |
    | Short references and facts | 4                  | 10 of 40        | 0.57                      | 0.52                   | −0.09          |

    The long-reference judge ranks answers most like the author on both sheets. The facts judge
    never scored 0.9 or above on sheet 2, against the author's 12, and its reasons penalise claims
    the facts don't mention, omissions, and contradictions that aren't there. No judge reaches the
    same-band bar (70%): the author's scores sit at the ends of the scale and the judge's in the
    middle. Arm bias is negative for every judge, so the judge scores B's answers lower than the
    author does relative to A's, which works against the hypothesis.

- **Fit is checked on a third blind sheet (2026-11-27).** Both sheets shaped the choice above,
  so neither can test it. The same-band bar is replaced, because the study compares arms on the
  same cases and needs the judge to order answers as the author does, not to match exact
  scores. Fixed before the sheet is drawn:
    - 30 answers from the confirmatory run's root-cause trials, 15 from A and 15 from B, drawn
      with a fixed seed, with arm labels and tool traces removed, rated on the same scales
      before the judge's scores are opened.
    - Correctness is fit as the primary metric if its rank correlation with the author is at
      least 0.5 and its arm bias (mean error on B answers minus mean error on A answers) is
      within ±0.1. Otherwise C2 is reported as exploratory.
    - Completeness is reported with its measured arm bias, as a guardrail, with no pass bar.

**Exit:** a fitness verdict per scorer. A scorer that fails can only appear as exploratory.

### Phase 5: Preregistration (`braintrust-design-eval-experiment`, `braintrust-define-eval-release-gate`)

Commit and tag before any confirmatory run, ideally with an external timestamp:
hypotheses, primary endpoint, minimum meaningful effect, arms, variables held fixed,
randomized run order, exclusion and stopping rules, the analysis, and the rule for
concluding improvement, no effect, or harm.

Drafted and decided 2026-11-30 in [`preregistration.md`](preregistration.md): the decision rule,
the controls, multiplicity, guardrail limits, run order (12 interleaved blocks in a seeded order,
replacing "N and D first"), exclusions, stopping, the q031 skill frozen as it is, and the freeze
list.

**Exit:** a public tag that predates the first confirmatory result.

### Phase 6: Confirmatory run and analysis (`braintrust-analyze-eval-experiment`)

C1 is checked first using N and D. If the instruments fail C1, C2 is not reported as a
finding. Analysis is paired by case, with uncertainty that respects cases and repeats.
Every run is kept, including errors.

**Exit:** analysis matching the preregistration, with deviations listed.

### Phase 7: Whitepaper (`braintrust-report-eval-results`)

Claims stay within the evidence. Include null or negative results, the search
denominator, the single-author limitation in the title or abstract ("a preregistered
single-author case study"), authorship disclosure, and a package to rerun it: code, data, frozen
context, raw records, and pinned versions.

**Out of scope:**

- Production monitoring, because there is no production traffic.
- Rule compliance, which needs its own eval (see settled decisions).

---

## Open decisions

1. **Primary endpoint:** Correctness on root cause cases. **Minimum meaningful effect: 0.10**
   on the 0–1 scale, two-sided (decided 2026-11-24); the design is 32 cases × 3 trials per arm
   (Phase 3). Guardrail limits decided 2026-11-30 (`preregistration.md`, section 4).
2. **Case generation rule:** which metrics, periods, and minimum change size. Decided: references
   are the full verified account (Phase 4, "Judge for the confirmatory run", 2026-11-27; the short
   style of 2026-11-24 is superseded).
3. **Canonical dataset location and provenance format:** kept in the fork while the study is designed, then copied to the demo; provenance in the JSONL rows or a datasheet. Decided 2026-11-30 for the confirmatory run: `confirmatory/cases.jsonl` replaces the dev dataset in the confirmatory arms only, with provenance in each row (`preregistration.md`, section 9).
4. **Correctness and Completeness overlap (found 2026-11-06).** In the first run with
   repetitions (`evals_results_20261106_222427.json`, q018, arm B), repetition 2 stated
   nothing false but left out CH-001's 100% success rate and the words "mix shift". It scored
   Correctness 0.7 and Completeness 0.9, and the two judge reasons were nearly the same text.
   The judge followed the rubric as written:
    - Correctness step 2, "Verify that every required fact … is present", checks coverage,
      which is Completeness's job.
    - Correctness step 3 asks for "the required naming, terminology, and framing", so an answer
      that describes the mechanism in other words loses points.
    - Correctness step 4 penalizes "unsupported additions", which contradicts Phase 4's rule that
      extra claims that don't contradict the reference aren't penalized.

    Correctness is the primary endpoint, so as written it partly measures coverage and
    wording, and its effect can't be read apart from Completeness. Options:
    - **Separate the constructs (recommended).** Correctness scores only what the answer
      claims: penalize claims that contradict the reference or the data; don't
      penalize omissions or wording. Completeness scores coverage of the
      "Required" list. Report how often the two disagree as a check that they now measure
      different things.
    - **Keep both as they are** and report them as overlapping, with Completeness dropped as a
      separate guardrail.
    - **Merge them** into one reference-based score, and lose the split between wrong and
      missing.

    **Chosen 2026-11-07: separate the constructs.** Implemented as Correctness rubric
    `0015f7a322a7`, with score bands, replacing `c8b36757a66f`: Correctness judges only what the
    answer claims and says outright not to penalize omissions, wording, or claims the reference
    neither supports nor contradicts. The current version is `fbda3f9f0f46`.

    **Checked 2026-11-07 on five saved q018 answers,** three judge repetitions each, in two runs
    (see the
    [2026-11-07 retrospective](retrospective_2026-11-07.md#checking-the-new-rubric-against-the-judge)):

    | Answer                                    | Old rubric | New rubric    |
    | ----------------------------------------- | ---------- | ------------- |
    | Wrong mechanism ("got worse overnight")   | 0.2        | 0.2, 0.2, 0.2 |
    | Right mechanism, "the situation worsened" | 0.6        | 0.8, 0.7, 0.5 |
    | Right, leaves out CH-001's 100%           | 0.7        | 0.8, 0.8, 0.8 |
    | Right, leaves out CH-001 and "mix shift"  | 0.7        | 0.9, 0.9, 0.9 |
    | Right and complete                        | 1.0        | 0.9, 0.9, 0.9 |
    - Run 1 (the two answers from 2026-11-06 22:24): omissions and wording no longer cost a band.
      The incomplete answer rose from 0.7 to 0.9, as predicted, and now differs from the
      complete one only on Completeness.
    - Run 2 (three earlier answers, including a known wrong one): the wrong diagnosis still
      scores 0.2 every time, so the rubric discriminates rather than just being more lenient.

    Remaining issues:
    - **The borderline answer is resolved.** With rubric `fbda3f9f0f46` and the
      natural-language q018 reference (2026-11-08), it scores 0.7 three times out of three, and
      the wrong diagnosis scores 0.3 to 0.4 (`synthetic/rejudge_results_20261108_160620.json`).
    - **Omissions leak into Correctness; left as a known limitation (2026-11-08).** The rubric
      says not to penalize omissions, and the judge says so in its reasons, then deducts
      anyway. Measured by deleting the sentences that carry a required claim from the complete
      answer, adding nothing (`synthetic/q018_prose_reference.json`):

        | Version of the complete answer | Correctness   | Completeness  |
        | ------------------------------ | ------------- | ------------- |
        | Unchanged                      | 1.0, 1.0, 1.0 | 1.0, 1.0, 1.0 |
        | Without CH-001's 100%          | 0.8, 0.7, 0.9 | 0.8, 0.7, 0.7 |
        | Without "not new"              | 0.9, 0.9, 0.9 | 0.8, 0.8, 0.8 |
        | Without both                   | 0.8, 0.8, 0.8 | 0.6, 0.7, 0.7 |

        An omission costs 0.1 to 0.2 of Correctness on top of its Completeness penalty. The
        reference's format isn't the cause: the same test with a "Required:" list gave the same
        leak. The leak is smaller than the gap between right and wrong answers (0.7 or more
        against 0.3 to 0.4), so the ranking holds. Possible fixes, not taken: steps that go only
        through the answer's own claims, or structured yes/no scoring (DeepEval `DAGMetric`).

    - **This is a design check, not validation.** It covers five answers to one case, scored by
      the agent's own model. Agreement with human labels across cases is still Phase 4's job.

    Whichever is chosen changes `rubric_version`, so it must be settled before any run that
    counts. Saved answers can be rescored with `nao evals rejudge --metrics correctness`, so
    no agent calls are needed to compare the old and new rubrics.
