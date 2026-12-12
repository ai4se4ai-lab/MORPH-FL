import random

import pandas as pd

from experiments.revision.glmm import fit


def test_glmm_recovers_the_direction_of_a_planted_effect():
    rng = random.Random(1)
    rows = []
    for repo in range(8):
        for issue in range(6):
            easy = rng.random() < 0.4
            for seed in (1, 2, 3):
                base = int(easy or rng.random() < 0.1)
                rows.append(dict(variant="no_forgetting", repo=f"r{repo}", instance_id=f"i{issue}",
                                 seed=seed, top1=base))
                rows.append(dict(variant="better", repo=f"r{repo}", instance_id=f"i{issue}",
                                 seed=seed, top1=int(base or rng.random() < 0.5)))
                rows.append(dict(variant="same", repo=f"r{repo}", instance_id=f"i{issue}",
                                 seed=seed, top1=base))
    out = {r["comparator"]: r for r in fit(pd.DataFrame(rows))}
    assert out["better"]["or_low"] > 1
    assert out["same"]["or_low"] < 1 < out["same"]["or_high"]
