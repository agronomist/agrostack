---
name: 01-crop-physiology-ecophys
description: Mechanistic crop ecophysiology skill for agrostack (integrating Victor Sadras & Gustavo Slafer). Computes Wang-Engel nonlinear thermal time, Slafer independent pre-anthesis phasic partitioning (Em-TS vs TS-An stem elongation via Ppd x Vrn), Fischer-Slafer Grain Number (GN = SDW_a x FE) & floret survival, constitutive F1/F2 vs F3/F4 carpel ovary size, post-anthesis sink limitation, Sadras-Angus Boundary-Line WUE & haying-off, PROSAIL radiative transfer, and Medlyn VPD stomatal hydraulics with Jarvis-McNaughton canopy decoupling (Omega) in strict SI units.
file_names:
  - references/global_cultivar_cardinal_parameters.md
---
# 01-crop-physiology-ecophys: Phasic Development, Floret Survival, Boundary-Line WUE, PROSAIL & Canopy Hydraulics

Use this skill whenever modeling crop phenology, sub-phase durations, sink vs. source yield determination, canopy reflectance, radiation use efficiency ($\text{RUE}$), vapor pressure deficit ($\text{VPD}$) transpiration limits, or Genotype $\times$ Environment $\times$ Management ($G \times E \times M$) yield ceilings ($Y_p, Y_w$) in strict SI units.

---

## 1. Wang-Engel Nonlinear Thermal Time & Gustavo Slafer's Independent Pre-Anthesis Sub-Phases

### A. Why Linear GDD Fails Globally (Wang-Engel Beta Function)
Linear Growing Degree Days ($\text{GDD} = \max(0, \bar{T} - T_{\text{base}})$) falsely assume crop development accelerates above $T_{\text{opt}}$. Always use the **Wang-Engel (1998) unimodal beta thermal response** $f_T(T) \in [0, 1]$:

$$f_T(T) = \frac{2(T - T_{\min})^\alpha (T_{\text{opt}} - T_{\min})^\alpha - (T - T_{\min})^{2\alpha}}{(T_{\text{opt}} - T_{\min})^{2\alpha}}, \quad \alpha = \frac{\ln 2}{\ln\left(\frac{T_{\max} - T_{\min}}{T_{\text{opt}} - T_{\min}}\right)}$$

for $T_{\min} < T < T_{\max}$, and $f_T(T) = 0$ outside $[T_{\min}, T_{\max}]$.

### B. Gustavo Slafer's Two Independent Pre-Anthesis Sub-Phases (Slafer & Rawson 1994; Miralles & Slafer 1995; Slafer et al. 2001, 2015, 2023)
Never model "Sowing to Anthesis" as one single homogeneous phase. Partition pre-anthesis development into two physiologically distinct sub-phases with independent photoperiod ($Ppd\text{-}1$), vernalization ($Vrn\text{-}1$), and earliness *per se* ($Eps$) modifiers:
1. **Phase 1 — Vegetative & Spikelet Initiation ($\text{Emergence} \to \text{Terminal Spikelet / Floral Transition}$, $\text{Em--TS}$)**:
   - Leaves and spikelet primordia are initiated in excess.
   - Daily progression rate: $R_{\text{Em--TS}} = f_T(T) \times f_{Ppd,\text{Em--TS}}(\text{DL}) \times f_{Vrn}(V_{\text{days}})$.
2. **Phase 2 — Late Reproductive / Stem Elongation & Floret Survival ($\text{Terminal Spikelet} \to \text{Anthesis}$, $\text{TS--An}$, GS31–GS65)**:
   - Stems and the juvenile spike/ear elongate simultaneously in fierce competition for assimilate.
   - Daily progression rate: $R_{\text{TS--An}} = f_T(T) \times f_{Ppd,\text{TS--An}}(\text{DL})$.
   - **Slafer's Phasic Tuning Lever**: Lengthening the fraction of pre-anthesis time spent in $\text{TS--An}$ ($\frac{t_{\text{TS--An}}}{t_{\text{Em--TS}} + t_{\text{TS--An}}} \ge 0.42$) *without* delaying the calendar date of anthesis increases **Spike/Ear Dry Weight at Anthesis ($\text{SDW}_a$)** and rescues labile floret primordia from abortion.

---

## 2. Yield Determination: Sink (Grain Number $GN$) vs. Conserved Seed Weight ($GW$) (Slafer & Sadras Synthesis)

Across evolution, **seed number per $\text{m}^2$ ($GN$) is highly plastic** and explains $>85\%$ of yield variation, whereas **individual seed weight ($GW$, $\text{mg}$) is evolutionarily conserved** (Sadras 2007; Sadras & Slafer 2012). Never compute yield simply as $\text{Total Biomass} \times \text{Constant HI}$.

