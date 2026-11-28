#!/usr/bin/env python3
"""Stage-gated triage and workflow router for 00-agro-router.

Harmonizes location -> FAO AEZ, regional soil taxon -> IUSS WRB Reference Soil Group,
and available sensors/labs -> DataTier execution DAG.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

# Ensure agrostack_core is importable when invoked standalone
REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from agrostack_core.dag_router import AgroDAGRouter
from agrostack_core.schemas import (
    FarmingSystemScale,
    FieldBoundary,
    SoilProfileWRB,
)
from agrostack_core.units import SIConverter, SoilTestExtractor


def triage_agronomic_request(
    query: str,
    lat: float,
    lon: float,
    area_ha: float,
    mean_annual_precip_mm: float = 1100.0,
    mean_annual_temp_c: float = 23.0,
    elevation_m: float = 450.0,
    soil_taxonomy_system: str = "WRB",
    soil_taxon_label: str = "Haplic Ferralsol",
    p_value_mg_kg: float | None = None,
    p_extractor: str = "Olsen",
    soil_ph_water: float = 5.8,
    clay_g_kg: float = 420.0,
    local_soil_lab: bool = False,
    in_situ_sensors: bool = False,
    regional_soil_map: bool = False,
) -> dict[str, Any]:
    """Perform full boundary triage, WRB translation, extractant harmonization, and DAG compilation."""
    aez = FieldBoundary.infer_aez_from_location(
        lat=lat,
        mean_annual_precip_mm=mean_annual_precip_mm,
        mean_annual_temp_c=mean_annual_temp_c,
        elevation_m=elevation_m,
    )
    if area_ha < 5.0:
        scale = FarmingSystemScale.SMALLHOLDER
    elif area_ha <= 200.0:
        scale = FarmingSystemScale.MID_SCALE
    else:
        scale = FarmingSystemScale.BROADACRE

    wrb_group, qualifiers, taxonomy_note = SoilProfileWRB.translate_taxonomy_to_wrb(
        system=soil_taxonomy_system,  # type: ignore[arg-type]
        taxon_label=soil_taxon_label,
    )

    p_harmonized: dict[str, Any] | None = None
    if p_value_mg_kg is not None:
        ext_enum = SoilTestExtractor(p_extractor)
        res = SIConverter.harmonize_phosphorus_to_olsen(
            value_mg_kg=p_value_mg_kg,
            source_extractor=ext_enum,
            soil_ph_water=soil_ph_water,
            clay_g_kg=clay_g_kg,
        )
        p_harmonized = {
            "source_extractor": res.source_extractor.value,
            "source_value_mg_kg": res.source_value_mg_kg,
            "olsen_equivalent_mg_kg": res.harmonized_value_mg_kg,
            "equation_reference": res.equation_reference,
        }

    dag_decision = AgroDAGRouter.build_dag(
        query=query,
        available_sources={
            "local_soil_lab": local_soil_lab or (p_value_mg_kg is not None),
            "in_situ_sensors": in_situ_sensors,
            "regional_soil_map": regional_soil_map,
        },
        aez_zone=aez,
        farming_scale=scale,
    )

    return {
        "location": {"lat": lat, "lon": lon, "elevation_m": elevation_m, "area_ha": area_ha},
        "inferred_aez_zone": aez.value,
        "inferred_farming_scale": scale.value,
        "wrb_soil_harmonization": {
            "source_system": soil_taxonomy_system,
            "source_label": soil_taxon_label,
            "wrb_reference_group": wrb_group.value,
            "principal_qualifiers": qualifiers,
            "formatted_wrb_taxon": f"{' '.join(qualifiers)} {wrb_group.value}".strip(),
            "pedogenic_note": taxonomy_note,
        },
        "phosphorus_harmonization": p_harmonized,
        "routing_dag": dag_decision.to_dict(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="00-agro-router Triage & Stage-Gated DAG Compiler")
    parser.add_argument("--query", required=True, help="Agronomic objective or problem statement")
    parser.add_argument("--lat", type=float, default=-12.54, help="Latitude (decimal degrees WGS84)")
    parser.add_argument("--lon", type=float, default=-55.72, help="Longitude (decimal degrees WGS84)")
    parser.add_argument("--area-ha", type=float, default=450.0, help="Field area in hectares (ha)")
    parser.add_argument("--precip-mm", type=float, default=1650.0, help="Mean annual precipitation (mm)")
    parser.add_argument("--temp-c", type=float, default=24.5, help="Mean annual temperature (degC)")
    parser.add_argument("--elevation-m", type=float, default=380.0, help="Elevation above sea level (m)")
    parser.add_argument("--soil-system", default="SiBCS", choices=["WRB", "USDA", "SiBCS", "ASC"])
    parser.add_argument("--soil-label", default="Latossolo Vermelho Distrófico")
    parser.add_argument("--p-mg-kg", type=float, default=14.0, help="Optional soil test P in mg kg^-1")
    parser.add_argument("--p-extractor", default="Mehlich-1", help="Olsen | Bray-1 | Bray-2 | Mehlich-1 | Mehlich-3 | Resin-IAC | Colwell | CAL")
    parser.add_argument("--local-lab", action="store_true", help="Flag if local wet-chemistry soil test is available")
    parser.add_argument("--in-situ", action="store_true", help="Flag if in-situ sensors are available")
    args = parser.parse_args()

    result = triage_agronomic_request(
        query=args.query,
        lat=args.lat,
        lon=args.lon,
        area_ha=args.area_ha,
        mean_annual_precip_mm=args.precip_mm,
        mean_annual_temp_c=args.temp_c,
        elevation_m=args.elevation_m,
        soil_taxonomy_system=args.soil_system,
        soil_taxon_label=args.soil_label,
        p_value_mg_kg=args.p_mg_kg,
        p_extractor=args.p_extractor,
        local_soil_lab=args.local_lab,
        in_situ_sensors=args.in_situ,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
