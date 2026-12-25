"""Make the re-rating copy of sheet 1 (retrospective 2026-11-24, "Re-rate after two weeks").

The same 20 answers and references, reshuffled with a new seed, renamed V01 to V20 and with the
first pass's scores and notes removed. The key maps each V item to its R item and holds no scores.
Compare the two passes only after every V item is rated.

Run from this folder:
    python reshuffle_sheet.py
"""

from __future__ import annotations

import json
import random
import re
from pathlib import Path

SEED = 20261225
DATE = "2026-12-25"
HERE = Path(__file__).parent
SOURCE = HERE / "rating_sheet_2026-11-23.md"
SHEET = HERE / f"rerating_sheet_{DATE}.md"
KEY = HERE / f"rerating_key_{DATE}.json"
ITEM_HEADING = re.compile(r"^## (R\d{2})\n", re.MULTILINE)
RATING_TABLE = re.compile(r"\n\| Correctness \(0–10\).*\Z", re.DOTALL)

HEADER = """# Re-rating sheet, {date}

The second pass on sheet 1 (`rating_sheet_2026-11-23.md`), for intra-rater reliability. The same 20 answers and short references, reshuffled (seed {seed}) and renamed, with the first pass's scores removed. Rate every item without looking at sheet 1 or its key; `rerating_key_{date}.json` maps the items back. The sheet has no arm labels or tool traces. Answers are verbatim except that citation tags are reduced to their numbers.

"""

BLANK_TABLE = """| Correctness (0–10) | Completeness (0–10) | Note |
| ------------------ | ------------------- | ---- |
|                    |                     |      |"""


def main() -> None:
    scales, items = split_sheet(SOURCE.read_text())
    order = list(items)
    random.Random(SEED).shuffle(order)
    renamed = {source: f"V{index:02d}" for index, source in enumerate(order, 1)}
    body = "\n---\n\n".join(render_item(renamed[source], items[source]) for source in order)
    SHEET.write_text(HEADER.format(date=DATE, seed=SEED) + scales + "\n---\n\n" + body + "\n---\n")
    KEY.write_text(json.dumps([{"item": renamed[source], "sheet_1_item": source} for source in order], indent=2))
    print(f"{len(order)} items: {SHEET.name}, {KEY.name}")


def split_sheet(text: str) -> tuple[str, dict[str, str]]:
    scales_start = text.index("## Scales")
    parts = ITEM_HEADING.split(text[scales_start:])
    scales = parts[0].rstrip().removesuffix("---").rstrip() + "\n"
    items = {parts[index]: parts[index + 1] for index in range(1, len(parts), 2)}
    return scales, items


def render_item(name: str, content: str) -> str:
    content = content.rstrip().removesuffix("---").rstrip()
    return f"## {name}\n" + RATING_TABLE.sub("", content).rstrip() + "\n\n" + BLANK_TABLE + "\n"


if __name__ == "__main__":
    main()
