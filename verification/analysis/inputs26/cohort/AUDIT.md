# PushT assignments for the input experiment

26 December 2026. **Use only `push.tsv` for execution.** Its SHA-256 is `c665919583fe1fab514334735de72ad35429dccf9ae9ba430dcab892e69d8dbf`. The two goals F and M16 share one fixed start per selected parent. No action, observation, reward, reset-success flag, learned score or trial outcome was used to choose these starts.

## Why the population changed

The earlier proposal to exclude every previously queried parent gave **zero** eligible P3 episodes. We checked both strata of the historical candidate pool (9000007) against the source and target episode arrays and the corresponding aggregate of physical executions (9000008). All 1,810 P3 episodes occur in both roles. There were 3,072 candidates in 48 pools of 64, five executions per candidate, 15,360 executions in total. The historical pool measured individual candidates. Its membership is an exposure, even for an episode that never supplied a closed-loop test.

The revised rule permits membership in that pool and the unrelated E6 data control that used the P3 demonstrations to train action proposers. The E6 control used all 179,748 available windows, consistent with 224,998 frames and 1,810 episodes of length greater than 25. See `p1r1/e6_build.py` and `docs/p1r1/STAGE2-HYPOTHESES.md` in the project archive. All selected parents had these historical exposures. This sample can test the four verifier inputs on previously untested pairs of endpoints. It cannot establish independence from historical source data, the pretrained dynamics model or preprocessing.

## Assignment accounting

Use the canonical PushT episode metadata with its 51 pre-partition exclusions P0. Of 18,685 total parents, 1,810 are labeled P3 with more than 25 frames. The first 64 bits of the SHA-256 digest of `pusht_expert_train`, `20260728` and decimal parent ID, divided by 2⁶⁴, fall in [0.8, 0.9) for these episodes. Strings in each hash are separated by a single null byte. The HDF5 episode lengths and offsets agree with the canonical master. Counts removed below are incremental, so an episode is only counted at the first exclusion that applies.

| Step | Removed | Remaining |
|---|---:|---:|
| Canonical P3 | 0 | 1,810 |
| Historical D2, D3 and D4 assignments | 850 | 960 |
| Earlier hierarchical planning queries, including stratum 3 | 12 | 948 |
| Controller calibration | 14 | 934 |
| Other recorded assignments, including below | 0 | 934 |
| Conservative exclusion of matching local IDs in 18 SAGE manifests | 25 | 909 |
| Conservative exclusion of matching local IDs in AnyGoal test files | 13 | 896 |
| Proposed start was an earlier replay source | 12 | 884 |
| Further overlaps of proposed start or F goal with either previous endpoint | 46 | 838 |
| First 300 in fixed order |  | 300 selected |

The other assignments include valid, reserved and invalidated R0/D1/C1/I1 queries, P2 development and screening pools, E14 and E18 manifests, DTV-EFF1, hierarchical P4 query IDs, the P1R1 development and confirmation lists, controller variants, additional planning exclusions and the December verifier development and confirmation cohorts. E19 SAGE uses local test episode IDs. AnyGoal StackT and Antigoal use their own files. Equal numbers across these datasets need not identify the same trajectory, so the two precautionary steps are conservative. Independent synthetic reset lists indexed solely by reference number have no demonstration parent ID to join.

## Ordering and endpoint audit

Sort parents by the full SHA-256 digest of `vt-push-order-v1`, `20261226`, `pusht`, decimal parent ID. For each parent give the same four inputs with tag `vt-push-step-v1` to SHA-256 and reduce the big-endian integer modulo (length − 25). Take that one offset only. F is the frame 24 steps later in a 25-frame window. M16 is the controller outcome at step 16 from that start and must be generated and checked by the paired-goal preparation code. No initially-met filter or alternative offset is allowed. A failed preparation check requires investigation with these same assignments.

Before testing, an initial proposal excluded exact replay source matches only. Its first 300 contained eight proposed starts matching old targets, five F goals matching old sources and four F goals matching old targets. These 17 overlaps covered 16 parents. The original, unused proposal is retained in `provenance/initial.tsv` with SHA-256 `ad97495e3d71c4b04a3425fe45a392aef02e23c3062d21b6339abd52f4f2f7e1`. Its audit and source version are stored alongside it. The amended rule excludes the entire parent for **any** of the four possible endpoint coincidences in the full ordered population, then takes the first 300 survivors unchanged. No new start or demonstration goal is a replay source or target. This checks exact frame indices, not visual similarity, neighboring windows, or the simulated controller outcome. Selection was finalized before testing these assignments.

## Verification

Run `python -B select_push.py` in this directory to recompute the assignments and compare both outputs byte for byte. `python -B select_push.py --write NEW_DIRECTORY` writes to unused filenames. The final rows use indices 40000 through 40299 with six consecutive shards of 50. The row digest covers the task and offset under the vt-row tag. The ordering uses the separate hash above.

`metadata.json` records lengths, source and target IDs and frame numbers, project assignment lists, manifest digests and aggregate replay coverage. `collect_metadata.py` reads the corresponding identifier fields from the project root on Prometheus using Python with h5py and emits JSON on standard output. It verifies source and target array hashes against the original pool manifest and compares those episode arrays to the execution aggregate. `legacy.json` records the archived role inventory and previous additional exclusions. `collect_legacy.py PACKAGE_TAR OTHER_EXCLUSIONS_JSON` reads the October DTV-EFF1 preparation package 3826f23ccf5ad334 and the December campaign's other_exclusions.json. Both collectors retrieve assignment metadata only. The offline selection check uses the frozen copies with their recorded digests. The historical generator in `provenance` expects these two inputs beside it if run in a separate scratch directory. The old proposal is not an alternate evaluation cohort.

