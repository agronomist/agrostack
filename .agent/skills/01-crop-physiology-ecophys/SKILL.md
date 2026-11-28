---
name: 01-crop-physiology-ecophys
description: Mechanistic crop ecophysiology skill for agrostack (integrating Victor Sadras, Gustavo Slafer, María Elena Otegui, John Passioura, Antonio Hall & Ken Cassman). Computes Wang-Engel thermal time, Slafer Em-TS vs TS-An phasic partitioning & SDW_a x FE fruiting efficiency, Otegui hyperbolic plant-growth-rate kernel set (PGR_s vs KN_p), stand uniformity & ASI barrenness, Passioura 30% post-anthesis water banking & biopore root-clumping ESW, Hall SLN stay-green senescence & reproductive organ heat-shock (T_organ > 35 degC), Sadras-Angus Boundary-Line WUE, PROSAIL, and Medlyn VPD / Jarvis-McNaughton Omega in strict SI units.
file_names:
  - references/global_cultivar_cardinal_parameters.md
---
# 01-crop-physiology-ecophys: Phasic Development, Floret/Kernel Set, Boundary-Line WUE, Stay-Green & Canopy Hydraulics

Use this skill whenever modeling crop phenology, sub-phase durations, sink vs. source yield determination, individual-plant stand hierarchy, subsoil water metering, heat shock, canopy reflectance, radiation use efficiency ($\text{RUE}$), vapor pressure deficit ($\text{VPD}$), or Genotype $\times$ Environment $\times$ Management ($G \times E \times M$) yield ceilings ($Y_p, Y_w, Y_E$) in strict SI units.

---

## 1. Wang-Engel Nonlinear Thermal Time & Gustavo Slafer's Independent Pre-Anthesis Sub-Phases

### A. Wang-Engel (1998) Unimodal Beta Thermal Response
Linear Growing Degree Days ($\text{GDD} = \max(0, \bar{T} - T_{\text{base}})$) falsely assume crop development accelerates above $T_{\text{opt}}$. Always use the **Wang-Engel unimodal beta thermal response** $f_T(T) \in [0, 1]$:

$$f_T(T) = \frac{2(T - T_{\min})^\alpha (T_{\text{opt}} - T_{\min})^\alpha - (T - T_{\min})^{2\alpha}}{(T_{\text{opt}} - T_{\min})^{2\alpha}}, \quad \alpha = \frac{\ln 2}{\ln\left(\frac{T_{\max} - T_{\min}}{T_{\text{opt}} - T_{\min}}\right)}$$

for $T_{\min} < T < T_{\max}$, and $f_T(T) = 0$ outside $[T_{\min}, T_{\max}]$.

### B. Gustavo Slafer's Two Independent Pre-Anthesis Sub-Phases (Slafer & Rawson 1994; Miralles & Slafer 1995; Slafer et al. 2001, 2015, 2023)
Partition pre-anthesis development into two physiologically independent sub-phases modulated by Photoperiod ($Ppd\text{-}1$), Vernalization ($Vrn\text{-}1$), and Earliness *per se* ($Eps$):
1. **Phase 1 — Vegetative & Spikelet Initiation ($\text{Emergence} \to \text{Terminal Spikelet / Floral Transition}$, $\text{Em--TS}$)**:
   - Daily progression rate: $R_{\text{Em--TS}} = f_T(T) \times f_{Ppd,\text{Em--TS}}(\text{DL}) \times f_{Vrn}(V_{\text{days}})$.
2. **Phase 2 — Late Reproductive / Stem Elongation & Floret Survival ($\text{Terminal Spikelet} \to \text{Anthesis}$, $\text{TS--An}$, GS31–GS65)**:
   - Daily progression rate: $R_{\text{TS--An}} = f_T(T) \times f_{Ppd,\text{TS--An}}(\text{DL})$.
   - **Slafer's Phasic Tuning Lever**: Lengthening $\text{TS--An}$ ($\frac{t_{\text{TS--An}}}{t_{\text{Em--TS}} + t_{\text{TS--An}}} \ge 0.42$) *without* delaying the calendar date of anthesis increases **Spike/Ear Dry Weight at Anthesis ($\text{SDW}_a$)** and rescues labile floret primordia from abortion.

---

## 2. Yield Determination in Plastic Tillering Crops: Fischer–Slafer Identity & Constitutive Ovary Size

