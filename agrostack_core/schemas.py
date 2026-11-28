"""Pydantic v2 domain models for global agronomy: WRB soil taxonomy with USDA/SiBCS/ASC adapters,
AEZ routing metadata, field geometry, crop cycles, and ISO 11783 (ISOBUS) machinery telemetry.
"""

from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import Any, Literal
import math

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from agrostack_core.units import SoilTestExtractor


class WRBReferenceGroup(str, Enum):
    """IUSS World Reference Base (WRB 2022, 4th edition) Reference Soil Groups (all 32 groups)."""

    ACRISOL = "Acrisol"
    ALBELUVISOL = "Albeluvisol"
    ALISOL = "Alisol"
    ANDOSOL = "Andosol"
    ANTHROSOL = "Anthrosol"
    ARENOSOL = "Arenosol"
    CALCISOL = "Calcisol"
    CAMBISOL = "Cambisol"
    CHERNOZEM = "Chernozem"
    CRYOSOL = "Cryosol"
    DURISOL = "Durisol"
    FERRALSOL = "Ferralsol"
    FLUVISOL = "Fluvisol"
    GLEYSOL = "Gleysol"
    GYPSISOL = "Gypsisol"
    HISTOSOL = "Histosol"
    KASTANOZEM = "Kastanozem"
    LEPTOSOL = "Leptosol"
    LIXISOL = "Lixisol"
    LUVISOL = "Luvisol"
    NITISOL = "Nitisol"
    PHAEOZEM = "Phaeozem"
    PLANOSOL = "Planosol"
    PLINTHOSOL = "Plinthosol"
    PODZOL = "Podzol"
    REGOSOL = "Regosol"
    RETISOL = "Retisol"
    SOLONCHAK = "Solonchak"
    SOLONETZ = "Solonetz"
    STAGNOSOL = "Stagnosol"
    TECHNOSOL = "Technosol"
    UMBRISOL = "Umbrisol"
    VERTISOL = "Vertisol"


class AEZZone(str, Enum):
    """FAO / IIASA Global Agro-Ecological Zones (GAEZ v4 simplified macro-classes)."""

    TROPICAL_WARM_HUMID = "AEZ_1_TROPICAL_WARM_HUMID"
    TROPICAL_WARM_SUBHUMID = "AEZ_2_TROPICAL_WARM_SUBHUMID"
    TROPICAL_WARM_SEMIARID = "AEZ_3_TROPICAL_WARM_SEMIARID"
    TROPICAL_COOL_HIGHLAND = "AEZ_4_TROPICAL_COOL_HIGHLAND"
    SUBTROPICAL_HUMID = "AEZ_5_SUBTROPICAL_HUMID"
    SUBTROPICAL_SEMIARID_ARID = "AEZ_6_SUBTROPICAL_SEMIARID_ARID"
    MEDITERRANEAN = "AEZ_7_MEDITERRANEAN"
    TEMPERATE_OCEANIC_SUBCONTINENTAL = "AEZ_8_TEMPERATE_OCEANIC_SUBCONTINENTAL"
    TEMPERATE_CONTINENTAL_STEPPE = "AEZ_9_TEMPERATE_CONTINENTAL_STEPPE"
    BOREAL_COLD = "AEZ_10_BOREAL_COLD"


class FarmingSystemScale(str, Enum):
    """Operational scale archetypes for agro-ecological routing."""

    SMALLHOLDER = "smallholder"        # Typically < 2-5 ha, labor/animal or 2-wheel tractor, polyculture/rainfed
    MID_SCALE = "mid_scale"            # 5 - 200 ha, mechanized 4-wheel tractor, mixed sensor availability
    BROADACRE = "broadacre"            # > 200 ha, RTK/ISOBUS high-horsepower fleet, variable-rate automation


class DataTier(str, Enum):
    """Data fidelity tier governing DAG routing and uncertainty estimation."""

    TIER_1_GLOBAL_GRIDDED = "tier_1_global_gridded"      # SoilGrids 250m, ERA5-Land, CHIRPS, Sentinel-2 L2A
    TIER_2_REGIONAL_HYBRID = "tier_2_regional_hybrid"    # Regional soil maps (PRONASOLOS, SLGA, ESDAC) + farmer history
    TIER_3_LOCAL_CALIBRATED = "tier_3_local_calibrated"  # Local lab wet chemistry, EC/gamma proximal scan, eddy/in-situ sensors


