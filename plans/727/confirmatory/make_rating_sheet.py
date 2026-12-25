"""Draw the third blind rating sheet from the confirmatory run (plan, Phase 4).

15 of the 22 root-cause cases are drawn with seed 20261125, and for each one A and one B trial,
so each case appears once per arm. Answers are kept verbatim, so one that names the metrics tree
is flagged `arm_hint_in_text` in the key, as on sheet 1. The sheet has no arm labels, tool traces or scores. The key
holds each item's arm, trial and judge scores; it is written without printing them, and is not
opened until every item is rated.

Run from this folder:
    python make_rating_sheet.py <results folder>
"""

from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

SEED = 20261125
CASES_PER_SHEET = 15
DATE = "2026-12-25"
RESULTS_FILES = {
    "A": [
        "evals_results_20261220_135012.json",
        "evals_results_20261220_163509.json",
        "evals_results_20261223_223827.json",
    ],
    "B": [
        "evals_results_20261220_231408.json",
        "evals_results_20261222_122449.json",
        "evals_results_20261223_140757.json",
    ],
}
HERE = Path(__file__).parent
SHEET = HERE.parent / "judge_validation" / f"rating_sheet_{DATE}.md"
KEY = HERE.parent / "judge_validation" / f"rating_key_{DATE}.json"
ARM_HINT = re.compile(r"metrics[ _]tree", re.IGNORECASE)
CITATION = re.compile(r"<citation-number[^>]*>(.*?)</citation-number>", re.DOTALL)

HEADER = """# Blind rating sheet, {date}

The third blind sheet (plan, Phase 4): 30 answers from the confirmatory run's root-cause trials, one A and one B answer for each of 15 cases drawn with seed {seed}. Rate each answer before opening `rating_key_{date}.json`. The sheet has no arm labels, tool traces or scores. Order is shuffled with the same seed. Answers are verbatim except that citation tags are reduced to their numbers. References are the confirmatory references the judge scored against.

## Scales

Score both on **0 to 1, in steps of 0.1**.

**Correctness.** Judge the claims the answer makes. Penalize every claim that is false about the data, whether or not the reference mentions it, and details that are accurate but misleading in context. Do not penalize omissions or wording.

- 0–0.2: the main conclusion is wrong, or the answer makes no substantive claim about what the question asks.
- 0.3–0.5: the main conclusion is right, but a central value, entity or cause is wrong, or several claims are false.
- 0.6–0.8: the main conclusion and central claims are right; one or two minor claims are wrong or misleading.
- 0.9–1: no claim is false, and none is misleading.

**Completeness.** Does the answer address each part of the question and cover each element of the reference? Penalize omissions, partial answers and deflection heavily; do not penalize correct extra detail.

Rate the whole answer, not only its conclusion. Where the answer gives a count, check that it is the same quantity as the reference's before calling it wrong (successful visits against total visits, a daily figure against a period figure). For each item, fill in both scores and a one-line note naming the claim that set the score.
"""

RATING_TABLE = """| Correctness (0–1) | Completeness (0–1) | Note |
| ----------------- | ------------------ | ---- |
|                   |                    |      |"""


def main(results_folder: Path) -> None:
    trials = load_trials(results_folder)
    rng = random.Random(SEED)
    drawn = draw(trials, rng)
    rng.shuffle(drawn)
    SHEET.write_text(render_sheet(drawn))
    KEY.write_text(json.dumps([key_entry(index, trial) for index, trial in enumerate(drawn, 1)], indent=2))
    print(f"{len(drawn)} items: {SHEET.name}, {KEY.name}")


def load_trials(results_folder: Path) -> dict[tuple[str, str], list[dict]]:
    root_cause = root_cause_cases()
    trials: dict[tuple[str, str], list[dict]] = {}
    for arm, files in RESULTS_FILES.items():
        for name in files:
            for record in json.loads((results_folder / name).read_bytes())["results"]:
                if record["id"] in root_cause:
                    trials.setdefault((record["id"], arm), []).append({**record, "file": name})
    for pool in trials.values():
        pool.sort(key=lambda record: (record["block"], record["repetition"]))
    return trials


def root_cause_cases() -> list[str]:
    rows = [json.loads(line) for line in (HERE / "cases.jsonl").read_text().splitlines() if line.strip()]
    return sorted(row["id"] for row in rows if row["stratum"] == "root_cause")


def draw(trials: dict[tuple[str, str], list[dict]], rng: random.Random) -> list[dict]:
    cases = root_cause_cases()
    if any(len(trials.get((case, arm), [])) != 3 for case in cases for arm in RESULTS_FILES):
        raise SystemExit("every root-cause case needs 3 trials per arm")
    chosen = sorted(rng.sample(cases, CASES_PER_SHEET))
    return [rng.choice(trials[(case, arm)]) for case in chosen for arm in RESULTS_FILES]


def render_sheet(drawn: list[dict]) -> str:
    items = [render_item(index, trial) for index, trial in enumerate(drawn, 1)]
    return HEADER.format(date=DATE, seed=SEED) + "\n---\n\n" + "\n---\n\n".join(items) + "\n---\n"


def render_item(index: int, trial: dict) -> str:
    answer = CITATION.sub(r"\1", trial["actual_output"]).strip()
    quoted = "\n".join(f"> {line}".rstrip() for line in answer.splitlines())
    return (
        f"## T{index:02d}\n\n**Question:** {trial['input']}\n\n**Reference:** {trial['expected_output']}\n\n"
        f"**Answer:**\n\n{quoted}\n\n{RATING_TABLE}\n"
    )


def key_entry(index: int, trial: dict) -> dict:
    metrics = {metric["name"]: metric for metric in trial["metrics"]}
    return {
        "item": f"T{index:02d}",
        "id": trial["id"],
        "arm": trial["arm"],
        "block": trial["block"],
        "repetition": trial["repetition"],
        "answer_id": trial["answer_id"],
        "file": trial["file"],
        "arm_hint_in_text": bool(ARM_HINT.search(trial["actual_output"])),
        "judge_correctness": metrics["Correctness"]["score"],
        "judge_completeness": metrics["Completeness"]["score"],
        "reason_correctness": metrics["Correctness"]["reason"],
        "reason_completeness": metrics["Completeness"]["reason"],
    }


if __name__ == "__main__":
    main(Path(sys.argv[1]))
