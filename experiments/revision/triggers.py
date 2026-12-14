"""Reset triggers of the forked experiment E5 by kind, and the misleading clue (no new LLM run).

    python -m experiments.revision.triggers [--out docs/JSS/revision/triggers]

For every shadow run that was forked, the audit log gives the monitor's decision at the fork
step. The trigger is classified by what held at that moment:

* repetition: at least half of the window's probes repeated executed checks;
* no hypotheses: repetition did not hold and the pool held no live hypothesis;
* one hypothesis: repetition did not hold and the pool held one live hypothesis (the diversity
  condition then holds by definition);
* similar hypotheses: repetition did not hold and two or more live hypotheses had low diversity.

For each kind it counts the forks and the branch pairs in which only the reset or only the
continue branch ranks a patch file first. For the misleading-clue setting it checks whether the
clue file (the BM25 rank-2 file) is itself a patch file, how often an investigation proposed a
hypothesis in it, and how often a run ranked it first.
"""

from __future__ import annotations

import argparse
import json
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

from experiments.revision.analyze import EXCLUDED
from experiments.revision.replay import table, write

ROOT = Path(__file__).resolve().parents[2]
FETCHED = ROOT / "hpc/fetched"
LABELS = ROOT / "artifacts/revision-data/pilot50/labels.jsonl"
OUT = ROOT / "docs/JSS/revision/triggers"
MODELS = {"qwen7b": "Qwen", "deepseek7b": "DeepSeek"}
SETTINGS = {"default": "Default", "misdirection": "Misleading clue", "lowered": "Lowered thresholds"}


def rows() -> list[tuple[Path, dict]]:
    seen: dict[str, tuple[Path, dict]] = {}
    for f in sorted(FETCHED.glob("*/runs/*e5*/tasks/*/out/rows.jsonl")):
        if "smoke" in str(f) or "probe" in str(f):
            continue
        for line in f.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if r.get("smoke") or r["instance_id"] in EXCLUDED:
                    continue
                seen.setdefault(json.dumps(r["key"]) + r["e5_arm"], (f, r))
    return list(seen.values())


def events(path: Path, row: dict) -> list[dict]:
    with tarfile.open(path.parent / row["evidence_archive"]) as t:
        audit = next(n for n in t.getnames() if n.endswith("audit.jsonl"))
        return [json.loads(line)["event"] for line in t.extractfile(audit)]


def trigger_kind(evs: list[dict], step: int) -> tuple[str, int]:
    live: set[str] = set()
    for e in evs:
        t = e.get("type")
        if t == "hypothesis":
            live.add(e["hypothesis"]["id"])
        elif t == "reset":
            live = {i for ids in (e.get("retained") or {}).values() for i in ids}
        elif t == "reset_decision" and e.get("step") == step:
            if e.get("repetition", 0) >= 0.5:
                return "repetition", len(live)
            n = len(live)
            return ("no hypotheses" if n == 0 else "one hypothesis" if n == 1 else
                    "similar hypotheses"), n
    return "unknown", len(live)


def proposed_paths(evs: list[dict]) -> set[str]:
    out = set()
    for e in evs:
        if e.get("type") == "hypothesis":
            h = e["hypothesis"]
            out.add(h.get("path") or (h.get("locations") or [{}])[0].get("path"))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    targets = {}
    for line in LABELS.read_text().splitlines():
        x = json.loads(line)
        targets[x["instance_id"]] = set(x["files"])
    data = rows()
    shadows = {}
    branches = defaultdict(dict)
    for path, r in data:
        k = (r["model"], r["e5_setting"], r["instance_id"], r["seed"])
        if r["e5_arm"] == "shadow":
            shadows[k] = (path, r)
        else:
            branches[k][r["e5_arm"]] = (path, r)
    kinds = []
    for k, arms in sorted(branches.items()):
        if "reset" not in arms or "continue" not in arms or k not in shadows:
            continue
        spath, srow = shadows[k]
        step = arms["reset"][1]["fork_step"]
        kind, live = trigger_kind(events(spath, srow), step)
        rr, cr = arms["reset"][1], arms["continue"][1]
        kinds.append(dict(model=k[0], setting=k[1], kind=kind, live=live,
                          reset_only=int(rr["top1"] and not cr["top1"]),
                          continue_only=int(cr["top1"] and not rr["top1"])))
    md = ["# E5 reset triggers by kind and the misleading clue (audit logs, no new LLM run)\n"]
    out_rows = []
    for model in MODELS:
        for setting in SETTINGS:
            group = [x for x in kinds if x["model"] == model and x["setting"] == setting]
            if not group:
                continue
            for kind in ["repetition", "no hypotheses", "one hypothesis", "similar hypotheses",
                         "unknown"]:
                g = [x for x in group if x["kind"] == kind]
                if not g:
                    continue
                out_rows.append(dict(llm=MODELS[model], setting=SETTINGS[setting], trigger=kind,
                                     forks=len(g), reset_only=sum(x["reset_only"] for x in g),
                                     continue_only=sum(x["continue_only"] for x in g)))
    md.append("## Forks by trigger kind\n")
    md.append(table(out_rows))
    write(a.out / "trigger_kinds.csv", out_rows)
    tot = Counter()
    for x in kinds:
        tot[x["kind"]] += 1
    md.append(f"\nAll forks: {len(kinds)}; by kind: {dict(tot)}; discordant: "
              f"{sum(x['reset_only'] for x in kinds)} reset-only / "
              f"{sum(x['continue_only'] for x in kinds)} continue-only.\n")

    # Misleading clue.
    clue_rows = []
    for model in MODELS:
        sh = [(p, r) for (m, s, _, _), (p, r) in shadows.items() if m == model and s == "misdirection"]
        if not sh:
            continue
        clue_is_target = sum(r.get("initial_clue_path") in targets[r["instance_id"]] for _, r in sh)
        proposed = first = 0
        for p, r in sh:
            clue = r.get("initial_clue_path")
            proposed += clue in proposed_paths(events(p, r))
            first += bool(r["ranking"]) and r["ranking"][0] == clue
        # Default-setting shadows of the same issues and seeds, for comparison.
        dproposed = dfirst = n = 0
        for (m, s, inst, seed), (p, r) in shadows.items():
            if m != model or s != "default":
                continue
            mis = shadows.get((m, "misdirection", inst, seed))
            if not mis:
                continue
            clue = mis[1].get("initial_clue_path")
            n += 1
            dproposed += clue in proposed_paths(events(p, r))
            dfirst += bool(r["ranking"]) and r["ranking"][0] == clue
        clue_rows.append(dict(llm=MODELS[model], shadow_runs=len(sh), clue_is_patch_file=clue_is_target,
                              clue_proposed_with_clue=proposed, clue_first_with_clue=first,
                              paired_default_runs=n, clue_proposed_without_clue=dproposed,
                              clue_first_without_clue=dfirst))
    md.append("\n## Misleading clue (BM25 rank-2 file presented as an unverified lead)\n")
    md.append(table(clue_rows))
    write(a.out / "clue.csv", clue_rows)
    text = "\n".join(md) + "\n"
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "summary.md").write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
