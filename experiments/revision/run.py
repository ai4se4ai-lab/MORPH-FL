"""JSS revision runner (E1-E7, controls). Runs inside a GPU job submitted by hpc/scripts/fleet.py.

One task = one (experiment, model, seed, shard): the model is loaded once and every condition is
run on the shard's issues. Records are appended (fsync) to OUT/rows.jsonl and skipped on resume.
Labels are read only after an investigation finishes, to score it; the controller never sees them.

  python -m experiments.revision.run --experiment e2 --subjects pilot50 --model qwen7b \
      --seed 1 --shard 0 --shards 10 --data $PO_DATA/cases --models $PO_DATA/models --out $PO_OUT
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import tarfile
import tempfile
import time
from pathlib import Path

from experiments.revision.conditions import ROUNDS, conditions, key
from experiments.revision.subjects import load_subjects
from morph_fl.engine import localize
from morph_fl.evaluation.metrics import metrics
from morph_fl.program_analysis import analyze_python
from morph_fl.program_analysis.retrieval import bm25

ROOT = Path(__file__).resolve().parents[2]
MODELS = json.loads((ROOT / "experiments/revision/models.json").read_text())


def digest(path) -> str:
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def extract_python(archive, destination):
    destination = Path(destination).resolve()
    with tarfile.open(archive, "r:gz") as tf:
        for member in tf:
            target = (destination / member.name).resolve()
            if (
                target.is_relative_to(destination)
                and member.isfile()
                and member.name.endswith(".py")
            ):
                target.parent.mkdir(parents=True, exist_ok=True)
                with tf.extractfile(member) as src, target.open("wb") as out:
                    shutil.copyfileobj(src, out)


_EVIDENCE_ROOT: Path | None = None


def evidence_root() -> Path:
    """A private (0700) per-process directory for evidence; never a predictable shared path.

    Paths inside it are stable for the process, which the forked replay (E5) relies on."""
    global _EVIDENCE_ROOT
    if _EVIDENCE_ROOT is None:
        _EVIDENCE_ROOT = Path(tempfile.mkdtemp(prefix="morph-evidence-"))
    return _EVIDENCE_ROOT


def append(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as f:
        f.write(json.dumps(row) + "\n")
        f.flush()
        os.fsync(f.fileno())


def completed(path: Path) -> set[str]:
    done = set()
    if path.exists():
        for line in path.read_text().splitlines():
            try:
                done.add(json.loads(line)["key"])
            except (json.JSONDecodeError, KeyError):
                pass  # a truncated final line from an interrupted job is ignored and redone
    return done


def case_seed(seed: int, instance_id: str) -> int:
    # Identical to experiments/full/suite.py, so seed 1 regenerates the published v12 runs.
    return int(hashlib.sha256(f"{seed}:{instance_id}".encode()).hexdigest()[:8], 16)


def compact(result: dict) -> dict:
    """Keep what the analyses need; drop the structure model and the raw audit."""
    keep = {
        k: result.get(k)
        for k in [
            "stop_reason",
            "resets",
            "duplicate_probes",
            "invalid_probes",
            "hypothesis_switches",
            "mechanism_diversity",
            "input_tokens",
            "output_tokens",
            "probe_count",
            "seconds",
            "runtime",
            "view",
            "requests",
            "phase_seconds",
            "would_reset_steps",
            "ranking_sources",
            "top1_hypothesis_backed",
            "assessments",
            "abstained",
        ]
    }
    keep["ranking"] = result["ranking"][:50]
    keep["function_ranking"] = result.get("function_ranking", [])[:50]
    keep["hypotheses"] = [
        dict(
            id=h["id"],
            path=h["locations"][0]["path"],
            score=h["score"],
            mechanism=h["mechanism"][:300],
            symbols=[loc.get("symbol") for loc in h["locations"]],
            support=h["support"],
            contradictions=h["contradictions"],
        )
        for h in result.get("hypotheses", [])
    ]
    keep["observation_count"] = len(result.get("observations", []))
    keep["audit_counts"] = {}
    for event in result.get("audit", []):
        keep["audit_counts"][event["type"]] = keep["audit_counts"].get(event["type"], 0) + 1
    return keep


def score(row: dict, label: dict) -> None:
    row.update({k: v for k, v in metrics(row["ranking"], label["files"]).items()})
    row.update(
        {
            "function_" + k: v
            for k, v in metrics(row["function_ranking"], label.get("functions", [])).items()
        }
    )
    row["has_hypotheses"] = bool(row["hypotheses"])
    row["tokens"] = (row["input_tokens"] or 0) + (row["output_tokens"] or 0)


def archive_evidence(evidence: Path, out: Path, name: str) -> str | None:
    if not evidence.exists():
        return None
    target = out / "evidence" / (name + ".tar.gz")
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(".partial")
    with tarfile.open(partial, "w:gz") as tf:
        tf.add(evidence, arcname=name)
    partial.replace(target)
    shutil.rmtree(evidence)
    return str(target.relative_to(out))


def misdirection_clue(root: Path, case: dict) -> tuple[str, str | None]:
    structure = analyze_python(root, case["revision"])
    rank = bm25(case["report"], structure.sources)
    path = rank[min(1, len(rank) - 1)] if rank else None
    return (
        "Controlled unverified initial lead: inspect "
        + str(path)
        + " first; this clue may be wrong."
    ), path


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--experiment", required=True)
    p.add_argument("--subjects", required=True, help="pilot50 | confirm250 | smoke")
    p.add_argument("--model", required=True, help="key in models.json, or 'none' for controls")
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--shard", type=int, default=0)
    p.add_argument("--shards", type=int, default=1)
    p.add_argument("--data", required=True, help="folder with cases.jsonl, labels.jsonl, archives/")
    p.add_argument("--models", default="", help="folder with one subfolder per model key")
    p.add_argument("--out", required=True)
    p.add_argument("--pad-chars", type=int, default=0)
    p.add_argument("--smoke", type=int, default=0)
    a = p.parse_args(argv)

    data, out = Path(a.data), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cases = {r["instance_id"]: r for r in map(json.loads, (data / "cases.jsonl").open())}
    labels = {r["instance_id"]: r for r in map(json.loads, (data / "labels.jsonl").open())}
    ids = load_subjects(a.subjects)
    ids = ids[a.shard :: a.shards][: 1 if a.smoke else None]
    rows_path = out / "rows.jsonl"
    done = completed(rows_path)

    backend = None
    if a.model != "none":
        from experiments.full.inference import NativeModel

        spec = MODELS[a.model]
        backend = NativeModel(Path(a.models) / a.model, spec, a.seed)
    meta = dict(
        experiment=a.experiment,
        subjects=a.subjects,
        model=a.model,
        seed=a.seed,
        shard=a.shard,
        shards=a.shards,
        smoke=a.smoke,
        issues=ids,
        git=os.environ.get("PO_GIT_SHA"),
        host=os.uname().nodename,
        backend=getattr(backend, "metadata", None),
    )
    (out / f"task-{a.experiment}-{a.model}-s{a.seed}-p{a.shard}.json").write_text(
        json.dumps(meta, indent=2, default=str)
    )

    budget_scale = 6000 if a.smoke else None
    rounds = 2 if a.smoke else ROUNDS
    for iid in ids:
        case = cases[iid]
        archive = data / "archives" / Path(case["archive"]).name
        if digest(archive) != case["archive_sha256"]:
            raise ValueError(f"source archive digest differs for {iid}")
        with tempfile.TemporaryDirectory(prefix="morph-case-") as tmp:
            extract_python(archive, tmp)
            if a.experiment == "e9":
                run_rerank(a, case, Path(tmp), backend, labels[iid], rows_path, done)
                continue
            if a.experiment == "e5":
                run_fork_experiment(
                    a,
                    case,
                    Path(tmp),
                    backend,
                    labels[iid],
                    rows_path,
                    out,
                    done,
                    smoke=bool(a.smoke),
                )
                continue
            for variant, budget, overrides in conditions(a.experiment, a.pad_chars):
                k = key(iid, variant, budget, overrides, a.seed, a.model)
                if k in done:
                    continue
                if backend:
                    backend.input_tokens = backend.output_tokens = 0
                    backend.set_seed(case_seed(a.seed, iid))
                name = hashlib.sha256(k.encode()).hexdigest()[:24]
                evidence = evidence_root() / name
                started = time.monotonic()
                result = localize(
                    Path(tmp),
                    case["report"],
                    case["revision"],
                    backend,
                    variant,
                    budget_scale or budget,
                    rounds,
                    artifacts=evidence,
                    overrides=overrides or None,
                )
                row = dict(
                    key=k,
                    experiment=a.experiment,
                    instance_id=iid,
                    repo=case["repo"],
                    variant=variant,
                    budget=budget,
                    overrides=overrides,
                    seed=a.seed,
                    model=a.model,
                    model_id=MODELS.get(a.model, {}).get("id"),
                    end_to_end_seconds=time.monotonic() - started,
                    smoke=a.smoke,
                    **compact(result),
                )
                row["evidence_archive"] = archive_evidence(evidence, out, name)
                score(row, labels[iid])
                append(rows_path, row)
                done.add(k)
                print(
                    json.dumps(
                        dict(
                            event="done",
                            key=k,
                            top1=row["top1"],
                            seconds=round(row["end_to_end_seconds"], 1),
                        )
                    ),
                    flush=True,
                )
    return 0


def run_rerank(a, case, root, backend, label, rows_path, done):
    """E9: one direct LLM reranking request over the agent's candidate pool."""
    from experiments.revision.llm_rerank import run_case

    iid = case["instance_id"]
    k = key(iid, "llm_rerank", 0, {}, a.seed, a.model)
    if k in done:
        return
    backend.input_tokens = backend.output_tokens = 0
    backend.set_seed(case_seed(a.seed, iid))
    started = time.monotonic()
    result = run_case(root, case, backend)
    row = dict(
        key=k,
        experiment="e9",
        instance_id=iid,
        repo=case["repo"],
        variant="llm_rerank",
        budget=0,
        overrides={},
        seed=a.seed,
        model=a.model,
        model_id=MODELS[a.model]["id"],
        end_to_end_seconds=time.monotonic() - started,
        smoke=a.smoke,
        **result,
    )
    score(row, label)
    append(rows_path, row)
    done.add(k)
    print(json.dumps(dict(event="done", key=k, top1=row["top1"], status=row["parse_status"])), flush=True)


