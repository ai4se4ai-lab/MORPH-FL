"""W6: known-answer tests for the revision statistics and an end-to-end report on runner output."""

import json
import tempfile
import unittest
from pathlib import Path

from experiments.revision import analyze as an
from morph_fl.search.config import CELL, fractional_cells


class StatisticsTests(unittest.TestCase):
    def test_mcnemar_exact(self):
        self.assertAlmostEqual(an.mcnemar_exact(10, 2), 2 * (1 + 12 + 66) / 4096)
        self.assertEqual(an.mcnemar_exact(0, 0), 1.0)
        self.assertEqual(an.mcnemar_exact(3, 3), 1.0)

    def test_holm(self):
        self.assertEqual([round(p, 6) for p in an.holm([0.01, 0.04, 0.03])], [0.03, 0.06, 0.06])

    def test_a12(self):
        self.assertEqual(an.a12([1, 2, 3], [1, 2, 3]), 0.5)
        self.assertEqual(an.a12([3, 4], [1, 2]), 1.0)
        self.assertEqual(an.a12_paired([1, 0, 1], [0, 0, 1]), (1 + 0.5 + 0.5) / 3)

    def test_cluster_bootstrap_degenerate_and_deterministic(self):
        mean, low, high = an.cluster_bootstrap({"a": [0.0, 0.0], "b": [0.0]})
        self.assertEqual((mean, low, high), (0.0, 0.0, 0.0))
        units = {"a": [1, 0, 1], "b": [0, 0], "c": [1]}
        self.assertEqual(an.cluster_bootstrap(units), an.cluster_bootstrap(units))

    def test_tost(self):
        self.assertTrue(an.tost({str(i): [0.0, 0.01, -0.01] for i in range(10)})[0])
        self.assertFalse(an.tost({str(i): [0.0, 1.0] for i in range(10)})[0])

    def test_variance_components(self):
        vc = an.variance_components({"x": [1, 1], "y": [0, 0]})
        self.assertAlmostEqual(vc["seed_share"], 0.0)
        vc = an.variance_components({"x": [1, 0], "y": [1, 0]})
        self.assertAlmostEqual(vc["seed_share"], 1.0)

    def test_factorial_effects_recover_a_planted_effect(self):
        rows = []
        for v in fractional_cells():
            d, h, i, p, r = (int(x) for x in CELL.fullmatch(v).groups())
            rows.append(dict(variant=v, top1=0.2 + 0.3 * d + 0.1 * (h == i)))
        eff = an.factorial_effects(rows)
        self.assertAlmostEqual(eff["D"], 0.3)
        self.assertAlmostEqual(eff["HI"], 0.1)
        for term in ("H", "I", "P", "R", "DH", "PR"):
            self.assertAlmostEqual(eff[term], 0.0)


