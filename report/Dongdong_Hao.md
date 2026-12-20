# Dongdong Hao · Individual contribution statement

Team S · Final report, numerical implementation and evaluation · [Repository](https://github.com/HDnewb/MTH321-Project3-I80)

## Work and decisions

I wrote the final report and implemented the numerical comparison. I used the same initial profile, boundary information and observation mask for all seven methods. I ran the I-80 replay and reported the error at each horizon alongside the tests with known solutions. Figures 5 and 14 show why the two comparisons give different rankings.

## A claim I can defend

At 60 seconds, signed upwind gave a lower mean absolute error than Rusanov across 147 cells under the representative calibration (81.05 versus 83.75 veh/mi). If the advantage were consistent across forecasts, omitting one issue would preserve the ranking. Removing the 720 s forecast put Rusanov ahead by 5.68 veh/mi. I restricted the conclusion to this sample (Figure 15).

## AI assistance and independent check

ChatGPT helped calculate the shock error. Sampling the centre of a cell cut by the shock can exaggerate the error. The independent check in Table 4a uses the exact average. At x = 0.524, the shock divides the cell in a 40:60 ratio, giving 0.4 × 0.15 + 0.6 × 0.65 = 0.45. I reported both references and retained the ranking.

## Team process and limitation

Keji Chen was assigned to review the shock balance and Yixun Wu to analyse the merge and ramp queue. I moved from mathematical theory in Project 2 to numerical implementation and reporting here. In the report I limited the forecast comparison to one afternoon.

## Repository evidence

The three commits below record archived versions. Select a file in the last column to examine the evidence directly.

| Commit | Scope | Read online |
|---|---|---|
| [4325765](https://github.com/HDnewb/MTH321-Project3-I80/commit/43257657483dce3a60705399adb48fd9bb0ff7b8) | Initial 35-page report snapshot | [Study and results](README.md) |
| [843e41d](https://github.com/HDnewb/MTH321-Project3-I80/commit/843e41d3a32acc59ff2632a67b0bd8f46257c055) | Numerical study, tests and results | [Seven methods](../submission/code/fv.py) · [Replay](../submission/code/replay.py) · [Checks](../submission/code/test_methods.py) |
| [0391bd8](https://github.com/HDnewb/MTH321-Project3-I80/commit/0391bd8772d94948d446c8be333073dbc34447a3) | Cover and contribution form details | [Current statement on page 35](pages/README.md#page-35) |

The completed contribution text was added after these snapshots. The signature and date are pending. [Shock reference values](../submission/code/outputs/reference_check.csv) · [Leave-one-out scores](../submission/code/outputs/omit_one.csv)