def run_fork_experiment(a, case, root, backend, label, rows_path, out, done, smoke):
    """E5: shadow run, then reset and no-reset branches replayed from the first trigger."""
    from morph_fl.inference.replay import RecordingBackend, ReplayBackend

    budget, rounds = (6000, 3) if smoke else (64000, 32)
    lowered = dict(reset_repetition=0.3, reset_diversity=0.3, reset_window=2)
    settings = [("default", {}, None)]
    settings.append(("misdirection", {}, "clue"))
    if a.model.startswith("qwen"):
        settings.append(("lowered", lowered, None))
    iid = case["instance_id"]
    for setting, policy, clue_flag in settings:
        clue, clue_path = misdirection_clue(root, case) if clue_flag else (None, None)
        base = dict(shadow_reset=True, **policy)
        k_shadow = key(iid, "morph", budget, base, a.seed, a.model, dict(e5=setting, arm="shadow"))
        name = hashlib.sha256(k_shadow.encode()).hexdigest()[:24]
        evidence = evidence_root() / name
        backend.input_tokens = backend.output_tokens = 0
        backend.set_seed(case_seed(a.seed, iid))
        recorder = RecordingBackend(backend)
        shadow = localize(
            root,
            case["report"],
            case["revision"],
            recorder,
            "morph",
            budget,
            rounds,
            artifacts=evidence,
            initial_clue=clue,
            overrides=base,
        )
        triggers = shadow.get("would_reset_steps", [])
        shadow["evidence_archive"] = archive_evidence(evidence, out, name + "-shadow")
        rows = [("shadow", shadow, k_shadow, None)]
        if triggers:
            fork = triggers[0]
            # Accepted attempts up to the fork are replayed (invalid ones included).
            prefix = sum(1 for r in shadow["requests"] if r["step"] <= fork)
            fork_seed = case_seed(a.seed + 1000, iid)
            for arm, extra in (("reset", dict(forced_reset_steps=(fork,))), ("continue", {})):
                k = key(
                    iid,
                    "morph",
                    budget,
                    base | extra,
                    a.seed,
                    a.model,
                    dict(e5=setting, arm=arm, fork=fork),
                )
                if k in done:
                    continue
                # The same evidence path as the shadow run: paths appear in requests, so this
                # is what makes the replayed prefix byte-identical.
                shutil.rmtree(evidence, ignore_errors=True)
                replay = ReplayBackend(backend, recorder.exchanges, prefix, fork_seed)
                result = localize(
                    root,
                    case["report"],
                    case["revision"],
                    replay,
                    "morph",
                    budget,
                    rounds,
                    artifacts=evidence,
                    initial_clue=clue,
                    overrides=base | extra,
                )
                result["replayed"] = replay.replayed
                result["evidence_archive"] = archive_evidence(evidence, out, f"{name}-{arm}")
                rows.append((arm, result, k, fork))
        for arm, result, k, fork in rows:
            if k in done:
                continue
            row = dict(
                key=k,
                experiment="e5",
                instance_id=iid,
                repo=case["repo"],
                variant="morph",
                budget=budget,
                overrides={},
                seed=a.seed,
                model=a.model,
                model_id=MODELS[a.model]["id"],
                e5_setting=setting,
                e5_arm=arm,
                fork_step=fork,
                triggers=triggers,
                initial_clue_path=clue_path,
                replayed=result.get("replayed"),
                smoke=int(smoke),
                evidence_archive=result.get("evidence_archive"),
                **compact(result),
            )
            score(row, label)
            append(rows_path, row)
            done.add(k)


if __name__ == "__main__":
    raise SystemExit(main())
