"""The running example (main.tex Listing 1, Tables 2 and 4) run through the real controller.

    python -m experiments.revision.example_trace [--out docs/JSS/revision/example]

A scripted LLM proposes the two hypotheses of the paper in every round, exactly as Table 4
describes. The script checks each row of Table 4 against the audit log and the requests, and
exports the step trace and one request/response pair as JSON (R4-4, M-EXAMPLE). It exits with
an error if any row does not hold, so the replication package can show that the table and the
implementation agree.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import tempfile
from pathlib import Path

from morph_fl.engine import localize

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/JSS/revision/example"
REPORT = "Setting enabled to false still displays the feature."
FILES = {
    "config.py": 'def normalize(options):\n    return {"enabled": options.get("enabled") or True}\n',
    "handler.py": (
        "from config import normalize\n"
        "def handle(options):\n"
        "    config = normalize(options)\n"
        '    return render(config["enabled"])\n'
    ),
}
BYPASS = dict(
    path="handler.py",
    mechanism="the handler renders the raw option instead of the normalized value",
    prediction=dict(
        description="the handler's return expression mentions options",
        predicate="ast_matches",
        expected=True,
    ),
    probe=dict(
        kind="ast_query",
        path="handler.py",
        line=4,
        query=dict(node_type="Return", contains="options"),
    ),
)
DEFAULTING = dict(
    path="config.py",
    mechanism="normalize replaces an explicit false with a default",
    prediction=dict(
        description="a return expression in config.py contains 'or True'",
        predicate="ast_matches",
        expected=True,
    ),
    probe=dict(
        kind="ast_query",
        path="config.py",
        line=2,
        query=dict(node_type="Return", contains="or True"),
    ),
)


def payload_of(messages: list[dict]) -> dict:
    return json.loads(messages[-1]["content"].split("\n\nINPUT DATA (JSON):\n", 1)[1])


class ScriptedLLM:
    """Proposes both hypotheses in every round; token counts are request characters / 4."""

    def __init__(self):
        self.input_tokens = self.output_tokens = 0
        self.exchanges: list[tuple[list[dict], dict]] = []

    def count_tokens(self, text: str) -> int:
        return len(text) // 4

    def ask(self, messages, remaining):
        self.input_tokens += sum(len(m["content"]) for m in messages) // 4
        self.output_tokens += 150
        answer = dict(
            expected="the feature is hidden when enabled is false",
            observed="the feature is displayed",
            ambiguities=[],
            hypotheses=[BYPASS, DEFAULTING],
        )
        self.exchanges.append((messages, answer))
        return answer, json.dumps(answer)


def run(portfolio_size: int | None = None) -> tuple[dict, list[dict], ScriptedLLM]:
    llm = ScriptedLLM()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "src"
        root.mkdir()
        for name, text in FILES.items():
            (root / name).write_text(text)
        evidence = Path(tmp) / "evidence"
        overrides = dict(portfolio_size=portfolio_size) if portfolio_size else None
        result = localize(
            root, REPORT, "example", llm, "morph", 32000, 6, artifacts=evidence, overrides=overrides
        )
        events = [json.loads(line)["event"] for line in open(result["audit_path"])]
        shutil.rmtree(evidence, ignore_errors=True)
    return result, events, llm


def checks() -> tuple[list[tuple[str, bool, str]], dict]:
    result, events, llm = run()
    by_path = {h["locations"][0]["path"]: h for h in result["hypotheses"]}
    h_b, h_d = by_path["handler.py"], by_path["config.py"]
    loc = lambda h: h["locations"][0]  # noqa: E731
    rounds = [e for e in events if e["type"] == "round"]
    decisions = [e for e in events if e["type"] == "reset_decision"]
    resets = [e for e in events if e["type"] == "reset"]
    round5 = payload_of(llm.exchanges[4][0]) if len(llm.exchanges) > 4 else {}
    rows = []

    def row(step, ok, detail):
        rows.append((step, bool(ok), detail))

    model = result["model"]
    rel = {(r["source"], r["target"], r["kind"]): r["resolution"] for r in model["relations"]}
    calls_render = [
        k for k in rel if k[0] == "handler.py::handle" and k[1] == "render" and k[2] == "calls"
    ]
    row(
        "Prepare",
        {s["symbol"] for s in model["symbols"]} == {"handle", "normalize"}
        and ("handler.py", "config.py", "imports") in rel
        and rel.get(("handler.py::handle", "config.py::normalize", "calls"))
        not in (None, "unresolved")
        and calls_render
        and all(rel[k] == "unresolved" for k in calls_render),
        "symbols handle, normalize; handler.py imports config.py; handle calls normalize "
        f"({rel.get(('handler.py::handle', 'config.py::normalize', 'calls'))}); "
        f"call to render {rel[calls_render[0]] if calls_render else 'missing'}",
    )
    first = payload_of(llm.exchanges[0][0])
    row(
        "Round 1",
        rounds[0]["role"] == "behavioral" and {"config.py", "handler.py"} <= set(first["source"]),
        f"role {rounds[0]['role']}; files shown {sorted(first['source'])}",
    )
    row(
        "Ground",
        (loc(h_b)["line"], loc(h_b)["symbol"], loc(h_d)["line"], loc(h_d)["symbol"])
        == (4, "handle", 2, "normalize")
        and loc(h_d)["revision"] == "example"
        and len(loc(h_d)["digest"]) == 64,
        f"h_b at handler.py:{loc(h_b)['line']} in {loc(h_b)['symbol'] or '-'}; "
        f"h_d at config.py:{loc(h_d)['line']} in {loc(h_d)['symbol'] or '-'}",
    )
    row(
        "Assess",
        (h_b["score"], h_d["score"]) == (-1, 1),
        f"score(h_b) = {h_b['score']}, score(h_d) = {h_d['score']}",
    )
    row(
        "Rounds 2-4",
        [r["role"] for r in rounds[1:4]] == ["skeptical", "structural", "dynamic"]
        and all(r["gained"] == 0 for r in rounds[1:4])
        and decisions[3]["repetition"] == 1.0,
        f"roles {[r['role'] for r in rounds[1:4]]}; gained {[r['gained'] for r in rounds[1:4]]}; "
        f"repetition at round 4 = {decisions[3]['repetition']}",
    )
    row(
        "Reset",
        len(resets) == 1
        and resets[0]["step"] == 3
        and decisions[3]["evidence_gain"] == 0
        and decisions[3]["window"] == 3
        and set(resets[0]["retained"]["shared"]) == {h_b["id"], h_d["id"]}
        and len(resets[0]["observations"]) == 2,
        f"reset after round {resets[0]['step'] + 1 if resets else '-'}; window "
        f"{decisions[3]['window']}; gain {decisions[3]['evidence_gain']}; retained "
        f"{len(resets[0]['retained']['shared']) if resets else 0} hypotheses; observations "
        f"{len(resets[0]['observations']) if resets else 0}",
    )
    row(
        "Round 5",
        len(llm.exchanges[4][0]) == 2
        and len(round5.get("hypotheses", [])) == 2
        and len(round5.get("observations", [])) == 2
        and "behavior" in round5
        and "remaining_tokens" in round5,
        f"{len(llm.exchanges[4][0])} messages (system + request, no dialogue); "
        f"{len(round5.get('hypotheses', []))} hypotheses; "
        f"{len(round5.get('observations', []))} observations",
    )
    row(
        "Rank",
        result["ranking"][:2] == ["config.py", "handler.py"]
        and result["function_ranking"][:2] == ["config.py::normalize", "handler.py::handle"],
        f"files {result['ranking'][:2]}; functions {result['function_ranking'][:2]}",
    )
    lead, lead_events, _ = run(portfolio_size=1)
    lead_b = next(h for h in lead["hypotheses"] if h["locations"][0]["path"] == "handler.py")
    lead_reset = next(e for e in lead_events if e["type"] == "reset")
    row(
        "Leader only",
        lead_reset["retained"]["shared"] == [h_d["id"]]
        and lead_b["score"] == 0
        and not lead_b["support"]
        and not lead_b["contradictions"],
        f"m = 1 retains {len(lead_reset['retained']['shared'])} hypothesis; h_b returns with "
        f"score {lead_b['score']} and {len(lead_b['contradictions'])} contradiction links",
    )
    artifacts = dict(
        request_round5=llm.exchanges[4][0][-1]["content"].split("\n\nINPUT DATA (JSON):\n", 1)[1],
        response_round1=llm.exchanges[0][1],
        trace=[
            {k: e[k] for k in e if k != "config"}
            for e in events
            if e["type"] in ("round", "reset_decision", "reset", "stop")
        ],
    )
    return rows, artifacts


def abridge(request: dict) -> str:
    """The round-5 request as printed in the appendix: identifiers shortened, source elided."""
    short = lambda i: i[:8] + "…"  # noqa: E731
    hyps = [
        dict(
            id=short(h["id"]),
            candidate_locations=[
                {k: c[k] for k in ("path", "line", "symbol")} for c in h["candidate_locations"]
            ],
            unverified_mechanism=h["unverified_mechanism"],
            predictions=[
                {k: q[k] for k in ("predicate", "expected", "description")}
                for q in h["predictions"]
            ],
            source_observations=[short(o) for o in h["source_observations"]],
            contradiction_observations=[short(o) for o in h["contradiction_observations"]],
        )
        for h in request["hypotheses"]
    ]
    obs = [
        dict(
            id=short(o["id"]),
            kind=o["kind"],
            location={k: o["location"][k] for k in ("path", "line")},
            query=o["procedure"]["parameters"]["query"],
            observation=dict(matched=o["observation"]["matched"]),
        )
        for o in request["observations"]
    ]
    out = dict(
        role=request["role"],
        behavior={k: request["behavior"][k] for k in ("expected", "observed", "ambiguities")},
        hypotheses=hyps,
        observations=obs,
        unresolved=request["unresolved"],
        remaining_tokens=request["remaining_tokens"],
        source="{… numbered excerpts of config.py and handler.py …}",
    )
    return json.dumps(out, indent=1, ensure_ascii=False)


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=OUT)
    a = p.parse_args(argv)
    rows, artifacts = checks()
    a.out.mkdir(parents=True, exist_ok=True)
    request = json.loads(re.sub(r'"[^"]*/evidence/', '"<evidence>/', artifacts["request_round5"]))
    (a.out / "request_round5.json").write_text(json.dumps(request, indent=2) + "\n")
    (a.out / "request_round5_abridged.json").write_text(abridge(request) + "\n")
    (a.out / "response_round1.json").write_text(
        json.dumps(artifacts["response_round1"], indent=2) + "\n"
    )
    (a.out / "trace.json").write_text(json.dumps(artifacts["trace"], indent=2) + "\n")
    lines = [
        "# Running example: Table 4 checked against the implementation",
        "",
        "Generated by `python -m experiments.revision.example_trace`.",
        "",
        "| Step (Table 4) | Holds | Observed |",
        "|---|---|---|",
        *(f"| {s} | {'yes' if ok else '**no**'} | {d} |" for s, ok, d in rows),
        "",
    ]
    (a.out / "trace.md").write_text("\n".join(lines))
    print("\n".join(lines))
    return 0 if all(ok for _, ok, _ in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
