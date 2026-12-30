# PushT comparisons on the same starts

[Figure 5 data](figure5.csv) · [Estimates, intervals and reset counts](results.txt) · [Calculation](verify.py)

How much does the model comparison change when the target changes? First group the 800 starts by how far the block initially lies from **its demonstration target** (F). Then evaluate both F and the random-controller goal (M16) on exactly those starts. The [earlier displacement analysis](../rankings/results/geometry.txt) instead groups each goal by its own displacement. Its two groups below 20 pixels have different memberships.

Success means reaching the goal within 50 commands. The table gives visual DINO-WM minus Le-WM under standard CEM, in percentage points. The shift is the M16 difference minus the F difference. The numbers in brackets are pointwise 95% bootstrap intervals.

| Block distance to F | Starts | F | M16 | Shift |
|---|---:|---:|---:|---:|
| Below 20 px | 379 | −17.50 | +13.10 | +30.61 [24.71, 36.64] |
| At least 20 px | 421 | +3.01 | +10.21 | +7.21 [2.38, 12.11] |

These groups were examined after the experiments. The difference in shifts was 23.40 points [15.71, 31.10]. The comparison does not isolate a causal effect of block distance. Pusher displacement, block rotation and contact geometry also vary.

## Reproduce the comparisons

From the supplement root with the [reference environment](../README.md#reproduce-the-analysis) active, run

```sh
python verify.py --geometry-only
```

This checks the file manifest, recomputes all six plotted rows, compares the results with the archived CSV and checks the full numerical report. The default `python verify.py` runs these checks too. To export new copies, choose an unused directory name.

```sh
python geometry/verify.py --output reproduced-geometry
```

To draw the figure, install the optional [plot dependencies](requirements-plot.txt) in the same environment. Plotting uses the DejaVu Sans fonts included with Matplotlib. The numerical checks require only NumPy.

```sh
python -m pip install -r geometry/requirements-plot.txt
python geometry/plot_geometry.py reproduced-geometry/figure5.csv displacement.pdf
```

## How the checks work

- **Start identity.** The script joins [displacements](../rankings/data/displacements.csv), [paired records](../rankings/data/paired.csv) and [trial outcomes](../rankings/data/trials.csv) by start, goal and repetition. It checks episode IDs, offsets, reset flags and first-hit times for 9,600 CEM trials. For the second cohort it also verifies 4,800 shared D9k trials and 4,800 shared D+CEM trials.
- **Uncertainty.** Each of 100,000 draws resamples starts with replacement within each cohort of 400, keeping the three paired blocks together. Group sizes are recomputed in each draw. The random seeds are 2026121617 for pooled CEM comparisons and 2026121503 for the two changes from CEM on F in the second cohort. Intervals use the 2.5th and 97.5th percentiles. The seeds and contrasts match the [numerical report](results.txt).
- **Reset check.** Of 379 starts below 20 pixels, 304 also meet the angle tolerance. One of those already meets the full joint position and angle criterion. Substituting the target pusher position while keeping the block fixed would bring the other 303 within tolerance. This tests the static goal rule. It gives no guarantee that a feasible path will leave the block in place.
- **Relative error reduction.** On the original 400 starts, let p1 be the success rate of one draw and p300 the success rate of D300. We calculate (p300 − p1) / (1 − p1) from the [per-start counts](../original/counts.npz) on F and M16. With the paired resampling seed 734291 from [the original control analysis](../original/controls.py), the change from F to M16 is +8.55 pp [−9.73, 29.38] for Le-WM and −21.06 pp [−30.24, −11.70] for visual DINO-WM. The check compares all four levels and both changes with `exploratory.gain_over_available_improvement` in [controls.json](../original/controls.json).
