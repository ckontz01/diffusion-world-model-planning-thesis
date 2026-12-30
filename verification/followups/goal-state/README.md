# Scripted Cube goals and state reconstruction

[Results](RESULTS.md) · [Dated plan](PLAN.md) · [Trial records](data/trials.csv) · [Contrasts and intervals](tables/contrasts.csv) · [Methods and data guide](METHODS.md)

We asked two questions about planning with a frozen LeWorldModel. Does a verifier trained without commands still help when a controller generates the goal? How does scoring a predicted change compare with reconstructing each predicted state?

| Planned comparison on 300 Cube starts | Difference in success, percentage points | 97.5% paired interval |
|---|---:|---:|
| Change in the copy-only advantage over plain search, scripted minus recorded goals | −16.22 | [−21.78, −10.67] |
| Copy-only denoiser minus state VAE on recorded goals, after separate weight selection | +5.78 | [+2.78, +8.89] |

The copy-only verifier raised success by 26.78 points on recorded goals and 10.56 points on scripted goals. The goal images, distances and required motions changed together.

With both penalties at weight 0.25, the lead over the state VAE on Cube shrank to 2.22 points [−0.11, 4.56]. On PushT the order reversed with the choice of weights. The [full results](RESULTS.md) include both weights, both PushT goals, the planned displacement checks and the exploratory height split.

## Reproduce the results

Use a fresh Python 3.10 environment. The two pinned dependencies match the versions used for verification. Run these commands from this directory.

```sh
python -m pip install -r requirements.txt
python verify.py
```

The analysis runs on a CPU using only the bundled data. It checks file digests, reproduces both weight selections, verifies the paired starts and outcomes, and compares the recomputed report and six tables with the included versions. It saves fresh copies and a machine-readable summary in `generated/`. To use another output directory run `python verify.py --out PATH`. For a byte-level check alone use `python verify.py --checksums-only` with the Python standard library.

## What was measured

The 25,200 evaluation rows include 15,300 earlier trials, 4,500 new scripted Cube trials and 5,400 new state VAE trials. Each method uses three fits or matched streams on the same starts. The 1,200 new weight-selection trials are separate. The [compute ledger](tables/compute.csv) covers just the follow-ups, including the pilots and retries.

We knew the earlier results when we designed these studies. We recorded the [plan](PLAN.md) privately on 30 December 2026 and published it after the experiments. Its date is not an independent public timestamp. The height split was chosen after seeing the results. The intervals condition on the fitted networks and selected weights.

[Implementation](implementation/) includes the VAE training and scoring code for inspection. Repeating simulation or training requires external records, caches, software and models. The [data guide](METHODS.md) describes the release boundaries and the relationship to the [earlier analysis](https://github.com/ckontz01/diffusion-world-model-planning-thesis/releases/tag/v1.8.0).
