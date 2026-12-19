# metrics tree: successful charging visits

This file describes how the north star metric for an EV charging network decomposes into its drivers. Use it as the structure for root cause analysis.

Metric ids in `backticks` use the semantic layer's metric names where one exists. Ids without a semantic layer metric are logical names. Metrics that exist in the semantic layer are defined there; this file defines only the ones that exist nowhere else. The table at the end shows where each metric is calculated: the semantic model, or TODO if nothing calculates it yet.

---

## 1. the tree

```
total_successful_visits                         [north star, monthly]
= total_visits × success_rate

total_visits                                    [demand vs capacity — comparison, not a product]
├── demand
│   = monthly_active_drivers × visits_per_driver
│   └── monthly_active_drivers = new_drivers + returning_drivers + anonymous_drivers
└── supply: free_port_minutes
    = total_commissioned_minutes × uptime_ratio × availability

success_rate
= first_attempt_success_rate + troubled_success_rate
└── troubled_success_rate = try_again_rate + switch_charger_rate + call_support_rate

failed_rate = 1 − success_rate                  [complement, always report alongside]
```

### edge types

| symbol | meaning        | how to attribute a change                                                                |
| ------ | -------------- | ---------------------------------------------------------------------------------------- |
| `×`    | multiplicative | log contributions: `Δln(Y) = Σ Δln(xᵢ)`; share of child i = `Δln(xᵢ) / Δln(Y)`           |
| `+`    | additive       | absolute contributions: share of child i = `Δxᵢ / ΔY`                                    |
| `vs`   | comparison     | not decomposed arithmetically; read the ratio to find the binding constraint (section 3) |

Contributions under `×` and `+` should sum to the parent's change (within rounding). If they don't, the data has a definition mismatch. Flag it before going further.

---

## 2. definitions of tree-only metrics

These metrics are not in the semantic layer. The others are defined there.

### troubled success interventions

`troubled_success_rate` splits into three interventions. Not computed in the data yet: each troubled visit would be credited to exactly one intervention, the last one before the successful attempt.

| intervention     | signal                                                                                                                                                                                                           |
| ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `try_again`      | successful attempt on the same port as the failed attempt                                                                                                                                                        |
| `switch_charger` | successful attempt on a different charger or port at the same location; only observable in authenticated visits, since an anonymous driver who switches ports starts a new visit                                 |
| `call_support`   | CSMS-initiated action inside the visit window before the success: `RemoteStartTransaction` (1.6) / `RequestStartTransaction` (2.x), `Reset`, `UnlockConnector`, `ChangeAvailability`; or a linked support ticket |

Precedence: if a support action happened between the last failure and the success, credit `call_support`, even if the success came on the same port.

### availability

Minutes not utilized ÷ minutes up. "Utilized" means a transaction is open on the connector, whether energy is flowing or not. A car that has finished charging but is still plugged in counts as utilized.

### free_port_minutes

`total_commissioned_minutes × uptime_ratio × availability`: minutes when a port was up and free for a new driver.

---

## 3. reading demand vs supply

`total_visits` is where demand meets capacity. Compare the two sides to find which constraint is binding at a site. Demand and supply meet at a site: visits at one site aren't evidence of demand at another.

| pattern                               | diagnosis                                                     | where to look                                                                   |
| ------------------------------------- | ------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| low availability, flat or falling MAD | **capacity-constrained**: drivers queue or give up            | availability by hour of week, idle-occupied time, visits_per_driver at the site |
| high availability, growing MAD        | **siting or pricing problem**: ports are where drivers aren't | site-level visits vs nearby demand, price changes                               |
| high availability, falling MAD        | **demand problem**                                            | driver cohorts (new/returning/anonymous), competitor openings, price            |
| low uptime                            | **reliability problem**, which caps supply directly           | faults by charger model/firmware, connectivity                                  |

Monthly availability can hide peak saturation. A site can be 80% available over the month and fully occupied every evening. When availability looks healthy but drivers are leaving, check availability by hour of week.

---

## 4. cross-branch couplings

