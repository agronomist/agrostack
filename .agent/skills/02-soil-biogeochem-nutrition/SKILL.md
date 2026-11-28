---
name: 02-soil-biogeochem-nutrition
description: Soil biogeochemistry, carbon saturation, multi-nutrient stoichiometry, and phasic N timing skill for agrostack. Computes MAOM vs POM carbon saturation limits (Hassink/Six), RothC 5-pool turnover kinetics (DPM, RPM, BIO, HUM, IOM), QUEFTS coupled N-P-K fertilizer optimization across IUSS WRB Reference Soil Groups, Lemaire-Sadras Allometric Critical N Dilution (NNI = %N / a*W^-b), Sadras Water-Nitrogen Co-Limitation (C_WN = 1 - |S_W - S_N|), and Gustavo Slafer's GS30/GS31 Floret-Rescue Phasic N Split in strict SI units.
file_names:
  - references/wrb_pedotransfer_and_quefts_priors.md
---
# 02-soil-biogeochem-nutrition: MAOM/POM Saturation, RothC, QUEFTS, Sadras Co-Limitation & Slafer Phasic N Timing

Use this skill for all soil carbon modeling, WRB horizon interpretation, chemical extractant harmonization (Olsen, Bray-1/2, Mehlich-1/3, Resin-IAC, Colwell+PBI, CAL), allometric plant nitrogen diagnosis, and quantitative nutrient recommendations in strict SI units.

---

## 1. Physical Soil Carbon Partitioning: MAOM vs. POM & Hassink Saturation

Total Soil Organic Carbon ($\text{SOC}$, $\text{g kg}^{-1}$) is physically split into:
- **Mineral-Associated Organic Matter ($\text{MAOM-C}$, $< 53\,\mu\text{m}$)**: Decadal-to-centennial residence time, protected by mineral sorption onto clay + fine silt surfaces. Subject to the **Hassink (1997) / Six et al. (2002) mineral saturation ceiling**:
  $$C_{\text{sat, MAOM}} \, (\text{g kg}^{-1}) = 4.09 + 0.37 \times \left(\frac{\text{clay}_{\text{g/kg}} + 0.5 \times \text{silt}_{\text{g/kg}}}{10}\right)$$
  As $\text{MAOM-C} / C_{\text{sat, MAOM}} \to 1.0$, marginal mineral stabilization efficiency drops toward zero:
  $$\eta_{\text{MAOM}} = \max\left(0.05, \; 0.45 \times \left(1 - \min\left(1.0, \frac{\text{MAOM-C}}{C_{\text{sat, MAOM}}}\right)\right)\right)$$
- **Particulate Organic Matter ($\text{POM-C}$, $> 53\,\mu\text{m}$)**: Labile structural plant fragments ($\text{POM-C} = \text{SOC} - \text{MAOM-C}$) with fast turnover ($1\text{--}5\text{ yr}$), not bounded by mineral surface area.

---

## 2. RothC-26.3 Five-Pool First-Order Turnover Kinetics

Active topsoil SOC stock ($\text{Mg C ha}^{-1} = \text{SOC}_{\text{g/kg}} \times d_{\text{m}} \times \rho_b \times 10$) decomposes across four active pools plus one inert pool:
1. **DPM** (Decomposable Plant Material, $k_{\text{DPM}} = 10.0\,\text{yr}^{-1}$)
2. **RPM** (Resistant Plant Material, $k_{\text{RPM}} = 0.3\,\text{yr}^{-1}$; agricultural crops enter at $\text{DPM}/\text{RPM} = 1.44$, i.e., $59\%$ DPM, $41\%$ RPM)
3. **BIO** (Microbial Biomass, $k_{\text{BIO}} = 0.66\,\text{yr}^{-1}$)
4. **HUM** (Humified Organic Matter, $k_{\text{HUM}} = 0.02\,\text{yr}^{-1}$)
5. **IOM** (Inert Organic Matter, Falloon et al. 1998: $\text{IOM} = 0.049 \times \text{SOC}_{\text{Mg/ha}}^{1.139}$)

