---
name: 06-on-farm-experiments-evals
description: Spatially explicit On-Farm Experimentation (OFE) strip-trial design, spatial autocorrelation (Moran's I), spherical variogram & ordinary kriging interpolation, Phenotypic Plasticity Slope (b) & Environmental Crossover Yield (Y_crossover) across management zones, Smallholder Value-Cost Ratio (VCR >= 2.0-3.0) & Household Living-Income Viability Gate, and Bayesian return-on-investment (ROI) decision analysis skill for agrostack in strict SI units.
file_names:
  - references/spatial_ofe_and_bayesian_roi_methods.md
---
# 06-on-farm-experiments-evals: Mirror Strip-Trials, Moran's I, Kriging, Plasticity, Smallholder VCR & Bayesian ROI

Use this skill whenever designing on-farm agronomic trials (fertilizer rates, GS31 floret-rescue splits, ISFM manure+NPK combinations, seed densities, biologicals, tillage regimes), analyzing spatially autocorrelated yield monitor data from strip trials, evaluating treatment-by-environment crossover across management zones, or computing probabilistic return on investment (ROI) and smallholder household viability in strict SI units.

---

## 1. Why Classical IID ANOVA Fails on Whole-Field Strip Trials

Agricultural fields exhibit strong spatial autocorrelation driven by catenary soil texture gradients, topography, and within-farm fertility gradients. Applying standard ordinary least squares (OLS) or IID ANOVA to harvest pass pixels inflates Type I false-positive errors by $3\times\text{--}10\times$. Always enforce:

1. **Spatially Balanced Mirror / Palindromic Strip Allocation ($A\text{-}B \mid B\text{-}A$)**:
   - Align strip width $w_{\text{strip}}$ as an integer multiple of implement boom/seeder width AND combine header width ($w_{\text{strip}} = k \cdot w_{\text{header}}$, see [`references/spatial_ofe_and_bayesian_roi_methods.md`](references/spatial_ofe_and_bayesian_roi_methods.md)) so the combine harvests one pure center pass per strip with zero edge mixing.
   - Alternate treatment ordering across adjacent replicate blocks in palindromic mirror pairs ($T_1, T_2 \mid T_2, T_1 \mid T_1, T_2 \mid T_2, T_1$) so linear spatial fertility trends cancel exactly ($|r(\text{treatment}, x)| < 0.15$).
2. **Global Moran's $I$ Spatial Autocorrelation Test**:
   $$I = \frac{N}{\sum_i \sum_j w_{ij}} \frac{\sum_i \sum_j w_{ij} (y_i - \bar{y})(y_j - \bar{y})}{\sum_i (y_i - \bar{y})^2}, \quad E[I] = -\frac{1}{N - 1}, \quad z_I = \frac{I - E[I]}{\sqrt{\text{Var}(I)}}$$
3. **Spherical Variogram & Ordinary Kriging Interpolation**:
   $$\gamma(h) = c_0 + c_1 \left[\frac{3h}{2a} - \frac{1}{2}\left(\frac{h}{a}\right)^3\right] \quad (0 < h \le a), \quad \gamma(h) = c_0 + c_1 \quad (h > a)$$
   Solve the $(N+1) \times (N+1)$ Ordinary Kriging system with Lagrange multiplier $\mu$ enforcing $\sum_{i=1}^N \lambda_i = 1$.

---

## 2. Phenotypic Plasticity Slope ($b$) & Environmental Crossover Yield ($Y_{\text{crossover}}$)

A field-average treatment response $\overline{\Delta Y}$ hides critical treatment $\times$ zone interactions! Across replicate blocks spanning management zones (`ZONE_1_LOW_POTENTIAL` dry ridge / degraded outfield to `ZONE_3_HIGH_POTENTIAL` deep bottomland / fertile homefield), fit the **Reaction Norm**:

$$Y_{\text{treated},k} = \alpha + b \cdot Y_{\text{control},k} \implies \Delta Y(Y_{\text{env}}) = \alpha + (b - 1) Y_{\text{env}}$$

where $b$ is the **Phenotypic Plasticity Slope** of the treatment package:
1. **Environmental Crossover Yield ($Y_{\text{crossover}}$, $\text{kg ha}^{-1}$)**:
   $$Y_{\text{crossover}} = \frac{-\alpha}{b - 1} \quad (\text{for } b \ne 1)$$
   - In zones where baseline yield $Y_{\text{env}} < Y_{\text{crossover}}$ (e.g., shallow/dry Zone 1 when $b > 1$), the high-input treatment **crosses over and produces LESS yield than the control** (due to post-anthesis haying-off or osmotic stress)!
2. **Economic Break-Even Environment Yield ($Y_{\text{env,BE}}$, $\text{kg ha}^{-1}$)**:
   Given crop price $P_{\text{crop}}$ ($\text{currency kg}^{-1}$), marginal treatment cost $\Delta C$ ($\text{currency ha}^{-1}$), and break-even yield gain $\Delta Y_{\text{BE}} = \frac{\Delta C}{P_{\text{crop}}}$ ($\text{kg ha}^{-1}$):
   $$Y_{\text{env,BE}} = \frac{\Delta Y_{\text{BE}} - \alpha}{b - 1}$$
   - **Zone Decision Rule**:
     - $Y_{\text{zone}} < Y_{\text{crossover}}$: **`CROSSOVER_PENALTY_REDUCE_INPUT_BELOW_CONTROL`**
     - $Y_{\text{crossover}} \le Y_{\text{zone}} < Y_{\text{env,BE}}$: **`SUB_BREAKEVEN_RETAIN_CONTROL_RATE`**
     - $Y_{\text{zone}} \ge Y_{\text{env,BE}}$: **`PROFITABLE_PLASTIC_RESPONSE_ADOPT_ENRICHED_RATE`**

---

## 3. Conjugate Bayesian Agronomic Return-on-Investment (ROI)

From $n$ spatially detrended paired block differences $d_k = Y_{\text{treated},k} - Y_{\text{control},k}$ ($\text{kg ha}^{-1}$) with sample mean $\bar{d}$, sample variance $s_d^2$, and prior $\mathcal{N}(\mu_0, \sigma_0^2)$:
$$\tau_{\text{post}} = \frac{1}{\sigma_0^2} + \frac{n}{s_d^2}, \quad \sigma_{\text{post}} = \frac{1}{\sqrt{\tau_{\text{post}}}}, \quad \mu_{\text{post}} = \sigma_{\text{post}}^2 \left(\frac{\mu_0}{\sigma_0^2} + \frac{n \bar{d}}{s_d^2}\right)$$
- **Break-Even Yield Response**: $\Delta Y_{\text{BE}} = \frac{\Delta C}{P_{\text{crop}}}$ ($\text{kg ha}^{-1}$)
- **Expected Net Return per Hectare**: $E[\text{NR}_{\text{ha}}] = P_{\text{crop}} \mu_{\text{post}} - \Delta C$ ($\text{currency ha}^{-1}$)
- **Posterior Probability of Positive Net Return**:
  $$P(\text{NR} > 0) = 1 - \Phi\left(\frac{\Delta Y_{\text{BE}} - \mu_{\text{post}}}{\sigma_{\text{post}}}\right)$$

---

## 4. Smallholder Value–Cost Ratio ($\text{VCR}$), Farm-Size & Living-Income Viability Gate

On `smallholder` farms ($< 2\text{--}5\text{ ha}$, often $0.3\text{--}1.0\text{ ha}$ total cropped area), reporting a positive per-hectare return ($E[\text{NR}_{\text{ha}}] > 0$, or Value–Cost Ratio $\text{VCR} = 1.1$) is a classic agronomic trap:

1. **Value–Cost Ratio ($\text{VCR}$) Risk-Aversion Threshold** ([doi:10.1017/S001447972200014X](https://doi.org/10.1017/S001447972200014X)):
   $$\text{VCR} = \frac{P_{\text{crop}} \cdot \mu_{\text{post}}}{\Delta C} = \frac{\mu_{\text{post}}}{\Delta Y_{\text{BE}}}$$
   Because cash-constrained smallholders face $30\text{--}100\%$ informal credit interest rates, transport transaction costs, and uninsured rainfall risk:
   - **Humid / Subhumid Zones (`AEZ_1`, `AEZ_2`, `AEZ_4`, `AEZ_5`)**: Require **$\text{VCR} \ge 2.0$** ($100\%$ return on fertilizer cash outlay; $P(\text{VCR} \ge 2.0) \ge 0.75$) before recommending commercial fertilizer.
   - **Semiarid / High-Risk Zones (`AEZ_3`, `AEZ_6`)**: Require **$\text{VCR} \ge 3.0$** (up to $\ge 4.0$ in high-risk environments).
   - **Stepping-Stone Micro-Dosing Fallback**: Whenever full-rate QUEFTS fertilizer has $1.0 < \text{VCR} < 2.0$, pivot to **ISFM Planting-Hill Micro-Dosing** alongside kraal manure, always computing $\text{kg ha}^{-1}$ from actual hill or plant spacing ($\text{kg ha}^{-1} = \text{g hill}^{-1} \times \text{hills ha}^{-1} / 1000$). In semi-arid Zimbabwe on-farm maize trials ($>1{,}200$ farms, [doi:10.1007/s10705-008-9200-4](https://doi.org/10.1007/s10705-008-9200-4)), **1 beer-bottle cap ($\approx 4.5\text{ g}$ ammonium nitrate) split across 3 plants** ($\approx 1.5\text{ g plant}^{-1} \approx 17\text{ kg N ha}^{-1}$ at $\sim 37{,}000\text{ plants ha}^{-1}$) raised grain yields by $30\text{--}50\%$; on wide-spaced Sahel pearl millet/sorghum ($\sim 10{,}000\text{ hills ha}^{-1}$), $2\text{ g DAP hill}^{-1}$ equals $20\text{ kg DAP ha}^{-1}$. Never assume a fixed per-hill gram dose maps to $20\text{--}30\text{ kg ha}^{-1}$ without checking spacing!
2. **Whole-Farm Household Net Income vs. Opportunity Cost of Family Labor**:
   Always scale per-hectare net return by the farmer's actual cropped area $A_{\text{farm, ha}}$ and extra labor days $\Delta L_{\text{days}}$:
   $$\Delta \text{Income}_{\text{household}} = E[\text{NR}_{\text{ha}}] \times A_{\text{farm, ha}}, \quad \text{Return per Labor Day} = \frac{\Delta \text{Income}_{\text{household}}}{\max(1, \Delta L_{\text{days}})}$$
   If $\Delta \text{Income}_{\text{household}}$ adds less than $\$30\text{--}\$50\text{ yr}^{-1}$ on a $0.4\text{ ha}$ plot or pays less per labor day than local off-farm casual wages ($W_{\text{off-farm}}$), flag **`SMALLHOLDER_LAND_AND_LABOR_POVERTY_TRAP`** and prioritize labor-saving practices or high-value legume/horticultural diversification.

---

## Stage-Gate Guardrails

- **`GATE-OFE-1`**: Every strip-trial design must verify implement/harvester width compatibility and spatial balance ($|r(\text{treatment}, x)| < 0.25$).
- **`GATE-OFE-2`**: Always report Moran's $I$ on OLS residuals and use mirror-paired block differences to remove spatial trend bias.
- **`GATE-OFE-3`**: Always report the **Phenotypic Plasticity Slope ($b$)**, **Environmental Crossover Yield ($Y_{\text{crossover}}$)**, **Break-Even Yield ($\Delta Y_{\text{BE}}$)**, and **Bayesian $P(\text{Net Return} > 0)$** with 95% credible intervals.
- **`GATE-OFE-4`**: When `farming_scale == "smallholder"`, enforce **$\text{VCR} \ge 2.0$ ($\ge 3.0$ in semiarid AEZs)** and report **Whole-Farm Household Income Lift ($\Delta \text{Income}_{\text{household}} = E[\text{NR}_{\text{ha}}] \times A_{\text{farm, ha}}$)** plus **Return per Family Labor Day**.
- **`GATE-OFE-5`**: Before recommending a practice that changes labor or timing, apply the peak-week labor and timeliness gate in [`05-field-ops-logistics`](../05-field-ops-logistics/SKILL.md).
- **`GATE-SAFETY`**: Apply the [safety rules](../00-agro-router/references/safety_rules.md) before giving any rate, product or machine setting.
