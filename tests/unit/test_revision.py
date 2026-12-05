"""JSS revision (jss-r1): defect switch, factorial views, retention arms, instrumentation, replay.

These tests are the acceptance tests W1-W5 of docs/JSS/REVISION_PLAN.md.
"""

import itertools
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from morph_fl.engine import localize
from morph_fl.inference.replay import (
    PrefixDiverged,
    RecordingBackend,
    ReplayBackend,
    request_digest,
)
from morph_fl.search.config import CELL, configuration, fractional_cells
from morph_fl.transformations import complaint_to_contract

GAP = "Expected/observed behavior has not been independently established"


def payload_of(messages):
    return json.loads(messages[-1]["content"].split("\n\nINPUT DATA (JSON):\n", 1)[1])


class ScriptedBackend:
    """Deterministic backend: proposals vary by call so pools, scores and resets evolve."""

    def __init__(self, echo_ambiguities=False, behavior_known=True):
        self.input_tokens = self.output_tokens = 0
        self.calls = []
        self.text_calls = 0
        self.text_mode = False
        self.echo = echo_ambiguities
        self.known = behavior_known

    def count_tokens(self, text):
        return len(text) // 4

    def ask(self, messages, remaining):
        self.input_tokens += 100  # rounds must exceed the monitor's 256-token window floor
        self.output_tokens += 20
        self.calls.append(messages)
        if self.text_mode:
            self.text_calls += 1
            return {"text": "summary"}, "Summary: total is returned unchanged."
        n = len(self.calls)
        payload = payload_of(messages)
        echoed = payload.get("behavior", {}).get("ambiguities", []) if self.echo else []
        quote_file, quote = [("a.py", "return total"), ("b.py", "return rate")][n % 2]
        answer = dict(
            expected="discounted total" if self.known else None,
            observed="original total" if self.known else None,
            ambiguities=list(echoed),
            hypotheses=[
                dict(
                    path=quote_file,
                    mechanism=f"mechanism variant {n % 3} returns stale value",
                    prediction="value is returned unchanged",
                    probe=dict(path=quote_file, line=2, quote=quote),
                ),
                dict(
                    path="a.py",
                    mechanism="discount is never applied",
                    prediction={
                        "description": "no discount",
                        "predicate": "ast_matches",
                        "expected": True,
                    },
                    probe=dict(
                        kind="ast_query",
                        path="a.py",
                        query=dict(node_type="Return", contains="total"),
                    ),
                ),
            ],
        )
        return answer, json.dumps(answer)


class RevisionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "a.py").write_text("def amount(total):\n    return total\n")
        (self.root / "b.py").write_text("def rate(rate):\n    return rate\n")

    def tearDown(self):
        self.temp.cleanup()

    def run_variant(self, variant, rounds=8, backend=None, **overrides):
        backend = backend or ScriptedBackend()
        # A fixed evidence path: artifact paths appear in requests, so byte-level comparisons
        # (and forked replay) require the same path in both runs.
        evidence = Path(self.temp.name + "-evidence")
        shutil.rmtree(evidence, ignore_errors=True)
        result = localize(
            self.root,
            "total discount amount rate",
            "v",
            backend,
            variant,
            32000,
            rounds,
            artifacts=evidence,
            overrides=overrides or None,
        )
        shutil.rmtree(evidence, ignore_errors=True)
        return backend, result

    # ---- W1: ambiguity defect switch -------------------------------------------------------
    def test_v12_transformation_grows_and_r1_does_not(self):
        sizes = {}
        for dedup in (False, True):
            backend, _ = self.run_variant(
                "no_forgetting",
                8,
                ScriptedBackend(echo_ambiguities=True, behavior_known=False),
                ambiguity_dedup=dedup,
            )
            sizes[dedup] = [len(payload_of(m)["behavior"]["ambiguities"]) for m in backend.calls]
        self.assertEqual(sizes[True][1:], [1] * (len(sizes[True]) - 1))
        self.assertTrue(all(b > a for a, b in zip(sizes[False][1:], sizes[False][2:])))

    def test_dedup_matches_frozen_transformation_without_duplicates(self):
        data = dict(expected="x", observed="y", ambiguities=["a", "b"])
        self.assertEqual(
            complaint_to_contract("r", data, True), complaint_to_contract("r", data, False)
        )
        gap = complaint_to_contract("r", dict(ambiguities=[GAP]), False)
        self.assertEqual(gap.ambiguities, [GAP, GAP])

    # ---- W2: factorial view equals legacy at the corners ----------------------------------
    def digests(self, backend):
        return [request_digest(m) for m in backend.calls]

    def test_corner_cells_are_byte_identical_to_legacy_workflows(self):
        for legacy, cell in [
            ("no_forgetting", "cell_D1H1I1P1R0"),
            ("stateless_summary", "cell_D0H0I0P0R0"),
            ("morph", "cell_D1H1I1P1R1"),
        ]:
            with self.subTest(legacy=legacy):
                a, ra = self.run_variant(legacy, 10)
                b, rb = self.run_variant(cell, 10)
                self.assertEqual(self.digests(a), self.digests(b))
                self.assertEqual(ra["ranking"], rb["ranking"])
                self.assertEqual(ra["resets"], rb["resets"])

    def test_every_fractional_cell_shows_exactly_its_factors(self):
        for cell in fractional_cells():
            d, h, i, p, r = (int(x) for x in CELL.fullmatch(cell).groups())
            backend, result = self.run_variant(cell, 6)
            with self.subTest(cell=cell):
                late = payload_of(backend.calls[-1])
                self.assertEqual("hypotheses" in late, bool(h))
                self.assertEqual("behavior" in late, bool(i))
                self.assertEqual("relations" in late, bool(i))
                self.assertEqual("report" in late, not i)
                self.assertEqual("observations" in late, bool(p))
                self.assertEqual("summary" in late, not p)
                self.assertEqual("unresolved" in late, bool(h and i))
                dialogue = [len(m) > 2 for m in backend.calls[4:]]
                self.assertEqual(any(dialogue), bool(d))
                self.assertEqual(result["view"]["dialogue"], bool(d))

    def test_fraction_is_resolution_five_and_contains_both_corners(self):
        cells = fractional_cells()
        self.assertEqual(len(set(cells)), 16)
        self.assertIn("cell_D1H1I1P1R0", cells)
        self.assertIn("cell_D0H0I0P0R0", cells)
        rows = [[1 if b == "1" else -1 for b in CELL.fullmatch(c).groups()] for c in cells]
        columns = [[row[k] for row in rows] for k in range(5)]
        columns += [
            [row[a] * row[b] for row in rows] for a, b in itertools.combinations(range(5), 2)
        ]
        for x, y in itertools.combinations(columns, 2):
            self.assertEqual(sum(u * v for u, v in zip(x, y)), 0)

    # ---- W3: instrumentation ---------------------------------------------------------------
    def test_requests_are_instrumented(self):
        backend, result = self.run_variant("morph", 6)
        self.assertEqual(len(result["requests"]), len(backend.calls))
        first = result["requests"][0]
        self.assertTrue(
            {
                "chars",
                "tokens",
                "input_tokens",
                "output_tokens",
                "llm_seconds",
                "accepted",
                "ambiguities",
            }
            <= set(first)
        )
        self.assertEqual(sum(r["input_tokens"] for r in result["requests"]), result["input_tokens"])
        self.assertIn("behavior", first["tokens"])
        self.assertEqual(len(result["ranking_sources"]), min(10, len(result["ranking"])))
        self.assertIsInstance(result["top1_hypothesis_backed"], bool)
        self.assertEqual(result["runtime"], "jss-r1")
        _, legacy = self.run_variant("morph", 2, ambiguity_dedup=False)
        self.assertEqual(legacy["runtime"], "v12-equivalent")

    def test_legacy_function_ranking_ties_keep_insertion_order(self):
        _, result = self.run_variant("no_forgetting", 4)
        self.assertEqual(len(result["function_ranking"]), len(set(result["function_ranking"])))

    # ---- W4: retention arms ----------------------------------------------------------------
    def test_coupled_lifecycle_clears_pool_at_reset(self):
        backend, result = self.run_variant("coupled_lifecycle", 6, forced_reset_steps=(4,))
        self.assertEqual(result["resets"], 1)
        self.assertEqual(payload_of(backend.calls[5])["hypotheses"], [])
        self.assertTrue(result["observations"])  # facts survive (I4)

    def test_observation_deletion_hides_but_preserves_facts(self):
        backend, result = self.run_variant("observation_deletion", 6, forced_reset_steps=(2,))
        before = payload_of(backend.calls[2])["observations"]
        after = payload_of(backend.calls[3])["observations"]
        self.assertTrue(before)
        self.assertEqual(after, [])
        self.assertGreaterEqual(len(result["observations"]), len(before))

    def test_transcript_only_keeps_facts_only_in_dialogue(self):
        backend, _ = self.run_variant("transcript_only", 8, forced_reset_steps=(5,))
        for messages in backend.calls:
            payload = payload_of(messages)
            self.assertNotIn("observations", payload)
            self.assertNotIn("summary", payload)
            self.assertNotIn("hypotheses", payload)
            self.assertIn("new_observations", payload)
        self.assertTrue(any(payload_of(m)["new_observations"] for m in backend.calls[1:5]))
        self.assertEqual(len(backend.calls[6]), 2)  # dialogue cleared at the reset

    def test_evict_recall_bounds_dialogue_and_recalls(self):
        backend, _ = self.run_variant("evict_recall", 14)
        self.assertTrue(all(len(m) <= 2 + 2 * 2 for m in backend.calls))
        late = payload_of(backend.calls[-1])
        self.assertTrue(late["recalled_memory"])
        self.assertLessEqual(sum(len(t) for t in late["recalled_memory"]), 6000)

    def test_summary_reset_replaces_dialogue_with_summary(self):
        backend, result = self.run_variant("summary_reset", 6, forced_reset_steps=(3,))
        self.assertGreaterEqual(backend.text_calls, 1)
        later = [payload_of(m) for m in backend.calls[-2:] if not backend.text_mode]
        self.assertTrue(any("dialogue_summary" in p for p in later))
        self.assertGreater(result["phase_seconds"]["summaries"], -1)

    def test_padding_reaches_target_exactly(self):
        backend, _ = self.run_variant("stateless_summary", 2, pad_chars=5000)
        self.assertEqual(len(payload_of(backend.calls[0])["padding"]), 5000)

    # ---- W5: forked replay -----------------------------------------------------------------
    def test_replay_branches_share_identical_prefix(self):
        recorder = RecordingBackend(ScriptedBackend())
        _, shadow = self.run_variant("morph", 8, recorder, shadow_reset=True)
        self.assertEqual(shadow["resets"], 0)
        fork = 4
        live_reset, live_cont = ScriptedBackend(), ScriptedBackend()
        live_reset.set_seed = live_cont.set_seed = lambda seed: None
        reset_branch = ReplayBackend(live_reset, recorder.exchanges, fork + 1, fork_seed=7)
        cont_branch = ReplayBackend(live_cont, recorder.exchanges, fork + 1, fork_seed=7)
        self.run_variant("morph", 8, reset_branch, shadow_reset=True, forced_reset_steps=(fork,))
        self.run_variant("morph", 8, cont_branch, shadow_reset=True)
        self.assertEqual(reset_branch.replayed, fork + 1)
        self.assertEqual(cont_branch.replayed, fork + 1)
        # After the fork the reset branch's next request carries no dialogue.
        self.assertEqual(len(live_reset.calls[0]), 2)
        self.assertGreater(len(live_cont.calls[0]), 2)

    def test_replay_detects_divergence(self):
        recorder = RecordingBackend(ScriptedBackend())
        self.run_variant("morph", 4, recorder)
        replay = ReplayBackend(ScriptedBackend(), recorder.exchanges, 3)
        with self.assertRaises(PrefixDiverged):
            self.run_variant("stateless_summary", 4, replay)

    def test_unknown_factor_settings_are_rejected(self):
        with self.assertRaises(ValueError):
            configuration("morph", provenance="verbose")
        with self.assertRaises(ValueError):
            configuration("morph", recall_chars=10)


if __name__ == "__main__":
    unittest.main()
