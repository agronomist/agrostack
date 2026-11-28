---
name: 04-equipment-telemetry-vra
description: Precision agricultural machinery telemetry, ISO 11783 (ISOBUS) / ISOXML parsing & generation, yield monitor cleaning, Variable-Rate Application (VRA) prescription mapping, and sprayer nozzle / solid spreader hydraulic calibration skill for agrostack in strict SI units.
file_names:
  - scripts/isobus_vra_engine.py
  - references/iso11783_ddi_and_nozzle_standards.md
---
# 04-equipment-telemetry-vra: ISO 11783 (ISOBUS), Yield Monitor Cleaning & VRA Calibration

Use this skill whenever parsing or generating ISO 11783-10 (`TASKDATA.XML`) files, cleaning raw combine yield monitor point clouds, compiling zonal Variable-Rate Application (VRA) prescriptions, or calibrating sprayer nozzles and spinner spreaders.

## 1. Combine Yield Monitor Cleaning Pipeline (SI Units: $\text{kg ha}^{-1}$)

Raw combine yield monitor streams suffer from physical transport lag, header pass overlap, speed-change surges, and moisture sensor spikes. `agrostack` enforces a 5-stage deterministic cleaning pipeline:
1. **Transport Flow Delay Shift**: Shift grain mass-flow sensor records backward in time by $\Delta t_{\text{flow}} \in [8, 16]\,\text{s}$ to align elevator optical/impact plate readings with the cutterbar harvest position.
2. **Standard Marketing Moisture Normalization**:
   $$Y_{\text{std}} = Y_{\text{wet}} \times \frac{100 - M_{\text{obs}}}{100 - M_{\text{std}}}$$
   where $M_{\text{std}} = 15.5\%$ for maize/sorghum, $13.5\text{--}14.0\%$ for wheat/barley/rice, and $13.0\%$ for soybean/oilseeds.
3. **Ground Speed & Acceleration Filter**: Drop points where $v < 0.4\,\text{m s}^{-1}$, $v > 3.5\,\text{m s}^{-1}$, or $|\text{d}v/\text{d}t| > 0.6\,\text{m s}^{-2}$ (headland turns and grain-tank unloads).
4. **Effective Swath Width & Pass Overlap Correction**: Filter partial-cut pass remnants where active swath $w_{\text{eff}} < 0.25 \, w_{\text{header}}$.
5. **Local Spatial Outlier Trimming**: Apply Tukey $1.5 \times \text{IQR}$ or median $\pm 3\,\text{MAD}$ filter to remove mechanical sensor surges.

## 2. Variable-Rate Application (VRA) & ISO 11783-10 (`TASKDATA.XML`)

- Prescriptions are emitted in strict SI units:
  - Solid granular fertilizer / seed mass: $\text{mg m}^{-2}$ (ISO 11783 DDI `0006` / `0007`) and $\text{kg ha}^{-1}$ ($1\,\text{kg ha}^{-1} = 100\,\text{mg m}^{-2}$).
  - Liquid spray volume: $\text{mm}^3\text{ m}^{-2}$ (ISO 11783 DDI `0001`) and $\text{L ha}^{-1}$ ($1\,\text{L ha}^{-1} = 100\,\text{mm}^3\text{ m}^{-2}$).
- When `farming_scale == "smallholder"`, emit a parallel 3-zone human-readable field guide ($\text{kg ha}^{-1}$ and $\text{g per } 100\,\text{m}^2$) alongside the digital prescription.

## 3. Hydraulic Nozzle & Implement Calibration Equations

For a boom sprayer operating at application rate $Q_{\text{target}}$ ($\text{L ha}^{-1}$), ground speed $v$ ($\text{m s}^{-1}$), and nozzle spacing $s_{\text{nozzle}}$ ($\text{m}$):
$$q_{\text{nozzle}} \, (\text{L min}^{-1}) = \frac{Q_{\text{target}} \times v \times s_{\text{nozzle}} \times 60}{10000}$$
And pressure scaling across an ISO 10625 orifice follows Bernoulli's square-root law:
$$\frac{q_2}{q_1} = \sqrt{\frac{P_2}{P_1}} \implies P_{\text{req}} \, (\text{kPa}) = P_{\text{ref}} \left(\frac{q_{\text{nozzle}}}{q_{\text{ref}}}\right)^2$$

## Stage-Gate Guardrails

- **GATE-VRA-1**: Operating nozzle pressure $P_{\text{req}}$ must stay within the ISO 10625 droplet-spectrum envelope ($[150, 500]\,\text{kPa}$ for standard flat-fan/low-drift; $[200, 600]\,\text{kPa}$ for air-induction) to prevent off-target drift or boom pattern collapse.
- **GATE-VRA-2**: Prescription rates across all zones must satisfy implement controller turn-down ratio ($Q_{\max} / Q_{\min} \le 2.2$ for non-PWM hydraulic nozzles; $\le 5.0$ for PWM pulse-width modulation).