First-order monthly decay of each active pool $Y_i$:
$$\Delta Y_i = Y_i \left(1 - \exp(-k_i \cdot a(T) \cdot b(\text{SMD}) \cdot c \cdot \Delta t)\right), \quad a(T) = \frac{47.91}{1 + \exp\left(\frac{106.06}{T + 18.27}\right)}$$
Clay-dependent partitioning between evolved $\text{CO}_2$ and retained $(\text{BIO} + \text{HUM})$ ($46\%$ BIO, $54\%$ HUM):
$$x = \frac{\text{CO}_2}{\text{BIO} + \text{HUM}} = 1.67 \left(1.85 + 1.60 \exp(-0.0786 \times \%\,\text{clay})\right), \quad f_{\text{retained}} = \frac{1}{1 + x}$$

---

## 3. QUEFTS Coupled N-P-K Stoichiometry (Janssen et al. 1990; Sattari et al. 2014)

1. **Step 1 — Harmonize Extractants**: Convert lab $P$ and $K$ to **Olsen-P ($\text{mg kg}^{-1}$)** and **1 M $\text{NH}_4\text{OAc}$-K ($\text{mg kg}^{-1}$)** using [`00-agro-router/references/si_units_and_wrb_taxonomy_adapters.md`](../00-agro-router/references/si_units_and_wrb_taxonomy_adapters.md) ($K_{\text{cmol/kg}} = K_{\text{mg/kg}} / 391$).
2. **Step 2 — Indigenous Soil Nutrient Supply ($S_N, S_P, S_K$ in $\text{kg ha}^{-1}$)**:
   - pH correction factors:
     $$f_N(\text{pH}) = \text{clip}(0.25(\text{pH} - 3.0), \; 0.25, \; 1.0), \quad f_P(\text{pH}) = \text{clip}\left(1.0 - 0.125(\text{pH} - 6.0)^2, \; 0.15, \; 1.0\right)$$
     $$f_K(\text{pH}) = \text{clip}(0.625(3.4 - 0.4\,\text{pH}), \; 0.40, \; 1.20)$$
   - Indigenous supply equations:
     $$S_N = 6.8 \cdot f_N(\text{pH}) \cdot \text{SOC}_{\text{g/kg}}, \quad S_P = 0.35 \cdot f_P(\text{pH}) \cdot \text{SOC}_{\text{g/kg}} + 0.50 \cdot P_{\text{Olsen}}, \quad S_K = \frac{400 \cdot f_K(\text{pH}) \cdot K_{\text{cmol/kg}}}{2.0 + 0.9 \cdot \text{SOC}_{\text{g/kg}}}$$
3. **Step 3 — Balanced Crop Uptake & WRB Recovery Efficiency ($r_N, r_P, r_K$)**:
   - For target yield $Y_{\text{target}} \le 0.95 \, Y_w$, compute internal efficiency $\text{IE}_i = a_i + \left(0.50 - 0.22 \frac{Y_{\text{target}}}{Y_w}\right)(d_i - a_i)$ from the crop envelope $[a_i, d_i]$ in [`references/wrb_pedotransfer_and_quefts_priors.md`](references/wrb_pedotransfer_and_quefts_priors.md).
   - Required crop uptake: $U_i = \frac{Y_{\text{target}}}{\text{IE}_i}$ ($\text{kg ha}^{-1}$).
   - Elemental fertilizer dose:
     $$\text{Rate}_i \, (\text{kg element ha}^{-1}) = \max\left(0, \; \frac{U_i - S_i}{r_i}\right)$$
     using the WRB Reference Soil Group recovery priors $r_N, r_P, r_K$ (e.g., `Ferralsol` $r_P = 0.12$, `Andosol` $r_P = 0.09$, `Chernozem` $r_P = 0.28$).

---

## 4. Victor Sadras's Allometric $\text{NNI}$ & Water–Nitrogen Co-Limitation ($C_{\text{WN}}$)

