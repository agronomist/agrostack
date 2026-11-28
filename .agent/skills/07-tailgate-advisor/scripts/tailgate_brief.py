#!/usr/bin/env python3
"""Executable Tailgate Farm-Metaphor & Practical Dosing Engine for 07-tailgate-advisor.

Translates mechanistic outputs across Crop Ecophysiology (01), Soil & QUEFTS (02),
Sentinel-1/2 + Córdoba MULTISPATI-PCA Management Zones (03), Soil Trafficability (05),
and Spatial On-Farm Strip-Trial Bayesian ROI (06) into plain-language farm metaphors,
5-minute boot-leather field checks, and practical 50-kg bag / 10-m row dosing instructions.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from agrostack_core.schemas import FarmingSystemScale
from agrostack_core.tailgate_explainer import TailgateExplainer


def render_markdown_tailgate_card(brief: dict[str, Any]) -> str:
    """Format a TailgateExplainer JSON brief as a plain-spoken Markdown field card."""
    lines: list[str] = [
        f"# Tailgate Field Brief (`scale: {brief['farming_scale']}`)",
        "",
    ]
    dosing = brief.get("practical_fertilizer_dosing")
    if dosing:
        lines.extend(
            [
                "## 1. Practical Fertilizer Dosing (SI + Bags + Smallholder Row Guide)",
                f"- **Elemental SI Target**: `{dosing['elemental_n_kg_ha']} kg N ha^-1` | "
                f"`{dosing['elemental_p_kg_ha']} kg P ha^-1` | `{dosing['elemental_k_kg_ha']} kg K ha^-1`",
                f"- **MAP (11-52-0)**: `{dosing['map_11_52_0_kg_ha']} kg ha^-1` "
                f"(`{dosing['map_50kg_bags_per_ha']} x 50-kg bags ha^-1` | "
                f"`{dosing['smallholder_map_g_per_10m_row']} g per 10-m row`)",
                f"- **Urea (46-0-0)**: `{dosing['urea_46_0_0_kg_ha']} kg ha^-1` "
                f"(`{dosing['urea_50kg_bags_per_ha']} x 50-kg bags ha^-1` | "
                f"`{dosing['smallholder_urea_g_per_10m_row']} g per 10-m row`)",
                f"- **MOP / KCl (0-0-60)**: `{dosing['mop_0_0_60_kg_ha']} kg ha^-1` "
                f"(`{dosing['mop_50kg_bags_per_ha']} x 50-kg bags ha^-1` | "
                f"`{dosing['smallholder_mop_g_per_10m_row']} g per 10-m row`)",
                "",
                "## 2. Plain-Language Farm Metaphors & 5-Minute Boot-Leather Checks",
                "",
            ]
        )

    for idx, card in enumerate(brief.get("metaphor_cards", []), start=1):
        lines.extend(
            [
                f"### {idx}. {card['metaphor_title']} (`{card['domain']}`)",
                f"- **Measured SI Numbers**: `{card['measured_si_summary']}`",
                f"- **In Plain Farm Terms**: {card['farm_metaphor']}",
                f"- **What To Do Right Now**: {card['what_to_do_now']}",
                f"- **5-Minute Boot-Leather Field Check**: {card['five_minute_boot_leather_check']}",
                "",
            ]
        )

    return "\n".join(lines)


def build_demo_tailgate_brief(
    vpd_kpa: float = 2.45,
    wrb_group: str = "Ferralsol",
    n_kg_ha: float = 145.0,
    p_kg_ha: float = 48.0,
    k_kg_ha: float = 65.0,
    swc_grav_pct: float = 26.8,
    plastic_limit_pct: float = 27.5,
    scale: str = "mid_scale",
    row_spacing_m: float = 0.50,
) -> dict[str, Any]:
    """Assemble a multi-domain payload and generate its Tailgate Farm-Metaphor Brief."""
    sample_payload = {
        "ecophys": {
            "vpd_kpa": vpd_kpa,
            "wang_engel_daily_rate": 0.88,
            "rue_g_mj_par": 3.45,
            "water_limited_yield_kg_ha": 9150.0,
        },
        "soil": {
            "wrb_reference_group": wrb_group,
            "quefts_n_kg_ha": n_kg_ha,
            "quefts_p_kg_ha": p_kg_ha,
            "quefts_k_kg_ha": k_kg_ha,
        },
        "maom_pom_partition": {
            "maom_c_g_kg": 13.5,
            "pom_c_g_kg": 6.0,
            "hassink_maom_saturation_limit_g_kg": 27.4,
        },
        "sensor_fusion_mode": "SAR_ALL_WEATHER_FALLBACK",
        "fused_field_lai_m2_m2": 3.85,
        "cordoba_multispati_pca_zones": {
            "optimal_c_clusters": 3,
            "optimal_fpi": 0.22,
            "post_smoothing_morans_i": 0.71,
        },
        "soil_trafficability": {
            "gravimetric_swc_pct": swc_grav_pct,
            "plastic_limit_pct": plastic_limit_pct,
            "machinery_entry_approved": swc_grav_pct <= 0.92 * plastic_limit_pct,
        },
        "bayesian_roi_evaluation": {
            "posterior_mean_delta_yield_kg_ha": 435.0,
            "breakeven_yield_gain_kg_ha": 283.3,
            "prob_positive_net_return": 0.91,
            "expected_net_return_per_ha": 36.4,
        },
    }
    brief = TailgateExplainer.generate_tailgate_brief(
        full_pipeline_payload=sample_payload,
        farming_scale=FarmingSystemScale(scale),
        row_spacing_m=row_spacing_m,
    )
    brief["markdown_card"] = render_markdown_tailgate_card(brief)
    return brief


def main() -> None:
    parser = argparse.ArgumentParser(description="07-tailgate-advisor Plain-Language Farm-Metaphor & Field Dosing Engine")
    parser.add_argument("--vpd-kpa", type=float, default=2.45, help="Daytime VPD (kPa)")
    parser.add_argument("--wrb-group", default="Ferralsol", help="WRB Reference Soil Group")
    parser.add_argument("--n-kg-ha", type=float, default=145.0, help="Elemental N recommendation (kg ha^-1)")
    parser.add_argument("--p-kg-ha", type=float, default=48.0, help="Elemental P recommendation (kg ha^-1)")
    parser.add_argument("--k-kg-ha", type=float, default=65.0, help="Elemental K recommendation (kg ha^-1)")
    parser.add_argument("--swc-pct", type=float, default=26.8, help="Gravimetric topsoil water content (%%)")
    parser.add_argument("--pl-pct", type=float, default=27.5, help="Atterberg Plastic Limit (%%)")
    parser.add_argument("--scale", default="mid_scale", choices=["smallholder", "mid_scale", "broadacre"])
    parser.add_argument("--row-spacing-m", type=float, default=0.50, help="Crop row spacing (m)")
    parser.add_argument("--markdown", action="store_true", help="Print rendered Markdown tailgate card instead of JSON")
    args = parser.parse_args()

    brief = build_demo_tailgate_brief(
        vpd_kpa=args.vpd_kpa,
        wrb_group=args.wrb_group,
        n_kg_ha=args.n_kg_ha,
        p_kg_ha=args.p_kg_ha,
        k_kg_ha=args.k_kg_ha,
        swc_grav_pct=args.swc_pct,
        plastic_limit_pct=args.pl_pct,
        scale=args.scale,
        row_spacing_m=args.row_spacing_m,
    )
    if args.markdown:
        print(brief["markdown_card"])
    else:
        print(json.dumps(brief, indent=2))


if __name__ == "__main__":
    main()