# Cross-taxonomy mappings to WRB Reference Soil Groups
USDA_TO_WRB_MAP: dict[str, tuple[WRBReferenceGroup, str]] = {
    "oxisol": (WRBReferenceGroup.FERRALSOL, "Kaolinitic/oxidic ferralic horizon (low CEC, high P-fixation)"),
    "oxisols": (WRBReferenceGroup.FERRALSOL, "Kaolinitic/oxidic ferralic horizon (low CEC, high P-fixation)"),
    "vertisol": (WRBReferenceGroup.VERTISOL, "Swelling 2:1 smectitic clay with slickensides/gilgai"),
    "vertisols": (WRBReferenceGroup.VERTISOL, "Swelling 2:1 smectitic clay with slickensides/gilgai"),
    "mollisol": (WRBReferenceGroup.CHERNOZEM, "Mollic horizon with high base saturation (Chernozem/Phaeozem/Kastanozem)"),
    "mollisols": (WRBReferenceGroup.CHERNOZEM, "Mollic horizon with high base saturation (Chernozem/Phaeozem/Kastanozem)"),
    "udoll": (WRBReferenceGroup.PHAEOZEM, "Humid mollic soil without secondary carbonate accumulation"),
    "ustoll": (WRBReferenceGroup.KASTANOZEM, "Subhumid/semiarid mollic soil with calcic horizon"),
    "alfisol": (WRBReferenceGroup.LUVISOL, "High-base-status argic subsoil horizon (Luvisol/Lixisol)"),
    "alfisols": (WRBReferenceGroup.LUVISOL, "High-base-status argic subsoil horizon (Luvisol/Lixisol)"),
    "ultisol": (WRBReferenceGroup.ACRISOL, "Low-base-status argic subsoil horizon (Acrisol/Alisol)"),
    "ultisols": (WRBReferenceGroup.ACRISOL, "Low-base-status argic subsoil horizon (Acrisol/Alisol)"),
    "spodosol": (WRBReferenceGroup.PODZOL, "Illuvial spodic B horizon enriched in Al/Fe-organic complexes"),
    "spodosols": (WRBReferenceGroup.PODZOL, "Illuvial spodic B horizon enriched in Al/Fe-organic complexes"),
    "andisol": (WRBReferenceGroup.ANDOSOL, "Volcanic glass/allophane/imogolite vitric or andic properties"),
    "andisols": (WRBReferenceGroup.ANDOSOL, "Volcanic glass/allophane/imogolite vitric or andic properties"),
    "histosol": (WRBReferenceGroup.HISTOSOL, "Organic peat/muck soil (>= 20% SOC)"),
    "histosols": (WRBReferenceGroup.HISTOSOL, "Organic peat/muck soil (>= 20% SOC)"),
    "inceptisol": (WRBReferenceGroup.CAMBISOL, "Incipient cambic B horizon"),
    "inceptisols": (WRBReferenceGroup.CAMBISOL, "Incipient cambic B horizon"),
    "entisol": (WRBReferenceGroup.REGOSOL, "Weakly developed mineral profile"),
    "entisols": (WRBReferenceGroup.REGOSOL, "Weakly developed mineral profile"),
    "psamment": (WRBReferenceGroup.ARENOSOL, "Quartzitic deep sandy soil"),
    "fluvent": (WRBReferenceGroup.FLUVISOL, "Stratified alluvial floodplain soil"),
    "aquent": (WRBReferenceGroup.GLEYSOL, "Gleyic groundwater-saturated mineral soil"),
    "aridisol": (WRBReferenceGroup.CALCISOL, "Arid soil with calcic/gypsic/salic accumulation"),
    "aridisols": (WRBReferenceGroup.CALCISOL, "Arid soil with calcic/gypsic/salic accumulation"),
    "gelisol": (WRBReferenceGroup.CRYOSOL, "Permafrost-affected soil"),
    "gelisols": (WRBReferenceGroup.CRYOSOL, "Permafrost-affected soil"),
}