### A. The Fischer–Slafer Multiplicative Identity for Grain Number ($GN$) (Fischer 1985; Slafer et al. 1990, 2015, 2022; Ferrante et al. 2012)
Compute Grain Number ($GN$, $\text{grains m}^{-2}$) mechanistically from stem-elongation growth, spike partitioning, and fruiting efficiency:

$$GN \, (\text{grains m}^{-2}) = \underbrace{\left(\Delta W_{\text{TS--An}} \times \text{SPI}\right)}_{\text{Spike/Ear Dry Weight at Anthesis } (\text{SDW}_a, \; \text{g m}^{-2})} \times \underbrace{\text{FE}}_{\text{Fruiting Efficiency } (\text{grains g}^{-1}\;\text{SDW}_a)}$$

where:
- **$\Delta W_{\text{TS--An}}$ ($\text{g m}^{-2}$, where $1\text{ g m}^{-2} = 10\text{ kg ha}^{-1}$)**: Crop dry matter accumulated during the critical stem-elongation window ($\text{TS--An}$), governed by the **Photothermal Quotient ($\text{PTQ}_{\text{crit}} = \frac{\text{SRAD}}{\bar{T} - T_{\text{base}}}$)**.
- **$\text{SPI}$ (Spike Partitioning Index, typically $0.24\text{--}0.36$)**: Fraction of stem-elongation assimilate partitioned to the juvenile spike/ear vs. structural stems.
- **$\text{FE}$ (Fruiting Efficiency, typically $75\text{--}115\text{ grains g}^{-1}\;\text{SDW}_a$ in wheat)**:
  - Each spikelet initiates $8\text{--}11$ floret primordia, but **$60\text{--}80\%$ die (abort)** during the last 15 days before anthesis.
  - High spike N status at GS30/GS31 ($\text{NNI}_{\text{GS31}} \to 1.0$) suppresses floret autophagy in distal positions (**F3, F4**), raising floret survival and $\text{FE}$ by up to $+18\%$ (Ferrante, Savin & Slafer 2012, 2017).

### B. Constitutive Carpel/Ovary Size vs. Post-Anthesis Source–Sink Balance (Slafer & Savin 1994; Calderini et al. 1999; Borrás, Slafer & Otegui 2004)
1. **Pre-Anthesis Carpel/Ovary Weight Ceiling**:
   Potential individual grain weight ($GW_{\text{pot}}$, $\text{mg}$) is fixed during the **10-day booting-to-anthesis window** when the maternal ovary expands. Heat stress above $T_{\text{boot,opt}}$ ($17^\circ\text{C}$ wheat, $25^\circ\text{C}$ maize) shrinks carpel size permanently:
   $$GW_{\text{pot}} = GW_{\text{ref}} \times \max\left(0.72, \; 1.0 - 0.022 \times \max(0, \; T_{\text{boot}} - T_{\text{boot,opt}})\right)$$
2. **Constitutive (Non-Competitive) Distal Floret Grain Weight**:
   When high $\text{SDW}_a \times \text{FE}$ rescues distal florets (**F3, F4**), those distal florets have **structurally smaller ovaries** ($GW_{\text{F3/F4}} \approx 31\text{ mg}$ in wheat; $245\text{ mg}$ apical kernels in maize) than proximal basal florets (**F1, F2**: $GW_{\text{F1/F2}} \approx 45.5\text{ mg}$ in wheat; $325\text{ mg}$ in maize).
   $$\overline{GW}_{\text{constitutive}} = (1 - f_{\text{distal}})\,GW_{\text{F1/F2}} + f_{\text{distal}}\,GW_{\text{F3/F4}}$$
   A lower mean grain weight in high-yielding crops is **constitutive** (more F3/F4 grains), NOT post-anthesis starvation!
3. **Post-Anthesis Sink Limitation & Stem WSC Buffer (Borrás, Slafer & Otegui 2004)**:
   - Total Post-Anthesis Sink Demand: $D_{\text{sink}} = GN \times \overline{GW}_{\text{constitutive}} \times 10^{-3}$ ($\text{g m}^{-2}$).
   - Total Post-Anthesis Source Supply: $S_{\text{source}} = \Delta W_{\text{post}} + 0.28 \times \Delta W_{\text{TS--An}}(1 - \text{SPI})$ (including remobilizable stem Water-Soluble Carbohydrates, $\text{WSC}$).
   - When $S_{\text{source}} / D_{\text{sink}} \ge 0.85$, the crop is **sink-limited** during grain fill and achieves $100\%$ of $\overline{GW}_{\text{constitutive}}$.
4. **Victor Sadras's Post-Anthesis "Haying-Off" Penalty (Sadras & Angus 2006)**:
   - Only when lush pre-anthesis vegetative growth ($\text{NNI} > 0.95$) exhausts limited soil moisture ($W_{\text{total}} < 320\text{ mm}$) such that post-anthesis transpiration share drops below $f_{\text{post}} = \frac{T_{\text{post}}}{T_{\text{pre}} + T_{\text{post}}} < 0.25$ does the crop suffer **haying-off**, pinching grain weight by $\text{Scalar}_{\text{hay}} = \max(0.45, 0.55 + 1.80 f_{\text{post}})$.

