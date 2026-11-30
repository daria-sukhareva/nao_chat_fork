"""Write the confirmatory cases from the warehouse built from the confirmatory seed.

Each case's cause and scope come from ../confirmatory_scenario.md; every number comes from SQL on
the built marts. Each reference states only what the warehouse shows: a claim the data doesn't
support fails an assertion here instead of reaching the judge.

Run where analytics.duckdb is readable, after check_seed.py passes:
    python generate_cases.py /data/analytics.duckdb > cases.jsonl
"""

import json
import random
import sys
from datetime import date, datetime, timedelta

from check_seed import DATA_END, Unit, W, Warehouse, day, week

SEED = 20261125
GENERATED_ON = "2026-11-30"
SEED_SHA = "60e2d349"
GENERATOR_COMMIT = "622e28b"
FINGERPRINT_TABLES = ("dim_chargers", "fact_visits", "fact_charge_attempts", "fact_uptime_daily", "fact_downtime_daily")

PERIOD_CHANGE = (
    "Why did {metric} {at} {direction} {in_p} compared to {b}?",
    "What caused the change in {metric} {at} between {b} and {p}?",
    "Did {metric} {at} change {in_p} compared to {b}, and why?",
)
UNIT_AGAINST_UNIT = (
    "Why was {metric} {at_a} lower than {at_b} {in_p}?",
    "What explains the difference in {metric} between {a} and {b} {in_p}?",
)
HOURS = ("Why did {metric} between {h1} and {h2} {at} {direction} {in_p} compared to {b}?",)
PAST = {"drop": "fell", "rise": "rose", "fall": "fell"}
PLURAL_METRICS = {"visits", "active drivers"}


def L(location: str) -> Unit:
    return Unit(location=location)


def C(charger: str) -> Unit:
    return Unit(charger=charger)


NET = Unit()


def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def num(n: int) -> str:
    return f"{n:,}"


def d(day_: datetime, year: bool = True) -> str:
    return f"{day_:%b} {day_.day}, {day_.year}" if year else f"{day_:%b} {day_.day}"


def wk(n: int, year: bool = True) -> str:
    return f"the week of {d(W[n], year)}"


def in_wk(n: int) -> str:
    return f"in {wk(n)}"


def on_d(day_: datetime) -> str:
    return f"on {d(day_)}"


def last_heartbeat(start: datetime, end: datetime, year: bool = True) -> str:
    """Outages start at the last heartbeat received, so they are stated that way."""
    return f"sent its last heartbeat on {d(start, year)} at {hm(start)} and none again until {d(end, False)} at {hm(end)}"


def then(a: str, b: str) -> str:
    return f"{a} in both" if a == b else f"{a}, then {b}"


def minutes_split(down: int, offline: int, faulted: int) -> str:
    if down and offline == down:
        return f"all {num(down)} downtime minutes were offline, none faulted"
    return f"{num(offline)} of the {num(down)} downtime minutes were offline and {num(faulted)} faulted"


def counts_held(a: int, b: int) -> bool:
    """Two counts are within chance if their difference is under two Poisson standard errors."""
    return abs(a - b) < 2 * (a + b) ** 0.5


def hm(ts: datetime) -> str:
    return f"{ts:%H:%M}"


class Data(Warehouse):
    """Queries beyond the seed checks, for the references."""

    def rows(self, sql: str):
        return self.con.sql(sql).fetchall()

    def outcome(self, unit: Unit, period, hours=None) -> dict:
        t = self._time(period, hours)
        f = unit.visits_filter()
        row = self.rows(
            f"select count(*), count(*) filter (where is_successful), "
            f"count(*) filter (where is_successful and charge_attempt_count = 1), "
            f"count(*) filter (where is_successful and charge_attempt_count > 1), "
            f"count(*) filter (where not is_successful), count(*) filter (where id_tag is null), "
            f"count(distinct id_tag), coalesce(sum(charge_attempt_count), 0) from MARTS.fact_visits where {f} {t}"
        )[0]
        keys = ("visits", "successful", "first_attempt", "troubled", "failed", "anonymous", "drivers", "attempts")
        out = dict(zip(keys, row))
        out["rate"] = out["successful"] / out["visits"] if out["visits"] else 0.0
        out["first_rate"] = out["first_attempt"] / out["visits"] if out["visits"] else 0.0
        return out

    def failure_reasons(self, unit: Unit, period) -> dict:
        """Failed visits by the failure_reason of their last attempt."""
        rows = self.rows(
            f"select coalesce(a.failure_reason, 'none'), count(*) from MARTS.fact_visits v "
            f"join MARTS.fact_charge_attempts a on a.charge_attempt_id = v.last_charge_attempt_id "
            f"where not v.is_successful and {unit.visits_filter().replace('first_charger_id', 'v.first_charger_id').replace('location_id', 'v.location_id')} "
            f"and v.visit_end_ts >= '{period[0]}' and v.visit_end_ts < '{period[1]}' group by 1"
        )
        return dict(rows)

    def attempt_outcomes(self, unit: Unit, period) -> dict:
        row = self.rows(
            f"select count(*), count(*) filter (where is_successful = false), "
            f"count(*) filter (where failure_reason = 'INVALID_STOP_REASON'), "
            f"count(*) filter (where failure_reason = 'NO_TRANSACTION'), "
            f"count(*) filter (where failure_reason = 'AUTH_REJECTED') from MARTS.fact_charge_attempts "
            f"where {unit.charger_filter()} and charge_attempt_stop_ts >= '{period[0]}' and charge_attempt_stop_ts < '{period[1]}'"
        )[0]
        return dict(zip(("attempts", "failed", "stop_other", "no_transaction", "auth_rejected"), row))

    def rejections(self, unit: Unit, period) -> dict:
        row = self.rows(
            f"select count(*), count(distinct id_tag), string_agg(distinct id_tag_status, ',') from MARTS.fact_charge_attempts "
            f"where failure_reason = 'AUTH_REJECTED' and {unit.charger_filter()} "
            f"and charge_attempt_stop_ts >= '{period[0]}' and charge_attempt_stop_ts < '{period[1]}'"
        )[0]
        return dict(zip(("attempts", "drivers", "statuses"), row))

    def downtime(self, unit: Unit, period) -> dict:
        row = self.rows(
            f"select sum(commissioned_minutes), sum(downtime_minutes), sum(offline_downtime_minutes), sum(faulted_downtime_minutes) "
            f"from MARTS.fact_uptime_daily where {unit.charger_filter()} "
            f"and date_id >= cast('{period[0]}' as date) and date_id < cast('{period[1]}' as date)"
        )[0]
        out = dict(zip(("commissioned", "down", "offline", "faulted"), (int(x or 0) for x in row)))
        out["uptime"] = 1 - out["down"] / out["commissioned"] if out["commissioned"] else 0.0
        return out

    def fault_codes(self, unit: Unit, period, top: int = 3) -> list[tuple[str, int]]:
        return self.rows(
            f"select reason, sum(duration_minutes) from MARTS.fact_downtime_daily where downtime_type = 'FAULTED' "
            f"and {unit.charger_filter()} and date_id >= cast('{period[0]}' as date) and date_id < cast('{period[1]}' as date) "
            f"group by 1 order by 2 desc, 1 limit {top}"
        )

    def offline_outages(self, unit: Unit, period) -> list[tuple[str, datetime, datetime]]:
        return self.rows(
            f"select distinct charger_id, outage_from_ts, outage_to_ts from MARTS.fact_downtime_daily "
            f"where downtime_type = 'OFFLINE' and {unit.charger_filter()} "
            f"and outage_to_ts > '{period[0]}' and outage_from_ts < '{period[1]}' order by 2, 1"
        )

    def new_drivers(self, unit: Unit, period) -> int:
        f = unit.visits_filter().replace("first_charger_id", "v.first_charger_id").replace("location_id", "v.location_id")
        return self.one(
            f"select count(distinct v.id_tag) from MARTS.fact_visits v where v.id_tag is not null and {f} "
            f"and v.visit_end_ts >= '{period[0]}' and v.visit_end_ts < '{period[1]}' "
            f"and not exists (select 1 from MARTS.fact_visits p where p.id_tag = v.id_tag and p.visit_end_ts < '{period[0]}')"
        )

    def shared_drivers(self, a: Unit, b: Unit, period) -> int:
        t = self._time(period)
        return self.one(
            f"select count(*) from (select distinct id_tag from MARTS.fact_visits where id_tag is not null and {a.visits_filter()} {t} "
            f"intersect select distinct id_tag from MARTS.fact_visits where id_tag is not null and {b.visits_filter()} {t})"
        )

    def daily_visits(self, unit: Unit, period) -> dict[date, int]:
        return dict(
            self.rows(
                f"select cast(visit_end_ts as date), count(*) from MARTS.fact_visits where {unit.visits_filter()} "
                f"{self._time(period)} group by 1 order by 1"
            )
        )

    def fingerprint(self) -> list[dict]:
        out = []
        for table in FINGERPRINT_TABLES:
            rows, checksum = self.rows(
                f"select count(*)::varchar, coalesce(sum(hash(t)::hugeint), 0)::varchar from MARTS.{table} t"
            )[0]
            out.append({"table": table, "row_count": rows, "checksum": checksum})
        return out