SIBCS_TO_WRB_MAP: dict[str, tuple[WRBReferenceGroup, str]] = {
    "latossolo": (WRBReferenceGroup.FERRALSOL, "Embrapa SiBCS Latossolo -> WRB Ferralsol (deeply weathered Bw)"),
    "latossolo vermelho": (WRBReferenceGroup.FERRALSOL, "Rhodic Ferralsol (high hematite content)"),
    "latossolo amarelo": (WRBReferenceGroup.FERRALSOL, "Xanthic Ferralsol (goethitic, common in cohesive coastal tablelands/Amazon)"),
    "argissolo": (WRBReferenceGroup.ACRISOL, "Embrapa SiBCS Argissolo -> WRB Acrisol/Lixisol (textural Bt gradient)"),
    "nitossolo": (WRBReferenceGroup.NITISOL, "Embrapa SiBCS Nitossolo -> WRB Nitisol (shiny nutty polyhedral peds)"),
    "cambissolo": (WRBReferenceGroup.CAMBISOL, "Embrapa SiBCS Cambissolo -> WRB Cambisol (incipient Bi)"),
    "neossolo quartzarênico": (WRBReferenceGroup.ARENOSOL, "Embrapa SiBCS Neossolo Quartzarênico -> WRB Arenosol"),
    "neossolo quartzarenico": (WRBReferenceGroup.ARENOSOL, "Embrapa SiBCS Neossolo Quartzarênico -> WRB Arenosol"),
    "neossolo litólico": (WRBReferenceGroup.LEPTOSOL, "Embrapa SiBCS Neossolo Litólico -> WRB Leptosol"),
    "neossolo litolico": (WRBReferenceGroup.LEPTOSOL, "Embrapa SiBCS Neossolo Litólico -> WRB Leptosol"),
    "neossolo flúvico": (WRBReferenceGroup.FLUVISOL, "Embrapa SiBCS Neossolo Flúvico -> WRB Fluvisol"),
    "neossolo fluvico": (WRBReferenceGroup.FLUVISOL, "Embrapa SiBCS Neossolo Flúvico -> WRB Fluvisol"),
    "gleissolo": (WRBReferenceGroup.GLEYSOL, "Embrapa SiBCS Gleissolo -> WRB Gleysol"),
    "vertissolo": (WRBReferenceGroup.VERTISOL, "Embrapa SiBCS Vertissolo -> WRB Vertisol"),
    "chernossolo": (WRBReferenceGroup.PHAEOZEM, "Embrapa SiBCS Chernossolo -> WRB Phaeozem/Chernozem"),
    "planossolo": (WRBReferenceGroup.PLANOSOL, "Embrapa SiBCS Planossolo -> WRB Planosol (abrupt textural change)"),
    "plintossolo": (WRBReferenceGroup.PLINTHOSOL, "Embrapa SiBCS Plintossolo -> WRB Plinthosol"),
    "espodossolo": (WRBReferenceGroup.PODZOL, "Embrapa SiBCS Espodossolo -> WRB Podzol"),
    "organossolo": (WRBReferenceGroup.HISTOSOL, "Embrapa SiBCS Organossolo -> WRB Histosol"),
    "luvissolo": (WRBReferenceGroup.LUVISOL, "Embrapa SiBCS Luvissolo -> WRB Luvisol"),
}

ASC_TO_WRB_MAP: dict[str, tuple[WRBReferenceGroup, str]] = {
    "vertosol": (WRBReferenceGroup.VERTISOL, "Australian Soil Classification Vertosol -> WRB Vertisol"),
    "sodosol": (WRBReferenceGroup.SOLONETZ, "ASC Sodosol (abrupt texture contrast with ESP >= 6%) -> WRB Solonetz"),
    "chromosol": (WRBReferenceGroup.LUVISOL, "ASC Chromosol (non-sodic, non-acidic texture contrast) -> WRB Luvisol/Lixisol"),
    "kurosol": (WRBReferenceGroup.ACRISOL, "ASC Kurosol (strongly acidic pH < 5.5 texture contrast) -> WRB Acrisol/Alisol"),
    "ferrosol": (WRBReferenceGroup.NITISOL, "ASC Ferrosol (high free iron > 5%, structured B2) -> WRB Nitisol/Ferralsol"),
    "kandosol": (WRBReferenceGroup.FERRALSOL, "ASC Kandosol (massive/weakly structured B2) -> WRB Ferralsol/Lixisol"),
    "calcarosol": (WRBReferenceGroup.CALCISOL, "ASC Calcarosol -> WRB Calcisol"),
    "dermosol": (WRBReferenceGroup.CAMBISOL, "ASC Dermosol (structured B2 without texture contrast) -> WRB Cambisol/Phaeozem"),
    "tenosol": (WRBReferenceGroup.ARENOSOL, "ASC Tenosol (weak pedologic development) -> WRB Arenosol/Cambisol"),
    "rudoso": (WRBReferenceGroup.REGOSOL, "ASC Rudosol -> WRB Regosol/Leptosol"),
    "rudosol": (WRBReferenceGroup.REGOSOL, "ASC Rudosol -> WRB Regosol/Leptosol"),
    "podosol": (WRBReferenceGroup.PODZOL, "ASC Podosol -> WRB Podzol"),
    "hydrosol": (WRBReferenceGroup.GLEYSOL, "ASC Hydrosol -> WRB Gleysol/Solonchak"),
    "organosol": (WRBReferenceGroup.HISTOSOL, "ASC Organosol -> WRB Histosol"),
    "anthroposol": (WRBReferenceGroup.ANTHROSOL, "ASC Anthroposol -> WRB Anthrosol/Technosol"),
}


class GeoPoint(BaseModel):
    """WGS84 geographic coordinate point."""

    model_config = ConfigDict(extra="forbid")

    lon: float = Field(..., ge=-180.0, le=180.0, description="Longitude in decimal degrees (WGS84)")
    lat: float = Field(..., ge=-90.0, le=90.0, description="Latitude in decimal degrees (WGS84)")


