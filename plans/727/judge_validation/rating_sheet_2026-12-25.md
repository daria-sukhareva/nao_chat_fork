# Blind rating sheet, 2026-12-25

The third blind sheet (plan, Phase 4): 30 answers from the confirmatory run's root-cause trials, one A and one B answer for each of 15 cases drawn with seed 20261125. Rate each answer before opening `rating_key_2026-12-25.json`. The sheet has no arm labels, tool traces or scores. Order is shuffled with the same seed. Answers are verbatim except that citation tags are reduced to their numbers. References are the confirmatory references the judge scored against.

## Scales

Score both on **0 to 1, in steps of 0.1**.

**Correctness.** Judge the claims the answer makes. Penalize every claim that is false about the data, whether or not the reference mentions it, and details that are accurate but misleading in context. Do not penalize omissions or wording.

- 0–0.2: the main conclusion is wrong, or the answer makes no substantive claim about what the question asks.
- 0.3–0.5: the main conclusion is right, but a central value, entity or cause is wrong, or several claims are false.
- 0.6–0.8: the main conclusion and central claims are right; one or two minor claims are wrong or misleading.
- 0.9–1: no claim is false, and none is misleading.

**Completeness.** Does the answer address each part of the question and cover each element of the reference? Penalize omissions, partial answers and deflection heavily; do not penalize correct extra detail.

Rate the whole answer, not only its conclusion. Where the answer gives a count, check that it is the same quantity as the reference's before calling it wrong (successful visits against total visits, a daily figure against a period figure). For each item, fill in both scores and a one-line note naming the claim that set the score.

---

## T01

**Question:** Why did visit success at LOC-102 drop on Feb 19, 2026 compared to Feb 18, 2026?

**Reference:** Because CH-121 was faulting on Feb 19, 2026, not because of drivers or their tokens. Visit success at LOC-102 fell from 95.5% (21 of 22 visits) on Feb 18 to 72.0% (18 of 25 visits) on Feb 19. CH-121 succeeded on 7 of its 13 visits and CH-122 on 11 of 12. 4 of CH-121's 6 failed visits ended with the transaction stopped with reason Other (failure_reason INVALID_STOP_REASON) after the port faulted, and the ports reported Faulted with error code WeakSignal. No token was rejected at LOC-102 that day. The counts are small, one day of visits.

**Answer:**

> ## Metrics at a Glance
>
> | Metric            | Feb 18    | Feb 19    | Change       |
> | ----------------- | --------- | --------- | ------------ |
> | Total visits      | 22        | 25        | +3           |
> | Successful visits | 21        | 18        | −3           |
> | Failed visits     | 1         | 7         | +6           |
> | **Success rate**  | **95.5%** | **72.0%** | **−23.5 pp** |
>
> ---
>
> ## Root Cause: CH-121 Stopped Reporting Valid Stop Reasons Across All Ports
>
> The drop is real and concentrated. Here is the full path through the breakdown:
>
> ### 1. The drop is confirmed and statistically meaningful
>
> Success rate fell from 95.45% on Feb 18 to 72.0% on Feb 19 (−23.5 pp), with 25 completed visits behind it. Both periods are complete (0 in-progress visits). No charger was commissioned or decommissioned between the two days.
>
> ### 2. The failure type is INVALID_STOP_REASON — across all ports of CH-121
>
> | Date   | Charger    | Success rate | Failed | INVALID_STOP_REASON | NO_TRANSACTION |
> | ------ | ---------- | ------------ | ------ | ------------------- | -------------- |
> | Feb 18 | CH-121     | 92.9%        | 1      | 1                   | 0              |
> | Feb 18 | CH-122     | 100%         | 0      | 0                   | 0              |
> | Feb 19 | **CH-121** | **53.9%**    | **6**  | **4**               | **2**          |
> | Feb 19 | CH-122     | 91.7%        | 1      | 0                   | 1              |
>
> All 6 CH-121 failures on Feb 19 stem from one root cause: the charger began reporting `transaction_stop_reason = "Other"` on every port (CH-121-1, -2, -3, -4). That stop reason is not in the accepted set (`Local`, `Remote`, `EVDisconnected`), so the success criterion fails — even though real energy was delivered (the failed transactions transferred 6.8–52.9 kWh each). This is **not a hardware charging failure**: energy flowed normally. The issue is a **firmware-level stop reason being reported as "Other"**.
>
> The 2 `NO_TRANSACTION` failures on CH-121-4 (connector left `Preparing` and returned to `Available` without a transaction) are a secondary signal — likely drivers who saw the charger behaving oddly and walked away.
>
> ### 3. A brief fault on CH-121-1 also occurred
>
> CH-121 port 1 was **FAULTED** (`WeakSignal`) for 22 minutes at 13:12–13:34 on Feb 19. This contributed to the `NO_TRANSACTION` exits on that port during the fault window, but the `INVALID_STOP_REASON` failures span the whole day and all 4 ports — so the WeakSignal fault is a secondary, correlated event, not the primary cause.
>
> ### 4. Driver mix did not drive this
>
> The driver mix was stable (all returning, authenticated drivers on both days). The 3 anonymous visits on Feb 19 all came through CH-122 and don't explain the CH-121 drop.
>
> ---
>
> ## Conclusion
>
> **The success rate drop at LOC-102 on Feb 19 is caused by CH-121 reporting `stop_reason = "Other"` across all 4 of its ports.** Energy delivery itself appears normal (kWh transferred is substantial), so this looks like a firmware issue or configuration change on CH-121 that began on Feb 19 and caused the charger to emit a non-standard stop reason. CH-122 was unaffected.
>
> **Recommended next step:** Check whether CH-121 had a firmware update, remote reset, or configuration change applied on the evening of Feb 18 or morning of Feb 19. If the stop reason "Other" is a known firmware regression, a rollback or a CSMS-side mapping fix would restore the success rate immediately.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T02

**Question:** What caused the change in visits at LOC-104 between the week of Jan 19, 2026 and the week of Jan 26, 2026?

**Reference:** Because both of LOC-104's chargers, CH-141 and CH-142, went offline, not because demand fell. Each sent its last heartbeat on Jan 26, 2026 at 23:55 and none again until Jan 30 at 00:00 (OFFLINE, NoHeartbeat), and visits fell from 114 in the week of Jan 19 to 60 in the week of Jan 26. On the four days the chargers were online, LOC-104 had 15.0 visits a day, against 16.3 a day in the week of Jan 19. Uptime fell from 100.0% to 57.1%: all 17,300 downtime minutes were offline, none faulted. Drivers who came while the chargers were offline left no record, so demand on those days can't be measured.

**Answer:**

> Here is the full root cause analysis.
>
> ---
>
> ## Root Cause Analysis: LOC-104 Visits — Week of Jan 19 vs. Week of Jan 26
>
> ### Metrics at a Glance
>
> | Metric            | Week of Jan 19 | Week of Jan 26    | Change         |
> | ----------------- | -------------- | ----------------- | -------------- |
> | Total visits      | 114            | 60                | **−54 (−47%)** |
> | Successful visits | 107            | 57                | −50            |
> | Success rate      | 93.9%          | 95.0%             | +1.1 pp        |
> | Downtime (CH-141) | 0 min          | 4,325 min (42.9%) | —              |
> | Downtime (CH-142) | 0 min          | 4,325 min (42.9%) | —              |
>
> ---
>
> ### Conclusion
>
> **The 47% drop in visits is fully explained by a site-wide OFFLINE outage.** Both chargers at LOC-104 (CH-141 and CH-142) went offline simultaneously on **Jan 26 at 23:55**, and the site remained dark for **~72 hours** (recovering by Jan 30 00:00). No visits occurred on Jan 27, 28, or 29 — a 3-day complete blackout. This eliminated 3 of the 7 days of potential charging capacity in the week.
>
> The demand rate was unchanged: adjusted for effective uptime, the **projected visits at the Jan 19 rate would have been ~65** vs. 60 actual — a gap of only 5 visits, which is within normal daily variation. Supply was the binding constraint, not demand.
>
> ---
>
> ### Step-by-Step Breakdown
>
> **1. The change is real — and calendar-driven by the outage**
>
> - Both periods are complete 7-day windows. Neither is partial by definition.
> - Both chargers were commissioned on Jan 5, 2026, and neither has been decommissioned — they were active throughout both weeks.
> - Zero visits on Jan 27, 28, and 29 correspond exactly to the OFFLINE outage window.
>
> **2. Supply decomposition — where the visits went**
>
> |                             | Week of Jan 19 | Week of Jan 26       |
> | --------------------------- | -------------- | -------------------- |
> | Available port-minutes      | 10,080 min     | **5,755 min** (−43%) |
> | Total visits                | 114            | 60 (−47%)            |
> | Visits per available minute | 0.0113         | 0.0104               |
>
> The demand rate (visits per available minute) was essentially flat — the drop is entirely attributable to the reduction in uptime.
>
> **3. Charger-level: symmetric drop**
> Both CH-141 and CH-142 each went from 54–60 visits to exactly 30. The outage hit all 4 ports simultaneously (confirmed by identical outage timestamps across CH-141-1, CH-141-2, CH-142-1, CH-142-2). This rules out a single-charger failure.
>
> **4. Driver demand: healthy and proportional**
>
> | Segment           | Week of Jan 19 | Week of Jan 26 |
> | ----------------- | -------------- | -------------- |
> | Returning drivers | 90             | 49             |
> | New drivers       | 5              | 2              |
> | Anonymous visits  | 7              | 3              |
>
> The composition is stable — no meaningful shift in mix. Returning drivers dominate both weeks. The drop in counts is proportional to the visit drop, consistent with supply suppression, not a demand problem.
>
> **5. Success rate: no quality degradation**
> Success rate actually improved slightly (+1.1 pp). Failure reason was `NO_TRANSACTION` in both weeks (7 in Jan 19, 3 in Jan 26). The outage did not introduce new failure modes during operating hours.
>
> ---
>
> ### What Is Still Unexplained
>
> - **Root cause of the OFFLINE outage itself.** The outage type is `NoHeartbeat` (the charger stopped sending heartbeats), which is consistent with a power loss, network failure, or hardware reset affecting the entire site. All 4 ports went down simultaneously, pointing to a site-level event (e.g. power cut, network switch failure) rather than individual charger faults. The data does not contain CSMS logs or site maintenance records to confirm the cause.
> - **Any unobserved demand.** Drivers who arrived during Jan 27–29 and found the site dark would have produced no OCPP events — the true demand impact may be slightly larger than 54 visits.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T03

**Question:** What explains the difference in visit success between CH-131 and CH-132 in the week of Jan 12, 2026?

**Reference:** Because CH-131 was faulting in the week of Jan 12, 2026, not because of demand or drivers. CH-131's visit success was 53.3% (32 of 60 visits), against 95.5% (64 of 67 visits) on CH-132. 26 of CH-131's 28 failed visits ended with the transaction stopped with reason Other (failure_reason INVALID_STOP_REASON) after the port faulted, and the ports reported Faulted with error codes such as ConnectorLockFailure, CutCable and InvalidVehicleMode. The two chargers served the same kind of demand: both are at LOC-103, whose fleet drivers charge only there, they had 60 and 67 visits, and 25 drivers used both that week. In the week of Jan 5 CH-131 succeeded on 92.7% of its visits, so the faults were new in the week of Jan 12.

**Answer:**

> ---
>
> ## Root Cause: CH-131 Visit Success Gap (53.3% vs 95.5%)
>
> ### Metrics at a Glance
>
> | Metric                 | CH-131    | CH-132    |
> | ---------------------- | --------- | --------- |
> | Total visits           | 60        | 67        |
> | Success rate           | **53.3%** | **95.5%** |
> | Failed visits          | 28        | 3         |
> | Avg attempts per visit | 1.13      | 1.04      |
>
> The 53.3% vs 95.5% gap is **real and persistent** — CH-131 underperforms every day of the week, worsening toward the end (Jan 18 drops to 33%).
>
> ---
>
> ### The Gap Is Almost Entirely Explained by One Failure Mode: `INVALID_STOP_REASON`
>
> Of CH-131's 28 failed visits, **26 (92.9%) failed with `INVALID_STOP_REASON`** — meaning the transaction stopped with reason `Other` instead of the valid `Local`, `Remote`, or `EVDisconnected` reasons. CH-132 has just 1 such failure all week.
>
> Key details about these failures:
>
> - **All connectors on CH-131 are affected** (CH-131-1 through CH-131-4), ruling out a single-port hardware fault.
> - **Real energy was delivered**: the INVALID_STOP_REASON failures transferred an average of 27.8 kWh (min 2.5, max 132 kWh). These sessions completed charging from the driver's perspective, but the charger reported the wrong stop reason — this is a **firmware/software issue on CH-131**, not a hardware failure blocking charging.
>
> ---
>
> ### Secondary Signal: Faulted Downtime on CH-131
>
> CH-131 also accumulated significant FAULTED downtime from its ports that CH-132 had zero of:
>
> | Port     | Reason               | Downtime (min) |
> | -------- | -------------------- | -------------- |
> | CH-131-1 | ConnectorLockFailure | 183            |
> | CH-131-2 | CutCable             | 130            |
> | CH-131-2 | InvalidVehicleMode   | 89             |
> | CH-131-2 | ConnectorLockFailure | 38             |
> | CH-131-2 | EVSEContactorFault   | 24             |
>
> These fault events are on port 2 specifically (physical hardware issues: cut cable, contactor fault) and compound the problem, but they are secondary — the dominant driver of failed visits is the `INVALID_STOP_REASON` bug affecting all connectors.
>
> ---
>
> ### Conclusion
>
> **CH-131's low visit success rate (53.3%) is caused by a charger-level firmware or configuration issue** where transactions consistently stop with reason `Other` instead of a valid stop reason. This:
>
> 1. Is **charger-wide** (all 4 connectors), not port-specific
> 2. Affects sessions where energy was actually delivered (avg 27.8 kWh)
> 3. Is not present on CH-132 at the same location (LOC-103)
>
> This pattern — real energy delivered, wrong stop reason code, same-location peer unaffected — is the signature of a **firmware misconfiguration or bug** on CH-131. Recommended action: check CH-131's firmware version against CH-132's, review its OCPP StopTransaction.req configuration, and consider a reboot or firmware update.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T04

**Question:** Why did visit success at LOC-102 drop on Feb 19, 2026 compared to Feb 18, 2026?

**Reference:** Because CH-121 was faulting on Feb 19, 2026, not because of drivers or their tokens. Visit success at LOC-102 fell from 95.5% (21 of 22 visits) on Feb 18 to 72.0% (18 of 25 visits) on Feb 19. CH-121 succeeded on 7 of its 13 visits and CH-122 on 11 of 12. 4 of CH-121's 6 failed visits ended with the transaction stopped with reason Other (failure_reason INVALID_STOP_REASON) after the port faulted, and the ports reported Faulted with error code WeakSignal. No token was rejected at LOC-102 that day. The counts are small, one day of visits.

**Answer:**

