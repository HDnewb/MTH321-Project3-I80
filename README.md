# Traffic Flow on I-80

MTH321 · Project 3 · Team S · Keji Chen, Yixun Wu and Dongdong Hao

**[Read the report](report/README.md)** · **[吴逸勋’s contribution](report/Yixun_Wu.md)** · **[Dongdong Hao’s contribution](report/Dongdong_Hao.md)** · [All 35 pages](report/pages/README.md) · [Reproduce the study](submission/README.md)

Does resolving a shock more sharply improve a traffic forecast? On a 100-cell test, Godunov produced a transition 1.63 cells wide and classical Lax–Friedrichs 8.20 cells wide. On I-80, Lax–Friedrichs had the lowest 10-second error. The preferred method changed with the forecast horizon.

| Horizon | Lowest mean absolute error | Method | Eligible cells |
|---|---:|---|---:|
| 10 s | 43.36 veh/mi | Classical Lax–Friedrichs | 160 |
| 30 s | 60.97 veh/mi | Rusanov | 160 |
| 60 s | 81.05 veh/mi | Signed upwind | 147 |

These figures pool five forecast times under one calibration. Removing the forecast issued at 720 s puts Rusanov ahead of signed upwind by 5.68 veh/mi at 60 seconds. [All calibration results](submission/code/outputs/pooled.csv) · [Omission analysis](submission/code/outputs/omit_one.csv)

## Inspect the evidence

| Question | Source | Evidence |
|---|---|---|
| How were the seven methods implemented? | [Fluxes and time integration](submission/code/fv.py) | [Independent tests](submission/code/test_methods.py) |
| How was convergence measured? | [Refinement study](submission/code/benchmarks.py) | [Errors and timings](submission/code/outputs/benchmarks.csv) |
| Which shock reference was used? | [Exact solutions](submission/code/checks.py) | [Centre versus cell average](submission/code/outputs/reference_check.csv) |
| Were future observations excluded? | [Calibration and replay](submission/code/replay.py) | [Issue-level errors](submission/code/outputs/issues.csv) |
| How sensitive were the rankings? | [Sensitivity analysis](submission/code/audit.py) | [Cell-level scores as text](report/scores/README.md) |

[吴逸勋’s contribution evidence](report/Yixun_Wu.md#repository-evidence) · [Dongdong Hao’s contribution evidence](report/Dongdong_Hao.md#repository-evidence) · [Figures and animation](submission/figures)
