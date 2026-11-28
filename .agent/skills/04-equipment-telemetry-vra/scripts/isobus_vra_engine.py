#!/usr/bin/env python3
"""ISO 11783 (ISOBUS) Telemetry, Combine Yield Monitor Cleaning, VRA Prescription & Nozzle Calibration Engine.

Implements:
1. Combine yield monitor cleaning pipeline (flow lag shift, moisture normalization to standard dry basis,
   speed/swath outlier filtering, Tukey IQR statistical despiking) in strict SI units (kg ha^-1).
2. ISO 11783-10 (TASKDATA.XML) parsing and generation with DDI 0001 (mm^3 m^-2 -> L ha^-1) & DDI 0006 (mg m^-2 -> kg ha^-1).
3. ISO 10625 hydraulic sprayer nozzle selection and pressure envelope verification (kPa).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
from typing import Any
import xml.etree.ElementTree as ET

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


ISO_10625_NOZZLES: dict[str, tuple[str, float]] = {
    "ISO-01": ("Orange", 0.40),
    "ISO-015": ("Green", 0.60),
    "ISO-02": ("Yellow", 0.80),
    "ISO-025": ("Lilac", 1.00),
    "ISO-03": ("Blue", 1.20),
    "ISO-04": ("Red", 1.60),
    "ISO-05": ("Brown", 2.00),
    "ISO-06": ("Grey", 2.40),
    "ISO-08": ("White", 3.20),
}


def clean_yield_monitor_stream(
    raw_mass_flow_kg_s: list[float],
    ground_speed_m_s: list[float],
    active_swath_m: list[float],
    grain_moisture_pct: list[float],
    nominal_header_width_m: float = 9.0,
    standard_moisture_pct: float = 15.5,
    flow_delay_steps: int = 2,
) -> dict[str, Any]:
    """Clean raw combine harvester telemetry stream and return moisture-standardized yield (kg ha^-1)."""
    n_total = len(raw_mass_flow_kg_s)
    if not (len(ground_speed_m_s) == len(active_swath_m) == len(grain_moisture_pct) == n_total):
        raise ValueError("All telemetry arrays must have identical length.")
    if n_total <= flow_delay_steps + 2:
        raise ValueError("Telemetry stream too short for flow delay alignment.")

    # 1. Align mass-flow sensor lag backward by flow_delay_steps
    aligned_flow = raw_mass_flow_kg_s[flow_delay_steps:]
    aligned_speed = ground_speed_m_s[: n_total - flow_delay_steps]
    aligned_swath = active_swath_m[: n_total - flow_delay_steps]
    aligned_moisture = grain_moisture_pct[: n_total - flow_delay_steps]

    valid_yields_kg_ha: list[float] = []
    dropped_reasons = {"speed_out_of_bounds": 0, "narrow_swath_overlap": 0, "moisture_invalid": 0, "iqr_outlier": 0}

    for flow, speed, swath, moist in zip(aligned_flow, aligned_speed, aligned_swath, aligned_moisture):
        if speed < 0.4 or speed > 3.5:
            dropped_reasons["speed_out_of_bounds"] += 1
            continue
        if swath < 0.25 * nominal_header_width_m:
            dropped_reasons["narrow_swath_overlap"] += 1
            continue
        if moist < 5.0 or moist > 38.0:
            dropped_reasons["moisture_invalid"] += 1
            continue

        # Instantaneous harvested area rate (m^2 s^-1) = speed * swath; 1 ha = 10,000 m^2
        wet_yield_kg_ha = (flow * 10000.0) / (speed * swath)
        # Normalize to standard marketing moisture
        std_yield_kg_ha = wet_yield_kg_ha * ((100.0 - moist) / (100.0 - standard_moisture_pct))
        valid_yields_kg_ha.append(std_yield_kg_ha)

    arr = np.array(valid_yields_kg_ha, dtype=float)
    if arr.size >= 4:
        q25, q75 = float(np.percentile(arr, 25.0)), float(np.percentile(arr, 75.0))
        iqr = q75 - q25
        low_b, high_b = max(100.0, q25 - 1.5 * iqr), q75 + 1.5 * iqr
        inlier_mask = (arr >= low_b) & (arr <= high_b)
        dropped_reasons["iqr_outlier"] = int(np.sum(~inlier_mask))
        cleaned_arr = arr[inlier_mask]
    else:
        cleaned_arr = arr

    return {
        "raw_point_count": n_total,
        "aligned_point_count": len(aligned_flow),
        "cleaned_point_count": int(cleaned_arr.size),
        "dropped_counts": dropped_reasons,
        "standard_moisture_pct": standard_moisture_pct,
        "mean_yield_kg_ha": round(float(np.mean(cleaned_arr)), 1) if cleaned_arr.size > 0 else 0.0,
        "median_yield_kg_ha": round(float(np.median(cleaned_arr)), 1) if cleaned_arr.size > 0 else 0.0,
        "std_yield_kg_ha": round(float(np.std(cleaned_arr)), 1) if cleaned_arr.size > 0 else 0.0,
        "cleaned_yield_series_kg_ha": [round(float(x), 1) for x in cleaned_arr],
    }


def calibrate_sprayer_nozzle(
    target_rate_l_ha: float,
    ground_speed_m_s: float = 3.33,
    nozzle_spacing_m: float = 0.50,
    min_safe_pressure_kpa: float = 150.0,
    max_safe_pressure_kpa: float = 450.0,
) -> dict[str, Any]:
    """Select optimal ISO 10625 nozzle and verify operating pressure (kPa) stays within drift/atomization bounds."""
    if target_rate_l_ha <= 0 or ground_speed_m_s <= 0 or nozzle_spacing_m <= 0:
        raise ValueError("Target rate, ground speed, and nozzle spacing must be positive.")

    req_flow_l_min = (target_rate_l_ha * ground_speed_m_s * nozzle_spacing_m * 60.0) / 10000.0
    best_code = "ISO-03"
    best_color = "Blue"
    best_ref_flow = 1.20
    best_pressure_kpa = 300.0
    min_dist = float("inf")

    for code, (color, q_ref_300) in ISO_10625_NOZZLES.items():
        # P_req = 300 * (q_req / q_ref)^2
        p_req = 300.0 * math.pow(req_flow_l_min / q_ref_300, 2)
        dist = abs(p_req - 300.0)
        if dist < min_dist:
            min_dist = dist
            best_code = code
            best_color = color
            best_ref_flow = q_ref_300
            best_pressure_kpa = p_req

    within_envelope = min_safe_pressure_kpa <= best_pressure_kpa <= max_safe_pressure_kpa
    return {
        "target_rate_l_ha": round(target_rate_l_ha, 2),
        "ground_speed_m_s": round(ground_speed_m_s, 2),
        "nozzle_spacing_m": round(nozzle_spacing_m, 2),
        "required_nozzle_flow_l_min": round(req_flow_l_min, 4),
        "recommended_iso10625_nozzle": best_code,
        "iso_color": best_color,
        "reference_flow_at_300kpa_l_min": best_ref_flow,
        "operating_pressure_kpa": round(best_pressure_kpa, 1),
        "pressure_envelope_kpa": [min_safe_pressure_kpa, max_safe_pressure_kpa],
        "pressure_guardrail_passed": within_envelope,
    }


def generate_and_parse_isoxml_taskdata(
    task_id: str,
    product_name: str,
    zone_rates_kg_ha: dict[str, float],
    total_area_ha: float = 120.0,
) -> dict[str, Any]:
    """Generate an ISO 11783-10 compliant TASKDATA.XML string with DDI 0006 (mg m^-2) and round-trip parse it."""
    root = ET.Element(
        "ISO11783_TaskData",
        {
            "VersionMajor": "4",
            "VersionMinor": "3",
            "ManagementSoftwareManufacturer": "agrostack",
            "ManagementSoftwareVersion": "0.2.0",
            "DataTransferOrigin": "1",
        },
    )
    pdt = ET.SubElement(root, "PDT", {"A": "PDT1", "B": product_name})
    tsk = ET.SubElement(
        root,
        "TSK",
        {
            "A": task_id,
            "B": f"VRA_{product_name}",
            "G": "1",  # Task status: Planned
        },
    )

    for idx, (zone_id, rate_kg_ha) in enumerate(zone_rates_kg_ha.items(), start=1):
        # ISO 11783-11 DDI 0006 (Setpoint Mass Per Area) uses mg m^-2 (1 kg ha^-1 = 100 mg m^-2)
        rate_mg_m2 = int(round(rate_kg_ha * 100.0))
        tzn = ET.SubElement(tsk, "TZN", {"A": str(idx), "B": zone_id})
        ET.SubElement(
            tzn,
            "PDV",
            {
                "A": "0006",  # DDI 0006 in hex
                "B": str(rate_mg_m2),
                "C": pdt.attrib["A"],
            },
        )

    xml_string = ET.tostring(root, encoding="unicode")

    # Round-trip parse verification back into canonical SI units (kg ha^-1)
    parsed_root = ET.fromstring(xml_string)
    parsed_zones: list[dict[str, Any]] = []
    for tzn_elem in parsed_root.findall(".//TZN"):
        z_code = int(tzn_elem.attrib["A"])
        z_name = tzn_elem.attrib.get("B", f"Zone_{z_code}")
        pdv_elem = tzn_elem.find("PDV")
        ddi_hex = pdv_elem.attrib["A"] if pdv_elem is not None else "0006"
        val_mg_m2 = int(pdv_elem.attrib["B"]) if pdv_elem is not None else 0
        rate_si_kg_ha = val_mg_m2 / 100.0
        parsed_zones.append(
            {
                "treatment_zone_code": z_code,
                "zone_name": z_name,
                "ddi_hex": ddi_hex,
                "isoxml_value_mg_m2": val_mg_m2,
                "rate_kg_ha": round(rate_si_kg_ha, 2),
                "smallholder_rate_g_per_100m2": round(rate_si_kg_ha * 10.0, 1),
            }
        )

    mean_rate_kg_ha = sum(z["rate_kg_ha"] for z in parsed_zones) / max(1, len(parsed_zones))
    return {
        "task_id": task_id,
        "product_name": product_name,
        "isoxml_version": "4.3",
        "total_product_mass_kg": round(mean_rate_kg_ha * total_area_ha, 1),
        "parsed_treatment_zones": parsed_zones,
        "isoxml_snippet": xml_string,
    }


def run_equipment_vra_pipeline(
    base_urea_rate_kg_ha: float = 220.0,
    spray_volume_l_ha: float = 120.0,
    sprayer_speed_m_s: float = 3.5,
    field_area_ha: float = 120.0,
) -> dict[str, Any]:
    """Execute full yield monitor cleaning + ISOXML VRA generation + ISO 10625 nozzle calibration."""
    # Synthetic combine harvester pass with headland slowdowns, overlap, and 1 mechanical spike
    raw_flow = [0.6, 1.2, 8.2, 8.5, 8.4, 8.7, 8.3, 8.6, 8.9, 19.8, 8.4, 8.5, 4.1, 8.3, 8.6]
    speeds = [0.2, 2.1, 2.2, 2.2, 2.3, 2.2, 2.1, 2.2, 2.2, 2.2, 2.3, 2.2, 2.2, 2.1, 2.2]
    swaths = [9.0, 9.0, 9.0, 9.0, 9.0, 9.0, 9.0, 9.0, 9.0, 9.0, 1.5, 9.0, 9.0, 9.0, 9.0]
    moistures = [18.0, 18.2, 17.8, 17.5, 17.6, 17.9, 17.4, 17.7, 17.6, 17.5, 17.8, 17.6, 17.5, 17.4, 17.5]

    cleaned_yield = clean_yield_monitor_stream(
        raw_mass_flow_kg_s=raw_flow,
        ground_speed_m_s=speeds,
        active_swath_m=swaths,
        grain_moisture_pct=moistures,
        nominal_header_width_m=9.0,
        standard_moisture_pct=15.5,
        flow_delay_steps=2,
    )

    zone_rates = {
        "ZONE_1_LOW_VIGOR": round(base_urea_rate_kg_ha * 0.82, 1),
        "ZONE_2_MEDIUM_VIGOR": round(base_urea_rate_kg_ha * 1.00, 1),
        "ZONE_3_HIGH_VIGOR": round(base_urea_rate_kg_ha * 1.18, 1),
    }
    isoxml_res = generate_and_parse_isoxml_taskdata(
        task_id="TSK-2026-VRA-01",
        product_name="Urea_46N_Granular",
        zone_rates_kg_ha=zone_rates,
        total_area_ha=field_area_ha,
    )
    nozzle_res = calibrate_sprayer_nozzle(
        target_rate_l_ha=spray_volume_l_ha,
        ground_speed_m_s=sprayer_speed_m_s,
        nozzle_spacing_m=0.50,
    )

    return {
        "yield_monitor_cleaning": cleaned_yield,
        "isoxml_vra_prescription": isoxml_res,
        "sprayer_nozzle_calibration": nozzle_res,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="04-equipment-telemetry-vra ISO 11783 + Yield Cleaning + Nozzle Engine")
    parser.add_argument("--urea-rate-kg-ha", type=float, default=220.0, help="Base VRA urea target rate (kg ha^-1)")
    parser.add_argument("--spray-rate-l-ha", type=float, default=120.0, help="Target liquid spray volume (L ha^-1)")
    parser.add_argument("--speed-m-s", type=float, default=3.5, help="Sprayer ground speed (m s^-1)")
    parser.add_argument("--area-ha", type=float, default=120.0, help="Field area (ha)")
    args = parser.parse_args()

    result = run_equipment_vra_pipeline(
        base_urea_rate_kg_ha=args.urea_rate_kg_ha,
        spray_volume_l_ha=args.spray_rate_l_ha,
        sprayer_speed_m_s=args.speed_m_s,
        field_area_ha=args.area_ha,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