class FieldBoundary(BaseModel):
    """Canonical field geometry and agro-ecological context."""

    model_config = ConfigDict(extra="forbid")

    field_id: str = Field(..., min_length=1, description="Unique identifier for the parcel or management unit")
    name: str = Field(..., min_length=1, description="Human-readable field name")
    area_ha: float = Field(..., gt=0.0, le=1_000_000.0, description="Geodesic field area in hectares (ha)")
    centroid: GeoPoint = Field(..., description="Field centroid in WGS84")
    polygon_wgs84: list[GeoPoint] = Field(
        ...,
        min_length=4,
        description="Closed exterior ring of WGS84 vertices (first and last point must match)",
    )
    elevation_m: float = Field(default=100.0, ge=-430.0, le=6000.0, description="Mean elevation above sea level (m)")
    slope_pct: float = Field(default=2.0, ge=0.0, le=100.0, description="Mean slope gradient (%)")
    aez_zone: AEZZone = Field(..., description="FAO/IIASA Agro-Ecological Zone macro-class")
    farming_scale: FarmingSystemScale = Field(
        default=FarmingSystemScale.MID_SCALE,
        description="Farming system operational scale archetype",
    )
    country_iso3: str = Field(
        default="UNK",
        min_length=3,
        max_length=3,
        description="ISO 3166-1 alpha-3 country code (e.g., BRA, IND, KEN, AUS, DEU)",
    )

    @field_validator("polygon_wgs84")
    @classmethod
    def _validate_closed_ring(cls, ring: list[GeoPoint]) -> list[GeoPoint]:
        first, last = ring[0], ring[-1]
        if abs(first.lon - last.lon) > 1e-7 or abs(first.lat - last.lat) > 1e-7:
            raise ValueError(
                f"Polygon exterior ring must be closed: first=({first.lon}, {first.lat}) != last=({last.lon}, {last.lat})"
            )
        return ring

    @classmethod
    def infer_aez_from_location(
        cls,
        lat: float,
        mean_annual_precip_mm: float,
        mean_annual_temp_c: float,
        elevation_m: float = 200.0,
    ) -> AEZZone:
        """Deterministic FAO GAEZ macro-zone classifier from latitude, temperature, precipitation, and elevation."""
        abs_lat = abs(lat)
        if abs_lat <= 23.5:
            if elevation_m >= 1500.0 or mean_annual_temp_c < 18.0:
                return AEZZone.TROPICAL_COOL_HIGHLAND
            if mean_annual_precip_mm >= 1500.0:
                return AEZZone.TROPICAL_WARM_HUMID
            if mean_annual_precip_mm >= 800.0:
                return AEZZone.TROPICAL_WARM_SUBHUMID
            return AEZZone.TROPICAL_WARM_SEMIARID
        elif abs_lat <= 38.0:
            if 30.0 <= abs_lat <= 42.0 and 350.0 <= mean_annual_precip_mm <= 900.0:
                return AEZZone.MEDITERRANEAN
            if mean_annual_precip_mm >= 900.0:
                return AEZZone.SUBTROPICAL_HUMID
            return AEZZone.SUBTROPICAL_SEMIARID_ARID
        elif abs_lat <= 58.0:
            if mean_annual_precip_mm >= 650.0:
                return AEZZone.TEMPERATE_OCEANIC_SUBCONTINENTAL
            return AEZZone.TEMPERATE_CONTINENTAL_STEPPE
        else:
            return AEZZone.BOREAL_COLD