### A. Fischer–Slafer Multiplicative Identity for Grain Number ($GN$) (Fischer 1985; Slafer et al. 1990, 2015, 2022; Ferrante et al. 2012)
$$GN \, (\text{grains m}^{-2}) = \underbrace{\left(\Delta W_{\text{TS--An}} \times \text{SPI}\right)}_{\text{Spike/Ear Dry Weight at Anthesis } (\text{SDW}_a, \; \text{g m}^{-2})} \times \underbrace{\text{FE}}_{\text{Fruiting Efficiency } (\text{grains g}^{-1}\;\text{SDW}_a)}$$
where $\Delta W_{\text{TS--An}}$ ($\text{g m}^{-2}$) is driven by the critical-window **Photothermal Quotient ($\text{PTQ}_{\text{crit}} = \frac{\text{SRAD}}{\bar{T} - T_{\text{base}}}$)**, $\text{SPI} \in [0.24, 0.36]$ is the Spike Partitioning Index, and $\text{FE}$ reflects the survival of distal florets (**F3, F4**) rescued by spike N status at GS30/GS31.

### B. Constitutive Carpel/Ovary Size & Post-Anthesis Sink Limitation (Calderini et al. 1999; Borrás, Slafer & Otegui 2004)
- Potential individual grain weight ($GW_{\text{pot}}$) is determined during the **10-day pre-anthesis booting window** by maternal carpel/ovary expansion.
- Rescued distal florets (**F3, F4**) have **constitutively smaller ovaries** ($31\text{ mg}$ vs. $45.5\text{ mg}$ in F1/F2 wheat; $245\text{ mg}$ apical vs. $325\text{ mg}$ basal kernels in maize):
  $$\overline{GW}_{\text{constitutive}} = (1 - f_{\text{distal}})\,GW_{\text{F1/F2}} + f_{\text{distal}}\,GW_{\text{F3/F4}}$$
- Annual grain crops are **sink-limited during grain fill** (Borrás, Slafer & Otegui 2004) and buffered by stem Water-Soluble Carbohydrate ($\text{WSC} \approx 0.28 \, \Delta W_{\text{stem, TS--An}}$) remobilization unless severe post-anthesis haying-off or foliar senescence occurs.

---

## 3. María Elena Otegui's Allometric Hyperbolic Kernel Set, Stand Uniformity & $\text{ASI}$ in Non-Tillering Row Crops

In non-tillering crops with strong apical dominance (**maize, sunflower, sorghum**), whole-canopy biomass per $\text{m}^2$ fails to predict kernel set under high plant density or uneven emergence (Andrade, Vega, Uhart, Cirilo, Cantarero & Otegui 1999; Vega, Andrade, Sadras & Uhart 2001; Rossini, Maddonni & Otegui 2011; Cárcova & Otegui 2001):

1. **Hyperbolic Threshold Response of Kernel Number per Plant ($KN_p$) to Plant Growth Rate around Silking ($\text{PGR}_s$, $\text{g plant}^{-1}\text{ d}^{-1}$)**:
   During the 30-day critical bracket around silking/anthesis ($\text{R1} \pm 15\text{ d}$), mean plant growth rate is $\overline{\text{PGR}}_s = \frac{\text{CGR}_{\text{crit}} \, (\text{g m}^{-2}\text{ d}^{-1})}{D_{\text{plants}} \, (\text{plants m}^{-2})}$. Individual plant kernel set follows Otegui & Andrade's threshold hyperbola:
   $$KN_p(\text{PGR}_s) = \begin{cases} 0 \quad (\text{Barren Plant!}) & \text{if } \text{PGR}_s \le \text{PGR}_{\text{barren}} \\ \dfrac{a_1 (\text{PGR}_s - \text{PGR}_{\text{barren}})}{1 + b_1 (\text{PGR}_s - \text{PGR}_{\text{barren}})} + \max\left(0, \; a_2(\text{PGR}_s - \text{PGR}_{\text{prolific}})\right) & \text{if } \text{PGR}_s > \text{PGR}_{\text{barren}} \end{cases}$$
   where $\text{PGR}_{\text{barren}} \approx 0.90\text{--}1.10\text{ g plant}^{-1}\text{ d}^{-1}$ is the **Ear Barrenness Threshold**, $a_1 \approx 420$, $b_1 \approx 0.55$, and $\text{PGR}_{\text{prolific}} \approx 6.0\text{ g plant}^{-1}\text{ d}^{-1}$ (second-ear threshold).
