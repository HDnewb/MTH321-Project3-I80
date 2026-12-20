# Traffic Flow on I-80

Keji Chen, Yixun Wu and Dongdong Hao · Team S

[Full report by page](pages/README.md) · [吴逸勋’s statement](Yixun_Wu.md) · [Dongdong Hao’s statement](Dongdong_Hao.md) · [Data and reproducibility](../submission/README.md)

## What moves upstream?

Cars travel downstream, yet the back of a queue can move upstream. In the Lighthill–Whitham–Richards model, the speed of a small disturbance is the derivative of the flux. We use the following equilibrium law for the replay.

$$
\rho_t + q(\rho)_x=0,\qquad q(\rho)=v_f\rho(1-\rho/\rho_{\max}),\qquad q'(\rho)=v_f(1-2\rho/\rho_{\max}).
$$

Above half the jam density the derivative is negative. To ask whether a particular disturbance could be tracked, we looked for crossings of 500 veh/mi. Only 9 of 90 intervals had a unique crossing in the search region. We therefore compared predicted density with later observations directly. [Model](pages/README.md#page-4) · [Tracking analysis](pages/README.md#page-22)

## From classroom methods to reconstruction

A finite-volume cell gains vehicles through its left face and loses them through its right face. In the source-free case the shared face flux gives

$$
U_j^{n+1}=U_j^n-\frac{\Delta t}{h}(F_{j+1/2}^n-F_{j-1/2}^n).
$$

Signed upwind follows the sign of the wave speed. Classical Lax–Friedrichs uses a dissipative speed of $h/\Delta t$, while Rusanov uses $v_f$. A shorter step therefore increases the averaging in classical LF. Lax–Wendroff improves smooth-wave accuracy but can produce new extrema at a jump.

Godunov selects the entropy solution at each interface. MUSCL limits slopes before evaluating the flux. WENO5 weights several stencils using smoothness indicators. The latter two methods also change the time integrator, so their measured gains include both changes. [Derivations](pages/README.md#page-5) · [Stability](pages/README.md#page-8) · [Algorithm](pages/README.md#page-10)

## Verification against known solutions

At a fixed error target of $5\times10^{-5}$ on the manufactured wave, the first qualifying grids had 2,560 cells for Rusanov, 640 for Godunov and 40 for MUSCL. The separate space and time refinements are reported in Tables 1–3. [Convergence and cost](pages/README.md#page-12)

The shock from 0.15 to 0.65 travels at speed 0.20. At time 0.12 it lies at 0.524. In the cell from 0.520 to 0.530 the exact mean is 0.45 and the centre sample is 0.65. Switching to cell averages reduces the Godunov error from 0.002237 to 0.000237. [Table 4a](../submission/code/outputs/reference_check.csv)

![Smooth wave, shock and rarefaction](../submission/figures/fig05.png)

For the expansion from 0.8 to 0.2, both end states carry flux 0.16. Lax–Wendroff leaves the jump stationary in this test. Godunov selects the maximum flow of 0.25 at the interface, initiating the expansion. Mass conservation alone would miss this failure. [Five-method comparison](pages/README.md#page-15)

## Ramp storage

A separate simulated merge tests where vehicles wait. At 900 s the tighter metering cap leaves 12.7 fewer vehicles on the road and 52.6 more in the ramp queue. The I-80 record contains 205 observed transitions from lane 7 into the through lanes. It cannot tell us how drivers would have responded to a different meter setting. [Controlled experiment](pages/README.md#page-18) · [Recorded entries](pages/README.md#page-23)

## Observed I-80 replay

The FHWA NGSIM extract contains 122,661 one-second samples from 2,052 vehicle IDs. The six through lanes are aggregated over 35 cells of 50 ft and 90 intervals of ten seconds. We fit the flux on the first 600 seconds, then issue forecasts at 600, 660, 720, 780 and 840 seconds. Each solver sees the same initial profile and held boundary densities. [Data source and calibration](pages/README.md#page-19)

![Observed density and flow on I-80](../submission/figures/panel.png)

The density band near 750 s coincides with reduced flow in part of the upstream section. Missing cells limit the distance over which a single feature can be followed.

The table gives pooled mean absolute errors in veh/mi with a calibration threshold of 20 vehicle-seconds and bin width of 25 veh/mi. LF denotes classical Lax–Friedrichs and LW denotes Lax–Wendroff.

| Horizon | Persistence | LF | Rusanov | Upwind | LW | Godunov | MUSCL | WENO5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 s | 54.45 | 43.36 | 44.23 | 51.00 | 53.25 | 49.13 | 49.95 | 50.19 |
| 30 s | 80.98 | 61.30 | 60.97 | 72.53 | 76.89 | 68.37 | 68.67 | 68.56 |
| 60 s | 94.82 | 89.26 | 83.75 | 81.05 | 94.40 | 88.33 | 86.77 | 86.99 |

At 60 s, signed upwind leads in all nine calibrations. These calibrations reuse the same five forecasts. Omitting either the 660 s or 720 s forecast reverses the advantage over Rusanov at the representative calibration. The data support a conclusion about this afternoon. A second day would test how well the ranking transfers.

[Cell-level scores](scores/README.md) · [Sensitivity to issue time](pages/README.md#page-29) · [AI use and verification](pages/README.md#page-31) · [References](pages/README.md#page-32)