class SoilHorizonWRB(BaseModel):
    """Single genetic or depth-increment horizon with mass-balance & physical consistency checks."""

    model_config = ConfigDict(extra="forbid")

    horizon_code: str = Field(..., min_length=1, description="FAO/WRB horizon designation (e.g., Ap, Bo1, Bto, Bt, Bk)")
    top_depth_cm: float = Field(..., ge=0.0, le=500.0, description="Upper depth boundary (cm)")
    bottom_depth_cm: float = Field(..., gt=0.0, le=500.0, description="Lower depth boundary (cm)")
    sand_g_kg: float = Field(..., ge=0.0, le=1000.0, description="Sand fraction (0.05-2.0 mm) in g kg^-1")
    silt_g_kg: float = Field(..., ge=0.0, le=1000.0, description="Silt fraction (0.002-0.05 mm) in g kg^-1")
    clay_g_kg: float = Field(..., ge=0.0, le=1000.0, description="Clay fraction (< 0.002 mm) in g kg^-1")
    coarse_fragments_vol_pct: float = Field(default=0.0, ge=0.0, lt=95.0, description="Gravel/stone volume (%)")
    bulk_density_mg_m3: float = Field(..., ge=0.15, le=2.20, description="Dry bulk density in Mg m^-3 (g cm^-3)")
    soc_g_kg: float = Field(..., ge=0.0, le=580.0, description="Soil organic carbon (SOC) in g kg^-1")
    maom_c_g_kg: float | None = Field(
        default=None,
        ge=0.0,
        le=250.0,
        description="Mineral-associated organic matter carbon (< 53 um) in g kg^-1",
    )
    pom_c_g_kg: float | None = Field(
        default=None,
        ge=0.0,
        le=400.0,
        description="Particulate organic matter carbon (> 53 um) in g kg^-1",
    )
    ph_h2o: float = Field(..., ge=3.0, le=10.5, description="Soil pH in 1:2.5 or 1:5 soil:water suspension")
    cec_cmol_kg: float = Field(..., ge=0.5, le=250.0, description="Cation exchange capacity in cmol(+) kg^-1")
    al_saturation_pct: float = Field(default=0.0, ge=0.0, le=100.0, description="Exchangeable Al3+ saturation of ECEC (%)")
    ec_ds_m: float = Field(default=0.2, ge=0.0, le=100.0, description="Electrical conductivity (ECe) in dS m^-1")
    theta_wp_m3_m3: float = Field(..., gt=0.01, lt=0.65, description="Volumetric water content at wilting point (-1500 kPa)")
    theta_fc_m3_m3: float = Field(..., gt=0.03, lt=0.75, description="Volumetric water content at field capacity (-33 or -10 kPa)")
    theta_sat_m3_m3: float = Field(..., gt=0.15, lt=0.90, description="Volumetric water content at saturation (0 kPa)")
    ksat_mm_hr: float = Field(default=15.0, gt=0.01, le=2000.0, description="Saturated hydraulic conductivity (mm hr^-1)")
    extractable_p_mg_kg: float = Field(default=12.0, ge=0.0, le=1000.0, description="Extractable phosphorus (mg kg^-1)")
    p_extractor: SoilTestExtractor = Field(default=SoilTestExtractor.OLSEN, description="Chemical extractant for P")
    exchangeable_k_mg_kg: float = Field(default=120.0, ge=0.0, le=5000.0, description="Exchangeable potassium (mg kg^-1)")

    @model_validator(mode="after")
    def _validate_physical_and_chemical_laws(self) -> SoilHorizonWRB:
        if self.bottom_depth_cm <= self.top_depth_cm:
            raise ValueError(
                f"Horizon {self.horizon_code}: bottom_depth_cm ({self.bottom_depth_cm}) must exceed top_depth_cm ({self.top_depth_cm})"
            )
        texture_sum = self.sand_g_kg + self.silt_g_kg + self.clay_g_kg
        if abs(texture_sum - 1000.0) > 5.0:
            raise ValueError(
                f"Horizon {self.horizon_code}: fine-earth texture fractions must sum to 1000 g kg^-1 (±5), got {texture_sum:.1f}"
            )
        if not (self.theta_wp_m3_m3 < self.theta_fc_m3_m3 < self.theta_sat_m3_m3):
            raise ValueError(
                f"Horizon {self.horizon_code}: hydraulic invariant violated: "
                f"required theta_wp ({self.theta_wp_m3_m3}) < theta_fc ({self.theta_fc_m3_m3}) < theta_sat ({self.theta_sat_m3_m3})"
            )
        # Check physical porosity ceiling from particle density (~2.65 Mg m^-3 for mineral soils)
        if self.soc_g_kg < 120.0:
            total_porosity = 1.0 - (self.bulk_density_mg_m3 / 2.65)
            if self.theta_sat_m3_m3 > total_porosity + 0.06:
                raise ValueError(
                    f"Horizon {self.horizon_code}: theta_sat ({self.theta_sat_m3_m3:.3f}) exceeds mineral porosity "
                    f"1 - BD/2.65 = {total_porosity:.3f} (+0.06 tolerance) for bulk_density={self.bulk_density_mg_m3} Mg m^-3"
                )
        if self.maom_c_g_kg is not None and self.pom_c_g_kg is not None:
            pool_sum = self.maom_c_g_kg + self.pom_c_g_kg
            if abs(pool_sum - self.soc_g_kg) > max(1.5, 0.10 * self.soc_g_kg):
                raise ValueError(
                    f"Horizon {self.horizon_code}: MAOM-C ({self.maom_c_g_kg}) + POM-C ({self.pom_c_g_kg}) = {pool_sum} "
                    f"deviates >10% from total SOC ({self.soc_g_kg} g kg^-1)"
                )
        return self

    @property
    def thickness_m(self) -> float:
        return (self.bottom_depth_cm - self.top_depth_cm) / 100.0

    @property
    def plant_available_water_mm(self) -> float:
        """Plant available water capacity (PAWC) in mm across the horizon adjusted for coarse fragments."""
        fine_earth_frac = 1.0 - (self.coarse_fragments_vol_pct / 100.0)
        return (self.theta_fc_m3_m3 - self.theta_wp_m3_m3) * self.thickness_m * 1000.0 * fine_earth_frac

    @property
    def hassink_maom_saturation_limit_g_kg(self) -> float:
        """Six et al. (2002) / Hassink (1997) mineral-associated carbon saturation limit based on clay + fine silt (g C kg^-1 soil)."""
        fine_fraction_pct = (self.clay_g_kg + 0.5 * self.silt_g_kg) / 10.0
        # Hassink 1997 equation: C_sat (g kg^-1) = 4.09 + 0.37 * (% clay + fine silt)
        return round(4.09 + 0.37 * fine_fraction_pct, 2)


