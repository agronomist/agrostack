"""Tailgate Farm-Metaphor Explainer & Practical Field-Unit Translator for agrostack.

Modeled after pstack's `/bro` and `/teach` skills, this module translates complex mechanistic
outputs (Wang-Engel beta phenology, Medlyn VPD stomatal hydraulics, Hassink MAOM carbon saturation,
RothC 5-pool kinetics, QUEFTS coupled stoichiometry, Córdoba MULTISPATI-PCA + Fuzzy c-Means zones,
Sentinel-1 SAR EnKF assimilation, Atterberg Plastic Limit trafficability, and Bayesian OFE ROI)
into vivid, physically accurate farm metaphors, 5-minute boot-leather field checks, and practical
bag/row/tank units while preserving strict SI compliance.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Mapping

from agrostack_core.schemas import FarmingSystemScale
from agrostack_core.units import SIConverter


@dataclass(frozen=True)
class MetaphorExplanation:
    """Single domain concept translated into a farm metaphor, plain-language takeaway, and 5-minute boot-leather check."""

    domain: str
    technical_term: str
    measured_si_summary: str
    metaphor_title: str
    farm_metaphor: str
    what_to_do_now: str
    five_minute_boot_leather_check: str


@dataclass(frozen=True)
class PracticalFieldDosing:
    """Translates elemental SI nutrient rates (kg N/P/K ha^-1) into standard commercial fertilizers,
    50-kg bags per hectare, and smallholder grams per 10-meter crop row (at 0.50 m or user row spacing).
    """

    elemental_n_kg_ha: float
    elemental_p_kg_ha: float
    elemental_k_kg_ha: float
    map_11_52_0_kg_ha: float
    urea_46_0_0_kg_ha: float
    mop_0_0_60_kg_ha: float
    map_50kg_bags_per_ha: float
    urea_50kg_bags_per_ha: float
    mop_50kg_bags_per_ha: float
    smallholder_urea_g_per_10m_row: float
    smallholder_map_g_per_10m_row: float
    smallholder_mop_g_per_10m_row: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def compute_practical_fertilizer_dosing(
    n_kg_ha: float,
    p_kg_ha: float,
    k_kg_ha: float,
    row_spacing_m: float = 0.50,
) -> PracticalFieldDosing:
    """Convert elemental N, P, K (kg ha^-1) into commercial MAP (11% N, 52% P2O5), Urea (46% N),
    and MOP/KCl (60% K2O) product rates in kg ha^-1, 50-kg bags ha^-1, and grams per 10-m row.
    """
    p2o5_kg_ha = SIConverter.elemental_p_to_p2o5(max(0.0, p_kg_ha))
    k2o_kg_ha = SIConverter.elemental_k_to_k2o(max(0.0, k_kg_ha))

    # 1. Satisfy P demand first using MAP (11-52-0)
    map_kg_ha = p2o5_kg_ha / 0.52
    n_supplied_by_map = map_kg_ha * 0.11

    # 2. Satisfy remaining N demand with Urea (46-0-0)
    rem_n_kg_ha = max(0.0, n_kg_ha - n_supplied_by_map)
    urea_kg_ha = rem_n_kg_ha / 0.46

    # 3. Satisfy K demand with MOP / Muriate of Potash (0-0-60)
    mop_kg_ha = k2o_kg_ha / 0.60

    # Area of a 10-meter row strip = 10 m * row_spacing_m (m^2).
    # 1 kg ha^-1 = 0.1 g m^-2 -> g per 10m row = rate_kg_ha * 0.1 * (10 * row_spacing_m) = rate_kg_ha * row_spacing_m
    row_factor = max(0.10, row_spacing_m)

    return PracticalFieldDosing(
        elemental_n_kg_ha=round(n_kg_ha, 1),
        elemental_p_kg_ha=round(p_kg_ha, 1),
        elemental_k_kg_ha=round(k_kg_ha, 1),
        map_11_52_0_kg_ha=round(map_kg_ha, 1),
        urea_46_0_0_kg_ha=round(urea_kg_ha, 1),
        mop_0_0_60_kg_ha=round(mop_kg_ha, 1),
        map_50kg_bags_per_ha=round(map_kg_ha / 50.0, 2),
        urea_50kg_bags_per_ha=round(urea_kg_ha / 50.0, 2),
        mop_50kg_bags_per_ha=round(mop_kg_ha / 50.0, 2),
        smallholder_urea_g_per_10m_row=round(urea_kg_ha * row_factor, 1),
        smallholder_map_g_per_10m_row=round(map_kg_ha * row_factor, 1),
        smallholder_mop_g_per_10m_row=round(mop_kg_ha * row_factor, 1),
    )


class TailgateExplainer:
    """Translates technical agrostack payloads into plain-language farm metaphors and boot-leather checks."""

    @staticmethod
    def explain_ecophys(ecophys_block: Mapping[str, Any]) -> MetaphorExplanation:
        vpd = float(ecophys_block.get("vpd_kpa", 1.5))
        we_rate = float(ecophys_block.get("wang_engel_daily_rate", 0.85))
        yw = float(ecophys_block.get("water_limited_yield_kg_ha", 8500.0))
        rue = float(ecophys_block.get("rue_g_mj_par", 3.2))
        omega = float(ecophys_block.get("jarvis_mcnaughton_canopy_omega", 0.62))
        crit = ecophys_block.get("sadras_critical_period_sink_source", {})
        haying_off = bool(crit.get("haying_off_triggered", False)) if isinstance(crit, Mapping) else False
        gn_m2 = float(crit.get("plastic_grain_number_m2", 3400.0)) if isinstance(crit, Mapping) else 3400.0
        gw_mg = float(crit.get("realized_grain_weight_mg", 295.0)) if isinstance(crit, Mapping) else 295.0
        b_wue = ecophys_block.get("sadras_angus_boundary_wue", {})
        e_loss = float(b_wue.get("unproductive_soil_evap_intercept_mm", 78.0)) if isinstance(b_wue, Mapping) else 78.0

        if haying_off:
            title = "Don't Outgrow Your Water Tank Before Grain-Fill (Sadras Haying-Off Alert)"
            metaphor = (
                f"Your crop built a big, lush green factory early on, setting {gn_m2:.0f} grains m^-2 during the critical "
                "flowering window—but it drank almost all the subsoil moisture before flowering finished. Now the water tank "
                f"is running dry during grain fill, pinching individual grain weight down to {gw_mg:.1f} mg ('haying-off')."
            )
            action = "Hold back any late vegetative N boost on shallow/dry zones so the crop saves at least 30% of its water budget for post-flowering grain fill."
        elif vpd > 2.1:
            title = "Shutting the Barn Louvers in a Hot, Thirsty Wind (Plus the 90-mm Evaporation Entry Tax)"
            metaphor = (
                f"Afternoon air dryness hit {vpd:.2f} kPa (with canopy decoupling Omega={omega:.2f}). First, you always pay an "
                f"upfront 'evaporation tax' of ~{e_loss:.0f} mm lost directly off bare soil before the crop drinks a drop (Sadras-Angus boundary). "
                "Second, when the afternoon air gets this thirsty, the crop slams its leaf vents (stomata) shut so its plumbing doesn't cavitate. "
                f"And remember Victor Sadras's golden rule: individual seed weight (~{gw_mg:.0f} mg) barely budgets, so 85% of your harvest is "
                f"decided by how many grains ({gn_m2:.0f} grains m^-2) survive the 3-week flowering window toward your {yw:.0f} kg ha^-1 ceiling."
            )
            action = "Protect the 3-week critical window bracketing flowering from heat/water shock, and apply foliar sprays early morning when VPD < 1.5 kPa."
        else:
            title = "Solar Engine & Critical Flowering Window in the Sweet Spot"
            metaphor = (
                f"After paying the {e_loss:.0f} mm soil-evaporation entry tax, your crop's thermal speedometer (Wang-Engel = {we_rate:.2f}) "
                f"and air humidity (VPD = {vpd:.2f} kPa, canopy Omega = {omega:.2f}) are right in the green zone, setting {gn_m2:.0f} grains m^-2 "
                f"at {gw_mg:.1f} mg per grain toward a {yw:.0f} kg ha^-1 water-limited ceiling."
            )
            action = "Keep the top 3 solar-collector leaves clean through the critical flowering window so grain number per m^2 hits full sink potential."

        return MetaphorExplanation(
            domain="01-crop-physiology-ecophys",
            technical_term="Wang-Engel Thermal Time + Sadras Critical Window (GN vs GW) + Sadras-Angus Boundary WUE",
            measured_si_summary=(
                f"VPD={vpd:.2f} kPa, Omega={omega:.2f}, GN={gn_m2:.0f} m^-2, GW={gw_mg:.1f} mg, "
                f"E_loss={e_loss:.0f} mm, Yw={yw:.0f} kg ha^-1"
            ),
            metaphor_title=title,
            farm_metaphor=metaphor,
            what_to_do_now=action,
            five_minute_boot_leather_check=(
                "Walk 20 paces into the crop at 2:00 PM during the critical pre-flowering window: if upper leaves are rolling inward "
                "like green onions or feel warm to the touch instead of cool, VPD stress is trimming grain number per ear/head."
            ),
        )

    @staticmethod
    def explain_soil_and_quefts(
        soil_block: Mapping[str, Any],
        maom_block: Mapping[str, Any] | None = None,
        quefts_block: Mapping[str, Any] | None = None,
        colim_block: Mapping[str, Any] | None = None,
    ) -> list[MetaphorExplanation]:
        explanations: list[MetaphorExplanation] = []
        wrb = str(soil_block.get("wrb_reference_group", "Ferralsol"))

        if maom_block:
            maom_c = float(maom_block.get("maom_c_g_kg", 13.5))
            pom_c = float(maom_block.get("pom_c_g_kg", 6.0))
            c_sat = float(maom_block.get("hassink_maom_saturation_limit_g_kg", 27.4))
            sat_pct = (maom_c / max(0.1, c_sat)) * 100.0
            explanations.append(
                MetaphorExplanation(
                    domain="02-soil-biogeochem-nutrition (Carbon)",
                    technical_term="MAOM vs. POM Physical Fractionation & Hassink Clay-Silt Saturation Limit",
                    measured_si_summary=f"MAOM-C={maom_c:.1f} g kg^-1, POM-C={pom_c:.1f} g kg^-1, Hassink Ceiling={c_sat:.1f} g kg^-1 ({sat_pct:.0f}% full)",
                    metaphor_title="The Locked Concrete Grain Silo (MAOM) vs. The Open Straw Pile (POM)",
                    farm_metaphor=(
                        f"Think of soil carbon as two storages: your clay and fine silt particles form a locked concrete vault "
                        f"(MAOM) that holds up to {c_sat:.1f} g C kg^-1 for decades, and right now that vault is {sat_pct:.0f}% full "
                        f"({maom_c:.1f} g kg^-1). The remaining {pom_c:.1f} g kg^-1 is loose straw in the open yard (POM)—it feeds "
                        "earthworms and microbes fast over 1–3 seasons, but only roots and microbial exudates get locked inside the clay vault."
                    ),
                    what_to_do_now=(
                        "Keep living roots in the ground (cover crops or relay intercrops); root sugars fill the locked clay vault "
                        "3x more efficiently than dry surface chaff."
                    ),
                    five_minute_boot_leather_check=(
                        "Drop a dry clod of topsoil into a clear jar of water: if it holds together with clear water and dark worm "
                        "aggregates, your mineral-organic glue is strong; if it explodes into muddy soup, POM and microbial glue are depleted."
                    ),
                )
            )

        n_rec = float(soil_block.get("quefts_n_kg_ha", 140.0))
        p_rec = float(soil_block.get("quefts_p_kg_ha", 50.0))
        k_rec = float(soil_block.get("quefts_k_kg_ha", 60.0))
        r_p = 0.12 if wrb in ("Ferralsol", "Andosol", "Acrisol") else 0.25
        nni = float(colim_block.get("nni", 0.96)) if isinstance(colim_block, Mapping) else 0.96
        c_wn = float(colim_block.get("co_limitation_index_cwn", 0.89)) if isinstance(colim_block, Mapping) else 0.89
        evap_save = float(colim_block.get("n_canopy_evap_saving_mm", 18.5)) if isinstance(colim_block, Mapping) else 18.5

        explanations.append(
            MetaphorExplanation(
                domain="02-soil-biogeochem-nutrition (Sadras Co-Limitation & QUEFTS)",
                technical_term=f"Sadras Water-Nitrogen Co-Limitation (C_WN), Allometric NNI & QUEFTS on WRB {wrb}",
                measured_si_summary=(
                    f"Elemental N={n_rec:.1f}, P={p_rec:.1f}, K={k_rec:.1f} kg ha^-1 | "
                    f"Allometric NNI={nni:.2f}, Co-Limitation C_WN={c_wn:.2f} (r_P={r_p:.2f})"
                ),
                metaphor_title="Two Horses Pulling One Plow (Water–Nitrogen Co-Limitation) & The Red-Clay Rust Magnet",
                farm_metaphor=(
                    f"Forget the old textbook myth that a crop is a wooden barrel limited by one single stave. As Victor Sadras proved, "
                    f"Water and Nitrogen are two horses hitched to the same plow (Co-Limitation Index C_WN = {c_wn:.2f}, Allometric NNI = {nni:.2f}): "
                    f"feeding the Nitrogen horse closes the leaf canopy faster, shading the dirt so ~{evap_save:.0f} mm of rain goes through the crop "
                    f"instead of evaporating off bare mud. Meanwhile, on this {wrb}, iron and aluminum oxides act like a giant rust magnet that locks up "
                    f"{(1.0 - r_p) * 100:.0f}% of broadcast phosphorus—so we band {p_rec:.1f} kg elemental P ha^-1 right beside the seed so roots beat the magnet."
                ),
                what_to_do_now=(
                    f"Band {p_rec:.1f} kg P ha^-1 ({SIConverter.elemental_p_to_p2o5(p_rec):.1f} kg P2O5 ha^-1) in the seed furrow, "
                    f"and meter topdress N ({n_rec:.1f} kg N ha^-1 total) to keep Water and Nitrogen pulling evenly (C_WN -> 1.0) without over-building canopy on dry ridges."
                ),
                five_minute_boot_leather_check=(
                    "Compare a thick stand against a thin patch after a 15 mm rain: under the well-fed closed canopy, the soil surface stays cool and damp "
                    "for days; also check oldest bottom leaves for a tip-down yellow 'V' (N horse lagging) or scorched outer edges (K deficit)."
                ),
            )
        )
        return explanations

    @staticmethod
    def explain_eo_and_cordoba_zones(eo_block: Mapping[str, Any]) -> MetaphorExplanation:
        mode = str(eo_block.get("sensor_fusion_mode", "OPTICAL_SAR_WEIGHTED"))
        lai = float(eo_block.get("fused_field_lai_m2_m2", 3.8))
        cmz = eo_block.get("cordoba_multispati_pca_zones", {})
        c_zones = int(cmz.get("optimal_c_clusters", 3)) if isinstance(cmz, Mapping) else 3
        fpi = float(cmz.get("optimal_fpi", 0.25)) if isinstance(cmz, Mapping) else 0.25
        moran = float(cmz.get("post_smoothing_morans_i", 0.65)) if isinstance(cmz, Mapping) else 0.65

        return MetaphorExplanation(
            domain="03-remote-sensing-geospatial",
            technical_term="Sentinel-1/2 EnKF Data Assimilation + Córdoba et al. MULTISPATI-PCA & Fuzzy c-Means Zones",
            measured_si_summary=f"Mode={mode}, Assimilated LAI={lai:.2f} m^2 m^-2, Córdoba Zones={c_zones} (FPI={fpi:.2f}, Moran's I={moran:.2f})",
            metaphor_title="X-Ray Radar Through the Clouds & Drawing Paddock Fences Around Real Hills, Not Confetti",
            farm_metaphor=(
                "Standard satellite cameras go blind when monsoon clouds park over the farm, so we switch to Sentinel-1 Radar—like "
                "an ultrasound that feels how thick and wet the crop stand is right through the clouds. Then, instead of slicing the "
                "map into pixel confetti that makes your fertilizer spreader surge every 10 meters, Córdoba's spatial math finds the "
                f"{c_zones} contiguous ridges and moisture hollows where neighboring soil and plants actually behave as a family "
                f"(spatial coherence Moran's I = {moran:.2f})."
            ),
            what_to_do_now=(
                f"Treat the field as {c_zones} clean blocks: feed the high-vigor deep-moisture block for its full ceiling, "
                "and trim topdress rates on the shallow low-potential ridge where water runs out first."
            ),
            five_minute_boot_leather_check=(
                "Walk across the boundary line between Zone 1 (Low) and Zone 3 (High) with a spade or 1-m probe: you should "
                "feel the change in topsoil depth, moisture, or stem thickness under your boots within 15 paces."
            ),
        )

    @staticmethod
    def explain_trafficability_and_ops(ops_block: Mapping[str, Any]) -> MetaphorExplanation:
        traffic = ops_block.get("soil_trafficability", ops_block)
        swc = float(traffic.get("gravimetric_swc_pct", 22.0))
        pl = float(traffic.get("plastic_limit_pct", 27.5))
        approved = bool(traffic.get("machinery_entry_approved", True))
        ratio = swc / max(1.0, pl)

        if not approved or ratio > 0.92:
            title = "Keep the Tractor Parked: Potter's Clay vs. Crumbling Cake"
            metaphor = (
                f"Right now topsoil moisture is {swc:.1f}% against a Plastic Limit of {pl:.1f}% ({ratio * 100:.0f}% of the limit). "
                "When soil is drier than 92% of its plastic limit, it crumbles like moist chocolate cake and springs back under a tire. "
                "Today it has crossed into potter's clay: driving a heavy axle over it smears the air pores shut like a mason's trowel "
                "on wet concrete, suffocating roots for the next 3 to 5 seasons."
            )
            action = "Park heavy wheeled tractors until topsoil dries below 92% of the Plastic Limit, or use ultra-low-pressure tracks / drones."
        else:
            title = "Green Light on the Headland: Crumbling Cake Structure"
            metaphor = (
                f"Topsoil moisture ({swc:.1f}%) is safely below the 92% Atterberg Plastic Limit ceiling ({0.92 * pl:.1f}%). "
                "The soil aggregates are firm enough to carry the axle load like a dry gravel roadbed without smearing pore throats shut."
            )
            action = "Run field operations now while the workability window is open; keep tire inflation pressure matched to field speed."

        return MetaphorExplanation(
            domain="05-field-ops-logistics",
            technical_term="Atterberg Plastic Limit & Preconsolidation Stress Trafficability Gate",
            measured_si_summary=f"Gravimetric SWC={swc:.1f}%, Plastic Limit={pl:.1f}%, Entry Approved={approved}",
            metaphor_title=title,
            farm_metaphor=metaphor,
            what_to_do_now=action,
            five_minute_boot_leather_check=(
                "The 3-mm Hand Thread Test (Casagrande Field Check): Scoop a walnut-sized ball of soil from 10 cm depth and roll it "
                "between your palms into a worm. If you can roll a coherent thread thinner than 3 mm (matchstick thickness) without it "
                "crumbling, the soil is wetter than its Plastic Limit—DO NOT enter with heavy wheels."
            ),
        )

    @staticmethod
    def explain_ofe_and_bayesian_roi(ofe_block: Mapping[str, Any]) -> MetaphorExplanation:
        roi = ofe_block.get("bayesian_roi_evaluation", {})
        delta_y = float(roi.get("posterior_mean_delta_yield_kg_ha", 410.0))
        be_y = float(roi.get("breakeven_yield_gain_kg_ha", 283.3))
        prob = float(roi.get("prob_positive_net_return", 0.91))
        net_ret = float(roi.get("expected_net_return_per_ha", 30.5))
        years_out_of_10 = int(round(prob * 10.0))

        plast = ofe_block.get("sadras_phenotypic_plasticity_crossover", {})
        slope_b = float(plast.get("plasticity_slope_b", 1.32)) if isinstance(plast, Mapping) else 1.32
        y_cross = plast.get("environmental_crossover_yield_kg_ha", 7430.0) if isinstance(plast, Mapping) else 7430.0
        y_env_be = plast.get("economic_breakeven_environment_yield_kg_ha", 8320.0) if isinstance(plast, Mapping) else 8320.0
        cross_str = f"{float(y_cross):.0f}" if y_cross is not None else "7430"
        be_env_str = f"{float(y_env_be):.0f}" if y_env_be is not None else "8320"

        return MetaphorExplanation(
            domain="06-on-farm-experiments-evals",
            technical_term="Mirror Strip-Trial (Moran's I), Sadras Phenotypic Plasticity Crossover (b) & Bayesian ROI",
            measured_si_summary=(
                f"Mean Delta=+{delta_y:.0f} kg ha^-1, Breakeven=+{be_y:.0f} kg ha^-1, P(ROI>0)={prob:.2f} | "
                f"Plasticity b={slope_b:.2f}, Crossover Yield={cross_str} kg ha^-1"
            ),
            metaphor_title="Don't Credit the Fertilizer for the Bottomland Dirt — Plus the Crossover Line & 10-Season Batting Average",
            farm_metaphor=(
                "By laying out mirrored bookend strips (A-B | B-A) across the slope, we subtracted out the natural lay of the land. "
                f"Even better, Victor Sadras's Plasticity Slope (b = {slope_b:.2f}) reveals the 'Crossover Line': a high-input gear "
                f"is like a turbocharger that pays off big in deep-moisture zones yielding above {be_env_str} kg ha^-1, but actually "
                f"backfires below {cross_str} kg ha^-1 on the dry ridge where water runs out. Across the whole trial, your batting average "
                f"is {years_out_of_10} winning seasons out of 10 ({prob * 100:.0f}% probability, +{net_ret:.1f} currency ha^-1 net)."
            ),
            what_to_do_now=(
                f"Apply the enriched rate ONLY in Córdoba zones where baseline yield exceeds {be_env_str} kg ha^-1, "
                f"and dial back below the {cross_str} kg ha^-1 crossover line."
            ),
            five_minute_boot_leather_check=(
                "Flag the GPS corners of your mirror check strips at planting so the combine harvests one pure center header pass "
                "right down the middle of each strip across both the dry ridge (Zone 1) and the deep bottomland (Zone 3)."
            ),
        )

    @classmethod
    def generate_tailgate_brief(
        cls,
        full_pipeline_payload: Mapping[str, Any],
        farming_scale: FarmingSystemScale = FarmingSystemScale.MID_SCALE,
        row_spacing_m: float = 0.50,
    ) -> dict[str, Any]:
        """Compile a complete plain-language Tailgate Advisory Brief from any combination of agrostack outputs."""
        cards: list[dict[str, Any]] = []

        if "ecophys" in full_pipeline_payload:
            cards.append(asdict(cls.explain_ecophys(full_pipeline_payload["ecophys"])))

        if "soil" in full_pipeline_payload:
            soil_cards = cls.explain_soil_and_quefts(
                soil_block=full_pipeline_payload["soil"],
                maom_block=full_pipeline_payload.get("maom_pom_partition"),
                quefts_block=full_pipeline_payload.get("quefts_stoichiometry"),
                colim_block=full_pipeline_payload.get("sadras_nni_and_colimitation"),
            )
            for sc in soil_cards:
                cards.append(asdict(sc))

        if "cordoba_multispati_pca_zones" in full_pipeline_payload or "optical_sentinel2_summary" in full_pipeline_payload:
            cards.append(asdict(cls.explain_eo_and_cordoba_zones(full_pipeline_payload)))

        if "soil_trafficability" in full_pipeline_payload or "operations" in full_pipeline_payload:
            cards.append(asdict(cls.explain_trafficability_and_ops(full_pipeline_payload)))

        if "bayesian_roi_evaluation" in full_pipeline_payload:
            cards.append(asdict(cls.explain_ofe_and_bayesian_roi(full_pipeline_payload)))

        dosing: dict[str, Any] | None = None
        if "soil" in full_pipeline_payload:
            s = full_pipeline_payload["soil"]
            n_val = float(s.get("quefts_n_kg_ha", 140.0))
            p_val = float(s.get("quefts_p_kg_ha", 45.0))
            k_val = float(s.get("quefts_k_kg_ha", 60.0))
            dosing = compute_practical_fertilizer_dosing(
                n_kg_ha=n_val,
                p_kg_ha=p_val,
                k_kg_ha=k_val,
                row_spacing_m=row_spacing_m,
            ).to_dict()

        return {
            "advisory_style": "agrostack_tailgate_farm_metaphor_brief",
            "farming_scale": farming_scale.value,
            "practical_fertilizer_dosing": dosing,
            "metaphor_cards_count": len(cards),
            "metaphor_cards": cards,
        }
