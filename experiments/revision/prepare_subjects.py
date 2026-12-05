"""Prepare packed pre-fix Python snapshots and proxy labels for a revision subject list.

Same packing and labeling as experiments/full/prepare.py, for an arbitrary pinned dataset
and ID list. Runs where there is internet (locally or a login node), never on compute nodes.

    python -m experiments.revision.prepare_subjects confirm250 artifacts/revision-data/confirm250
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

from experiments.full.prepare import digest, extract_python
from experiments.revision.subjects import DATASET, load_subjects
from morph_fl.datasets.labels import patch_labels


def pack(row: dict, archive: Path, cache: Path) -> None:
    repo = cache / row["repo"].replace("/", "__")
    if not repo.exists():
        subprocess.run(["git", "init", "--bare", str(repo)], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(
        [
            "git",
            "-C",
            str(repo),
            "fetch",
            "-q",
            "--depth=1",
            "https://github.com/" + row["repo"] + ".git",
            row["base_commit"],
        ],
        check=True,
    )
    process = subprocess.Popen(
        ["git", "-C", str(repo), "archive", row["base_commit"]], stdout=subprocess.PIPE
    )
    partial = archive.with_suffix(".partial")
    try:
        with (
            tarfile.open(fileobj=process.stdout, mode="r|") as src,
            tarfile.open(partial, "w:gz") as dst,
        ):
            for member in src:
                if member.isfile() and member.name.endswith(".py"):
                    dst.addfile(member, src.extractfile(member))
        if process.wait() != 0:
            raise RuntimeError("git archive failed")
        partial.replace(archive)
    finally:
        if process.poll() is None:
            process.kill()


def main() -> int:
    name, out = sys.argv[1], Path(sys.argv[2])
    from datasets import load_dataset

    ids = load_subjects(name)
    wanted = set(ids)
    data = load_dataset(DATASET["id"], revision=DATASET["revision"], split="test")
    rows = {r["instance_id"]: r for r in data if r["instance_id"] in wanted}
    missing = wanted - set(rows)
    if missing:
        raise SystemExit(f"missing from dataset: {sorted(missing)[:5]}")
    archives = out / "archives"
    archives.mkdir(parents=True, exist_ok=True)
    cache = Path(tempfile.mkdtemp(prefix="morph-git-"))
    cases, labels = [], []
    try:
        for n, iid in enumerate(ids, 1):
            row = rows[iid]
            archive, receipt = archives / f"{iid}.tar.gz", archives / f"{iid}.json"
            if not (archive.exists() and receipt.exists()):
                pack(row, archive, cache)
                receipt.write_text(
                    json.dumps(dict(revision=row["base_commit"], sha256=digest(archive))) + "\n"
                )
            state = json.loads(receipt.read_text())
            if state["revision"] != row["base_commit"] or state["sha256"] != digest(archive):
                raise ValueError(f"cached archive differs for {iid}")
            cases.append(
                dict(
                    instance_id=iid,
                    repo=row["repo"],
                    revision=row["base_commit"],
                    archive=str(archive.resolve()),
                    archive_sha256=state["sha256"],
                    report=row["problem_statement"],
                )
            )
            label_cache = archives / f"{iid}.label.json"
            if not label_cache.exists():
                with tempfile.TemporaryDirectory(prefix="morph-label-") as tmp:
                    extract_python(archive, tmp)
                    label_cache.write_text(
                        json.dumps(
                            dict(
                                instance_id=iid,
                                revision=row["base_commit"],
                                **patch_labels(row["patch"], Path(tmp)),
                            )
                        )
                        + "\n"
                    )
            labels.append(json.loads(label_cache.read_text()))
            print(json.dumps(dict(prepared=n, total=len(ids), instance_id=iid)), flush=True)
    finally:
        shutil.rmtree(cache, ignore_errors=True)
    for fname, records in (("cases", cases), ("labels", labels)):
        (out / f"{fname}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records))
    (out / "manifest.json").write_text(
        json.dumps(
            dict(
                subjects=name,
                dataset=DATASET,
                cases=len(cases),
                source_scope="pre-fix regular Python files; no git history",
                labels="unreviewed patch-change proxy",
            ),
            indent=2,
        )
        + "\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
