---
name: 02-soil-biogeochem-nutrition
description: Soil biogeochemistry, carbon saturation, multi-nutrient stoichiometry, Ken Cassman's Exploitable Yield Ceiling (Y_E = 0.80-0.85 * Y_w) & decomposed NUE (AE_N = RE_N * PE_N), Victor Sadras's Water-Nitrogen Co-Limitation (C_WN), and Gustavo Slafer's GS30/GS31 Floret-Rescue Phasic N Split skill for agrostack in strict SI units.
file_names:
  - references/wrb_pedotransfer_and_quefts_priors.md
---
# 02-soil-biogeochem-nutrition: MAOM/POM Saturation, RothC, QUEFTS, Cassman NUE & Slafer/Sadras N Timing

Use this skill for all soil carbon modeling, WRB horizon interpretation, chemical extractant harmonization (Olsen, Bray-1/2, Mehlich-1/3, Resin-IAC, Colwell+PBI, CAL), Ken Cassman's Ecological Intensification & Nitrogen Use Efficiency ($\text{AE}_N = \text{RE}_N \times \text{PE}_N$), allometric plant nitrogen diagnosis, and quantitative nutrient recommendations in strict SI units.

---

## 1. Physical Soil Carbon Partitioning: MAOM vs. POM & Hassink Saturation

Total Soil Organic Carbon ($\text{SOC}$, $\text{g kg}^{-1}$) is physically split into:
- **Mineral-Associated Organic Matter ($\text{MAOM-C}$, $< 53\,\mu\text{m}$)**: Decadal-to-centennial residence time, protected by mineral sorption onto clay + fine silt surfaces. Subject to the **Hassink (1997) / Six et al. (2002) mineral saturation ceiling**:
  $$C_{\text{sat, MAOM}} \, (\text{g kg}^{-1}) = 4.09 + 0.37 \times \left(\frac{\text{clay}_{\text{g/kg}} + 0.5 \times \text{silt}_{\text{g/kg}}}{10}\right)$$
  As $\text{MAOM-C} / C_{\text{sat, MAOM}} \to 1.0$, marginal mineral stabilization efficiency drops toward zero:
  $$\eta_{\text{MAOM}} = \max\left(0.05, \; 0.45 \times \left(1 - \min\left(1.0, \frac{\text{MAOM-C}}{C_{\text{sat, MAOM}}}\right)\right)\right)$$
- **Particulate Organic Matter ($\text{POM-C}$, $> 53\,\mu\text{m}$)**: Labile structural plant fragments ($\text{POM-C} = \text{SOC} - \text{MAOM-C}$) with fast turnover ($1\text{--}5\text{ yr}$) that drive in-season nitrogen mineralization.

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

## 3. Ken Cassman's Exploitable Yield Ceiling ($Y_E$), Labile $S_N$ Synchrony & Decomposed $\text{NUE}$

### A. The $80\text{--}85\%$ Exploitable Yield Ceiling ($Y_E$, Cassman 1999; van Ittersum, Cassman et al. 2013)
Never set fertilizer target yield $Y_{\text{target}}$ to $95\text{--}100\%$ of water-limited yield potential $Y_w$ (or irrigated $Y_p$). On the flat upper tail of the yield-response curve ($>85\%\,Y_w$), diminishing physiological returns cause marginal recovery efficiency ($\text{RE}_N$) to collapse while $\text{NO}_3^-$ leaching and $\text{N}_2\text{O}$ emissions surge.
- Enforce **Cassman's Exploitable Yield Ceiling**:
  $$Y_E = \begin{cases} 0.85 \times Y_p & \text{in precision-irrigated systems with Tier 3 in-season sensing} \\ 0.80 \times Y_w & \text{in rainfed systems} \end{cases}$$
  Always bound QUEFTS target yield at $Y_{\text{target}} \le Y_E$.

### B. Labile Pool ($S_N$) Synchrony vs. Bulk SOC (Cassman, Dobermann & Walters 1996, 2002)
Total bulk $\text{SOC}$ correlates poorly with indigenous N supply ($S_N$) because stable $\text{MAOM-C}$ mineralizes too slowly to feed peak crop demand. Partition indigenous N supply into:
$$S_N \, (\text{kg N ha}^{-1}) = \underbrace{3.2 \cdot f_N(\text{pH}) \cdot \text{MAOM-C}_{\text{g/kg}}}_{\text{Basal slow humic N}} + \underbrace{14.5 \cdot a(T) \cdot b(\text{SMD}) \cdot \text{POM-C}_{\text{g/kg}}}_{\text{Fast labile POM + BIO N flush}} + N_{\text{legume/manure credit}} + N_{\text{irrigation }\text{NO}_3^-}$$

### C. Cassman's Multiplicative Decomposition of Agronomic Efficiency ($\text{AE}_N = \text{RE}_N \times \text{PE}_N$)
Never treat fertilizer N recovery ($\text{RE}_N$) as a static soil constant. Decompose Nitrogen Use Efficiency into:
$$\text{AE}_N \, \left(\frac{\text{kg }\Delta\text{grain}}{\text{kg N applied}}\right) = \underbrace{\frac{U_{+N} - U_{0N}}{F_N}}_{\text{Recovery Efficiency } (\text{RE}_N)} \times \underbrace{\frac{Y_{+N} - Y_{0N}}{U_{+N} - U_{0N}}}_{\text{Physiological Efficiency } (\text{PE}_N)}, \quad \text{PFP}_N = \frac{Y_{+N}}{F_N}$$
- **$\text{RE}_N$ (Recovery Efficiency, target $0.55\text{--}0.75$ vs. global single-pass average $0.35$)**: Governed by **synchrony** between N application timing and rapid crop N uptake ($\text{GS31}$ in cereals; $\text{V6--V10}$ in maize; panicle initiation in rice). Splitting N into the rapid uptake window raises $\text{RE}_N$ by $+0.15\text{ to }+0.22$, reducing required fertilizer dose $F_N$ for the same crop uptake!
- **$\text{PE}_N$ (Physiological Efficiency, target $45\text{--}60\text{ kg grain kg}^{-1}\text{ N}$ in cereals)**: Governed by post-anthesis sink capacity ($GN$), Hall's stay-green $\text{SLN}$ duration, and the absence of heat/water stress.