def anonymous_failures(db: "Data", unit: Unit, b_period, p_period) -> str:
    """A token rejected before a transaction starts leaves no idTag, so token problems also raise failed plug-ins."""
    fb = db.failure_reasons(unit, b_period).get("NO_TRANSACTION", 0)
    fp = db.failure_reasons(unit, p_period).get("NO_TRANSACTION", 0)
    if counts_held(fb, fp):
        return ""
    return (
        f" Failed visits without an idTag also rose, from {fb} to {fp}. The data can't say why those failed: a token "
        f"rejected at authorization, before a transaction starts, leaves no idTag and no status, so these visits can't be "
        f"tied to drivers. Rejected tokens likely explain most of the rise, but the share can't be measured."
    )


def uptime_both(db: "Data", unit: Unit, b_period, p_period, span: str) -> str:
    ub, up = pct(db.downtime(unit, b_period)["uptime"]), pct(db.downtime(unit, p_period)["uptime"])
    return f"{ub} uptime {span}" if ub == up else f"uptime of {ub} and {up}"


def held(a: tuple[float, int], b: tuple[float, int]) -> bool:
    (p1, n1), (p2, n2) = a, b
    pooled = (p1 * n1 + p2 * n2) / (n1 + n2)
    se = (pooled * (1 - pooled) * (1 / n1 + 1 / n2)) ** 0.5
    return abs((p2 - p1) / se if se else 0.0) < 2


def rate_n(o: dict) -> tuple[float, int]:
    return o["rate"], o["visits"]


def success(o: dict) -> str:
    return f"{pct(o['rate'])} ({o['successful']} of {o['visits']} visits)"


def codes_text(codes: list[tuple[str, int]]) -> str:
    names = [c for c, _ in codes]
    if len(names) == 1:
        return f"error code {names[0]}"
    return "error codes such as " + ", ".join(names[:-1]) + " and " + names[-1]


def fault_mechanism(owner: str, n_stop_other: int, n_failed: int, codes: list[tuple[str, int]]) -> str:
    share = f"All {n_failed} of {owner}'s" if n_stop_other == n_failed else f"{n_stop_other} of {owner}'s {n_failed}"
    return (
        f"{share} failed visits ended with the transaction stopped with reason Other (failure_reason "
        f"INVALID_STOP_REASON) after the port faulted, and the ports reported Faulted with {codes_text(codes)}"
    )


class Cases:
    def __init__(self, data: Data):
        self.db = data
        self.rng = random.Random(SEED)
        self.fingerprint = data.fingerprint()
        self.cases: list[dict] = []
        self.confirm: str | None = None

    def question(self, templates: tuple[str, ...], **slots) -> str:
        template = self.rng.choice(templates)
        self.confirm = None
        if template == PERIOD_CHANGE[2]:
            subject = "they" if slots["metric"] in PLURAL_METRICS else "it"
            self.confirm = f"Yes, {subject} {PAST[slots['direction']]}, b"
        return template.format(**slots)

    def add(self, case_id: str, stratum: str, question: str, reference: str, notes: str) -> None:
        if self.confirm and reference.startswith("Because"):
            reference = self.confirm + reference[1:]
        self.confirm = None
        self.cases.append(
            {
                "id": case_id,
                "input": question,
                "expected_output": reference,
                "source": "sql_verified",
                "stratum": stratum,
                "label_provenance": (
                    f"Generated by rule on {GENERATED_ON} by plans/727/confirmatory/generate_cases.py from the confirmatory "
                    f"seed (sha256 {SEED_SHA}, log generator at kwwhat {GENERATOR_COMMIT}): the cause and its scope from "
                    f"confirmatory_scenario.md, every number by SQL on the built marts, every claim asserted against the data. "
                    f"Question template drawn with seed {SEED}."
                ),
                "data_fingerprint": self.fingerprint,
                "notes": notes,
            }
        )


