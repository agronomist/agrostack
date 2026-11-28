---
name: 01-crop-physiology-ecophys
description: Mechanistic crop ecophysiology skill for agrostack. Computes nonlinear Wang-Engel phenological thermal time, PROSAIL canopy radiative transfer (LAI, Chlorophyll Cab, Carotenoids, equivalent water thickness Cw, dry matter Cm), Medlyn/Ball-Berry VPD stomatal conductance hydraulics, and GxExM water-limited yield potential (Yw) in strict SI units.
file_names:
  - scripts/ecophys_engine.py
  - references/global_cultivar_cardinal_parameters.md
---
# 01-crop-physiology-ecophys: Nonlinear Phenology, PROSAIL Radiative Transfer & Stomatal Hydraulics

Use this skill whenever modeling crop development, canopy reflectance, radiation use efficiency (RUE), vapor pressure deficit (VPD) transpiration limits, or Genotype $\times$ Environment $\times$ Management ($G \times E \times M$) yield ceilings ($Y_p, Y_w$).

## Why Linear GDD Fails Globally (And Why We Enforce Wang-Engel)

Linear Growing Degree Days ($\text{GDD} = \max(0, \bar{T} - T_{\text{base}})$) overestimate development rate above $T_{\text{opt}}$ in tropical, subtropical, and heat-stressed environments. `agrostack` enforces the **Wang-Engel (1998) unimodal beta thermal response function**:

$$f(T) = \frac{2(T - T_{\min})^\alpha (T_{\text{opt}} - T_{\min})^\alpha - (T - T_{\min})^{2\alpha}}{(T_{\text{opt}} - T_{\min})^{2\alpha}}, \quad \alpha = \frac{\ln 2}{\ln\left(\frac{T_{\max} - T_{\min}}{T_{\text{opt}} - T_{\min}}\right)}$$

for $T_{\min} \le T \le T_{\max}$, and $f(T) = 0$ outside $[T_{\min}, T_{\max}]$.

## PROSAIL Canopy Radiative Transfer & VPD Hydraulics

1. **PROSAIL-5B Coupled Leaf-Canopy Model**:
   - **PROSPECT leaf optics**: Parameterized by chlorophyll $a+b$ ($C_{ab}$, $\mu\text{g cm}^{-2}$), equivalent water thickness ($C_w$, $\text{cm}$), dry matter ($C_m$, $\text{g cm}^{-2}$), and leaf structure parameter $N_s$.
   - **4SAIL turbid-medium canopy**: Parameterized by Leaf Area Index ($\text{LAI}$, $\text{m}^2\text{ m}^{-2}$), average leaf inclination angle ($\text{ALA}$, degrees), hotspot parameter $s_L$, and soil brightness factor $\rho_{\text{soil}}$.
   - Outputs synthetic Sentinel-2 / hyperspectral bidirectional reflectance factors (BRF) in Red ($665\text{ nm}$), Red-Edge ($705\text{ nm}, 740\text{ nm}$), NIR ($842\text{ nm}$), and SWIR ($1610\text{ nm}, 2190\text{ nm}$), plus $f_{\text{APAR}}$.
2. **VPD & Medlyn Unified Stomatal Conductance**:
   - Saturation vapor pressure via Tetens equation ($e_s(T) = 0.61078 \exp\left(\frac{17.27 T}{T + 237.3}\right)\text{ kPa}$).
   - Medlyn et al. (2011) optimal stomatal conductance:
     $$g_s = g_0 + 1.6 \left(1 + \frac{g_1}{\sqrt{\text{VPD}}}\right) \frac{A_n}{C_a}$$
   - Above the species-specific VPD breakpoint ($\sim 2.0\text{--}2.4\text{ kPa}$), hydraulic limitation caps transpiration and down-regulates effective RUE.

## Stage-Gate Guardrails

- **GATE-ECOPHYS-1**: $T_{\min} < T_{\text{opt}} < T_{\max}$ in $\text{degC}$.
- **GATE-ECOPHYS-2**: Effective RUE must remain within thermodynamic pathway bounds ($C_3 \le 3.8\text{ g MJ}^{-1}\text{ PAR}$, $C_4 \le 5.2\text{ g MJ}^{-1}\text{ PAR}$).
- **GATE-ECOPHYS-3**: All yield and biomass outputs are reported in $\text{kg ha}^{-1}$ dry matter (and standard marketing moisture explicitly noted).
