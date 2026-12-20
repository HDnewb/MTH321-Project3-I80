# 吴逸勋 · Individual contribution statement

Team S · Merge simulation lead · Student ID 2144703 · [Repository](https://github.com/HDnewb/MTH321-Project3-I80)

Assigned review role: receiving supply, queue storage and the two cases in Figure 7.

## Work and decisions

I led the synthetic merge check, which separates road storage from the ramp queue. The test is a 1.2 km road with 120 cells, a 0.2 s step, free speed 72 km/h and jam density 120 veh/km. The mainline carries 1,080 veh/h and has priority at 0.50 km. The ramp receives 540 veh/h and can admit vehicles only up to its meter cap. From 180 to 660 s the exit passes at most 1,020 veh/h. Only the meter cap differs between the two cases: 540 and 180 veh/h.

I reviewed the two outcomes in Figure 7 and Table 6a. With the 540 veh/h cap, the cell just upstream of the ramp first reaches 60 veh/km at 516 s; with the 180 veh/h cap it stays below 60 veh/km. At 900 s the tighter cap leaves 12.7 fewer vehicles on the road and 52.6 more in the ramp queue. The run checks road and ramp storage separately; the road balance residual stays below 10^-8 vehicles.

## A claim I can defend

The claim is that a lower meter cap can keep the downstream queue from reaching the merge in this controlled test; it does not establish that metering shortens total delay or that drivers on I-80 would respond in the same way. A road-only count would favour the tighter cap by 12.7 fewer vehicles at 900 s. Including the 52.6 additional vehicles waiting on the ramp reverses that reading of the result. The I-80 extract contains 205 observed transitions from lane 7 into the through lanes, but no counterfactual meter settings, so it cannot identify the causal effect of a ramp meter. I limited the conclusion to the synthetic experiment.

## Personal AI use, independent check and decision

I used AI to help draft and tighten this statement and to cross-check the reported values against `checks.py` and the two CSV ledgers. I checked the storage balance independently before accepting the wording. I rejected any reading of the ramp experiment as an operational forecast or as evidence of driver response on I-80. Section 5.1 of the report records the team's wider AI use and checks.

## Teammates' contributions, role rotation and limitation

Keji Chen reviewed the shock balance and Dongdong Hao prepared the report and numerical comparison. I took the merge simulation lead; the repository handover is recorded in `report/README.md` and `report/Dongdong_Hao.md`. The limitation I raised is the absence of measured ramp inflows and driver response in the I-80 extract: the simulation can account for where vehicles wait, but it cannot show whether a real meter setting would reduce travel time.

## Repository evidence

| Contribution | Read the work | Check the result |
|---|---|---|
| Report record | [Full report commit 4325765](https://github.com/HDnewb/MTH321-Project3-I80/commit/4325765) | [Cover and student IDs commit 0391bd8](https://github.com/HDnewb/MTH321-Project3-I80/commit/0391bd8) |
| Merge setup and checks | [checks.py](../submission/code/checks.py) | [Reference run](../submission/code/reference_run.txt) |
| Ramp cases and Figure 7 | [Ramp storage section](README.md#ramp-storage) | [Figure 7 page](pages/README.md#page-18) |
| Queue storage at 900 s | [540 veh/h ledger](../submission/code/outputs/ledger_540.csv) | [180 veh/h ledger](../submission/code/outputs/ledger_180.csv) |
| Solver and test package | [Commit 843e41d](https://github.com/HDnewb/MTH321-Project3-I80/commit/843e41d) | [Ramp figure](../submission/figures/ramp.png) |