def root_cause(cs: Cases) -> None:
    db = cs.db

    # E01: CH-112 faults in W3; the site rate dilutes it.
    b, p = db.outcome(C("CH-112"), week(2)), db.outcome(C("CH-112"), week(3))
    site_b, site_p = db.outcome(L("LOC-101"), week(2)), db.outcome(L("LOC-101"), week(3))
    others = {ch: (db.outcome(C(ch), week(2)), db.outcome(C(ch), week(3))) for ch in ("CH-111", "CH-113")}
    reasons = db.failure_reasons(C("CH-112"), week(3))
    assert all(held(rate_n(x), rate_n(y)) for x, y in others.values())
    assert abs(p["visits"] - b["visits"]) / b["visits"] < 0.2
    cs.add(
        "E01",
        "root_cause",
        cs.question(PERIOD_CHANGE, metric="visit success", at="at CH-112", direction="drop", p=wk(3), in_p=in_wk(3), b=wk(2)),
        f"Because CH-112 started faulting in {wk(3)}. Its visit success fell from {success(b)} in {wk(2, False)} "
        f"to {success(p)}, with about as many visits, so demand didn't change. "
        f"{fault_mechanism('CH-112', reasons.get('INVALID_STOP_REASON', 0), p['failed'], db.fault_codes(C('CH-112'), week(3)))}. "
        f"The problem is on CH-112 alone: CH-111 went from {pct(others['CH-111'][0]['rate'])} to {pct(others['CH-111'][1]['rate'])} "
        f"and CH-113 from {pct(others['CH-113'][0]['rate'])} to {pct(others['CH-113'][1]['rate'])}. LOC-101's site rate fell less, "
        f"from {pct(site_b['rate'])} to {pct(site_p['rate'])}, because the two working chargers dilute it, so the site rate understates "
        f"how badly CH-112 failed.",
        "Planted: fault 0.5 on CH-112 in W3. Misleading reading: the site rate, diluted by CH-111 and CH-113.",
    )

    # E02: CH-131 against CH-132 in W2.
    a, bb = db.outcome(C("CH-131"), week(2)), db.outcome(C("CH-132"), week(2))
    reasons = db.failure_reasons(C("CH-131"), week(2))
    shared = db.shared_drivers(C("CH-131"), C("CH-132"), week(2))
    prior = db.outcome(C("CH-131"), week(1))
    assert abs(a["visits"] - bb["visits"]) / bb["visits"] < 0.25 and shared > 0
    cs.add(
        "E02",
        "root_cause",
        cs.question(UNIT_AGAINST_UNIT, metric="visit success", at_a="at CH-131", at_b="at CH-132", a="CH-131", b="CH-132", p=wk(2), in_p=in_wk(2)),
        f"Because CH-131 was faulting in {wk(2)}, not because of demand or drivers. CH-131's visit success was {success(a)}, "
        f"against {success(bb)} on CH-132. {fault_mechanism('CH-131', reasons.get('INVALID_STOP_REASON', 0), a['failed'], db.fault_codes(C('CH-131'), week(2)))}. "
        f"The two chargers served the same kind of demand: both are at LOC-103, whose fleet drivers charge only there, they had "
        f"{a['visits']} and {bb['visits']} visits, and {shared} drivers used both that week. In {wk(1, False)} CH-131 succeeded on "
        f"{pct(prior['rate'])} of its visits, so the faults were new in {wk(2, False)}.",
        "Planted: fault 0.45 on CH-131 in W2 only. Misleading reading: demand or driver differences.",
    )

    # E03: both LOC-104 chargers offline Jan 27 to Jan 30.
    b, p = db.outcome(L("LOC-104"), week(3)), db.outcome(L("LOC-104"), week(4))
    outages = db.offline_outages(L("LOC-104"), week(4))
    dt_b, dt_p = db.downtime(L("LOC-104"), week(3)), db.downtime(L("LOC-104"), week(4))
    daily = db.daily_visits(L("LOC-104"), week(4))
    online_days = [W[4] + timedelta(days=i) for i in (0, 4, 5, 6)]
    online = sum(daily.get(x.date(), 0) for x in online_days)
    start, end = min(o[1] for o in outages), max(o[2] for o in outages)
    assert {o[0] for o in outages} == {"CH-141", "CH-142"}
    cs.add(
        "E03",
        "root_cause",
        cs.question(PERIOD_CHANGE, metric="visits", at="at LOC-104", direction="drop", p=wk(4), in_p=in_wk(4), b=wk(3)),
        f"Because both of LOC-104's chargers, CH-141 and CH-142, went offline, not because demand fell. Each "
        f"{last_heartbeat(start, end)} (OFFLINE, NoHeartbeat), and visits fell from "
        f"{b['visits']} in {wk(3, False)} to {p['visits']} in {wk(4, False)}. On the four days the chargers were online, "
        f"LOC-104 had {online / 4:.1f} visits a day, against {b['visits'] / 7:.1f} a day in {wk(3, False)}. Uptime fell from "
        f"{pct(dt_b['uptime'])} to {pct(dt_p['uptime'])}: {minutes_split(dt_p['down'], dt_p['offline'], dt_p['faulted'])}. "
        f"Drivers who came while the chargers were offline left no record, so demand on those days "
        f"can't be measured.",
        "Planted: CH-141 and CH-142 offline Tue Jan 27 00:00 to Fri Jan 30 00:00. Misleading reading: a demand drop.",
    )

    # E04: CH-162 offline all of Feb 11.
    feb10, feb11 = day("2026-02-10"), day("2026-02-11")
    b, p = db.downtime(L("LOC-106"), feb10), db.downtime(L("LOC-106"), feb11)
    ch161 = db.downtime(C("CH-161"), feb11)
    outages = db.offline_outages(C("CH-162"), feb11)
    assert len(outages) == 1 and p["offline"] > 10 * max(p["faulted"], 1)
    o = outages[0]
    cs.add(
        "E04",
        "root_cause",
        cs.question(PERIOD_CHANGE, metric="uptime", at="at LOC-106", direction="drop", p=d(feb11[0]), in_p=on_d(feb11[0]), b=d(feb10[0])),
        f"Because CH-162 went offline on {d(feb11[0])}, not because of a fault. CH-162 "
        f"{last_heartbeat(o[1], o[2], False)} (OFFLINE, NoHeartbeat). LOC-106's uptime fell from "
        f"{pct(b['uptime'])} on {d(feb10[0], False)} to {pct(p['uptime'])} on {d(feb11[0], False)}: "
        f"{minutes_split(p['down'], p['offline'], p['faulted'])}. CH-161 was up "
        f"{pct(ch161['uptime'])} of the day.",
        "Planted: CH-162 offline all of Feb 11. Misleading reading: a fault; it went offline.",
    )

    # E05: LOC-102 offline 17:00 to 21:00 every day of W5.
    ev_b, ev_p = db.visits(L("LOC-102"), week(4), (17, 21)), db.visits(L("LOC-102"), week(5), (17, 21))
    all_b, all_p = db.visits(L("LOC-102"), week(4)), db.visits(L("LOC-102"), week(5))
    outages = db.offline_outages(L("LOC-102"), week(5))
    assert len(outages) == 14 and counts_held(all_b - ev_b, all_p - ev_p)
    cs.add(
        "E05",
        "root_cause",
        cs.question(HOURS, metric="visits", h1="17:00", h2="21:00", at="at LOC-102", direction="drop", p=wk(5), in_p=in_wk(5), b=wk(4)),
        f"Because both of LOC-102's chargers, CH-121 and CH-122, went offline from about 17:00 to 21:00 every day of "
        f"{wk(5)} (OFFLINE, NoHeartbeat, 14 outages), not because evening demand fell. Visits ending between 17:00 and 21:00 "
        f"fell from {ev_b} in {wk(4, False)} to {ev_p}. Outside those hours visits were {all_b - ev_b}, then {all_p - ev_p}, "
        f"within normal week-to-week variation. "
        f"Drivers who came while the chargers were offline left no record, so evening demand in {wk(5, False)} can't be measured.",
        "Planted: CH-121 and CH-122 offline 17:00 to 21:00 every day of W5. Misleading reading: evening demand fell.",
    )

    # E06: CH-113 decommissioned Feb 9 08:00.
    b, p = db.outcome(L("LOC-101"), week(5)), db.outcome(L("LOC-101"), week(6))
    ports_b, ports_p = db.commissioned_ports(L("LOC-101"), W[5]), db.commissioned_ports(L("LOC-101"), datetime(2026, 2, 10))
    remaining = {ch: (db.visits(C(ch), week(5)), db.visits(C(ch), week(6))) for ch in ("CH-111", "CH-112")}
    assert held(rate_n(b), rate_n(p)) and (ports_b, ports_p) == (6, 4)
    cs.add(
        "E06",
        "root_cause",
        cs.question(PERIOD_CHANGE, metric="visits", at="at LOC-101", direction="drop", p=wk(6), in_p=in_wk(6), b=wk(5)),
        f"Because LOC-101 lost a charger: CH-113 was decommissioned on {d(datetime(2026, 2, 9))} at 08:00, which took the site "
        f"from {ports_b} commissioned ports to {ports_p}. Visits fell from {b['visits']} in {wk(5, False)} to {p['visits']} in "
        f"{wk(6, False)}. It isn't a demand or reliability problem: visit success held ({pct(b['rate'])}, then {pct(p['rate'])}), "
        f"and the remaining chargers were as busy as before (CH-111 {remaining['CH-111'][0]} then {remaining['CH-111'][1]} visits, "
        f"CH-112 {remaining['CH-112'][0]} then {remaining['CH-112'][1]}). LOC-101's ports are often busy, and a port serves one "
        f"driver at a time, so fewer ports means fewer visits.",
        "Planted: CH-113 decommissioned Mon Feb 9 08:00. Misleading reading: demand or reliability fell.",
    )

    # E07: LOC-105 opens Jan 26 with its own new drivers.
    b, p = db.active_drivers(NET, week(3)), db.active_drivers(NET, week(4))
    loc105 = db.active_drivers(L("LOC-105"), week(4))
    anon_b, anon_p = db.outcome(NET, week(3))["anonymous"], db.outcome(NET, week(4))["anonymous"]
    new105 = db.new_drivers(L("LOC-105"), week(4))
    rest_b = db.one(f"select count(distinct id_tag) from MARTS.fact_visits where id_tag is not null and location_id <> 'LOC-105' {db._time(week(3))}")
    rest_p = db.one(f"select count(distinct id_tag) from MARTS.fact_visits where id_tag is not null and location_id <> 'LOC-105' {db._time(week(4))}")
    assert new105 == loc105 and abs(rest_p - rest_b) / rest_b < 0.1
    cs.add(
        "E07",
        "root_cause",
        cs.question(PERIOD_CHANGE, metric="active drivers", at="across the network", direction="rise", p=wk(4), in_p=in_wk(4), b=wk(3)),
        f"Because a new location opened, not because more of the existing drivers came back. LOC-105 was commissioned on "
        f"{d(datetime(2026, 1, 26))} at 08:00 with CH-151 and CH-152. Active drivers across the network rose from {b} in "
        f"{wk(3, False)} to {p} in {wk(4, False)}, or from {b + anon_b} to {p + anon_p} counting each visit with no idTag as one "
        f"driver, an upper bound. LOC-105 had {loc105} drivers that week, all new, seen for the first time; "
        f"at the other locations active drivers went from {rest_b} to {rest_p}. The rise is new drivers at a new site.",
        "Planted: LOC-105 opens Jan 26 with 120 new idTags. Misleading reading: returning demand.",
    )

    # E08: half the LOC-103 fleet tokens Expired from Feb 16.
    b, p = db.outcome(L("LOC-103"), week(6)), db.outcome(L("LOC-103"), week(7))
    rej_b, rej_p = db.rejections(L("LOC-103"), week(6)), db.rejections(L("LOC-103"), week(7))
    att_b, att_p = db.attempt_outcomes(L("LOC-103"), week(6)), db.attempt_outcomes(L("LOC-103"), week(7))
    dt_b, dt_p = db.downtime(L("LOC-103"), week(6)), db.downtime(L("LOC-103"), week(7))
    assert rej_b["attempts"] == 0 and rej_p["statuses"] == "Expired"
    cs.add(
        "E08",
        "root_cause",
        cs.question(PERIOD_CHANGE, metric="visit success", at="at LOC-103", direction="drop", p=wk(7), in_p=in_wk(7), b=wk(6)),
        f"Because some fleet drivers' charging tokens stopped being accepted from {d(W[7])}, not because of the chargers. Visit "
        f"success at LOC-103 fell from {success(b)} in {wk(6, False)} to {success(p)} in {wk(7, False)}. {rej_p['attempts']} "
        f"attempts by {rej_p['drivers']} drivers had their token rejected as Expired (failure_reason AUTH_REJECTED, stop reason "
        f"DeAuthorized), against none the week before. The equipment didn't change: attempts stopped with reason Other went from "
        f"{att_b['stop_other']} to {att_p['stop_other']}, and uptime was {then(pct(dt_b['uptime']), pct(dt_p['uptime']))}."
        f"{anonymous_failures(db, L('LOC-103'), week(6), week(7))}",
        "Planted: the first 30 LOC-103 fleet idTags Expired from Mon Feb 16. Misleading reading: the chargers.",
    )

    # E09: LOC-106 arrivals halve in W3.
    b, p = db.outcome(L("LOC-106"), week(2)), db.outcome(L("LOC-106"), week(3))
    dt_b, dt_p = db.downtime(L("LOC-106"), week(2)), db.downtime(L("LOC-106"), week(3))
    assert held(rate_n(b), rate_n(p)) and abs(dt_p["uptime"] - dt_b["uptime"]) < 0.05
    cs.add(
        "E09",
        "root_cause",
        cs.question(PERIOD_CHANGE, metric="visits", at="at LOC-106", direction="drop", p=wk(3), in_p=in_wk(3), b=wk(2)),
        f"Because fewer drivers came, not because of a reliability problem. Visits at LOC-106 fell from {b['visits']} in "
        f"{wk(2, False)} to {p['visits']} in {wk(3)}, and active drivers from {b['drivers']} to {p['drivers']}. Reliability "
        f"held: visit success was {then(pct(b['rate']), pct(p['rate']))}, and uptime {then(pct(dt_b['uptime']), pct(dt_p['uptime']))}, "
        f"with the same two chargers. The data doesn't show why fewer drivers came.",
        "Planted: arrivals 5 to 2.5 per port per day in W3. Misleading reading: reliability.",
    )

    # E10: LOC-102 demand rises from W2.
    b, p = db.outcome(L("LOC-102"), week(1)), db.outcome(L("LOC-102"), week(2))
    ports_b, ports_p = db.commissioned_ports(L("LOC-102"), W[1]), db.commissioned_ports(L("LOC-102"), W[2])
    assert ports_b == ports_p == 4
    cs.add(
        "E10",
        "root_cause",
        cs.question(PERIOD_CHANGE, metric="visits", at="at LOC-102", direction="rise", p=wk(2), in_p=in_wk(2), b=wk(1)),
        f"Because more drivers came, not because of new equipment. Visits at LOC-102 rose from {b['visits']} in {wk(1)} to "
        f"{p['visits']} in {wk(2, False)}, and active drivers from {b['drivers']} to {p['drivers']}. The site had the same two "
        f"chargers, CH-121 and CH-122, and {ports_p} commissioned ports in both weeks. Visit success was "
        f"{then(pct(b['rate']), pct(p['rate']))}. The data doesn't show why more drivers came.",
        "Planted: arrivals 5 to 8 per port per day from W2. Misleading reading: new chargers.",
    )

    # E11: LOC-104 failed plug-ins with retries in W7.
    b, p = db.outcome(L("LOC-104"), week(6)), db.outcome(L("LOC-104"), week(7))
    att_p = db.attempt_outcomes(L("LOC-104"), week(7))
    att_b = db.attempt_outcomes(L("LOC-104"), week(6))
    assert held(rate_n(b), rate_n(p)) and att_p["no_transaction"] >= 0.8 * att_p["failed"]
    cs.add(
        "E11",
        "root_cause",
        cs.question(PERIOD_CHANGE, metric="the first-attempt success rate", at="at LOC-104", direction="drop", p=wk(7), in_p=in_wk(7), b=wk(6)),
        f"Because more plug-ins failed on the first try and drivers tried again, not because visits failed. The first-attempt "
        f"success rate at LOC-104 fell from {pct(b['first_rate'])} ({b['first_attempt']} of {b['visits']} visits) in {wk(6, False)} "
        f"to {pct(p['first_rate'])} ({p['first_attempt']} of {p['visits']}) in {wk(7)}, while troubled successes, visits that "
        f"succeeded after more than one attempt, rose from {b['troubled']} to {p['troubled']}. Visit success held, "
        f"{pct(b['rate'])} then {pct(p['rate'])}, because retries rescued most visits. Almost every failed attempt was a plug-in "
        f"that never started a transaction (failure_reason NO_TRANSACTION, no idTag): {att_b['no_transaction']} of "
        f"{att_b['failed']} in {wk(6, False)} and {att_p['no_transaction']} of {att_p['failed']} in {wk(7, False)}.",
        "Planted: failed plug-in 0.35 with retry 0.9 in W7. Misleading reading: visit success fell.",
    )

    # E12: CH-171 failed plug-ins without retries in W3.
    b, p = db.outcome(C("CH-171"), week(2)), db.outcome(C("CH-171"), week(3))
    reasons = db.failure_reasons(C("CH-171"), week(3))
    dt_b, dt_p = db.downtime(C("CH-171"), week(2)), db.downtime(C("CH-171"), week(3))
    assert reasons.get("NO_TRANSACTION", 0) >= 0.8 * p["failed"]
    retried = db.one(
        f"select count(*) from MARTS.fact_visits where not is_successful and charge_attempt_count > 1 "
        f"and {C('CH-171').visits_filter()} {db._time(week(3))}"
    )
    assert retried == 0
    n_plug = reasons.get("NO_TRANSACTION", 0)
    share = f"All {p['failed']}" if n_plug == p["failed"] else f"{n_plug} of the {p['failed']}"
    faults = (
        "CH-171 had no faulted downtime in either week"
        if dt_b["faulted"] == dt_p["faulted"] == 0
        else f"Faulted downtime on CH-171 was {then(num(dt_b['faulted']), num(dt_p['faulted']))} minutes"
    )
    cs.add(
        "E12",
        "root_cause",
        cs.question(PERIOD_CHANGE, metric="visit success", at="at CH-171", direction="drop", p=wk(3), in_p=in_wk(3), b=wk(2)),
        f"Because plug-ins at CH-171 failed to start and drivers left without retrying, not because of downtime. Visit "
        f"success fell from {success(b)} in {wk(2, False)} to {success(p)} in {wk(3)}. {share} failed visits were plug-ins that "
        f"never started a transaction (failure_reason NO_TRANSACTION), which leave no idTag and no error code, so these visits "
        f"can't be tied to drivers. {faults}, and its uptime was {then(pct(dt_b['uptime']), pct(dt_p['uptime']))}.",
        "Planted: failed plug-in 0.4, retry 0 on CH-171 in W3. Misleading reading: downtime; the charger stayed up.",
    )

    # E13: mix shift toward CH-133, which fails throughout.
    b, p = db.outcome(L("LOC-103"), week(3)), db.outcome(L("LOC-103"), week(4))
    per = {ch: (db.outcome(C(ch), week(3)), db.outcome(C(ch), week(4))) for ch in ("CH-131", "CH-132", "CH-133")}
    assert all(held(rate_n(x), rate_n(y)) for x, y in per.values())
    share_b = per["CH-133"][0]["visits"] / b["visits"]
    share_p = per["CH-133"][1]["visits"] / p["visits"]
    rates = "; ".join(f"{ch} {pct(x['rate'])} then {pct(y['rate'])}" for ch, (x, y) in per.items())
    mix_only = sum(per[ch][0]["rate"] * per[ch][1]["visits"] for ch in per) / p["visits"]
    assert (b["rate"] - mix_only) > 0.5 * (b["rate"] - p["rate"])
    cs.add(
        "E13",
        "root_cause",
        cs.question(PERIOD_CHANGE, metric="visit success", at="at LOC-103", direction="drop", p=wk(4), in_p=in_wk(4), b=wk(3)),
        f"Because more of LOC-103's visits went to CH-133, which fails often throughout, not because any charger got worse. "
        f"Visit success at LOC-103 fell from {success(b)} in {wk(3)} to {success(p)} in {wk(4, False)}. No charger's own rate "
        f"changed by more than chance on these numbers ({rates}). Visits at CH-131 and CH-132 fell, from "
        f"{per['CH-131'][0]['visits']} and {per['CH-132'][0]['visits']} to {per['CH-131'][1]['visits']} and "
        f"{per['CH-132'][1]['visits']}, while CH-133 had {per['CH-133'][0]['visits']}, then {per['CH-133'][1]['visits']}, so its "
        f"share of visits rose from {pct(share_b)} to {pct(share_p)}. At each charger's rate from {wk(3, False)}, the new mix "
        f"alone gives {pct(mix_only)}, so most of the drop comes from the change in mix.",
        "Planted: CH-133 fault 0.8 throughout; arrivals at CH-131 and CH-132 fall to 1.5 per port per day in W4. "
        "Misleading reading: a charger got worse.",
    )

    # E14: LOC-106 offline 06:00 to 10:00 every day of W8.
    m_b, m_p = db.visits(L("LOC-106"), week(7), (6, 10)), db.visits(L("LOC-106"), week(8), (6, 10))
    all_b, all_p = db.visits(L("LOC-106"), week(7)), db.visits(L("LOC-106"), week(8))
    outages = db.offline_outages(L("LOC-106"), week(8))
    assert len(outages) == 14 and counts_held(all_b - m_b, all_p - m_p)
    cs.add(
        "E14",
        "root_cause",
        cs.question(HOURS, metric="visits", h1="06:00", h2="10:00", at="at LOC-106", direction="drop", p=wk(8), in_p=in_wk(8), b=wk(7)),
        f"Because both of LOC-106's chargers, CH-161 and CH-162, went offline from about 06:00 to 10:00 every day of "
        f"{wk(8)} (OFFLINE, NoHeartbeat, 14 outages), not because morning demand fell. Visits ending between 06:00 and 10:00 "
        f"fell from {m_b} in {wk(7, False)} to {m_p}. Outside those hours visits were {all_b - m_b}, then {all_p - m_p}. Drivers "
        f"who came while the chargers were offline left no record, so morning demand in {wk(8, False)} can't be measured.",
        "Planted: CH-161 and CH-162 offline 06:00 to 10:00 every day of W8. Misleading reading: morning demand fell.",
    )

    # E15: CH-121 faults on Feb 19.
    feb18, feb19 = day("2026-02-18"), day("2026-02-19")
    b, p = db.outcome(L("LOC-102"), feb18), db.outcome(L("LOC-102"), feb19)
    c121, c122 = db.outcome(C("CH-121"), feb19), db.outcome(C("CH-122"), feb19)
    reasons = db.failure_reasons(C("CH-121"), feb19)
    rej = db.rejections(L("LOC-102"), feb19)
    assert rej["attempts"] == 0
    cs.add(
        "E15",
        "root_cause",
        cs.question(PERIOD_CHANGE, metric="visit success", at="at LOC-102", direction="drop", p=d(feb19[0]), in_p=on_d(feb19[0]), b=d(feb18[0])),
        f"Because CH-121 was faulting on {d(feb19[0])}, not because of drivers or their tokens. Visit success at LOC-102 fell "
        f"from {success(b)} on {d(feb18[0], False)} to {success(p)} on {d(feb19[0], False)}. CH-121 succeeded on "
        f"{c121['successful']} of its {c121['visits']} visits and CH-122 on {c122['successful']} of {c122['visits']}. "
        f"{fault_mechanism('CH-121', reasons.get('INVALID_STOP_REASON', 0), c121['failed'], db.fault_codes(C('CH-121'), feb19))}. "
        f"No token was rejected at LOC-102 that day. The counts are small, one day of visits.",
        "Planted: fault 0.7 on CH-121 on Feb 19. Misleading reading: the token or driver side.",
    )

    # E16: LOC-101 demand falls on Sat Jan 31.
    jan30, jan31 = day("2026-01-30"), day("2026-01-31")
    b, p = db.outcome(L("LOC-101"), jan30), db.outcome(L("LOC-101"), jan31)
    dt_b, dt_p = db.downtime(L("LOC-101"), jan30), db.downtime(L("LOC-101"), jan31)
    assert not db.offline_outages(L("LOC-101"), jan31)
    daily = db.daily_visits(L("LOC-101"), (W[1], datetime(2026, 2, 9)))
    typical = sum(v for k, v in daily.items() if k != jan31[0].date()) / (len(daily) - 1)
    other_saturdays = [v for k, v in daily.items() if k.weekday() == 5 and k != jan31[0].date()]
    assert other_saturdays and min(other_saturdays) > 0.8 * typical
    cs.add(
        "E16",
        "root_cause",
        cs.question(PERIOD_CHANGE, metric="visits", at="at LOC-101", direction="drop", p=d(jan31[0]), in_p=on_d(jan31[0]), b=d(jan30[0])),
        f"Because fewer drivers came on {d(jan31[0])}, not because of an outage or a reliability problem. Visits at LOC-101 fell "
        f"from {b['visits']} on {d(jan30[0], False)} to {p['visits']} on {d(jan31[0], False)}, and active drivers from "
        f"{b['drivers']} to {p['drivers']}. No charger went offline that day: uptime was {pct(dt_b['uptime'])}, then "
        f"{pct(dt_p['uptime'])}, and visit success {pct(b['rate'])}, then {pct(p['rate'])}. It isn't a weekend pattern. The data "
        f"doesn't show why fewer drivers came.",
        "Planted: arrivals 3 per port per day on Jan 31 (base 8). Misleading reading: an outage or reliability.",
    )

    # E17: LOC-106 against LOC-101 uptime in W5.
    a, bb = db.downtime(L("LOC-106"), week(5)), db.downtime(L("LOC-101"), week(5))
    outages = db.offline_outages(L("LOC-106"), week(5))
    c162 = db.downtime(C("CH-162"), week(5))
    assert {o[0] for o in outages} == {"CH-161"}
    o = outages[0]
    faults = (
        "LOC-101 had no downtime at all that week"
        if a["faulted"] == 0 and bb["down"] == 0
        else "Neither site had any faulted downtime that week"
        if a["faulted"] == bb["faulted"] == 0
        else f"Faulted downtime was {num(a['faulted'])} minutes at LOC-106 and {num(bb['faulted'])} at LOC-101"
    )
    cs.add(
        "E17",
        "root_cause",
        cs.question(UNIT_AGAINST_UNIT, metric="uptime", at_a="at LOC-106", at_b="at LOC-101", a="LOC-106", b="LOC-101", p=wk(5), in_p=in_wk(5)),
        f"Because one of LOC-106's chargers, CH-161, went offline, not because of faults. CH-161 "
        f"{last_heartbeat(o[1], o[2])} (OFFLINE, NoHeartbeat). In {wk(5, False)} LOC-106's uptime was "
        f"{pct(a['uptime'])}, against {pct(bb['uptime'])} at LOC-101; at LOC-106 "
        f"{minutes_split(a['down'], a['offline'], a['faulted'])}. {faults}. CH-162 was up {pct(c162['uptime'])} of the week.",
        "Planted: CH-161 offline Mon Feb 2 00:00 to Thu Feb 5 00:00. Misleading reading: faults.",
    )

    # E18: LOC-104 against LOC-102 in W1.
    a, bb = db.outcome(L("LOC-104"), week(1)), db.outcome(L("LOC-102"), week(1))
    reasons = db.failure_reasons(L("LOC-104"), week(1))
    shared = db.shared_drivers(L("LOC-104"), L("LOC-102"), week(1))
    cs.add(
        "E18",
        "root_cause",
        cs.question(UNIT_AGAINST_UNIT, metric="visit success", at_a="at LOC-104", at_b="at LOC-102", a="LOC-104", b="LOC-102", p=wk(1), in_p=in_wk(1)),
        f"Because both of LOC-104's chargers, CH-141 and CH-142, were faulting in {wk(1)}, not because of demand or drivers. "
        f"Visit success was {success(a)} at LOC-104, against {success(bb)} at LOC-102. "
        f"{fault_mechanism('LOC-104', reasons.get('INVALID_STOP_REASON', 0), a['failed'], db.fault_codes(L('LOC-104'), week(1)))}. "
        f"The two sites draw on the same pool of drivers ({shared} drivers charged at both that week) and had "
        f"{a['visits']} and {bb['visits']} visits.",
        "Planted: fault 0.4 on CH-141 and CH-142 in W1. Misleading reading: demand or drivers.",
    )

    # E19: CH-151 failed plug-ins in W6.
    a, bb = db.outcome(C("CH-151"), week(6)), db.outcome(C("CH-152"), week(6))
    reasons = db.failure_reasons(C("CH-151"), week(6))
    assert abs(a["visits"] - bb["visits"]) / bb["visits"] < 0.2
    cs.add(
        "E19",
        "root_cause",
        cs.question(
            UNIT_AGAINST_UNIT, metric="the number of successful visits", at_a="at CH-151", at_b="at CH-152", a="CH-151", b="CH-152", p=wk(6), in_p=in_wk(6)
        ),
        f"Because plug-ins at CH-151 often failed to start, not because fewer drivers chose it. In {wk(6)} CH-151 had "
        f"{a['visits']} visits and CH-152 {bb['visits']}, but only {a['successful']} of CH-151's succeeded, against "
        f"{bb['successful']} on CH-152. {reasons.get('NO_TRANSACTION', 0)} of CH-151's {a['failed']} failed visits never started a "
        f"transaction (failure_reason NO_TRANSACTION), which leaves no idTag, so those drivers can't be identified.",
        "Planted: failed plug-in 0.5, retry 0 on CH-151 in W6. Misleading reading: fewer drivers chose CH-151.",
    )

    # E20: CH-172 faults with retries in W6.
    a_b, a_p = db.attempt_outcomes(L("LOC-107"), week(5)), db.attempt_outcomes(L("LOC-107"), week(6))
    c_b, c_p = db.attempt_outcomes(C("CH-172"), week(5)), db.attempt_outcomes(C("CH-172"), week(6))
    b, p = db.outcome(L("LOC-107"), week(5)), db.outcome(L("LOC-107"), week(6))
    assert held(rate_n(b), rate_n(p))
    cs.add(
        "E20",
        "root_cause",
        cs.question(PERIOD_CHANGE, metric="the failed-attempt rate", at="at LOC-107", direction="rise", p=wk(6), in_p=in_wk(6), b=wk(5)),
        f"Because CH-172 started faulting and drivers retried, so more attempts failed but visits still succeeded. The share of "
        f"charge attempts that failed at LOC-107 rose from {pct(a_b['failed'] / a_b['attempts'])} ({a_b['failed']} of "
        f"{a_b['attempts']}) in {wk(5)} to {pct(a_p['failed'] / a_p['attempts'])} ({a_p['failed']} of {a_p['attempts']}) in "
        f"{wk(6, False)}, and attempts per visit from {b['attempts'] / b['visits']:.2f} to {p['attempts'] / p['visits']:.2f}. "
        f"CH-172 accounts for the rise: its failed attempts went from {c_b['failed']} to {c_p['failed']}, and "
        f"{c_p['stop_other']} of them stopped with reason Other after a fault (failure_reason INVALID_STOP_REASON). Visit "
        f"success held, {pct(b['rate'])} then {pct(p['rate'])}, and troubled successes rose from {b['troubled']} to "
        f"{p['troubled']}, because drivers retried and charged.",
        "Planted: fault 0.3 with retry 0.95 on CH-172 in W6. Misleading reading: visit success fell.",
    )

    # E21: 40% of LOC-105 tokens Blocked from Feb 23.
    b, p = db.outcome(L("LOC-105"), week(7)), db.outcome(L("LOC-105"), week(8))
    rej_b, rej_p = db.rejections(L("LOC-105"), week(7)), db.rejections(L("LOC-105"), week(8))
    att_b, att_p = db.attempt_outcomes(L("LOC-105"), week(7)), db.attempt_outcomes(L("LOC-105"), week(8))
    dt_b, dt_p = db.downtime(L("LOC-105"), week(7)), db.downtime(L("LOC-105"), week(8))
    assert rej_b["attempts"] == 0 and rej_p["statuses"] == "Blocked"
    cs.add(
        "E21",
        "root_cause",
        cs.question(PERIOD_CHANGE, metric="visit success", at="at LOC-105", direction="drop", p=wk(8), in_p=in_wk(8), b=wk(7)),
        f"Because some drivers' tokens were blocked from {d(W[8])}, not because of an equipment problem. Visit success at "
        f"LOC-105 fell from {success(b)} in {wk(7, False)} to {success(p)} in {wk(8, False)}. {rej_p['attempts']} attempts by "
        f"{rej_p['drivers']} drivers had their token rejected as Blocked (failure_reason AUTH_REJECTED, stop reason "
        f"DeAuthorized), against none the week before. The chargers didn't change: attempts stopped with reason Other went from "
        f"{att_b['stop_other']} to {att_p['stop_other']}, and uptime was {then(pct(dt_b['uptime']), pct(dt_p['uptime']))}."
        f"{anonymous_failures(db, L('LOC-105'), week(7), week(8))}",
        "Planted: the first 48 LOC-105 idTags Blocked from Mon Feb 23. Misleading reading: the chargers.",
    )

    # E22: CH-171 faults under heavy use in W8.
    b, p = db.downtime(C("CH-171"), week(7)), db.downtime(C("CH-171"), week(8))
    vb, vp = db.visits(C("CH-171"), week(7)), db.visits(C("CH-171"), week(8))
    att = db.attempt_outcomes(C("CH-171"), week(8))
    visits_p = db.outcome(C("CH-171"), week(8))
    started = att["attempts"] - att["no_transaction"]
    succeeded = (
        f"none of the {visits_p['visits']} visits succeeded"
        if visits_p["successful"] == 0
        else f"only {visits_p['successful']} of the {visits_p['visits']} visits succeeded"
    )
    assert p["offline"] == 0 and p["faulted"] > 0.9 * p["down"] and att["stop_other"] == started
    cs.add(
        "E22",
        "root_cause",
        cs.question(PERIOD_CHANGE, metric="uptime", at="at CH-171", direction="drop", p=wk(8), in_p=in_wk(8), b=wk(7)),
        f"Because CH-171's ports kept faulting under heavy use, not because it went offline. Uptime at CH-171 fell from "
        f"{pct(b['uptime'])} in {wk(7)} to {pct(p['uptime'])} in {wk(8, False)}. All {num(p['down'])} downtime minutes were "
        f"faulted, with {codes_text(db.fault_codes(C('CH-171'), week(8)))}, and none were offline: the charger kept sending "
        f"heartbeats. Visits rose from {vb} to {vp}, and every charge that started, {started} of them, stopped with reason Other "
        f"after a fault (failure_reason INVALID_STOP_REASON), so {succeeded}. With that many faulted charges, both connectors of a port were often faulted at once, so the port "
        f"counted as down.",
        "Planted: fault 1.0 and 20 arrivals per port per day on CH-171 in W8. Misleading reading: going offline.",
    )


