"""Subject lists of the revision (W7).

pilot50     the 50 issues of the submitted study (experiments/pilot/results/pilot.json)
confirm250  untouched confirmation issues, selected below from the full SWE-bench test split
            before any of their labels, patches or outcomes are read
smoke       the first pilot issue

    python -m experiments.revision.subjects select   # writes subjects/confirm250.json once
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent / "subjects"
DATASET = dict(id="princeton-nlp/SWE-bench", revision="e48e2bd1e9fecd5bbd641e9414ac59da9f2e69f6")
SALT = "morph-jss-r1-confirm:"
COUNT = 250
ID = re.compile(r"\b([A-Za-z0-9_.-]+__[A-Za-z0-9_.-]+-\d+)\b")


def load_subjects(name: str) -> list[str]:
    if name in {"pilot50", "smoke"}:
        ids = json.loads((ROOT / "experiments/pilot/results/pilot.json").read_text())[
            "selected_ids"
        ]
        return ids[:1] if name == "smoke" else ids
    path = HERE / f"{name}.json"
    if not path.exists():
        raise FileNotFoundError(f"subject list {name} not selected yet ({path})")
    return json.loads(path.read_text())["ids"]


def touched_ids() -> dict[str, str]:
    """Every instance ID that appears in any earlier result, report or development artifact.

    Strict on purpose: an issue counts as touched if its ID occurs anywhere in experiments/,
    docs/ or artifacts/ (except this revision's own subject lists)."""
    found: dict[str, str] = {}
    roots = [ROOT / "experiments", ROOT / "docs", ROOT / "artifacts"]
    for base in roots:
        for path in base.rglob("*"):
            if (
                not path.is_file()
                or HERE in path.parents
                or path.suffix in {".gz", ".pyc", ".pdf", ".png", ".whl", ".bin"}
                or path.stat().st_size > 200_000_000
            ):
                continue
            try:
                text = path.read_text(errors="ignore")
            except OSError:
                continue
            for iid in ID.findall(text):
                found.setdefault(iid, str(path.relative_to(ROOT)))
    return found


def select(records: list[dict], excluded: set[str], count: int = COUNT) -> list[str]:
    """Repository round-robin in salted hash order; uses only IDs and repository names."""
    groups: dict[str, list[str]] = defaultdict(list)
    for r in records:
        if r["instance_id"] not in excluded:
            groups[r["repo"]].append(r["instance_id"])
    for ids in groups.values():
        ids.sort(key=lambda x: hashlib.sha256((SALT + x).encode()).hexdigest())
    chosen: list[str] = []
    while len(chosen) < count and any(groups.values()):
        for repo in sorted(groups):
            if groups[repo] and len(chosen) < count:
                chosen.append(groups[repo].pop(0))
    if len(chosen) != count:
        raise ValueError("not enough untouched issues")
    return chosen


def main() -> int:
    if sys.argv[1:] != ["select"]:
        print(__doc__)
        return 2
    target = HERE / "confirm250.json"
    if target.exists():
        raise SystemExit(f"{target} exists; the selection is frozen")
    from datasets import load_dataset

    data = load_dataset(DATASET["id"], revision=DATASET["revision"], split="test")
    records = [
        dict(instance_id=r["instance_id"], repo=r["repo"])
        for r in data.select_columns(["instance_id", "repo"])
    ]
    touched = touched_ids()
    ids = select(records, set(touched))
    HERE.mkdir(exist_ok=True)
    (HERE / "touched.json").write_text(json.dumps(dict(sorted(touched.items())), indent=1) + "\n")
    manifest = dict(
        name="confirm250",
        dataset=DATASET,
        split="test",
        universe=len(records),
        touched_excluded=len(set(touched) & {r["instance_id"] for r in records}),
        salt=SALT,
        rule="repository round-robin over sorted repo names, salted SHA-256 order within repo",
        note="Selected from IDs and repository names only; no label, patch or outcome was read.",
        ids=ids,
        ids_sha256=hashlib.sha256("\n".join(ids).encode()).hexdigest(),
    )
    target.write_text(json.dumps(manifest, indent=1) + "\n")
    print(json.dumps({k: v for k, v in manifest.items() if k != "ids"}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
