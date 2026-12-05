---
name: 03-remote-sensing-geospatial
description: Multi-sensor earth observation fusion, MULTISPATI-PCA + Fuzzy c-Means management zone delineation, Ensemble Kalman Filter (EnKF) data assimilation, and hold-out testing of yield models and embeddings skill for agrostack. Handles Sentinel-2 L2A / PlanetScope optical reflectance, SCL cloud & shadow masking, Sentinel-1 C-band SAR (VH/VV backscatter & Radar Vegetation Index RVI), Thermal Land Surface Temperature (LST) / CWSI, and EnKF crop state assimilation (LAI, SWC) in strict SI units.
file_names:
  - references/multisensor_band_and_sar_specs.md
---
# 03-remote-sensing-geospatial: Multi-Sensor Fusion, Management Zones & EnKF Assimilation

Use this skill whenever ingesting satellite imagery (Sentinel-1, Sentinel-2, PlanetScope, Landsat/ECOSTRESS LST, SMAP/Sentinel-1 SWC), masking clouds in humid tropics, delineating contiguous management zones via **MULTISPATI-PCA zoning**, or assimilating remote sensing into mechanistic crop models (`01-crop-physiology-ecophys`).

---

## 1. Multi-Sensor Optical + SAR + Thermal Fusion

In tropical monsoon and humid equatorial zones (`AEZ_1_TROPICAL_WARM_HUMID`, `AEZ_2_TROPICAL_WARM_SUBHUMID`), optical cloud cover regularly exceeds $70\text{--}90\%$ during vegetative and reproductive peaks. Never interpolate blindly over multi-week cloud gaps:

1. **Optical Scene Classification (Sentinel-2 SCL / PlanetScope UDM2)**:
   - Mask SCL classes `0` (No Data), `1` (Saturated/Defective), `3` (Cloud Shadows), `8` (Cloud Medium Prob), `9` (Cloud High Prob), `10` (Thin Cirrus), `11` (Snow/Ice).
   - Compute optical indices on valid surface pixels (`SCL in {4, 5, 6, 7}`) only:
     - $\text{NDVI} = \frac{\rho_{\text{NIR}} - \rho_{\text{Red}}}{\rho_{\text{NIR}} + \rho_{\text{Red}}}$ (saturates at $\text{LAI} > 3.0$)
     - $\text{NDRE} = \frac{\rho_{\text{NIR}} - \rho_{\text{RE705}}}{\rho_{\text{NIR}} + \rho_{\text{RE705}}}$ (red-edge chlorophyll/N status up to $\text{LAI} \approx 6.0$)
     - $\text{CI}_{\text{red-edge}} = \frac{\rho_{\text{NIR}}}{\rho_{\text{RE705}}} - 1 \implies \text{LAI}_{\text{opt}} \approx 2.85 \cdot \text{CI}_{\text{red-edge}} + 0.35$
     - $\text{NDWI}_{\text{canopy}} = \frac{\rho_{\text{NIR}} - \rho_{\text{SWIR1610}}}{\rho_{\text{NIR}} + \rho_{\text{SWIR1610}}}$
2. **All-Weather Sentinel-1 C-Band SAR ($5.405\text{ GHz}$) Fallback & Co-Observation**:
   - Convert calibrated $\sigma^0_{\text{VH}}$ and $\sigma^0_{\text{VV}}$ from $\text{dB}$ to linear power ($\sigma^0_{\text{lin}} = 10^{\sigma^0_{\text{dB}}/10}$).
   - Dual-pol Radar Vegetation Index:
     $$\text{RVI} = \frac{4 \sigma^0_{\text{VH,lin}}}{\sigma^0_{\text{VV,lin}} + \sigma^0_{\text{VH,lin}}} \in [0, 1.33], \quad \text{LAI}_{\text{SAR}} \approx 4.2 \cdot \max(0, \text{RVI} - 0.22)^{1.25}$$
   - Water Cloud Model surface soil moisture ($\text{SWC}$, $\text{m}^3\text{ m}^{-3}$): strip vegetation attenuation ($\sigma^0_{\text{VV,soil,dB}} = \sigma^0_{\text{VV,dB}} + 0.45\,\text{LAI}_{\text{SAR}}$) and scale linearly between $[-15.5, -6.5]\,\text{dB}$ across $[\theta_{\text{wp}}, \theta_{\text{sat}}]$.