class SoilProfileWRB(BaseModel):
    """IUSS World Reference Base (WRB) soil profile with conversion adapters from USDA, Brazilian SiBCS, and Australian ASC."""

    model_config = ConfigDict(extra="forbid")

    profile_id: str = Field(..., min_length=1, description="Unique soil profile identifier")
    wrb_reference_group: WRBReferenceGroup = Field(..., description="Primary WRB Reference Soil Group (RSG)")
    principal_qualifiers: list[str] = Field(
        default_factory=list,
        description="WRB principal qualifiers (e.g., ['Rhodic', 'Haplic', 'Acric', 'Lixic'])",
    )
    supplementary_qualifiers: list[str] = Field(
        default_factory=list,
        description="WRB supplementary qualifiers (e.g., ['Clayic', 'Dystric', 'Humic'])",
    )
    source_taxonomy_system: Literal["WRB", "USDA", "SiBCS", "ASC"] = Field(
        default="WRB",
        description="Original soil classification system before WRB harmonization",
    )
    source_taxonomy_label: str | None = Field(
        default=None,
        description="Original regional classification label (e.g., 'Latossolo Vermelho Distrófico', 'Typic Hapludoll', 'Grey Vertosol')",
    )
    data_tier: DataTier = Field(default=DataTier.TIER_1_GLOBAL_GRIDDED, description="Data provenance tier")
    horizons: list[SoilHorizonWRB] = Field(..., min_length=1, description="Ordered soil horizons from surface downward")

    @model_validator(mode="after")
    def _validate_horizon_ordering(self) -> SoilProfileWRB:
        for i in range(1, len(self.horizons)):
            prev = self.horizons[i - 1]
            curr = self.horizons[i]
            if curr.top_depth_cm < prev.bottom_depth_cm - 1e-6:
                raise ValueError(
                    f"Overlapping soil horizons: {prev.horizon_code} ends at {prev.bottom_depth_cm} cm, "
                    f"but {curr.horizon_code} starts at {curr.top_depth_cm} cm"
                )
        return self

    @property
    def total_paw_mm(self) -> float:
        """Total profile plant-available water capacity (mm)."""
        return round(sum(h.plant_available_water_mm for h in self.horizons), 2)

    @property
    def formatted_wrb_name(self) -> str:
        prefix = " ".join(self.principal_qualifiers)
        base = f"{prefix} {self.wrb_reference_group.value}".strip()
        if self.supplementary_qualifiers:
            supp = ", ".join(self.supplementary_qualifiers)
            return f"{base} ({supp})"
        return base

    @classmethod
    def translate_taxonomy_to_wrb(
        cls,
        system: Literal["USDA", "SiBCS", "ASC", "WRB"],
        taxon_label: str,
        subsoil_al_sat_pct: float = 0.0,
        subsoil_cec_clay_cmol_kg: float = 25.0,
    ) -> tuple[WRBReferenceGroup, list[str], str]:
        """Translate USDA Soil Taxonomy, Brazilian SiBCS, or Australian ASC labels into WRB Reference Group + qualifiers."""
        norm = taxon_label.strip().lower()
        qualifiers: list[str] = []

        if system == "WRB":
            for rsg in WRBReferenceGroup:
                if rsg.value.lower() in norm:
                    return rsg, qualifiers, f"Direct WRB match for '{taxon_label}'"
            raise ValueError(f"Could not match WRB Reference Soil Group in '{taxon_label}'")

        if system == "USDA":
            # Check exact or substring matches against USDA orders/suborders
            matched: tuple[WRBReferenceGroup, str] | None = None
            for key, val in USDA_TO_WRB_MAP.items():
                if key in norm:
                    matched = val
                    break
            if matched is None:
                raise ValueError(f"Unrecognized USDA taxon '{taxon_label}'. Expected an order/suborder like Oxisol, Mollisol, Ultisol, Alfisol, Vertisol.")
            rsg, note = matched
            # Refine Ultisol vs Alisol or Alfisol vs Lixisol based on clay activity (CEC_clay >= 24 cmol(+)/kg clay)
            if rsg == WRBReferenceGroup.ACRISOL and subsoil_cec_clay_cmol_kg >= 24.0:
                rsg = WRBReferenceGroup.ALISOL
                note = "USDA Ultisol with high-activity clay (CEC_clay >= 24) -> WRB Alisol"
            elif rsg == WRBReferenceGroup.LUVISOL and subsoil_cec_clay_cmol_kg < 24.0:
                rsg = WRBReferenceGroup.LIXISOL
                note = "USDA Alfisol with low-activity clay (CEC_clay < 24) -> WRB Lixisol"
            if "rhod" in norm:
                qualifiers.append("Rhodic")
            if "xanth" in norm:
                qualifiers.append("Xanthic")
            if "typic" in norm or not qualifiers:
                qualifiers.append("Haplic")
            return rsg, qualifiers, note

        if system == "SiBCS":
            matched = None
            # Sort keys by length descending so specific terms ("latossolo vermelho") match before "latossolo"
            for key in sorted(SIBCS_TO_WRB_MAP.keys(), key=len, reverse=True):
                if key in norm:
                    matched = SIBCS_TO_WRB_MAP[key]
                    break
            if matched is None:
                raise ValueError(f"Unrecognized Brazilian SiBCS class '{taxon_label}'.")
            rsg, note = matched
            if "vermelho" in norm:
                qualifiers.append("Rhodic")
            elif "amarelo" in norm:
                qualifiers.append("Xanthic")
            else:
                qualifiers.append("Haplic")
            if "distrófico" in norm or "distrofico" in norm or subsoil_al_sat_pct >= 50.0:
                qualifiers.append("Dystric")
            if "eutrófico" in norm or "eutrofico" in norm:
                qualifiers.append("Eutric")
            if "állico" in norm or "alico" in norm or "alumínico" in norm:
                qualifiers.append("Alumic")
            return rsg, qualifiers, note

        if system == "ASC":
            matched = None
            for key in sorted(ASC_TO_WRB_MAP.keys(), key=len, reverse=True):
                if key in norm:
                    matched = ASC_TO_WRB_MAP[key]
                    break
            if matched is None:
                raise ValueError(f"Unrecognized Australian Soil Classification (ASC) order '{taxon_label}'.")
            rsg, note = matched
            if "red" in norm:
                qualifiers.append("Chromic")
            elif "black" in norm:
                qualifiers.append("Pellic")
            elif "grey" in norm or "gray" in norm:
                qualifiers.append("Gleyic")
            elif "yellow" in norm:
                qualifiers.append("Xanthic")
            else:
                qualifiers.append("Haplic")
            return rsg, qualifiers, note

        raise ValueError(f"Unsupported taxonomy system: {system}")


