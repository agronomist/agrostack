---
name: 06-on-farm-experiments-evals
description: Spatially explicit On-Farm Experimentation (OFE) strip-trial design, spatial autocorrelation (Moran's I), spherical variogram & ordinary kriging interpolation, Victor Sadras's Finlay-Wilkinson Phenotypic Plasticity Slope (b) & Environmental Crossover Yield (Y_crossover) across Córdoba management zones, and Bayesian return-on-investment (ROI) decision analysis skill for agrostack in strict SI units.
file_names:
  - references/spatial_ofe_and_bayesian_roi_methods.md
---
# 06-on-farm-experiments-evals: Mirror Strip-Trials, Moran's I, Kriging, Sadras Phenotypic Plasticity & Bayesian ROI

Use this skill whenever designing on-farm agronomic trials (fertilizer rates, GS31 floret-rescue splits, seed densities, biologicals, tillage regimes), analyzing spatially autocorrelated yield monitor data from strip trials, evaluating treatment-by-environment crossover across Córdoba management zones, or computing probabilistic return on investment (ROI) in strict SI units.

---

## 1. Why Classical IID ANOVA Fails on Whole-Field Strip Trials

Agricultural fields exhibit strong spatial autocorrelation driven by catenary soil texture gradients, topography, and drainage. Applying standard ordinary least squares (OLS) or IID ANOVA to harvest pass pixels inflates Type I false-positive errors by $3\times\text{--}10\times$. Always enforce:

1. **Spatially Balanced Mirror / Palindromic Strip Allocation ($A\text{-}B \mid B\text{-}A$)**:
   - Align strip width $w_{\text{strip}}$ as an integer multiple of implement boom/seeder width AND combine header width ($w_{\text{strip}} = k \cdot w_{\text{header}}$, see [`references/spatial_ofe_and_bayesian_roi_methods.md`](references/spatial_ofe_and_bayesian_roi_methods.md)) so the combine harvests one pure center pass per strip with zero edge mixing.
   - Alternate treatment ordering across adjacent replicate blocks in palindromic mirror pairs ($T_1, T_2 \mid T_2, T_1 \mid T_1, T_2 \mid T_2, T_1$) so linear spatial fertility trends cancel exactly ($|r(\text{treatment}, x)| < 0.15$).
2. **Global Moran's $I$ Spatial Autocorrelation Test**:
   $$I = \frac{N}{\sum_i \sum_j w_{ij}} \frac{\sum_i \sum_j w_{ij} (y_i - \bar{y})(y_j - \bar{y})}{\sum_i (y_i - \bar{y})^2}, \quad E[I] = -\frac{1}{N - 1}, \quad z_I = \frac{I - E[I]}{\sqrt{\text{Var}(I)}}$$
3. **Spherical Variogram & Ordinary Kriging Interpolation**:
   $$\gamma(h) = c_0 + c_1 \left[\frac{3h}{2a} - \frac{1}{2}\left(\frac{h}{a}\right)^3\right] \quad (0 < h \le a), \quad \gamma(h) = c_0 + c_1 \quad (h > a)$$
   Solve the $(N+1) \times (N+1)$ Ordinary Kriging system with Lagrange multiplier $\mu$ enforcing $\sum_{i=1}^N \lambda_i = 1$.

---

## 2. Victor Sadras's Phenotypic Plasticity Slope ($b$) & Environmental Crossover Yield ($Y_{\text{crossover}}$)

A field-average treatment response $\overline{\Delta Y}$ hides critical treatment $\times$ zone interactions! Across replicate blocks spanning Córdoba's management zones (`ZONE_1_LOW_POTENTIAL` dry ridge to `ZONE_3_HIGH_POTENTIAL` deep bottomland), fit the **Finlay–Wilkinson / Sadras (2009, 2016) Reaction Norm**:

$$Y_{\text{treated},k} = \alpha + b \cdot Y_{\text{control},k} \implies \Delta Y(Y_{\text{env}}) = \alpha + (b - 1) Y_{\text{env}}$$

where $b$ is the **Phenotypic Plasticity Slope** of the treatment package:
1. **Environmental Crossover Yield ($Y_{\text{crossover}}$, $\text{kg ha}^{-1}$)**:
   $$Y_{\text{crossover}} = \frac{-\alpha}{b - 1} \quad (\text{for } b \ne 1)$$
   - In Córdoba zones where baseline yield $Y_{\text{env}} < Y_{\text{crossover}}$ (e.g., shallow/dry Zone 1 when $b > 1$), the high-input treatment **crosses over and produces LESS yield than the control** (due to Sadras & Angus post-anthesis haying-off or osmotic stress)!
2. **Economic Break-Even Environment Yield ($Y_{\text{env,BE}}$, $\text{kg ha}^{-1}$)**:
   Given crop price $P_{\text{crop}}$ ($\text{currency kg}^{-1}$), marginal treatment cost $\Delta C$ ($\text{currency ha}^{-1}$), and break-even yield gain $\Delta Y_{\text{BE}} = \frac{\Delta C}{P_{\text{crop}}}$ ($\text{kg ha}^{-1}$):
   $$Y_{\text{env,BE}} = \frac{\Delta Y_{\text{BE}} - \alpha}{b - 1}$$
   - **Zone Decision Rule**:
     - $Y_{\text{zone}} < Y_{\text{crossover}}$: **`CROSSOVER_PENALTY_REDUCE_INPUT_BELOW_CONTROL`**
     - $Y_{\text{crossover}} \le Y_{\text{zone}} < Y_{\text{env,BE}}$: **`SUB_BREAKEVEN_RETAIN_CONTROL_RATE`**
     - $Y_{\text{zone}} \ge Y_{\text{env,BE}}$: **`PROFITABLE_PLASTIC_RESPONSE_ADOPT_ENRICHED_RATE`**

---

## 3. Conjugate Bayesian Agronomic Return-on-Investment (ROI)

Farmers make decisions under price and weather risk, not $p < 0.05$ thresholds. From $n$ spatially detrended paired block differences $d_k = Y_{\text{treated},k} - Y_{\text{control},k}$ ($\text{kg ha}^{-1}$) with sample mean $\bar{d}$, sample variance $s_d^2$, and prior $\mathcal{N}(\mu_0, \sigma_0^2)$:
$$\tau_{\text{post}} = \frac{1}{\sigma_0^2} + \frac{n}{s_d^2}, \quad \sigma_{\text{post}} = \frac{1}{\sqrt{\tau_{\text{post}}}}, \quad \mu_{\text{post}} = \sigma_{\text{post}}^2 \left(\frac{\mu_0}{\sigma_0^2} + \frac{n \bar{d}}{s_d^2}\right)$$
- **Break-Even Yield Response**: $\Delta Y_{\text{BE}} = \frac{\Delta C}{P_{\text{crop}}}$ ($\text{kg ha}^{-1}$)
- **Expected Net Return**: $E[\text{NR}] = P_{\text{crop}} \mu_{\text{post}} - \Delta C$ ($\text{currency ha}^{-1}$)
- **Posterior Probability of Positive Net Return**:
  $$P(\text{NR} > 0) = 1 - \Phi\left(\frac{\Delta Y_{\text{BE}} - \mu_{\text{post}}}{\sigma_{\text{post}}}\right)$$

---

## Stage-Gate Guardrails

- **`GATE-OFE-1`**: Every strip-trial design must verify implement/harvester width compatibility and spatial balance ($|r(\text{treatment}, x)| < 0.25$).
- **`GATE-OFE-2`**: Always report Moran's $I$ on OLS residuals and use mirror-paired block differences to remove spatial trend bias.
- **`GATE-OFE-3`**: Always report the **Sadras Phenotypic Plasticity Slope ($b$)**, **Environmental Crossover Yield ($Y_{\text{crossover}}$)**, **Break-Even Yield ($\Delta Y_{\text{BE}}$)**, and **Bayesian $P(\text{Net Return} > 0)$** with 95% credible intervals.
