---
name: 03-remote-sensing-geospatial
description: Multi-sensor earth observation fusion and data assimilation skill for agrostack. Handles Sentinel-2 L2A / PlanetScope optical reflectance, SCL cloud & shadow masking, Sentinel-1 C-band SAR (VH/VV backscatter & Radar Vegetation Index RVI for cloud-prone tropical AEZs), Thermal Land Surface Temperature (LST) / Crop Water Stress Index (CWSI), zonal management delineation, and Ensemble Kalman Filter (EnKF) crop state assimilation (LAI, SWC).
file_names:
  - scripts/eo_fusion_enkf.py
  - references/multisensor_band_and_sar_specs.md
---
# 03-remote-sensing-geospatial: Multi-Sensor Fusion, Cloud Masking, Zonal Stats & EnKF Assimilation

Use this skill whenever ingesting satellite imagery (Sentinel-1, Sentinel-2, PlanetScope, Landsat/ECOSTRESS LST, SMAP/Sentinel-1 SWC), masking clouds in humid tropics, delineating management zones, or assimilating remote sensing into mechanistic crop models (`01-crop-physiology-ecophys`).

## 1. Multi-Sensor Optical + SAR + Thermal Fusion

In tropical monsoon and humid equatorial zones (`AEZ_1_TROPICAL_WARM_HUMID`, `AEZ_2_TROPICAL_WARM_SUBHUMID`), optical cloud cover regularly exceeds $70\text{--}90\%$ during vegetative and reproductive peaks. `agrostack` never interpolates blindly over multi-week cloud gaps:
1. **Optical Scene Classification (Sentinel-2 SCL / PlanetScope UDM2)**:
   - Mask SCL classes `0` (No Data), `1` (Saturated/Defective), `3` (Cloud Shadows), `8` (Cloud Medium Prob), `9` (Cloud High Prob), `10` (Thin Cirrus), `11` (Snow/Ice).
   - Compute optical indices on valid pixels only:
     - $\text{NDVI} = \frac{\rho_{\text{NIR}} - \rho_{\text{Red}}}{\rho_{\text{NIR}} + \rho_{\text{Red}}}$ (saturates at $\text{LAI} > 3.0$)
     - $\text{NDRE} = \frac{\rho_{\text{NIR}} - \rho_{\text{RE705}}}{\rho_{\text{NIR}} + \rho_{\text{RE705}}}$ (red-edge chlorophyll/N status up to $\text{LAI} \approx 6.0$)
     - $\text{CI}_{\text{red-edge}} = \frac{\rho_{\text{NIR}}}{\rho_{\text{RE705}}} - 1$
     - $\text{NDWI}_{\text{canopy}} = \frac{\rho_{\text{NIR}} - \rho_{\text{SWIR1610}}}{\rho_{\text{NIR}} + \rho_{\text{SWIR1610}}}$
2. **All-Weather Sentinel-1 C-Band SAR ($5.405\text{ GHz}$) Fallback & Co-Observation**:
   - Convert calibrated $\sigma^0_{\text{VH}}$ and $\sigma^0_{\text{VV}}$ from $\text{dB}$ to linear power ($\sigma^0_{\text{lin}} = 10^{\sigma^0_{\text{dB}}/10}$).
   - Dual-pol Radar Vegetation Index: $\text{RVI} = \frac{4 \sigma^0_{\text{VH,lin}}}{\sigma^0_{\text{VV,lin}} + \sigma^0_{\text{VH,lin}}} \in [0, 1.33]$.
   - Cross-pol ratio $\text{CR}_{\text{dB}} = \sigma^0_{\text{VH,dB}} - \sigma^0_{\text{VV,dB}}$ tracks structural biomass and canopy volume scattering while $\sigma^0_{\text{VV}}$ corrected for vegetation attenuation estimates surface soil moisture ($\text{SWC}$, $\text{m}^3\text{ m}^{-3}$).