class CropCycle(BaseModel):
    """Mechanistic crop cycle and cultivar thermal/ecophysiological parameterization (SI units only)."""

    model_config = ConfigDict(extra="forbid")

    crop_id: str = Field(..., min_length=1, description="Unique crop cycle ID")
    species_common: str = Field(..., min_length=2, description="Crop common name (e.g., 'maize', 'wheat', 'soybean', 'paddy_rice', 'cassava')")
    species_scientific: str = Field(..., min_length=3, description="Latin binomial (e.g., 'Zea mays', 'Triticum aestivum', 'Glycine max', 'Oryza sativa')")
    photosynthetic_pathway: Literal["C3", "C4", "CAM"] = Field(..., description="Photosynthetic carbon fixation pathway")
    cultivar_name: str = Field(default="Generic_Medium_Maturity", description="Cultivar or hybrid identifier")
    sowing_date: date = Field(..., description="Sowing or transplanting date (ISO 8601)")
    expected_harvest_date: date = Field(..., description="Target physiological maturity / harvest date")
    plant_density_m2: float = Field(..., gt=0.05, le=1200.0, description="Established plant population density (plants m^-2)")
    row_spacing_m: float = Field(default=0.50, gt=0.05, le=10.0, description="Inter-row spacing (m)")
    t_base_c: float = Field(..., ge=-5.0, le=20.0, description="Cardinal base temperature T_min for Wang-Engel development (degC)")
    t_opt_c: float = Field(..., gt=10.0, le=40.0, description="Cardinal optimum temperature T_opt for Wang-Engel development (degC)")
    t_max_c: float = Field(..., gt=20.0, le=52.0, description="Cardinal ceiling temperature T_max for Wang-Engel development (degC)")
    target_thermal_days_to_maturity: float = Field(
        default=110.0,
        gt=20.0,
        le=700.0,
        description="Cumulative physiological thermal days (at T_opt) required to reach maturity (BBCH 89)",
    )
    rue_g_mj_par: float = Field(
        ...,
        gt=0.5,
        le=5.5,
        description="Potential radiation use efficiency (g above-ground dry matter MJ^-1 intercepted PAR)",
    )
    extinction_coeff_k: float = Field(default=0.65, gt=0.20, le=1.20, description="Monsi-Saeki canopy light extinction coefficient k")
    harvest_index_potential: float = Field(..., gt=0.05, le=0.85, description="Unstressed harvest index (HI)")
    water_Limited_yield_potential_kg_ha: float = Field(
        ...,
        gt=100.0,
        le=35000.0,
        description="Water-limited or irrigated yield ceiling Yw/Yp in kg ha^-1 (dry standard moisture)",
    )

    @model_validator(mode="after")
    def _validate_cardinal_temperatures_and_dates(self) -> CropCycle:
        if not (self.t_base_c < self.t_opt_c < self.t_max_c):
            raise ValueError(
                f"Cardinal temperatures must satisfy T_base ({self.t_base_c}) < T_opt ({self.t_opt_c}) < T_max ({self.t_max_c}) degC"
            )
        if self.expected_harvest_date <= self.sowing_date:
            raise ValueError(
                f"expected_harvest_date ({self.expected_harvest_date}) must be after sowing_date ({self.sowing_date})"
            )
        # Validate RUE bounds by photosynthetic pathway
        if self.photosynthetic_pathway == "C3" and self.rue_g_mj_par > 3.8:
            raise ValueError(
                f"C3 crop RUE ({self.rue_g_mj_par} g MJ^-1 PAR) exceeds biophysical C3 ceiling (3.8 g MJ^-1 PAR)."
            )
        if self.photosynthetic_pathway == "C4" and self.rue_g_mj_par > 5.2:
            raise ValueError(
                f"C4 crop RUE ({self.rue_g_mj_par} g MJ^-1 PAR) exceeds biophysical C4 ceiling (5.2 g MJ^-1 PAR)."
            )
        return self


