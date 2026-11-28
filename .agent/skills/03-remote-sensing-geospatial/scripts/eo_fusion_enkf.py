#!/usr/bin/env python3
"""Multi-Sensor Earth Observation Fusion, Cloud Masking, Zonal Stats & EnKF Assimilation Engine.

Implements:
1. Sentinel-2 L2A Scene Classification Layer (SCL) cloud/shadow masking & spectral vegetation indices (NDVI, NDRE, CI_re, NDWI)
2. Sentinel-1 C-band SAR dual-pol (VH/VV) Radar Vegetation Index (RVI) & Water Cloud Model soil moisture retrieval
3. Thermal Land Surface Temperature (LST in degC) & Crop Water Stress Index (CWSI)
4. Zonal management polygon segmentation (Low / Medium / High productivity zones)
5. Ensemble Kalman Filter (EnKF) state update assimilating EO LAI + SWC into crop forecast ensemble
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


INVALID_SCL_CLASSES = {0, 1, 3, 8, 9, 10, 11}  # Valid surface classes: 4 (Vegetation), 5 (Bare Soil), 6 (Water), 7 (Unclassified/Low Prob)


def mask_clouds_and_compute_indices(
    red_b04: np.ndarray,
    re1_b05: np.ndarray,
    nir_b08: np.ndarray,
    swir1_b11: np.ndarray,
    scl_layer: np.ndarray,
) -> dict[str, Any]:
    """Apply Sentinel-2 SCL cloud/shadow mask and compute valid-pixel optical vegetation indices."""
    valid_mask = ~np.isin(scl_layer, list(INVALID_SCL_CLASSES))
    total_pixels = int(scl_layer.size)
    valid_pixels = int(np.sum(valid_mask))
    cloud_free_fraction = valid_pixels / max(1, total_pixels)

    eps = 1e-6
    ndvi = np.where(valid_mask, (nir_b08 - red_b04) / np.maximum(eps, nir_b08 + red_b04), np.nan)
    ndre = np.where(valid_mask, (nir_b08 - re1_b05) / np.maximum(eps, nir_b08 + re1_b05), np.nan)
    ci_re = np.where(valid_mask, (nir_b08 / np.maximum(eps, re1_b05)) - 1.0, np.nan)
    ndwi = np.where(valid_mask, (nir_b08 - swir1_b11) / np.maximum(eps, nir_b08 + swir1_b11), np.nan)

    # Empirical red-edge LAI inversion when optical data are available
    optical_lai_grid = np.where(valid_mask, np.clip(2.85 * ci_re + 0.35, 0.05, 7.5), np.nan)

    return {
        "total_pixels": total_pixels,
        "valid_pixels": valid_pixels,
        "cloud_free_fraction": round(cloud_free_fraction, 4),
        "optical_usable": cloud_free_fraction >= 0.30,
        "mean_ndvi": round(float(np.nanmean(ndvi)), 4) if valid_pixels > 0 else None,
        "mean_ndre": round(float(np.nanmean(ndre)), 4) if valid_pixels > 0 else None,
        "mean_ci_red_edge": round(float(np.nanmean(ci_re)), 4) if valid_pixels > 0 else None,
        "mean_ndwi_canopy": round(float(np.nanmean(ndwi)), 4) if valid_pixels > 0 else None,
        "optical_lai_mean_m2_m2": round(float(np.nanmean(optical_lai_grid)), 3) if valid_pixels > 0 else None,
        "optical_lai_grid": optical_lai_grid,
        "valid_mask": valid_mask,
    }


def compute_sar_rvi_and_swc(
    sigma0_vv_db: np.ndarray,
    sigma0_vh_db: np.ndarray,
    theta_wp: float = 0.14,
    theta_sat: float = 0.46,
) -> dict[str, Any]:
    """Compute Sentinel-1 C-band dual-pol Radar Vegetation Index (RVI), SAR-derived LAI, and surface SWC (m^3 m^-3)."""
    if np.any(sigma0_vv_db < -35.0) or np.any(sigma0_vv_db > 8.0):
        raise ValueError("Sentinel-1 VV backscatter out of physical bounds [-35, +8] dB")
    if np.any(sigma0_vh_db < -38.0) or np.any(sigma0_vh_db > 5.0):
        raise ValueError("Sentinel-1 VH backscatter out of physical bounds [-38, +5] dB")

    vv_lin = np.power(10.0, sigma0_vv_db / 10.0)
    vh_lin = np.power(10.0, sigma0_vh_db / 10.0)
    rvi = (4.0 * vh_lin) / np.maximum(1e-9, vv_lin + vh_lin)
    cr_db = sigma0_vh_db - sigma0_vv_db

    # Water Cloud Model inversion for all-weather LAI and surface soil moisture
    sar_lai_grid = np.clip(4.2 * np.power(np.clip(rvi - 0.22, 0.0, 1.1), 1.25), 0.1, 6.8)
    # Remove vegetation attenuation from VV dB to estimate soil dielectric wetness index
    vv_soil_db = sigma0_vv_db + 0.45 * sar_lai_grid
    wetness_norm = np.clip((vv_soil_db - (-15.5)) / ((-6.5) - (-15.5)), 0.0, 1.0)
    swc_grid_m3_m3 = theta_wp + wetness_norm * (theta_sat - theta_wp)

    return {
        "mean_vv_db": round(float(np.mean(sigma0_vv_db)), 3),
        "mean_vh_db": round(float(np.mean(sigma0_vh_db)), 3),
        "mean_cross_pol_vh_vv_db": round(float(np.mean(cr_db)), 3),
        "mean_rvi": round(float(np.mean(rvi)), 4),
        "sar_lai_mean_m2_m2": round(float(np.mean(sar_lai_grid)), 3),
        "sar_swc_mean_m3_m3": round(float(np.mean(swc_grid_m3_m3)), 4),
        "sar_lai_grid": sar_lai_grid,
        "sar_swc_grid": swc_grid_m3_m3,
    }


def compute_thermal_cwsi(
    lst_c: np.ndarray,
    air_temp_c: float,
    vpd_kpa: float,
) -> dict[str, float]:
    """Compute Crop Water Stress Index (CWSI) from thermal Land Surface Temperature (degC) and VPD (kPa)."""
    # Non-water-stressed baseline (Idso et al. 1981): dT_wet = a - b * VPD
    dt_wet = 1.4 - 1.95 * vpd_kpa
    # Upper dry non-transpiring canopy baseline (degC above air temp)
    dt_dry = 5.5
    dt_obs = lst_c - air_temp_c
    cwsi_grid = np.clip((dt_obs - dt_wet) / max(0.5, dt_dry - dt_wet), 0.0, 1.0)
    return {
        "mean_lst_degc": round(float(np.mean(lst_c)), 2),
        "air_temp_degc": round(air_temp_c, 2),
        "mean_canopy_air_diff_degc": round(float(np.mean(dt_obs)), 2),
        "mean_cwsi": round(float(np.mean(cwsi_grid)), 4),
    }


def run_enkf_state_assimilation(
    prior_lai_mean: float,
    prior_swc_mean: float,
    prior_biomass_kg_ha: float,
    obs_lai: float,
    obs_swc: float,
    obs_lai_std: float = 0.35,
    obs_swc_std: float = 0.035,
    ensemble_size: int = 50,
    random_seed: int = 42,
) -> dict[str, Any]:
    """Assimilate observed LAI (m^2 m^-2) and root-zone SWC (m^3 m^-3) into mechanistic state vector [LAI, SWC, Biomass]
    using a stochastic Ensemble Kalman Filter (EnKF).
    """
    rng = np.random.default_rng(random_seed)

    # Build correlated forecast ensemble X_f of shape (3, N): [LAI, SWC, Biomass_kg_ha]
    lai_f = np.clip(rng.normal(prior_lai_mean, 0.55, size=ensemble_size), 0.1, 8.0)
    swc_f = np.clip(
        prior_swc_mean + 0.04 * (lai_f - prior_lai_mean) + rng.normal(0.0, 0.045, size=ensemble_size),
        0.05,
        0.55,
    )
    # Biomass correlates strongly with LAI and SWC in the mechanistic forecast ensemble
    bio_f = np.clip(
        prior_biomass_kg_ha
        + 1350.0 * (lai_f - prior_lai_mean)
        + 9500.0 * (swc_f - prior_swc_mean)
        + rng.normal(0.0, 420.0, size=ensemble_size),
        200.0,
        35000.0,
    )
    X_f = np.vstack([lai_f, swc_f, bio_f])  # (3, N)

    # Sample forecast error covariance P_f (3 x 3)
    P_f = np.cov(X_f)
    # Observation operator H (2 x 3) observing LAI and SWC
    H = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
    # Observation error covariance R (2 x 2)
    R = np.diag([obs_lai_std**2, obs_swc_std**2])

    # Kalman Gain K = P_f H^T (H P_f H^T + R)^-1
    S = H @ P_f @ H.T + R
    K = P_f @ H.T @ np.linalg.inv(S)

    # Perturbed observation matrix Y (2 x N)
    y_vec = np.array([[obs_lai], [obs_swc]])
    obs_perturb = np.vstack(
        [
            rng.normal(0.0, obs_lai_std, size=ensemble_size),
            rng.normal(0.0, obs_swc_std, size=ensemble_size),
        ]
    )
    Y = y_vec + obs_perturb

    # Analysis update X_a = X_f + K (Y - H X_f)
    X_a = X_f + K @ (Y - H @ X_f)
    X_a[0, :] = np.clip(X_a[0, :], 0.05, 8.5)
    X_a[1, :] = np.clip(X_a[1, :], 0.05, 0.60)
    X_a[2, :] = np.clip(X_a[2, :], 100.0, 40000.0)
    P_a = np.cov(X_a)

    # Check variance reduction on observed state variables [LAI, SWC]
    prior_obs_var = float(P_f[0, 0] + P_f[1, 1])
    post_obs_var = float(P_a[0, 0] + P_a[1, 1])

    return {
        "ensemble_size": ensemble_size,
        "prior_state": {
            "lai_m2_m2": round(float(np.mean(X_f[0, :])), 3),
            "lai_std": round(float(np.std(X_f[0, :])), 3),
            "swc_m3_m3": round(float(np.mean(X_f[1, :])), 4),
            "swc_std": round(float(np.std(X_f[1, :])), 4),
            "biomass_kg_ha": round(float(np.mean(X_f[2, :])), 1),
            "biomass_std": round(float(np.std(X_f[2, :])), 1),
        },
        "observations": {
            "obs_lai_m2_m2": round(obs_lai, 3),
            "obs_swc_m3_m3": round(obs_swc, 4),
            "obs_lai_std": round(obs_lai_std, 3),
            "obs_swc_std": round(obs_swc_std, 4),
        },
        "posterior_state": {
            "lai_m2_m2": round(float(np.mean(X_a[0, :])), 3),
            "lai_std": round(float(np.std(X_a[0, :])), 3),
            "swc_m3_m3": round(float(np.mean(X_a[1, :])), 4),
            "swc_std": round(float(np.std(X_a[1, :])), 4),
            "biomass_kg_ha": round(float(np.mean(X_a[2, :])), 1),
            "biomass_std": round(float(np.std(X_a[2, :])), 1),
        },
        "kalman_gain_diagonal": [round(float(K[0, 0]), 4), round(float(K[1, 1]), 4)],
        "variance_reduction_passed": post_obs_var < prior_obs_var,
        "prior_lai_swc_trace_var": round(prior_obs_var, 5),
        "posterior_lai_swc_trace_var": round(post_obs_var, 5),
    }


from agrostack_core.cordoba_mz import delineate_cordoba_management_zones
from agrostack_core.decision_log import AgroDecisionLogger
from agrostack_core.units import ExplainedMetric


def delineate_zonal_management_grid(
    fused_lai_grid: np.ndarray,
    swc_grid: np.ndarray | None = None,
    eca_dsm_grid: np.ndarray | None = None,
    elevation_m_grid: np.ndarray | None = None,
    field_area_ha: float = 120.0,
    prefer_c: int | None = 3,
) -> dict[str, Any]:
    """Delineate contiguous management zones using the Córdoba et al. (2013/2016) MULTISPATI-PCA + Fuzzy c-Means protocol.

    Combines spatial variation across fused LAI (m^2 m^-2), surface soil water content SWC (m^3 m^-3),
    apparent electrical conductivity ECa (dS m^-1), and micro-elevation (m) via Moran's I spatial principal components
    and Fuzzy c-Means clustering validated with FPI and NCE.
    """
    shape = fused_lai_grid.shape
    if swc_grid is None:
        swc_grid = 0.16 + 0.032 * fused_lai_grid
    if eca_dsm_grid is None:
        eca_dsm_grid = 0.25 + 0.08 * fused_lai_grid
    if elevation_m_grid is None:
        r_idx, c_idx = np.meshgrid(np.linspace(0.0, 1.0, shape[0]), np.linspace(0.0, 1.0, shape[1]), indexing="ij")
        elevation_m_grid = 385.0 - 4.5 * r_idx - 2.2 * c_idx

    cordoba_res = delineate_cordoba_management_zones(
        feature_grids={
            "lai_m2_m2": fused_lai_grid,
            "swc_m3_m3": swc_grid,
            "eca_ds_m": eca_dsm_grid,
            "elevation_m": elevation_m_grid,
        },
        field_area_ha=field_area_ha,
        prefer_c=prefer_c,
    )
    return cordoba_res.to_dict()


def execute_eo_fusion_pipeline(
    cloud_fraction: float = 0.25,
    prior_lai: float = 3.2,
    prior_swc: float = 0.26,
    prior_biomass_kg_ha: float = 6400.0,
    field_area_ha: float = 120.0,
    seed: int = 42,
    decision_log_path: str | None = None,
) -> dict[str, Any]:
    """Run Sentinel-1/2 + Thermal LST fusion, Córdoba et al. MULTISPATI-PCA + Fuzzy c-Means management zone delineation,
    and EnKF state assimilation.
    """
    rng = np.random.default_rng(seed)
    shape = (12, 12)

    # Spatial catenary gradient of soil texture/ECa/elevation and true canopy vigor across field
    x_grad = np.linspace(0.7, 1.3, shape[1])[None, :] * np.linspace(0.85, 1.15, shape[0])[:, None]
    red = np.clip(0.045 / x_grad + rng.normal(0.0, 0.003, shape), 0.015, 0.18)
    re1 = np.clip(0.14 / np.sqrt(x_grad) + rng.normal(0.0, 0.005, shape), 0.06, 0.28)
    nir = np.clip(0.42 * x_grad + rng.normal(0.0, 0.015, shape), 0.18, 0.65)
    swir1 = np.clip(0.18 / np.sqrt(x_grad) + rng.normal(0.0, 0.008, shape), 0.08, 0.35)

    # Generate SCL cloud mask matching requested cloud_fraction
    scl = np.where(rng.random(shape) < cloud_fraction, 9, 4)
    opt_res = mask_clouds_and_compute_indices(red, re1, nir, swir1, scl)

    # Sentinel-1 C-band SAR dual-pol grid
    vv_db = np.clip(-9.2 + 1.8 * (x_grad - 1.0) + rng.normal(0.0, 0.35, shape), -16.0, -5.0)
    vh_db = np.clip(-14.5 + 3.1 * (x_grad - 1.0) + rng.normal(0.0, 0.40, shape), -24.0, -9.0)
    sar_res = compute_sar_rvi_and_swc(vv_db, vh_db)

    # Fuse optical LAI where cloud-free, falling back to SAR RVI LAI under cloud mask
    opt_grid = opt_res.pop("optical_lai_grid")
    valid_mask = opt_res.pop("valid_mask")
    sar_lai_grid = sar_res.pop("sar_lai_grid")
    sar_swc_grid = sar_res.pop("sar_swc_grid")

    fused_lai_grid = np.where(valid_mask, 0.75 * opt_grid + 0.25 * sar_lai_grid, sar_lai_grid)
    fused_obs_lai = float(np.mean(fused_lai_grid))
    fused_obs_swc = float(np.mean(sar_swc_grid))

    # Inflate LAI observation error if cloud cover forced SAR-dominant retrieval
    obs_lai_std = 0.28 if opt_res["optical_usable"] else 0.52
    fusion_mode = "OPTICAL_SAR_WEIGHTED" if opt_res["optical_usable"] else "SAR_ALL_WEATHER_FALLBACK"

    thermal_lst_c = np.clip(29.5 - 2.4 * (x_grad - 1.0) + rng.normal(0.0, 0.3, shape), 20.0, 42.0)
    thermal_res = compute_thermal_cwsi(thermal_lst_c, air_temp_c=28.0, vpd_kpa=1.75)

    # Spatially structured ECa (dS m^-1) and elevation (m) layers for Córdoba MULTISPATI-PCA
    eca_grid = np.clip(0.38 * x_grad + rng.normal(0.0, 0.02, shape), 0.10, 1.20)
    elev_grid = np.clip(390.0 - 12.0 * (x_grad - 0.7) + rng.normal(0.0, 0.2, shape), 350.0, 420.0)
    cordoba_mz = delineate_zonal_management_grid(
        fused_lai_grid=fused_lai_grid,
        swc_grid=sar_swc_grid,
        eca_dsm_grid=eca_grid,
        elevation_m_grid=elev_grid,
        field_area_ha=field_area_ha,
        prefer_c=3,
    )

    enkf_res = run_enkf_state_assimilation(
        prior_lai_mean=prior_lai,
        prior_swc_mean=prior_swc,
        prior_biomass_kg_ha=prior_biomass_kg_ha,
        obs_lai=fused_obs_lai,
        obs_swc=fused_obs_swc,
        obs_lai_std=obs_lai_std,
    )

    explained_posterior_lai = ExplainedMetric(
        value=enkf_res["posterior_state"]["lai_m2_m2"],
        unit="m^2 m^-2",
        active_limiter=(
            "Sentinel-1 C-band SAR RVI volume-scattering noise floor under >70% optical cloud cover"
            if not opt_res["optical_usable"]
            else "Sentinel-2 Red-Edge (705nm) + Sentinel-1 VH/VV EnKF observation covariance"
        ),
        uncertainty_std=enkf_res["posterior_state"]["lai_std"],
        data_tier="tier_3_local_calibrated" if opt_res["optical_usable"] else "tier_1_global_gridded",
        noise_floor=0.15,
    )

    if decision_log_path:
        logger = AgroDecisionLogger(decision_log_path)
        logger.append(
            phase="03-remote-sensing-geospatial",
            decision=f"selected {fusion_mode} and delineated {cordoba_mz['optimal_c_clusters']} Cordoba MULTISPATI-PCA zones",
            why=f"cloud_free_fraction={opt_res['cloud_free_fraction']:.2f}; minimized FPI={cordoba_mz['optimal_fpi']} & NCE={cordoba_mz['optimal_nce']}",
            evidence=f"eo_fusion_enkf.py:execute_eo_fusion_pipeline, sPCA1_MoranI={cordoba_mz['spca_morans_i_per_axis'][0]}",
            result=f"posterior_LAI={enkf_res['posterior_state']['lai_m2_m2']}±{enkf_res['posterior_state']['lai_std']}",
        )

    return {
        "optical_sentinel2_summary": opt_res,
        "sar_sentinel1_summary": sar_res,
        "thermal_lst_cwsi_summary": thermal_res,
        "sensor_fusion_mode": fusion_mode,
        "fused_field_lai_m2_m2": round(fused_obs_lai, 3),
        "fused_field_swc_m3_m3": round(fused_obs_swc, 4),
        "explained_posterior_lai": explained_posterior_lai.to_dict(),
        "cordoba_multispati_pca_zones": cordoba_mz,
        "zonal_management_delineation": cordoba_mz["zones"],
        "enkf_assimilation": enkf_res,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="03-remote-sensing-geospatial Multi-Sensor Fusion & EnKF Engine")
    parser.add_argument("--cloud-fraction", type=float, default=0.25, help="Simulated optical cloud cover fraction [0.0-1.0]")
    parser.add_argument("--prior-lai", type=float, default=3.2, help="Crop model prior LAI (m^2 m^-2)")
    parser.add_argument("--prior-swc", type=float, default=0.26, help="Crop model prior root-zone SWC (m^3 m^-3)")
    parser.add_argument("--prior-biomass", type=float, default=6400.0, help="Crop model prior biomass (kg ha^-1)")
    parser.add_argument("--area-ha", type=float, default=120.0, help="Field area (ha)")
    args = parser.parse_args()

    result = execute_eo_fusion_pipeline(
        cloud_fraction=args.cloud_fraction,
        prior_lai=args.prior_lai,
        prior_swc=args.prior_swc,
        prior_biomass_kg_ha=args.prior_biomass,
        field_area_ha=args.area_ha,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