3. **Thermal Land Surface Temperature ($\text{LST}$, $^\circ\text{C}$) & CWSI**:
   - Convert Kelvin LST to $^\circ\text{C}$ ($\text{LST}_{^\circ\text{C}} = \text{LST}_{\text{K}} - 273.15$).
   - Empirical non-water-stressed baseline (`heuristic` `K34`, crop- and climate-specific): $\Delta T_{\text{wet}} = 1.4 - 1.95 \cdot \text{VPD}_{\text{kPa}}$, $\Delta T_{\text{dry}} = 5.5^\circ\text{C}$:
     $$\text{CWSI} = \text{clip}\left(\frac{(\text{LST}_{^\circ\text{C}} - T_{\text{air}}) - \Delta T_{\text{wet}}}{\Delta T_{\text{dry}} - \Delta T_{\text{wet}}}, \; 0.0, \; 1.0\right)$$

---

## 2. MULTISPATI-PCA + Fuzzy $c$-Means Management Zone Delineation

Univariate quantile thresholds ignore spatial autocorrelation and produce fragmented "pixel confetti" that VRA controllers cannot execute. Always follow the **4-step spatial multivariate protocol**:

1. **Step 1 — Row-Standardized Spatial Weight Matrix ($\mathbf{W}$)**:
   - For $n$ grid cells with coordinates $\mathbf{s}_i = (x_i, y_i)$ in meters, assign inverse-distance weights $w_{ij} = d_{ij}^{-1}$ for $0 < d_{ij} \le d_{\text{bw}}$ (where $d_{\text{bw}} \approx 2.2 \times \text{cell\_size}$), and row-standardize so $\sum_j w_{ij} = 1$.
2. **Step 2 — MULTISPATI-PCA**:
   - Standardize the $(n \times p)$ multi-layer feature matrix $\mathbf{X} = [\text{LAI}, \text{SWC}, \text{EC}_a, \text{Elevation}, \text{Yield}_{\text{hist}}]$ to zero mean and unit variance ($\mathbf{Z}$).
   - Diagonalize the symmetric spatial lag autocovariance operator:
     $$\mathbf{M} = \frac{1}{2n} \mathbf{Z}^T (\mathbf{W} + \mathbf{W}^T) \mathbf{Z}$$
   - Project $\mathbf{S} = \mathbf{Z}\mathbf{V}_{1:2}$ onto the top 2 eigenvectors ($\text{sPC}_1, \text{sPC}_2$), which simultaneously maximize multivariate variance $\text{Var}(\mathbf{Z}\mathbf{v})$ and spatial autocorrelation **Moran's $I(\mathbf{Z}\mathbf{v})$**.
3. **Step 3 — Fuzzy $c$-Means (FCM) with FPI & NCE Cluster Validity**:
   - Cluster $(\text{sPC}_1, \text{sPC}_2)$ across candidate zone counts $c \in \{2, 3, 4, 5\}$ with fuzziness exponent $m = 1.30$:
     $$u_{ik} = \left[\sum_{j=1}^c \left(\frac{\|\mathbf{s}_i - \mathbf{v}_k\|}{\|\mathbf{s}_i - \mathbf{v}_j\|}\right)^{\frac{2}{m-1}}\right]^{-1}, \quad \mathbf{v}_k = \frac{\sum_{i=1}^n u_{ik}^m \mathbf{s}_i}{\sum_{i=1}^n u_{ik}^m}$$
   - Compute **Fuzziness Performance Index ($\text{FPI}$)** and **Normalized Classification Entropy ($\text{NCE}$)**:
     $$F = \frac{1}{n}\sum_{i=1}^n \sum_{k=1}^c u_{ik}^2, \quad \text{FPI} = 1 - \frac{c \cdot F - 1}{c - 1}$$
     $$H = -\frac{1}{n}\sum_{i=1}^n \sum_{k=1}^c u_{ik}\ln u_{ik}, \quad \text{NCE} = \frac{H}{\ln c}$$
   - Select optimal zone count $c^*$ minimizing $\frac{1}{2}(\text{FPI} + \text{NCE})$.
