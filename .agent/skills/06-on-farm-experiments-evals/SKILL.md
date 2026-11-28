---
name: 06-on-farm-experiments-evals
description: Spatially explicit On-Farm Experimentation (OFE) strip-trial design, spatial autocorrelation (Moran's I), empirical/spherical variogram & ordinary kriging interpolation, and Bayesian return-on-investment (ROI) decision analysis skill for agrostack in strict SI units.
file_names:
  - scripts/ofe_spatial_eval.py
  - references/spatial_ofe_and_bayesian_roi_methods.md
---
# 06-on-farm-experiments-evals: Spatially Explicit Strip-Trials, Moran's I, Kriging & Bayesian ROI

Use this skill whenever designing on-farm agronomic trials (fertilizer rates, seed densities, biologicals, tillage regimes), analyzing spatially autocorrelated yield monitor data from strip trials, interpolating sparse soil/yield points via ordinary kriging, or computing probabilistic return on investment (ROI).

## 1. Why Classical IID ANOVA Fails on Whole-Field Strip Trials

Agricultural fields exhibit strong spatial autocorrelation driven by catenary soil texture gradients, topography, and drainage. Applying standard ordinary least squares (OLS) or IID ANOVA to harvest pass pixels inflates Type I false-positive errors by $3\times\text{--}10\times$. `agrostack` requires:
1. **Spatially Balanced Latin-Square / Knight's-Move Strip Allocation**:
   - Align strip width $w_{\text{strip}}$ as an integer multiple of implement boom/seeder width AND combine header width ($w_{\text{strip}} = k \cdot w_{\text{header}}$) with a buffer guard band to eliminate pass-boundary mixing.
   - Ensure zero linear correlation ($|r| < 0.15$) between treatment doses and spatial coordinates $(x, y)$.
2. **Global Moran's $I$ Spatial Autocorrelation Test**:
   $$I = \frac{N}{\sum_i \sum_j w_{ij}} \frac{\sum_i \sum_j w_{ij} (y_i - \bar{y})(y_j - \bar{y})}{\sum_i (y_i - \bar{y})^2}$$
   with analytical expectation $E[I] = -\frac{1}{N - 1}$ and $z$-score significance check.
3. **Spherical Variogram & Spatial Detrended / GLS Treatment Estimation**:
   $$\gamma(h) = c_0 + c_1 \left[\frac{3h}{2a} - \frac{1}{2}\left(\frac{h}{a}\right)^3\right] \quad \text{for } 0 < h \le a, \quad \gamma(h) = c_0 + c_1 \quad \text{for } h > a$$
   where $c_0$ is nugget variance, $c_0 + c_1$ is sill variance, and $a$ is correlation range ($\text{m}$).

## 2. Bayesian Agronomic Return-on-Investment (ROI)

Farmers make decisions under price and weather risk, not p-value thresholds ($p < 0.05$). Given posterior treatment yield response $\Delta Y \sim \mathcal{N}(\mu_{\Delta Y}, \sigma^2_{\Delta Y})$ ($\text{kg ha}^{-1}$), crop price $P_{\text{crop}}$ ($\text{currency kg}^{-1}$), and marginal treatment input + application cost $\Delta C$ ($\text{currency ha}^{-1}$):
- Break-even yield response: $\Delta Y_{\text{BE}} = \frac{\Delta C}{P_{\text{crop}}}$ ($\text{kg ha}^{-1}$)
- Posterior Net Return: $\text{NR} = P_{\text{crop}} \Delta Y - \Delta C \sim \mathcal{N}(\mu_{\text{NR}}, \sigma^2_{\text{NR}})$
- **Probability of Positive Net Return**:
  $$P(\text{NR} > 0) = 1 - \Phi\left(\frac{\Delta Y_{\text{BE}} - \mu_{\Delta Y}}{\sigma_{\Delta Y}}\right)$$

## Stage-Gate Guardrails

- **GATE-OFE-1**: Every strip-trial design must verify implement/harvester width compatibility and spatial balance ($|r(\text{treatment}, x)| < 0.25$).
- **GATE-OFE-2**: Always report Moran's $I$ on OLS residuals before and after spatial detrending/GLS.
- **GATE-OFE-3**: Always report break-even yield $\Delta Y_{\text{BE}}$ ($\text{kg ha}^{-1}$) and Bayesian $P(\text{Net Return} > 0)$ alongside 95% credible intervals.
