# Dongdong Hao · Individual contribution statement

Team S · Project code, figure generation, I-80 evaluation and final report

I integrated the numerical work across sections and prepared the final figures and report.

## Work and decisions

I was responsible for the full code package, figure generation and final report. I integrated the shared solvers (fv.py, face_flux), ran the I-80 forecasts (replay.py, forecast) and evaluated sensitivity (audit.py, main). I wrote Sections 4.7-5.1 and prepared Tables 8-12 and Figures 11-15.

[Repository](https://github.com/HDnewb/MTH321-Project3-I80) · [843e41d](https://github.com/HDnewb/MTH321-Project3-I80/commit/843e41d3a32acc59ff2632a67b0bd8f46257c055) · [29d3de0](https://github.com/HDnewb/MTH321-Project3-I80/commit/29d3de0d3f22f5d02c7806d8ecaa525a19cefaad) · [4c635ad](https://github.com/HDnewb/MTH321-Project3-I80/commit/4c635adba8d035a7fd0a139f593b3fee007cb9fa) · [ea77f99](https://github.com/HDnewb/MTH321-Project3-I80/commit/ea77f99b2b6f6caa5d38fb2ee5de8cf5c512dbe5) · [95b436b](https://github.com/HDnewb/MTH321-Project3-I80/commit/95b436bd478a692f1afbe75756510eb0ffbba501)

## A claim I can defend

I tested whether the 60 s lead of signed upwind over Rusanov survived changes in forecast time. With the 600 s calibration and identical targets, upwind led by 2.70 veh/mi. Omitting the 720 s forecast reversed the ranking by 5.68 veh/mi (Figure 15). I limited the conclusion to the five forecasts in this record.

## AI use and independent check

AI assisted with implementation, analysis, figures and writing. The overview initially assigned Rusanov's 11.7% skill to signed upwind. A separate calculation using the pooled errors gives 1 - 81.05/94.82 = 14.5%. I adopted the pooled calculation for the revised figure (Table 8 and Figure 14).

## Team process and limitation

Keji Chen checked the shock reference. Yixun Wu developed the ramp calculation. I coordinated the shared code and combined the results. My role changed from mathematical theory in Project 2 to implementation and evaluation. I proposed repeating the replay on a second day because the nine fits reuse one record.

## Repository evidence

| Contribution | Read the work | Check the result |
|---|---|---|
| Report and interpretation | [Study and findings](README.md) | [Archived page previews](pages/README.md) |
| Numerical methods | [Fluxes and integration](../submission/code/fv.py) | [Five independent tests](../submission/code/test_methods.py) |
| Forecast evaluation | [Replay protocol](../submission/code/replay.py) | [Pooled errors](../submission/code/outputs/pooled.csv) |
| Sensitivity analysis | [Omission calculation](../submission/code/audit.py) | [Errors by omitted time](../submission/code/outputs/omit_one.csv) |
| Overview and checks | [Six-stage diagram](../submission/code/overview.py) | [Independent score checks](../submission/code/verify_scores.py) |
