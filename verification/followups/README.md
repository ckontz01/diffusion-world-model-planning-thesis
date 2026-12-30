# Additional tests of transition verification

[Return to the study](../README.md) · [Results and compute](../RESULTS.md) · [File checksums](SHA256SUMS.txt)

The two new evaluations reuse earlier starts and controls. The dated plans were written privately before running the new conditions and published after the results were known. All trials use the same definition of success by command 50.

| Analysis | What changed | Records |
| --- | --- | --- |
| [Scripted Cube goals](goal-state/) | A controller produced a target from each of the 300 initially unmet Cube starts. All five conditions ran again. | 4,500 new trials |
| [State reconstruction](goal-state/RESULTS.md) | We scored predicted states separately using a VAE trained without actions. | 1,200 new development and 5,400 new evaluation trials |
| [ACID, round trip and Forward](cube-comparisons/) | Three existing penalties ran on the same recorded goals as the four-input test. | [2,700 new trials](cube-comparisons/trials.csv) |
| [Shifted PushT goals](cube-comparisons/tables/pusht.csv) | We compared the penalties with plain search across controller goals, Antigoal and StackT. | Earlier records |
| [Distance and timing checks](diagnostics/) | We grouped recorded goals by initial distance and checked per-decision planning times. | Earlier records |

The new runs add 12,600 evaluation trials and 1,200 development trials. Do not sum the lengths of the CSV files. Some files include the same reference outcomes so that the analyses can run independently. In particular, the goal and state analysis includes 15,300 earlier evaluation trials.

Run the main verification command from the parent directory after installing its requirements.

~~~sh
python verify.py
~~~

This rebuilds the estimates in the public tables, checks the six rows in the command-gain figure, and writes the new tables under the corresponding subdirectories of `generated/`. The historical five-row tables remain available there as well. The analysis runs offline and needs no GPU. Neural training and simulator replay require external models, data and caches.