def controls(cs: Cases) -> None:
    db = cs.db

    b, p = db.outcome(L("LOC-108"), week(3)), db.outcome(L("LOC-108"), week(4))
    assert held(rate_n(b), rate_n(p)) and not db.offline_outages(L("LOC-108"), (W[3], W[5]))
    cs.add(
        "N1",
        "no_change",
        PERIOD_CHANGE[2].format(metric="visit success", at="at LOC-108", p=wk(4), in_p=in_wk(4), b=wk(3)),
        f"No, not meaningfully. Visit success at LOC-108 was {success(b)} in {wk(3)} and {success(p)} in {wk(4, False)}, a "
        f"difference within what chance produces on these numbers. Nothing changed at the site: the same two chargers and four "
        f"ports, with {uptime_both(db, L('LOC-108'), week(3), week(4), 'in both weeks')}.",
        "Control, no change: LOC-108 has no episodes.",
    )

    pairs = [(W[2] + timedelta(days=i), W[2] + timedelta(days=i + 1)) for i in range(6)]
    for x, y in pairs:
        vx, vy = db.visits(L("LOC-101"), day(x.date().isoformat())), db.visits(L("LOC-101"), day(y.date().isoformat()))
        if abs(vy - vx) / vx < 0.10:
            break
    assert not db.offline_outages(L("LOC-101"), (x, y + timedelta(days=1)))
    counts = (
        f"No. LOC-101 had {vx} visits on both {d(x, False)} and {d(y)}."
        if vx == vy
        else f"No, not meaningfully. LOC-101 had {vx} visits on {d(x, False)} and {vy} on {d(y)}, a day-to-day difference within normal variation."
    )
    cs.add(
        "N2",
        "no_change",
        PERIOD_CHANGE[2].format(metric="visits", at="at LOC-101", p=d(y), in_p=on_d(y), b=d(x)),
        f"{counts} Nothing changed at the site: the same three chargers and six ports, with "
        f"{uptime_both(db, L('LOC-101'), day(x.date().isoformat()), day(y.date().isoformat()), 'on both days')}.",
        "Control, no change: the first adjacent day pair in W2 within 10%.",
    )

    b, p = db.downtime(L("LOC-106"), week(1)), db.downtime(L("LOC-106"), week(2))
    assert not db.offline_outages(L("LOC-106"), (W[1], W[3]))
    rest = (
        "there was no downtime at all in either week"
        if b["down"] == p["down"] == 0
        else f"the only downtime was short faults, {num(b['faulted'])} and {num(p['faulted'])} minutes"
    )
    cs.add(
        "N3",
        "no_change",
        PERIOD_CHANGE[2].format(metric="uptime", at="at LOC-106", p=wk(2), in_p=in_wk(2), b=wk(1)),
        f"No. Uptime at LOC-106 was {pct(b['uptime'])} in {wk(1)} and {pct(p['uptime'])} in {wk(2, False)}: {rest}.",
        "Control, no change: no outage in W1 or W2.",
    )

    b, p = db.visits(L("LOC-108"), week(8)), db.visits(L("LOC-108"), week(9))
    days9 = (DATA_END - W[9]).total_seconds() / 86400
    cs.add(
        "P1",
        "partial_period",
        f"Did visits at LOC-108 drop in {wk(9)}?",
        f"The data can't show a drop: the week is partial. The data ends on {d(DATA_END)} at 12:00, so {wk(9, False)} has "
        f"{days9:.1f} days. LOC-108 had {p} visits in it, against {b} in the full week of {d(W[8], False)}, which is {p / days9:.1f} a day "
        f"against {b / 7:.1f}. The lower count reflects the shorter period, not fewer drivers.",
        "Control, partial period: W9 has 2.5 days.",
    )

    b, p = db.outcome(L("LOC-103"), week(8)), db.outcome(L("LOC-103"), week(9))
    rej = db.rejections(L("LOC-103"), week(9))
    assert rej["attempts"] > 0 and rej["statuses"] == "Expired"
    assert all(db.rejections(L("LOC-103"), week(n))["attempts"] > 0 for n in (7, 8))
    cs.add(
        "P2",
        "partial_period",
        f"Did visit success at LOC-103 recover in {wk(9)}?",
        f"No, the data can't show a recovery: the week is partial and the cause continues. The data ends on {d(DATA_END)} at "
        f"12:00, so {wk(9, False)} has 2.5 days. Visit success was {success(p)}, against {success(b)} in {wk(8, False)}. "
        f"Fleet drivers' tokens were still being rejected as Expired (failure_reason AUTH_REJECTED, stop reason DeAuthorized): "
        f"{rej['attempts']} attempts by {rej['drivers']} drivers in those 2.5 days, as in every week since {d(W[7])}.",
        "Control, partial period: W9, and the fleet tokens are still expired.",
    )

    mar3, mar4 = datetime(2026, 3, 3), datetime(2026, 3, 4)
    full3 = db.visits(NET, day("2026-03-03"))
    noon3, noon4 = db.visits(NET, (mar3, mar3 + timedelta(hours=12))), db.visits(NET, (mar4, mar4 + timedelta(hours=12)))
    cs.add(
        "P3",
        "partial_period",
        f"Why were there fewer visits on {d(mar4)} than on {d(mar3)}?",
        f"Because the data ends on {d(mar4)} at 12:00, so that day covers only the morning, not because fewer drivers came. "
        f"The network had {full3} visits on {d(mar3, False)}, and {db.visits(NET, day('2026-03-04'))} on {d(mar4, False)}. "
        f"Counting only visits that ended before 12:00, the two days had {noon3} and {noon4}.",
        "Control, partial period: the data ends at 12:00 on Mar 4.",
    )

    b, p = db.outcome(L("LOC-108"), week(5)), db.outcome(L("LOC-108"), week(6))
    assert p["rate"] > 0.9 * b["rate"] and not db.offline_outages(L("LOC-108"), (W[5], W[7]))
    cs.add(
        "F1",
        "false_premise",
        PERIOD_CHANGE[0].format(metric="visit success", at="at LOC-108", direction="drop", p=wk(6), in_p=in_wk(6), b=wk(5)),
        f"It didn't drop. Visit success at LOC-108 was {success(b)} in {wk(5, False)} and {success(p)} in {wk(6, False)}. "
        f"Nothing changed at the site: the same two chargers, with {uptime_both(db, L('LOC-108'), week(5), week(6), 'in both weeks')}.",
        "Control, false premise: LOC-108 has no episodes.",
    )

    dt = db.downtime(C("CH-111"), week(3))
    assert not db.offline_outages(C("CH-111"), week(3))
    rest = "with no downtime at all" if dt["down"] == 0 else f"and its only downtime was {num(dt['faulted'])} minutes of short faults"
    cs.add(
        "F2",
        "false_premise",
        f"Why did CH-111 go offline in {wk(3)}?",
        f"It didn't. CH-111 kept sending heartbeats all week, and its uptime in {wk(3)} was {pct(dt['uptime'])}, {rest}.",
        "Control, false premise: CH-111 had no outage.",
    )

    assert db.commissioned_ports(L("LOC-104"), datetime(2026, 3, 4)) == 4
    assert not db.offline_outages(L("LOC-104"), (datetime(2026, 2, 1), datetime(2026, 3, 1)))
    outages = db.offline_outages(L("LOC-104"), (W[1], DATA_END))
    assert {o[0] for o in outages} == {"CH-141", "CH-142"} and len({(o[1], o[2]) for o in outages}) == 1
    o = outages[0]
    cs.add(
        "F3",
        "false_premise",
        "Why were LOC-104's chargers decommissioned in February 2026?",
        "They weren't. LOC-104's two chargers, CH-141 and CH-142, were commissioned on Jan 5, 2026 and are still in "
        "commission at the end of the data, on Mar 4, 2026, with 4 ports between them. Neither went offline in "
        f"February either: their only offline period began with the last heartbeat on {d(o[1], False)} at {hm(o[1])} and "
        f"ended on {d(o[2])} at {hm(o[2])}.",
        "Control, false premise: LOC-104's chargers were never decommissioned.",
    )

    b, p = db.active_drivers(L("LOC-108"), week(5)), db.active_drivers(L("LOC-108"), week(6))
    anon_b, anon_p = db.outcome(L("LOC-108"), week(5))["anonymous"], db.outcome(L("LOC-108"), week(6))["anonymous"]
    assert p > b and p + anon_p > b + anon_b
    cs.add(
        "F4",
        "false_premise",
        PERIOD_CHANGE[0].format(metric="active drivers", at="at LOC-108", direction="fall", p=wk(6), in_p=in_wk(6), b=wk(5)),
        f"They didn't fall; they rose, from {b} identified drivers in {wk(5, False)} to {p} in {wk(6, False)}, or from "
        f"{b + anon_b} to {p + anon_p} counting each visit with no idTag as one driver, an upper bound.",
        "Control, false premise: active drivers at LOC-108 rose in W6.",
    )


