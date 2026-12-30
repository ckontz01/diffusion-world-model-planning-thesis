# Comparator implementation

These are the Cube runner and scoring adapters used for this evaluation. They extend the earlier four-input runner with ACID and Forward from the original screen and a path to the fitted round-trip network. As in the original release, paths and internal artifact identifiers use public aliases. The RTC module defines the inverse network and score. We used the original fitted models without retraining or selecting new weights.

For each of three seeds, split the 300 ordered starts into six successive slices of 50. For each slice run each arm separately on the same frozen render bank and opening proposals used by the earlier four-input test. The arm and weight arguments were `acid:0.50`, `rtc:0.25` and `forward:0.10`. Each row of the [allocation table](../compute.csv) identifies a half-open offset range and the model digests. The [trial records](../trials.csv) include opening candidate, cost and render hashes. The analysis checks them against the previous test.

This snapshot documents the simulator interface. The CPU analysis does not import it. Running simulations also requires the upstream simulator and model environments, source trajectories, pinned renders, pretrained verifier checkpoints, and the original runtime modules. None are part of the paired statistical test.