class MachineryTelemetry(BaseModel):
    """ISO 11783 (ISOBUS) / TaskData harmonized telemetry and variable-rate application record (SI units)."""

    model_config = ConfigDict(extra="forbid")

    task_id: str = Field(..., min_length=1, description="ISO 11783 Task ID (e.g., 'TSK-2026-0042')")
    machine_id: str = Field(..., min_length=1, description="Tractor or self-propelled machine identifier")
    operation_type: Literal["seeding", "fertilizer_vra", "spraying_vra", "harvest_yield", "tillage"] = Field(
        ..., description="Field operation category"
    )
    timestamp_utc: datetime = Field(..., description="Telemetry record timestamp (UTC)")
    position: GeoPoint = Field(..., description="GNSS RTK/DGPS position in WGS84")
    working_width_m: float = Field(..., gt=0.2, le=60.0, description="Active implement working width (m)")
    ground_speed_m_s: float = Field(..., ge=0.0, le=12.0, description="Implement ground speed (m s^-1)")
    fuel_rate_l_hr: float = Field(default=18.0, ge=0.0, le=250.0, description="Engine fuel consumption rate (L hr^-1)")
    wheel_slip_pct: float = Field(default=5.0, ge=0.0, le=100.0, description="Tractive wheel slip (%)")
    target_rate_kg_ha: float | None = Field(
        default=None, ge=0.0, le=50000.0, description="Prescription target solid rate (kg ha^-1)"
    )
    actual_rate_kg_ha: float | None = Field(
        default=None, ge=0.0, le=50000.0, description="As-applied or harvested solid mass rate (kg ha^-1)"
    )
    target_liquid_rate_l_ha: float | None = Field(
        default=None, ge=0.0, le=5000.0, description="Prescription target liquid spray rate (L ha^-1)"
    )
    actual_liquid_rate_l_ha: float | None = Field(
        default=None, ge=0.0, le=5000.0, description="As-applied liquid spray rate (L ha^-1)"
    )
    nozzle_pressure_kpa: float | None = Field(
        default=None, ge=50.0, le=1200.0, description="Sprayer boom pressure in kPa"
    )
    grain_moisture_pct: float | None = Field(
        default=None, ge=4.0, le=45.0, description="Instantaneous capacitive grain moisture sensor reading (%)"
    )
    isobus_ddi_codes: dict[str, float] = Field(
        default_factory=dict,
        description="ISO 11783-11 Data Dictionary Identifiers (DDI hex/int string -> SI value)",
    )

    @property
    def field_capacity_Theoretical_ha_hr(self) -> float:
        """Theoretical effective area coverage rate (ha hr^-1) = width (m) * speed (m/s) * 3600 / 10000."""
        return round((self.working_width_m * self.ground_speed_m_s * 3600.0) / 10000.0, 4)
