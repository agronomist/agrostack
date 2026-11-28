"""agrostack_core: Globally calibrated SI unit enforcement, WRB soil schemas, AEZ/Tier DAG routing, and mechanistic guardrails."""

__version__ = "0.2.0"

from agrostack_core.units import (
    ElementalK_KgHa,
    ElementalN_KgHa,
    ElementalP_KgHa,
    ExplainedMetric,
    NH4OAcK_MgKg,
    OlsenP_MgKg,
    SIConverter,
    SoilTestExtractor,
    UnitViolationError,
    assert_si_compliance,
)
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
from agrostack_core.dag_router import (
    AgroDAGRouter,
    ExecutionNode,
    RoutingDecision,
    SkillDomain,
)
from agrostack_core.eval_runner import (
    EvalReport,
    EvalRunner,
    GuardrailResult,
)
from agrostack_core.cordoba_mz import (
    ClusterValidityIndices,
    CordobaMZDelineationResult,
    CordobaZoneSummary,
    delineate_cordoba_management_zones,
    fuzzy_c_means_clustering,
    multispati_pca,
)
from agrostack_core.decision_log import (
    AgroDecisionLogger,
)
from agrostack_core.tailgate_explainer import (
    MetaphorExplanation,
    PracticalFieldDosing,
    TailgateExplainer,
    compute_practical_fertilizer_dosing,
)
from agrostack_core.sadras_ecophys import (
    AllometricNNICoLimitationResult,
    BoundaryLineWUEResult,
    CriticalPeriodSinkSourceResult,
    PhenotypicPlasticityCrossoverResult,
    compute_allometric_nni_and_colimitation,
    compute_canopy_aerodynamic_decoupling_omega,
    compute_critical_period_grain_number_and_haying_off,
    compute_sadras_angus_boundary_wue,
    evaluate_phenotypic_plasticity_and_crossover,
)

__all__ = [
    "__version__",
    "ElementalK_KgHa",
    "ElementalN_KgHa",
    "ElementalP_KgHa",
    "ExplainedMetric",
    "NH4OAcK_MgKg",
    "OlsenP_MgKg",
    "SIConverter",
    "SoilTestExtractor",
    "UnitViolationError",
    "assert_si_compliance",
    "AEZZone",
    "CropCycle",
    "DataTier",
    "FarmingSystemScale",
    "FieldBoundary",
    "GeoPoint",
    "MachineryTelemetry",
    "SoilHorizonWRB",
    "SoilProfileWRB",
    "WRBReferenceGroup",
    "AgroDAGRouter",
    "ExecutionNode",
    "RoutingDecision",
    "SkillDomain",
    "EvalReport",
    "EvalRunner",
    "GuardrailResult",
    "ClusterValidityIndices",
    "CordobaMZDelineationResult",
    "CordobaZoneSummary",
    "delineate_cordoba_management_zones",
    "fuzzy_c_means_clustering",
    "multispati_pca",
    "AgroDecisionLogger",
    "MetaphorExplanation",
    "PracticalFieldDosing",
    "TailgateExplainer",
    "compute_practical_fertilizer_dosing",
    "AllometricNNICoLimitationResult",
    "BoundaryLineWUEResult",
    "CriticalPeriodSinkSourceResult",
    "PhenotypicPlasticityCrossoverResult",
    "compute_allometric_nni_and_colimitation",
    "compute_canopy_aerodynamic_decoupling_omega",
    "compute_critical_period_grain_number_and_haying_off",
    "compute_sadras_angus_boundary_wue",
    "evaluate_phenotypic_plasticity_and_crossover",
]


