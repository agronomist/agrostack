# Multi-Sensor Band Harmonization & SAR Backscatter Reference

## 1. Optical Band Alignment (Sentinel-2 MSI vs. PlanetScope SuperDove 8-Band)

| Spectral Region | Sentinel-2 Band | Central $\lambda$ ($\text{nm}$) | Resolution ($\text{m}$) | PlanetScope SuperDove Band | Central $\lambda$ ($\text{nm}$) | Primary Agronomic Target |
|---|---|---|---|---|---|---|
| Coastal Blue | B01 | 443 | 60 | Band 1 (Coastal Blue) | 443 | Aerosol scattering baseline |
| Blue | B02 | 490 | 10 | Band 2 (Blue) | 490 | Carotenoid / chlorophyll ratio, EVI atmospheric term |
| Green | B03 | 560 | 10 | Band 4 (Green) | 565 | Green peak reflectance, GNDVI |
| Red | B04 | 665 | 10 | Band 6 (Red) | 665 | Chlorophyll $a$ absorption trough, NDVI |
| Red-Edge 1 | B05 | 705 | 20 | Band 7 (Red-Edge) | 705 | High-LAI chlorophyll sensitivity (NDRE, $\text{CI}_{\text{RE}}$) |
| Red-Edge 2 | B06 | 740 | 20 | — | — | Red-edge inflection point ($\text{REIP}$) |
| Red-Edge 3 | B07 | 783 | 20 | — | — | Canopy structural transition |
| NIR Broad / Narrow | B08 / B8A | 842 / 865 | 10 / 20 | Band 8 (NIR) | 865 | Mesophyll multiple scattering, LAI |
| SWIR 1 | B11 | 1610 | 20 | — | — | Leaf equivalent water thickness $C_w$ (NDWI) |
| SWIR 2 | B12 | 2190 | 20 | — | — | Dry matter lignin/cellulose $C_m$ (NBR2, crop residue cover) |

## 2. Sentinel-1 C-Band SAR Dual-Pol Interpretation Envelope

| Crop Growth Stage | Typical $\sigma^0_{\text{VV}}$ ($\text{dB}$) | Typical $\sigma^0_{\text{VH}}$ ($\text{dB}$) | Cross-Pol $\text{VH}-\text{VV}$ ($\text{dB}$) | Dual-Pol $\text{RVI}$ | Dominant Scattering Mechanism |
|---|---|---|---|---|---|
| Bare / Newly Sown Soil | $-14.0$ to $-8.0$ | $-23.0$ to $-17.0$ | $-9.5$ to $-8.0$ | $0.25\text{--}0.42$ | Roughness + topsoil dielectric ($\text{SWC}$) surface bounce |
| Vegetative Expansion ($\text{LAI}\; 1.5\text{--}3.0$) | $-11.5$ to $-7.5$ | $-17.5$ to $-13.5$ | $-6.5$ to $-5.5$ | $0.55\text{--}0.82$ | Double-bounce stem-soil + emerging leaf volume |
| Peak Canopy / Heading ($\text{LAI} > 4.0$) | $-9.5$ to $-6.5$ | $-14.0$ to $-11.0$ | $-5.0$ to $-3.8$ | $0.88\text{--}1.15$ | Depolarized random volume scattering in upper canopy |
| Senescence / Harvest Ready | $-12.5$ to $-9.0$ | $-19.0$ to $-15.5$ | $-7.0$ to $-6.0$ | $0.45\text{--}0.65$ | Canopy drying ($C_w \downarrow$), return of soil surface penetration |
