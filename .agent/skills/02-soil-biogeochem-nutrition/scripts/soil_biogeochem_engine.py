#!/usr/bin/env python3
"""Mechanistic Soil Biogeochemistry & Nutrient Stoichiometry Engine for 02-soil-biogeochem-nutrition.

Implements:
1. MAOM vs POM physical carbon fractionation and Hassink (1997) / Six et al. (2002) mineral saturation deficit
2. RothC-26.3 5-pool first-order carbon turnover kinetics (DPM, RPM, BIO, HUM, IOM)
3. QUEFTS (Janssen et al. 1990; Sattari et al. 2014) coupled N-P-K stoichiometry and fertilizer prescription in SI units
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from agrostack_core.eval_runner import EvalRunner
from agrostack_core.schemas import SoilProfileWRB, WRBReferenceGroup
from agrostack_core.units import SIConverter, SoilTestExtractor


WRB_RECOVERY_PRIORS: dict[WRBReferenceGroup, tuple[float, float, float]] = {
    WRBReferenceGroup.FERRALSOL: (0.50, 0.12, 0.55),
    WRBReferenceGroup.ANDOSOL: (0.52, 0.09, 0.58),
    WRBReferenceGroup.ACRISOL: (0.48, 0.15, 0.52),
    WRBReferenceGroup.LIXISOL: (0.50, 0.22, 0.55),
    WRBReferenceGroup.NITISOL: (0.55, 0.16, 0.60),
    WRBReferenceGroup.VERTISOL: (0.46, 0.24, 0.62),
    WRBReferenceGroup.CHERNOZEM: (0.60, 0.28, 0.65),
    WRBReferenceGroup.PHAEOZEM: (0.60, 0.28, 0.65),
    WRBReferenceGroup.LUVISOL: (0.58, 0.26, 0.62),
    WRBReferenceGroup.ARENOSOL: (0.40, 0.25, 0.42),
    WRBReferenceGroup.CALCISOL: (0.52, 0.16, 0.60),
    WRBReferenceGroup.SOLONETZ: (0.42, 0.20, 0.55),
}

QUEFTS_CROP_ENVELOPES: dict[str, dict[str, tuple[float, float]]] = {
    "maize": {"N": (29.0, 74.0), "P": (195.0, 590.0), "K": (38.0, 125.0)},
    "wheat": {"N": (27.0, 65.0), "P": (175.0, 510.0), "K": (34.0, 110.0)},
    "paddy_rice": {"N": (35.0, 78.0), "P": (210.0, 610.0), "K": (36.0, 115.0)},
    "soybean": {"N": (13.0, 24.0), "P": (110.0, 330.0), "K": (25.0, 78.0)},
    "cassava": {"N": (42.0, 96.0), "P": (250.0, 720.0), "K": (32.0, 102.0)},
}


def compute_maom_pom_saturation(
    soc_g_kg: float,
    clay_g_kg: float,
    silt_g_kg: float,
    measured_maom_c_g_kg: float | None = None,
) -> dict[str, float]:
    """Compute Hassink (1997) / Six et al. (2002) mineral-associated carbon saturation limit and MAOM/POM partition."""
    fine_pct = (clay_g_kg + 0.5 * silt_g_kg) / 10.0
    c_sat_maom_g_kg = 4.09 + 0.37 * fine_pct

    if measured_maom_c_g_kg is not None:
        maom_c = min(soc_g_kg, measured_maom_c_g_kg)
    else:
        # Asymptotic saturation curve: at low SOC, ~78% is in MAOM; as SOC exceeds C_sat, excess enters POM
        maom_c = min(soc_g_kg * 0.85, c_sat_maom_g_kg * (1.0 - math.exp(-0.95 * soc_g_kg / max(1.0, c_sat_maom_g_kg))))

    pom_c = max(0.0, soc_g_kg - maom_c)
    sat_ratio = maom_c / max(0.1, c_sat_maom_g_kg)
    sat_deficit_g_kg = max(0.0, c_sat_maom_g_kg - maom_c)
    # Effective stabilization efficiency of new C inputs onto mineral surfaces decreases as MAOM approaches saturation
    mineral_stabilization_efficiency = max(0.05, 0.45 * (1.0 - min(1.0, sat_ratio)))

    return {
        "total_soc_g_kg": round(soc_g_kg, 2),
        "maom_c_g_kg": round(maom_c, 2),
        "pom_c_g_kg": round(pom_c, 2),
        "hassink_maom_saturation_limit_g_kg": round(c_sat_maom_g_kg, 2),
        "maom_saturation_ratio": round(sat_ratio, 3),
        "maom_saturation_deficit_g_kg": round(sat_deficit_g_kg, 2),
        "marginal_mineral_stabilization_efficiency": round(mineral_stabilization_efficiency, 4),
    }


def simulate_rothc_5pool_annual(
    initial_soc_mg_ha: float,
    clay_g_kg: float,
    annual_residue_c_input_mg_ha: float = 3.5,
    annual_manure_c_input_mg_ha: float = 0.0,
    dpm_rpm_ratio: float = 1.44,
    mean_annual_temp_c: float = 22.0,
    moisture_rate_modifier_b: float = 0.75,
    soil_cover_modifier_c: float = 0.6,
    years: int = 10,
) -> dict[str, Any]:
    """Run RothC-26.3 5-pool first-order carbon dynamics over N years (stocks in Mg C ha^-1)."""
    clay_pct = clay_g_kg / 10.0
    # Falloon et al. (1998) inert organic matter (IOM)
    iom = min(initial_soc_mg_ha * 0.25, 0.049 * math.pow(max(1.0, initial_soc_mg_ha), 1.139))
    active_soc = max(0.5, initial_soc_mg_ha - iom)

    # Initial equilibrium partitioning of active SOC
    dpm = active_soc * 0.015
    rpm = active_soc * 0.125
    bio = active_soc * 0.025
    hum = active_soc * 0.835

    # Rate constants (yr^-1)
    k_dpm, k_rpm, k_bio, k_hum = 10.0, 0.3, 0.66, 0.02

    # RothC temperature response factor a(T)
    a_temp = 47.91 / (1.0 + math.exp(106.06 / (mean_annual_temp_c + 18.27)))
    rate_mod = a_temp * max(0.2, min(1.0, moisture_rate_modifier_b)) * soil_cover_modifier_c

    # Clay-dependent partitioning ratio x = CO2 / (BIO + HUM)
    x_ratio = 1.67 * (1.85 + 1.60 * math.exp(-0.0786 * clay_pct))
    frac_retained = 1.0 / (1.0 + x_ratio)
    frac_bio = 0.46 * frac_retained
    frac_hum = 0.54 * frac_retained

    f_dpm = dpm_rpm_ratio / (1.0 + dpm_rpm_ratio)
    f_rpm = 1.0 - f_dpm

    trajectory: list[dict[str, float]] = []
    dt = 1.0 / 12.0  # Monthly integration step

    for yr in range(1, years + 1):
        for _ in range(12):
            # Add monthly plant residue + farmyard manure (FYM: 49% DPM, 49% RPM, 2% HUM)
            dpm += (annual_residue_c_input_mg_ha * f_dpm + annual_manure_c_input_mg_ha * 0.49) * dt
            rpm += (annual_residue_c_input_mg_ha * f_rpm + annual_manure_c_input_mg_ha * 0.49) * dt
            hum += (annual_manure_c_input_mg_ha * 0.02) * dt

            dec_dpm = dpm * (1.0 - math.exp(-k_dpm * rate_mod * dt))
            dec_rpm = rpm * (1.0 - math.exp(-k_rpm * rate_mod * dt))
            dec_bio = bio * (1.0 - math.exp(-k_bio * rate_mod * dt))
            dec_hum = hum * (1.0 - math.exp(-k_hum * rate_mod * dt))

            total_dec = dec_dpm + dec_rpm + dec_bio + dec_hum
            dpm = max(0.0, dpm - dec_dpm)
            rpm = max(0.0, rpm - dec_rpm)
            bio = max(0.0, bio - dec_bio + total_dec * frac_bio)
            hum = max(0.0, hum - dec_hum + total_dec * frac_hum)

        total_soc = dpm + rpm + bio + hum + iom
        trajectory.append(
            {
                "year": yr,
                "DPM_mg_c_ha": round(dpm, 3),
                "RPM_mg_c_ha": round(rpm, 3),
                "BIO_mg_c_ha": round(bio, 3),
                "HUM_mg_c_ha": round(hum, 3),
                "IOM_mg_c_ha": round(iom, 3),
                "total_soc_mg_c_ha": round(total_soc, 3),
            }
        )

    delta_soc = trajectory[-1]["total_soc_mg_c_ha"] - initial_soc_mg_ha
    return {
        "initial_soc_mg_c_ha": round(initial_soc_mg_ha, 3),
        "final_soc_mg_c_ha": trajectory[-1]["total_soc_mg_c_ha"],
        "net_soc_change_mg_c_ha": round(delta_soc, 3),
        "annualized_c_sequestration_kg_c_ha_yr": round((delta_soc * 1000.0) / max(1, years), 1),
        "rate_modifier_abc": round(rate_mod, 4),
        "co2_to_retained_ratio_x": round(x_ratio, 3),
        "final_pools": trajectory[-1],
    }


def optimize_quefts_npk(
    crop: str,
    target_yield_kg_ha: float,
    water_limited_yield_ceiling_kg_ha: float,
    wrb_group: WRBReferenceGroup,
    soc_g_kg: float,
    ph_h2o: float,
    extractable_p_mg_kg: float,
    p_extractor: SoilTestExtractor,
    exchangeable_k_mg_kg: float,
    k_extractor: SoilTestExtractor = SoilTestExtractor.AMMONIUM_ACETATE,
    clay_g_kg: float = 350.0,
) -> dict[str, Any]:
    """Run QUEFTS coupled N-P-K stoichiometry to compute indigenous supply, balanced uptake, and elemental fertilizer rates."""
    crop_key = crop.strip().lower()
    if crop_key not in QUEFTS_CROP_ENVELOPES:
        crop_key = "maize"
    envelopes = QUEFTS_CROP_ENVELOPES[crop_key]

    # Harmonize P to Olsen-P and K to NH4OAc-K (mg kg^-1)
    p_harm = SIConverter.harmonize_phosphorus_to_olsen(
        value_mg_kg=extractable_p_mg_kg,
        source_extractor=p_extractor,
        soil_ph_water=ph_h2o,
        clay_g_kg=clay_g_kg,
    )
    olsen_p_mg_kg = p_harm.harmonized_value_mg_kg
    nh4oac_k_mg_kg = SIConverter.harmonize_potassium_to_ammonium_acetate(
        value_mg_kg=exchangeable_k_mg_kg,
        source_extractor=k_extractor,
    )
    k_cmol_kg = nh4oac_k_mg_kg / 391.0  # 1 cmol(+) K kg^-1 = 391 mg K kg^-1

    # QUEFTS pH correction factors f_N(pH), f_P(pH), f_K(pH) (Janssen et al. 1990)
    f_n_ph = max(0.25, min(1.0, 0.25 * (ph_h2o - 3.0)))
    f_p_ph = max(0.15, min(1.0, 1.0 - 0.50 * math.pow(ph_h2o - 6.0, 2) / 4.0))
    f_k_ph = max(0.40, min(1.2, 0.625 * (3.4 - 0.4 * ph_h2o) if ph_h2o > 5.0 else 1.0))

    # Indigenous nutrient supply from unfertilized soil (kg ha^-1)
    s_n_kg_ha = max(15.0, 6.8 * f_n_ph * soc_g_kg)
    s_p_kg_ha = max(2.5, 0.35 * f_p_ph * soc_g_kg + 0.50 * olsen_p_mg_kg)
    s_k_kg_ha = max(20.0, (400.0 * f_k_ph * k_cmol_kg) / (2.0 + 0.9 * soc_g_kg))

    # Cap target yield at 95% of water-limited yield potential Yw to avoid steep diminishing returns
    effective_target_y = min(target_yield_kg_ha, 0.95 * water_limited_yield_ceiling_kg_ha)

    # Balanced physiological internal efficiency (harmonic midpoint between accumulation a_i and dilution d_i)
    def _balanced_ie(a_val: float, d_val: float, y_ratio: float) -> float:
        # As yield approaches Yw (y_ratio -> 1), internal efficiency shifts from dilution d_i toward midpoint
        weight = 0.50 - 0.22 * min(1.0, y_ratio)
        return a_val + weight * (d_val - a_val)

    y_ratio = effective_target_y / max(100.0, water_limited_yield_ceiling_kg_ha)
    ie_n = _balanced_ie(*envelopes["N"], y_ratio)
    ie_p = _balanced_ie(*envelopes["P"], y_ratio)
    ie_k = _balanced_ie(*envelopes["K"], y_ratio)

    # Required total crop nutrient uptake (kg ha^-1)
    u_n_req = effective_target_y / ie_n
    u_p_req = effective_target_y / ie_p
    u_k_req = effective_target_y / ie_k

    # Apparent fertilizer recovery efficiencies by WRB Reference Soil Group
    r_n, r_p, r_k = WRB_RECOVERY_PRIORS.get(wrb_group, (0.52, 0.20, 0.58))

    # For N-fixing legumes (soybean), biological N2 fixation supplies ~75% of N demand
    if crop_key == "soybean":
        fert_n_kg_ha = max(0.0, min(30.0, (u_n_req * 0.15 - s_n_kg_ha) / r_n))
    else:
        fert_n_kg_ha = max(0.0, min(400.0, (u_n_req - s_n_kg_ha) / r_n))

    fert_p_kg_ha = max(0.0, min(220.0, (u_p_req - s_p_kg_ha) / r_p))
    fert_k_kg_ha = max(0.0, min(350.0, (u_k_req - s_k_kg_ha) / r_k))

    return {
        "crop": crop_key,
        "wrb_reference_group": wrb_group.value,
        "target_yield_kg_ha": round(effective_target_y, 1),
        "harmonized_olsen_p_mg_kg": olsen_p_mg_kg,
        "harmonized_nh4oac_k_mg_kg": nh4oac_k_mg_kg,
        "indigenous_soil_supply_kg_ha": {
            "S_N": round(s_n_kg_ha, 2),
            "S_P": round(s_p_kg_ha, 2),
            "S_K": round(s_k_kg_ha, 2),
        },
        "required_crop_uptake_kg_ha": {
            "U_N": round(u_n_req, 2),
            "U_P": round(u_p_req, 2),
            "U_K": round(u_k_req, 2),
        },
        "apparent_recovery_fraction": {"r_N": r_n, "r_P": r_p, "r_K": r_k},
        "elemental_recommendation_kg_ha": {
            "N_kg_ha": round(fert_n_kg_ha, 1),
            "P_kg_ha": round(fert_p_kg_ha, 1),
            "K_kg_ha": round(fert_k_kg_ha, 1),
        },
        "oxide_equivalent_kg_ha": {
            "N_kg_ha": round(fert_n_kg_ha, 1),
            "P2O5_kg_ha": round(SIConverter.elemental_p_to_p2o5(fert_p_kg_ha), 1),
            "K2O_kg_ha": round(SIConverter.elemental_k_to_k2o(fert_k_kg_ha), 1),
        },
    }


def run_soil_biogeochem_pipeline(
    soil_system: str = "SiBCS",
    soil_label: str = "Latossolo Vermelho Distrófico",
    sand_g_kg: float = 280.0,
    silt_g_kg: float = 180.0,
    clay_g_kg: float = 540.0,
    soc_g_kg: float = 19.5,
    bulk_density_mg_m3: float = 1.18,
    ph_h2o: float = 5.4,
    extractable_p_mg_kg: float = 9.5,
    p_extractor: str = "Mehlich-1",
    exchangeable_k_mg_kg: float = 75.0,
    crop: str = "maize",
    target_yield_kg_ha: float = 9200.0,
    yw_ceiling_kg_ha: float = 11000.0,
    residue_c_mg_ha: float = 4.2,
    mean_annual_temp_c: float = 23.5,
) -> dict[str, Any]:
    """Execute full WRB translation + MAOM/POM saturation + RothC 10-yr simulation + QUEFTS NPK stoichiometry."""
    wrb_group, qualifiers, note = SoilProfileWRB.translate_taxonomy_to_wrb(
        system=soil_system,  # type: ignore[arg-type]
        taxon_label=soil_label,
    )
    maom_pom = compute_maom_pom_saturation(
        soc_g_kg=soc_g_kg,
        clay_g_kg=clay_g_kg,
        silt_g_kg=silt_g_kg,
    )
    # Topsoil 0-20 cm SOC stock (Mg C ha^-1) = soc (g kg^-1) * depth (0.20 m) * BD (Mg m^-3) * 10
    initial_soc_stock_mg_ha = soc_g_kg * 0.20 * bulk_density_mg_m3 * 10.0
    rothc = simulate_rothc_5pool_annual(
        initial_soc_mg_ha=initial_soc_stock_mg_ha,
        clay_g_kg=clay_g_kg,
        annual_residue_c_input_mg_ha=residue_c_mg_ha,
        mean_annual_temp_c=mean_annual_temp_c,
    )
    quefts = optimize_quefts_npk(
        crop=crop,
        target_yield_kg_ha=target_yield_kg_ha,
        water_limited_yield_ceiling_kg_ha=yw_ceiling_kg_ha,
        wrb_group=wrb_group,
        soc_g_kg=soc_g_kg,
        ph_h2o=ph_h2o,
        extractable_p_mg_kg=extractable_p_mg_kg,
        p_extractor=SoilTestExtractor(p_extractor),
        exchangeable_k_mg_kg=exchangeable_k_mg_kg,
        clay_g_kg=clay_g_kg,
    )

    from agrostack_core.sadras_ecophys import compute_allometric_nni_and_colimitation

    sadras_colim = compute_allometric_nni_and_colimitation(
        crop=crop,
        standing_biomass_mg_dm_ha=round((target_yield_kg_ha / 0.50) / 1000.0 * 0.45, 2),
        actual_shoot_n_pct=1.78,
        actual_transpiration_mm=255.0 * (target_yield_kg_ha / max(1000.0, yw_ceiling_kg_ha)),
        potential_transpiration_mm=280.0,
    )

    payload: dict[str, Any] = {
        "soil": {
            "wrb_reference_group": wrb_group.value,
            "wrb_qualifiers": qualifiers,
            "taxonomy_note": note,
            "sand_g_kg": sand_g_kg,
            "silt_g_kg": silt_g_kg,
            "clay_g_kg": clay_g_kg,
            "maom_c_g_kg": maom_pom["maom_c_g_kg"],
            "pom_c_g_kg": maom_pom["pom_c_g_kg"],
            "quefts_n_kg_ha": quefts["elemental_recommendation_kg_ha"]["N_kg_ha"],
            "quefts_p_kg_ha": quefts["elemental_recommendation_kg_ha"]["P_kg_ha"],
            "quefts_k_kg_ha": quefts["elemental_recommendation_kg_ha"]["K_kg_ha"],
        },
        "maom_pom_partition": maom_pom,
        "rothc_10yr_projection": rothc,
        "quefts_stoichiometry": quefts,
        "sadras_nni_and_colimitation": sadras_colim.to_dict(),
    }
    eval_report = EvalRunner.evaluate_payload(payload)
    payload["guardrail_verification"] = eval_report.to_dict()
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="02-soil-biogeochem-nutrition MAOM/POM + RothC + QUEFTS Engine")
    parser.add_argument("--soil-system", default="SiBCS", choices=["WRB", "USDA", "SiBCS", "ASC"])
    parser.add_argument("--soil-label", default="Latossolo Vermelho Distrófico")
    parser.add_argument("--sand", type=float, default=280.0, help="Sand fraction (g kg^-1)")
    parser.add_argument("--silt", type=float, default=180.0, help="Silt fraction (g kg^-1)")
    parser.add_argument("--clay", type=float, default=540.0, help="Clay fraction (g kg^-1)")
    parser.add_argument("--soc", type=float, default=19.5, help="Soil organic carbon (g kg^-1)")
    parser.add_argument("--bd", type=float, default=1.18, help="Bulk density (Mg m^-3)")
    parser.add_argument("--ph", type=float, default=5.4, help="Soil pH in H2O")
    parser.add_argument("--p-mg-kg", type=float, default=9.5, help="Extractable P (mg kg^-1)")
    parser.add_argument("--p-extractor", default="Mehlich-1")
    parser.add_argument("--k-mg-kg", type=float, default=75.0, help="Exchangeable K (mg kg^-1)")
    parser.add_argument("--crop", default="maize")
    parser.add_argument("--target-yield", type=float, default=9200.0, help="Target grain yield (kg ha^-1)")
    parser.add_argument("--yw-ceiling", type=float, default=11000.0, help="Water-limited yield potential Yw (kg ha^-1)")
    args = parser.parse_args()

    result = run_soil_biogeochem_pipeline(
        soil_system=args.soil_system,
        soil_label=args.soil_label,
        sand_g_kg=args.sand,
        silt_g_kg=args.silt,
        clay_g_kg=args.clay,
        soc_g_kg=args.soc,
        bulk_density_mg_m3=args.bd,
        ph_h2o=args.ph,
        extractable_p_mg_kg=args.p_mg_kg,
        p_extractor=args.p_extractor,
        exchangeable_k_mg_kg=args.k_mg_kg,
        crop=args.crop,
        target_yield_kg_ha=args.target_yield,
        yw_ceiling_kg_ha=args.yw_ceiling,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