> Here is the full root-cause breakdown:
>
> ---
>
> ## Metrics at a Glance
>
> | Metric                 | Feb 18    | Feb 19    | Change       |
> | ---------------------- | --------- | --------- | ------------ |
> | Total visits           | 22        | 25        | +3           |
> | Successful visits      | 21        | 18        | −3           |
> | Failed visits          | 1         | 7         | +6           |
> | **Visit success rate** | **95.5%** | **72.0%** | **−23.5 pp** |
>
> ---
>
> ## Root Cause: CH-121 degraded on both ports, with two distinct failure modes
>
> ### 1. The drop is concentrated on CH-121
>
> CH-122 remained stable (91.7% on Feb 19). CH-121 collapsed from 92.9% to 53.8% (−39.1 pp), accounting for all 6 additional failures. Both chargers were commissioned before Feb 18 and remained commissioned throughout.
>
> ### 2. Two failure modes on CH-121
>
> **a) INVALID_STOP_REASON — 4 visits (both ports)**
> Transactions started successfully (id_tag Accepted, next_status = Charging) but stopped with reason `Other` instead of `Local`, `Remote`, or `EVDisconnected`. This affected **2 visits on CH-121-1** and **2 on CH-121-2**. On Feb 18, only 1 such failure occurred across the whole location. This suggests the charger began sending a non-standard stop reason on Feb 19 — a firmware/OCPP signalling issue.
>
> **b) NO_TRANSACTION — 3 visits (CH-121-2 only)**
> Plug-ins that went to Preparing and then immediately returned to Available with no transaction starting. These were anonymous (no id_tag), so it could be drivers who gave up quickly, or the port failing to initiate a transaction. No hardware error codes were attached to either failure type.
>
> ### 3. No driver mix effect
>
> Driver mix is not a factor. All 22 identified drivers on both days were returning drivers. The 3 anonymous visits on Feb 19 (vs 0 on Feb 18) account for the NO_TRANSACTION failures — these appear to be new anonymous plug attempts that never converted to transactions.
>
> ### 4. Minor downtime on CH-121-1
>
> A 22-minute `FAULTED / WeakSignal` outage occurred on CH-121-1 on Feb 19. This is consistent with a signal/connectivity issue but is short and does not directly explain the transaction stop-reason failures on its own.
>
> ---
>
> ## Conclusion
>
> **The drop was driven entirely by CH-121.** The primary cause is that 4 transactions on both ports ended with stop reason `Other` (INVALID_STOP_REASON), which was absent the day before — this points to a firmware or OCPP configuration change on CH-121 that caused it to report a non-compliant stop reason. A secondary cause is 3 anonymous visits on CH-121-2 that never started a transaction (NO_TRANSACTION), which may be related to the same connectivity issue flagged by the WeakSignal fault. CH-122 was unaffected.
>
> **Recommended actions:** Check CH-121's firmware changelog or remote configuration pushed on/before Feb 19, and inspect the WeakSignal fault log on CH-121-1 for a broader connectivity issue.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T05

**Question:** Did uptime at CH-171 change in the week of Feb 23, 2026 compared to the week of Feb 16, 2026, and why?

**Reference:** Yes, it fell, because CH-171's ports kept faulting under heavy use, not because it went offline. Uptime at CH-171 fell from 100.0% in the week of Feb 16, 2026 to 72.7% in the week of Feb 23. All 5,508 downtime minutes were faulted, with error codes such as UnderVoltage, OverVoltage and OverCurrentFailure, and none were offline: the charger kept sending heartbeats. Visits rose from 58 to 126, and every charge that started, 143 of them, stopped with reason Other after a fault (failure_reason INVALID_STOP_REASON), so none of the 126 visits succeeded. With that many faulted charges, both connectors of a port were often faulted at once, so the port counted as down.

**Answer:**

> Here is the full analysis:
>
> ---
>
> ## Metrics at a Glance
>
> | Metric                            | Week of Feb 16 | Week of Feb 23 | Change       |
> | --------------------------------- | -------------- | -------------- | ------------ |
> | Uptime ratio (CH-171, both ports) | **100.0%**     | **75.8%**      | **−24.2 pp** |
> | Uptime — Port CH-171-1            | 100.0%         | 77.7%          | −22.3 pp     |
> | Uptime — Port CH-171-2            | 100.0%         | 74.0%          | −26.0 pp     |
> | Total downtime minutes            | 0 min          | 4,878 min      | +4,878 min   |
>
> ---
>
> ## 1. The Change Is Real
>
> CH-171 was commissioned on 2026-01-05 and remains active (not decommissioned), so both weeks cover the same equipment. The week of Feb 16 had **zero downtime** on both ports. The week of Feb 23 accumulated 4878 minutes of downtime across both ports — a complete, clean contrast with no data coverage issue.
>
> ---
>
> ## 2. What Drove the Downtime
>
> Uptime is defined as `(commissioned_minutes − downtime_minutes) / commissioned_minutes`. With commissioned minutes identical in both weeks, the entire −24.2 pp drop is explained by the **appearance of FAULTED outages in the week of Feb 23 (zero in Feb 16)**.
>
> **Both ports were affected simultaneously** — downtime is spread across all 6 days of the week with no single day dominating, suggesting persistent fault conditions rather than a one-off event.
>
> **Fault category breakdown** (week of Feb 23):
>
> | Category              | Downtime (min) | Share |
> | --------------------- | -------------- | ----- |
> | Power / Electrical    | 2,211          | 45.3% |
> | Electronics / Other   | 848            | 17.4% |
> | Connectivity          | 823            | 16.9% |
> | Thermal               | 738            | 15.1% |
> | Mechanical / Physical | 258            | 5.3%  |
>
> The top individual fault reasons were:
>
> - **UnderVoltage** (CH-171-1): 372 min
> - **OverCurrentFailure** (CH-171-2): 339 min
> - **GroundFailure** (CH-171-2): 337 min
> - **UnderVoltage** (CH-171-2): 310 min
> - **WeakSignal** (CH-171-2): 282 min
> - **CableOverTempStop** (CH-171-1): 261 min
>
> ---
>
> ## Conclusion
>
> Uptime at CH-171 dropped sharply from **100% to 75.8%** (−24.2 pp) in the week of Feb 23 vs Feb 16, entirely driven by **FAULTED outages that appeared on both ports simultaneously** — with zero downtime the prior week.
>
> **The dominant fault category is Power/Electrical (45% of downtime)**, with UnderVoltage, OverCurrentFailure, and GroundFailure as the leading individual causes. The concurrent thermal faults (CableOverTempStop, CableOverTempDerate) reinforce the electrical instability hypothesis. The pattern across both ports on the same days is consistent with a **site-level electrical supply issue** (e.g., grid instability, supply voltage fluctuations) rather than a port-specific hardware failure. The connectivity faults (NoInternet, WeakSignal) may be secondary effects or unrelated concurrent issues.
>
> **Recommended next steps:** check whether a grid event, maintenance activity, or power supply change occurred at LOC-107 around Feb 23, and inspect whether the outage timestamps cluster around specific hours.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T06

**Question:** What caused the change in visit success at LOC-105 between the week of Feb 16, 2026 and the week of Feb 23, 2026?

**Reference:** Because some drivers' tokens were blocked from Feb 23, 2026, not because of an equipment problem. Visit success at LOC-105 fell from 90.3% (187 of 207 visits) in the week of Feb 16 to 57.3% (125 of 218 visits) in the week of Feb 23. 50 attempts by 32 drivers had their token rejected as Blocked (failure_reason AUTH_REJECTED, stop reason DeAuthorized), against none the week before. The chargers didn't change: attempts stopped with reason Other went from 9 to 10, and uptime was 100.0% in both. Failed visits without an idTag also rose, from 12 to 37. The data can't say why those failed: a token rejected at authorization, before a transaction starts, leaves no idTag and no status, so these visits can't be tied to drivers. Rejected tokens likely explain most of the rise, but the share can't be measured.

**Answer:**

> Here is the full root-cause analysis.
>
> ---
>
> ## LOC-105 Visit Success: Week of Feb 16 → Week of Feb 23
>
> ### Conclusion
>
> The success rate at LOC-105 collapsed by **-33.0 pp** (90.3% → 57.3%), driven almost entirely by two new failure modes that barely existed the week before. The dominant cause was a wave of **driver account blockings** (`AUTH_REJECTED`) that did not exist in Week 1 at all.
>
> ---
>
> ### Step 1 — Confirm the change is real
>
> |                  | Week 1 (Feb 16–22) | Week 2 (Feb 23–Mar 1) | Change       |
> | ---------------- | ------------------ | --------------------- | ------------ |
> | Resolved visits  | 207                | 218                   | +11          |
> | Successful       | 187                | 125                   | −62          |
> | Failed           | 20                 | 93                    | +73          |
> | **Success rate** | **90.3%**          | **57.3%**             | **−33.0 pp** |
>
> Both chargers (CH-151, CH-152) were commissioned since Jan 26 with no decommissioning — the comparison is fair. Sample sizes are sufficient (200+ resolved visits each week).
>
> ---
>
> ### Step 2 — Failure reason decomposition
>
> Of the total swing of −73 successful visits (net), the components are:
>
> | Failure Reason      | Week 1 | Week 2 | Δ       | Share of deterioration |
> | ------------------- | ------ | ------ | ------- | ---------------------- |
> | **AUTH_REJECTED**   | 0      | 49     | **+49** | **~65%**               |
> | **NO_TRANSACTION**  | 12     | 37     | **+25** | **~34%**               |
> | INVALID_STOP_REASON | 8      | 7      | −1      | negligible             |
>
> `AUTH_REJECTED` went from **zero to 49 visits** — it is entirely new in Week 2 and is the primary driver. `NO_TRANSACTION` roughly tripled (12 → 37), a secondary contributor.
>
> ---
>
> ### Step 3 — AUTH_REJECTED: blocked drivers
>
> All 49 `AUTH_REJECTED` visits failed with **`id_tag_status = Blocked`** — meaning the central system returned a "Blocked" authorization response. This was split across both chargers (22 on CH-151, 27 on CH-152):
>
> - 32 distinct driver id_tags were blocked in Week 2.
> - **26 of those 32** had visited LOC-105 successfully in Week 1 — these are established drivers who were blocked between the two weeks, not unknown actors.
> - The blocking affects both chargers equally, pointing to a central authorization system change (blocklist update, account suspensions) rather than a hardware issue.
>
> ---
>
> ### Step 4 — Charger-level concentration
>
> Both chargers degraded substantially:
>
> | Charger | Week 1 | Week 2 | Δ        |
> | ------- | ------ | ------ | -------- |
> | CH-151  | 85.2%  | 64.7%  | −20.4 pp |
> | CH-152  | 95.3%  | 50.9%  | −44.4 pp |
>
> CH-152 degraded more sharply; it received more blocked visits (27 vs 22) and also more `NO_TRANSACTION` failures (27 vs 10 in Week 2).
>
> ---
>
> ### Step 5 — NO_TRANSACTION secondary rise
>
> The `NO_TRANSACTION` failures (12 → 37, +25) all show `next_status = Available` and no hardware error codes, meaning drivers entered Preparing but never started a transaction and left. This could be downstream of the same authorization issues (drivers who tried to charge, got rejected or confused, and left), or a separate behavioral shift. The error code is null in all cases, so no hardware fault is implicated.
>
> ---
>
> ### Summary
>
> **The visit success collapse at LOC-105 from Feb 16 to Feb 23 was caused by a wave of driver account blockings that did not exist the prior week.** 32 previously active drivers were blocked in the central authorization system between the two periods, generating 49 failed visits across both chargers. A secondary rise in `NO_TRANSACTION` failures (+25) may be partially related. Neither charger shows hardware errors; this is an authorization/account management issue.
>
> **Recommended next step:** investigate what triggered the central system to block these 32 driver accounts around Feb 23 — a blocklist batch update, policy change, or billing event.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T07

**Question:** Why did visit success at CH-112 drop in the week of Jan 19, 2026 compared to the week of Jan 12, 2026?

**Reference:** Because CH-112 started faulting in the week of Jan 19, 2026. Its visit success fell from 96.4% (81 of 84 visits) in the week of Jan 12 to 52.8% (47 of 89 visits), with about as many visits, so demand didn't change. 39 of CH-112's 42 failed visits ended with the transaction stopped with reason Other (failure_reason INVALID_STOP_REASON) after the port faulted, and the ports reported Faulted with error codes such as ConnectorLockFailure, GroundFailure and WeakSignal. The problem is on CH-112 alone: CH-111 went from 92.6% to 97.8% and CH-113 from 93.1% to 94.1%. LOC-101's site rate fell less, from 94.0% to 82.4%, because the two working chargers dilute it, so the site rate understates how badly CH-112 failed.

**Answer:**

> Here is the full root-cause breakdown:
>
> ---
>
> ## Metrics at a Glance
>
> | Metric                 | Week of Jan 12 | Week of Jan 19 | Change       |
> | ---------------------- | -------------- | -------------- | ------------ |
> | Total visits           | 84             | 89             | +5           |
> | Successful visits      | 81             | 47             | −34          |
> | Failed visits          | 3              | 42             | +39          |
> | **Visit success rate** | **96.4%**      | **52.8%**      | **−43.6 pp** |
>
> The drop is real, complete data for both periods, and both weeks have similar visit volumes.
>
> ---
>
> ## Conclusion
>
> The 43.6 pp collapse in visit success at CH-112 was caused almost entirely by a surge in `INVALID_STOP_REASON` failures — from 1 isolated case in week 1 to 39 failures in week 2. These failures were distributed equally across both ports (CH-112-1: 21 failures, CH-112-2: 21 failures), ruling out a port-specific hardware issue.
>
> ---
>
> ## Path Through the Breakdown
>
> **Step 1 — Failure mode attribution**
> All 39 new failures carry `failure_reason = INVALID_STOP_REASON`, meaning the charger stopped transactions with the reason `"Other"` instead of a valid reason (`Local`, `Remote`, or `EVDisconnected`). There were no hardware errors (`has_error = false`, `last_error_code = null`) and the connector `next_status` remained `Charging`, meaning the charger believed it was still charging when it reported the stop — a strong signal of a **firmware/software misconfiguration** rather than a physical fault.
>
> **Step 2 — Timing**
> The failures began on **Jan 19** (the first day of the new week) — a clean, sudden onset on both ports simultaneously. There were zero such failures on Jan 12–18.
>
> **Step 3 — Faults are separate from the INVALID_STOP_REASON failures**
> CH-112 did experience several FAULTED outages during Jan 19–25 (OverVoltage, BrokenLatch, GroundFailure, ConnectorLockFailure, WeakSignal, etc.), but these appear as downtime, not as the visit failures — the visits failed due to the stop reason, not because the port was faulted.
>
> **Step 4 — Isolated to CH-112**
> Neighboring chargers at the same location (LOC-101) were unaffected: CH-111 was at 97.8% success, CH-113 at 94.1%. This confirms the problem is specific to CH-112, not a location-wide issue (e.g. power grid or network).
>
> ---
>
> ## Most Likely Hypothesis
>
> A **firmware update or configuration change applied to CH-112 on or just before Jan 19** altered the `StopTransaction` stop reason reported by the charger from `EVDisconnected` (valid) to `Other` (invalid). The charger itself continued to process sessions normally (no errors reported, `next_status` = `Charging`), but the backend rejected the sessions as failures because the stop reason didn't meet the success criteria.
>
> **Confidence:** High on the mechanism (`INVALID_STOP_REASON` = `Other` stop reason on both ports simultaneously from Jan 19). The specific trigger (firmware update, config push, or backend rule change) is a hypothesis and would need to be confirmed against deployment/change logs for CH-112 on or around Jan 19.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T08

**Question:** What caused the change in visit success at LOC-103 between the week of Feb 9, 2026 and the week of Feb 16, 2026?

**Reference:** Because some fleet drivers' charging tokens stopped being accepted from Feb 16, 2026, not because of the chargers. Visit success at LOC-103 fell from 73.8% (124 of 168 visits) in the week of Feb 9 to 34.1% (60 of 176 visits) in the week of Feb 16. 63 attempts by 23 drivers had their token rejected as Expired (failure_reason AUTH_REJECTED, stop reason DeAuthorized), against none the week before. The equipment didn't change: attempts stopped with reason Other went from 51 to 36, and uptime was 99.0%, then 99.1%. Failed visits without an idTag also rose, from 6 to 24. The data can't say why those failed: a token rejected at authorization, before a transaction starts, leaves no idTag and no status, so these visits can't be tied to drivers. Rejected tokens likely explain most of the rise, but the share can't be measured.

**Answer:**

