---
name: 04-equipment-telemetry-vra
description: Precision agricultural machinery telemetry, ISO 11783 (ISOBUS) / ISOXML parsing & generation, yield monitor cleaning, Variable-Rate Application (VRA) prescription mapping, planter singulation & emergence uniformity calibration (preventing dominated-plant barrenness PGR_s < PGR_barren), sprayer nozzle hydraulic calibration, and machinery field capacity, ownership vs. custom-hire break-even & VRA payback economics skill for agrostack in strict SI units.
file_names:
  - references/iso11783_ddi_and_nozzle_standards.md
---
# 04-equipment-telemetry-vra: ISO 11783 (ISOBUS), Yield Monitor Cleaning, Seeding Uniformity & VRA Calibration

Use this skill whenever parsing or generating ISO 11783-10 (`TASKDATA.XML`) files, cleaning raw combine yield monitor point clouds, calibrating planter singulation/downforce to prevent **dominated-plant barrenness**, compiling zonal Variable-Rate Application (VRA) prescriptions across management zones (and GS31 floret-rescue windows), or calibrating sprayer nozzles and spinner spreaders in strict SI units.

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

## 2. Planter Singulation, Downforce & Emergence Uniformity Gate (Row-Crop VRA Seeding)

In non-tillering row crops (**maize, sunflower**), pushing Variable-Rate Seeding (`DDI 0010`, $\text{seeds m}^{-2}$) to high populations ($8.5\text{--}10.5\text{ plants m}^{-2}$) without controlling **plant-to-plant stand uniformity** backfires:
1. **Minimum Mean Plant Growth Rate Guardrail ($\overline{\text{PGR}}_s \ge 1.45 \times \text{PGR}_{\text{barren}}$)**:
   At target seeding density $D_{\text{plants}}$ ($\text{plants m}^{-2}$) in a zone with critical-window crop growth rate $\text{CGR}_{\text{crit}}$ ($\text{g m}^{-2}\text{ d}^{-1}$):
   $$\overline{\text{PGR}}_s = \frac{\text{CGR}_{\text{crit}}}{D_{\text{plants}}} \quad (\text{g plant}^{-1}\text{ d}^{-1})$$
   Never prescribe a VRA seeding density where $\overline{\text{PGR}}_s < 1.45\text{ g plant}^{-1}\text{ d}^{-1}$ in maize (where $\text{PGR}_{\text{barren}} \approx 1.0\text{ g plant}^{-1}\text{ d}^{-1}$), especially in `ZONE_1_LOW_POTENTIAL` dry ridges.
2. **Planter Speed, Singulation & Furrow Depth Uniformity**:
   - A seedling emerging **$2\text{--}3\text{ days}$ late** (from shallow dry-soil placement, residue hair-pinning, or gauge-wheel bounce at high planter ground speed $> 2.8\text{ m s}^{-1}$ without active brush/belt delivery) becomes a **dominated plant** whose $\text{PGR}_s$ falls below $\text{PGR}_{\text{barren}} = 1.0\text{ g plant}^{-1}\text{ d}^{-1}$, producing a barren stalk.
   - Because hyperbolic curve ($KN_p$ vs. $\text{PGR}_s$) plateaus at the top, **the adjacent dominant plant cannot add enough kernels to compensate for a barren neighbor**.
   - Enforce: Singulation $\ge 98.5\%$, intra-row spacing $\text{CV}_{\text{spacing}} \le 20\%$, and active downforce margin $350\text{--}550\text{ N}$ to ensure uniform moisture-line seed depth ($4.5\text{--}6.0\text{ cm}$).

---

## 3. Variable-Rate Application (VRA) & ISO 11783-10 (`TASKDATA.XML`)

1. **ISO 11783-11 Data Dictionary Identifier (DDI) Resolution**:
   - **Solid Granular Fertilizer / Seed Mass (`DDI 0006` Setpoint / `DDI 0007` Actual)**: Native ISOXML unit is $\text{mg m}^{-2}$, where $1\,\text{kg ha}^{-1} = 100\,\text{mg m}^{-2}$.
   - **Liquid Spray Volume (`DDI 0001` Setpoint / `DDI 0002` Actual)**: Native ISOXML unit is $\text{mm}^3\text{ m}^{-2}$, where $1\,\text{L ha}^{-1} = 100\,\text{mm}^3\text{ m}^{-2}$.
   - **Seed Count per Area (`DDI 0010` Setpoint)**: Native ISOXML unit is $10^{-3}\text{ seeds m}^{-2}$ ($1\text{ seed m}^{-2} = 10,000\text{ seeds ha}^{-1} = 1000\text{ in DDI 0010}$).
2. **ISO 11783-10 `TASKDATA.XML` Template**:
   ```xml
   <ISO11783_TaskData VersionMajor="4" VersionMinor="3" ManagementSoftwareManufacturer="agrostack" ManagementSoftwareVersion="0.4.0" DataTransferOrigin="1">
     <PDT A="PDT1" B="Urea_46N_Granular_GS31_FloretRescue" />
     <TSK A="TSK-2026-VRA-01" B="VRA_GS31_StemElongation" G="1">
       <TZN A="1" B="ZONE_1_LOW_POTENTIAL_CROSSOVER_CAP">
         <PDV A="0006" B="14000" C="PDT1" /> <!-- 140.0 kg ha^-1 -->
       </TZN>
       <TZN A="2" B="ZONE_2_MEDIUM_POTENTIAL">
         <PDV A="0006" B="19500" C="PDT1" /> <!-- 195.0 kg ha^-1 -->
       </TZN>
       <TZN A="3" B="ZONE_3_HIGH_POTENTIAL_80PCT_CEILING">
         <PDV A="0006" B="24500" C="PDT1" /> <!-- 245.0 kg ha^-1 -->
       </TZN>
     </TSK>
   </ISO11783_TaskData>
   ```

