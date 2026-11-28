#!/usr/bin/env python3
"""Field Operations, Soil Trafficability / Atterberg Plastic Limit, Capacitated VRP & Cold-Chain Scheduler.

Implements:
1. Atterberg Plastic Limit (PL) pedotransfer, preconsolidation stress (kPa), and GO / CAUTION / NO-GO trafficability gate
2. Clarke-Wright Savings + 2-Opt Capacitated Vehicle Routing Problem (CVRP) solver for multi-parcel machinery/harvest fleets
3. Post-harvest Q10 temperature-respiration shelf-life decay and precooling SLA scheduler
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


def evaluate_soil_trafficability(
    theta_vol_m3_m3: float,
    bulk_density_mg_m3: float = 1.25,
    clay_g_kg: float = 420.0,
    soc_g_kg: float = 18.0,
    wrb_group: str = "Ferralsol",
    wheel_load_kn: float = 35.0,
    tire_inflation_kpa: float = 110.0,
) -> dict[str, Any]:
    """Compute Atterberg Plastic Limit (PL % w/w), gravimetric water content (% w/w), contact stress (kPa),
    and soil trafficability status (GO, CAUTION_LOW_GROUND_PRESSURE, NO_GO_COMPACTION_HAZARD).
    """
    clay_pct = clay_g_kg / 10.0
    soc_pct = soc_g_kg / 10.0

    # Pedotransfer Lower Plastic Limit (% gravimetric)
    mineral_mod = 3.5 if wrb_group.lower() == "vertisol" else (6.0 if wrb_group.lower() == "andosol" else 0.0)
    plastic_limit_pct = 11.2 + 0.31 * clay_pct + 1.85 * soc_pct + mineral_mod

    gravimetric_swc_pct = (theta_vol_m3_m3 / max(0.3, bulk_density_mg_m3)) * 100.0
    pl_ratio = gravimetric_swc_pct / max(1.0, plastic_limit_pct)

    # Estimated contact stress from tire inflation pressure + carcass stiffness + wheel load factor (kPa)
    contact_stress_kpa = 1.12 * tire_inflation_kpa + 0.45 * wheel_load_kn
    # Preconsolidation stress decreases exponentially as water content approaches Plastic Limit
    preconsolidation_stress_kpa = max(35.0, 145.0 * math.exp(-0.92 * max(0.0, pl_ratio - 0.55)))

    if pl_ratio <= 0.85 and contact_stress_kpa <= preconsolidation_stress_kpa:
        status = "GO"
        entry_approved = True
    elif pl_ratio <= 0.92:
        status = "CAUTION_LOW_PRESSURE_TRACK_OR_CTF_ONLY"
        entry_approved = contact_stress_kpa <= preconsolidation_stress_kpa * 1.05
    else:
        status = "NO_GO_COMPACTION_AND_SMEARING_HAZARD"
        entry_approved = False

    return {
        "wrb_group": wrb_group,
        "theta_vol_m3_m3": round(theta_vol_m3_m3, 4),
        "gravimetric_swc_pct": round(gravimetric_swc_pct, 2),
        "plastic_limit_pct": round(plastic_limit_pct, 2),
        "swc_to_plastic_limit_ratio": round(pl_ratio, 3),
        "safe_entry_threshold_pct": round(0.92 * plastic_limit_pct, 2),
        "tire_contact_stress_kpa": round(contact_stress_kpa, 1),
        "soil_preconsolidation_stress_kpa": round(preconsolidation_stress_kpa, 1),
        "trafficability_status": status,
        "machinery_entry_approved": entry_approved,
    }


def solve_capacitated_vrp(
    depot_xy_km: tuple[float, float],
    fields: list[dict[str, Any]],
    vehicle_capacity_kg: float = 15000.0,
    transit_speed_km_hr: float = 28.0,
) -> dict[str, Any]:
    """Solve Capacitated Vehicle Routing Problem (CVRP) using Clarke-Wright Savings + 2-Opt local refinement."""
    coords: dict[str, tuple[float, float]] = {"DEPOT": depot_xy_km}
    demands: dict[str, float] = {"DEPOT": 0.0}
    service_hr: dict[str, float] = {"DEPOT": 0.0}

    for f in fields:
        fid = str(f["field_id"])
        coords[fid] = (float(f["x_km"]), float(f["y_km"]))
        demands[fid] = float(f["demand_kg"])
        service_hr[fid] = float(f.get("service_time_hr", 0.5))

    def _dist(a: str, b: str) -> float:
        ax, ay = coords[a]
        bx, by = coords[b]
        return math.hypot(ax - bx, ay - by)

    field_ids = [str(f["field_id"]) for f in fields]
    # Initialize 1 route per parcel
    routes: list[list[str]] = [[fid] for fid in field_ids]

    # Compute Clarke-Wright savings s_ij = d(0,i) + d(0,j) - d(i,j)
    savings: list[tuple[float, str, str]] = []
    for i_idx in range(len(field_ids)):
        for j_idx in range(i_idx + 1, len(field_ids)):
            u, v = field_ids[i_idx], field_ids[j_idx]
            s_val = _dist("DEPOT", u) + _dist("DEPOT", v) - _dist(u, v)
            savings.append((s_val, u, v))
    savings.sort(reverse=True, key=lambda x: x[0])

    for _, u, v in savings:
        route_u = next((r for r in routes if u in r), None)
        route_v = next((r for r in routes if v in r), None)
        if route_u is None or route_v is None or route_u is route_v:
            continue
        # Only merge if u is at an endpoint of route_u and v is at an endpoint of route_v
        load_u = sum(demands[node] for node in route_u)
        load_v = sum(demands[node] for node in route_v)
        if load_u + load_v > vehicle_capacity_kg:
            continue

        if route_u[-1] == u and route_v[0] == v:
            routes.remove(route_u)
            routes.remove(route_v)
            routes.append(route_u + route_v)
        elif route_v[-1] == v and route_u[0] == u:
            routes.remove(route_u)
            routes.remove(route_v)
            routes.append(route_v + route_u)

    def _route_distance(seq: list[str]) -> float:
        full = ["DEPOT"] + seq + ["DEPOT"]
        return sum(_dist(full[k], full[k + 1]) for k in range(len(full) - 1))

    def _two_opt(seq: list[str]) -> list[str]:
        best = list(seq)
        best_d = _route_distance(best)
        improved = True
        while improved and len(best) >= 3:
            improved = False
            for i in range(len(best) - 1):
                for j in range(i + 1, len(best)):
                    cand = best[:i] + list(reversed(best[i : j + 1])) + best[j + 1 :]
                    cand_d = _route_distance(cand)
                    if cand_d + 1e-6 < best_d:
                        best = cand
                        best_d = cand_d
                        improved = True
        return best

    optimized_routes: list[dict[str, Any]] = []
    total_distance_km = 0.0
    for idx, r in enumerate(routes, start=1):
        opt_r = _two_opt(r)
        dist_km = _route_distance(opt_r)
        total_distance_km += dist_km
        load_kg = sum(demands[n] for n in opt_r)
        transit_hr = dist_km / max(1.0, transit_speed_km_hr)
        work_hr = sum(service_hr[n] for n in opt_r)
        optimized_routes.append(
            {
                "route_id": f"ROUTE-{idx:02d}",
                "stop_sequence": ["DEPOT"] + opt_r + ["DEPOT"],
                "total_payload_kg": round(load_kg, 1),
                "capacity_utilization_pct": round((load_kg / vehicle_capacity_kg) * 100.0, 1),
                "distance_km": round(dist_km, 2),
                "total_duration_hr": round(transit_hr + work_hr, 2),
            }
        )

    return {
        "vehicle_capacity_kg": vehicle_capacity_kg,
        "route_count": len(optimized_routes),
        "total_fleet_distance_km": round(total_distance_km, 2),
        "routes": optimized_routes,
    }


def schedule_q10_cold_chain(
    ambient_field_temp_c: float = 31.0,
    target_storage_temp_c: float = 2.0,
    precooling_delay_hr: float = 2.5,
    q10_factor: float = 2.6,
    nominal_shelf_life_days_at_target: float = 18.0,
) -> dict[str, Any]:
    """Compute post-harvest Q10 respiration rate acceleration during field-heat delay and remaining cold-chain shelf life."""
    # Relative respiration acceleration at ambient field temperature vs target cold storage temperature
    q10_accel = math.pow(q10_factor, (ambient_field_temp_c - target_storage_temp_c) / 10.0)
    equivalent_cold_hours_lost = precooling_delay_hr * q10_accel
    equivalent_cold_days_lost = equivalent_cold_hours_lost / 24.0
    remaining_shelf_life_days = max(0.0, nominal_shelf_life_days_at_target - equivalent_cold_days_lost)
    shelf_life_loss_pct = (equivalent_cold_days_lost / max(0.1, nominal_shelf_life_days_at_target)) * 100.0

    return {
        "ambient_field_temp_degc": round(ambient_field_temp_c, 2),
        "target_storage_temp_degc": round(target_storage_temp_c, 2),
        "precooling_delay_hr": round(precooling_delay_hr, 2),
        "q10_temperature_quotient": round(q10_factor, 2),
        "respiration_acceleration_factor": round(q10_accel, 3),
        "equivalent_cold_shelf_life_lost_days": round(equivalent_cold_days_lost, 2),
        "remaining_marketable_shelf_life_days": round(remaining_shelf_life_days, 2),
        "shelf_life_loss_pct": round(shelf_life_loss_pct, 2),
        "cold_chain_sla_passed": shelf_life_loss_pct <= 15.0,
    }


def run_field_ops_pipeline(
    theta_vol_m3_m3: float = 0.25,
    bulk_density_mg_m3: float = 1.25,
    clay_g_kg: float = 420.0,
    soc_g_kg: float = 18.0,
    wrb_group: str = "Ferralsol",
    ambient_temp_c: float = 30.0,
    precool_delay_hr: float = 2.0,
) -> dict[str, Any]:
    """Execute full soil trafficability check + multi-field CVRP routing + Q10 cold-chain SLA check."""
    traffic = evaluate_soil_trafficability(
        theta_vol_m3_m3=theta_vol_m3_m3,
        bulk_density_mg_m3=bulk_density_mg_m3,
        clay_g_kg=clay_g_kg,
        soc_g_kg=soc_g_kg,
        wrb_group=wrb_group,
    )
    sample_fields = [
        {"field_id": "PARCEL-A1", "x_km": 2.4, "y_km": 1.8, "demand_kg": 6200.0, "service_time_hr": 1.1},
        {"field_id": "PARCEL-A2", "x_km": 3.1, "y_km": 2.2, "demand_kg": 7400.0, "service_time_hr": 1.3},
        {"field_id": "PARCEL-B1", "x_km": -1.9, "y_km": 3.5, "demand_kg": 5800.0, "service_time_hr": 1.0},
        {"field_id": "PARCEL-B2", "x_km": -2.4, "y_km": 4.1, "demand_kg": 6900.0, "service_time_hr": 1.2},
        {"field_id": "PARCEL-C1", "x_km": 1.2, "y_km": -2.8, "demand_kg": 4800.0, "service_time_hr": 0.9},
    ]
    vrp_plan = solve_capacitated_vrp(
        depot_xy_km=(0.0, 0.0),
        fields=sample_fields,
        vehicle_capacity_kg=15000.0,
    )
    cold_chain = schedule_q10_cold_chain(
        ambient_field_temp_c=ambient_temp_c,
        target_storage_temp_c=2.0,
        precooling_delay_hr=precool_delay_hr,
    )

    payload: dict[str, Any] = {
        "operations": {
            "swc_gravimetric_pct": traffic["gravimetric_swc_pct"],
            "plastic_limit_pct": traffic["plastic_limit_pct"],
            "machinery_entry_approved": traffic["machinery_entry_approved"],
        },
        "soil_trafficability": traffic,
        "capacitated_vrp_schedule": vrp_plan,
        "post_harvest_cold_chain": cold_chain,
    }
    eval_report = EvalRunner.evaluate_payload(payload)
    payload["guardrail_verification"] = eval_report.to_dict()
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="05-field-ops-logistics Trafficability + CVRP + Cold-Chain Engine")
    parser.add_argument("--theta-vol", type=float, default=0.25, help="Volumetric soil water content (m^3 m^-3)")
    parser.add_argument("--bd", type=float, default=1.25, help="Soil bulk density (Mg m^-3)")
    parser.add_argument("--clay", type=float, default=420.0, help="Clay fraction (g kg^-1)")
    parser.add_argument("--soc", type=float, default=18.0, help="Soil organic carbon (g kg^-1)")
    parser.add_argument("--wrb-group", default="Ferralsol", help="WRB Reference Soil Group")
    parser.add_argument("--ambient-temp", type=float, default=30.0, help="Ambient harvest temperature (degC)")
    parser.add_argument("--precool-delay-hr", type=float, default=2.0, help="Delay before precooling (hr)")
    args = parser.parse_args()

    result = run_field_ops_pipeline(
        theta_vol_m3_m3=args.theta_vol,
        bulk_density_mg_m3=args.bd,
        clay_g_kg=args.clay,
        soc_g_kg=args.soc,
        wrb_group=args.wrb_group,
        ambient_temp_c=args.ambient_temp,
        precool_delay_hr=args.precool_delay_hr,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