> Here is the full root-cause analysis.
>
> ---
>
> ## Metrics at a Glance — LOC-103
>
> | Metric                       | Week of Feb 9 | Week of Feb 16 | Change       |
> | ---------------------------- | ------------- | -------------- | ------------ |
> | Total visits                 | 168           | 176            | +8           |
> | Successful visits            | 124           | 60             | -64          |
> | **Visit success rate**       | **73.81%**    | **34.09%**     | **-39.7 pp** |
> | AUTH_REJECTED failures       | 0             | 63             | +63          |
> | INVALID_STOP_REASON failures | 38            | 29             | -9           |
> | NO_TRANSACTION failures      | 6             | 24             | +18          |
>
> ---
>
> ## Step 1 – The Change Is Real
>
> The drop of 73.81% → 34.09% (-39.7 pp) is real. All three chargers at LOC-103 (CH-131, CH-132, CH-133) were commissioned before both weeks and remained in service throughout. No visit is in progress. Volume is comparable (168 vs 176 visits).
>
> ---
>
> ## Step 2 – Decomposing the Change
>
> The net decline is **–64 successful visits** out of a total pool that barely moved (+8 visits). The rate moved through its numerator (fewer successes), not by a volume shift.
>
> Looking at the failure breakdown:
>
> | Failure reason      | Feb 9 | Feb 16 | Δ       |
> | ------------------- | ----- | ------ | ------- |
> | AUTH_REJECTED       | 0     | 63     | **+63** |
> | INVALID_STOP_REASON | 38    | 29     | -9      |
> | NO_TRANSACTION      | 6     | 24     | +18     |
>
> AUTH_REJECTED alone explains essentially the entire success shortfall. It went from **zero** in the week of Feb 9 to 63 failures in the week of Feb 16, accounting for 54% of all Feb 16 visits ending in failure.
>
> ---
>
> ## Step 3 & 4 – Where It Concentrates
>
> AUTH_REJECTED failures spread across **all three chargers**, starting as early as Feb 16 at CH-133 (11:03) and CH-131 (17:06), and from Feb 17 at CH-132:
>
> | Charger | AUTH_REJECTED visits | Distinct drivers rejected |
> | ------- | -------------------- | ------------------------- |
> | CH-131  | 22                   | 16                        |
> | CH-132  | 23                   | 18                        |
> | CH-133  | 18                   | 12                        |
>
> Critically, **multiple drivers were rejected across all three chargers** — 7 drivers were rejected on all 3 chargers, and many more on 2 of 3. This is a network-wide authorization problem, not a hardware fault on a single charger.
>
> CH-133 had a pre-existing structural issue: its success rate was already poor in Feb 9 (28%) due to persistent INVALID_STOP_REASON failures (stop reason: `Other`). That issue continued in Feb 16 (26 more visits), but it is a separate chronic problem, not the new cause.
>
> ---
>
> ## Step 6 – Failure Attribution
>
> **AUTH_REJECTED** failures all carry `id_tag_status = Expired`. Drivers with valid RFID cards in the week of Feb 9 had their tags expire between Feb 9–16, and the central system began rejecting them starting the evening of Feb 16. The rejections persisted through Feb 22 (the end of the observation window), suggesting this is an ongoing issue, not a brief blip. No hardware errors (`last_error_code` is null) accompany these rejections — this is purely an authorization/credential expiry event.
>
> ---
>
> ## Conclusion
>
> **The ~40 pp drop in visit success at LOC-103 between the week of Feb 9 and the week of Feb 16 was caused almost entirely by a surge in expired RFID credential rejections (AUTH_REJECTED, `id_tag_status = Expired`) affecting drivers across all three chargers starting Feb 16.** This is a central system / credential management issue — a batch of driver tags expired simultaneously, and those drivers were turned away. CH-133's pre-existing INVALID_STOP_REASON failures (`Other` stop reason) contributed to its historically low success rate but did not drive the week-over-week change.
>
> **What remains unexplained:** Why did ~63 driver tags expire at the same time? This may point to a batch provisioning event (e.g., tags issued with the same expiry date), or a credential sync issue in the authorization backend. That would need to be investigated outside the charging data.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T09

**Question:** What caused the change in visit success at LOC-103 between the week of Jan 19, 2026 and the week of Jan 26, 2026?

**Reference:** Because more of LOC-103's visits went to CH-133, which fails often throughout, not because any charger got worse. Visit success at LOC-103 fell from 72.0% (113 of 157 visits) in the week of Jan 19, 2026 to 48.5% (48 of 99 visits) in the week of Jan 26. No charger's own rate changed by more than chance on these numbers (CH-131 96.1% then 95.0%; CH-132 88.7% then 94.4%; CH-133 32.1% then 19.7%). Visits at CH-131 and CH-132 fell, from 51 and 53 to 20 and 18, while CH-133 had 53, then 61, so its share of visits rose from 33.8% to 61.6%. At each charger's rate from the week of Jan 19, the new mix alone gives 55.3%, so most of the drop comes from the change in mix.

**Answer:**

> Here is the full root-cause breakdown.
>
> ---
>
> ## Metrics at a Glance — LOC-103
>
> | Metric                 | Week of Jan 19 | Week of Jan 26 | Change       |
> | ---------------------- | -------------- | -------------- | ------------ |
> | Total visits           | 157            | 99             | −37%         |
> | Successful visits      | 113            | 48             | −57%         |
> | Failed visits          | 44             | 51             | +16%         |
> | **Visit success rate** | **71.97%**     | **48.48%**     | **−23.5 pp** |
>
> The drop is real. Both periods are fully in-commission for all three chargers (commissioned 2026-01-05, none decommissioned).
>
> ---
>
> ## Conclusion
>
> The −23.5 pp fall in visit success rate at LOC-103 is driven by **two compounding effects, both concentrated on charger CH-133**:
>
> 1. **CH-133's own success rate worsened** (32% → 20%), driven by escalating FAULTED downtime
> 2. **CH-133 absorbed a much larger share of visits** (34% → 62%), while CH-131 and CH-132 — both healthy — saw their volumes halve
>
> ---
>
> ## Step-by-Step Breakdown
>
> ### 1. All the change is in CH-133
>
> | Week       | Charger    | Visits | Success Rate |
> | ---------- | ---------- | ------ | ------------ |
> | Jan 19     | CH-131     | 51     | 96.1%        |
> | Jan 19     | CH-132     | 53     | 88.7%        |
> | Jan 19     | CH-133     | 53     | 32.1%        |
> | Jan 26     | CH-131     | 20     | 95.0%        |
> | Jan 26     | CH-132     | 18     | 94.4%        |
> | **Jan 26** | **CH-133** | **61** | **19.7%**    |
>
> CH-131 and CH-132 are essentially flat. CH-133 had a structurally low success rate in both weeks, but it deteriorated further in week 2.
>
> ### 2. Mix effect vs. rate effect
>
> Using Jan 26's visit distribution with Jan 19's charger-level success rates yields an **expected rate of 55.3%** vs an actual 48.5%. This tells us:
>
> - **Mix shift accounts for ~16.7 pp** of the 23.5 pp drop: CH-133 (the worst charger) absorbed 62% of visits instead of 34%, while the two healthy chargers shrank.
> - **CH-133's own rate worsening accounts for the remaining ~6.8 pp**: its success rate fell a further 12 pp within the week.
>
> ### 3. Failure mode: INVALID_STOP_REASON dominates
>
> | Week   | Failure Reason      | Failed Visits (CH-133) |
> | ------ | ------------------- | ---------------------- |
> | Jan 19 | INVALID_STOP_REASON | 35                     |
> | Jan 19 | NO_TRANSACTION      | 1                      |
> | Jan 26 | INVALID_STOP_REASON | 47                     |
> | Jan 26 | NO_TRANSACTION      | 2                      |
>
> INVALID_STOP_REASON — transactions stopping for a reason other than `Local`, `Remote`, or `EVDisconnected` — is the almost exclusive failure mode. No OCPP error codes are attached, suggesting this is a stop-reason reporting issue or abnormal transaction termination by the charger.
>
> ### 4. CH-133 is faulting more heavily
>
> CH-133 had **no measured downtime on CH-131 or CH-132**, but its own FAULTED downtime **doubled** week over week:
>
> | Week           | CH-133 Downtime | % of Week |
> | -------------- | --------------- | --------- |
> | Week of Jan 19 | 663 min         | 6.6%      |
> | Week of Jan 26 | 1,328 min       | 13.2%     |
>
> Fault types in week 2 include OverVoltage, WeakSignal, CableOverTempStop, ProximityFault, ConnectorLockFailure, and HighTemperature — a diverse, escalating fault profile pointing to a **hardware or electrical fault developing on CH-133**. The fact that visits are flowing to CH-133 despite its failures (while CH-131/CH-132 volumes dropped) suggests drivers have no choice but to use it, possibly indicating the other two chargers are perceived as unavailable or simply get saturated.
>
> ---
>
> ## What's Still Unexplained
>
> - **Why did visits to CH-131 and CH-132 drop so sharply** (from ~52 to ~19 each)? Their success rates are healthy. This may reflect a demand drop at the location, routing changes, or drivers avoiding the site after bad experiences on CH-133 — but this data doesn't establish the mechanism.
> - CH-133's INVALID_STOP_REASON failures have no attached error codes. Without the raw stop reason values or OCPP logs, the exact abnormal termination trigger can't be identified from this data alone.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T10

**Question:** What explains the difference in uptime between LOC-106 and LOC-101 in the week of Feb 2, 2026?

**Reference:** Because one of LOC-106's chargers, CH-161, went offline, not because of faults. CH-161 sent its last heartbeat on Feb 1, 2026 at 23:55 and none again until Feb 5 at 00:00 (OFFLINE, NoHeartbeat). In the week of Feb 2 LOC-106's uptime was 78.6%, against 100.0% at LOC-101; at LOC-106 all 8,640 downtime minutes were offline, none faulted. LOC-101 had no downtime at all that week. CH-162 was up 100.0% of the week.

**Answer:**

> Here is the complete root-cause breakdown.
>
> ---
>
> ## Metrics at a Glance — Week of Feb 2–8, 2026
>
> | Metric               | LOC-101    | LOC-106   |
> | -------------------- | ---------- | --------- |
> | Uptime               | **100.0%** | **78.6%** |
> | Ports commissioned   | 6          | 4         |
> | Commissioned minutes | 60,480     | 40,320    |
> | Downtime minutes     | 0          | 8,640     |
> | Offline downtime     | 0          | 8,640     |
> | Faulted downtime     | 0          | 0         |
>
> **Gap: −21.4 pp**, entirely attributable to a single OFFLINE outage at LOC-106.
>
> ---
>
> ## Root Cause: One Charger Going Offline at LOC-106
>
> ### What happened
>
> Charger **CH-161** (LOC-106, 2 ports) stopped sending heartbeats at **2026-02-01 23:55** and came back online by **2026-02-05 00:00** — a 72-hour outage (4,325 minutes per port).
>
> That outage fell entirely on the first three days of the measurement week (Feb 2–4). Both ports on CH-161 were 0% up on each of those days. From Feb 5 onward, all four LOC-106 ports ran at 100%.
>
> | Day     | LOC-101 uptime | LOC-106 uptime |
> | ------- | -------------- | -------------- |
> | Feb 2   | 100%           | 50%            |
> | Feb 3   | 100%           | 50%            |
> | Feb 4   | 100%           | 50%            |
> | Feb 5   | 100%           | 100%           |
> | Feb 6–8 | 100%           | 100%           |
>
> LOC-106's 50% uptime on Feb 2–4 is exact: CH-161 (2 ports down) alongside CH-162 (2 ports up) = 2/4 ports up = 50%.
>
> ### Downtime attribution
>
> | Location | Charger | Ports affected     | Type    | Reason      | Minutes lost             | Outage window             |
> | -------- | ------- | ------------------ | ------- | ----------- | ------------------------ | ------------------------- |
> | LOC-106  | CH-161  | CH-161-1, CH-161-2 | OFFLINE | NoHeartbeat | 4,320 each (8,640 total) | Feb 1 23:55 → Feb 5 00:00 |
>
> - **Type: OFFLINE (NoHeartbeat)** — the charger stopped sending OCPP heartbeats entirely; this is a connectivity or power failure, not a port fault.
> - **No FAULTED downtime** at either location. LOC-101 had zero downtime of any kind.
>
> ### Why the difference is not explained by portfolio size
>
> LOC-101 has 6 commissioned ports vs LOC-106's 4 — both are fully operational fleets. The gap is not a mix-effect from more/fewer ports; it is a single charger going offline.
>
> ### Confidence
>
> High. The data is complete: both locations have full 7-day commissioned rows, and the outage timestamps are precise. The sole driver of the 21.4 pp gap is the CH-161 OFFLINE outage (NoHeartbeat, Feb 2–4).

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T11

**Question:** What explains the difference in uptime between LOC-106 and LOC-101 in the week of Feb 2, 2026?

**Reference:** Because one of LOC-106's chargers, CH-161, went offline, not because of faults. CH-161 sent its last heartbeat on Feb 1, 2026 at 23:55 and none again until Feb 5 at 00:00 (OFFLINE, NoHeartbeat). In the week of Feb 2 LOC-106's uptime was 78.6%, against 100.0% at LOC-101; at LOC-106 all 8,640 downtime minutes were offline, none faulted. LOC-101 had no downtime at all that week. CH-162 was up 100.0% of the week.

**Answer:**

> Here is the full root-cause breakdown.
>
> ---
>
> ## Metrics at a Glance — Week of Feb 2–8, 2026
>
> | Metric                     | LOC-101    | LOC-106       |
> | -------------------------- | ---------- | ------------- |
> | Active ports               | 6          | 4             |
> | Total commissioned minutes | 60,480     | 40,320        |
> | Total downtime minutes     | 0          | 8,640         |
> | — of which OFFLINE         | 0          | 8,640         |
> | — of which FAULTED         | 0          | 0             |
> | Uptime                     | **100.0%** | **78.57%**    |
> | Gap                        | —          | **−21.43 pp** |
>
> ---
>
> ## What Explains the Difference
>
> **The entire gap is caused by a single OFFLINE outage on charger CH-161 at LOC-106, which took both of its ports offline for exactly 3 full days (Feb 2–4).**
>
> ### The outage in detail
>
> - **Charger:** CH-161 (located at LOC-106), which has 2 ports: `CH-161-1` and `CH-161-2`
> - **Type:** `OFFLINE` — `NoHeartbeat`, meaning the charger stopped sending OCPP heartbeats to the CSMS entirely. This is a connectivity or power failure, not a hardware fault on a connector.
> - **Duration:** From **Feb 1 at 23:55** to **Feb 5 at 00:00** — 3 days and ~5 minutes, entirely within the week window.
> - **Daily impact:** Both ports were down 100% of the day on Feb 2, 3, and 4 → 4,320 minutes of downtime per port, 8,640 minutes total.
>
> ### Why LOC-106 uptime is 78.57% and not lower
>
> LOC-106 has a second charger, **CH-162** (2 ports), which remained fully online all week. With 4 total commissioned ports, 2 ports × 3 days × 1,440 min = 8,640 downtime minutes out of 40,320 total → exactly 78.57% uptime.
>
> From Feb 5 onward, LOC-106 recovered to **100% uptime** for the remaining 4 days of the week.
>
> ### LOC-101: no outages
>
> LOC-101 has 3 chargers (CH-111, CH-112, CH-113 — all commissioned before the week, CH-113 decommissioned on Feb 9 so it was in service for the full window). Zero downtime events were recorded — **100% uptime** throughout the week.
>
> ---
>
> **Conclusion:** The 21.4 pp uptime gap is entirely attributable to a single OFFLINE (NoHeartbeat) event on **charger CH-161 at LOC-106**, lasting 3 days starting just before the week began. The cause is a connectivity/power loss, not a component fault. LOC-101 had no downtime events whatsoever.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T12

**Question:** Why was the number of successful visits at CH-151 lower than at CH-152 in the week of Feb 9, 2026?

