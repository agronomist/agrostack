---
name: 04-equipment-telemetry-vra
description: Precision agricultural machinery telemetry, ISO 11783 (ISOBUS) / ISOXML parsing & generation, yield monitor cleaning, Variable-Rate Application (VRA) prescription mapping, and sprayer nozzle / solid spreader hydraulic calibration skill for agrostack in strict SI units.
file_names:
  - references/iso11783_ddi_and_nozzle_standards.md
---
# 04-equipment-telemetry-vra: ISO 11783 (ISOBUS), Yield Monitor Cleaning & VRA Calibration

Use this skill whenever parsing or generating ISO 11783-10 (`TASKDATA.XML`) files, cleaning raw combine yield monitor point clouds, compiling zonal Variable-Rate Application (VRA) prescriptions across Córdoba management zones (and Slafer GS30/GS31 floret-rescue windows), or calibrating sprayer nozzles and spinner spreaders in strict SI units.

---

## 1. Combine Yield Monitor Cleaning Pipeline (SI Units: $\text{kg ha}^{-1}$)

Raw combine yield monitor streams suffer from physical transport lag, header pass overlap, speed-change surges, and moisture sensor spikes. Always apply this 5-stage deterministic cleaning protocol:

1. **Transport Flow Delay Shift**: Shift grain mass-flow sensor records ($\dot{m}_{\text{grain}}$, $\text{kg s}^{-1}$) backward in time by $\Delta t_{\text{flow}} \in [8, 16]\,\text{s}$ to align elevator optical/impact plate readings with the cutterbar harvest position.
2. **Instantaneous Wet Yield Conversion to SI ($\text{kg ha}^{-1}$)**:
   $$Y_{\text{wet}} \, (\text{kg ha}^{-1}) = \frac{\dot{m}_{\text{grain}} \, (\text{kg s}^{-1}) \times 10000}{v \, (\text{m s}^{-1}) \times w_{\text{eff}} \, (\text{m})}$$
3. **Standard Marketing Moisture Normalization**:
   $$Y_{\text{std}} \, (\text{kg ha}^{-1}) = Y_{\text{wet}} \times \frac{100 - M_{\text{obs}}}{100 - M_{\text{std}}}$$
   where $M_{\text{std}} = 15.5\%$ for maize/sorghum, $13.5\text{--}14.0\%$ for wheat/barley/rice, and $13.0\%$ for soybean/oilseeds.
4. **Ground Speed, Acceleration & Swath Overlap Filter**:
   - Drop points where ground speed $v < 0.4\,\text{m s}^{-1}$ or $v > 3.5\,\text{m s}^{-1}$, or $|\text{d}v/\text{d}t| > 0.6\,\text{m s}^{-2}$ (headland turns and grain-tank unloads).
   - Drop partial-cut pass remnants where active swath $w_{\text{eff}} < 0.25 \, w_{\text{header}}$ or moisture $M_{\text{obs}} \notin [5\%, 38\%]$.
5. **Local Spatial Outlier Trimming**: Apply Tukey $1.5 \times \text{IQR}$ ($[Q_{25} - 1.5\,\text{IQR}, \; Q_{75} + 1.5\,\text{IQR}]$) to remove mechanical elevator surges.

---

## 2. Variable-Rate Application (VRA) & ISO 11783-10 (`TASKDATA.XML`)

1. **ISO 11783-11 Data Dictionary Identifier (DDI) Resolution**:
   - **Solid Granular Fertilizer / Seed Mass (`DDI 0006` Setpoint / `DDI 0007` Actual)**: Native ISOXML unit is $\text{mg m}^{-2}$, where:
     $$1\,\text{kg ha}^{-1} = 100\,\text{mg m}^{-2} \implies \text{PDV}_{\text{DDI 0006}} = \text{round}\left(100 \times \text{Rate}_{\text{kg/ha}}\right)$$
   - **Liquid Spray Volume (`DDI 0001` Setpoint / `DDI 0002` Actual)**: Native ISOXML unit is $\text{mm}^3\text{ m}^{-2}$, where:
     $$1\,\text{L ha}^{-1} = 100\,\text{mm}^3\text{ m}^{-2} \implies \text{PDV}_{\text{DDI 0001}} = \text{round}\left(100 \times \text{Rate}_{\text{L/ha}}\right)$$