1. **Allometric Critical Nitrogen Dilution Curve (Lemaire, Jeuffroy & Sadras 2008; Sadras & Lemaire 2014)**:
   Plant tissue $\%N$ declines allometrically as standing shoot dry biomass $W$ ($\text{Mg DM ha}^{-1}$, for $W \ge 1.0\text{ Mg ha}^{-1}$) accumulates structural stem tissue:
   $$\%N_c = a \cdot W^{-b}, \quad \text{NNI} = \frac{\%N_{\text{actual}}}{\%N_c}$$
   - Maize / Sorghum (C4): $a = 3.40, \; b = 0.37$
   - Wheat / Barley / Oats (C3): $a = 5.35, \; b = 0.44$
   - Rice (C3): $a = 5.18, \; b = 0.52$
   - Canola / Rapeseed: $a = 4.48, \; b = 0.25$
2. **Water–Nitrogen Co-Limitation Index (Sadras 2004, 2005; Cossani & Sadras 2018)**:
   $$S_W = 1 - \frac{T_{\text{actual}}}{T_{\text{potential}}}, \quad S_N = \max(0, \; 1 - \min(1.0, \text{NNI})), \quad C_{\text{WN}} = 1 - |S_W - S_N| \in [0, 1]$$
   - Maximize $C_{\text{WN}} \to 1.0$: when $S_N > S_W$, adding N closes the canopy earlier, saving $\Delta E_{\text{soil}} \approx 22 \cdot \text{NNI} \cdot (1 - 0.5 S_W)\text{ mm}$ from bare-soil evaporation and lifting $Y_w$.
   - When $S_W \gg S_N$ and $\text{NNI} > 0.95$, hold back topdress N to prevent post-anthesis **haying-off**.

---

## 5. Gustavo Slafer's Phasic Nitrogen Split-Dosing Rule (Slafer, Savin & Sadras 2014, 2023)

Never apply $100\%$ of cereal/maize Nitrogen at sowing ($\text{Em--TS}$), which wastes N on sterile tillers and luxury vegetative leaves while starving the juvenile spike during the floret-abortion window ($\text{TS--An}$):

| Developmental Sub-Phase | Share of Total Elemental N | Physiological Target (Slafer & Ferrante Mechanism) |
|---|---|---|
| **Phase 1: Sowing / Early Tillering ($\text{Em--TS}$)** | **$25\text{--}30\%$ of N** (plus **$100\%$ of banded P**) | Establish target main-stem + primary tiller stand without excessive vegetative tillering or early water exhaustion. |
| **Phase 2: Terminal Spikelet / Onset of Stem Elongation ($\text{GS30--GS31}$ in cereals; $\text{V6--V10}$ in maize)** | **$60\text{--}65\%$ of N** (Floret-Rescue Window) | Maximize juvenile Spike Dry Weight at Anthesis ($\text{SDW}_a$) and Fruiting Efficiency ($\text{FE}$) by preventing distal F3/F4 floret abortion during late $\text{TS--An}$. |
| **Phase 3: Booting to Anthesis ($\text{GS45--GS65}$)** | **$0\text{--}10\%$ of N** ($0\%$ if haying-off risk) | Boost grain protein concentration (recognizing $GN$ is already largely fixed). |

---

## Stage-Gate Guardrails

- **`GATE-SOIL-1`**: Fine-earth texture must satisfy $\text{sand} + \text{silt} + \text{clay} = 1000 \pm 5\,\text{g kg}^{-1}$ and hydraulic parameters must satisfy $\theta_{\text{wp}} < \theta_{\text{fc}} < \theta_{\text{sat}} \le 1 - \frac{\rho_b}{2.65} + 0.06$.
- **`GATE-SOIL-2`**: $\text{MAOM-C} \le 1.15 \times C_{\text{sat, MAOM}}$ (except allophanic `Andosol`).
- **`GATE-SOIL-3`**: Report all fertilizer prescriptions in **elemental SI units** ($\text{kg N, P, K ha}^{-1}$), oxide equivalents ($\text{P}_2\text{O}_5, \text{K}_2\text{O}$), and Slafer's 3-phase split schedule.