---

## 3. French & Schultz (1984) / Sadras & Angus (2006) Boundary-Line $WUE_b$ & Yield-Gap Diagnostics

Always benchmark water-limited yield ceiling $Y_{w,\text{boundary}}$ ($\text{kg ha}^{-1}$) against seasonal water supply $W_{\text{supply}}$ ($\text{mm}$ = stored sowing PAW + in-season rain):

$$Y_{w,\text{boundary}} \, (\text{kg ha}^{-1}) = TE_{\text{VPD}} \times \max\left(0, \; W_{\text{supply}} - E_{\text{loss}}\right)$$

1. **Unproductive Soil Evaporation Intercept ($E_{\text{loss}}$, $\text{mm}$)**:
   $$E_{\text{loss}} = \text{clip}\Big(95 - 22 f_{\text{stubble}} + 28 \max(0, f_{\text{rain}<5\text{mm}} - 0.20) - 18 \max(0, \text{NNI} - 0.50), \; 45, \; 140\Big)$$
   where small $<5\text{ mm}$ rain events increase evaporative loss (Sadras & Rodriguez 2007), while stubble cover ($f_{\text{stubble}}$) and vigorous N-driven canopy closure ($\text{NNI}$) save $15\text{--}22\text{ mm}$.
2. **VPD-Adjusted Transpiration Efficiency ($TE_{\text{VPD}}$, $\text{kg grain ha}^{-1}\text{ mm}^{-1}$)**:
   $$TE_{\text{VPD}} = TE_{\text{ref}} \times \left(\frac{1.25}{\text{VPD}_{\text{day}}}\right)^{0.55}$$
   ($TE_{\text{ref}} = 32\text{ kg ha}^{-1}\text{ mm}^{-1}$ for C4 maize, $22$ for C3 wheat/rice, $24$ for barley, $15$ for soybean, $14$ for canola).
3. **`Attack the Premise` Diagnostic Gate**:
   If observed yield $Y_a < 0.70 \times Y_{w,\text{boundary}}$, **water is NOT the primary limiter**. Diagnose root disease (*Rhizoctonia*, take-all, nematodes), subsoil $\text{Al}^{3+}/\text{sodicity}/\text{boron}$, or critical-window frost/heat.

---

## 4. PROSAIL-5B Radiative Transfer, Medlyn VPD Hydraulics & Canopy Decoupling ($\Omega$)

1. **Tetens VPD & Medlyn (2011) Leaf Stomatal Conductance ($g_s$)**:
   $$e_s(T) = 0.61078 \exp\left(\frac{17.27 T}{T + 237.3}\right)\text{ kPa}, \quad g_s = g_0 + 1.6 \left(1 + \frac{g_1}{\sqrt{\text{VPD}_{\text{day}}}}\right)\frac{A_n}{C_a}$$
2. **Level-of-Organization Guardrail — Jarvis & McNaughton (1986) / Sadras & Richards (2014) Canopy Decoupling ($\Omega$)**:
   Never extrapolate single-leaf $g_s$ $1:1$ to communal stand transpiration! Compute the aerodynamic decoupling factor $\Omega \in [0, 1]$:
   $$g_a = \frac{0.45 \sqrt{u_{\text{wind}}}}{1 + 0.22\,\text{LAI}}, \quad g_c = g_s \frac{1 - e^{-0.55\,\text{LAI}}}{0.55}, \quad \Omega = \frac{\epsilon + 1}{\epsilon + 1 + g_a / g_c} \quad (\epsilon \approx 2.2)$$
   At high $\text{LAI}$, $\Omega \to 0.65\text{--}0.80$, meaning communal stand transpiration is buffered by boundary-layer aerodynamic resistance and driven primarily by net radiation rather than single-leaf stomatal fluctuations.

---

## Stage-Gate Guardrails

- **`GATE-ECOPHYS-1`**: Cardinal temperatures must satisfy $T_{\min} < T_{\text{opt}} < T_{\max}$ in $^\circ\text{C}$.
- **`GATE-ECOPHYS-2`**: Effective $\text{RUE}$ must stay within thermodynamic bounds ($C_3 \le 3.8\text{ g MJ}^{-1}\text{ PAR}$; $C_4 \le 5.2\text{ g MJ}^{-1}\text{ PAR}$).
- **`GATE-ECOPHYS-3`**: Pre-anthesis development must be partitioned into $\text{Em--TS}$ and $\text{TS--An}$, and $GN$ must be evaluated via $\text{SDW}_a \times \text{FE}$ alongside the Sadras–Angus $WUE_b$ boundary line.