- **availability → visits_per_driver.** Saturated sites lose visits, often with a lag of one or more months as drivers move to other networks.
- **uptime_ratio ↔ first_attempt_success_rate.** Uptime is status-based. A port that is neither faulted nor offline but fails charge attempts keeps uptime flat while first_attempt_success_rate drops. If first_attempt_success_rate falls with stable uptime, look for per-charger failure concentration.
- **availability → switch_charger_rate.** Switching only works when a co-located port is free. Low availability suppresses this recovery path and turns would-be troubled successes into failures.
- **load management → availability.** Splitting power across ports (`SetChargingProfile`) lengthens charge attempts, so ports stay utilized longer.
- **failed visits → MAD.** Drivers whose visit failed are less likely to come back. A drop in success_rate shows up later as lower returning_drivers.
- **first_attempt vs troubled.** If first_attempt_success_rate falls and troubled_success_rate rises by the same amount, success_rate is flat but friction is rising. Always report both.
- **unobserved demand.** Drivers turned away from a full site produce no OCPP events, so observed demand under-counts true demand exactly when capacity binds.

---

## 5. guardrails

Check these when the north star improves, to make sure it isn't being gamed:

- `energy_per_successful_visit`: attempts just above the 0.1 kWh success threshold can inflate successful visit counts
- `cost_per_support_recovered_visit`: call_support is the most expensive recovery path
- `return_rate_after_failed_visit`: share of drivers with a failed visit who return within 30 days

---

## 6. semantic layer mapping

| logical id                   | source                                                   | notes                                                                                                                                                   |
| ---------------------------- | -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `total_successful_visits`    | semantic model \| `total_successful_visits`              | Equals `first_attempt_success` + `troubled_success`.                                                                                                    |
| `total_visits`               | semantic model \| `total_visits`                         |                                                                                                                                                         |
| `success_rate`               | semantic model \| 1 − `failed_rate`                      | No single metric. Equals `first_attempt_success_rate` + `troubled_success_rate`.                                                                        |
| `first_attempt_success_rate` | semantic model \| `first_attempt_success_rate`           |                                                                                                                                                         |
| `troubled_success_rate`      | semantic model \| `troubled_success_rate`                |                                                                                                                                                         |
| `failed_rate`                | semantic model \| `failed_rate`                          |                                                                                                                                                         |
| `try_again_rate`             | TODO                                                     | Needs first vs. last port of the visit; `fact_visits` has `first_port_id`/`last_port_id`, but only `first_charger_id`/`last_charger_id` are dimensions. |
| `switch_charger_rate`        | TODO                                                     | Partly observable as troubled visits with `first_charger_id` ≠ `last_charger_id`; misses port switches on the same charger.                             |
| `call_support_rate`          | TODO                                                     | No CSMS-initiated commands or support tickets in the semantic layer.                                                                                    |
| `monthly_active_drivers`     | semantic model \| `active_drivers_upper_bound`           | `new_drivers` + `returning_drivers` + `anonymous_drivers`, for any period.                                                                              |
| `new_drivers`                | semantic model \| `new_drivers`                          |                                                                                                                                                         |
| `returning_drivers`          | semantic model \| `returning_drivers`                    |                                                                                                                                                         |
| `anonymous_drivers`          | semantic model \| `approximate_anonymous_active_drivers` |                                                                                                                                                         |
| `visits_per_driver`          | semantic model \| `visits_per_driver`                    | `total_visits` ÷ `active_drivers_upper_bound`.                                                                                                          |
| `total_commissioned_minutes` | semantic model \| `total_commissioned_minutes`           |                                                                                                                                                         |
| `uptime_ratio`               | semantic model \| `uptime_ratio`                         | `total_uptime_minutes` ÷ `total_commissioned_minutes`. Drill down with `total_downtime_minutes` and `total_downtime_minutes_detailed`.                  |
| `availability`               | TODO                                                     | No utilization (open transaction minutes) in the semantic layer.                                                                                        |
| `free_port_minutes`          | TODO                                                     | Depends on `total_commissioned_minutes` and `availability`.                                                                                             |