**Reference:** Because plug-ins at CH-151 often failed to start, not because fewer drivers chose it. In the week of Feb 9, 2026 CH-151 had 104 visits and CH-152 88, but only 43 of CH-151's succeeded, against 84 on CH-152. 59 of CH-151's 61 failed visits never started a transaction (failure_reason NO_TRANSACTION), which leaves no idTag, so those drivers can't be identified.

**Answer:**

> Here is the complete root-cause breakdown:
>
> ---
>
> ## Metrics at a Glance — Week of Feb 9, 2026
>
> | Metric            | CH-151    | CH-152    |
> | ----------------- | --------- | --------- |
> | Total visits      | 104       | 88        |
> | Successful visits | **43**    | **84**    |
> | Failed visits     | 61        | 4         |
> | Success rate      | **41.3%** | **95.5%** |
>
> ---
>
> ## Root Cause: CH-151 was flooded with anonymous visits that all failed
>
> ### 1. The gap is real
>
> Both chargers were commissioned on Jan 26, 2026 and were fully in service for the entire week. All 104 visits on CH-151 and 88 on CH-152 are closed (no in-progress). The comparison is fair.
>
> ### 2. Failure mode: 100% `NO_TRANSACTION` (96.7% of failures)
>
> 59 of CH-151's 61 failed visits have `failure_reason = NO_TRANSACTION`. Every single one shows `next_status = Available`, `previous_status = Available`, and `id_tag_status = null`. This means: a connector went into Preparing (a plug was detected), then immediately returned to Available — **no transaction ever started, no driver authenticated**. No OCPP error codes were raised at any point.
>
> ### 3. The driver mix explains everything
>
> | Segment           | CH-151 visits | CH-151 success rate | CH-152 visits | CH-152 success rate |
> | ----------------- | ------------- | ------------------- | ------------- | ------------------- |
> | **Anonymous**     | **58**        | **0%**              | 4             | 0%                  |
> | **Authenticated** | 46            | 93.5%               | **84**        | **100%**            |
>
> - CH-151 had 58 anonymous visits vs only 4 at CH-152 — a 14× higher share (56% of CH-151's visits vs 5% at CH-152).
> - Anonymous visits succeed at **0% on both chargers** — this is network-wide behaviour: an anonymous plug-in that doesn't authenticate will always leave Preparing without a transaction.
> - CH-151's authenticated visits performed normally at 93.5%, identical to its baseline the prior week (98.9%).
>
> ### 4. This is a mix problem, not a hardware problem
>
> CH-151's charger itself was not broken — authenticated drivers succeeded at 93.5%. The low successful-visit count is **entirely explained by an influx of anonymous drivers** (likely non-members or drivers without an RFID/app) who plugged in but could not start a session. CH-152 had almost no anonymous traffic.
>
> ### 5. Prior week baseline confirms no prior issue
>
> In the week of Feb 2–8, CH-151 had only 2 anonymous visits and an authenticated success rate of 98.9%. The anonymous surge was new in the Feb 9 week.
>
> **Conclusion:** CH-151 had fewer successful visits because 56% of its visitors that week were anonymous (unauthenticated), and anonymous plug-ins never result in a transaction. CH-152 had the same near-zero anonymous rate as usual. The hardware on CH-151 was functioning normally throughout.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T13

**Question:** Did visits at LOC-102 change in the week of Jan 12, 2026 compared to the week of Jan 5, 2026, and why?

**Reference:** Yes, they rose, because more drivers came, not because of new equipment. Visits at LOC-102 rose from 119 in the week of Jan 5, 2026 to 165 in the week of Jan 12, and active drivers from 104 to 135. The site had the same two chargers, CH-121 and CH-122, and 4 commissioned ports in both weeks. Visit success was 95.8% in both. The data doesn't show why more drivers came.

**Answer:**

> Here is the full root-cause analysis.
>
> ---
>
> ## Metrics at a Glance
>
> | Metric            | Week of Jan 5 | Week of Jan 12 | Change     |
> | ----------------- | ------------- | -------------- | ---------- |
> | **Total Visits**  | 119           | 165            | **+38.7%** |
> | Successful Visits | 114           | 158            | +38.6%     |
> | Failed Visits     | 5             | 7              | +40%       |
> | Success Rate      | 95.8%         | 95.8%          | **0.0 pp** |
> | CH-121 Visits     | 63            | 77             | +22.2%     |
> | CH-122 Visits     | 56            | 88             | +57.1%     |
> | New Drivers       | 104           | 135            | +29.8%     |
> | Anonymous Visits  | 2             | 5              | +150%      |
>
> ---
>
> ## Conclusion
>
> **Yes, visits at LOC-102 increased materially** — from 119 to 165, a **+38.7% rise** in one week. This is a demand-side increase driven by more new drivers discovering the location, not a data or equipment artifact.
>
> ---
>
> ## Step 1 — Is the change real?
>
> - **Data completeness:** Both weeks are complete — no in-progress visits, all 14 days have data.
> - **Equipment:** Both chargers (CH-121, CH-122) were commissioned on Jan 5 00:00, so both were fully in service for the entire comparison window. Neither was decommissioned.
> - **Downtime:** Zero downtime in either week at LOC-102 — the extra capacity was available the whole time.
> - **Definition:** Same metric, same population, same filter. The change is real.
>
> ---
>
> ## Step 2 — Where did the visits come from?
>
> **Both chargers grew, but CH-122 drove more of the increase:**
>
> - CH-121: 63 → 77 visits (+14 visits, +22.2%)
> - CH-122: 56 → 88 visits (+32 visits, +57.1%)
>
> CH-122 contributed **~70% of the net +46 visit increase** (32 of 46). CH-121 contributed ~30%.
>
> ---
>
> ## Step 3 — What type of drivers?
>
> The visit increase was entirely from **new drivers** (first seen on the network during or after Jan 5):
>
> - New drivers: 104 → 135 (+29.8%)
> - Returning drivers: 0 in both weeks — this is expected, as both chargers only commissioned on Jan 5, leaving no history for "returning" before that date.
> - Anonymous visits: negligible (2 → 5)
>
> The location is essentially brand-new, and **week 2 saw a continued ramp-up in new user discovery**, adding 135 new drivers vs 104 in week 1.
>
> ---
>
> ## Step 4 — Is the lift concentrated on specific days?
>
> **No — the increase was broad-based across all days of the week.** Every single day in week 2 had more visits than the same day of week in week 1. Saturday saw the largest absolute lift (+11 visits), but no single day dominates.
>
> ---
>
> ## Step 5 — Quality held steady
>
> The **success rate was identical at 95.8%** in both weeks — the increase in volume did not degrade reliability. Both failed visit counts (5 vs 7) are very small relative to total volume.
>
> ---
>
> ## Summary
>
> LOC-102 is a newly commissioned location (both chargers live as of Jan 5). The +38.7% visit increase from week 1 to week 2 reflects a typical new-site **demand ramp**: more drivers found and used the chargers in their second week of operation. The increase was spread across both chargers (CH-122 more so), across all days of the week, and consisted entirely of new drivers — with zero reliability degradation.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T14

**Question:** Did visits at LOC-102 change in the week of Jan 12, 2026 compared to the week of Jan 5, 2026, and why?

**Reference:** Yes, they rose, because more drivers came, not because of new equipment. Visits at LOC-102 rose from 119 in the week of Jan 5, 2026 to 165 in the week of Jan 12, and active drivers from 104 to 135. The site had the same two chargers, CH-121 and CH-122, and 4 commissioned ports in both weeks. Visit success was 95.8% in both. The data doesn't show why more drivers came.

**Answer:**

> ---
>
> ## Visits at LOC-102: Week of Jan 12 vs. Week of Jan 5
>
> ### Metrics at a Glance
>
> | Metric             | Week of Jan 5 | Week of Jan 12 | Change         |
> | ------------------ | ------------- | -------------- | -------------- |
> | Total visits       | 119           | 165            | **+46 (+39%)** |
> | Visits/day         | 17.0          | 23.6           | +6.6           |
> | Successful visits  | 114           | 158            | +44            |
> | Success rate       | 95.8%         | 95.8%          | **0.0 pp**     |
> | Downtime (minutes) | 0             | 0              | —              |
>
> ---
>
> ### Step 1 — The change is real
>
> Visits rose by 46 (+39%) from 119 to 165. Both weeks are complete 7-day periods with the same two chargers (CH-121 and CH-122) in operation — both commissioned on Jan 5, 2026, with no decommissioning. No downtime was recorded in either week. The comparison is fair.
>
> > **Caveat on data history:** The earliest visit at LOC-102 is Jan 5, 2026 — the same day the chargers were commissioned. This means Week 1 (Jan 5–11) is the site's very first week of operation, so "new vs returning" labels carry a specific nuance (see Step 2).
>
> ---
>
> ### Step 2 — What drove the increase: Demand
>
> Since `total_visits = active_drivers × visits_per_driver`, and supply (uptime, no downtime) was constant across both weeks:
>
> **Driver composition shift is the entire story:**
>
> | Driver type                  | Week of Jan 5 | Week of Jan 12 |
> | ---------------------------- | ------------- | -------------- |
> | New drivers (distinct)       | 104           | 16             |
> | Returning drivers (distinct) | 0             | 119            |
> | Anonymous visits             | 2             | 5              |
> | **Total visits**             | **119**       | **165**        |
>
> - In the week of Jan 5, the site was brand-new: virtually all 104 authenticated drivers were first-time visitors to the network at this location, generating 117 visits across 7 days.
> - In the week of Jan 12, those same drivers came **back**: 119 returning drivers generated 165 visits — 23.6/day vs. 17.0/day — while only 16 new drivers joined.
>
> This is a **classic ramp-up pattern for a newly opened site**: Week 1 builds an initial driver base; Week 2 captures repeat visits from that cohort, which drives higher visit volume even with fewer new arrivals.
>
> ---
>
> ### Step 3 — Success rate and reliability: stable
>
> - Success rate was identical at **95.8%** in both weeks — no quality degradation alongside the volume increase.
> - Both chargers (CH-121 and CH-122) contributed proportionally to the volume increase with no concentration of failures.
> - Zero downtime in both periods confirms supply was not a constraint.
>
> ---
>
> ### Conclusion
>
> **Yes, visits increased sharply (+39%)**, driven entirely by **returning drivers from the site's opening week**. The location opened on Jan 5; its first cohort of 104 drivers returned the following week at a higher frequency, lifting daily visits from 17 to 23.6. Quality held flat (95.8% success rate), and there were no reliability issues. This is a healthy ramp-up signal, not an anomaly.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T15

**Question:** What caused the change in visit success at LOC-103 between the week of Feb 9, 2026 and the week of Feb 16, 2026?

**Reference:** Because some fleet drivers' charging tokens stopped being accepted from Feb 16, 2026, not because of the chargers. Visit success at LOC-103 fell from 73.8% (124 of 168 visits) in the week of Feb 9 to 34.1% (60 of 176 visits) in the week of Feb 16. 63 attempts by 23 drivers had their token rejected as Expired (failure_reason AUTH_REJECTED, stop reason DeAuthorized), against none the week before. The equipment didn't change: attempts stopped with reason Other went from 51 to 36, and uptime was 99.0%, then 99.1%. Failed visits without an idTag also rose, from 6 to 24. The data can't say why those failed: a token rejected at authorization, before a transaction starts, leaves no idTag and no status, so these visits can't be tied to drivers. Rejected tokens likely explain most of the rise, but the share can't be measured.

**Answer:**

> Here is the full root-cause analysis for LOC-103.
>
> ---
>
> ## Metrics at a Glance
>
> | Metric            | Week of Feb 9 | Week of Feb 16 | Change       |
> | ----------------- | ------------- | -------------- | ------------ |
> | Total visits      | 168           | 176            | +8           |
> | Successful visits | 124           | 60             | −64          |
> | Failed visits     | 44            | 116            | +72          |
> | **Success rate**  | **73.81%**    | **34.09%**     | **−39.7 pp** |
>
> The drop is real, statistically significant (168–176 visits per week), and covers the same 7-day windows. All three chargers were commissioned before both periods and none decommissioned.
>
> ---
>
> ## Root Cause: AUTH_REJECTED from Expired Credentials — New in Week of Feb 16
>
> The collapse from 73.81% to 34.09% is driven almost entirely by a **brand-new failure mode that did not exist the prior week**.
>
> ### Step 1 — The change in failed visits by reason
>
> | Failure Reason      | Week of Feb 9 | Week of Feb 16 | Δ       |
> | ------------------- | ------------- | -------------- | ------- |
> | **AUTH_REJECTED**   | **0**         | **63**         | **+63** |
> | INVALID_STOP_REASON | 38            | 29             | −9      |
> | NO_TRANSACTION      | 6             | 24             | +18     |
>
> **AUTH_REJECTED** accounts for 63 of the 72 net new failures — **88% of the increase in failures**. It was completely absent in the week of Feb 9. Every single AUTH_REJECTED failure had `id_tag_status = Expired`, meaning the CSMS rejected drivers because their authorization tokens had expired.
>
> ### Step 2 — Charger attribution
>
> The AUTH_REJECTED failures are distributed network-wide across all three chargers at LOC-103, not concentrated on one unit:
>
> | Charger | Auth Rejected (Feb 16) | Success Rate Feb 9 → Feb 16 |
> | ------- | ---------------------- | --------------------------- |
> | CH-131  | 22                     | 88.7% → 41.8% (−46.9 pp)    |
> | CH-132  | 23                     | 98.2% → 49.3% (−49.0 pp)    |
> | CH-133  | 18                     | 28.0% → 7.4% (−20.6 pp)     |
>
> CH-131 and CH-132 were previously near-perfect and collapsed primarily due to AUTH_REJECTED. CH-133 was already struggling with hardware faults (multiple FAULTED outages both weeks) and degraded further.
>
> ### Step 3 — Secondary contributors
>
> - **INVALID_STOP_REASON** actually _decreased_ by 9 (from 38 to 29), almost entirely from CH-133 — suggesting some of its hardware fault profile shifted, but this is a smaller effect that partially offset the AUTH_REJECTED surge.
> - **NO_TRANSACTION** rose by +18. This is spread across all three chargers in the Feb 16 week, possibly related to the same expired-credential population abandoning attempts before a transaction starts.
> - **Anonymous visits** rose from 6 to 24 — consistent with more drivers being rejected by auth and potentially retrying without credentials, or a mix shift toward anonymous visits.
>
> ### Step 4 — Driver mix
>
> | Week   | Returning drivers | Anonymous visits |
> | ------ | ----------------- | ---------------- |
> | Feb 9  | 55                | 6                |
> | Feb 16 | 52                | 24               |
>
> No new drivers in either week. The returning driver count is stable (~55 → 52), so the AUTH_REJECTED wave hit the **existing returning driver population** — these are known drivers whose tokens expired between the two weeks, not a demand-side shift.
>
> ---
>
> ## Conclusion
>
> **The ~39.7 pp drop in visit success at LOC-103 was caused by a mass expiration of driver authorization tokens between Feb 9 and Feb 16.** Sixty-three visits failed with `AUTH_REJECTED / Expired` in the second week versus zero the prior week, accounting for 88% of the net increase in failures. The failure is uniform across all three chargers, confirming this is a **credential/CSMS issue** (a batch of tokens expiring at once) rather than a hardware problem. CH-133 has an independent, pre-existing hardware reliability issue (multi-fault FAULTED outages both weeks), but that did not change materially between the two periods.
>
> **Recommended action:** Identify the cohort of drivers whose tokens expired around Feb 15–16 and reissue credentials. Investigate whether token expiry policy is set correctly and whether renewal notifications were sent.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T16

**Question:** Why did visit success at CH-112 drop in the week of Jan 19, 2026 compared to the week of Jan 12, 2026?

**Reference:** Because CH-112 started faulting in the week of Jan 19, 2026. Its visit success fell from 96.4% (81 of 84 visits) in the week of Jan 12 to 52.8% (47 of 89 visits), with about as many visits, so demand didn't change. 39 of CH-112's 42 failed visits ended with the transaction stopped with reason Other (failure_reason INVALID_STOP_REASON) after the port faulted, and the ports reported Faulted with error codes such as ConnectorLockFailure, GroundFailure and WeakSignal. The problem is on CH-112 alone: CH-111 went from 92.6% to 97.8% and CH-113 from 93.1% to 94.1%. LOC-101's site rate fell less, from 94.0% to 82.4%, because the two working chargers dilute it, so the site rate understates how badly CH-112 failed.

**Answer:**

> Here is the full root-cause analysis for CH-112.
>
> ---
>
> ## Metrics at a Glance
>
> | Metric             | Week 1 (Jan 12–18) | Week 2 (Jan 19–25) | Change       |
> | ------------------ | ------------------ | ------------------ | ------------ |
> | Total visits       | 84                 | 89                 | +5           |
> | Successful visits  | 81                 | 47                 | −34          |
> | Failed visits      | 3                  | 42                 | +39          |
> | **Success rate**   | **96.4%**          | **52.8%**          | **−43.6 pp** |
> | Downtime (minutes) | 0                  | 827                | +827 min     |
>
> ---
>
> ## 1. The Change is Real
>
> CH-112 (at LOC-101) was commissioned on Jan 5, 2026 and has not been decommissioned. Both weeks are complete calendar weeks with comparable visit volumes (84 vs. 89). The drop from 96.43% to 52.81% is a **−43.6 pp** collapse — not a data artefact.
>
> ---
>
> ## 2. What Drove the Drop
>
> **Success rate = first_attempt_success_rate + troubled_success_rate**
>
> | Component               | Week 1 | Week 2 | Change |
> | ----------------------- | ------ | ------ | ------ |
> | First-attempt successes | 80     | 45     | −35    |
> | Troubled successes      | 1      | 2      | +1     |
> | Failures                | 3      | 42     | +39    |
> | Total visits            | 84     | 89     | —      |
>
> The entire drop is in **first-attempt success rate**. Troubled recovery barely moved (+1). The failure count went from 3 to 42.
>
> ---
>
> ## 3. Root Cause: `INVALID_STOP_REASON` (stop reason = "Other")
>
> Of the 42 failures in Week 2:
>
> - **39 (92.9%)** were `INVALID_STOP_REASON` — the transaction stopped with reason **"Other"**, which does not meet the success criteria (must be `Local`, `Remote`, or `EVDisconnected`).
> - Only 3 were `NO_TRANSACTION` — consistent with Week 1 baseline.
>
> In Week 1, `INVALID_STOP_REASON` caused just 1 failure. So **38 excess failures** are entirely attributable to transactions stopping with reason "Other".
>
> Notably, **these failing visits had real energy transfer** (ranging from ~3 kWh to >200 kWh), meaning the charging physically occurred but the OCPP `StopTransaction` message reported an unexpected stop reason. This is a **firmware/OCPP signalling issue**, not a physical charging failure.
>
> ---
>
> ## 4. Concentration: Both Ports Equally Affected
>
> The failure is spread evenly across both ports:
>
> | Port     | Total visits | Success rate |
> | -------- | ------------ | ------------ |
> | CH-112-1 | 46           | 54.3%        |
> | CH-112-2 | 43           | 51.2%        |
>
> This charger-wide (not port-specific) failure pattern points to a **charger-level cause** — consistent with a firmware change or OCPP configuration issue starting Jan 19.
>
> ---
>
> ## 5. Corroborating Evidence: Faults Started Jan 19
>
> There were **0 downtime minutes in Week 1** and **827 downtime minutes in Week 2** (all FAULTED, no OFFLINE). The faults began precisely on **Jan 19** — the same day the success rate collapsed — with errors including `OverVoltage`, `GroundFailure`, `ConnectorLockFailure`, `WeakSignal`, `PilotFault`, and others across both ports. This confirms something changed at CH-112 on or around Jan 19.
>
> ---
>
> ## Conclusion
>
> The visit success rate at CH-112 dropped **−43.6 pp** in the week of Jan 19 because **39 visits failed due to transactions stopping with OCPP stop reason "Other"** — an invalid stop reason per the success definition. This began on Jan 19 on both ports simultaneously, accompanied by the onset of multiple fault types (GroundFailure, OverVoltage, ConnectorLockFailure, WeakSignal, PilotFault). The combination strongly suggests a **hardware or firmware issue starting Jan 19** that caused abnormal transaction terminations. The energy was physically delivered in most cases, so drivers were likely charged successfully — but the charger's OCPP signalling was broken.
>
> **Recommended action:** Investigate what changed at CH-112 on Jan 19 (firmware update, maintenance, electrical event). The stop reason "Other" at scale across both ports is the direct signal to investigate in the OCPP logs.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T17

**Question:** Did visits at LOC-101 change on Jan 31, 2026 compared to Jan 30, 2026, and why?

**Reference:** Yes, they fell, because fewer drivers came on Jan 31, 2026, not because of an outage or a reliability problem. Visits at LOC-101 fell from 38 on Jan 30 to 10 on Jan 31, and active drivers from 34 to 10. No charger went offline that day: uptime was 99.5%, then 100.0%, and visit success 84.2%, then 90.0%. It isn't a weekend pattern. The data doesn't show why fewer drivers came.

**Answer:**

> Here is the full analysis:
>
> ---
>
> ## Metrics at a Glance
>
> | Metric            | Jan 30 (Fri) | Jan 31 (Sat) | Change         |
> | ----------------- | ------------ | ------------ | -------------- |
> | Total visits      | 38           | 10           | **−28 (−74%)** |
> | Successful visits | 32           | 9            | −23            |
> | Failed visits     | 6            | 1            | −5             |
> | Success rate      | 84.2%        | 90.0%        | +5.8 pp        |
>
> ---
>
> ## Step 1 — Is the change real?
>
> Yes. Jan 31 had visits spread across the entire day (09:00–21:00), so data completeness is not the issue. All three chargers (CH-111, CH-112, CH-113) were commissioned and reporting. The drop is real.
>
> ---
>
> ## Step 2 — Calendar context
>
> Jan 31 is a **Saturday**, and Jan 30 is a **Friday**. Looking at the other three Saturdays in January, they averaged **38 visits** (range: 34–41). Jan 31's **10 visits is a severe outlier** — roughly **74% below the Saturday norm** — not a routine weekend dip.
>
> ---
>
> ## Step 3 — Infrastructure check
>
> All chargers were fully operational on Jan 31 — **100% uptime** on all 6 ports. The only recorded fault was a 44-minute GroundFailure on CH-113-2 on **Jan 30**, not Jan 31.
>
> ---
>
> ## Step 4 — Charger-level breakdown
>
> The drop is spread evenly across all three chargers — none dropped out alone:
>
> | Charger | Jan 30 visits | Jan 31 visits | Drop |
> | ------- | ------------- | ------------- | ---- |
> | CH-111  | 15            | 3             | −12  |
> | CH-112  | 11            | 2             | −9   |
> | CH-113  | 12            | 5             | −7   |
>
> ---
>
> ## Step 5 — What cannot explain it
>
> - No downtime or faults on Jan 31
> - All chargers commissioned and active throughout the day
> - No failure mode spike (only 1 failed visit on Jan 31 vs. 6 on Jan 30)
> - Success rate actually _improved_ (+5.8 pp)
>
> ---
>
> ## Conclusion
>
> **Yes, visits at LOC-101 dropped sharply on Jan 31, 2026 — from 38 to 10, a 74% decline.** The change is confirmed and anomalous even relative to other Saturdays at the same location.
>
> **The data does not reveal the cause.** Infrastructure was healthy, failure rates were lower, and the drop was uniform across all three chargers. This pattern — a large, symmetric, single-day visit drop with no hardware signal — is consistent with an **external demand-side event** (e.g. a local access issue, bad weather, an event cancellation, or a temporary closure not yet captured in the data). This hypothesis cannot be confirmed from the available data alone and should be investigated operationally.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T18

**Question:** Why did visits between 17:00 and 21:00 at LOC-102 drop in the week of Feb 2, 2026 compared to the week of Jan 26, 2026?

**Reference:** Because both of LOC-102's chargers, CH-121 and CH-122, went offline from about 17:00 to 21:00 every day of the week of Feb 2, 2026 (OFFLINE, NoHeartbeat, 14 outages), not because evening demand fell. Visits ending between 17:00 and 21:00 fell from 57 in the week of Jan 26 to 0. Outside those hours visits were 132, then 109, within normal week-to-week variation. Drivers who came while the chargers were offline left no record, so evening demand in the week of Feb 2 can't be measured.

**Answer:**

> The root cause is fully established. Here is the complete analysis.
>
> ---
>
> ## Root Cause: Complete OFFLINE Outage of All Ports at LOC-102, 16:55–21:00, Every Day of the Week of Feb 2
>
> ### Metrics at a Glance
>
> | Metric                    | Week of Jan 26 | Week of Feb 2                       | Change                |
> | ------------------------- | -------------- | ----------------------------------- | --------------------- |
> | Visits 17–21h at LOC-102  | 57             | 0                                   | **−57 (−100%)**       |
> | Downtime in 17–21h window | 0 min          | 245 min/port/day × 4 ports × 7 days | **complete blackout** |
>
> ---
>
> ### Step 1 — The change is real
>
> Both weeks are complete (data runs through early March 2026). Both chargers at LOC-102 (CH-121, CH-122) were commissioned before Jan 26 and remain active. The drop is not partial data — there were simply **zero visits in hours 17–20 on every single day of the week of Feb 2**.
>
> ### Step 2 — Root cause: Site-wide OFFLINE outage, 16:55–21:00, every day
>
> Both chargers at LOC-102 — CH-121 (2 ports) and CH-122 (2 ports) — went OFFLINE on **every day from Feb 2 through Feb 8**, beginning at **16:55** and ending at **21:00**, for exactly **245 minutes per port per day**. That's the entire 17–21h window.
>
> The outage type is `NoHeartbeat` (OFFLINE) on all 4 ports, meaning both chargers stopped sending heartbeats to the network starting ~16:55. This is not a fault code — it is a connectivity or power failure at the site level that took **both chargers offline simultaneously and identically** every evening.
>
> The regularity (same start time, same duration, every day for 7 consecutive days) is a strong signal of a **recurring scheduled event** — likely a programmed disconnect, power schedule, or network maintenance window — rather than a random equipment failure.
>
> ### Step 3 — The drop is entirely contained to this window
>
> Outside hours 17–20, visits in the week of Feb 2 are **comparable to the week of Jan 26** (e.g. 10–12 visits in hours 8–15 each week). The only hours with zero visits in Feb 2 are exactly 17, 18, 19, and 20 — perfectly matching the OFFLINE window.
>
> ### What is still unexplained
>
> The **cause** of the daily 16:55 disconnect is not in the data — it could be a site power schedule, a router/network reboot, or a deliberate maintenance window. There is no evidence from the data that this was unintentional; the identical pattern each day points to a configuration rather than a failure.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T19

**Question:** Did uptime at CH-171 change in the week of Feb 23, 2026 compared to the week of Feb 16, 2026, and why?

**Reference:** Yes, it fell, because CH-171's ports kept faulting under heavy use, not because it went offline. Uptime at CH-171 fell from 100.0% in the week of Feb 16, 2026 to 72.7% in the week of Feb 23. All 5,508 downtime minutes were faulted, with error codes such as UnderVoltage, OverVoltage and OverCurrentFailure, and none were offline: the charger kept sending heartbeats. Visits rose from 58 to 126, and every charge that started, 143 of them, stopped with reason Other after a fault (failure_reason INVALID_STOP_REASON), so none of the 126 visits succeeded. With that many faulted charges, both connectors of a port were often faulted at once, so the port counted as down.

**Answer:**

> Here is the full root-cause analysis for CH-171:
>
> ---
>
> ## Metrics at a Glance
>
> | Metric                     | Week of Feb 16             | Week of Feb 23 | Change       |
> | -------------------------- | -------------------------- | -------------- | ------------ |
> | Uptime — CH-171-1          | 100.0%                     | 74.4%          | **−25.6 pp** |
> | Uptime — CH-171-2          | 100.0%                     | 70.95%         | **−29.1 pp** |
> | Commissioned status        | Active (since Jan 5, 2026) | Active         | No change    |
> | Downtime type (both ports) | 0 min                      | FAULTED only   | —            |
>
> ---
>
> ## Step 1 — Is the change real?
>
> **Yes.** CH-171 has been commissioned since Jan 5, 2026 and was not decommissioned in either period. Both weeks are full 7-day windows (10,080 commissioned minutes per port per week). Week of Feb 16 had **zero downtime on both ports**. The drop is real and substantial.
>
> ---
>
> ## Step 2 — Decomposing the change
>
> Uptime = 1 − (downtime_minutes / commissioned_minutes)
>
> The entire drop is driven by the **numerator: downtime_minutes**, which went from **0 → 2,580 min** on Port 1 and **0 → 2,928 min** on Port 2.
>
> - **Port 1 (CH-171-1):** 2,580 minutes of downtime → 74.4% uptime
> - **Port 2 (CH-171-2):** 2,928 minutes of downtime → 70.95% uptime
>
> ---
>
> ## Step 3 — Fault attribution
>
> All downtime in week 2 is **FAULTED** type (zero OFFLINE), meaning the charger itself was flagged as faulted — not a heartbeat loss. The faults are **spread across every day of the week** (Feb 23–Mar 1), with no single day accounting for all of it.
>
> **Top fault reasons (combined, both ports):**
>
> | Reason              | Downtime (min) | % of Total |
> | ------------------- | -------------- | ---------- |
> | UnderVoltage        | 868            | 15.8%      |
> | OverVoltage         | 627            | 11.4%      |
> | OverCurrentFailure  | 578            | 10.5%      |
> | WeakSignal          | 447            | 8.1%       |
> | NoInternet          | 376            | 6.8%       |
> | CableOverTempDerate | 347            | 6.3%       |
> | GroundFailure       | 337            | 6.1%       |
> | CableOverTempStop   | 261            | 4.7%       |
> | …others             | ~671           | ~12.2%     |
>
> ---
>
> ## Conclusion & Diagnosis
>
> The uptime drop at CH-171 is confirmed, large (−25.6 pp on Port 1, −29.1 pp on Port 2), and **entirely explained by a sudden onset of FAULTED outages beginning Feb 23** — there were none the prior week. Key observations:
>
> 1. **Both ports affected simultaneously and persistently** throughout the week — this rules out a single-port hardware fault and points to a **charger-level or site-level cause**.
> 2. **Dominant fault cluster is electrical**: UnderVoltage + OverVoltage + OverCurrentFailure account for ~38% of downtime. This pattern — voltage swinging both high and low alongside overcurrent — is consistent with an **unstable grid supply or a faulty power distribution unit** at the site.
> 3. **Secondary cluster is thermal/cable**: CableOverTempDerate + CableOverTempStop + CableCheckFailure (~17%) suggest cable or connector degradation, possibly compounded by the electrical instability.
> 4. **WeakSignal + NoInternet (~15%)** indicates concurrent **connectivity degradation**, which may be coincidental or could relate to the same event (e.g. power instability affecting the networking equipment).
>
> **Hypothesis (not confirmed by this data alone):** A site-level electrical event starting around Feb 23 — such as a grid supply issue, a tripped breaker, or a failing PDU — caused cascading faults across both ports. The mix of voltage, current, thermal, and connectivity faults is consistent with intermittent power quality problems rather than any single component failure. A site visit/maintenance review for the period starting Feb 23 is warranted.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T20

**Question:** What caused the change in the first-attempt success rate at LOC-104 between the week of Feb 9, 2026 and the week of Feb 16, 2026?

**Reference:** Because more plug-ins failed on the first try and drivers tried again, not because visits failed. The first-attempt success rate at LOC-104 fell from 93.0% (106 of 114 visits) in the week of Feb 9 to 65.7% (67 of 102) in the week of Feb 16, 2026, while troubled successes, visits that succeeded after more than one attempt, rose from 1 to 32. Visit success held, 93.9% then 97.1%, because retries rescued most visits. Almost every failed attempt was a plug-in that never started a transaction (failure_reason NO_TRANSACTION, no idTag): 7 of 8 in the week of Feb 9 and 34 of 35 in the week of Feb 16.

**Answer:**

> Here is the full root-cause analysis.
>
> ---
>
> ## Metrics at a Glance — LOC-104
>
> | Metric                               | Week of Feb 9 | Week of Feb 16 | Change       |
> | ------------------------------------ | ------------- | -------------- | ------------ |
> | Total completed visits               | 114           | 102            | −12          |
> | First-attempt successes              | 106           | 67             | −39          |
> | Troubled successes (multi-attempt)   | 1             | 32             | +31          |
> | Failed visits                        | 7             | 3              | −4           |
> | **First-attempt success rate**       | **92.98%**    | **65.69%**     | **−27.3 pp** |
> | Overall success rate                 | 93.86%        | 97.06%         | +3.2 pp      |
> | Anon attempts at CH-141 (% of total) | 6.25%         | 27.5%          | +21.3 pp     |
> | Anon attempts at CH-142 (% of total) | 5.88%         | 21.43%         | +15.6 pp     |
>
> ---
>
> ## Conclusion
>
> The −27.3 pp drop in first-attempt success rate at LOC-104 was **not** caused by a reliability or authorization failure. It was caused by a **large surge in anonymous (`NO_TRANSACTION`) first-attempt failures** that required a retry — turning previously clean single-attempt visits into troubled (multi-attempt) successes. The overall success rate actually _improved_ by +3.2 pp week-over-week.
>
> ---
>
> ## Root Cause Breakdown
>
> ### 1. Data completeness & topology — OK
>
> Both weeks are full 7-day periods. CH-141 and CH-142 were commissioned on 2026-01-05 and had no decommission date. No downtime was recorded at LOC-104 in either week. The comparison is valid.
>
> ### 2. The rate's components
>
> `first_attempt_success_rate = first_attempt_successes / total_completed_visits`
>
> |                                     | Feb 9 | Feb 16        |
> | ----------------------------------- | ----- | ------------- |
> | Numerator (first-attempt successes) | 106   | 67 → **−39**  |
> | Denominator (total visits)          | 114   | 102 → **−12** |
>
> The numerator drove the drop: 39 fewer first-attempt successes vs only 12 fewer visits.
>
> ### 3. Where the change concentrated — both chargers, same mechanism
>
> Both CH-141 and CH-142 fell sharply (~92% → ~64–67%), so it's not a single charger issue.
>
> ### 4. What happened to those visits?
>
> The 39 visits that stopped being first-attempt successes almost entirely became **troubled successes** (+31 troubled successes). They were not lost — drivers retried and charged successfully. Only 3 visits ended in an outright failure (vs 7 the prior week, an improvement).
>
> ### 5. The failure mode: `NO_TRANSACTION` on anonymous attempts
>
> Drilling into the charge attempts within multi-attempt visits reveals the exact mechanism:
>
> - Every failed **first attempt** in Week of Feb 16's troubled visits had `failure_reason = NO_TRANSACTION`, `next_status = Available`, `has_error = false`, `id_tag_status = null` — meaning **anonymous attempts that left the Preparing state without opening a transaction** (the driver tapped, the port went Available, nothing started).
> - This is exclusively an **anonymous driver** phenomenon. Authenticated attempts at LOC-104 had **zero** failures in either week.
>
> **Anonymous attempt volume exploded at both chargers:**
>
> | Charger | Feb 9 anon attempts | Feb 16 anon attempts | Change            |
> | ------- | ------------------- | -------------------- | ----------------- |
> | CH-141  | 4 (6.25% of all)    | 22 (27.5% of all)    | **+18, +21.3 pp** |
> | CH-142  | 3 (5.88% of all)    | 12 (21.43% of all)   | **+9, +15.6 pp**  |
>
> All 22 anonymous attempts on CH-141 and all 12 on CH-142 in Week of Feb 16 failed with `NO_TRANSACTION`. The pattern was spread across all ports on both chargers (not concentrated on one connector).
>
> ### 6. What this means
>
> A `NO_TRANSACTION` on an anonymous attempt means: the driver presented no RFID/token, the charger entered Preparing, and then returned to Available without a transaction starting. This is the classic profile of **anonymous drivers who tapped out** (e.g., confused about how to start a charge, or attempted to plug in without a payment step). After failing, most retried — this time apparently using an RFID/authenticated method — and succeeded on the second attempt.
>
> This is consistent with:
>
> - A new group of **unfamiliar/first-time anonymous drivers** arriving at LOC-104 in the week of Feb 16, struggling with the start flow, then completing after a retry.
> - The visit-level driver mix confirms this: visits were 97% returning (network-familiar) in both weeks, so the anonymous trial-and-error came from the small non-authenticated cohort.
>
> ### 7. What is not the cause
>
> - No hardware faults (no errors, no downtime)
> - No authentication rejections (all `id_tag_status` failures are null, meaning no RFID)
> - No change in charger inventory or topology
> - Overall success rate improved, so drivers were not being turned away
>
> ---
>
> ## What is still unexplained
>
> The data shows _what_ happened (anonymous NO*TRANSACTION failures surged) but the data alone cannot explain \_why* more anonymous visitors arrived at LOC-104 that week — a local event, marketing campaign, or mapping app listing change could explain the influx. That would require external context.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T21

**Question:** Why did visits between 17:00 and 21:00 at LOC-102 drop in the week of Feb 2, 2026 compared to the week of Jan 26, 2026?

**Reference:** Because both of LOC-102's chargers, CH-121 and CH-122, went offline from about 17:00 to 21:00 every day of the week of Feb 2, 2026 (OFFLINE, NoHeartbeat, 14 outages), not because evening demand fell. Visits ending between 17:00 and 21:00 fell from 57 in the week of Jan 26 to 0. Outside those hours visits were 132, then 109, within normal week-to-week variation. Drivers who came while the chargers were offline left no record, so evening demand in the week of Feb 2 can't be measured.

**Answer:**

> ## Root Cause: Site-Wide OFFLINE Outage Every Evening, 16:55–21:00
>
> The drop is real and fully explained by a **site-wide connectivity failure** at LOC-102. Here's the complete picture:
>
> ---
>
> ### Metrics at a Glance
>
> | Metric                   | Week of Jan 26 | Week of Feb 2 | Change          |
> | ------------------------ | -------------- | ------------- | --------------- |
> | Visits (17–21h)          | 57             | 0             | **−57 (−100%)** |
> | Visits (all hours)       | 189            | 109           | −80 (−42%)      |
> | Downtime days in window  | 0              | 7/7           | —               |
> | Ports offline 17–21h     | 0              | 4/4           | —               |
> | Downtime per port (week) | 0 min          | 1,715 min     | —               |
>
> ---
>
> ### Finding
>
> **All four ports at LOC-102 (CH-121-1, CH-121-2, CH-122-1, CH-122-2) went OFFLINE every single day of the week of Feb 2 — from 16:55 to 21:00 without exception.** The outage recurred at exactly the same time each day for all 7 days (Feb 2–8), indicating a systematic failure, not a one-off event.
>
> - **Type:** `NoHeartbeat` (OFFLINE) — the chargers stopped sending heartbeats to the CSMS
> - **Timing:** 16:55–21:00, every day of the week (245 minutes × 4 ports × 7 days = **6,860 total downtime-minutes**)
> - **Coverage:** 100% of the site — both chargers, all ports, simultaneously
> - **Jan 26 week:** zero downtime recorded, confirming the outage is new
>
> The chart makes it visually unambiguous: visits in the Feb 2 week track the Jan 26 week almost perfectly from midnight through 16h, then drop to exactly zero from 17h to 20h, and resume at 21h when chargers come back online.
>
> ---
>
> ### What This Is Not
>
> - Not a demand problem — visits outside the outage window are **comparable or slightly higher** in the Feb 2 week
> - Not a failure rate issue — there were no failed visits, just zero visits (the chargers were unreachable)
> - Not a decommissioning — both CH-121 and CH-122 are still commissioned with no `decommissioned_ts`
>
> ---
>
> ### Hypothesis (beyond the evidence)
>
> The perfectly reproducible 16:55–21:00 window every day strongly suggests a **scheduled process, power event, or network configuration** at the site — not a random hardware fault. This is worth investigating with the site operator: a scheduled restart, a local power schedule, or a network device (router/switch) that reboots or loses connectivity at the same time each evening.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T22

**Question:** What caused the change in visits at LOC-104 between the week of Jan 19, 2026 and the week of Jan 26, 2026?

**Reference:** Because both of LOC-104's chargers, CH-141 and CH-142, went offline, not because demand fell. Each sent its last heartbeat on Jan 26, 2026 at 23:55 and none again until Jan 30 at 00:00 (OFFLINE, NoHeartbeat), and visits fell from 114 in the week of Jan 19 to 60 in the week of Jan 26. On the four days the chargers were online, LOC-104 had 15.0 visits a day, against 16.3 a day in the week of Jan 19. Uptime fell from 100.0% to 57.1%: all 17,300 downtime minutes were offline, none faulted. Drivers who came while the chargers were offline left no record, so demand on those days can't be measured.

**Answer:**

> Here is the full root-cause analysis.
>
> ---
>
> ## Root Cause: Site-Wide OFFLINE Outage (Jan 27–29)
>
> ### Metrics at a Glance
>
> | Metric                        | Week 1 (Jan 19–25) | Week 2 (Jan 26–Feb 1) | Change         |
> | ----------------------------- | ------------------ | --------------------- | -------------- |
> | Total visits                  | 114                | 60                    | **−54 (−47%)** |
> | Successful visits             | 107                | 57                    | −50            |
> | Failed visits                 | 7                  | 3                     | −4             |
> | Success rate                  | 93.9%              | 95.0%                 | +1.1 pp        |
> | Active days (chargers online) | 7                  | 4                     | −3             |
> | Avg visits/active day         | 16.3               | 15.0                  | −1.3           |
>
> ---
>
> ### Step 1 — The change is real, but it's a data completeness issue
>
> Both periods are complete: no late-arriving data, same metric definition, both chargers (CH-141, CH-142) were commissioned on 2026-01-05 and neither was decommissioned.
>
> **However**, the daily breakdown shows zero visits on Jan 27, 28, and 29. This is not missing data — it is real zeros caused by an outage.
>
> ---
>
> ### Step 2 — The drop is 100% explained by 3 days of lost availability
>
> A **site-wide OFFLINE outage** hit LOC-104 at **23:55 on Jan 26** and lasted until **Jan 30 00:00** — 3 full days + 5 minutes on Jan 26.
>
> | What went down | All 4 ports across both chargers (CH-141-1, CH-141-2, CH-142-1, CH-142-2) |
> | -------------- | ------------------------------------------------------------------------- |
> | Outage type    | OFFLINE (NoHeartbeat — chargers stopped sending heartbeats)               |
> | Outage start   | 2026-01-26 23:55                                                          |
> | Outage end     | 2026-01-30 00:00                                                          |
> | Full days lost | Jan 27, 28, 29 (1,440 min/port/day)                                       |
>
> Both chargers went down simultaneously, which strongly suggests a **shared connectivity or power issue at the site** (network outage, circuit breaker, etc.) rather than individual charger failures.
>
> ---
>
> ### Step 3 — Underlying demand was unchanged
>
> On the 4 days when chargers were available in Week 2 (Jan 26, 30, 31, Feb 1), LOC-104 averaged **15.0 visits/day** vs. **16.3 visits/day** in Week 1. That's a small and unsurprising normal-week variation — demand itself did not change.
>
> The **entire −54 visit gap** is accounted for by the 3 lost days:
>
> - 3 days × ~16 visits/day (baseline) = **~48 visits lost to the outage**
> - The remaining ~6-visit gap is within normal daily variance
>
> The driver mix is also consistent: both weeks show the same ~93–95% returning identified drivers, with no meaningful shift in new, returning, or anonymous composition.
>
> ---
>
> ### Conclusion
>
> **The visit drop at LOC-104 from Week 1 to Week 2 was caused entirely by a 3-day site-wide OFFLINE outage (Jan 27–29)**. All 4 ports across both chargers lost heartbeats from 23:55 on Jan 26 until Jan 30. On the days when chargers were available, visit volumes and success rates were normal. There is no evidence of a demand change or charger performance degradation.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T23

**Question:** Why was the number of successful visits at CH-151 lower than at CH-152 in the week of Feb 9, 2026?

**Reference:** Because plug-ins at CH-151 often failed to start, not because fewer drivers chose it. In the week of Feb 9, 2026 CH-151 had 104 visits and CH-152 88, but only 43 of CH-151's succeeded, against 84 on CH-152. 59 of CH-151's 61 failed visits never started a transaction (failure_reason NO_TRANSACTION), which leaves no idTag, so those drivers can't be identified.

**Answer:**

> Here is the complete root-cause analysis.
>
> ---
>
> ## Metrics at a Glance — Week of Feb 9–15, 2026
>
> | Metric                           | CH-151       | CH-152    |
> | -------------------------------- | ------------ | --------- |
> | Total visits                     | 104          | 88        |
> | **Successful visits**            | **43**       | **84**    |
> | **Success rate**                 | **41.3%**    | **95.5%** |
> | Prior-week success rate (CH-151) | 96.7%        | —         |
> | Change vs prior week             | **−55.4 pp** | —         |
>
> ---
>
> ## Root Cause: A Surge of Anonymous Plug-and-Leave Attempts on CH-151
>
> **The difference in successful visits is entirely explained by 58 anonymous, NO_TRANSACTION failed visits concentrated on CH-151 that week — a surge from just 2 such visits the prior week.**
>
> ### Decomposition
>
> **Step 1 — The gap is real.** Both chargers were commissioned on Jan 26, 2026, neither was decommissioned, and no downtime was recorded for either during the week. The comparison is fair and both weeks are complete.
>
> **Step 2 — Where did the gap come from?**
>
> | Auth type         | CH-151 successful | CH-151 failed | CH-152 successful | CH-152 failed |
> | ----------------- | ----------------- | ------------- | ----------------- | ------------- |
> | **Anonymous**     | 0                 | **58**        | 0                 | 4             |
> | **Authenticated** | 43                | 3             | 84                | 0             |
>
> CH-151's authenticated performance was **93.5%** — perfectly healthy, almost identical to CH-152's 100%. The gap comes entirely from **58 anonymous visits on CH-151 that all failed**, versus just 4 on CH-152.
>
> **Step 3 — What was the failure mode?** All 58 anonymous failed visits on CH-151 had:
>
> - `failure_reason = NO_TRANSACTION` — no transaction was ever started
> - `next_status = Available` — the connector returned to Available immediately after Preparing
> - `has_error = false`, `last_error_code = null` — no OCPP errors at all
> - No `id_tag` — entirely unauthenticated
>
> This pattern — Preparing → Available in ~1.3 minutes with no transaction, no error, no id_tag — means **drivers plugged in and left without authenticating or completing the charge initiation**. The charger itself was functioning normally throughout.
>
> **Step 4 — Was this new?** Yes. CH-151 had only **2 anonymous visits the entire prior week** (Feb 2–8), both of which also failed (also NO_TRANSACTION). The **prior week's 96.7% success rate** was driven by 88 authenticated visits, 87 of which succeeded. The week of Feb 9 saw a 29× jump in anonymous visits on CH-151 (2 → 58).
>
> **Step 5 — Why CH-151 and not CH-152?** CH-152 had only 4 anonymous visits (also all failing the same way). The concentration on CH-151 is not explained by hardware (no faults, no downtime) or location (both are at LOC-105). The most likely hypothesis is that **CH-151 attracted drivers unfamiliar with its authentication requirement** — possibly due to signage, positioning, or a referral/app listing that brought unauthenticated users to that specific unit. This cannot be confirmed from OCPP data alone.
>
> ---
>
> ### Summary
>
> CH-151's **41.3% success rate** vs CH-152's **95.5%** is driven by **58 anonymous plug-and-leave attempts on CH-151** (vs 4 on CH-152). These are not hardware failures — authenticated visits on CH-151 had a 93.5% success rate. The charger was operational all week with zero downtime. The gap reflects a surge in unauthenticated driver behaviour specific to CH-151, the cause of which (signage, discoverability, driver source) requires operational investigation beyond the OCPP data.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T24

**Question:** Why was visit success at LOC-104 lower than at LOC-102 in the week of Jan 5, 2026?

**Reference:** Because both of LOC-104's chargers, CH-141 and CH-142, were faulting in the week of Jan 5, 2026, not because of demand or drivers. Visit success was 59.7% (74 of 124 visits) at LOC-104, against 95.8% (114 of 119 visits) at LOC-102. 47 of LOC-104's 50 failed visits ended with the transaction stopped with reason Other (failure_reason INVALID_STOP_REASON) after the port faulted, and the ports reported Faulted with error codes such as GroundFailure, PilotFault and OverCurrentFailure. The two sites draw on the same pool of drivers (27 drivers charged at both that week) and had 124 and 119 visits.

**Answer:**

> Here is the full root-cause breakdown:
>
> ---
>
> ## Metrics at a Glance
>
> | Metric            | LOC-102   | LOC-104      |
> | ----------------- | --------- | ------------ |
> | Total visits      | 119       | 124          |
> | Successful visits | 114       | 74           |
> | Failed visits     | 5         | 50           |
> | **Success rate**  | **95.8%** | **59.7%**    |
> | Gap               | —         | **−36.1 pp** |
>
> ---
>
> ## Root Cause: `INVALID_STOP_REASON` with stop reason "Other" on both chargers at LOC-104
>
> ### Step 1 — The difference is real
>
> Both locations commissioned on Jan 5 and had a full 7 days of activity (no missing data, equal period length). LOC-104 had no visits the prior week — it opened Jan 5 — so there is no baseline to compare against.
>
> ### Step 2 — Attribute the failures
>
> 47 of LOC-104's 50 failures (94%) have failure reason **`INVALID_STOP_REASON`**. This means transactions started, energy may have flowed, but the charger sent a stop reason of **"Other"** — which is not one of the accepted stop reasons (`Local`, `Remote`, `EVDisconnected`). The remaining 3 failures (6%) are `NO_TRANSACTION`.
>
> For comparison, LOC-102 had only 5 failures, with a mix of `INVALID_STOP_REASON` (3) and `NO_TRANSACTION` (2) — no concentration.
>
> ### Step 3 — Concentrated across both chargers at LOC-104, all week
>
> | Charger | Total visits | Success rate | Invalid stop failures |
> | ------- | ------------ | ------------ | --------------------- |
> | CH-141  | 60           | 63.3%        | 20                    |
> | CH-142  | 64           | 56.3%        | 27                    |
>
> The problem affects both chargers equally. It was present **every day** of the week (ranging from 47.6% to 71.4% daily), indicating a persistent configuration or firmware issue rather than an intermittent event.
>
> ### Step 4 — Error codes and downtime
>
> The 47 `INVALID_STOP_REASON` failures had **no OCPP error codes** (`has_error = false`), meaning the charging hardware did not report faults during those sessions — the EV connected, the transaction ran, but the charger closed the transaction with the wrong stop reason. This is distinct from the FAULTED downtime at the site (GroundFailure, OverCurrentFailure, PilotFault, ConnectorLockFailure, etc.), which is a separate hardware issue. The downtime explains some unavailability, but the visit failures are caused by the stop reason problem.
>
> ### Step 5 — No prior baseline, but LOC-102 shows what normal looks like
>
> LOC-102's chargers (CH-121, CH-122) report clean stop reasons and reach 95.8%. The problem is specific to CH-141 and CH-142 at LOC-104.
>
> ---
>
> ## Conclusion
>
> **LOC-104's visit success was 36 pp below LOC-102 because both its chargers (CH-141 and CH-142) consistently sent `"Other"` as the transaction stop reason throughout the week**, which the system classifies as `INVALID_STOP_REASON`. This is almost certainly a firmware misconfiguration: the charger is using a non-standard stop reason code where it should be reporting `Local`, `Remote`, or `EVDisconnected`. No OCPP hardware errors accompanied these transactions, so the charging itself likely completed normally — the failure is a reporting/protocol issue, not a physical one.
>
> **Recommended action:** check the firmware configuration of CH-141 and CH-142 for the `StopTransactionReason` mapping. Flashing the correct firmware or adjusting the OCPP configuration should resolve the issue.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T25

**Question:** What explains the difference in visit success between CH-131 and CH-132 in the week of Jan 12, 2026?

**Reference:** Because CH-131 was faulting in the week of Jan 12, 2026, not because of demand or drivers. CH-131's visit success was 53.3% (32 of 60 visits), against 95.5% (64 of 67 visits) on CH-132. 26 of CH-131's 28 failed visits ended with the transaction stopped with reason Other (failure_reason INVALID_STOP_REASON) after the port faulted, and the ports reported Faulted with error codes such as ConnectorLockFailure, CutCable and InvalidVehicleMode. The two chargers served the same kind of demand: both are at LOC-103, whose fleet drivers charge only there, they had 60 and 67 visits, and 25 drivers used both that week. In the week of Jan 5 CH-131 succeeded on 92.7% of its visits, so the faults were new in the week of Jan 12.

**Answer:**

> Here is the full root cause analysis:
>
> ---
>
> ## Metrics at a Glance — Week of Jan 12–18, 2026
>
> | Metric            | CH-131       | CH-132    |
> | ----------------- | ------------ | --------- |
> | Total visits      | 60           | 67        |
> | Successful visits | 32           | 64        |
> | Failed visits     | 28           | 3         |
> | **Success rate**  | **53.3%**    | **95.5%** |
> | Difference        | **−42.2 pp** | —         |
>
> ---
>
> ## Root Cause: CH-131 Has a Systematic `INVALID_STOP_REASON` Failure
>
> ### 1. The comparison is fair
>
> Both chargers share the same location (LOC-103), were commissioned on the same date (Jan 5, 2026), have identical port counts (2 ports each), and both cover a complete 7-day week with no in-progress visits. The gap is real.
>
> ### 2. The failure is almost entirely one mode
>
> Of CH-131's 28 failed visits, **26 (93%)** are `INVALID_STOP_REASON` — the transaction ended with `stop_reason: Other` while the connector's next reported status was still `Charging`. CH-132 had exactly 1 such failure. The 2 `NO_TRANSACTION` failures are symmetric between both chargers and represent normal background noise.
>
> ### 3. What `INVALID_STOP_REASON` with `stop_reason: Other` + `next_status: Charging` means
>
> This failure pattern means:
>
> - **Energy was actually delivered** (avg 26.6 kWh across the 26 failing visits, with a range of 2.5–132 kWh — substantial charging sessions)
> - The **transaction stopped** (a StopTransaction was sent), but with reason code `Other` rather than the expected `Local`, `Remote`, or `EVDisconnected`
> - The connector's status immediately after the stop was still **`Charging`**, indicating the charger did not cleanly transition back to `Available`
>
> This is consistent with a **firmware-level or OCPP communication issue** on CH-131 where the StopTransaction is sent with an unexpected reason code (possibly an internal error, power interruption, or backend-initiated stop that the charger classifies as `Other`).
>
> ### 4. The failure is spread across both ports and all 7 days
>
> Both ports (CH-131-1 and CH-131-2) have nearly identical success rates (~53–54%), and failures occur on every day of the week. This rules out a single-port hardware fault and points to a **charger-wide issue** (firmware, power supply, or backend configuration).
>
> ### 5. Corroborating evidence: CH-131 downtime
>
> CH-131 accumulated **489 total minutes of FAULTED downtime** across the week (across 5 distinct fault codes: ConnectorLockFailure 221 min, CutCable 130 min, InvalidVehicleMode 89 min, EVSEContactorFault 24 min, HighTemperature 22 min). CH-132 had **zero downtime**. While the FAULTED events alone only account for ~5% of the week, they corroborate that CH-131 is in an unhealthy hardware/firmware state. Note that `uptime_ratio` stays relatively high because faults were intermittent, but `first_attempt_success_rate` is severely depressed — consistent with the cross-branch coupling described in the metrics tree (a port that isn't faulted but fails charge attempts).
>
> ### 6. Driver mix is not a factor
>
> Both chargers have an almost identical authenticated/anonymous visit split (CH-131: 58/2, CH-132: 65/2), ruling out a driver-mix effect.
>
> ---
>
> ## Conclusion
>
> The 42.2 pp success rate gap is **entirely explained by CH-131 sending `StopTransaction` with `stop_reason: Other` on 26 of its 60 visits**. Energy was flowing (avg 26.6 kWh), but the transactions terminated abnormally. Combined with 489 minutes of multi-fault downtime unique to CH-131, the evidence points to a **charger-level firmware or hardware issue** — likely a power or communication anomaly that causes the charger to terminate sessions with a non-standard stop reason. CH-132, at the same location with the same driver population, shows none of this pattern. **Recommended action: firmware review and/or on-site inspection of CH-131.**

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T26

**Question:** What caused the change in visit success at LOC-105 between the week of Feb 16, 2026 and the week of Feb 23, 2026?

**Reference:** Because some drivers' tokens were blocked from Feb 23, 2026, not because of an equipment problem. Visit success at LOC-105 fell from 90.3% (187 of 207 visits) in the week of Feb 16 to 57.3% (125 of 218 visits) in the week of Feb 23. 50 attempts by 32 drivers had their token rejected as Blocked (failure_reason AUTH_REJECTED, stop reason DeAuthorized), against none the week before. The chargers didn't change: attempts stopped with reason Other went from 9 to 10, and uptime was 100.0% in both. Failed visits without an idTag also rose, from 12 to 37. The data can't say why those failed: a token rejected at authorization, before a transaction starts, leaves no idTag and no status, so these visits can't be tied to drivers. Rejected tokens likely explain most of the rise, but the share can't be measured.

**Answer:**

> Here is the full root-cause breakdown.
>
> ---
>
> ## Metrics at a Glance — LOC-105
>
> | Metric                     | Week of Feb 16 | Week of Feb 23 | Change       |
> | -------------------------- | -------------- | -------------- | ------------ |
> | Total visits               | 207            | 218            | +11          |
> | Successful visits          | 187            | 125            | −62          |
> | Failed visits              | 20             | 93             | +73          |
> | **Success rate**           | **90.3%**      | **57.3%**      | **−33.0 pp** |
> | First-attempt success rate | 87.9%          | 54.6%          | −33.3 pp     |
> | Troubled success rate      | 2.4%           | 2.8%           | +0.3 pp      |
>
> The drop is real: both weeks are complete, same two chargers (CH-151, CH-152) were in commission for both periods, and the sample sizes (207 vs 218) are substantial.
>
> ---
>
> ## What Caused It
>
> ### 1. First-attempt success rate drove the entire drop (−33 pp)
>
> Troubled success rate was essentially flat (+0.3 pp). The failure was not at the recovery stage — visits were failing outright at the first attempt.
>
> ### 2. AUTH_REJECTED (Blocked) is the dominant new failure mode
>
> | Failure reason          | Week of Feb 16 | Week of Feb 23 | Change  |
> | ----------------------- | -------------- | -------------- | ------- |
> | AUTH_REJECTED (Blocked) | **0**          | **49**         | **+49** |
> | NO_TRANSACTION          | 12             | 37             | +25     |
> | INVALID_STOP_REASON     | 8              | 7              | −1      |
>
> AUTH_REJECTED contributed **+49 of the 73 additional failures (67%)** and was **entirely absent the prior week**. This is the primary cause.
>
> ### 3. AUTH_REJECTED spread across both chargers, starting Feb 23
>
> - **CH-151:** 0 → 22 blocked visits (success rate 85.2% → 64.7%)
> - **CH-152:** 0 → 27 blocked visits (success rate 95.3% → 50.9%)
>
> The failures began on Feb 23 itself and persisted every day through Mar 1, affecting both chargers equally.
>
> ### 4. 32 distinct drivers were blocked
>
> 32 unique drivers had their id_tag status return `Blocked` during the week of Feb 23. 26 of them had **successfully charged at LOC-105 the week before** — meaning these were previously-valid drivers whose credentials were revoked or blocked on/around Feb 23.
>
> ### 5. NO_TRANSACTION also surged (+25)
>
> The secondary factor. NO_TRANSACTION failures (connector left Preparing without a transaction) rose from 12 → 37. This can be a downstream consequence of AUTH_REJECTED: a blocked driver whose id_tag was rejected before the transaction started may still register as NO_TRANSACTION in some OCPP flows. It may also reflect separate driver walk-aways or connectivity issues, but the timing coincides exactly with the AUTH_REJECTED spike.
>
> ---
>
> ## Conclusion
>
> The −33 pp collapse in visit success rate at LOC-105 between Feb 16 and Feb 23 was caused by **a mass authorization block applied to 32 previously-active drivers**, effective from Feb 23. The block hit both chargers (CH-151, CH-152) simultaneously, strongly pointing to a **backend change — a central system authorization list update, driver account revocations, or a misconfigured local authorization list pushed to both chargers around Feb 23**. No hardware errors were observed; there were no faults, and uptime was not a factor.
>
> **Next steps to investigate:** Check the CSMS authorization logs or driver account management system for any bulk status change applied around Feb 23 — a mass block, expired payment batch, or list sync that mistakenly set 32+ drivers to `Blocked`.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T27

**Question:** What caused the change in the first-attempt success rate at LOC-104 between the week of Feb 9, 2026 and the week of Feb 16, 2026?

**Reference:** Because more plug-ins failed on the first try and drivers tried again, not because visits failed. The first-attempt success rate at LOC-104 fell from 93.0% (106 of 114 visits) in the week of Feb 9 to 65.7% (67 of 102) in the week of Feb 16, 2026, while troubled successes, visits that succeeded after more than one attempt, rose from 1 to 32. Visit success held, 93.9% then 97.1%, because retries rescued most visits. Almost every failed attempt was a plug-in that never started a transaction (failure_reason NO_TRANSACTION, no idTag): 7 of 8 in the week of Feb 9 and 34 of 35 in the week of Feb 16.

**Answer:**

> Here is the full root-cause analysis.
>
> ---
>
> ## Root Cause: LOC-104 First-Attempt Success Rate Drop
>
> ### Metrics at a Glance
>
> | Metric                             | Week 1 (Feb 9–15) | Week 2 (Feb 16–22) | Change       |
> | ---------------------------------- | ----------------- | ------------------ | ------------ |
> | Total visits                       | 114               | 102                | −11          |
> | First-attempt success rate         | 92.98%            | 65.69%             | **−27.3 pp** |
> | Troubled successes (multi-attempt) | 1 (0.9%)          | 32 (31.4%)         | **+30.5 pp** |
> | Outright failures                  | 7 (6.1%)          | 3 (2.9%)           | −3.2 pp      |
>
> ---
>
> ### Step 1 — The change is real
>
> Both weeks are complete (zero in-progress visits). Both chargers (CH-141, CH-142) were commissioned from Jan 5 and remained active throughout. The sample sizes are sufficient (114 and 102 visits).
>
> ---
>
> ### Step 2 — What moved the rate?
>
> The FASR is `first_attempt_successes / total_visits`. Decomposing the −27.3 pp drop:
>
> - **Troubled successes surged from 1 → 32 visits** (+30.5 pp). These are visits where the first attempt failed but the driver retried and eventually charged. This is the dominant cause.
> - **Outright failures fell from 7 → 3 visits** (−3.2 pp), partially offsetting. The drop in FASR was driven entirely by the troubled-success surge.
>
> ---
>
> ### Step 3 — The failure mechanism
>
> Virtually all 32 troubled-success visits in Week 2 had **`NO_TRANSACTION`** as the first attempt's failure reason — the connector exited Preparing and went back to `Available` without ever starting a transaction. There were no hardware error codes (`has_error = false`, `last_error_code = null`) attached to any of these failures. This means the charger was not faulted; the connector returned to idle before the driver's transaction could start, causing the driver to replug/retry.
>
> **Week 1:** Only 1 troubled visit with NO_TRANSACTION.
> **Week 2:** 30 troubled visits with NO_TRANSACTION (across all ports of both chargers).
>
> ---
>
> ### Step 4 — Concentration
>
> The issue is **spread across all ports of both chargers** — not isolated to a single port or connector:
>
> | Week 2 — Port               | NO_TRANSACTION troubled visits |
> | --------------------------- | ------------------------------ |
> | CH-141-1 (connectors 1 & 2) | 10                             |
> | CH-141-2 (connectors 3 & 4) | 11                             |
> | CH-142-1 (connectors 1 & 2) | 9                              |
> | CH-142-2 (connectors 3 & 4) | 3                              |
>
> This network-wide pattern across both chargers rules out a single-port hardware fault.
>
> ---
>
> ### Step 5 — When did it start?
>
> The daily chart shows the surge began **sharply on Feb 16** — the first day of Week 2 — and persisted every day through Feb 22. Feb 17 was an exception (normal day, 1 NO_TRANSACTION), suggesting intermittent but recurring degradation, not a continuous fault.
>
> ---
>
> ### Step 6 — Driver mix
>
> The driver mix is essentially unchanged (all returning drivers, negligible anonymous visits), so a mix shift from new/inexperienced drivers does not explain this.
>
> ---
>
> ### Conclusion
>
> The **−27.3 pp drop in FASR at LOC-104** (92.98% → 65.69%) was caused by a **surge in `NO_TRANSACTION` first-attempt failures starting Feb 16**, which pushed 32 visits into troubled-success territory (drivers had to retry and charged on the 2nd attempt in nearly all cases). The failures are:
>
> - **Mechanism:** connector exits Preparing → Available without a transaction starting, with no hardware fault code — consistent with an authorization/communication handshake issue (e.g. OCPP `StartTransaction.req` not being sent or acknowledged before the timeout).
> - **Scope:** both chargers (CH-141, CH-142), all ports — pointing to a **location-level or backend issue** (e.g. a firmware update, a backend authorization service degradation, or network connectivity change at the site) rather than a single hardware failure.
> - **No downtime recorded**, so the chargers remained online but were intermittently failing to initiate transactions cleanly.
>
> **Hypothesis (not confirmed by data alone):** a firmware update or backend configuration change deployed around Feb 15–16 introduced a timing issue in the `Preparing → StartTransaction` handshake, causing connectors to time out and reset to Available before the transaction began. This warrants checking deployment logs for that weekend.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T28

**Question:** What caused the change in visit success at LOC-103 between the week of Jan 19, 2026 and the week of Jan 26, 2026?

**Reference:** Because more of LOC-103's visits went to CH-133, which fails often throughout, not because any charger got worse. Visit success at LOC-103 fell from 72.0% (113 of 157 visits) in the week of Jan 19, 2026 to 48.5% (48 of 99 visits) in the week of Jan 26. No charger's own rate changed by more than chance on these numbers (CH-131 96.1% then 95.0%; CH-132 88.7% then 94.4%; CH-133 32.1% then 19.7%). Visits at CH-131 and CH-132 fell, from 51 and 53 to 20 and 18, while CH-133 had 53, then 61, so its share of visits rose from 33.8% to 61.6%. At each charger's rate from the week of Jan 19, the new mix alone gives 55.3%, so most of the drop comes from the change in mix.

**Answer:**

> Here is the full root-cause breakdown.
>
> ---
>
> ## LOC-103: Visit Success Drop — Jan 19 vs Jan 26 Week
>
> ### Conclusion
>
> The location-level success rate fell from **72.0% → 48.5%** (−23.5 pp). The cause is **two compounding effects, both concentrated entirely on charger CH-133**:
>
> 1. **CH-133's own success rate worsened further** (32.1% → 19.7%)
> 2. **Traffic shifted heavily toward CH-133** — its share of visits jumped from 33.8% → 61.6%, while CH-131 and CH-132 each dropped to roughly half their prior volume
>
> CH-131 and CH-132 were healthy in both weeks (95–96% success) and are not contributors.
>
> ---
>
> ### Step 1 — The change is real
>
> | Week         | Visits | Successful | Failed | Success Rate |
> | ------------ | ------ | ---------- | ------ | ------------ |
> | Jan 19–25    | 157    | 113        | 44     | 72.0%        |
> | Jan 26–Feb 1 | 99     | 48         | 51     | 48.5%        |
>
> No in-progress visits, both weeks complete, same 3 chargers commissioned throughout.
>
> ---
>
> ### Step 2–3 — Failure attribution
>
> **INVALID_STOP_REASON** (`transaction_stop_reason = "Other"`) is the dominant failure mode in both weeks, and it intensified on CH-133:
>
> | Week         | Failure reason      | Failed visits on CH-133 |
> | ------------ | ------------------- | ----------------------- |
> | Jan 19–25    | INVALID_STOP_REASON | 35                      |
> | Jan 26–Feb 1 | INVALID_STOP_REASON | 47                      |
>
> The `next_status` for all these failures was **"Charging"** — meaning the transaction did start but stopped with a non-standard reason code ("Other"), which disqualifies it. No auth rejections, no hardware faults on the attempts themselves.
>
> ---
>
> ### Step 4 — Concentration
>
> | Charger    | W1 Visits | W1 Success | W2 Visits | W2 Success | Δ Success Rate |
> | ---------- | --------- | ---------- | --------- | ---------- | -------------- |
> | CH-131     | 51        | 96.1%      | 20        | 95.0%      | −1.1 pp        |
> | CH-132     | 53        | 88.7%      | 18        | 94.4%      | +5.7 pp        |
> | **CH-133** | **53**    | **32.1%**  | **61**    | **19.7%**  | **−12.4 pp**   |
>
> CH-133 alone drove everything.
>
> ---
>
> ### Step 5 — Mix vs Rate: Both effects compound
>
> CH-133's visit share rose from **33.8% → 61.6%** (while CH-131 and CH-132 each roughly halved in volume). This means more visits were routed to an already-failing charger, **and** that charger's rate got worse simultaneously. Both effects lowered the location total.
>
> ---
>
> ### Step 6 — Hardware evidence on CH-133
>
> CH-133 had severe and worsening FAULTED downtime:
>
> | Week         | Downtime minutes | Outage events |
> | ------------ | ---------------- | ------------- |
> | Jan 19–25    | 663 min          | 13 events     |
> | Jan 26–Feb 1 | **1,328 min**    | **22 events** |
>
> The fault catalogue in Week 2 is alarming: **OverVoltage (×3), HighTemperature, ConnectorLockFailure (×2), ProximityFault (×3), CableCheckFailure (×2), PilotFault, EVSEContactorFault** — a broad spread of electrical and mechanical faults across both ports. This is consistent with a charger in serious degradation, where transactions start but terminate abnormally (stop reason "Other"), producing INVALID_STOP_REASON failures.
>
> ---
>
> ### Driver mix
>
> The driver mix is stable (all returning, no new drivers), so there is no demand-side explanation. The problem is entirely on the supply/hardware side.
>
> ---
>
> ### Summary
>
> CH-133 at LOC-103 is a degraded charger. It had a 32% success rate in Week 1 (already a problem), which worsened to 20% in Week 2 as fault events doubled. At the same time, traffic shifted toward it (from 34% to 62% of location visits), likely because CH-131 and CH-132 had reduced availability due to their own lower volumes. The combination of a worsening per-charger rate and a larger traffic share on the failing charger accounts for the full −23.5 pp drop at the location level.
>
> **Recommended action:** CH-133 requires urgent maintenance or temporary decommissioning; the INVALID_STOP_REASON pattern combined with escalating FAULTED events across both ports suggests a systemic electrical issue.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T29

**Question:** Why was visit success at LOC-104 lower than at LOC-102 in the week of Jan 5, 2026?

**Reference:** Because both of LOC-104's chargers, CH-141 and CH-142, were faulting in the week of Jan 5, 2026, not because of demand or drivers. Visit success was 59.7% (74 of 124 visits) at LOC-104, against 95.8% (114 of 119 visits) at LOC-102. 47 of LOC-104's 50 failed visits ended with the transaction stopped with reason Other (failure_reason INVALID_STOP_REASON) after the port faulted, and the ports reported Faulted with error codes such as GroundFailure, PilotFault and OverCurrentFailure. The two sites draw on the same pool of drivers (27 drivers charged at both that week) and had 124 and 119 visits.

**Answer:**

> Here is the full root-cause analysis.
>
> ---
>
> ## Metrics at a Glance — Week of Jan 5–11, 2026
>
> | Metric                           | LOC-102   | LOC-104     |
> | -------------------------------- | --------- | ----------- |
> | Total visits                     | 119       | 124         |
> | **Success rate**                 | **95.8%** | **59.7%**   |
> | Failed visits                    | 5         | 50          |
> | INVALID_STOP_REASON failure rate | 2.5%      | **37.9%**   |
> | Total downtime minutes           | 0         | **883 min** |
>
> The gap is real and large: LOC-104's success rate is **36.1 pp lower** than LOC-102. Both locations commissioned all chargers on Jan 5, so there is no data-completeness issue — the full week is comparable.
>
> ---
>
> ## Root Cause: Nearly All Failures at LOC-104 Come from `INVALID_STOP_REASON`
>
> ### Step 1 — Confirm the gap
>
> 59.7% at LOC-104 vs 95.8% at LOC-102. Sample sizes are 124 and 119 concluded visits respectively — large enough to be meaningful.
>
> ### Step 2 — Failure reason breakdown
>
> LOC-104 had 50 failed visits. 47 of them (94%) failed with **`INVALID_STOP_REASON`**. The same failure at LOC-102 accounted for only 3 out of 119 visits (2.5%).
>
> **`INVALID_STOP_REASON`** means: a transaction did open (energy was delivered — avg ~20 kWh, well above the 0.1 kWh threshold), but the transaction stopped with reason **`Other`** instead of the accepted values (`Local`, `Remote`, or `EVDisconnected`). This is a **firmware/OCPP signalling problem**: the charger is completing charge sessions in practice but reporting a non-standard stop reason, causing the success logic to mark them as failures.
>
> ### Step 3 — Concentration
>
> Both chargers at LOC-104 are equally affected:
>
> - **CH-141**: 20 of 22 failures = `INVALID_STOP_REASON`
> - **CH-142**: 27 of 28 failures = `INVALID_STOP_REASON`
>
> This spread across both chargers at the same location — but absent at LOC-102 — points to a **location-wide or model/firmware-specific configuration issue**, not a hardware fault on a single unit.
>
> ### Step 4 — Additional reliability signal
>
> LOC-104 also logged **883 minutes of FAULTED downtime** across 12 distinct fault types (GroundFailure 198 min, PilotFault 139 min, OverCurrentFailure 114 min, etc.) affecting multiple ports. LOC-102 had **zero downtime**. While this explains reduced availability at LOC-104, it is secondary: the dominant driver of the lower success rate is the `INVALID_STOP_REASON` signalling fault, not outage time alone.
>
> ---
>
> ## Summary
>
> > **LOC-104's success rate was 36 pp lower than LOC-102 because both its chargers (CH-141 and CH-142) consistently reported `Other` as the transaction stop reason instead of a valid OCPP stop reason. This caused 47 otherwise-completed sessions (~20 kWh average) to be classified as failures. LOC-102 had no such pattern. The likely cause is a firmware misconfiguration or firmware version difference on LOC-104's chargers that sends a non-standard stop reason on every session end.**
>
> **Recommended actions:**
>
> 1. Check the firmware versions of CH-141/CH-142 vs CH-121/CH-122 — a firmware bug or mismatch in OCPP stop reason mapping is the most likely cause.
> 2. Investigate whether a recent firmware update or OCPP profile change was applied to LOC-104 around Jan 5.
> 3. Separately address the 883 minutes of FAULTED downtime, particularly the GroundFailure events (3 ports affected), which are a reliability risk.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---

## T30

**Question:** Did visits at LOC-101 change on Jan 31, 2026 compared to Jan 30, 2026, and why?

**Reference:** Yes, they fell, because fewer drivers came on Jan 31, 2026, not because of an outage or a reliability problem. Visits at LOC-101 fell from 38 on Jan 30 to 10 on Jan 31, and active drivers from 34 to 10. No charger went offline that day: uptime was 99.5%, then 100.0%, and visit success 84.2%, then 90.0%. It isn't a weekend pattern. The data doesn't show why fewer drivers came.

**Answer:**

> ---
>
> ## LOC-101 Visits: Jan 30 vs Jan 31
>
> ### Metrics at a Glance
>
> | Metric            | Jan 30 | Jan 31 | Change         |
> | ----------------- | ------ | ------ | -------------- |
> | Total visits      | 38     | 10     | **−28 (−74%)** |
> | Successful visits | 32     | 9      | −23            |
> | Failed visits     | 6      | 1      | −5             |
> | Success rate      | 84.2%  | 90.0%  | +5.8 pp        |
>
> ---
>
> ### 1. The change is real — and Jan 31 is the anomaly
>
> The 7-day context makes this unambiguous: Jan 30 (38 visits) was entirely normal — visits ranged 32–41 every other day that week. **Jan 31 collapsed to 10 visits, a −74% drop versus both the prior day and the weekly baseline.** The fall is concentrated in the morning and midday hours; Jan 31 has no visits before 9am, while Jan 30 had 6 visits before 9am.
>
> All three chargers at LOC-101 (CH-111, CH-112, CH-113) were commissioned on Jan 5, 2026 and none were decommissioned at the time, so the equipment profile is identical across both days.
>
> ---
>
> ### 2. Visits decompose as: total_visits = drivers × visits_per_driver
>
> The driver breakdown tells the story directly:
>
> |                                | Jan 30 | Jan 31 |
> | ------------------------------ | ------ | ------ |
> | Returning (identified) drivers | 34     | 10     |
> | New drivers                    | 0      | 0      |
> | Anonymous visits               | 2      | 0      |
>
> **The entire drop is on the demand side — fewer drivers showed up.** There were no new charger faults or downtime on Jan 31 (only CH-113-2 had a 44-minute GroundFailure fault on Jan 30, worth just 3.1% of that day). Supply was not a constraint on either day.
>
> ---
>
> ### 3. Failure modes — not the driver of the visit count drop
>
> | Day    | Failure reason      | Count |
> | ------ | ------------------- | ----- |
> | Jan 30 | INVALID_STOP_REASON | 4     |
> | Jan 30 | NO_TRANSACTION      | 2     |
> | Jan 31 | INVALID_STOP_REASON | 1     |
>
> Failures dropped proportionally to visits; the failure rate actually improved slightly on Jan 31 (+5.8 pp). Reliability is not the cause.
>
> ---
>
> ### 4. Root Cause Assessment
>
> The drop is a **demand-side event** — far fewer drivers visited LOC-101 on Jan 31 vs Jan 30. The data shows:
>
> - Supply was unchanged (all 3 chargers operational, no meaningful downtime on Jan 31).
> - The driver composition (all returning, no new) was the same type.
> - Jan 31 was a Saturday; Jan 30 was a Friday — a **weekend-vs-weekday effect is the most likely explanation** for the lower turnout, consistent with commuter or workplace charging patterns.
>
> The data can confirm the demand drop is real and concentrated in demand, but cannot observe what kept drivers away (true demand, weather, competition, pricing). The weekend calendar effect is an association, not a confirmed mechanism.

| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |

---
