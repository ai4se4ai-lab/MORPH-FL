"""End-to-end check of experiments/revision/run.py with a scripted backend (no GPU)."""

import hashlib
import io
import json
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from experiments.revision import run as runner
from experiments.revision.conditions import conditions
from experiments.revision.subjects import load_subjects
from tests.unit.test_revision import ScriptedBackend


class FakeNative(ScriptedBackend):
    def __init__(self, path, spec, seed=1):
        super().__init__()
        self.metadata = dict(spec)
        self.seeds = []

    def set_seed(self, seed):
        self.seeds.append(seed)


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        base = Path(self.temp.name)
        self.data, self.out = base / "data", base / "out"
        (self.data / "archives").mkdir(parents=True)
        self.iid = load_subjects("smoke")[0]
        archive = self.data / "archives" / f"{self.iid}.tar.gz"
        with tarfile.open(archive, "w:gz") as tf:
            for name, text in {
                "a.py": "def amount(total):\n    return total\n",
                "b.py": "def rate(rate):\n    return rate\n",
            }.items():
                info = tarfile.TarInfo(name)
                info.size = len(text)
                tf.addfile(info, io.BytesIO(text.encode()))
        sha = hashlib.sha256(archive.read_bytes()).hexdigest()
        (self.data / "cases.jsonl").write_text(
            json.dumps(
                dict(
                    instance_id=self.iid,
                    repo="x/y",
                    revision="v",
                    archive=f"/elsewhere/{archive.name}",
                    archive_sha256=sha,
                    report="total discount amount rate",
                )
            )
            + "\n"
        )
        (self.data / "labels.jsonl").write_text(
            json.dumps(dict(instance_id=self.iid, files=["a.py"], functions=["a.py::amount"]))
            + "\n"
        )

    def tearDown(self):
        self.temp.cleanup()

    def invoke(self, experiment, model="qwen7b", smoke=1):
        with mock.patch("experiments.full.inference.NativeModel", FakeNative):
            return runner.main(
                [
                    "--experiment",
                    experiment,
                    "--subjects",
                    "smoke",
                    "--model",
                    model,
                    "--data",
                    str(self.data),
                    "--out",
                    str(self.out),
                    "--smoke",
                    str(smoke),
                ]
            )

    def rows(self):
        return [json.loads(x) for x in (self.out / "rows.jsonl").read_text().splitlines()]

    def test_experiments_write_scored_rows_and_resume(self):
        for experiment in ("e1", "e2", "e3", "e4"):
            self.invoke(experiment)
        rows = self.rows()
        expected = sum(len(conditions(e)) for e in ("e1", "e2", "e3", "e4"))
        self.assertEqual(len(rows), expected)
        self.assertEqual(len({r["key"] for r in rows}), expected)
        self.assertTrue(all(r["top1"] in (0, 1) and r["evidence_archive"] for r in rows))
        e1 = [r for r in rows if r["experiment"] == "e1"]
        self.assertTrue(all(r["runtime"] == "v12-equivalent" for r in e1))
        self.invoke("e2")  # resume: nothing new
        self.assertEqual(len(self.rows()), expected)

    def test_controls_need_no_model(self):
        self.invoke("controls", model="none")
        self.assertEqual({r["variant"] for r in self.rows()}, {"bm25", "graph"})

    def test_fork_experiment_writes_shadow_and_branches(self):
        self.invoke("e5", smoke=0)
        rows = self.rows()
        shadows = [r for r in rows if r["e5_arm"] == "shadow"]
        self.assertEqual({r["e5_setting"] for r in shadows}, {"default", "misdirection", "lowered"})
        branches = [r for r in rows if r["e5_arm"] in ("reset", "continue")]
        self.assertTrue(branches)
        for r in branches:
            if r["e5_arm"] in ("reset", "continue"):
                self.assertGreaterEqual(r["replayed"], 1)
                self.assertEqual(r["resets"], 1 if r["e5_arm"] == "reset" else 0)


if __name__ == "__main__":
    unittest.main()
