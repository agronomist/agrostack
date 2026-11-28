---
name: 02-soil-biogeochem-nutrition
description: Soil biogeochemistry, carbon saturation, and multi-nutrient stoichiometry skill for agrostack. Computes Mineral-Associated Organic Matter (MAOM) vs Particulate Organic Matter (POM) saturation limits (Hassink/Six), RothC 5-pool soil organic carbon kinetics (DPM, RPM, BIO, HUM, IOM), and QUEFTS coupled N-P-K fertilizer optimization across IUSS WRB Reference Soil Groups in strict SI units.
file_names:
  - scripts/soil_biogeochem_engine.py
  - references/wrb_pedotransfer_and_quefts_priors.md
---
# 02-soil-biogeochem-nutrition: MAOM/POM Saturation, RothC Kinetics & QUEFTS Stoichiometry

Use this skill for all soil carbon modeling, WRB horizon interpretation, chemical extractant harmonization (Olsen, Bray-1/2, Mehlich-1/3, Resin-IAC, Colwell, CAL), and quantitative nutrient recommendations.

## 1. Physical Soil Carbon Partitioning: MAOM vs. POM

Total Soil Organic Carbon ($\text{SOC}$, $\text{g kg}^{-1}$) is physically split into:
- **Mineral-Associated Organic Matter ($\text{MAOM-C}$, $< 53\,\mu\text{m}$)**: Decadal-to-centennial residence time, protected by mineral sorption onto clay + fine silt surfaces. Subject to a strict **Hassink (1997) / Six et al. (2002) mineral saturation ceiling**:
  $$C_{\text{sat, MAOM}} \, (\text{g kg}^{-1}) = 4.09 + 0.37 \times (\%\,\text{clay} + 0.5 \times \%\,\text{silt})$$
  Once $\text{MAOM-C} \to C_{\text{sat, MAOM}}$, additional carbon stabilization on mineral surfaces drops near zero.
- **Particulate Organic Matter ($\text{POM-C}$, $> 53\,\mu\text{m}$)**: Labile structural plant fragments with fast turnover ($1\text{--}10\text{ yr}$), not bounded by mineral surface area.

## 2. RothC-26.3 Five-Pool First-Order Turnover Kinetics

Active SOC ($\text{Mg C ha}^{-1}$) decomposes across four active compartments plus one inert pool:
1. **DPM** (Decomposable Plant Material, $k_{\text{DPM}} = 10.0\,\text{yr}^{-1}$)
2. **RPM** (Resistant Plant Material, $k_{\text{RPM}} = 0.3\,\text{yr}^{-1}$)
3. **BIO** (Microbial Biomass, $k_{\text{BIO}} = 0.66\,\text{yr}^{-1}$)
4. **HUM** (Humified Organic Matter, $k_{\text{HUM}} = 0.02\,\text{yr}^{-1}$)
5. **IOM** (Inert Organic Matter, Falloon et al. 1998: $\text{IOM} = 0.049 \times \text{SOC}^{1.139}\,\text{Mg C ha}^{-1}$)

Decomposition rates are modulated by monthly temperature ($a(T) = \frac{47.91}{1 + \exp(106.06 / (T + 18.27))}$), topsoil moisture deficit $b(\text{SMD})$, and vegetation cover factor $c \in \{0.6, 1.0\}$. Partitioning between evolved $\text{CO}_2$ and $(\text{BIO} + \text{HUM})$ follows clay content:
$$\frac{\text{CO}_2}{\text{BIO} + \text{HUM}} = 1.67 \left(1.85 + 1.60 \exp(-0.0786 \times \%\,\text{clay})\right)$$

## 3. QUEFTS Coupled N-P-K Stoichiometry (Janssen et al. 1990; Sattari et al. 2014)

Unlike single-nutrient linear response curves, **QUEFTS** (Quantitative Evaluation of the Fertility of Tropical Soils) captures N-P-K interaction and dilution/accumulation bounds:
1. Harmonize extractable $P$ and $K$ to Olsen-P ($\text{mg kg}^{-1}$) and $\text{NH}_4\text{OAc}$-K ($\text{mg kg}^{-1}$) via `agrostack_core.units.SIConverter`.
2. Compute indigenous soil nutrient supplies ($S_N, S_P, S_K$ in $\text{kg ha}^{-1}$) modulated by pH, SOC, temperature, and WRB P-fixation modifiers (e.g., high Fe/Al oxide fixation in `Ferralsol`, `Andosol`, `Acrisol`, `Nitisol`).
3. Compute actual plant uptake ($U_N, U_P, U_K$) and balance accumulation ($a_i$) vs. dilution ($d_i$)生理 physiological envelopes to reach target water-limited yield $Y_{\text{target}} \le Y_w$ ($\text{kg ha}^{-1}$).

## Stage-Gate Guardrails

- **GATE-SOIL-1**: Fine-earth texture $\text{sand} + \text{silt} + \text{clay} = 1000 \pm 5\,\text{g kg}^{-1}$.
- **GATE-SOIL-2**: $\text{MAOM-C} \le 1.15 \times C_{\text{sat, MAOM}}$ (except allophanic `Andosol`).
- **GATE-SOIL-3**: All fertilizer recommendations reported in **elemental SI units** ($\text{kg N ha}^{-1}$, $\text{kg P ha}^{-1}$, $\text{kg K ha}^{-1}$) alongside explicit oxide equivalents ($\text{P}_2\text{O}_5, \text{K}_2\text{O}$) via `SIConverter`.
