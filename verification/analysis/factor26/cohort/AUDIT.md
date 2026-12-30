# Eligibility for the additional Cube study

26 December 2026. Identifier and length checks only, before screening the initial state. The candidate manifest supplies 640 separate parent episodes from the original OGBench Cube demonstrations. No outcome, action, image or simulator state enters this assignment. The initial-distance rule in the study plan must still be applied to the listed offset once per episode.

## Accounting

The canonical partition key is the first 64 bits of SHA-256 on the three null-separated strings `ogbench/cube_single_expert`, `20260728` and the decimal parent ID, divided by 2⁶⁴. All 10,000 episode lengths are 201. We omit P1 [0,0.7) and P4 [0.9,1). P2 [0.7,0.8) was historically a development partition and P3 [0.8,0.9) supplied previous experiments. Exclusions apply to whole parent IDs, including reserved assignments. Counts removed in each row exclude any already removed above.

| Step | P2 removed | P3 removed | P2 left | P3 left |
|---|---:|---:|---:|---:|
| Canonical master | 0 | 0 | 1,004 | 950 |
| R0 and D1, C1 and I1 excluded by ID | 28 | 11 | 976 | 939 |
| D2, D3 and D4 | 0 | 850 | 976 | 89 |
| E14 and E18 additional development manifests | 29 | 0 | 947 | 89 |
| DTV-EFF1 parents | 320 | 0 | 627 | 89 |
| P1R1 development | 60 | 0 | 567 | 89 |
| P1R1 P4 plus its Cube controller calibration | 10 | 0 | 557 | 89 |
| Current verifier study P4 and earlier hierarchical D75 gate | 0 | 0 | 557 | 89 |
| E19 official SAGE benchmark | 6 | 0 | 551 | 89 |

Only the candidate episodes are new relative to the audited planning, selection and calibration assignments. This does not establish a previously unused partition, new data collection or independence from pretrained world models and normalizers. Present sensitivity by partition. Prior performance on other episodes was known. The two Cube goal variants GPC and GCA reused P1R1 P4 episodes. AnyGoal CubeDiagonal used a different dataset. The 12 hierarchical D75 assignments used the same episode namespace with a different dataset key and were checked separately. In the original 300 verifier Cube episodes, IDs 9750, 9716 and 814 also appeared in the prior SAGE benchmark with different starting offsets. None of the 31 additional P4 parents overlapped that benchmark. We do not change the earlier analyses.

## Files and validation

- `select_cube.py NEW_DIRECTORY` on Prometheus checks source manifests, source summary hashes, the 18 SAGE manifests, and HDF5 episode offsets and lengths. It writes the candidate manifest, tier labels and detailed exclusion counts. `selection/` is the matching local reconstruction from the October DTV-EFF1 preparation archive and the SAGE episode-ID union saved in `sage_episode_ids.json`. To reconstruct locally, use `python -B select_cube.py NEW_DIRECTORY --archive PATH_TO_PACKAGE_TAR` with package 3826f23ccf5ad334. The local variant checks the P1R1 development and P4 manifests by reconstructing their hashes.
- The E19 metadata source is the snapshot `gdp-cem-e19-9f5499887c0d2e1f`, directory `official-sage/data/manifests/cube`, seeds 32, 42, 52 and horizons 25 through 150 by 25. The native reproduction report records all 180 cells run. The SAGE manifest union contains 162 Cube IDs. Only the IDs were read here.
- The two ordering hashes use all 256 bits with separate tags `vt-factor-order-v1` and `vt-factor-step-v1`, each followed by 20261226, cube and the parent ID, separated by null bytes. The start is the step hash modulo 176. The target frame is 24 actions later, with declared offset 25. No replacement offset is allowed. The identifier index starts at 30000 and is separate from the position in a filtered subset.
- Independent read-only regeneration from the Prometheus manifests and local metadata produced the same 640-row candidate file, SHA-256 `eb3e92960e8c8ba0cbfa49749c5a6af32fc084f48963853e0af8d4c615ed07bb`. The two files `cube-confirm.tsv` and `tiers.tsv` are linked by both evaluation index and episode ID.
