# HPC state log

Append a dated entry after every working session: Done / Running (run ids, sites) / Failed and why /
Next. Keep it short and factual; it is how the next session (or another agent) resumes.

## 2026-12-04
- Done: installed four-cluster fleet tooling (ssh-session.sh, fleet.py, po_task.sbatch, config/clusters.json) from paper-orchestra-hpc/SHIFT; `fleet.py doctor` config OK, sessions DOWN.
- Preference: fir + narval first, rorqual second, nibi last (`--weights fir=0.4,narval=0.35,rorqual=0.2,nibi=0.05`).
- Running: nothing.
- Next: user runs `bash hpc/scripts/ssh-session.sh connect all`; then probe/deploy/setup-env; experiments per docs/JSS/REVISION_PLAN.md §4/§7.
