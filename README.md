<p align="center">
  <img src="docs/assets/morph-fl-logo.png" width="220" alt="MORPH-FL chameleon detective inspecting a ladybug with a magnifying glass">
</p>

# MORPH-FL

MORPH-FL is an LLM-based fault localizer for Python projects. Given a bug report and the pre-fix repository, it ranks the files and functions most likely to need a change.

## How MORPH-FL finds a fault

Why does a feature still appear when the caller sets `enabled` to `False`? This animation follows the [paper’s two-file example](docs/EMSE/main.tex) through one investigation using the adaptive `morph` policy.

The diagram at the top follows [Figure 1 in the paper](docs/EMSE/main.tex#L253-L328). Follow the highlighted stage across the top row and the related investigation state below it. **Kept**, **cleared** and **pruned** describe what happens during a context reset.

![The overview highlights each stage from preparation through ranking alongside the investigation state. The handler renders the normalized value, but config.py overrides False with True.](docs/assets/morph-fl.gif)

<details>
<summary>Read the seven steps at your own pace</summary>

1. **Read the report.** The behavior model records the trigger (`enabled=False`), the expected result (feature hidden) and the observed result (feature visible).
2. **Find candidate files.** BM25 ranks files by how closely their text matches the report. MORPH-FL also follows imports and calls in its structure model. Here, `handle()` in `handler.py` calls `normalize()` in `config.py`.
3. **Project the request.** MORPH-FL selects what the next investigator sees. The first request includes the report and excerpts from both files. Later requests can include earlier hypotheses and observations.
4. **Query a role, then ground and plan.** The behavioral investigator asks whether the handler bypasses normalization or the default overrides an explicit `False`. MORPH-FL adds both hypotheses to the pool and ties each to a source line and a testable prediction.
5. **Run and assess the checks.** MORPH-FL queries the Python syntax tree. The return on `handler.py:4` uses `config` instead of the predicted `options`, contradicting the bypass hypothesis (−1). The return on `config.py:2` contains the predicted `or True`, supporting the override hypothesis (+1). The evidence ledger records both results. These checks inspect source code without running it.
6. **Monitor progress.** In rounds 2–4, the skeptical, structural and dynamic investigators take turns and repeat the same checks. With no new observations and enough budget left, the adaptive policy clears the role dialogues and progress window, trims the hypothesis pool to the selected portfolio and keeps all observations. The budget does not restart. Round 5 still has both hypotheses and their links to the evidence.
7. **Rank the locations.** Each file gets its highest remaining hypothesis score. BM25 breaks file ties. Functions follow hypothesis scores alone. Here, `normalize()` ranks above `handle()` because `options.get("enabled") or True` turns even an explicit `False` into `True`.

</details>

The **context policy** controls what each LLM request includes and when dialogue resets. A hash-linked audit log stores requests, responses and assessments so you can replay the investigation.

## Context policies

Every policy is a configuration of one controller (`src/morph_fl/search/config.py`), not separate code. Select one with `--variant`:

| Variant | What each request shows / what resets do |
|---|---|
| `stateless_summary` (observation-only) | Report, source excerpts and compact observations; no dialogue, no hypotheses, no resets |
| `no_forgetting` (continuous) | Model state, dialogue and all live hypotheses; no resets |
| `morph` (full adaptive) | Model state and role dialogue; reset and prune when a plateau monitor fires |
| `fixed_reset` | Like `morph`, but resets after every third accepted attempt |
| `coupled_lifecycle`, `transcript_only`, `observation_deletion`, `evict_recall`, … | Alternative retention designs |
| `bm25`, `graph` | LLM-free retrieval controls (files only) |

Run `python -m morph_fl run --help` for the full list. The best-performing configuration, `stateless_summary`, can also be built from the factorial view switches (`show_dialogue`, `show_hypotheses`, `show_interpretation`, `provenance`). In the experiment code this configuration is named `cell_D0H0I0P0R0`.

## Quick start

You need Python 3.11+ and Git. Run all commands from the repository root.

```bash
git clone https://github.com/ai4se4ai-lab/MORPH-FL.git
cd MORPH-FL
python -m venv .venv && source .venv/bin/activate
python -m pip install -e ".[data]"          # add ",inference" for GPU runs, ",analysis" for figures
python -m morph_fl --help
```

**1. Localize one SWE-bench issue on CPU (BM25, no model):**

```bash
python -m morph_fl prepare --out artifacts/quick/data --limit 1 \
    --revision 6ec7bb89b9342f664a54a6e0a6ea6501d3437cc2          # pinned SWE-bench Lite
python -m morph_fl run   --cases artifacts/quick/data/cases.jsonl --out artifacts/quick/bm25.jsonl --variant bm25 --limit 1
python -m morph_fl score --predictions artifacts/quick/bm25.jsonl --labels artifacts/quick/data/labels.jsonl \
    --out artifacts/quick/bm25-scores.csv
```

`prepare` writes the agent's inputs to `cases.jsonl` and the evaluator-only patch labels to `labels.jsonl`. Only `score` reads the labels; the localizer never sees them.

**2. Run the LLM investigation on a CUDA GPU:**

```bash
python -m pip install -e ".[inference,data]"
python -m morph_fl download-model --model Qwen/Qwen2.5-Coder-7B-Instruct \
    --revision c03e6d358207e414f1eca0bb1891e29f1db0e242 --out artifacts/models/qwen7b
python -m morph_fl run --cases artifacts/quick/data/cases.jsonl --out artifacts/quick/obs.jsonl \
    --variant stateless_summary --model artifacts/models/qwen7b --seed 1 --budget 32000 --rounds 16 --limit 1
python -m morph_fl score --predictions artifacts/quick/obs.jsonl --labels artifacts/quick/data/labels.jsonl \
    --out artifacts/quick/obs-scores.csv
```

To compare policies, change `--variant` and give each run its own output file. A run saves its predictions, configuration signature and evidence artifacts. If you resume, cases that already finished with the same configuration are skipped. The experiments used a 7B model in BF16, which fits on one 40 GB GPU slice. For a local model served by Ollama, use `--backend ollama` instead.

## Experiments and where their results are

All experiments run through one runner, `experiments/revision/run.py`. Each task covers one experiment, one model, one seed and one shard. The runner appends one record per investigation to `rows.jsonl` and skips finished records on resume. Every experiment uses Qwen2.5-Coder-7B-Instruct and DeepSeek-Coder-6.7B-Instruct at pinned revisions (`experiments/revision/models.json`) with seeds 1–3.

| Experiment | Question | Issues | Job spec | Analysis output (in git) |
|---|---|---|---|---|
| `e1`, `e2` | Base policies on the initial vs. corrected runtime | `pilot50` | `hpc/experiments/e1.json`, `e2.json` | `docs/JSS/revision/e1`, `e2`, `e1e2_defect.md` |
| `e3` | 16-cell fractional factorial over request components | `pilot50` | `e3.json` | `docs/JSS/revision/e3` |
| `e3b` | Observation-only padded to continuous-context length | `pilot50` | `e3b_*.json` | `docs/JSS/revision/e3b` |
| `e4` | Five alternative retention designs | `pilot50` | `e4.json` | `docs/JSS/revision/e4` |
| `e5` | Forked runs: reset vs. continue at the first trigger | `pilot50` | `e5.json`, `e5probe.json` | `docs/JSS/revision/e5`, `triggers` |
| `e7` | Token budgets of 16k / 48k / 64k | `pilot50` | `e7.json` | `docs/JSS/revision/e7` |
| `e6` | Confirmatory test of five policies | `confirm250` | `e6.json` | `docs/JSS/revision/e6` (`confirmatory.md`, `glmm.md`) |
| `controls` | BM25 and graph retrieval controls | `confirm250` | `e6_controls.json` | in `e6` |
| `e9` | Direct single-request LLM reranking baseline | `confirm250` | `e9.json` | `docs/JSS/revision/e9` |
| replay | Rankings rebuilt from `e6` audit logs: ablations, anytime accuracy | `confirm250` | — (offline) | `docs/JSS/revision/replay`, `audit` |

Subject lists are in `experiments/revision/subjects/`. `pilot50` holds 50 exploratory issues. `confirm250` holds 249 issues from the full SWE-bench test split, chosen to be disjoint from every issue used during development.

Results are kept at three levels:

1. **Raw run records** are in `hpc/fetched/<cluster>/runs/<run_id>/tasks/<i>/out/`. Each task folder holds `rows.jsonl`, the evidence and audit archives, logs and `meta.json`, pulled back from the clusters. This folder is about 900 MB and is **not in git**.
2. **Run index and provenance** are in git: `hpc/results/index.csv` lists every task with its site, node, GPU, job id, elapsed time and output folder. `hpc/ledger/jobs.jsonl` records every `sbatch` submission, and `hpc/runs/<run_id>/run.json` records the spec and git commit of each run.
3. **Analyses** are in git: `docs/JSS/revision/<experiment>/` holds Markdown summaries and CSVs. Figures are written to `docs/JSS/figures/` (`rev_f*_<experiment>.pdf/png`).

Headline confirmatory result (`e6`, 249 new issues × 3 seeds = 747 runs per model and policy; file Top-1 %):

| Model | Continuous | Full adaptive | Fixed reset | Observation-only | BM25 |
|---|---:|---:|---:|---:|---:|
| Qwen2.5-Coder-7B | 43.4 | 44.8 | 44.3 | **53.0** | 39.4 |
| DeepSeek-Coder-6.7B | 38.0 | 37.8 | 36.8 | **45.8** | 39.4 |

Resets did not change accuracy compared with continuous context. Withholding the dialogue and the hypotheses from the request did improve it. See `docs/JSS/revision/e6/summary.md` for Top-5, MRR, function Top-1, tokens, time and the statistical tests.

## Reproducing the results

**From the raw records (no GPU).** With the analysis extra installed and the raw records in `hpc/fetched/`, every table and figure rebuilds from the run records:

```bash
python -m pip install -e ".[analysis]"
python -m experiments.revision.analyze hpc/fetched                  # per-experiment summaries -> docs/JSS/revision/<exp>/
python -m experiments.revision.confirm hpc/fetched                  # pre-registered tests H1–H3 -> docs/JSS/revision/e6/
python -m experiments.revision.glmm    hpc/fetched                  # mixed-effects robustness check
python -m experiments.revision.replay  --jobs 8                     # replays every e6 audit log -> docs/JSS/revision/replay/
python -m experiments.revision.audit   hpc/fetched                  # process diagnostics -> docs/JSS/revision/audit/
python -m experiments.revision.triggers                             # e5 reset triggers
python -m experiments.revision.e9                                   # direct reranking vs. e6 (needs replay output)
python -m experiments.revision.figures hpc/fetched --experiment e6  # figures -> docs/JSS/figures/
python -m experiments.revision.select_cell hpc/fetched              # re-derive the selected E3 cell from e3
```

Records are deduplicated by key, and smoke-run records are ignored. `replay` checks that its rebuilt final ranking reproduces the saved first file of every confirmatory run. Use `git diff docs/JSS/revision` to compare your rebuilt outputs with the committed ones.

**By re-running the experiments (GPU).** First prepare the inputs on a machine with internet access:

```bash
python -m experiments.revision.prepare_subjects pilot50    artifacts/revision-data/pilot50
python -m experiments.revision.prepare_subjects confirm250 artifacts/revision-data/confirm250
python -m morph_fl download-model --model Qwen/Qwen2.5-Coder-7B-Instruct \
    --revision c03e6d358207e414f1eca0bb1891e29f1db0e242 --out artifacts/models/qwen7b
python -m morph_fl download-model --model deepseek-ai/deepseek-coder-6.7b-instruct \
    --revision e5d64addd26a6a1db0f9b863abf6ee3141936807 --out artifacts/models/deepseek7b
```

Then either run one task directly on a GPU machine:

```bash
python -m experiments.revision.run --experiment e6 --subjects confirm250 --model qwen7b --seed 1 \
    --shard 0 --shards 50 --data artifacts/revision-data/confirm250 --models artifacts/models --out artifacts/e6-run
```

or submit the whole job matrix to the cluster as described in the next section. Sampling uses fixed seeds, but GPU generation is not bit-reproducible. New runs will match the committed results statistically, not record for record.

## Running on Compute Canada / Alliance clusters

All experiments ran on four Digital Research Alliance of Canada clusters: **fir**, **narval**, **rorqual** and **nibi**. Each investigation ran on one H100 3g.40gb slice; on narval each used an A100. Everything is driven from your own machine. `hpc/scripts/fleet.py` deploys code, submits Slurm arrays, watches them and fetches the results. It uses only the Python standard library and never handles credentials.

**1. Configure once.** Set `username` and `default_account` in `hpc/config/clusters.json`, or export `ALLIANCE_USER`. Set `"enabled": false` for any cluster you don't use.

**2. Open SSH sessions yourself, once every 12 hours:**

```bash
bash hpc/scripts/ssh-session.sh connect all      # password/key + Duo MFA once per enabled cluster
bash hpc/scripts/ssh-session.sh status all       # check which sessions are alive
bash hpc/scripts/ssh-session.sh close all        # when finished
```

`connect` opens a persistent SSH ControlMaster socket per cluster under `~/.ssh/cm` (override it with `PO_SSH_SOCKET_DIR`) that stays alive for 12 hours. Every later `ssh` and `rsync` call made by `fleet.py` reuses these sockets, so you complete MFA only once per cluster. No password or token is stored. You can also connect to selected clusters only, for example `connect fir narval`. Inside Claude Code, run it from the prompt as `! bash hpc/scripts/ssh-session.sh connect all`; an AI agent can then run the whole fleet workflow below on your sessions without seeing your credentials.

**3. Deploy, submit, watch, fetch:**

```bash
python hpc/scripts/fleet.py doctor                                   # config + live sessions
python hpc/scripts/fleet.py probe                                    # GPUs, queues, fairshare, quotas
python hpc/scripts/fleet.py deploy --sites fir,narval,rorqual        # code snapshot -> $WORK/code/<stamp>
python hpc/scripts/fleet.py deploy --data artifacts/revision-data/confirm250 artifacts/models \
    --sites fir,narval,rorqual                                       # staged once into $WORK/data/<name>
python hpc/scripts/fleet.py setup-env --sites fir,narval,rorqual     # venv on the login node

python hpc/scripts/fleet.py submit --spec hpc/experiments/e6.json --tag e6-smoke --smoke --sites fir
python hpc/scripts/fleet.py watch  --tag e6-smoke --interval 120 --max-hours 1
python hpc/scripts/fleet.py submit --spec hpc/experiments/e6.json --tag e6-full --sites fir,narval,rorqual
python hpc/scripts/fleet.py watch  --tag e6-full
python hpc/scripts/fleet.py retry  --run <run_id>                    # resubmit failed tasks only
python hpc/scripts/fleet.py fetch  --tag e6-full                     # -> hpc/fetched/<site>/runs/..., updates hpc/results/
python hpc/scripts/fleet.py accounting                               # GPU-hours per run
```

Compute nodes have no internet access. Download models and datasets locally or on a login node, then stage them with `deploy --data`. A job spec (`hpc/experiments/*.json`) contains a command template, a matrix such as model × seed × shard, the per-cluster GPU `gres`, the time limit and a smaller smoke variant. Inside a job, `$PO_CODE`, `$PO_DATA` and `$PO_OUT` point to the deployed code, the staged data and the output folder that is fetched back. `fleet.py --help` lists the remaining commands (`status`, `logs`, `efficiency`, `cancel`, `exec`, `clean`, `quota`). For more details, see `hpc/FLEET.md` and the dated log of what ran where in `hpc/STATE.md`. `/scratch` on the clusters is purged after 60 days, so fetch the results back into the repository promptly.

## Repository map

| Path | Content |
|---|---|
| `src/morph_fl/` | The tool: CLI, controller (`search/`), models (`domain/`), program analysis and retrieval, roles and sessions (`agents/`), evidence ledger, metrics |
| `experiments/revision/` | Experiment runner, conditions, subject lists, and all analysis/replay/figure scripts |
| `hpc/` | Fleet controller, SSH sessions, job specs, ledger, run index; fetched raw results (not in git) |
| `docs/JSS/revision/`, `docs/JSS/figures/` | Committed analysis outputs and figures |
| `experiments/pilot/`, `experiments/full/`, `experiments/baselines/` | Earlier preliminary study, larger-study design, restricted Agentless/RGFL adaptations |
| `docs/ARCHITECTURE.md` | Architecture and implementation guide |
| `tests/` | Unit and integration tests |

The earlier preliminary 50-issue, one-seed study can be checked without Python using `node docs/JSS/scripts/analyze_completed_study.mjs` (Node.js 22+).

## Development

```bash
python -m pip install -e ".[dev]"
python -m unittest discover -s tests
bash hpc/scripts/selftest.sh          # static checks of the HPC tooling; submits nothing
```

See [CONTRIBUTING.md](CONTRIBUTING.md). The project uses the [MIT license](LICENSE). Vendored baseline components keep their own licenses; see `src/morph_fl/baselines/vendor/manifest.json`.
