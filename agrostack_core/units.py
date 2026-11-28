"""Strict SI unit enforcement, imperial/regional unit conversion, and soil chemical extractant registry.

All internal agrostack payloads MUST use canonical SI agronomy units:
- Mass per area / yield / application rate: kg ha^-1
- Water depth / precipitation / evapotranspiration: mm
- Solar radiation / PAR: MJ m^-2 (or MJ m^-2 d^-1)
- Temperature: degC (C)
- Pressure / VPD / soil water potential: kPa
- Soil bulk density: Mg m^-3 (numerically equal to g cm^-3)
- Soil organic carbon / macronutrient concentration: g kg^-1 or mg kg^-1
- Cation exchange capacity (CEC): cmol(+) kg^-1
- Electrical conductivity (EC): dS m^-1
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any, Mapping, NewType
import math


class UnitViolationError(ValueError):
    """Raised when non-SI or uncalibrated regional units enter an agrostack pipeline without explicit conversion."""


# Branded semantic SI primitives (pstack /correct escalation ladder: make unharmonized states unrepresentable)
OlsenP_MgKg = NewType("OlsenP_MgKg", float)
NH4OAcK_MgKg = NewType("NH4OAcK_MgKg", float)
ElementalN_KgHa = NewType("ElementalN_KgHa", float)
ElementalP_KgHa = NewType("ElementalP_KgHa", float)
ElementalK_KgHa = NewType("ElementalK_KgHa", float)


@dataclass(frozen=True)
class ExplainedMetric:
    """Enforces pstack's 'Explain the Number' principle on every quantitative agronomic output.

    Every reported number must carry its canonical SI unit, the physical or operational limiter
    that bounded it ('why not double?'), the data-tier uncertainty spread (+/- 1 SD), and the
    tier inflation multiplier.
    """

    value: float
    unit: str
    active_limiter: str
    uncertainty_std: float
    data_tier: str = "tier_3_local_calibrated"
    noise_floor: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class CanonicalSIUnit(str, Enum):
    KG_PER_HA = "kg ha^-1"
    MM = "mm"
    MJ_PER_M2 = "MJ m^-2"
    MJ_PER_M2_DAY = "MJ m^-2 d^-1"
    DEG_C = "degC"
    KPA = "kPa"
    MG_PER_KG = "mg kg^-1"
    G_PER_KG = "g kg^-1"
    CMOL_PER_KG = "cmol(+) kg^-1"
    MG_PER_M3 = "Mg m^-3"
    DS_PER_M = "dS m^-1"
    HA = "ha"
    L_PER_HA = "L ha^-1"
    M_PER_S = "m s^-1"


class SoilTestExtractor(str, Enum):
    """Standard soil chemical extractants used globally."""

    OLSEN = "Olsen"  # 0.5 M NaHCO3 at pH 8.5 (neutral to calcareous/alkaline soils)
    BRAY_1 = "Bray-1"  # 0.03 M NH4F + 0.025 M HCl (acid to neutral soils)
    BRAY_2 = "Bray-2"  # 0.03 M NH4F + 0.1 M HCl (strongly weathered tropical/high-fixation acid soils)
    MEHLICH_1 = "Mehlich-1"  # Double acid: 0.05 M HCl + 0.0125 M H2SO4 (Brazil sandy soils, SE USA)
    MEHLICH_3 = "Mehlich-3"  # Universal multi-element extractant (acid/neutral/slightly alkaline)
    RESIN_IAC = "Resin-IAC"  # Ion-exchange resin (Instituto Agronomico de Campinas - Brazil Cerrado/tropical standard)
    COLWELL = "Colwell"  # 0.5 M NaHCO3, 16-hr shaking (Australian standard, paired with PBI)
    CAL = "CAL"  # Calcium-Acetate-Lactate (Central Europe / Germany / Austria)
    AMMONIUM_ACETATE = "NH4OAc-pH7"  # 1 M NH4OAc at pH 7.0 (exchangeable bases K, Ca, Mg, Na)
    DTPA = "DTPA"  # Micronutrients (Zn, Fe, Mn, Cu)


# Standard crop test weights in kg per US bushel (Winchester bushel = 35.23907 L)
BUSHEL_WEIGHT_KG: dict[str, float] = {
    "maize": 25.40117,        # 56 lb/bu
    "corn": 25.40117,         # 56 lb/bu
    "sorghum": 25.40117,      # 56 lb/bu
    "rye": 25.40117,          # 56 lb/bu
    "wheat": 27.21554,        # 60 lb/bu
    "soybean": 27.21554,      # 60 lb/bu
    "potato": 27.21554,       # 60 lb/bu
    "pea": 27.21554,          # 60 lb/bu
    "barley": 21.77243,       # 48 lb/bu
    "oat": 14.51496,          # 32 lb/bu
    "paddy_rice": 20.41166,   # 45 lb/bu
    "canola": 22.67962,       # 50 lb/bu
    "rapeseed": 22.67962,     # 50 lb/bu
    "sunflower_oil": 13.60777,  # 30 lb/bu
}

# Conversion constants
HA_PER_ACRE = 0.40468564224
ACRE_PER_HA = 2.471053814671653
KG_PER_LB = 0.45359237
LB_PER_ACRE_TO_KG_PER_HA = KG_PER_LB / HA_PER_ACRE  # 1.120851156194456
MM_PER_INCH = 25.4
L_PER_US_GAL = 3.785411784
GAL_PER_ACRE_TO_L_PER_HA = L_PER_US_GAL / HA_PER_ACRE  # 9.353956202885855
KPA_PER_PSI = 6.894757293168361
KPA_PER_BAR = 100.0
MJ_M2_PER_LANGLEY = 0.04184
MJ_M2_DAY_PER_WM2 = 0.0864

# Stoichiometric oxide-to-elemental conversion factors (IUPAC atomic weights)
P_FROM_P2O5 = 0.43642  # 2 * 30.97376 / 141.9445
P2O5_FROM_P = 1.0 / P_FROM_P2O5  # 2.29137
K_FROM_K2O = 0.83015   # 2 * 39.0983 / 94.196
K2O_FROM_K = 1.0 / K_FROM_K2O    # 1.20459
CA_FROM_CAO = 0.71469
MG_FROM_MGO = 0.60304
S_FROM_SO3 = 0.40049

# Banned imperial / non-SI unit strings in canonical payloads
BANNED_UNIT_ALIASES: dict[str, str] = {
    "bu/ac": "Use SIConverter.bu_per_acre_to_kg_per_ha(value, crop) -> 'kg ha^-1'",
    "bu/acre": "Use SIConverter.bu_per_acre_to_kg_per_ha(value, crop) -> 'kg ha^-1'",
    "lb/ac": "Use SIConverter.lb_per_acre_to_kg_per_ha(value) -> 'kg ha^-1'",
    "lbs/ac": "Use SIConverter.lb_per_acre_to_kg_per_ha(value) -> 'kg ha^-1'",
    "lbs/acre": "Use SIConverter.lb_per_acre_to_kg_per_ha(value) -> 'kg ha^-1'",
    "in": "Use SIConverter.inches_to_mm(value) -> 'mm'",
    "inch": "Use SIConverter.inches_to_mm(value) -> 'mm'",
    "inches": "Use SIConverter.inches_to_mm(value) -> 'mm'",
    "degf": "Use SIConverter.fahrenheit_to_celsius(value) -> 'degC'",
    "°f": "Use SIConverter.fahrenheit_to_celsius(value) -> 'degC'",
    "fahrenheit": "Use SIConverter.fahrenheit_to_celsius(value) -> 'degC'",
    "psi": "Use SIConverter.psi_to_kpa(value) -> 'kPa'",
    "gal/ac": "Use SIConverter.gal_per_acre_to_l_per_ha(value) -> 'L ha^-1'",
    "gpa": "Use SIConverter.gal_per_acre_to_l_per_ha(value) -> 'L ha^-1'",
    "acre": "Use SIConverter.acres_to_ha(value) -> 'ha'",
    "acres": "Use SIConverter.acres_to_ha(value) -> 'ha'",
    "sacas/ha": "Use SIConverter.sacas_60kg_per_ha_to_kg_per_ha(value) -> 'kg ha^-1'",
    "jin/mu": "Use SIConverter.jin_per_mu_to_kg_per_ha(value) -> 'kg ha^-1'",
    "langley": "Use SIConverter.langley_to_mj_m2(value) -> 'MJ m^-2'",
}


@dataclass(frozen=True)
class ExtractantHarmonizationResult:
    """Result of harmonizing soil test P or K across extraction protocols into Mehlich-3 or Olsen equivalents."""

    source_extractor: SoilTestExtractor
    target_extractor: SoilTestExtractor
    source_value_mg_kg: float
    harmonized_value_mg_kg: OlsenP_MgKg
    soil_ph_water: float
    clay_g_kg: float
    equation_reference: str


class SIConverter:
    """Stateless conversion and soil extractant harmonization engine."""

    @staticmethod
    def lb_per_acre_to_kg_per_ha(lb_per_acre: float) -> float:
        if lb_per_acre < 0:
            raise UnitViolationError(f"Negative rate not allowed: {lb_per_acre} lb/ac")
        return lb_per_acre * LB_PER_ACRE_TO_KG_PER_HA

    @staticmethod
    def kg_per_ha_to_lb_per_acre(kg_per_ha: float) -> float:
        if kg_per_ha < 0:
            raise UnitViolationError(f"Negative rate not allowed: {kg_per_ha} kg/ha")
        return kg_per_ha / LB_PER_ACRE_TO_KG_PER_HA

    @staticmethod
    def bu_per_acre_to_kg_per_ha(bu_per_acre: float, crop: str) -> float:
        if bu_per_acre < 0:
            raise UnitViolationError(f"Negative yield not allowed: {bu_per_acre} bu/ac")
        crop_key = crop.strip().lower()
        if crop_key not in BUSHEL_WEIGHT_KG:
            supported = ", ".join(sorted(BUSHEL_WEIGHT_KG.keys()))
            raise UnitViolationError(
                f"Unknown crop '{crop}' for bushel conversion. Supported: {supported}"
            )
        kg_per_bu = BUSHEL_WEIGHT_KG[crop_key]
        return (bu_per_acre * kg_per_bu) / HA_PER_ACRE

    @staticmethod
    def sacas_60kg_per_ha_to_kg_per_ha(sacas_per_ha: float) -> float:
        """Convert Brazilian 60-kg bags per hectare (sacas/ha) to kg ha^-1."""
        if sacas_per_ha < 0:
            raise UnitViolationError(f"Negative yield not allowed: {sacas_per_ha} sacas/ha")
        return sacas_per_ha * 60.0

    @staticmethod
    def sacas_per_alqueire_to_kg_per_ha(
        sacas: float, alqueire_type: str = "paulista"
    ) -> float:
        """Convert Brazilian sacas (60 kg) per alqueire (Paulista=2.42 ha, Mineiro/Goiano=4.84 ha) to kg ha^-1."""
        if sacas < 0:
            raise UnitViolationError(f"Negative yield not allowed: {sacas}")
        areas = {"paulista": 2.42, "mineiro": 4.84, "goiano": 4.84, "baiano": 9.68}
        key = alqueire_type.strip().lower()
        if key not in areas:
            raise UnitViolationError(f"Unsupported alqueire type '{alqueire_type}'. Choose from {list(areas)}")
        return (sacas * 60.0) / areas[key]

    @staticmethod
    def jin_per_mu_to_kg_per_ha(jin_per_mu: float) -> float:
        """Convert Chinese jin per mu (1 jin = 0.5 kg, 1 ha = 15 mu) to kg ha^-1."""
        if jin_per_mu < 0:
            raise UnitViolationError(f"Negative yield not allowed: {jin_per_mu} jin/mu")
        return jin_per_mu * 0.5 * 15.0

    @staticmethod
    def quintals_per_ha_to_kg_per_ha(q_per_ha: float) -> float:
        """Convert metric quintals per ha (1 q = 100 kg, common in South Asia/Europe) to kg ha^-1."""
        if q_per_ha < 0:
            raise UnitViolationError(f"Negative yield not allowed: {q_per_ha} q/ha")
        return q_per_ha * 100.0

    @staticmethod
    def inches_to_mm(inches: float) -> float:
        return inches * MM_PER_INCH

    @staticmethod
    def fahrenheit_to_celsius(temp_f: float) -> float:
        return (temp_f - 32.0) * (5.0 / 9.0)

    @staticmethod
    def kelvin_to_celsius(temp_k: float) -> float:
        if temp_k < 0:
            raise UnitViolationError(f"Temperature below absolute zero: {temp_k} K")
        return temp_k - 273.15

    @staticmethod
    def psi_to_kpa(psi: float) -> float:
        return psi * KPA_PER_PSI

    @staticmethod
    def bar_to_kpa(bar: float) -> float:
        return bar * KPA_PER_BAR

    @staticmethod
    def gal_per_acre_to_l_per_ha(gpa: float) -> float:
        if gpa < 0:
            raise UnitViolationError(f"Negative spray volume not allowed: {gpa} GPA")
        return gpa * GAL_PER_ACRE_TO_L_PER_HA

    @staticmethod
    def acres_to_ha(acres: float) -> float:
        if acres < 0:
            raise UnitViolationError(f"Negative area not allowed: {acres} acres")
        return acres * HA_PER_ACRE

    @staticmethod
    def langley_to_mj_m2(langleys: float) -> float:
        if langleys < 0:
            raise UnitViolationError(f"Negative radiation not allowed: {langleys} Ly")
        return langleys * MJ_M2_PER_LANGLEY

    @staticmethod
    def wm2_to_mj_m2_day(wm2_daily_mean: float) -> float:
        if wm2_daily_mean < 0:
            raise UnitViolationError(f"Negative irradiance not allowed: {wm2_daily_mean} W m^-2")
        return wm2_daily_mean * MJ_M2_DAY_PER_WM2

    @staticmethod
    def p2o5_to_elemental_p(p2o5_kg_ha: float) -> float:
        return p2o5_kg_ha * P_FROM_P2O5

    @staticmethod
    def elemental_p_to_p2o5(p_kg_ha: float) -> float:
        return p_kg_ha * P2O5_FROM_P

    @staticmethod
    def k2o_to_elemental_k(k2o_kg_ha: float) -> float:
        return k2o_kg_ha * K_FROM_K2O

    @staticmethod
    def elemental_k_to_k2o(k_kg_ha: float) -> float:
        return k_kg_ha * K2O_FROM_K

    @staticmethod
    def ppm_to_kg_per_ha_soil_layer(
        concentration_mg_kg: float,
        depth_m: float = 0.20,
        bulk_density_mg_m3: float = 1.30,
        coarse_fragment_vol_frac: float = 0.0,
    ) -> float:
        """Convert gravimetric concentration (mg kg^-1) in a fine-earth soil layer to total stock (kg ha^-1)."""
        if concentration_mg_kg < 0 or depth_m <= 0 or bulk_density_mg_m3 <= 0:
            raise UnitViolationError("Concentration, depth, and bulk density must be positive.")
        if not (0.0 <= coarse_fragment_vol_frac < 1.0):
            raise UnitViolationError("coarse_fragment_vol_frac must be in [0.0, 1.0).")
        # 1 ha = 10,000 m^2. Fine-earth mass (Mg ha^-1) = 10,000 * depth_m * BD * (1 - cf)
        # 1 mg kg^-1 = 10^-3 kg Mg^-1 -> stock (kg ha^-1) = conc * 10 * depth_m * BD * (1 - cf)
        return concentration_mg_kg * 10.0 * depth_m * bulk_density_mg_m3 * (1.0 - coarse_fragment_vol_frac)

    @staticmethod
    def harmonize_phosphorus_to_olsen(
        value_mg_kg: float,
        source_extractor: SoilTestExtractor,
        soil_ph_water: float = 6.5,
        clay_g_kg: float = 250.0,
        pbi_colwell: float = 100.0,
    ) -> ExtractantHarmonizationResult:
        """Harmonize available soil P (mg kg^-1) from regional extractants to Olsen-P equivalent (mg kg^-1).

        Calibrated via published pedotransfer regressions (Mallarino 2003; Steinfurth et al. 2022;
        Kleinman et al. 2001; Moody 2007 for Colwell/PBI; Raij et al. 2001 for Resin-IAC).
        """
        if value_mg_kg < 0:
            raise UnitViolationError(f"Soil test P cannot be negative: {value_mg_kg}")
        if source_extractor == SoilTestExtractor.OLSEN:
            return ExtractantHarmonizationResult(
                source_extractor=source_extractor,
                target_extractor=SoilTestExtractor.OLSEN,
                source_value_mg_kg=value_mg_kg,
                harmonized_value_mg_kg=value_mg_kg,
                soil_ph_water=soil_ph_water,
                clay_g_kg=clay_g_kg,
                equation_reference="Identity (Olsen 1954)",
            )
        elif source_extractor == SoilTestExtractor.MEHLICH_3:
            # In calcareous soils (pH > 7.3), Mehlich-3 dissolves Ca-P more aggressively
            if soil_ph_water >= 7.3:
                olsen_p = max(0.5, 0.38 * value_mg_kg + 1.1)
                ref = "Mallarino (2003) calcareous M3-to-Olsen regression (pH >= 7.3)"
            else:
                olsen_p = max(0.5, 0.45 * value_mg_kg + 1.5)
                ref = "Kleinman et al. (2001) / Mallarino (2003) non-calcareous M3-to-Olsen"
        elif source_extractor == SoilTestExtractor.BRAY_1:
            if soil_ph_water > 7.2:
                # Bray-1 is neutralized by CaCO3 in calcareous soils; adjust upward
                olsen_p = max(0.5, 0.72 * value_mg_kg + 2.4)
                ref = "Calcareous Bray-1 carbonate-neutralization adjustment"
            else:
                olsen_p = max(0.5, 0.52 * value_mg_kg + 1.2)
                ref = "Steinfurth et al. (2022) Bray-1 to Olsen pedotransfer"
        elif source_extractor == SoilTestExtractor.BRAY_2:
            olsen_p = max(0.5, 0.36 * value_mg_kg + 0.8)
            ref = "Tropical acid soil Bray-2 to Olsen conversion"
        elif source_extractor == SoilTestExtractor.MEHLICH_1:
            # Mehlich-1 is clay-sensitive (exhausted by high Fe/Al oxides in clayey Oxisols/Ferralsols)
            clay_factor = 1.0 + 0.0012 * max(0.0, clay_g_kg - 200.0)
            olsen_p = max(0.5, (0.58 * value_mg_kg * clay_factor) + 0.9)
            ref = "Embrapa clay-buffered Mehlich-1 to Olsen equivalent"
        elif source_extractor == SoilTestExtractor.RESIN_IAC:
            # Resin-P (mg dm^-3 ~ mg kg^-1) correlates tightly with bioavailable Olsen-P
            olsen_p = max(0.5, 0.64 * value_mg_kg + 1.0)
            ref = "Raij et al. (2001) IAC Resin-P to Olsen-P conversion"
        elif source_extractor == SoilTestExtractor.COLWELL:
            # Australian Colwell-P buffers heavily with Phosphorus Buffering Index (PBI)
            pbi_damping = math.pow(max(15.0, pbi_colwell) / 100.0, -0.28)
            olsen_p = max(0.5, 0.37 * value_mg_kg * pbi_damping)
            ref = "Moody (2007) Australian Colwell-P / PBI to Olsen-P pedotransfer"
        elif source_extractor == SoilTestExtractor.CAL:
            olsen_p = max(0.5, 0.55 * value_mg_kg + 2.1)
            ref = "Steinfurth et al. (2022) European CAL-P to Olsen-P regression"
        else:
            raise UnitViolationError(f"Extractor {source_extractor} is not a phosphorus extractant.")

        return ExtractantHarmonizationResult(
            source_extractor=source_extractor,
            target_extractor=SoilTestExtractor.OLSEN,
            source_value_mg_kg=round(value_mg_kg, 3),
            harmonized_value_mg_kg=round(olsen_p, 3),
            soil_ph_water=soil_ph_water,
            clay_g_kg=clay_g_kg,
            equation_reference=ref,
        )

    @staticmethod
    def harmonize_potassium_to_ammonium_acetate(
        value_mg_kg: float,
        source_extractor: SoilTestExtractor,
    ) -> float:
        """Convert extractable K (mg kg^-1) to standard 1 M NH4OAc pH 7.0 exchangeable K (mg kg^-1)."""
        if value_mg_kg < 0:
            raise UnitViolationError(f"Soil test K cannot be negative: {value_mg_kg}")
        if source_extractor == SoilTestExtractor.AMMONIUM_ACETATE:
            return value_mg_kg
        if source_extractor == SoilTestExtractor.MEHLICH_3:
            return round(0.92 * value_mg_kg, 3)
        if source_extractor == SoilTestExtractor.MEHLICH_1:
            return round(1.05 * value_mg_kg, 3)
        if source_extractor == SoilTestExtractor.RESIN_IAC:
            return round(0.96 * value_mg_kg, 3)
        if source_extractor == SoilTestExtractor.COLWELL:
            return round(0.95 * value_mg_kg, 3)
        if source_extractor == SoilTestExtractor.CAL:
            return round(1.08 * value_mg_kg, 3)
        raise UnitViolationError(f"Unsupported K extractant: {source_extractor}")


def assert_si_compliance(payload: Mapping[str, Any]) -> None:
    """Recursively inspect a dictionary payload for banned non-SI unit markers or imperial field names.

    Raises UnitViolationError with the exact field path and conversion guidance if a violation is detected.
    """
    banned_key_suffixes = (
        "_bu_ac",
        "_bu_acre",
        "_lb_ac",
        "_lbs_ac",
        "_lbs_acre",
        "_inches",
        "_deg_f",
        "_fahrenheit",
        "_psi",
        "_gpa",
        "_acres",
        "_jin_mu",
        "_sacas_ha",
    )

    def _walk(node: Any, path: str) -> None:
        if isinstance(node, Mapping):
            for k, v in node.items():
                key_str = str(k)
                key_lower = key_str.lower()
                cur_path = f"{path}.{key_str}" if path else key_str

                for suffix in banned_key_suffixes:
                    if key_lower.endswith(suffix):
                        raise UnitViolationError(
                            f"Non-SI field name '{cur_path}' detected (suffix '{suffix}'). "
                            f"Convert to canonical SI units using agrostack_core.units.SIConverter."
                        )

                if key_lower in ("unit", "units") and isinstance(v, str):
                    unit_norm = v.strip().lower()
                    if unit_norm in BANNED_UNIT_ALIASES:
                        raise UnitViolationError(
                            f"Non-SI unit '{v}' at '{cur_path}'. {BANNED_UNIT_ALIASES[unit_norm]}"
                        )

                _walk(v, cur_path)
        elif isinstance(node, (list, tuple)):
            for idx, item in enumerate(node):
                _walk(item, f"{path}[{idx}]")

    _walk(payload, "")
