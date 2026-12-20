# Dongdong Hao · Individual contribution statement

Team S · Final report, numerical implementation and evaluation · [Repository](https://github.com/HDnewb/MTH321-Project3-I80)

## Work and decisions

I prepared the final report and developed the numerical comparison with the assistance described in Section 5.1. I used the same initial profile, boundary information and observation mask for all seven methods. I ran the I-80 replay and reported the error at each horizon alongside the tests with known solutions. Figures 5 and 14 show why the two comparisons give different rankings.

## A claim I can defend

At 60 seconds, signed upwind gave a lower mean absolute error than Rusanov across 147 cells under the representative calibration (81.05 versus 83.75 veh/mi). If the advantage were consistent across forecasts, omitting one issue would preserve the ranking. Removing the 720 s forecast put Rusanov ahead by 5.68 veh/mi. I restricted the conclusion to this sample (Figure 15).

## Writing and layout

I used AI to edit the English and format the report. In the discussion of Figure 15, I revised the wording to specify the forecast horizon and the five issue times. The comparison supports a conclusion about this afternoon on I-80. Section 5.1 records the team's wider use of AI and the checks on the results.

## Team process and limitation

Keji Chen was assigned to review the shock balance and Yixun Wu to analyse the merge and ramp queue. I moved from mathematical theory in Project 2 to numerical implementation and reporting here. In the report I limited the forecast comparison to one afternoon.

## Repository evidence

| Contribution | Read the work | Check the result |
|---|---|---|
| Report and interpretation | [Study and findings](README.md) | [All 35 pages](pages/README.md) |
| Numerical methods | [Fluxes and integration](../submission/code/fv.py) | [Five independent tests](../submission/code/test_methods.py) |
| Forecast evaluation | [Replay protocol](../submission/code/replay.py) | [Pooled errors](../submission/code/outputs/pooled.csv) |
| Sensitivity analysis | [Omission calculation](../submission/code/audit.py) | [Errors by omitted time](../submission/code/outputs/omit_one.csv) |
