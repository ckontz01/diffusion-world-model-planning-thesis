# How to read the verification records

Run `python verify.py` from the directory above this one. The command checks the published input digests before running the analyses in a temporary directory. It then copies the rebuilt tables and figures into `generated/`. The lighter `python verify.py --checksums-only` command uses only the Python standard library. Leave assertions enabled for the full check.

## Finding an experiment

The dates below refer to internal plans from December 2026. They were made public after the experiments. These files document the order of the work, including amendments and follow-ups informed by earlier results. Their publication provides no independent timestamp for the original decisions.

| Date | What changed | Plan and primary records |
|---|---|---|
| 24 Dec | Initial screen, paired Cube frames, visual DINO-WM check | [Screen](screen.md), [Cube](cube.md), [transfer](transfer.md). See `data/screen.csv`, `data/dev.csv`, `data/dino.csv` and `data/ranks.npz`. |
| 25 Dec | Substitution, masking and separate fits without commands | [Intervention](intervene.md), [direct predictor](direct.md). See `data/intervene.csv` and `data/pooled.csv`. The latter includes the earlier arms. |
| 25 Dec | Direct predictor weight search, random scores and DINO-WM follow-up | [Additional checks](extensions26.md), [weight sweep](data/extensions26/direct-plan.md), [records](data/extensions26/). |
| 26 Dec | Four input conditions on Cube | [Design](factor26/PLAN.md), [cohort](factor26/cohort/AUDIT.md), [initial distances](../audit/cube_distances.csv), [trials](data/factor26/trials.csv). |
| 26 Dec | PushT input conditions and Cube interventions | [Design](inputs26/PLAN.md), [eligibility amendment](inputs26/PUSHT-AMENDMENT.md), [endpoint amendment](inputs26/PUSHT-ENDPOINTS.md), [cohort](inputs26/cohort/AUDIT.md), [records](data/inputs26/). |
| 27 Dec | Earlier PushT starts and external Antigoal and StackT windows | [Design](transfer27/PLAN.md), [records](data/transfer27/). |
| 27 Dec | Cube-Diagonal and PushT weight selection | [Design](follow27/PLAN.md), [records](data/follow27/). |
| 28 Dec | Lower weight on the same Antigoal and StackT starts | [Sensitivity analysis](anygoal28/src/PLAN.md), [records](data/anygoal28/). |

## Units and comparisons

An episode and offset identify a start within a dataset. Use the study, task, goal, start, seed and condition together when matching records. The seed generally identifies a verifier fit and its paired planning draws. The three fits share starts, so the analyses resample starts while keeping the fits together. The paired PushT goals also stay together. The visual DINO-WM checks use a different design. Each analysis script specifies its own comparison family and interval levels.

The four-way experiments use `d_act` for both inputs, `d_free` for the noisy copy alone, `p_act` for commands alone and `p_free` for neither. All four receive the current state. `plain` is CEM without a verifier penalty. The older intervention experiment uses different fits and control labels. The frozen dynamics model always receives the candidate commands.

`success25` and `success50` indicate at least one hit after a command by the specified limit. `t0` records initial satisfaction separately. `weight` is the verifier penalty coefficient. Where present, `plan_sha256` in a trial row identifies a candidate plan, whereas the study-level plan digest in a verification file identifies the written protocol.

Do not sum row counts across files to estimate compute. For example, 1,800 of the 11,700 Cube factorial rows refer to existing outcomes through `reused_from`. The PushT weight comparison marks 3,600 of its 9,000 rows as new through `new_run`. The external sensitivity study adds 3,600 trials to controls from the earlier external run. Its 600 starts were reused.

## Provenance and scope

[Source index](source-index.csv) lists the SHA-256 digest of each distributed input and script, alongside its earlier digest when available. `public_sha256` is the value to check against downloaded files. `archived_sha256` records the earlier internal file and cannot by itself verify the contents of an unpublished copy. The trial outcomes and assignments are unchanged. The only edit to the trial CSVs replaces scheduler identifiers in the `source_run` column of the PushT weight comparison. Job aliases start at 9000001. Allocation records retain elapsed seconds, apply offsets to start and end times and omit node names. Public manifests and dependent checksum fields refer to the distributed copies.

The dated training and evaluation programs are included to document model inputs, sampling and scoring. Cluster launch scripts are excluded. The relative path `research_assets` stands for the original storage location. Retraining and simulation require additional software, checkpoint files, caches and benchmark assets. None are required for offline verification. Frozen checkpoint digests are identifiers for comparing records across studies.

Five [early PushT checksums](inputs26/cohort/history.csv) were recorded with LF line endings. Each archived copy had one CRLF line ending. Converting that line ending to LF reproduced the original checksum in all five cases, before the public redactions. Use the public file index to check the distributed copies. The cohort can be reconstructed from identifier metadata. Original frames and full scheduler logs remain outside the release.
