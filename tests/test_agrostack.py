"""Comprehensive pytest test suite for agrostack_core and all 7 skills (00 through 06)."""

from __future__ import annotations

from datetime import date, datetime, timezone
import importlib.util
from pathlib import Path
import sys

import numpy as np
import pytest

from agrostack_core.dag_router import AgroDAGRouter, SkillDomain
from agrostack_core.eval_runner import EvalRunner
from agrostack_core.schemas import (
    AEZZone,
    CropCycle,
    DataTier,
    FarmingSystemScale,
    FieldBoundary,
    GeoPoint,
    MachineryTelemetry,
    SoilHorizonWRB,
    SoilProfileWRB,
    WRBReferenceGroup,
)
from agrostack_core.units import (
    SIConverter,
    SoilTestExtractor,
    UnitViolationError,
    assert_si_compliance,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


def _load_skill_module(skill_folder: str, script_name: str):
    script_path = REPO_ROOT / ".agent" / "skills" / skill_folder / "scripts" / script_name
    mod_name = f"skill_{skill_folder.replace('-', '_')}_{script_name[:-3]}"
    spec = importlib.util.spec_from_file_location(mod_name, script_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = module
    spec.loader.exec_module(module)
    return module


def test_si_unit_conversions_and_extractant_harmonization():
    # 200 bu/ac maize -> ~12,553.5 kg/ha
    maize_kg_ha = SIConverter.bu_per_acre_to_kg_per_ha(200.0, "maize")
    assert 12550.0 <= maize_kg_ha <= 12556.0

    # Brazilian 65 sacas/ha soybean -> 3900 kg/ha
    assert SIConverter.sacas_60kg_per_ha_to_kg_per_ha(65.0) == pytest.approx(3900.0)

    # Chinese 800 jin/mu -> 6000 kg/ha
    assert SIConverter.jin_per_mu_to_kg_per_ha(800.0) == pytest.approx(6000.0)

    # Oxide to elemental stoichiometry
    assert SIConverter.p2o5_to_elemental_p(100.0) == pytest.approx(43.642, rel=1e-3)
    assert SIConverter.k2o_to_elemental_k(100.0) == pytest.approx(83.015, rel=1e-3)

    # Phosphorus extractant harmonization (Mehlich-3 calcareous vs acidic)
    m3_acid = SIConverter.harmonize_phosphorus_to_olsen(30.0, SoilTestExtractor.MEHLICH_3, soil_ph_water=6.0)
    m3_calc = SIConverter.harmonize_phosphorus_to_olsen(30.0, SoilTestExtractor.MEHLICH_3, soil_ph_water=7.8)
    assert m3_calc.harmonized_value_mg_kg < m3_acid.harmonized_value_mg_kg

    # Australian Colwell-P buffered by PBI
    col_low_pbi = SIConverter.harmonize_phosphorus_to_olsen(40.0, SoilTestExtractor.COLWELL, pbi_colwell=50.0)
    col_high_pbi = SIConverter.harmonize_phosphorus_to_olsen(40.0, SoilTestExtractor.COLWELL, pbi_colwell=350.0)
    assert col_high_pbi.harmonized_value_mg_kg < col_low_pbi.harmonized_value_mg_kg


def test_si_compliance_guardrail_rejects_imperial_leaks():
    valid_payload = {"yield_kg_ha": 9500.0, "precip_mm": 640.0, "vpd_kpa": 1.45}
    assert_si_compliance(valid_payload)

    with pytest.raises(UnitViolationError, match="Non-SI field name"):
        assert_si_compliance({"maize_yield_bu_ac": 185.0})

    with pytest.raises(UnitViolationError, match="Non-SI unit"):
        assert_si_compliance({"application": {"rate": 20.0, "unit": "gal/ac"}})


def test_wrb_soil_taxonomy_adapters_and_physical_invariants():
    # Brazilian SiBCS Latossolo Vermelho Distrofico -> Rhodic Dystric Ferralsol
    rsg_br, qual_br, _ = SoilProfileWRB.translate_taxonomy_to_wrb("SiBCS", "Latossolo Vermelho Distrófico")
    assert rsg_br == WRBReferenceGroup.FERRALSOL
    assert "Rhodic" in qual_br and "Dystric" in qual_br

    # USDA Typic Hapludoll -> Haplic Phaeozem
    rsg_us, qual_us, _ = SoilProfileWRB.translate_taxonomy_to_wrb("USDA", "Typic Hapludoll")
    assert rsg_us == WRBReferenceGroup.PHAEOZEM
    assert "Haplic" in qual_us

    # Australian ASC Grey Vertosol -> Gleyic Vertisol
    rsg_au, qual_au, _ = SoilProfileWRB.translate_taxonomy_to_wrb("ASC", "Grey Vertosol")
    assert rsg_au == WRBReferenceGroup.VERTISOL
    assert "Gleyic" in qual_au

    # Valid WRB Horizon
    h1 = SoilHorizonWRB(
        horizon_code="Ap",
        top_depth_cm=0.0,
        bottom_depth_cm=20.0,
        sand_g_kg=250.0,
        silt_g_kg=250.0,
        clay_g_kg=500.0,
        bulk_density_mg_m3=1.20,
        soc_g_kg=22.0,
        maom_c_g_kg=16.5,
        pom_c_g_kg=5.5,
        ph_h2o=5.6,
        cec_cmol_kg=11.0,
        theta_wp_m3_m3=0.18,
        theta_fc_m3_m3=0.34,
        theta_sat_m3_m3=0.49,
    )
    assert h1.plant_available_water_mm == pytest.approx(32.0)
    assert h1.hassink_maom_saturation_limit_g_kg > 25.0

    # Invalid texture sum should fail validation
    with pytest.raises(ValueError, match="texture fractions must sum to 1000"):
        SoilHorizonWRB(
            horizon_code="Bo1",
            top_depth_cm=20.0,
            bottom_depth_cm=60.0,
            sand_g_kg=400.0,
            silt_g_kg=400.0,
            clay_g_kg=400.0,
            bulk_density_mg_m3=1.25,
            soc_g_kg=12.0,
            ph_h2o=5.2,
            cec_cmol_kg=8.0,
            theta_wp_m3_m3=0.16,
            theta_fc_m3_m3=0.30,
            theta_sat_m3_m3=0.45,
        )


def test_field_boundary_crop_cycle_and_machinery_telemetry_schemas():
    ring = [
        GeoPoint(lon=-55.72, lat=-12.54),
        GeoPoint(lon=-55.70, lat=-12.54),
        GeoPoint(lon=-55.70, lat=-12.52),
        GeoPoint(lon=-55.72, lat=-12.54),
    ]
    fb = FieldBoundary(
        field_id="FLD-MT-01",
        name="Talhao Cerrado",
        area_ha=320.0,
        centroid=GeoPoint(lon=-55.71, lat=-12.53),
        polygon_wgs84=ring,
        aez_zone=FieldBoundary.infer_aez_from_location(-12.53, 1750.0, 25.0, 380.0),
        farming_scale=FarmingSystemScale.BROADACRE,
        country_iso3="BRA",
    )
    assert fb.aez_zone == AEZZone.TROPICAL_WARM_HUMID

    crop = CropCycle(
        crop_id="MAIZE-2026",
        species_common="maize",
        species_scientific="Zea mays",
        photosynthetic_pathway="C4",
        sowing_date=date(2026, 2, 15),
        expected_harvest_date=date(2026, 6, 25),
        plant_density_m2=6.8,
        t_base_c=8.0,
        t_opt_c=30.0,
        t_max_c=42.0,
        rue_g_mj_par=4.1,
        harvest_index_potential=0.50,
        water_Limited_yield_potential_kg_ha=11500.0,
    )
    assert crop.photosynthetic_pathway == "C4"

    telem = MachineryTelemetry(
        task_id="TSK-01",
        machine_id="JD-8R",
        operation_type="spraying_vra",
        timestamp_utc=datetime(2026, 3, 20, 14, 0, tzinfo=timezone.utc),
        position=GeoPoint(lon=-55.71, lat=-12.53),
        working_width_m=36.0,
        ground_speed_m_s=4.0,
        target_liquid_rate_l_ha=100.0,
        actual_liquid_rate_l_ha=99.5,
        nozzle_pressure_kpa=310.0,
    )
    assert telem.field_capacity_Theoretical_ha_hr == pytest.approx(51.84)


def test_dag_router_tiers_and_scale_adaptation():
    # Tier 1 fallback when no local soil lab or sensors exist
    d1 = AgroDAGRouter.build_dag(
        query="Calculate Sentinel-1 SAR EnKF LAI assimilation and VRA nitrogen prescription",
        available_sources={},
        aez_zone=AEZZone.TROPICAL_WARM_HUMID,
        farming_scale=FarmingSystemScale.SMALLHOLDER,
    )
    assert d1.inferred_data_tier == DataTier.TIER_1_GLOBAL_GRIDDED
    assert d1.uncertainty_inflation_factor == pytest.approx(1.85)
    assert SkillDomain.REMOTE_SENSING_03 in [n.skill for n in d1.dag_nodes]
    assert SkillDomain.EQUIPMENT_VRA_04 in [n.skill for n in d1.dag_nodes]
    assert any("Smallholder scale adaptation" in w for w in d1.warnings)

    # Tier 3 when local wet chemistry + in-situ sensors are present
    d3 = AgroDAGRouter.build_dag(
        query="Optimize QUEFTS phosphorus and RothC MAOM saturation on Ferralsol",
        available_sources={"local_soil_lab": True, "in_situ_sensors": True},
        aez_zone=AEZZone.TROPICAL_WARM_SUBHUMID,
        farming_scale=FarmingSystemScale.BROADACRE,
    )
    assert d3.inferred_data_tier == DataTier.TIER_3_LOCAL_CALIBRATED
    assert d3.uncertainty_inflation_factor == pytest.approx(1.0)


def test_all_seven_skill_scripts_and_repository_architecture():
    # Audit repository skill structure (.agent/skills and .claude/skills mirrors)
    arch_report = EvalRunner.audit_repository_skills(REPO_ROOT)
    assert arch_report.all_passed, f"Architecture audit failed: {arch_report.to_dict()}"

    # 00-agro-router
    m00 = _load_skill_module("00-agro-router", "triage_and_route.py")
    res00 = m00.triage_agronomic_request(
        query="Optimize QUEFTS NPK and VRA on Latossolo Vermelho",
        lat=-12.54,
        lon=-55.72,
        area_ha=350.0,
        soil_taxonomy_system="SiBCS",
        soil_taxon_label="Latossolo Vermelho Distrófico",
        p_value_mg_kg=11.0,
        p_extractor="Mehlich-1",
        local_soil_lab=True,
        in_situ_sensors=True,
    )
    assert res00["wrb_soil_harmonization"]["wrb_reference_group"] == "Ferralsol"
    assert res00["routing_dag"]["inferred_data_tier"] == "tier_3_local_calibrated"

    # 01-crop-physiology-ecophys
    m01 = _load_skill_module("01-crop-physiology-ecophys", "ecophys_engine.py")
    assert m01.wang_engel_thermal_response(30.0, 8.0, 30.0, 42.0) == pytest.approx(1.0)
    assert m01.wang_engel_thermal_response(43.0, 8.0, 30.0, 42.0) == pytest.approx(0.0)
    res01 = m01.simulate_crop_cycle_gxexm()
    assert res01["guardrail_verification"]["all_passed"] is True
    assert res01["ecophys"]["water_limited_yield_kg_ha"] > 4000.0

    # 02-soil-biogeochem-nutrition
    m02 = _load_skill_module("02-soil-biogeochem-nutrition", "soil_biogeochem_engine.py")
    res02 = m02.run_soil_biogeochem_pipeline()
    assert res02["guardrail_verification"]["all_passed"] is True
    assert res02["quefts_stoichiometry"]["elemental_recommendation_kg_ha"]["P_kg_ha"] > 0.0

    # 03-remote-sensing-geospatial
    m03 = _load_skill_module("03-remote-sensing-geospatial", "eo_fusion_enkf.py")
    res03_clear = m03.execute_eo_fusion_pipeline(cloud_fraction=0.15)
    assert res03_clear["sensor_fusion_mode"] == "OPTICAL_SAR_WEIGHTED"
    assert res03_clear["enkf_assimilation"]["variance_reduction_passed"] is True
    res03_cloudy = m03.execute_eo_fusion_pipeline(cloud_fraction=0.90)
    assert res03_cloudy["sensor_fusion_mode"] == "SAR_ALL_WEATHER_FALLBACK"

    # 04-equipment-telemetry-vra
    m04 = _load_skill_module("04-equipment-telemetry-vra", "isobus_vra_engine.py")
    res04 = m04.run_equipment_vra_pipeline()
    assert res04["sprayer_nozzle_calibration"]["pressure_guardrail_passed"] is True
    assert len(res04["isoxml_vra_prescription"]["parsed_treatment_zones"]) == 3

    # 05-field-ops-logistics
    m05 = _load_skill_module("05-field-ops-logistics", "field_ops_scheduler.py")
    res05 = m05.run_field_ops_pipeline(theta_vol_m3_m3=0.22)
    assert res05["guardrail_verification"]["all_passed"] is True
    assert res05["soil_trafficability"]["machinery_entry_approved"] is True
    # High moisture above plastic limit must block entry
    res05_wet = m05.run_field_ops_pipeline(theta_vol_m3_m3=0.45)
    assert res05_wet["soil_trafficability"]["machinery_entry_approved"] is False
    assert res05_wet["guardrail_verification"]["all_passed"] is True

    # 06-on-farm-experiments-evals
    m06 = _load_skill_module("06-on-farm-experiments-evals", "ofe_spatial_eval.py")
    res06 = m06.run_ofe_spatial_pipeline()
    assert res06["strip_trial_design"]["spatial_balance_passed"] is True
    assert res06["bayesian_roi_evaluation"]["prob_positive_net_return"] > 0.70


def test_cordoba_multispati_pca_fuzzy_c_means_and_pstack_upgrades(tmp_path: Path):
    from agrostack_core.cordoba_mz import delineate_cordoba_management_zones
    from agrostack_core.decision_log import AgroDecisionLogger

    # 1. Verify Córdoba et al. MULTISPATI-PCA + Fuzzy c-Means management zone delineation
    rng = np.random.default_rng(123)
    shape = (14, 14)
    catena = np.linspace(0.6, 1.4, shape[1])[None, :] * np.linspace(0.8, 1.2, shape[0])[:, None]
    feature_grids = {
        "lai_m2_m2": 3.5 * catena + rng.normal(0.0, 0.12, shape),
        "swc_m3_m3": 0.24 * catena + rng.normal(0.0, 0.01, shape),
        "eca_ds_m": 0.42 * catena + rng.normal(0.0, 0.02, shape),
        "elevation_m": 400.0 - 15.0 * catena + rng.normal(0.0, 0.3, shape),
    }
    mz_res = delineate_cordoba_management_zones(
        feature_grids=feature_grids,
        field_area_ha=150.0,
        candidate_c_range=(2, 3, 4),
    )
    assert mz_res.spca_morans_i_per_axis[0] > 0.50
    assert 0.0 <= mz_res.optimal_fpi <= 0.65
    assert 0.0 <= mz_res.optimal_nce <= 0.65
    assert mz_res.post_smoothing_morans_i >= mz_res.pre_smoothing_morans_i - 0.02
    assert sum(z.pixel_count for z in mz_res.zones) == 14 * 14
    assert sum(z.area_ha for z in mz_res.zones) == pytest.approx(150.0, abs=0.5)

    # Check EO-004 guardrail on Córdoba MZ output
    eval_rep = EvalRunner.evaluate_payload({"cordoba_multispati_pca_zones": mz_res.to_dict()})
    assert eval_rep.all_passed is True
    assert any(r.check_id == "EO-004" and r.passed for r in eval_rep.results)

    # 2. Verify pstack /show-me-your-work AgroDecisionLogger append-only TSV & formula-injection escaping
    tsv_file = tmp_path / "decisions.tsv"
    m03 = _load_skill_module("03-remote-sensing-geospatial", "eo_fusion_enkf.py")
    eo_out = m03.execute_eo_fusion_pipeline(cloud_fraction=0.20, decision_log_path=str(tsv_file))
    assert "explained_posterior_lai" in eo_out
    assert eo_out["explained_posterior_lai"]["active_limiter"] != ""

    logger = AgroDecisionLogger(tsv_file)
    logger.append(
        phase="05-field-ops",
        decision="=cmd|' /C calc'!A0",
        why="test formula prefix sanitization",
        evidence="field_ops_scheduler.py:L55",
        result="NO_GO",
    )
    rows = logger.read_rows()
    assert len(rows) == 2
    assert rows[1]["decision"].startswith("'=cmd")

    # 3. Verify pstack /interrogate adversarial stress-tester
    interrogated = EvalRunner.interrogate_recommendation(proposed_n_rate_kg_ha=210.0)
    assert interrogated["surviving_verified_findings_count"] == 2
    assert all(f["verified_by_run"] is True for f in interrogated["findings"])


def test_tailgate_farm_metaphors_and_practical_dosing():
    from agrostack_core.tailgate_explainer import compute_practical_fertilizer_dosing
    from agrostack_core.units import SIConverter

    # 1. Verify stoichiometric reconciliation of MAP (11-52-0) + Urea (46-0-0) + MOP (0-0-60)
    dosing = compute_practical_fertilizer_dosing(n_kg_ha=150.0, p_kg_ha=45.0, k_kg_ha=80.0, row_spacing_m=0.50)
    total_n_supplied = dosing.map_11_52_0_kg_ha * 0.11 + dosing.urea_46_0_0_kg_ha * 0.46
    total_p2o5_supplied = dosing.map_11_52_0_kg_ha * 0.52
    total_k2o_supplied = dosing.mop_0_0_60_kg_ha * 0.60

    assert total_n_supplied == pytest.approx(150.0, abs=0.2)
    assert SIConverter.p2o5_to_elemental_p(total_p2o5_supplied) == pytest.approx(45.0, abs=0.2)
    assert SIConverter.k2o_to_elemental_k(total_k2o_supplied) == pytest.approx(80.0, abs=0.2)
    assert dosing.smallholder_urea_g_per_10m_row == pytest.approx(dosing.urea_46_0_0_kg_ha * 0.50, abs=0.2)

    # 2. Verify 07-tailgate-advisor lever script & metaphor cards
    m07 = _load_skill_module("07-tailgate-advisor", "tailgate_brief.py")
    brief = m07.build_demo_tailgate_brief(vpd_kpa=2.55, swc_grav_pct=26.9, plastic_limit_pct=27.5)
    assert brief["metaphor_cards_count"] == 6
    titles = [c["metaphor_title"] for c in brief["metaphor_cards"]]
    assert any("Barn Louvers" in t for t in titles)
    assert any("Concrete Grain Silo" in t for t in titles)
    assert any("Two Horses Pulling One Plow" in t for t in titles)
    assert any("Potter's Clay" in t for t in titles)
    assert all(c["five_minute_boot_leather_check"] != "" for c in brief["metaphor_cards"])
    assert "# Tailgate Field Brief" in brief["markdown_card"]


def test_victor_sadras_ecophys_colimitation_and_plasticity():
    from agrostack_core.sadras_ecophys import (
        compute_allometric_nni_and_colimitation,
        compute_canopy_aerodynamic_decoupling_omega,
        compute_critical_period_grain_number_and_haying_off,
        compute_sadras_angus_boundary_wue,
        evaluate_phenotypic_plasticity_and_crossover,
    )

    # 1. French & Schultz / Sadras & Angus Boundary-Line WUE + Attack-the-Premise yield-gap trigger
    wue_gap = compute_sadras_angus_boundary_wue(
        crop="wheat",
        seasonal_water_supply_mm=340.0,
        vpd_day_kpa=1.35,
        stubble_cover_fraction=0.40,
        actual_yield_kg_ha=2100.0,
    )
    assert wue_gap.boundary_water_limited_yield_kg_ha > 4500.0
    assert wue_gap.attack_the_premise_non_water_constraint is True
    assert "ATTACK THE PREMISE" in wue_gap.diagnostic_note

    # 2. Critical Window Grain Number (GN) vs Conserved Seed Weight (GW) & Haying-Off
    normal_fill = compute_critical_period_grain_number_and_haying_off(
        crop="wheat",
        total_aboveground_biomass_kg_ha=11500.0,
        pre_anthesis_transpiration_mm=160.0,
        post_anthesis_transpiration_mm=90.0,
        nni_at_anthesis=0.98,
    )
    haying_off = compute_critical_period_grain_number_and_haying_off(
        crop="wheat",
        total_aboveground_biomass_kg_ha=11500.0,
        pre_anthesis_transpiration_mm=215.0,
        post_anthesis_transpiration_mm=30.0,
        nni_at_anthesis=1.10,
    )
    assert normal_fill.haying_off_triggered is False
    assert haying_off.haying_off_triggered is True
    assert haying_off.realized_grain_weight_mg < normal_fill.realized_grain_weight_mg * 0.85

    # 3. Lemaire, Jeuffroy & Sadras Allometric NNI + Water-Nitrogen Co-Limitation Index (C_WN)
    colim = compute_allometric_nni_and_colimitation(
        crop="maize",
        standing_biomass_mg_dm_ha=6.5,
        actual_shoot_n_pct=1.62,
        actual_transpiration_mm=240.0,
        potential_transpiration_mm=265.0,
    )
    assert 0.85 <= colim.nni <= 1.05
    assert colim.co_limitation_index_cwn > 0.85

    # 4. Jarvis-McNaughton Canopy Aerodynamic Decoupling (Omega)
    omega_sparse = compute_canopy_aerodynamic_decoupling_omega(lai_m2_m2=0.8, leaf_gs_mol_m2_s=0.25, wind_speed_m_s=4.0)
    omega_dense = compute_canopy_aerodynamic_decoupling_omega(lai_m2_m2=5.2, leaf_gs_mol_m2_s=0.25, wind_speed_m_s=1.8)
    assert omega_dense["jarvis_mcnaughton_omega"] > omega_sparse["jarvis_mcnaughton_omega"]

    # 5. Finlay-Wilkinson Phenotypic Plasticity Slope (b) & Environmental Crossover Yield (Y_crossover)
    plast = evaluate_phenotypic_plasticity_and_crossover(
        control_env_yields_kg_ha=[6800.0, 7400.0, 8100.0, 8900.0, 9600.0, 10200.0],
        treated_yields_kg_ha=[6620.0, 7380.0, 8340.0, 9380.0, 10310.0, 11100.0],
        crop_price_per_kg=0.24,
        marginal_treatment_cost_per_ha=68.0,
        cordoba_zone_mean_yields_kg_ha={
            "ZONE_1_LOW_POTENTIAL": 6900.0,
            "ZONE_2_MEDIUM_POTENTIAL": 8400.0,
            "ZONE_3_HIGH_POTENTIAL": 9900.0,
        },
    )
    assert plast.plasticity_slope_b > 1.25
    assert plast.environmental_crossover_yield_kg_ha is not None
    assert 7200.0 <= plast.environmental_crossover_yield_kg_ha <= 7600.0
    z_decisions = {z["zone_id"]: z["sadras_plasticity_decision"] for z in plast.zone_recommendations}
    assert z_decisions["ZONE_1_LOW_POTENTIAL"] == "CROSSOVER_PENALTY_REDUCE_INPUT_BELOW_CONTROL"
    assert z_decisions["ZONE_3_HIGH_POTENTIAL"] == "PROFITABLE_PLASTIC_RESPONSE_ADOPT_ENRICHED_RATE"



