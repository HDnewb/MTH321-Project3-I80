# Traffic Flow on I-80
MTH321 Project 3, Team S. Run this reconstructed, AI-assisted implementation offline.

## Reproduce
Unzip first. Use Python 3.12 with the versions in requirements.txt. In a fresh virtual environment run
    python -m pip install -r requirements.txt
    python code/test_methods.py
    python code/run_all.py
The second command runs five independent checks. The third command regenerates the numerical study. From an environment with packages installed no login, data request, Jupyter or GPU is needed. Outputs are overwritten in code/outputs/ and figures/. Keep code/reference_run.txt for comparison. Original timings were measured on Linux x86_64. The full workflow was also checked on macOS arm64. Timings vary. Use ordinary Python without -O because the checks use assertions.

## Data
Source: U.S. Department of Transportation, Federal Highway Administration. Next Generation Simulation (NGSIM) Vehicle Trajectories and Supporting Data (2016), ITS JPO DataHub, https://doi.org/10.21949/1504477 and https://data.transportation.gov/resource/8ect-6jqj.csv . The five-column teaching-window extract code/i80.csv is redistributed as a subset under CC BY-SA 3.0 as specified by the course provenance note, https://creativecommons.org/licenses/by-sa/3.0/ . Changes are column projection, time selection, one-second subsampling, ordering and the derived aggregated panels. Retain the attribution and share-alike terms when redistributing these data. Source query ($query):
select vehicle_id,global_time,local_y,v_vel,lane_id where location='i-80' and global_time >= 1113433200000 and global_time < 1113434100000 and global_time % 1000 = 0 order by global_time,vehicle_id limit 150000

This public extract has its own byte hash. The original teaching CSV has additional fields. Input SHA-256 is b8de1abaedee553256f55aac7abdaabb79b69f09a638700469ec7c7fbd851fc0. Vehicle IDs are trajectory identifiers. Observations after the training cutoff enter later issue states only once observed, or enter scoring and descriptive analyses. Do not fit to the entire window for forecasting.

## Output map
- fv.py implements the seven updates including the signed linear method, MC limiter, WENO-JS reconstruction, and Euler/RK stages. Density is divided by fitted jam density before updates. Courant number uses free speed. No external PDE solver.
- benchmarks.py writes benchmarks.csv for Tables 1–4 and smooth columns of Table 5, with separate space, time, fixed-target and source-free studies. Midpoint source in each cell, exact initial cell means. Its log records the Courant falsifier, linearisation, source and translation tests, and WENO pulse retries. Pulse occupies [0.4,0.6). Table 3 and Figure 3 record one run. Rerun times will change.
- checks.py independently handles open shocks and fans for Tables 4, 4a and 5 in reference_check.csv, Figure 4a in shock.png and Figure 7 with Table 6a in ramp.png and ledger_*.csv. The merge is a synthetic experiment with explicit mainline priority.
- replay.py writes panel.csv and slopes.csv for Table 7 and the 205 transitions to stdout. The support count in size is vehicle-seconds and sum is summed speed in ft/s. k is vehicles/mile and q vehicles/hour. Bins start at zero. Fit bin-centre median flows with at least five cells by unweighted least squares. Each horizon restarts at issue time. Truncate a step only at the beginning and end of the scoring window. Re-starting at every 10 s changes LF diffusion.
- pooled.csv and issues.csv cover Tables 8–11 and Figure 14. cells.csv.gz holds the scored errors, parameters and predictions. profiles.csv contains the full 35 cells for the representative setting and the total variation. subcells.csv supplies the refinement test. See the issue mean vs the pooled MAE in the report. Retries is a cumulative diagnostic per method/issue/calibration, repeated across rows. Never sum this column.
- audit.py saves lags.csv, omit_one.csv, rms.csv, high.csv and the sensitivity plots. Paired bootstrap and minute-block sensitivity use seed 321 in that order. The lag label uses the left edge of a cell. Contour crossings use adjacent sign changes after a centred three-cell mean with complete support. Excluding each issue is descriptive. The high-density subset is retrospective.
- plots.py regenerates the cost, observed panel and all-method comparison. Some original figures in the PDF retain the earlier plotting style. additional_figures.py regenerates figures 2, 4, 5, 6, 9, 10, 11, 12 and 13 from numerical data. Figure 1 is the algorithm diagram. Figures 3, 4a, 7, 8, 14 and 15 correspond to cost, shock, ramp, panel, all and influence respectively. The archive does not typeset the report. overview.py regenerates the opening overview from the panel, shock check and pooled errors. It also draws the time loop (fig01.pdf). The numerical plots are regenerated from the data.
- Scope: the implementation was rebuilt from the report, earlier verification script and public observations. It is not a recovery of the original source repository. AI assistance and human review responsibilities are documented in the report.

## Additional checks and conventions

Run the commands from the directory containing this README. The numerical programs live under code/. The 35 observed cells cover [0,1750) ft and the 90 time intervals cover [0,900) s. Periodic benchmark cells are centred at (j+0.5)/N and omit a duplicate endpoint. Flux arrays have N+1 entries. The initial state has N values. Time stepping is explicit with a shortened last step.

The representative forecast MAEs should round to 43.36, 60.97 and 81.05 veh/mi (absolute tolerance 0.005). Each supported target must have 72 comparisons across nine calibrations and eight predictions including persistence. Check mass to 1e-12 on periodic tests and 1e-8 vehicles on the merge. Run without optimisation so these assertions remain enabled. Table 3 uses the median of three timed solves without plotting or file export.

diagnostics.py adds an L2 grid study with fit standard errors, signed-upwind mass and phase over a unit interval, and an animated shock comparison with step 0.004 and 100 cells. These supplementary diagnostics use their own settings. Figure 5 uses a maximum step of 0.0045 for the shock. The gif traces the analytic front at 0.5 + 0.2t. The manufactured L2 and report L1 fits use different norms.

The project implements the fluxes, reconstruction, stage updates and comparison criteria. NumPy provides array arithmetic, least squares, quadrature and Fourier analysis. pandas groups trajectory records. Matplotlib and Pillow handle rendering. The numerical study uses seed 321 for the two resampling checks.

## Evidence and scope
The opening graphic uses through-lane bins with at least 10 vehicle-seconds. White cells lack support. The shock comparison uses exact cell means and all 100 cells. The six panels run clockwise from the upper left. The verification panel quotes Table 3 reference timings and the 14-step linear mode test, and fits separate space and time slopes from benchmarks.csv. The merge bars give simulated vehicles on the road and ramp at 900 s from the two ledgers. Each forecast percentage is 100 times (1 - best pooled MAE / persistence MAE) at that horizon. The reported setting uses 20 vehicle-seconds and 25 veh/mi bins for calibration. The timing column will change on a fresh machine.

Archived numerical study at https://github.com/HDnewb/MTH321-Project3-I80/commit/843e41d3a32acc59ff2632a67b0bd8f46257c055 . The current submission adds overview.py and verify_scores.py. Running the study generates figures/overview.pdf, figures/overview.png and figures/fig01.pdf locally. These three generated files are omitted from both the Git snapshot and the submission ZIP. The archived report previews predate final edits. Use the submitted PDF for the current report.
verify_scores.py independently recomputes the pooled and leave-one-out comparisons, the combined road and ramp balance, and the one-step linear amplification factors. It runs automatically.