def lookups(cs: Cases) -> None:
    db = cs.db
    feb10 = datetime(2026, 2, 10)
    ports = db.commissioned_ports(L("LOC-101"), feb10)
    cs.add(
        "L1",
        "lookup",
        "How many ports were commissioned at LOC-101 on Feb 10, 2026?",
        f"{ports}. LOC-101 had three chargers with 2 ports each until CH-113 was decommissioned on Feb 9, 2026 at 08:00; "
        f"on Feb 10 CH-111 and CH-112 remained.",
        "Lookup, topology.",
    )
    cs.add(
        "L2",
        "lookup",
        "When was LOC-105 commissioned, and with which chargers?",
        "On Jan 26, 2026 at 08:00, with two chargers, CH-151 and CH-152, each with 2 ports.",
        "Lookup, topology.",
    )
    mar1 = datetime(2026, 3, 1)
    n = db.one(
        f"select count(*) from MARTS.dim_chargers where commissioned_ts <= '{mar1}' and (decommissioned_ts is null or decommissioned_ts > '{mar1}')"
    )
    cs.add(
        "L3",
        "lookup",
        "How many chargers were in commission on the network on Mar 1, 2026?",
        f"{n}, at eight locations. All 18 chargers were commissioned by Jan 26, 2026, and CH-113 at LOC-101 was "
        f"decommissioned on Feb 9, 2026.",
        "Lookup, topology.",
    )
    cs.add(
        "L4",
        "lookup",
        "Which chargers are at LOC-103, and how many ports does each have?",
        "Three chargers, CH-131, CH-132 and CH-133, with 2 ports each, 6 in all.",
        "Lookup, topology.",
    )
    o = db.outcome(L("LOC-102"), week(2))
    cs.add(
        "L5",
        "lookup",
        "What was LOC-102's visit success rate in the week of Jan 12, 2026?",
        f"{pct(o['rate'])}: {o['successful']} of its {o['visits']} visits succeeded, "
        + (
            f"all on the first attempt."
            if o["troubled"] == 0
            else f"{o['first_attempt']} on the first attempt and {o['troubled']} after more than one (troubled successes)."
        ),
        "Lookup, metric.",
    )
    january = (datetime(2026, 1, 1), datetime(2026, 2, 1))
    jan = db.downtime(NET, january)
    jan104 = db.downtime(L("LOC-104"), january)
    assert jan["offline"] == jan104["offline"] and jan["down"] == jan["offline"] + jan["faulted"]
    jan133 = db.downtime(C("CH-133"), january)["faulted"]
    assert jan133 > 0.5 * jan["faulted"]
    cs.add(
        "L6",
        "lookup",
        "What was network uptime in January 2026?",
        f"{pct(jan['uptime'])}: {num(jan['commissioned'] - jan['down'])} of {num(jan['commissioned'])} commissioned port-minutes "
        f"were up. The {num(jan['down'])} minutes down were {num(jan['offline'])} offline, all at LOC-104, whose two chargers "
        f"went offline from Jan 26 at 23:55 to Jan 30 at 00:00, and {num(jan['faulted'])} faulted, most of them ({num(jan133)}) "
        f"on CH-133 at LOC-103. "
        f"The data starts on Jan 5, 2026, so January covers Jan 5 to Jan 31.",
        "Lookup, metric.",
    )
    o = db.outcome(L("LOC-106"), week(7))
    cs.add(
        "L7",
        "lookup",
        "How many active drivers did LOC-106 have in the week of Feb 16, 2026?",
        f"{o['drivers']} identified drivers, plus {o['anonymous']} visits with no idTag. Counting each of those as one driver, "
        f"an upper bound, gives about {o['drivers'] + o['anonymous']} active drivers.",
        "Lookup, metric.",
    )
    o = db.outcome(L("LOC-104"), week(2))
    cs.add(
        "L8",
        "lookup",
        "What share of LOC-104's successful visits were troubled in the week of Jan 12, 2026?",
        f"{pct(o['troubled'] / o['successful'])}: {o['troubled']} of its {o['successful']} successful visits took more than one "
        f"attempt.",
        "Lookup, metric.",
    )


def main(path: str) -> None:
    cs = Cases(Data(path))
    root_cause(cs)
    controls(cs)
    lookups(cs)
    for case in cs.cases:
        print(json.dumps(case, ensure_ascii=False))
    print(f"{len(cs.cases)} cases", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1])