4. **Step 4 — Queen-Contiguity $3 \times 3$ Modal Spatial Smoothing**:
   - Apply a $3 \times 3$ majority-vote modal filter across hard cluster labels to eliminate single-pixel speckles smaller than the implement Minimum Mapping Unit (MMU).

---

## 3. Ensemble Kalman Filter (EnKF) Crop State Assimilation

To fuse noisy satellite observations $\mathbf{y}_t = [\text{LAI}_{\text{obs}}, \text{SWC}_{\text{obs}}]^T$ with the mechanistic state vector $\mathbf{x}_t = [\text{LAI}, \text{SWC}_{\text{root}}, \text{Biomass}]^T$ across an $N$-member ensemble:
$$\mathbf{K}_t = \mathbf{P}_t^f \mathbf{H}^T \left(\mathbf{H} \mathbf{P}_t^f \mathbf{H}^T + \mathbf{R}_t\right)^{-1}, \quad \mathbf{x}_{t,i}^a = \mathbf{x}_{t,i}^f + \mathbf{K}_t \left(\mathbf{y}_t + \boldsymbol{\epsilon}_{t,i} - \mathbf{H}\mathbf{x}_{t,i}^f\right)$$
where $\mathbf{P}_t^f$ is the sample forecast covariance and $\mathbf{R}_t = \text{diag}(\sigma^2_{\text{LAI}}, \sigma^2_{\text{SWC}})$ is the sensor observation error covariance (inflated from $\sigma_{\text{LAI}} = 0.28 \to 0.52$ when optical cloud cover $>70\%$ forces SAR-only retrieval).

---

## 4. Test Gate for Predictive Models & Embeddings

Run this before trusting any model that predicts yield, crop type, N status or "similar fields" from imagery or learned embeddings.

1. **Baseline**: compare against something simple on the same split (vegetation indices plus weather, or the training-set mean).
2. **Hold out whole regions and whole years.** Random splits let near-duplicate neighbors leak into the test set. In one US county-yield test of annual satellite embeddings, training east and testing west gave corn $R^2 = 0.02$, against $0.66$ for conventional remote-sensing features; US-to-Argentina soybean gave $-2.13$ against $0.27$ ([arXiv:2601.00857](https://arxiv.org/abs/2601.00857), preprint). These results apply to that model and those tasks.
3. **Neighbor check**: before using nearest-neighbor similarity, have an agronomist judge pairs already known to be alike or different.
4. **Confounding check**: confirm each class or yield level spans several locations and years.
5. **Versioning**: store the embedding model name and version with every vector; do not compare vectors across versions without a compatibility test.
6. **Report by subgroup**: errors by region, farm size and management practice.

---

## Stage-Gate Guardrails

- **`GATE-EO-1`**: Never compute optical indices on pixels with $\text{SCL} \in \{0, 1, 3, 8, 9, 10, 11\}$.
- **`GATE-EO-2`**: SAR backscatter $\sigma^0_{\text{VV}}, \sigma^0_{\text{VH}}$ must fall in $[-32.0, +5.0]\,\text{dB}$.
- **`GATE-EO-3`**: EnKF posterior trace variance $\text{Tr}(\mathbf{P}_t^a)$ must be strictly less than prior trace variance $\text{Tr}(\mathbf{P}_t^f)$.
- **`GATE-EO-4`**: MULTISPATI-PCA zones must satisfy $\text{Moran's } I(\text{sPC}_1) > 0.25$, $\text{FPI} \le 0.75$, and $\text{NCE} \le 0.75$.
- **`GATE-EO-5`**: State the held-out regions and years and the baseline score with every predictive result. If neither was tested, label the output **unvalidated for this region and season**.
- **`GATE-SAFETY`**: Apply the [safety rules](../00-agro-router/references/safety_rules.md) before giving any rate, product or machine setting.
