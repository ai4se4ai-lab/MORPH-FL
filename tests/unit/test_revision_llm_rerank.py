import json
from pathlib import Path

from experiments.revision import llm_rerank
from experiments.revision.llm_rerank import build, final_ranking, parse, pool, run_case
from morph_fl.program_analysis import analyze_python


def _repo(tmp_path: Path) -> Path:
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("")
    (pkg / "parser.py").write_text("def parse_header(line):\n    return line.split(':')\n")
    (pkg / "writer.py").write_text("from pkg.parser import parse_header\n\ndef write(x):\n    return x\n")
    (pkg / "util.py").write_text("def helper():\n    return 1\n")
    return tmp_path


REPORT = "parse_header crashes when the header line has no colon"


def test_parse_keeps_pool_paths_in_model_order():
    cands = ["a.py", "b.py", "c.py"]
    text = 'Sure.\n```json\n{"files": ["c.py", "x.py", "a.py", "c.py"], "functions": ["a.py::f", "z.py::g", "bad"]}\n```'
    files, functions, status = parse(text, cands)
    assert files == ["c.py", "a.py"]
    assert functions == ["a.py::f"]
    assert status == "partial"
    assert parse('{"files": ["b.py"]}', cands) == (["b.py"], [], "ok")
    assert parse("no json here", cands)[2] == "invalid"
    assert parse('{"files": ["x.py"]}', cands)[2] == "invalid"


def test_final_ranking_appends_bm25_order():
    assert final_ranking(["c.py"], ["a.py", "b.py", "c.py"]) == ["c.py", "a.py", "b.py"]
    assert final_ranking([], ["a.py", "b.py"]) == ["a.py", "b.py"]


def test_build_lists_every_pool_file_and_truncates_excerpts(tmp_path):
    system = analyze_python(_repo(tmp_path), "r")
    ranking, cands = pool(system, REPORT)
    assert ranking[0] == "pkg/parser.py" and set(cands) <= set(ranking)
    full, _, _, shown = build(system, REPORT, lambda m: len(json.dumps(m)) // 4, 16384)
    assert shown == len(cands)
    small = len(json.dumps(full)) // 4 - 20 + llm_rerank.MAX_NEW + llm_rerank.MARGIN
    msgs, _, _, fewer = build(system, REPORT, lambda m: len(json.dumps(m)) // 4, small)
    assert fewer < shown
    assert all(f"- {p} " in msgs[1]["content"] for p in cands)


class Fake:
    context = 16384

    def __init__(self, reply):
        self.reply, self.text_mode, self.input_tokens, self.output_tokens = reply, False, 0, 0

    def render(self, messages):
        return json.dumps(messages)

    def count_tokens(self, text):
        return len(text) // 4

    def ask(self, messages, remaining, max_new=1536):
        assert self.text_mode
        self.input_tokens += 100
        self.output_tokens += 10
        return {"text": self.reply}, self.reply


def test_run_case_reranks_and_falls_back(tmp_path):
    root = _repo(tmp_path)
    case = dict(report=REPORT, revision="r")
    out = run_case(root, case, Fake('{"files": ["pkg/writer.py"]}'))
    assert out["ranking"][0] == "pkg/writer.py" and not out["fallback"]
    bad = run_case(root, case, Fake("I think it is the parser."))
    assert bad["fallback"] and bad["parse_status"] == "invalid"
    assert bad["ranking"][0] == "pkg/parser.py"