3. **Thermal Land Surface Temperature ($\text{LST}$, $\text{degC}$) & CWSI**:
   - Convert Kelvin LST to $\text{degC}$ via `SIConverter.kelvin_to_celsius()`.
   - Compute Crop Water Stress Index $\text{CWSI} = \frac{(T_c - T_a) - \Delta T_{\text{wet}}}{\Delta T_{\text{dry}} - \Delta T_{\text{wet}}} \in [0, 1]$.

## 2. Córdoba et al. (2013 / 2016) MULTISPATI-PCA + Fuzzy $c$-Means Management Zone Delineation

Univariate quantile thresholds ignore spatial autocorrelation and produce fragmented "salt-and-pepper" zones that machinery cannot execute. `agrostack` enforces the **Córdoba et al. (`cordoba_mz.py`) spatial multivariate protocol**:
1. **MULTISPATI-PCA (Dray et al. 2008)**:
   - Construct row-standardized inverse-distance spatial weight matrix $\mathbf{W}$ across the field grid.
   - Standardize multi-layer features $\mathbf{Z} = [\text{LAI}, \text{SWC}, \text{EC}_a, \text{Elevation}]$ and diagonalize the symmetric spatial lag autocovariance operator:
     $$\mathbf{M} = \frac{1}{2n} \mathbf{Z}^T (\mathbf{W} + \mathbf{W}^T) \mathbf{Z}$$
   - The leading spatial principal components ($\text{sPC}_1, \text{sPC}_2$) maximize the product of multivariate variance and Moran's $I$ spatial autocorrelation.
2. **Fuzzy $c$-Means (FCM) with FPI & NCE Cluster Validity**:
   - Cluster $(\text{sPC}_1, \text{sPC}_2)$ scores with fuzziness exponent $m = 1.30$ across candidate zone counts $c \in \{2, 3, 4, 5\}$.
   - Select optimal $c$ minimizing the **Fuzziness Performance Index ($\text{FPI}$)** and **Normalized Classification Entropy ($\text{NCE}$)**.
3. **Queen-Contiguity Modal Spatial Smoothing**:
   - Apply a $3 \times 3$ majority-vote modal filter so every management unit meets the implement Minimum Mapping Unit (MMU) and increases post-smoothing Moran's $I$.

## 3. Ensemble Kalman Filter (EnKF) Crop State Assimilation

To fuse noisy satellite observations $\mathbf{y}_t = [\text{LAI}_{\text{obs}}, \text{SWC}_{\text{obs}}]^T$ with the mechanistic state vector $\mathbf{x}_t = [\text{LAI}, \text{SWC}_{\text{root}}, \text{Biomass}]^T$ across an $N$-member ensemble:
$$\mathbf{K}_t = \mathbf{P}_t^f \mathbf{H}^T \left(\mathbf{H} \mathbf{P}_t^f \mathbf{H}^T + \mathbf{R}_t\right)^{-1}, \quad \mathbf{x}_{t,i}^a = \mathbf{x}_{t,i}^f + \mathbf{K}_t \left(\mathbf{y}_t + \boldsymbol{\epsilon}_{t,i} - \mathbf{H}\mathbf{x}_{t,i}^f\right)$$
where $\mathbf{P}_t^f$ is the sample forecast covariance and $\mathbf{R}_t$ is the sensor observation error covariance (inflated when optical clouds force SAR-only retrieval).

## Stage-Gate Guardrails

- **GATE-EO-1**: Never compute optical indices on pixels with SCL $\in \{0, 1, 3, 8, 9, 10, 11\}$.
- **GATE-EO-2**: SAR backscatter $\sigma^0_{\text{VV}}, \sigma^0_{\text{VH}}$ must fall in $[-32.0, +5.0]\,\text{dB}$.
- **GATE-EO-3**: EnKF posterior trace variance $\text{Tr}(\mathbf{P}_t^a)$ must be strictly less than prior trace variance $\text{Tr}(\mathbf{P}_t^f)$.
- **GATE-EO-4**: Management zones must be delineated via Córdoba et al. MULTISPATI-PCA + Fuzzy $c$-Means (`spca_morans_i_per_axis[0] > 0.25`, `FPI < 0.65`, `NCE < 0.65`).
