# hpc/ — experiments on Alliance clusters (nibi, fir, narval, rorqual)

Created by [paper-orchestra-hpc](https://github.com/ai4se4ai-lab/paper-orchestra-hpc). Everything here
lives in this repository: plans, job specs, submission ledger, and the raw results fetched back
from the clusters. The clusters only hold temporary copies (`/scratch` is purged after 60 days).

## 1. Connect (you, once per 12 h)

```bash
bash hpc/scripts/ssh-session.sh connect all     # password/key + MFA for each enabled cluster
bash hpc/scripts/ssh-session.sh status all
```

The agent never sees your credentials; it reuses these sessions.
In Claude Code you can run it from the prompt with `! bash hpc/scripts/ssh-session.sh connect all`.

## 2. What the agent runs

```bash
python hpc/scripts/fleet.py doctor                       # config + sessions
python hpc/scripts/fleet.py probe                        # GPUs, queue, fairshare, quotas
python hpc/scripts/fleet.py deploy --sites narval        # code snapshot -> WORK/code/<stamp>
python hpc/scripts/fleet.py setup-env --sites narval     # venv on login node (wheelhouse first)
python hpc/scripts/fleet.py submit --spec hpc/experiments/main.json --tag smoke --smoke --sites narval
python hpc/scripts/fleet.py watch --tag smoke --interval 120 --max-hours 1
python hpc/scripts/fleet.py logs --run <run_id> --task 0
python hpc/scripts/fleet.py efficiency --tag smoke       # seff -> right-size time/mem/GPU
python hpc/scripts/fleet.py submit --spec hpc/experiments/main.json --tag full --sites narval,rorqual
python hpc/scripts/fleet.py watch --tag full
python hpc/scripts/fleet.py retry --run <run_id>
python hpc/scripts/fleet.py accounting                   # CPU/GPU-hours for the paper
```

## Layout

| Path | Content | In git? |
|---|---|---|
| `config/clusters.json` | username, account, clusters, modules, sync rules | yes |
| `experiments/PLAN.md` | research questions, design, metrics, decision rules, amendments | yes |
| `experiments/*.json` | job specs (command template, matrix, resources, smoke overrides) | yes |
| `runs/<run_id>/` | generated task scripts + `run.json` (spec, git sha) | yes |
| `ledger/jobs.jsonl` | every submission (site, job id, array, resources, code snapshot) | yes |
| `fetched/<site>/runs/<run_id>/tasks/<i>/` | raw outputs (`out/`), logs, `meta.json` | no (large) |
| `results/` | `index.csv`, `summary.json`, `accounting.json`, analysis outputs | yes |
| `STATE.md` | dated log of what was done, what runs, what is next | yes |

## Writing an experiment command

The command in a job spec runs from the deployed code snapshot. It must write its results to
`$PO_OUT` (fetched back) and should put bulky temporary files in `$PO_TMP` (node-local disk).
Read staged data from `$PO_DATA`. `$PO_SMOKE` is `1` in smoke runs.
Compute nodes have no internet: download datasets/models on your machine or on a login node,
then stage them with `fleet.py deploy --data <path>`.
