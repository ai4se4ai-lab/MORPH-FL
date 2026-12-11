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

## 2026-12-04 (evening)
- Done: setup-env fir/narval/rorqual; models qwen7b+deepseek7b on all 4 sites (pinned, receipt.json); E2 smoke on fir COMPLETED and verified.
- Running: E1 + E2 full on fir (39 tasks each) and rorqual (21 each); smokes e1/e3/e4/e5/e7 (fir), e2/e5 (narval), e2 (rorqual) queued on priority.
- Next: when narval smoke passes, add narval to later submissions; after E1/E2: `fleet.py fetch --tag e2-full`, `python -m experiments.revision.analyze hpc/fetched`, E3b pad = median continuous request chars; submit E3+E4 (fir,narval,rorqual), then E5, E7.

## 2026-12-05
- E2 full ✔ 60/60 (fetched, analyzed). E1: fir 39/39 ✔, rorqual 16/21. e5-probe ✔ (forks verified). narval smokes ✔.
- E3: fir 65/75 done; rorqual 52 and nibi 23 queued. E4: fir 13/30; rorqual, nibi queued.
- Submitted: E3b Qwen `…081541` (pad 6985) and DeepSeek `…081602` (pad 2832); E5 full `e5-full__e5__20261205-081339`; E7 full `e7-full__e7__20261205-081356` — all on fir/narval/rorqual (0.45/0.35/0.2).
- Cancelled: first E3b pair `…081308`/`…081324` (padding doubled by an analysis bug).
- confirm250 deployed 4/4, digests verified. New code snapshot `20261205-081435-4c3a212` (runtime identical to 747807b).

## 2026-12-06

- fir: e3-move 36/40 done; tasks 119, 121–123 were cancelled by a `fleet.py cancel` bug (it ignored `--sites`; fixed). E3b fir share 28/28 done; E4 fir 30/30 done.
- narval: no job started in ~24 h (queue congestion). e3-move tasks 124–149 cancelled there; E5/E7 holds released.
- New runs on fir: `move2__e3__20261206-090153` (E3 tasks 119, 121–149), `move__e4__20261206-090227` (E4 tasks 51–59, moved from nibi).
- fir E5/E7 arrays (8644005, 8644015) stay held until move2 has started.
- fir E5/E7 holds released once all move2 E3 tasks had started (move2 15/30 done at release).
- **E3 complete** (fir + rorqual; 4,800 runs). O* = cell_D0H0I0P0R0; tag `jss-prereg`. E6 waits for the author's deposit.
- 2026-12-07: E4 and E3b complete. E7 fir share (0–44) moved to rorqual (move2__e7__20261207-014522). Remaining: E5 (fir 63 queued, rorqual 7 running), E7 (45 on rorqual), then E6 after the deposit.
- 2026-12-07: E5 complete (fetched; docs/JSS/revision/e5). E7: rorqual move2 30/45 done.
- 2026-12-07: E7 complete (rorqual e7-full 20 + move 35 + move2 45; 2,400 runs; docs/JSS/revision/e7). Only E6 remains; it waits for the deposit.
- 2026-12-08: E6 specs e6.json, e6_controls.json, e6b_qwen32b.json ready (none submitted; deposit first). qwen32b weights staged on fir and rorqual (data/models/qwen32b, revision 381fc969). Submission order after the deposit: smoke e6 + e6_controls on fir and rorqual, then full e6 (fir,rorqual), e6_controls, then e6b_qwen32b smoke + full.
- 2026-12-08: pre-registration deposited, doi:10.5281/zenodo.24979167 (15:31 UTC). E6 unblocked.
- 2026-12-08: Tier B (32B) skipped by author decision; e6b_qwen32b.json kept but marked NOT RUN. qwen32b weights remain on fir/rorqual scratch (62 GB each) and can be deleted.
- 2026-12-08: E6 smoke passed (fir+rorqual). E6 full submitted: e6-full__e6__20261208-085147 (fir 0-149 job 9223742, rorqual 150-299 job 28829673); controls e6-full__e6_controls__20261208-085158 (fir 9223794).
- 2026-12-11: E6 complete (fetched; docs/JSS/revision/e6, confirmatory.md). All experiments done; no jobs running.