---

## 4. QUEFTS Coupled N-P-K Stoichiometry (Janssen et al. 1990; Sattari et al. 2014)

1. **Harmonize Extractants**: Convert lab $P$ and $K$ to **Olsen-P ($\text{mg kg}^{-1}$)** and **1 M $\text{NH}_4\text{OAc}$-K ($\text{mg kg}^{-1}$)** per [`00-agro-router/references/si_units_and_wrb_taxonomy_adapters.md`](../00-agro-router/references/si_units_and_wrb_taxonomy_adapters.md).
2. **Indigenous P & K Supply ($S_P, S_K$ in $\text{kg ha}^{-1}$)**:
   $$S_P = 0.35 \cdot f_P(\text{pH}) \cdot \text{SOC}_{\text{g/kg}} + 0.50 \cdot P_{\text{Olsen}}, \quad S_K = \frac{400 \cdot f_K(\text{pH}) \cdot K_{\text{cmol/kg}}}{2.0 + 0.9 \cdot \text{SOC}_{\text{g/kg}}}$$
3. **Balanced Crop Uptake & WRB Recovery ($r_N = \text{RE}_N, r_P, r_K$)**:
   - At $Y_{\text{target}} \le Y_E$, compute internal efficiency $\text{IE}_i = a_i + \left(0.50 - 0.22 \frac{Y_{\text{target}}}{Y_w}\right)(d_i - a_i)$ from [`references/wrb_pedotransfer_and_quefts_priors.md`](references/wrb_pedotransfer_and_quefts_priors.md).
   - Required crop uptake: $U_i = \frac{Y_{\text{target}}}{\text{IE}_i}$ ($\text{kg ha}^{-1}$) $\implies \text{Rate}_i = \max\left(0, \; \frac{U_i - S_i}{r_i}\right)$.

---

## 5. Victor Sadras's Allometric $\text{NNI}$, Water–Nitrogen Co-Limitation ($C_{\text{WN}}$) & Gustavo Slafer's Phasic N Split

1. **Allometric Critical Nitrogen Dilution Curve (Lemaire, Jeuffroy & Sadras 2008)**:
   $$\%N_c = a \cdot W^{-b}, \quad \text{NNI} = \frac{\%N_{\text{actual}}}{\%N_c} \quad (W \text{ in Mg DM ha}^{-1}, \; W \ge 1.0)$$
2. **Sadras Water–Nitrogen Co-Limitation Index (Sadras 2004, 2005)**:
   $$S_W = 1 - \frac{T_{\text{actual}}}{T_{\text{potential}}}, \quad S_N = \max(0, \; 1 - \min(1.0, \text{NNI})), \quad C_{\text{WN}} = 1 - |S_W - S_N|$$
3. **Gustavo Slafer & Ken Cassman Synchronized Phasic N Split (Slafer, Savin & Sadras 2014, 2023; Cassman et al. 2002)**:
   - **Phase 1 ($\text{Sowing / Em--TS}$)**: **$25\text{--}30\%$ of N** + **$100\%$ of banded P** (avoids early leaching/denitrification when root system is small and prevents sterile vegetative tillering).
   - **Phase 2 ($\text{GS30--GS31 Stem Elongation / V6--V10 Rapid Uptake}$)**: **$60\text{--}65\%$ of N** (synchronizes N supply with peak daily crop N demand $\dot{N}_{\max}$, lifting Cassman's $\text{RE}_N \to 0.65+$ and rescuing Slafer's distal F3/F4 florets).
   - **Phase 3 ($\text{Booting--Anthesis}$)**: **$0\text{--}10\%$ of N** (maintains Antonio Hall's post-anthesis Specific Leaf Nitrogen $\text{SLN} \ge 1.5\text{ g N m}^{-2}$ for stay-green photosynthesis; set to $0\%$ if Passioura/Sadras haying-off risk $f_{\text{post}} < 0.30$ is detected).

---

## Stage-Gate Guardrails

- **`GATE-SOIL-1`**: Fine-earth texture must satisfy $\text{sand} + \text{silt} + \text{clay} = 1000 \pm 5\,\text{g kg}^{-1}$ and hydraulic parameters must satisfy $\theta_{\text{wp}} < \theta_{\text{fc}} < \theta_{\text{sat}} \le 1 - \frac{\rho_b}{2.65} + 0.06$.
- **`GATE-SOIL-2`**: $\text{MAOM-C} \le 1.15 \times C_{\text{sat, MAOM}}$ (except allophanic `Andosol`).
- **`GATE-SOIL-3`**: Bound QUEFTS target yield at **Cassman's Exploitable Yield Ceiling ($Y_{\text{target}} \le Y_E = 0.80\text{--}0.85 \times Y_w$)**, report $\text{AE}_N = \text{RE}_N \times \text{PE}_N$, and split N across Slafer's $\text{Em--TS}$ and $\text{TS--An}$ phases.