2. **ISO 11783-10 `TASKDATA.XML` Template**:
   ```xml
   <ISO11783_TaskData VersionMajor="4" VersionMinor="3" ManagementSoftwareManufacturer="agrostack" ManagementSoftwareVersion="0.3.0" DataTransferOrigin="1">
     <PDT A="PDT1" B="Urea_46N_Granular_GS31_FloretRescue" />
     <TSK A="TSK-2026-VRA-01" B="VRA_GS31_StemElongation" G="1">
       <TZN A="1" B="ZONE_1_LOW_POTENTIAL_CROSSOVER_CAP">
         <PDV A="0006" B="14000" C="PDT1" /> <!-- 140.0 kg ha^-1 -->
       </TZN>
       <TZN A="2" B="ZONE_2_MEDIUM_POTENTIAL">
         <PDV A="0006" B="19500" C="PDT1" /> <!-- 195.0 kg ha^-1 -->
       </TZN>
       <TZN A="3" B="ZONE_3_HIGH_POTENTIAL_PLASTIC_LIFT">
         <PDV A="0006" B="24500" C="PDT1" /> <!-- 245.0 kg ha^-1 -->
       </TZN>
     </TSK>
   </ISO11783_TaskData>
   ```
3. **Smallholder Scale Adaptation**: When `farming_scale == "smallholder"`, replace `TASKDATA.XML` with a 3-zone human-readable field card ($\text{kg ha}^{-1}$, $50\text{-kg bags ha}^{-1}$, and $\text{grams per } 10\text{-m crop row}$).

---

## 3. Hydraulic Nozzle & Implement Calibration Equations

For a boom sprayer operating at application rate $Q_{\text{target}}$ ($\text{L ha}^{-1}$), ground speed $v$ ($\text{m s}^{-1}$), and nozzle spacing $s_{\text{nozzle}}$ ($\text{m}$):
$$q_{\text{nozzle}} \, (\text{L min}^{-1}) = \frac{Q_{\text{target}} \times v \times s_{\text{nozzle}} \times 60}{10000}$$
Select the ISO 10625 orifice code (`ISO-01` Orange through `ISO-08` White in [`references/iso11783_ddi_and_nozzle_standards.md`](references/iso11783_ddi_and_nozzle_standards.md)) whose reference flow $q_{\text{ref}}$ at $P_{\text{ref}} = 300\,\text{kPa}$ places required pressure inside the drift-safe envelope via Bernoulli's square-root law:
$$P_{\text{req}} \, (\text{kPa}) = 300.0 \times \left(\frac{q_{\text{nozzle}}}{q_{\text{ref}}}\right)^2$$

---

## Stage-Gate Guardrails

- **`GATE-VRA-1`**: Operating nozzle pressure $P_{\text{req}}$ must stay within the ISO 10625 droplet-spectrum envelope ($[150, 450]\,\text{kPa}$ for standard flat-fan/low-drift; $[200, 600]\,\text{kPa}$ for air-induction) to prevent off-target drift or boom pattern collapse.
- **`GATE-VRA-2`**: Zone prescription rates must respect Sadras's **Environmental Crossover Yield ($Y_{\text{crossover}}$)** (reducing rates on Zone 1 dry ridges where plasticity slope $b > 1$ causes haying-off) and controller turn-down limits ($Q_{\max} / Q_{\min} \le 2.2$ for non-PWM hydraulic nozzles; $\le 5.0$ for PWM).