2. **Asymmetric Stand Uniformity Penalty (Jensen's Inequality on Dominant vs. Dominated Plants)**:
   Because $KN_p(\text{PGR}_s)$ is strictly concave above $\text{PGR}_{\text{barren}}$ and drops to zero below $\text{PGR}_{\text{barren}}$, plant-to-plant variability ($\text{CV}_{\text{PGR}}$ from uneven emergence $> 2\text{ days}$ or planter spacing $\text{CV} > 20\%$) causes severe yield loss:
   $$E\left[KN_p(\text{PGR}_s)\right] \approx KN_p(\overline{\text{PGR}}_s) - \frac{1}{2} \left|KN_p''(\overline{\text{PGR}}_s)\right| \left(\text{CV}_{\text{PGR}} \cdot \overline{\text{PGR}}_s\right)^2 - P(\text{PGR}_s \le \text{PGR}_{\text{barren}}) \cdot KN_{\text{nominal}}$$
   **A dominant plant on the flat plateau of the hyperbola NEVER compensates for the barren ear of its dominated neighbor!**
3. **Anther–Silk Interval ($\text{ASI}$) & Pollination Synchrony (Otegui et al. 1995; Cárcova & Otegui 2001)**:
   When water or N stress at V14–R1 slows silk elongation, $\text{ASI}$ widens ($> 3\text{ days}$). Every day of $\text{ASI} > 2.0\text{ days}$ reduces fertile ear spikelets by $8\text{--}12\%$ due to early-pollinated basal kernel dominance inhibiting apical tip ovaries.

---

## 4. John Passioura's Water-Banking Rule, Subsoil Hydraulic Resistance & Biopore Root Clumping

### A. Passioura's (1977) Water-Limited Identity & The $30\%$ Post-Anthesis Water Banking Rule
$$Y_w = T \times TE_{\text{VPD}} \times \text{HI}, \quad \text{where } \text{HI} = \text{HI}_{\max} \times \min\left(1.0, \; \max\left(0.25, \; \frac{f_{\text{post}}}{0.30}\right)\right), \quad f_{\text{post}} = \frac{T_{\text{post}}}{T_{\text{pre}} + T_{\text{post}}}$$
Passioura (1977) proved that when a crop relies on stored subsoil moisture, **at least $30\%$ of total seasonal transpiration must be conserved for post-anthesis grain filling ($f_{\text{post}} \ge 0.30$)** to achieve potential Harvest Index.
- **Metering the Water Bank (Richards & Passioura 1989)**: Conservative seminal root axial conductance (narrower metaxylem vessels $< 55\,\mu\text{m}$, where Poiseuille resistance $R_{\text{xylem}} \propto r^{-4}$) or conservative Phase-1 ($\text{Em--TS}$) N and plant density prevents pre-anthesis canopy exhaustion of subsoil water.

### B. Passioura's (1991, 2002) Soil Penetrometer Strength ($Q_p > 2000\text{ kPa}$) & Biopore Root Clumping ($\kappa_{\text{root}}$)
Laboratory Plant Available Water ($\text{PAW}_{\text{lab}} = (\theta_{\text{fc}} - \theta_{\text{wp}}) \cdot d$) systematically overestimates **Field Extractable Soil Water ($\text{ESW}$)** in dense or duplex subsoils (`Acrisol`, `Luvisol`, `Solonetz`, `Planosol`, `Vertisol`) for two physical reasons:
1. **Mechanical Penetration Impedance**: As soil dries, penetrometer resistance $Q_p$ ($\text{kPa}$) rises above **$2000\text{ kPa}$ ($2.0\text{ MPa}$)**, halting root tip elongation long before matric potential reaches $-1500\text{ kPa}$ (**Least Limiting Water Range, $\text{LLWR}$**).
2. **Biopore / Crack Root Clumping**: In dense subsoils ($\rho_b > 1.55\text{ Mg m}^{-3}$), roots are trapped inside widely spaced ($2\text{--}6\text{ cm}$) old root channels and shrinkage cracks. Because water and phosphate diffusion time across dense clay peds scales with distance squared ($t_{\text{diff}} \sim L_{\text{ped}}^2 / D$), the crop can only extract:
   $$\text{ESW} \, (\text{mm}) = \kappa_{\text{root}} \times \text{PAW}_{\text{lab}}, \quad \kappa_{\text{root}} = \text{clip}\left(1.0 - 0.35 \max\left(0, \frac{Q_p - 1500}{1500}\right) - 0.25 \, I_{\text{clumped}}, \; 0.35, \; 1.0\right)$$

---

## 5. Antonio Hall's Stay-Green $\text{SLN}$ Senescence Dynamics & Reproductive Organ Heat-Shock ($T_{\text{organ}} > 35^\circ\text{C}$)

### A. Specific Leaf Nitrogen ($\text{SLN}$) & Post-Anthesis Stay-Green Collapse (Hall, Connor & Whitfield 1989, 1990; Sinclair & Horie 1989)
Leaf radiation use efficiency depends asymptotically on **Specific Leaf Nitrogen ($\text{SLN}$, $\text{g N m}^{-2}\text{ green leaf}$)**:
$$\text{RUE}(\text{SLN}) = \text{RUE}_{\max} \times \max\left(0.0, \; \frac{2.0}{1 + \exp\left(-2.2(\text{SLN} - \text{SLN}_{\text{base}})\right)} - 1.0\right)$$
where $\text{SLN}_{\text{base}} \approx 0.4\text{ g N m}^{-2}$ and $\text{RUE}$ saturates above $\text{SLN}_{\text{crit}} \approx 1.5\text{--}1.8\text{ g N m}^{-2}$. During grain filling, if daily grain N demand ($\dot{N}_{\text{grain}}$) exceeds post-anthesis root N uptake ($\dot{N}_{\text{uptake}}$), the plant translocates Rubisco N out of leaves:
$$\frac{\text{d}(\text{LAI} \cdot \text{SLN})}{\text{d}t} = -\max\left(0, \; \dot{N}_{\text{grain}} - \dot{N}_{\text{uptake}}\right)$$
accelerating leaf senescence and truncating the grain-filling duration!

### B. Reproductive Organ Radiative Heating & Brief Acute Heat-Shock Episodes (Rondanini, Savin & Hall 2003, 2006)
1. **Organ Temperature $\ne$ Screen Air Temperature**:
   While transpiring leaves cool below air temperature, exposed reproductive organs (sunflower capitula, cereal spikes, maize tassels/silks) have low transpiration and heat **$+3^\circ\text{C}$ to $+6^\circ\text{C}$ ABOVE screen air temperature** under high solar irradiance and low wind:
   $$T_{\text{organ}} \, (^\circ\text{C}) \approx T_{\text{air,max}} + 0.22 \cdot \text{SRAD}_{\text{MJ/m}^2} \cdot u_{\text{wind}}^{-0.5} \quad (\text{for low-transpiring spikes/capitula})$$
2. **Acute Heat-Shock Penalty ($T_{\text{organ}} > 35^\circ\text{C}$)**:
   Daily mean temperature $\bar{T}$ hides brief midday heat shocks! Each day with $T_{\text{organ}} > 35^\circ\text{C}$ for $\ge 4\text{ hours}$ during anthesis or early grain/achene filling irreversibly reduces final grain weight and oil concentration by **$3.5\text{--}6.0\%$ per heat-shock day** (Rondanini, Savin & Hall 2003).

---

## 6. French & Schultz / Sadras & Angus Boundary-Line $WUE_b$ & Jarvis–McNaughton Canopy Decoupling ($\Omega$)

1. **Sadras–Angus Boundary-Line Frontier**:
   $$Y_{w,\text{boundary}} \, (\text{kg ha}^{-1}) = TE_{\text{VPD}} \times \max\left(0, \; W_{\text{supply}} - E_{\text{loss}}\right)$$
   If $Y_a < 0.70 \times Y_{w,\text{boundary}}$, trigger **`Attack the Premise`** (inspect Passioura subsoil $Q_p > 2000\text{ kPa}$, root disease, or Otegui stand non-uniformity).
2. **Jarvis–McNaughton / Sadras & Richards (2014) Canopy Aerodynamic Decoupling ($\Omega \in [0, 1]$)**:
   $$\Omega = \frac{\epsilon + 1}{\epsilon + 1 + g_a / g_c} \quad (\epsilon \approx 2.2)$$
   Damps leaf-level Medlyn $g_s$ sensitivity at the communal stand level when $\text{LAI} > 3.5$.

---

## Stage-Gate Guardrails

- **`GATE-ECOPHYS-1`**: Cardinal temperatures must satisfy $T_{\min} < T_{\text{opt}} < T_{\max}$ in $^\circ\text{C}$; reproductive heat-shock checks must use $T_{\text{organ}}$, not daily mean $\bar{T}_{\text{air}}$.
- **`GATE-ECOPHYS-2`**: Effective $\text{RUE}$ must stay within thermodynamic bounds ($C_3 \le 3.8\text{ g MJ}^{-1}\text{ PAR}$; $C_4 \le 5.2\text{ g MJ}^{-1}\text{ PAR}$) and down-regulate when Hall's $\text{SLN} < 1.4\text{ g N m}^{-2}$.
- **`GATE-ECOPHYS-3`**: Evaluate $GN$ via Fischer–Slafer ($\text{SDW}_a \times \text{FE}$) for tillering cereals and Otegui's hyperbolic $\text{PGR}_s$ threshold (including stand uniformity $\text{CV}_{\text{PGR}}$) for non-tillering row crops.
- **`GATE-ECOPHYS-4`**: Replace laboratory $\text{PAW}$ with Passioura's field Extractable Soil Water ($\text{ESW} = \kappa_{\text{root}} \cdot \text{PAW}$) whenever subsoil penetrometer resistance $Q_p > 1500\text{ kPa}$ or biopore root clumping is present, and enforce $f_{\text{post}} \ge 0.30$.