class ReportTests(unittest.TestCase):
    def test_reports_from_runner_rows(self):
        rows = []
        for seed in (1, 2):
            for n, repo in enumerate(["r1", "r2", "r3"]):
                for exp in ("e1", "e2"):
                    for variant in ("morph", "no_forgetting", "fixed_reset", "stateless_summary"):
                        hit = int(variant == "stateless_summary" or n == 0)
                        rows.append(
                            dict(
                                key=json.dumps([exp, n, variant, seed]),
                                experiment=exp,
                                instance_id=f"{repo}__x-{n}",
                                repo=repo,
                                variant=variant,
                                budget=32000,
                                seed=seed,
                                model="qwen7b",
                                top1=hit,
                                top5=hit,
                                mrr=float(hit),
                                function_top1=0,
                                function_mrr=0.0,
                                has_hypotheses=True,
                                top1_hypothesis_backed=False,
                                resets=0,
                                tokens=100,
                                seconds=1.0,
                                stop_reason="rounds",
                                requests=[
                                    dict(
                                        chars=dict(a=10),
                                        tokens=dict(a=3),
                                        input_tokens=3,
                                        output_tokens=1,
                                        ambiguity_duplicates=0,
                                    )
                                ],
                                phase_seconds=dict(llm=1.0, probes=0.5),
                            )
                        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "run" / "rows.jsonl"
            path.parent.mkdir()
            path.write_text("".join(json.dumps(r) + "\n" for r in rows))
            an.main([str(Path(tmp)), "--out", str(Path(tmp) / "out")])
            summary = (Path(tmp) / "out/e2/summary.md").read_text()
            self.assertIn("Observation-only", summary)
            paired = list(an.csv.DictReader((Path(tmp) / "out/e2/paired.csv").open()))
            obs = next(p for p in paired if p["comparator"] == "stateless_summary")
            self.assertEqual(int(obs["comparator_only"]), 4)  # 2 issues x 2 seeds
            self.assertTrue((Path(tmp) / "out/e1e2_defect.md").exists())


def test_e7_report_pairs_policies_within_each_budget():
    rows = []
    for budget in (16000, 64000):
        for n, repo in enumerate(["r1", "r2", "r3"]):
            for variant in ("morph", "no_forgetting", "fixed_reset", "stateless_summary"):
                # observation-only wins only at the larger budget
                hit = int(n == 0 or (variant == "stateless_summary" and budget == 64000))
                rows.append(
                    dict(
                        key=json.dumps([budget, n, variant]),
                        experiment="e7",
                        instance_id=f"{repo}__x-{n}",
                        repo=repo,
                        variant=variant,
                        budget=budget,
                        seed=1,
                        model="qwen7b",
                        top1=hit,
                        top5=hit,
                        mrr=float(hit),
                        function_top1=0,
                        function_mrr=0.0,
                        has_hypotheses=True,
                        top1_hypothesis_backed=False,
                        resets=0,
                        tokens=100,
                        seconds=1.0,
                        stop_reason="rounds",
                        requests=[],
                        phase_seconds=dict(llm=1.0),
                    )
                )
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "run" / "rows.jsonl"
        path.parent.mkdir()
        path.write_text("".join(json.dumps(r) + "\n" for r in rows))
        an.main([str(Path(tmp)), "--out", str(Path(tmp) / "out")])
        paired = list(an.csv.DictReader((Path(tmp) / "out/e7/paired_budget.csv").open()))
    obs = {int(p["budget"]): p for p in paired if p["comparator"] == "stateless_summary"}
    assert set(obs) == {16000, 64000}
    assert all(int(p["pairs"]) == 3 for p in obs.values())
    assert int(obs[16000]["comparator_only"]) == 0
    assert int(obs[64000]["comparator_only"]) == 2


if __name__ == "__main__":
    unittest.main()


def test_request_chars_counts_payload_once():
    from experiments.revision.analyze import request_chars

    q = {"chars": {"source": 900, "report": 100, "_system": 50, "_dialogue": 30, "_user": 1010}}
    assert request_chars(q) == 50 + 30 + 1010
    assert request_chars({"chars": {"a": 1, "b": 2}}) == 3


def test_padding_contrast_pairs_e3b_with_e2_observation_only():
    from experiments.revision.analyze import padding_contrast

    rows = []
    for i, repo in enumerate(["a", "a", "b", "b"]):
        for exp, top1 in (("e3b", 0), ("e2", 1)):
            rows.append(
                dict(
                    experiment=exp,
                    model="m",
                    variant="stateless_summary",
                    instance_id=f"x{i}",
                    seed=1,
                    budget=32000,
                    repo=repo,
                    top1=top1 if i < 2 else 1,
                    mrr=float(top1),
                    requests=[],
                )
            )
    rows.append(dict(rows[1], variant="no_forgetting", top1=0))  # not paired: other policy
    [c] = padding_contrast(rows)
    assert c["pairs"] == 4 and c["padded_only"] == 0 and c["plain_only"] == 2
    assert c["diff"] == -0.5 and c["top1_plain"] == 1.0
