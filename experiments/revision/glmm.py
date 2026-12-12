"""Mixed-effects robustness check of E6 (PREREGISTRATION.md section 5).

    python -m experiments.revision.glmm ROWS_DIR... [--out docs/JSS/revision/e6]

Fits, per model, the logistic model top1 ~ policy + (1|repo) + (1|repo:issue) + (1|seed) with
continuous context as the reference level. statsmodels has no maximum-likelihood binomial GLMM,
so the model is statsmodels' variational Bayes BinomialBayesMixedGLM; we report posterior means
of the policy log-odds with +/-1.96 posterior SD intervals as odds ratios. No pre-registered
decision depends on this check; it was fitted after the confirmatory analysis, once a GLMM
package had been installed.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM

from experiments.revision.analyze import load, table, write

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = "no_forgetting"


def fit(frame: pd.DataFrame) -> list[dict]:
    frame = frame.copy()
    levels = [REFERENCE] + sorted(set(frame["variant"]) - {REFERENCE})
    frame["variant"] = pd.Categorical(frame["variant"], categories=levels)
    frame["issue"] = frame["repo"] + ":" + frame["instance_id"]
    frame["seed"] = frame["seed"].astype(str)
    model = BinomialBayesMixedGLM.from_formula(
        "top1 ~ C(variant)",
        {"repo": "0 + C(repo)", "issue": "0 + C(issue)", "seed": "0 + C(seed)"},
        frame,
    )
    result = model.fit_vb()
    names = model.exog_names
    out = []
    for i, name in enumerate(names):
        if not name.startswith("C(variant)"):
            continue
        mean, sd = result.fe_mean[i], result.fe_sd[i]
        out.append(
            dict(
                comparator=name.split("T.")[1].rstrip("]"),
                log_odds=mean,
                sd=sd,
                odds_ratio=math.exp(mean),
                or_low=math.exp(mean - 1.96 * sd),
                or_high=math.exp(mean + 1.96 * sd),
            )
        )
    vc = dict(zip(model.vcp_names, np.exp(result.vcp_mean)))
    for row in out:
        row.update({f"sd_{k}": v for k, v in vc.items()})
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("rows", nargs="+", type=Path)
    p.add_argument("--out", type=Path, default=ROOT / "docs/JSS/revision/e6")
    a = p.parse_args(argv)
    rows = [r for r in load(a.rows) if r["experiment"] == "e6"]
    frame = pd.DataFrame(
        [
            dict(
                model=r["model"],
                variant=r["variant"],
                repo=r["repo"],
                instance_id=r["instance_id"],
                seed=r["seed"],
                top1=int(r["top1"]),
            )
            for r in rows
        ]
    )
    results = []
    for model, g in frame.groupby("model"):
        results += [dict(model=model, **row) for row in fit(g)]
    lines = [
        "# E6 robustness check: Bayesian binomial mixed model (variational)",
        "",
        "top1 ~ policy + (1|repo) + (1|repo:issue) + (1|seed), per model; reference: continuous.",
        "Odds ratios with +/-1.96 posterior SD intervals; sd_* are posterior random-effect SDs.",
        "",
    ]
    lines += table(
        results,
        ["model", "comparator", "odds_ratio", "or_low", "or_high", "sd_repo", "sd_issue", "sd_seed"],
    )
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "glmm.md").write_text("\n".join(lines) + "\n")
    write(a.out, "glmm", results)
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
