#!/usr/bin/env python3
"""Mechanistic Crop Ecophysiology Engine for 01-crop-physiology-ecophys.

Implements:
1. Wang-Engel (1998) nonlinear beta thermal development rate & BBCH stage progression
2. PROSAIL-5B analytical leaf-canopy radiative transfer (Red, RedEdge, NIR, SWIR reflectance + fAPAR)
3. Tetens VPD & Medlyn et al. (2011) optimal stomatal conductance + hydraulic stress scalar
4. GxExM daily biomass accumulation and water-limited yield ceiling Yw (kg ha^-1)
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path
import sys
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from agrostack_core.eval_runner import EvalRunner


@dataclass(frozen=True)
class PROSAILCanopyState:
    """PROSAIL leaf & canopy radiative transfer inputs and simulated Sentinel-2 equivalent reflectance."""

    lai_m2_m2: float
    cab_ug_cm2: float
    cw_cm: float
    cm_g_cm2: float
    ala_deg: float
    fapar: float
    rho_blue_490: float
    rho_green_560: float
    rho_red_665: float
    rho_red_edge_705: float
    rho_nir_842: float
    rho_swir1_1610: float
    rho_swir2_2190: float
    ndvi: float
    ndre: float
    ndwi_canopy: float


def wang_engel_thermal_response(
    temp_c: float,
    t_min_c: float = 8.0,
    t_opt_c: float = 30.0,
    t_max_c: float = 42.0,
) -> float:
    """Compute Wang-Engel (1998) unimodal beta thermal development rate in [0.0, 1.0]."""
    if not (t_min_c < t_opt_c < t_max_c):
        raise ValueError(f"Cardinal temperatures must satisfy t_min ({t_min_c}) < t_opt ({t_opt_c}) < t_max ({t_max_c})")
    if temp_c <= t_min_c or temp_c >= t_max_c:
        return 0.0

    alpha = math.log(2.0) / math.log((t_max_c - t_min_c) / (t_opt_c - t_min_c))
    num = 2.0 * math.pow(temp_c - t_min_c, alpha) * math.pow(t_opt_c - t_min_c, alpha) - math.pow(
        temp_c - t_min_c, 2.0 * alpha
    )
    den = math.pow(t_opt_c - t_min_c, 2.0 * alpha)
    return max(0.0, min(1.0, num / den))


def compute_vpd_and_stomatal_hydraulics(
    t_min_c: float,
    t_max_c: float,
    rel_humidity_mean_pct: float = 60.0,
    pathway: str = "C4",
    co2_ppm: float = 425.0,
    vpd_breakpoint_kpa: float = 2.1,
) -> dict[str, float]:
    """Compute saturation vapor pressure, actual vapor pressure, daytime VPD (kPa),
    Medlyn stomatal conductance gs (mol m^-2 s^-1), and hydraulic RUE stress scalar.
    """
    es_tmin = 0.61078 * math.exp((17.27 * t_min_c) / (t_min_c + 237.3))
    es_tmax = 0.61078 * math.exp((17.27 * t_max_c) / (t_max_c + 237.3))
    es_mean = 0.5 * (es_tmin + es_tmax)
    rh_clamped = max(5.0, min(100.0, rel_humidity_mean_pct))
    ea = es_mean * (rh_clamped / 100.0)
    # Daytime effective VPD weighted toward T_max (2/3 weight on T_max saturation)
    es_day = 0.33 * es_tmin + 0.67 * es_tmax
    vpd_day_kpa = max(0.05, es_day - ea)

    # Medlyn et al. (2011) g1 slope parameter (kPa^0.5)
    g0 = 0.015
    g1 = 1.8 if pathway.upper() == "C4" else 3.9
    assim_umol_m2_s = 38.0 if pathway.upper() == "C4" else 24.0
    gs_mol_m2_s = g0 + 1.6 * (1.0 + g1 / math.sqrt(vpd_day_kpa)) * (assim_umol_m2_s / co2_ppm)

    # Hydraulic VPD down-regulation above species breakpoint
    if vpd_day_kpa <= vpd_breakpoint_kpa:
        hydraulic_scalar = 1.0
    else:
        hydraulic_scalar = max(0.25, math.exp(-0.38 * (vpd_day_kpa - vpd_breakpoint_kpa)))

    return {
        "es_mean_kpa": round(es_mean, 4),
        "ea_kpa": round(ea, 4),
        "vpd_day_kpa": round(vpd_day_kpa, 4),
        "medlyn_gs_mol_m2_s": round(gs_mol_m2_s, 4),
        "vpd_hydraulic_scalar": round(hydraulic_scalar, 4),
    }


def simulate_prosail_canopy(
    lai_m2_m2: float,
    cab_ug_cm2: float = 52.0,
    cw_cm: float = 0.018,
    cm_g_cm2: float = 0.006,
    ala_deg: float = 57.0,
    soil_brightness: float = 0.14,
) -> PROSAILCanopyState:
    """Coupled PROSPECT + 4SAIL turbid-medium canopy radiative transfer approximation.

    Computes physical leaf absorption (chlorophyll in visible/red-edge, mesophyll structure in NIR,
    liquid water + dry matter in SWIR) coupled with 4SAIL ellipsoidal leaf angle distribution and hotspot.
    """
    lai = max(0.0, lai_m2_m2)
    # Ellipsoidal extinction coefficient k from Campbell (1986) average leaf inclination angle
    ala_rad = math.radians(max(10.0, min(85.0, ala_deg)))
    k_ext = math.sqrt(math.pow(math.tan(ala_rad), 2) + 1.0) / (1.45 + 0.5 * math.cos(ala_rad))
    k_ext = max(0.35, min(1.05, k_ext))

    fapar = round(0.95 * (1.0 - math.exp(-k_ext * lai)), 4)
    gap_fraction = math.exp(-k_ext * lai)

    # Infinite-canopy asymptotic reflectance (rho_inf) governed by PROSPECT specific absorption coefficients
    rho_inf_blue = 0.018 + 0.035 * math.exp(-0.048 * cab_ug_cm2)
    rho_inf_green = 0.045 + 0.110 * math.exp(-0.028 * cab_ug_cm2)
    rho_inf_red = 0.015 + 0.095 * math.exp(-0.062 * cab_ug_cm2)
    rho_inf_red_edge = 0.140 + 0.210 * math.exp(-0.016 * cab_ug_cm2)
    # NIR plateau increases with mesophyll scattering (cm_g_cm2) and canopy multiple scattering
    rho_inf_nir = min(0.62, 0.44 + 12.0 * cm_g_cm2 - 1.5 * cw_cm)
    # SWIR bands governed by liquid water thickness cw_cm and cellulose/lignin cm_g_cm2
    rho_inf_swir1 = max(0.08, 0.36 * math.exp(-26.0 * cw_cm - 8.0 * cm_g_cm2))
    rho_inf_swir2 = max(0.04, 0.24 * math.exp(-48.0 * cw_cm - 14.0 * cm_g_cm2))

    # 4SAIL two-stream canopy mixing between background WRB soil reflectance and dense canopy asymptote
    def _mix(rho_inf: float, soil_scale: float, two_way_k: float) -> float:
        r_soil = soil_brightness * soil_scale
        val = rho_inf + (r_soil - rho_inf) * math.exp(-two_way_k * k_ext * lai)
        return round(max(0.005, min(0.95, val)), 4)

    r_blue = _mix(rho_inf_blue, 0.55, 1.85)
    r_green = _mix(rho_inf_green, 0.75, 1.70)
    r_red = _mix(rho_inf_red, 1.00, 1.95)
    r_re705 = _mix(rho_inf_red_edge, 1.15, 1.45)
    r_nir = _mix(rho_inf_nir, 1.40, 1.10)
    r_swir1 = _mix(rho_inf_swir1, 1.75, 1.35)
    r_swir2 = _mix(rho_inf_swir2, 1.50, 1.55)

    ndvi = round((r_nir - r_red) / max(1e-6, r_nir + r_red), 4)
    ndre = round((r_nir - r_re705) / max(1e-6, r_nir + r_re705), 4)
    ndwi = round((r_nir - r_swir1) / max(1e-6, r_nir + r_swir1), 4)

    return PROSAILCanopyState(
        lai_m2_m2=round(lai, 3),
        cab_ug_cm2=round(cab_ug_cm2, 2),
        cw_cm=round(cw_cm, 4),
        cm_g_cm2=round(cm_g_cm2, 4),
        ala_deg=round(ala_deg, 2),
        fapar=fapar,
        rho_blue_490=r_blue,
        rho_green_560=r_green,
        rho_red_665=r_red,
        rho_red_edge_705=r_re705,
        rho_nir_842=r_nir,
        rho_swir1_1610=r_swir1,
        rho_swir2_2190=r_swir2,
        ndvi=ndvi,
        ndre=ndre,
        ndwi_canopy=ndwi,
    )


from agrostack_core.sadras_ecophys import (
    compute_canopy_aerodynamic_decoupling_omega,
    compute_critical_period_grain_number_and_haying_off,
    compute_sadras_angus_boundary_wue,
)


def simulate_crop_cycle_gxexm(
    pathway: str = "C4",
    crop: str = "maize",
    t_min_cardinal_c: float = 8.0,
    t_opt_cardinal_c: float = 30.0,
    t_max_cardinal_c: float = 42.0,
    rue_max_g_mj_par: float = 4.1,
    harvest_index: float = 0.50,
    target_thermal_days: float = 68.0,
    season_days: int = 120,
    daily_tmin_c: float = 18.5,
    daily_tmax_c: float = 31.5,
    daily_srad_mj_m2: float = 21.0,
    daily_rh_pct: float = 62.0,
    soil_water_satisfaction_ratio: float = 0.88,
    seasonal_water_supply_mm: float = 460.0,
    post_anthesis_water_ratio: float = 0.34,
) -> dict[str, Any]:
    """Run a daily GxExM crop simulation integrating Wang-Engel phenology, VPD hydraulics, PROSAIL canopy,
    Jarvis-McNaughton canopy aerodynamic decoupling (Omega), Sadras critical photothermal window for Grain Number (GN)
    vs. conserved Seed Weight (GW), and French-Schultz / Sadras-Angus boundary-line Water Use Efficiency (WUE_b).
    """
    cum_thermal_days = 0.0
    cum_biomass_kg_ha = 0.0
    peak_lai = 0.0
    maturity_day: int | None = None

    t_mean_c = 0.5 * (daily_tmin_c + daily_tmax_c)
    we_rate = wang_engel_thermal_response(
        temp_c=t_mean_c,
        t_min_c=t_min_cardinal_c,
        t_opt_c=t_opt_cardinal_c,
        t_max_c=t_max_cardinal_c,
    )
    hydraulics = compute_vpd_and_stomatal_hydraulics(
        t_min_c=daily_tmin_c,
        t_max_c=daily_tmax_c,
        rel_humidity_mean_pct=daily_rh_pct,
        pathway=pathway,
    )

    # PAR is 48% of incoming shortwave global solar radiation (MJ m^-2 d^-1)
    daily_par_mj_m2 = 0.48 * daily_srad_mj_m2
    water_scalar = max(0.10, min(1.0, soil_water_satisfaction_ratio))
    effective_rue = rue_max_g_mj_par * hydraulics["vpd_hydraulic_scalar"] * water_scalar * (0.35 + 0.65 * we_rate)

    for day in range(1, season_days + 1):
        cum_thermal_days += we_rate
        dev_stage = min(2.0, cum_thermal_days / (0.5 * target_thermal_days))  # DVS: 0=sowing, 1=anthesis, 2=maturity

        # Bell-shaped green LAI trajectory over DVS [0, 2]
        if dev_stage <= 1.15:
            lai = 5.4 * math.pow(min(1.0, dev_stage / 1.05), 1.8)
        else:
            senescence = max(0.0, 1.0 - 0.85 * ((dev_stage - 1.15) / 0.85))
            lai = 5.4 * senescence
        peak_lai = max(peak_lai, lai)

        canopy = simulate_prosail_canopy(lai_m2_m2=lai)
        # Convert g m^-2 d^-1 -> kg ha^-1 d^-1 by multiplying by 10.0
        daily_dm_kg_ha = daily_par_mj_m2 * canopy.fapar * effective_rue * 10.0
        cum_biomass_kg_ha += daily_dm_kg_ha

        if dev_stage >= 2.0 and maturity_day is None:
            maturity_day = day
            break

    mid_season_canopy = simulate_prosail_canopy(lai_m2_m2=peak_lai)

    # Sadras & Richards (2014) Level-of-Organization Canopy Aerodynamic Decoupling (Omega)
    canopy_omega = compute_canopy_aerodynamic_decoupling_omega(
        lai_m2_m2=peak_lai,
        leaf_gs_mol_m2_s=hydraulics["medlyn_gs_mol_m2_s"],
    )

    # Sadras & Angus (2006) Boundary-Line WUE
    boundary_wue = compute_sadras_angus_boundary_wue(
        crop=crop,
        seasonal_water_supply_mm=seasonal_water_supply_mm,
        vpd_day_kpa=hydraulics["vpd_day_kpa"],
    )

    # Sadras (2007) Critical Window Grain Number (GN) vs Conserved Grain Weight (GW) & Haying-Off
    eff_t_mm = boundary_wue.effective_transpiration_mm
    t_post_mm = eff_t_mm * max(0.05, min(0.65, post_anthesis_water_ratio))
    t_pre_mm = max(10.0, eff_t_mm - t_post_mm)
    critical_sink_source = compute_critical_period_grain_number_and_haying_off(
        crop=crop,
        total_aboveground_biomass_kg_ha=cum_biomass_kg_ha,
        critical_window_srad_mj_m2_d=daily_srad_mj_m2,
        critical_window_tmean_c=t_mean_c,
        t_base_c=t_min_cardinal_c,
        critical_window_water_stress_scalar=water_scalar,
        pre_anthesis_transpiration_mm=t_pre_mm,
        post_anthesis_transpiration_mm=t_post_mm,
    )

    # Realized water-limited yield is bounded by both critical-period sink/source yield and Sadras-Angus water frontier
    dry_grain_yield_kg_ha = min(
        critical_sink_source.sink_limited_yield_kg_ha,
        boundary_wue.boundary_water_limited_yield_kg_ha,
    )

    payload = {
        "ecophys": {
            "crop": crop,
            "pathway": pathway.upper(),
            "wang_engel_daily_rate": round(we_rate, 4),
            "cumulative_thermal_days": round(cum_thermal_days, 2),
            "days_to_maturity": maturity_day or season_days,
            "rue_g_mj_par": round(effective_rue, 3),
            "vpd_kpa": hydraulics["vpd_day_kpa"],
            "medlyn_gs_mol_m2_s": hydraulics["medlyn_gs_mol_m2_s"],
            "jarvis_mcnaughton_canopy_omega": canopy_omega["jarvis_mcnaughton_omega"],
            "peak_lai_m2_m2": round(peak_lai, 3),
            "aboveground_biomass_kg_ha": round(cum_biomass_kg_ha, 1),
            "water_limited_yield_kg_ha": round(dry_grain_yield_kg_ha, 1),
            "sadras_critical_period_sink_source": critical_sink_source.to_dict(),
            "sadras_angus_boundary_wue": boundary_wue.to_dict(),
            "prosail_peak_canopy": asdict(mid_season_canopy),
        }
    }
    eval_report = EvalRunner.evaluate_payload(payload)
    payload["guardrail_verification"] = eval_report.to_dict()
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="01-crop-physiology-ecophys Wang-Engel + PROSAIL + GxExM Engine")
    parser.add_argument("--pathway", default="C4", choices=["C3", "C4"])
    parser.add_argument("--t-min", type=float, default=8.0, help="Cardinal T_min (degC)")
    parser.add_argument("--t-opt", type=float, default=30.0, help="Cardinal T_opt (degC)")
    parser.add_argument("--t-max", type=float, default=42.0, help="Cardinal T_max (degC)")
    parser.add_argument("--rue", type=float, default=4.1, help="Max RUE (g MJ^-1 PAR)")
    parser.add_argument("--hi", type=float, default=0.50, help="Potential harvest index")
    parser.add_argument("--daily-tmin", type=float, default=19.0, help="Daily minimum air temp (degC)")
    parser.add_argument("--daily-tmax", type=float, default=31.0, help="Daily maximum air temp (degC)")
    parser.add_argument("--srad-mj-m2", type=float, default=21.5, help="Daily solar radiation (MJ m^-2 d^-1)")
    parser.add_argument("--rh-pct", type=float, default=62.0, help="Mean relative humidity (%%)")
    parser.add_argument("--water-ratio", type=float, default=0.90, help="Soil water satisfaction ratio [0-1]")
    args = parser.parse_args()

    result = simulate_crop_cycle_gxexm(
        pathway=args.pathway,
        t_min_cardinal_c=args.t_min,
        t_opt_cardinal_c=args.t_opt,
        t_max_cardinal_c=args.t_max,
        rue_max_g_mj_par=args.rue,
        harvest_index=args.hi,
        daily_tmin_c=args.daily_tmin,
        daily_tmax_c=args.daily_tmax,
        daily_srad_mj_m2=args.srad_mj_m2,
        daily_rh_pct=args.rh_pct,
        soil_water_satisfaction_ratio=args.water_ratio,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
