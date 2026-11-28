"""Victor O. Sadras Ecophysiology, Resource Co-Limitation & Phenotypic Plasticity Engine for agrostack.

Implements six foundational crop physiology frameworks in strict SI units:
1. French & Schultz (1984) / Sadras & Angus (2006) Boundary-Line Water-Use Efficiency (WUE_b),
   unproductive soil evaporation intercept (E_loss, mm), and Attack-the-Premise yield-gap diagnostics.
2. Critical Photothermal Window (PTQ_crit) for plastic Grain Number (GN, grains m^-2) vs.
   evolutionarily conserved Individual Grain Weight (GW, mg) & Post-Anthesis 'Haying-Off' (Sadras 2007; Sadras & Slafer 2012).
3. Allometric Critical Nitrogen Dilution Curve (%N_c = a * W^-b) & Nitrogen Nutrition Index (NNI)
   (Lemaire, Jeuffroy & Sadras 2008; Sadras & Lemaire 2014).
4. Water-Nitrogen Resource Co-Limitation Index (C_WN = 1 - |S_W - S_N|) and N-driven E/T partitioning synergy
    replacing Liebig's single-limiting barrel stave (Sadras 2004, 2005; Cossani & Sadras 2018).
5. Level-of-Organization Scaling Guardrail: Jarvis-McNaughton Canopy Aerodynamic Decoupling (Omega)
   damping leaf-level stomatal conductance (g_s) at the communal crop stand scale (Sadras & Richards 2014).
6. Finlay-Wilkinson Phenotypic Plasticity Slope (b), Environmental Crossover Yield (Y_crossover),
   and Economic Break-Even Environment Yield (Y_env_be) across Córdoba management zones (Sadras et al. 2009, 2016).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import math
from typing import Any

import numpy as np


# Lemaire, Jeuffroy & Sadras (2008) allometric N dilution coefficients: %N_c = a * (W_Mg_DM_ha)^(-b)
CRITICAL_N_DILUTION_PARAMS: dict[str, tuple[float, float]] = {
    "maize": (3.40, 0.37),
    "sorghum": (3.40, 0.37),
    "wheat": (5.35, 0.44),
    "barley": (5.35, 0.44),
    "paddy_rice": (5.18, 0.52),
    "canola": (4.48, 0.25),
    "rapeseed": (4.48, 0.25),
    "potato": (4.50, 0.42),
    "sunflower": (4.53, 0.42),
    "soybean": (4.80, 0.32),
}

# French-Schultz / Sadras-Angus transpiration efficiency ceilings (kg grain ha^-1 mm^-1 at reference VPD ~ 1.2 kPa)
# and evolutionarily conserved potential grain weight GW_pot (mg grain^-1)
SADRAS_CROP_TRAITS: dict[str, dict[str, float]] = {
    "maize": {"te_ref_kg_ha_mm": 32.0, "gw_pot_mg": 310.0, "gn_max_m2": 4500.0, "ptq_ref": 1.35},
    "sorghum": {"te_ref_kg_ha_mm": 28.0, "gw_pot_mg": 32.0, "gn_max_m2": 32000.0, "ptq_ref": 1.30},
    "wheat": {"te_ref_kg_ha_mm": 22.0, "gw_pot_mg": 38.0, "gn_max_m2": 24000.0, "ptq_ref": 1.15},
    "barley": {"te_ref_kg_ha_mm": 24.0, "gw_pot_mg": 42.0, "gn_max_m2": 22000.0, "ptq_ref": 1.10},
    "paddy_rice": {"te_ref_kg_ha_mm": 22.0, "gw_pot_mg": 26.0, "gn_max_m2": 38000.0, "ptq_ref": 1.20},
    "soybean": {"te_ref_kg_ha_mm": 15.0, "gw_pot_mg": 165.0, "gn_max_m2": 3200.0, "ptq_ref": 1.10},
    "canola": {"te_ref_kg_ha_mm": 14.0, "gw_pot_mg": 4.2, "gn_max_m2": 110000.0, "ptq_ref": 1.05},
}


@dataclass(frozen=True)
class BoundaryLineWUEResult:
    """French & Schultz (1984) / Sadras & Angus (2006) Boundary-Line Water Use Efficiency & Yield Gap decomposition."""

    crop: str
    seasonal_water_supply_mm: float
    unproductive_soil_evap_intercept_mm: float
    effective_transpiration_mm: float
    vpd_adjusted_te_kg_ha_mm: float
    boundary_water_limited_yield_kg_ha: float
    actual_yield_kg_ha: float | None
    yield_to_boundary_ratio: float | None
    unexplained_yield_gap_kg_ha: float | None
    attack_the_premise_non_water_constraint: bool
    diagnostic_note: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CriticalPeriodSinkSourceResult:
    """Sadras (2007) & Sadras & Slafer (2012) Critical Photothermal Window for Grain Number (GN) vs. Seed Weight (GW)."""

    crop: str
    critical_window_ptq_mj_m2_degc: float
    critical_window_stress_scalar: float
    plastic_grain_number_m2: float
    conserved_potential_grain_weight_mg: float
    post_anthesis_water_fraction: float
    haying_off_triggered: bool
    haying_off_severity_scalar: float
    realized_grain_weight_mg: float
    emergent_harvest_index: float
    sink_limited_yield_kg_ha: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class AllometricNNICoLimitationResult:
    """Lemaire, Jeuffroy & Sadras (2008) Allometric NNI and Sadras (2004, 2005) Water-Nitrogen Co-Limitation Index."""

    crop: str
    standing_biomass_mg_dm_ha: float
    actual_shoot_n_pct: float
    critical_shoot_n_pct: float
    nni: float
    n_status_class: str
    water_stress_index_sw: float
    nitrogen_stress_index_sn: float
    co_limitation_index_cwn: float
    n_canopy_evap_saving_mm: float
    co_limitation_advisory: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class PhenotypicPlasticityCrossoverResult:
    """Sadras et al. (2009, 2016) Finlay-Wilkinson Reaction Norm Plasticity Slope (b) & Environmental Crossover."""

    plasticity_slope_b: float
    intercept_alpha_kg_ha: float
    r_squared: float
    environmental_crossover_yield_kg_ha: float | None
    economic_breakeven_environment_yield_kg_ha: float | None
    breakeven_delta_yield_kg_ha: float
    zone_recommendations: list[dict[str, Any]]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def compute_sadras_angus_boundary_wue(
    crop: str,
    seasonal_water_supply_mm: float,
    vpd_day_kpa: float = 1.4,
    stubble_cover_fraction: float = 0.50,
    small_rainfall_events_fraction: float = 0.25,
    nni: float = 0.95,
    actual_yield_kg_ha: float | None = None,
) -> BoundaryLineWUEResult:
    """Compute French & Schultz (1984) / Sadras & Angus (2006) boundary-line water-limited yield ceiling Yw_b.

    Accounts for:
    - Unproductive soil evaporation intercept E_loss (mm): base 90 mm, reduced by stubble residue cover
      and high NNI (rapid early canopy shading), increased by high fraction of small (<5 mm) rain events
      (Sadras & Rodriguez 2007).
    - VPD-normalized transpiration efficiency TE = TE_ref * (1.2 / VPD)^0.65.
    - 'Attack the Premise' yield-gap check when actual yield falls below 70% of the water boundary line.
    """
    c_key = crop.strip().lower()
    traits = SADRAS_CROP_TRAITS.get(c_key, SADRAS_CROP_TRAITS["wheat"])
    te_ref = traits["te_ref_kg_ha_mm"]

    # Base soil evaporation loss = 95 mm; stubble reduces by up to 22 mm; small rain events increase by up to 25 mm;
    # N-driven vigorous canopy closure (NNI -> 1.0) shifts up to 18 mm from E_soil to T_crop (Sadras 2004).
    n_canopy_saving = 18.0 * max(0.0, min(1.1, nni) - 0.50)
    e_loss_mm = (
        95.0
        - 22.0 * max(0.0, min(1.0, stubble_cover_fraction))
        + 28.0 * max(0.0, min(1.0, small_rainfall_events_fraction - 0.20))
        - n_canopy_saving
    )
    e_loss_mm = max(45.0, min(140.0, e_loss_mm))

    eff_transpiration_mm = max(0.0, seasonal_water_supply_mm - e_loss_mm)
    vpd_clamped = max(0.5, min(5.0, vpd_day_kpa))
    te_adj = te_ref * math.pow(1.25 / vpd_clamped, 0.55)
    yw_boundary = eff_transpiration_mm * te_adj

    ratio: float | None = None
    gap: float | None = None
    attack_premise = False
    note = (
        f"Sadras-Angus boundary frontier: {te_adj:.1f} kg ha^-1 mm^-1 above "
        f"{e_loss_mm:.1f} mm unproductive soil evaporation intercept."
    )

    if actual_yield_kg_ha is not None and yw_boundary > 0:
        ratio = round(actual_yield_kg_ha / yw_boundary, 3)
        gap = round(max(0.0, yw_boundary - actual_yield_kg_ha), 1)
        if ratio < 0.70:
            attack_premise = True
            note = (
                f"ATTACK THE PREMISE: Actual yield ({actual_yield_kg_ha:.0f} kg ha^-1) is only {ratio * 100:.0f}% "
                f"of the Sadras-Angus water boundary ({yw_boundary:.0f} kg ha^-1). Water is NOT the primary limiter; "
                "inspect root health (Rhizoctonia/nematodes), subsoil Al3+/sodicity, N co-limitation, or critical-window frost/heat."
            )

    return BoundaryLineWUEResult(
        crop=c_key,
        seasonal_water_supply_mm=round(seasonal_water_supply_mm, 1),
        unproductive_soil_evap_intercept_mm=round(e_loss_mm, 1),
        effective_transpiration_mm=round(eff_transpiration_mm, 1),
        vpd_adjusted_te_kg_ha_mm=round(te_adj, 2),
        boundary_water_limited_yield_kg_ha=round(yw_boundary, 1),
        actual_yield_kg_ha=round(actual_yield_kg_ha, 1) if actual_yield_kg_ha is not None else None,
        yield_to_boundary_ratio=ratio,
        unexplained_yield_gap_kg_ha=gap,
        attack_the_premise_non_water_constraint=attack_premise,
        diagnostic_note=note,
    )


def compute_critical_period_grain_number_and_haying_off(
    crop: str,
    total_aboveground_biomass_kg_ha: float,
    critical_window_srad_mj_m2_d: float = 20.5,
    critical_window_tmean_c: float = 22.0,
    t_base_c: float = 8.0,
    critical_window_water_stress_scalar: float = 0.88,
    pre_anthesis_transpiration_mm: float = 190.0,
    post_anthesis_transpiration_mm: float = 95.0,
    nni_at_anthesis: float = 0.95,
) -> CriticalPeriodSinkSourceResult:
    """Model plastic Grain Number (GN, grains m^-2) determined in the critical photothermal window
    vs. evolutionarily conserved Grain Weight (GW, mg), plus Sadras & Angus post-anthesis 'haying-off'.
    """
    c_key = crop.strip().lower()
    traits = SADRAS_CROP_TRAITS.get(c_key, SADRAS_CROP_TRAITS["maize"])
    gw_pot_mg = traits["gw_pot_mg"]
    gn_max_m2 = traits["gn_max_m2"]
    ptq_ref = traits["ptq_ref"]

    # Photothermal Quotient in critical window: PTQ = SRAD / max(2.0, T_mean - T_base) (MJ m^-2 d^-1 degC^-1)
    thermal_denom = max(2.5, critical_window_tmean_c - t_base_c)
    ptq_crit = critical_window_srad_mj_m2_d / thermal_denom
    ptq_scalar = min(1.20, ptq_crit / ptq_ref)

    # Plastic grain number (grains m^-2) scales with anthesis biomass, PTQ_crit, and critical-window stress
    biomass_scalar = min(1.15, total_aboveground_biomass_kg_ha / 16000.0)
    crit_stress = max(0.15, min(1.0, critical_window_water_stress_scalar))
    n_sink_scalar = min(1.05, 0.45 + 0.55 * min(1.0, nni_at_anthesis))
    plastic_gn_m2 = gn_max_m2 * biomass_scalar * ptq_scalar * crit_stress * n_sink_scalar

    # Post-anthesis water partitioning fraction f_post = T_post / (T_pre + T_post)
    total_t_mm = max(10.0, pre_anthesis_transpiration_mm + post_anthesis_transpiration_mm)
    f_post = post_anthesis_transpiration_mm / total_t_mm

    # Haying-off occurs when vigorous pre-anthesis growth (high NNI >= 0.95 and high T_pre) exhausts soil moisture
    # leaving f_post < 0.25 under limited total water (< 320 mm)
    if f_post < 0.25 and total_t_mm < 320.0 and nni_at_anthesis > 0.90:
        haying_off = True
        # Grain filling pinch reduces realized grain weight (pinched/shrivelled grain)
        haying_scalar = max(0.45, 0.55 + 1.80 * f_post)
    else:
        haying_off = False
        # Conserved grain weight varies by < 10-12% outside haying-off
        haying_scalar = min(1.05, 0.92 + 0.25 * min(0.40, f_post))

    realized_gw_mg = gw_pot_mg * haying_scalar
    # Convert grains m^-2 * mg grain^-1 -> kg ha^-1:
    # 1 grain m^-2 * 1 mg = 10^-6 kg m^-2 = 0.01 kg ha^-1
    sink_yield_kg_ha = plastic_gn_m2 * realized_gw_mg * 0.01
    # Bound by physiological source translocation + post-anthesis biomass ceiling (max HI = 0.56)
    max_source_yield_kg_ha = total_aboveground_biomass_kg_ha * 0.55 * haying_scalar
    final_yield_kg_ha = min(sink_yield_kg_ha, max_source_yield_kg_ha)
    emergent_hi = final_yield_kg_ha / max(100.0, total_aboveground_biomass_kg_ha)

    return CriticalPeriodSinkSourceResult(
        crop=c_key,
        critical_window_ptq_mj_m2_degc=round(ptq_crit, 4),
        critical_window_stress_scalar=round(crit_stress, 4),
        plastic_grain_number_m2=round(plastic_gn_m2, 1),
        conserved_potential_grain_weight_mg=round(gw_pot_mg, 2),
        post_anthesis_water_fraction=round(f_post, 4),
        haying_off_triggered=haying_off,
        haying_off_severity_scalar=round(haying_scalar, 4),
        realized_grain_weight_mg=round(realized_gw_mg, 2),
        emergent_harvest_index=round(emergent_hi, 4),
        sink_limited_yield_kg_ha=round(final_yield_kg_ha, 1),
    )


def compute_allometric_nni_and_colimitation(
    crop: str,
    standing_biomass_mg_dm_ha: float,
    actual_shoot_n_pct: float,
    actual_transpiration_mm: float = 240.0,
    potential_transpiration_mm: float = 310.0,
) -> AllometricNNICoLimitationResult:
    """Compute Lemaire, Jeuffroy & Sadras (2008) Allometric Critical N (%N_c = a * W^-b),
    Nitrogen Nutrition Index (NNI), and Sadras (2004, 2005) Water-Nitrogen Co-Limitation Index (C_WN).
    """
    c_key = crop.strip().lower()
    a_coeff, b_exp = CRITICAL_N_DILUTION_PARAMS.get(c_key, CRITICAL_N_DILUTION_PARAMS["maize"])

    # Lemaire & Gastal allometric curve applies above W >= 1.0 Mg DM ha^-1
    w_eff = max(1.0, standing_biomass_mg_dm_ha)
    crit_n_pct = a_coeff * math.pow(w_eff, -b_exp)
    nni = actual_shoot_n_pct / max(0.1, crit_n_pct)

    if nni < 0.88:
        n_class = "DEFICIENT_SUB_OPTIMAL"
    elif nni <= 1.08:
        n_class = "ALLOMETRIC_OPTIMAL"
    else:
        n_class = "LUXURY_EXCESS_HAYING_OFF_RISK"

    sw = max(0.0, min(1.0, 1.0 - (actual_transpiration_mm / max(10.0, potential_transpiration_mm))))
    sn = max(0.0, min(1.0, 1.0 - min(1.0, nni)))
    # Sadras (2004) Co-Limitation Index: C_WN = 1 - |S_W - S_N|
    c_wn = 1.0 - abs(sw - sn)

    # N-driven early canopy shading saves up to 22 mm from bare soil evaporation E_soil
    evap_saving_mm = round(22.0 * min(1.0, nni) * (1.0 - 0.5 * sw), 2)

    if c_wn >= 0.82:
        advisory = (
            f"High Water-Nitrogen Co-Limitation (C_WN={c_wn:.2f}): water (S_W={sw:.2f}) and nitrogen (S_N={sn:.2f}) "
            "are tightly balanced, maximizing yield per mm of water."
        )
    elif sn > sw + 0.18:
        advisory = (
            f"Nitrogen-Dominated Deficit (S_N={sn:.2f} > S_W={sw:.2f}, C_WN={c_wn:.2f}): crop has unused water capacity; "
            f"adding N will lift both transpiration efficiency and canopy shading (saving ~{evap_saving_mm:.1f} mm soil evaporation)."
        )
    else:
        advisory = (
            f"Water-Dominated Deficit (S_W={sw:.2f} > S_N={sn:.2f}, C_WN={c_wn:.2f}): NNI={nni:.2f} already exceeds water ceiling; "
            "hold back topdress N to avoid vegetative haying-off."
        )

    return AllometricNNICoLimitationResult(
        crop=c_key,
        standing_biomass_mg_dm_ha=round(standing_biomass_mg_dm_ha, 2),
        actual_shoot_n_pct=round(actual_shoot_n_pct, 3),
        critical_shoot_n_pct=round(crit_n_pct, 3),
        nni=round(nni, 3),
        n_status_class=n_class,
        water_stress_index_sw=round(sw, 3),
        nitrogen_stress_index_sn=round(sn, 3),
        co_limitation_index_cwn=round(c_wn, 3),
        n_canopy_evap_saving_mm=evap_saving_mm,
        co_limitation_advisory=advisory,
    )


def compute_canopy_aerodynamic_decoupling_omega(
    lai_m2_m2: float,
    leaf_gs_mol_m2_s: float,
    wind_speed_m_s: float = 2.5,
) -> dict[str, float]:
    """Jarvis & McNaughton (1986) / Sadras & Richards (2014) Level-of-Organization Canopy Decoupling Factor (Omega).

    Prevents naïve 1:1 scaling from leaf stomatal conductance (g_s) to communal crop stand transpiration:
    In dense canopies (high LAI, moderate wind), boundary-layer aerodynamic resistance decouples the stand
    from bulk air VPD (Omega -> 0.65-0.80), damping the effect of single-leaf stomatal changes.
    """
    lai_clamped = max(0.1, min(8.0, lai_m2_m2))
    wind_clamped = max(0.3, min(12.0, wind_speed_m_s))
    # Aerodynamic conductance g_a increases with wind speed and decreases inside dense communal canopies
    ga_mol_m2_s = 0.45 * math.sqrt(wind_clamped) / (1.0 + 0.22 * lai_clamped)
    # Effective communal canopy conductance scales sub-linearly with LAI due to self-shading of lower leaves
    gc_canopy_mol_m2_s = leaf_gs_mol_m2_s * (1.0 - math.exp(-0.55 * lai_clamped)) / 0.55
    epsilon = 2.2  # Dimensionless slope of saturation enthalpy curve at ~22-25 degC
    omega = (epsilon + 1.0) / (epsilon + 1.0 + (ga_mol_m2_s / max(0.01, gc_canopy_mol_m2_s)))
    omega = max(0.05, min(0.95, omega))

    return {
        "aerodynamic_conductance_mol_m2_s": round(ga_mol_m2_s, 4),
        "communal_canopy_conductance_mol_m2_s": round(gc_canopy_mol_m2_s, 4),
        "jarvis_mcnaughton_omega": round(omega, 4),
        "stomatal_sensitivity_damping_factor": round(1.0 - omega, 4),
    }


def evaluate_phenotypic_plasticity_and_crossover(
    control_env_yields_kg_ha: list[float],
    treated_yields_kg_ha: list[float],
    crop_price_per_kg: float = 0.24,
    marginal_treatment_cost_per_ha: float = 68.0,
    cordoba_zone_mean_yields_kg_ha: dict[str, float] | None = None,
) -> PhenotypicPlasticityCrossoverResult:
    """Fit Finlay-Wilkinson (1963) / Sadras et al. (2009, 2016) Reaction Norm Plasticity Slope (b)
    across environmental yield potential:
        Y_treated = alpha + b * Y_control
    Identifies the Environmental Crossover Yield (Y_crossover = -alpha / (b - 1)) below which a high-input
    package underperforms the low-input control, and the Economic Break-Even Environment Yield (Y_env_be).
    """
    if len(control_env_yields_kg_ha) != len(treated_yields_kg_ha) or len(control_env_yields_kg_ha) < 3:
        raise ValueError("At least 3 paired (control, treated) environmental blocks are required for plasticity regression.")

    x = np.array(control_env_yields_kg_ha, dtype=float)
    y = np.array(treated_yields_kg_ha, dtype=float)

    slope_b, intercept_alpha = np.polyfit(x, y, 1)
    y_pred = intercept_alpha + slope_b * x
    ss_res = float(np.sum((y - y_pred) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    r2 = 1.0 - (ss_res / max(1e-9, ss_tot))

    breakeven_delta_kg_ha = marginal_treatment_cost_per_ha / max(1e-6, crop_price_per_kg)

    if abs(slope_b - 1.0) > 1e-4:
        y_crossover = -intercept_alpha / (slope_b - 1.0)
        y_env_be = (breakeven_delta_kg_ha - intercept_alpha) / (slope_b - 1.0)
    else:
        y_crossover = None
        y_env_be = None

    zones = cordoba_zone_mean_yields_kg_ha or {
        "ZONE_1_LOW_POTENTIAL": float(np.min(x)),
        "ZONE_2_MEDIUM_POTENTIAL": float(np.median(x)),
        "ZONE_3_HIGH_POTENTIAL": float(np.max(x)),
    }

    zone_recs: list[dict[str, Any]] = []
    for z_id, z_env_y in zones.items():
        expected_treated_y = float(intercept_alpha + slope_b * z_env_y)
        expected_delta_y = expected_treated_y - z_env_y
        expected_net_return = expected_delta_y * crop_price_per_kg - marginal_treatment_cost_per_ha

        if expected_delta_y < 0:
            action = "CROSSOVER_PENALTY_REDUCE_INPUT_BELOW_CONTROL"
        elif expected_delta_y < breakeven_delta_kg_ha:
            action = "SUB_BREAKEVEN_RETAIN_CONTROL_RATE"
        else:
            action = "PROFITABLE_PLASTIC_RESPONSE_ADOPT_ENRICHED_RATE"

        zone_recs.append(
            {
                "zone_id": z_id,
                "environmental_baseline_yield_kg_ha": round(z_env_y, 1),
                "expected_treated_yield_kg_ha": round(expected_treated_y, 1),
                "expected_delta_yield_kg_ha": round(expected_delta_y, 1),
                "expected_net_return_per_ha": round(expected_net_return, 2),
                "sadras_plasticity_decision": action,
            }
        )

    return PhenotypicPlasticityCrossoverResult(
        plasticity_slope_b=round(float(slope_b), 4),
        intercept_alpha_kg_ha=round(float(intercept_alpha), 1),
        r_squared=round(float(r2), 4),
        environmental_crossover_yield_kg_ha=round(float(y_crossover), 1) if y_crossover is not None else None,
        economic_breakeven_environment_yield_kg_ha=round(float(y_env_be), 1) if y_env_be is not None else None,
        breakeven_delta_yield_kg_ha=round(breakeven_delta_kg_ha, 1),
        zone_recommendations=zone_recs,
    )
