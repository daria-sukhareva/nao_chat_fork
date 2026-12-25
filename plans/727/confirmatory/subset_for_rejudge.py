"""Copy each results file's trials with a failed judgment into a file `nao evals rejudge` can read.

`nao evals rejudge` rescores every answer in a file, and section 6 rejudges only the failed ones
(run log, deviation 4). Each copy keeps the source's run, config and provenance, adds the source
file's name and sha256, and holds only the trials whose `error_type` is `metric_error`. Answers keep
their `answer_id`, so each rejudgment maps back to its trial. The source files are not changed.

Run in the results folder:
    python subset_for_rejudge.py evals_results_20261220_031233.json ...
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

FAILED_JUDGMENT = "metric_error"


def main(paths: list[str]) -> None:
    for path in map(Path, paths):
        target = write_subset(path)
        if target:
            print(f"{path.name}: {target.name}")


def write_subset(source: Path) -> Path | None:
    content = source.read_bytes()
    data = json.loads(content)
    failed = [record for record in data["results"] if record.get("error_type") == FAILED_JUDGMENT]
    if not failed:
        return None
    subset = {
        **data,
        "results": failed,
        "subset_of": {"path": source.name, "sha256": hashlib.sha256(content).hexdigest(), "rule": FAILED_JUDGMENT},
    }
    target = source.with_name(source.name.replace("evals_results_", "rejudge_input_"))
    target.write_text(json.dumps(subset, indent=2))
    return target


if __name__ == "__main__":
    main(sys.argv[1:])