---

## 4. Hydraulic Nozzle & Implement Calibration Equations

For a boom sprayer operating at application rate $Q_{\text{target}}$ ($\text{L ha}^{-1}$), ground speed $v$ ($\text{m s}^{-1}$), and nozzle spacing $s_{\text{nozzle}}$ ($\text{m}$):
$$q_{\text{nozzle}} \, (\text{L min}^{-1}) = \frac{Q_{\text{target}} \times v \times s_{\text{nozzle}} \times 60}{10000}, \quad P_{\text{req}} \, (\text{kPa}) = 300.0 \times \left(\frac{q_{\text{nozzle}}}{q_{\text{ref}}}\right)^2$$

## 5. Machinery Field Capacity, Ownership vs. Custom-Hire Economics & VRA Payback

Never justify buying machinery or precision-ag hardware on agronomic yield claims alone—evaluate capacity, annual fixed vs. variable cost, custom-hire alternatives, and timeliness penalties:

1. **Effective Field Capacity ($C_{\text{eff}}$, exact geometry)**:
   $$C_{\text{eff}} \, (\text{ha hr}^{-1}) = \frac{v_{\text{km/h}} \times w_{\text{m}} \times E_f}{10} = 0.36 \times v_{\text{m/s}} \times w_{\text{m}} \times E_f$$
   where $w_{\text{m}}$ is working width ($\text{m}$) and $E_f \in (0, 1]$ is field efficiency (accounting for headland turns, refills, and overlaps; state $E_f$ explicitly rather than assuming $1.0$).
2. **Annual Fixed Ownership Cost ($F_{\text{annual}}$) & Break-Even Area vs. Custom Hire ($A_{\text{BE}}$)**:
   $$F_{\text{annual}} = \underbrace{\frac{P_{\text{purchase}} - S_{\text{salvage}}}{L_{\text{yr}}}}_{\text{Depreciation}} + \underbrace{r \cdot \frac{P_{\text{purchase}} + S_{\text{salvage}}}{2}}_{\text{Interest / Opportunity Cost}} + C_{\text{taxes,ins,housing}}$$
   $$A_{\text{BE}} \, (\text{ha yr}^{-1}) = \frac{F_{\text{annual}}}{P_{\text{custom}} - V_{\text{ha}}} \quad (\text{for } P_{\text{custom}} > V_{\text{ha}})$$
   where $V_{\text{ha}}$ ($\text{currency ha}^{-1}$) is variable operating cost (fuel + lubrication + repair/maintenance + operator labor per ha) and $P_{\text{custom}}$ is the local custom-hire rate ($\text{currency ha}^{-1}$). If $A_{\text{farm}} < A_{\text{BE}}$, ownership only beats custom hire if **timeliness cost avoided** ($C_{\text{late}}$ from [`05-field-ops-logistics`](../05-field-ops-logistics/SKILL.md), Section 4) exceeds the annual cost gap $(A_{\text{BE}} - A_{\text{farm}})(P_{\text{custom}} - V_{\text{ha}})$.
3. **VRA / Precision-Hardware Payback Gate**:
   $$\text{Payback (yr)} = \frac{C_{\text{upgrade}}}{A_{\text{treated}} \cdot \Delta \text{NR}_{\text{ha}} - C_{\text{sub+maint}}}$$
   Always subtract recurring software/RTK subscriptions and sensor maintenance ($C_{\text{sub+maint}}$) and test whether realistic strip-trial net return $\Delta \text{NR}_{\text{ha}}$ recovers $C_{\text{upgrade}}$ within the hardware's useful life.

---

## Stage-Gate Guardrails

- **`GATE-VRA-1`**: Operating nozzle pressure $P_{\text{req}}$ must stay within the ISO 10625 droplet-spectrum envelope ($[150, 450]\,\text{kPa}$ for standard flat-fan/low-drift; $[200, 600]\,\text{kPa}$ for air-induction).
- **`GATE-VRA-2`**: Zone fertilizer prescription rates must respect **Environmental Crossover Yield ($Y_{\text{crossover}}$)** at the bottom end and **$80\text{--}85\%$ Exploitable Yield Ceiling ($Y_E$)** at the top end.
- **`GATE-VRA-3`**: Row-crop VRA seeding prescriptions (`DDI 0010`) must keep mean silking plant growth rate $\overline{\text{PGR}}_s \ge 1.45\text{ g plant}^{-1}\text{ d}^{-1}$ and intra-row spacing $\text{CV}_{\text{spacing}} \le 20\%$ per barrenness threshold.
- **`GATE-VRA-4`**: Never recommend purchasing machinery or VRA hardware without annual fixed cost, variable cost per ha, annual area, custom-hire rate (or quantified timeliness cost), and recurring subscription/maintenance fees; ask for any missing numbers before calling a purchase economical.
- **`GATE-SAFETY`**: Apply the [safety rules](../00-agro-router/references/safety_rules.md) before giving any rate, product or machine setting.
