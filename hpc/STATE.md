# HPC state log

Append a dated entry after every working session: Done / Running (run ids, sites) / Failed and why /
Next. Keep it short and factual; it is how the next session (or another agent) resumes.

## 2026-12-04
- Done: installed four-cluster fleet tooling (ssh-session.sh, fleet.py, po_task.sbatch, config/clusters.json) from paper-orchestra-hpc/SHIFT; `fleet.py doctor` config OK, sessions DOWN.
- Preference: fir + narval first, rorqual second, nibi last (`--weights fir=0.4,narval=0.35,rorqual=0.2,nibi=0.05`).
- Running: nothing.
- Next: user runs `bash hpc/scripts/ssh-session.sh connect all`; then probe/deploy/setup-env; experiments per docs/JSS/REVISION_PLAN.md §4/§7.

## 2026-12-04 (later)
- Done: sessions UP on all four; probe OK (account def-mbabaei_gpu); code snapshot `20261204-192824-747807b` deployed 4/4; pilot50 data at `$WORK/data/pilot50` on 4/4 (digests verified); nibi models symlinked at `/scratch/mbabaei/morph-fl/data/models/{qwen7b,deepseek7b,qwen32b}`.
- Specs: hpc/experiments/e1,e2,e3,e4,e5,e7.json (gres: H100 3g.40gb MIG on fir/rorqual/nibi, a100 on narval; 20 GB slices too small for 16k context).
- Running: setup-env on 4 sites (local background); confirm250 data prep locally (50/250).
- Blocked: UFV v12 traces unreachable (no route to host).
- Next: verify ENV_OK; download pinned models to fir/narval/rorqual (login node); `fleet.py submit --spec hpc/experiments/e2.json --tag e2-smoke --smoke --sites fir,narval`; then e1/e2 full with weights.
