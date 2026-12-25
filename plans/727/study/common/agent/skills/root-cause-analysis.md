---
name: root-cause-analysis
description: Investigate whether, why, or where a metric changed, or what is driving it. Use whenever an answer compares a metric between two periods, locations, or chargers, including questions such as "why did X drop", "did X change", "what caused this change", or "is this concentrated somewhere". Do not use for looking up a single value.
---

# root-cause-analysis

Work through these steps in order and report what each one found.

## 1. Confirm the change is real

Before explaining a change, check that the comparison is fair:

- **Data completeness:** both periods are complete. Check the data's actual coverage for each period, and look for late-arriving or missing data. If a period is partial, flag it. Data can only be partial before it starts, after it ends, or where a load failed; inside the data's range, a period with no activity is a real zero, not missing data.
- **Calendar:** period length, holidays, and seasonality. Compare per-day rates when periods differ in length.
- **Definitions:** the metric's definition, thresholds, and the population it covers are the same in both periods, as far as you can tell.
- **Network Topology:** which locations, chargers and ports were in commission in each period. Look up `commissioned_ts` and `decommissioned_ts` in `dim_chargers` before hypothesising what happened. A charger counts only between its commissioning and decommissioning, so a charger with no rows outside that window isn't missing data. Understand what equipment was in the field before interpreting signals or missing data.
- **Sample size:** the counts are large enough for the change to mean something. State the counts behind every rate.

If the change does not survive this step, the conclusion is that the data can't show it. Lead with that, then give what is known.

## 2. Split the metric into its parts

Write the metric as the components that combine to produce it, and compute how much each one contributed:

- **Multiplied parts:** use log contributions. `Δln(Y) = Σ Δln(xᵢ)`, and the share of part i is `Δln(xᵢ) / Δln(Y)`.
- **Added parts:** use absolute contributions. The share of part i is `Δxᵢ / ΔY`.

A rate moves only through its numerator and denominator: a lower count alone does not lower a rate.

## 3. Descend into the largest contributor

Split that contributor the same way. Repeat until you reach a part that cannot be split further.

## 4. Segment it

Split that part by the available dimensions, starting with location, then charger, port, and driver group. Report the share of the change in the top segments, and whether it is concentrated or spread out. When a location opens or closes inside the comparison, say so: the periods then cover different sites. For driver counts, follow [Counting drivers](#counting-drivers).

## 5. Separate mix from rate

A segment can move the total by changing its share rather than its rate: new low-performing segments can pull a total down while every existing segment stays flat. Report which one it is.

For a success rate split by driver group (new, returning, anonymous), weight by **visits**, not drivers: expected rate = Σ (current visit share of the group × the group's baseline success rate), with groups recomputed for the baseline's own start. If the expected rate is close to the actual one, the mix explains the change. Report it as an association, with the visit counts behind each group.

## 6. Attribute the failures

When a success rate moved, check success criteria, error codes, stop reasons, authorization statuses, and attempts that never started a transaction to attribute the failures.

When asked whether a metric recovered, check whether the cause of the earlier drop is still present: compare the share of each failure mode with the period before the drop. A rate can rise while the cause continues.

## 7. Check other explanations

Before concluding, check whether another part of the metric caused this movement. Many movements in one part come from a change in another.

## 8. Stay within the evidence

State only what the query results show. Treat a pattern as an association unless the data establishes the mechanism, and label any hypothesis as a hypothesis.

## 9. Report

- the conclusion first
- the path through the breakdown, with the contribution at each level
- the segment where the change concentrates
- the evidence: the queries and their results
- what is still unexplained, and your confidence

## Counting drivers

- **Use the semantic metrics:** `active_identified_drivers`, `approximate_anonymous_active_drivers`, `active_drivers_upper_bound`, `new_drivers`, `returning_drivers`, `visits_per_driver`.
- **New and returning are network-wide.** They can't be split by location in the semantic layer. For one location, query the marts: take the location's visits in the period, join `dim_drivers` on `driver_key`, and count a driver as new when `first_seen_ts` is on or after the period start, returning when it is before. Keep `first_seen_ts` network-wide, so new means new to the network.

    ```sql
    select
        count(distinct case when d.is_known_driver and d.first_seen_ts >= :start then v.driver_key end) as new_drivers,
        count(distinct case when d.is_known_driver and d.first_seen_ts < :start then v.driver_key end) as returning_drivers,
        count(case when not d.is_known_driver then v.visit_id end) as anonymous_drivers
    from analytics.MARTS.fact_visits as v
    join analytics.MARTS.dim_drivers as d on v.driver_key = d.driver_key
    where v.visit_end_ts >= :start and v.visit_end_ts < :end
        and v.location_id = :location_id
    ```

- **Don't add distinct counts across sub-periods or segments.** A driver active in two weeks or at two locations is one driver for the whole. Recompute for the larger scope. Only anonymous counts add up.
- **Anonymous counts are an upper bound.** Each anonymous visit counts as one driver, so one person with several anonymous visits counts several times. A shift from authenticated to anonymous visits raises active drivers and lowers visits per driver with no change in real demand: compare `active_identified_drivers` on its own before reading a change as demand.
- **Truncated history makes old drivers look new.** New means first seen in the available data. Check where the data starts (the earliest `visit_end_ts`) and say so in any new and returning split near it: drivers counted as new in the first weeks may have charged before the data began.
