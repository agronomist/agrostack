"""Dynamic Stage-Gated Workflow Router (DAG Router) for agrostack.

Triages agricultural queries and telemetry payloads across:
1. Data Tier (Tier 1 Global Gridded vs Tier 2 Regional Hybrid vs Tier 3 Local Lab/Sensor)
2. Agro-Ecological Zone (AEZ 1-10)
3. Farming System Scale (Smallholder vs Mid-Scale vs Broadacre)
4. Skill Domains (00 through 06)
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field
from enum import Enum
import json
from typing import Any, Mapping

from agrostack_core.schemas import AEZZone, DataTier, FarmingSystemScale


class SkillDomain(str, Enum):
    ROUTER_00 = "00-agro-router"
    CROP_PHYSIOLOGY_01 = "01-crop-physiology-ecophys"
    SOIL_BIOGEOCHEM_02 = "02-soil-biogeochem-nutrition"
    REMOTE_SENSING_03 = "03-remote-sensing-geospatial"
    EQUIPMENT_VRA_04 = "04-equipment-telemetry-vra"
    FIELD_OPS_05 = "05-field-ops-logistics"
    EXPERIMENTS_EVALS_06 = "06-on-farm-experiments-evals"
    TAILGATE_ADVISOR_07 = "07-tailgate-advisor"


@dataclass(frozen=True)
class ExecutionNode:
    """Single stage-gated execution step in an agrostack DAG."""

    step_index: int
    skill: SkillDomain
    script_entrypoint: str
    stage_gate_check: str
    inputs_required: list[str]
    outputs_produced: list[str]
    fallback_strategy: str


@dataclass(frozen=True)
class RoutingDecision:
    """Complete DAG execution plan emitted by AgroDAGRouter."""

    intent_summary: str
    inferred_data_tier: DataTier
    aez_zone: AEZZone
    farming_scale: FarmingSystemScale
    uncertainty_inflation_factor: float
    primary_skill: SkillDomain
    dag_nodes: list[ExecutionNode]
    stage_gates: list[str]
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        raw = asdict(self)
        raw["inferred_data_tier"] = self.inferred_data_tier.value
        raw["aez_zone"] = self.aez_zone.value
        raw["farming_scale"] = self.farming_scale.value
        raw["primary_skill"] = self.primary_skill.value
        for node in raw["dag_nodes"]:
            node["skill"] = node["skill"].value if isinstance(node["skill"], Enum) else node["skill"]
        return raw


# Keyword triggers for deterministic intent detection
DOMAIN_KEYWORDS: dict[SkillDomain, tuple[str, ...]] = {
    SkillDomain.CROP_PHYSIOLOGY_01: (
        "thermal time", "wang-engel", "phenology", "prosail", "vpd", "stomatal",
        "rue", "lai", "radiation use", "photosynthesis", "transpiration", "gxexm",
        "water stress", "heat stress", "heading", "anthesis", "silking",
    ),
    SkillDomain.SOIL_BIOGEOCHEM_02: (
        "soil", "wrb", "ferralsol", "chernozem", "vertisol", "rothc", "maom", "pom",
        "carbon", "soc", "quefts", "fertilizer", "nitrogen", "phosphorus", "potassium",
        "npk", "olsen", "mehlich", "bray", "liming", "ph", "cec", "stoichiometry",
    ),
    SkillDomain.REMOTE_SENSING_03: (
        "sentinel", "planetscope", "sar", "ndvi", "ndre", "evi", "red-edge",
        "cloud mask", "enkf", "kalman", "assimilation", "zonal", "raster",
        "lst", "swc", "optical", "backscatter", "vh/vv", "satellite",
    ),
    SkillDomain.EQUIPMENT_VRA_04: (
        "isoxml", "isobus", "iso 11783", "taskdata", "yield monitor", "prescription",
        "vra", "variable rate", "nozzle", "sprayer", "boom", "droplet", "implement",
        "headland", "telemetry", "canbus",
    ),
    SkillDomain.FIELD_OPS_05: (
        "routing", "vrp", "trafficability", "plastic limit", "workability",
        "compaction", "rutting", "harvest logistics", "cold-chain", "cold chain",
        "grain cart", "combine", "fleet", "scheduling", "tillage window",
    ),
    SkillDomain.EXPERIMENTS_EVALS_06: (
        "strip trial", "ofe", "on-farm experiment", "moran", "autocorrelation",
        "kriging", "variogram", "bayesian", "roi", "treatment", "control",
        "experimental design", "a/b", "randomized block",
    ),
    SkillDomain.TAILGATE_ADVISOR_07: (
        "metaphor", "plain", "simple", "tailgate", "explain", "farmer",
        "scout", "boot-leather", "bags", "row guide", "analogy", "bro",
    ),
}


class AgroDAGRouter:
    """Stage-gated DAG orchestrator that routes user requests across agrostack's 7 skills."""

    @staticmethod
    def classify_data_tier(available_sources: Mapping[str, Any]) -> tuple[DataTier, float, list[str]]:
        """Determine DataTier and uncertainty multiplier from available telemetry/lab inputs.

        - Tier 3 (1.0x uncertainty): Wet chemistry lab soil test OR proximal sensor + local weather/ISOBUS
        - Tier 2 (1.35x uncertainty): Regional soil survey (SiBCS/PRONASOLOS, SLGA, SSURGO, ESDAC) + farmer history
        - Tier 1 (1.85x uncertainty): Global gridded products only (SoilGrids 250m, ERA5-Land, CHIRPS, Sentinel-2)
        """
        warnings: list[str] = []
        has_local_soil_lab = bool(available_sources.get("local_soil_lab", False))
        has_in_situ_sensors = bool(available_sources.get("in_situ_sensors", False))
        has_isobus_telemetry = bool(available_sources.get("isobus_telemetry", False))
        has_regional_map = bool(available_sources.get("regional_soil_map", False))
        has_farmer_yield_history = bool(available_sources.get("farmer_yield_history", False))

        if has_local_soil_lab and (has_in_situ_sensors or has_isobus_telemetry or has_farmer_yield_history):
            return DataTier.TIER_3_LOCAL_CALIBRATED, 1.00, warnings

        if has_local_soil_lab or has_regional_map or has_farmer_yield_history:
            if not has_local_soil_lab:
                warnings.append(
                    "Tier 2 Regional Hybrid: No local wet-chemistry soil test provided; "
                    "using regional pedotransfer priors with 1.35x uncertainty inflation."
                )
            return DataTier.TIER_2_REGIONAL_HYBRID, 1.35, warnings

        warnings.append(
            "Tier 1 Global Gridded fallback: Relying on SoilGrids 250m + ERA5-Land + Sentinel-2 priors. "
            "Confidence intervals inflated by 1.85x; VRA prescriptions capped at conservative safety bounds."
        )
        return DataTier.TIER_1_GLOBAL_GRIDDED, 1.85, warnings

    @classmethod
    def detect_domains(cls, query: str, explicit_domains: list[SkillDomain] | None = None) -> list[SkillDomain]:
        """Rank and return all skill domains needed to satisfy the query in topological DAG order."""
        if explicit_domains:
            ordered = sorted(set(explicit_domains), key=lambda d: d.value)
            return ordered

        q_lower = query.lower()
        scores: dict[SkillDomain, int] = {}
        for domain, keywords in DOMAIN_KEYWORDS.items():
            hits = sum(1 for kw in keywords if kw in q_lower)
            if hits > 0:
                scores[domain] = hits

        if not scores:
            # Default biophysical foundation pipeline: physiology + soil
            return [SkillDomain.CROP_PHYSIOLOGY_01, SkillDomain.SOIL_BIOGEOCHEM_02]

        # Enforce topological ordering (01 -> 02 -> 03 -> 04 -> 05 -> 06)
        selected = sorted(scores.keys(), key=lambda d: d.value)
        return selected

    @classmethod
    def build_dag(
        cls,
        query: str,
        available_sources: Mapping[str, Any] | None = None,
        aez_zone: AEZZone = AEZZone.TROPICAL_WARM_SUBHUMID,
        farming_scale: FarmingSystemScale = FarmingSystemScale.MID_SCALE,
        explicit_domains: list[SkillDomain] | None = None,
    ) -> RoutingDecision:
        """Compile a stage-gated execution DAG tailored to DataTier, AEZ, and FarmingSystemScale."""
        sources = available_sources or {}
        tier, uncertainty_factor, warnings = cls.classify_data_tier(sources)
        domains = cls.detect_domains(query, explicit_domains=explicit_domains)

        # Primary skill is the highest-scoring domain or first topological domain
        q_lower = query.lower()
        primary_skill = max(
            domains,
            key=lambda d: sum(1 for kw in DOMAIN_KEYWORDS.get(d, ()) if kw in q_lower),
        )

        # Smallholder safeguard: if 04-equipment-telemetry-vra is requested on a smallholder system without ISOBUS,
        # adapt output to human/2-wheel-tractor management zones instead of ISO 11783 TASKDATA.XML
        if farming_scale == FarmingSystemScale.SMALLHOLDER and SkillDomain.EQUIPMENT_VRA_04 in domains:
            warnings.append(
                "Smallholder scale adaptation: ISO 11783 TASKDATA.XML replaced with simplified 3-zone foliar/hand-application table (kg ha^-1 and g per 100 m^2)."
            )

        node_catalog: dict[SkillDomain, ExecutionNode] = {
            SkillDomain.CROP_PHYSIOLOGY_01: ExecutionNode(
                step_index=1,
                skill=SkillDomain.CROP_PHYSIOLOGY_01,
                script_entrypoint=".agent/skills/01-crop-physiology-ecophys/scripts/ecophys_engine.py",
                stage_gate_check="Cardinal temperatures T_base < T_opt < T_max; RUE within C3/C4 thermodynamic ceiling; VPD >= 0 kPa.",
                inputs_required=["weather_daily_si", "crop_cycle_params", "aez_zone"],
                outputs_produced=["wang_engel_phenology_stage", "prosail_canopy_reflectance", "water_limited_yield_potential_kg_ha"],
                fallback_strategy=(
                    "Use ERA5-Land daily T_min/T_max/SRAD + cultivar AEZ thermal time defaults"
                    if tier == DataTier.TIER_1_GLOBAL_GRIDDED
                    else "Use in-situ weather station + cultivar-specific GxExM coefficients"
                ),
            ),
            SkillDomain.SOIL_BIOGEOCHEM_02: ExecutionNode(
                step_index=2,
                skill=SkillDomain.SOIL_BIOGEOCHEM_02,
                script_entrypoint=".agent/skills/02-soil-biogeochem-nutrition/scripts/soil_biogeochem_engine.py",
                stage_gate_check="WRB taxonomy valid; fine-earth texture sums to 1000 g kg^-1; MAOM-C <= Hassink saturation ceiling; QUEFTS NPK >= 0 kg ha^-1.",
                inputs_required=["soil_profile_wrb", "water_limited_yield_potential_kg_ha"],
                outputs_produced=["rothc_soc_trajectory", "maom_saturation_deficit_g_kg", "quefts_npk_recommendation_kg_ha"],
                fallback_strategy=(
                    "Harmonize SoilGrids 250m WRB priors with conservative P-fixation buffer"
                    if tier == DataTier.TIER_1_GLOBAL_GRIDDED
                    else "Harmonize lab P/K extractant (Olsen/Bray/Mehlich-3/Resin/Colwell) via SIConverter"
                ),
            ),
            SkillDomain.REMOTE_SENSING_03: ExecutionNode(
                step_index=3,
                skill=SkillDomain.REMOTE_SENSING_03,
                script_entrypoint=".agent/skills/03-remote-sensing-geospatial/scripts/eo_fusion_enkf.py",
                stage_gate_check="Optical cloud/shadow mask applied; SAR backscatter in [-30, +5] dB; EnKF posterior LAI variance < prior variance.",
                inputs_required=["sentinel2_l2a_bands", "sentinel1_sar_vh_vv", "field_boundary_wgs84"],
                outputs_produced=["cloud_free_ vegetation_indices", "enkf_assimilated_lai_swc", "zonal_management_polygons"],
                fallback_strategy="Switch to Sentinel-1 SAR VH/VV RVI + thermal LST when optical cloud cover > 70% in humid tropical AEZs.",
            ),
            SkillDomain.EQUIPMENT_VRA_04: ExecutionNode(
                step_index=4,
                skill=SkillDomain.EQUIPMENT_VRA_04,
                script_entrypoint=".agent/skills/04-equipment-telemetry-vra/scripts/isobus_vra_engine.py",
                stage_gate_check="Yield monitor lag/header/moisture outliers removed; VRA rates within boom/spinner hydraulic min/max flow limits (SI units).",
                inputs_required=["zonal_management_polygons", "quefts_npk_recommendation_kg_ha", "implement_calibration"],
                outputs_produced=["cleaned_yield_map_kg_ha", "vra_prescription_grid_si", "isoxml_taskdata_payload"],
                fallback_strategy=(
                    "Emit 3-zone human-readable field guide (kg ha^-1)"
                    if farming_scale == FarmingSystemScale.SMALLHOLDER
                    else "Emit ISO 11783-10 TASKDATA.XML with DDI 0001/0006/0007 in SI units"
                ),
            ),
            SkillDomain.FIELD_OPS_05: ExecutionNode(
                step_index=5,
                skill=SkillDomain.FIELD_OPS_05,
                script_entrypoint=".agent/skills/05-field-ops-logistics/scripts/field_ops_scheduler.py",
                stage_gate_check="Soil water content < 0.90 * Plastic Limit before machinery entry; cold-chain precooling delay minimizes Q10 respiration loss.",
                inputs_required=["soil_profile_wrb", "enkf_assimilated_lai_swc", "fleet_telematics"],
                outputs_produced=["trafficability_go_nogo_window", "capacitated_vrp_route", "cold_chain_shelf_life_schedule"],
                fallback_strategy="Estimate Atterberg Plastic Limit from clay + SOC pedotransfer if laboratory Casagrande test is absent.",
            ),
            SkillDomain.EXPERIMENTS_EVALS_06: ExecutionNode(
                step_index=6,
                skill=SkillDomain.EXPERIMENTS_EVALS_06,
                script_entrypoint=".agent/skills/06-on-farm-experiments-evals/scripts/ofe_spatial_eval.py",
                stage_gate_check="Spatial autocorrelation (Moran's I) accounted for; treatment strips aligned with implement width; Bayesian ROI P(NetReturn > 0) reported.",
                inputs_required=["vra_prescription_grid_si", "cleaned_yield_map_kg_ha", "input_output_prices_per_kg"],
                outputs_produced=["latin_square_strip_design", "spatial_moran_i_gls_effect", "bayesian_prob_positive_roi"],
                fallback_strategy="Use spatially balanced Latin-hypercube strip allocation with minimum 4 spatial replicates.",
            ),
            SkillDomain.TAILGATE_ADVISOR_07: ExecutionNode(
                step_index=7,
                skill=SkillDomain.TAILGATE_ADVISOR_07,
                script_entrypoint=".agent/skills/07-tailgate-advisor/scripts/tailgate_brief.py",
                stage_gate_check="Every farm metaphor card preserves exact SI measurements, names a 5-minute boot-leather check, and reconciles 50-kg bag/row rates to elemental N-P-K.",
                inputs_required=["pipeline_outputs_si", "farming_scale"],
                outputs_produced=["tailgate_metaphor_cards", "practical_fertilizer_dosing", "markdown_tailgate_card"],
                fallback_strategy="Emit smallholder 10-m row & 50-kg bag equivalents alongside SI kg ha^-1.",
            ),
        }

        dag_nodes: list[ExecutionNode] = []
        for idx, dom in enumerate(domains, start=1):
            template = node_catalog[dom]
            dag_nodes.append(
                ExecutionNode(
                    step_index=idx,
                    skill=template.skill,
                    script_entrypoint=template.script_entrypoint,
                    stage_gate_check=template.stage_gate_check,
                    inputs_required=template.inputs_required,
                    outputs_produced=template.outputs_produced,
                    fallback_strategy=template.fallback_strategy,
                )
            )

        stage_gates = [
            "GATE-0 [SI Compliance]: All input/output payloads pass agrostack_core.units.assert_si_compliance()",
            "GATE-1 [WRB & AEZ Context]: Soil profile mapped to IUSS WRB Reference Soil Group; AEZ macro-zone assigned",
        ] + [f"GATE-{node.step_index + 1} [{node.skill.value}]: {node.stage_gate_check}" for node in dag_nodes]

        return RoutingDecision(
            intent_summary=query.strip(),
            inferred_data_tier=tier,
            aez_zone=aez_zone,
            farming_scale=farming_scale,
            uncertainty_inflation_factor=uncertainty_factor,
            primary_skill=primary_skill,
            dag_nodes=dag_nodes,
            stage_gates=stage_gates,
            warnings=warnings,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="agrostack Stage-Gated DAG Router")
    parser.add_argument("--query", required=True, help="Natural language agronomic task or objective")
    parser.add_argument("--aez", default=AEZZone.TROPICAL_WARM_SUBHUMID.value, help="FAO AEZ macro-zone")
    parser.add_argument("--scale", default=FarmingSystemScale.MID_SCALE.value, help="smallholder | mid_scale | broadacre")
    parser.add_argument("--local-soil-lab", action="store_true", help="Flag if local wet-chemistry soil test is available")
    parser.add_argument("--in-situ-sensors", action="store_true", help="Flag if in-situ soil/weather sensors are available")
    parser.add_argument("--regional-soil-map", action="store_true", help="Flag if regional soil map (SiBCS/SLGA/SSURGO) is available")
    args = parser.parse_args()

    decision = AgroDAGRouter.build_dag(
        query=args.query,
        available_sources={
            "local_soil_lab": args.local_soil_lab,
            "in_situ_sensors": args.in_situ_sensors,
            "regional_soil_map": args.regional_soil_map,
        },
        aez_zone=AEZZone(args.aez),
        farming_scale=FarmingSystemScale(args.scale),
    )
    print(json.dumps(decision.to_dict(), indent=2))


if __name__ == "__main__":
    main()
