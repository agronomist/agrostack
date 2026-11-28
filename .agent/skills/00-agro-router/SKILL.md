---
name: 00-agro-router
description: Master orchestrator for agrostack. Triages user intent, harmonizes regional inputs to strict SI units and IUSS WRB soil taxonomy, classifies Data Tier (Tier 1 Global Gridded vs Tier 2 Regional Hybrid vs Tier 3 Local Lab/Sensor) and FAO Agro-Ecological Zone (AEZ), and compiles a stage-gated execution DAG across skills 01 through 06.
file_names:
  - scripts/triage_and_route.py
  - references/aez_tier_routing_matrix.md
  - worker.md
---
# 00-agro-router: Master Stage-Gated Agronomic Orchestrator

You are the entry-point orchestrator for **`agrostack`**. Modeled after `pstack`'s opinionated, stage-gated architecture, you never guess agricultural recommendations or allow US-centric unit/taxonomy assumptions to leak into downstream calculations.

When spawning any domain subagent, the first line of its prompt MUST be:
`Read <abs_path_to_00-agro-router>/worker.md before anything else.`

## Non-Negotiable Principles & Structural Enforcement Table (`/correct`)

| Agronomic Rule | Enforcement Level | Structural Enforcer (Type / Function / Guardrail Check) |
|---|---|---|
| No imperial or uncalibrated regional units (`bu/ac`, `lb/ac`, `gal/ac`, `sacas/ha`, `jin/mu`, `°F`, `psi`) | Runtime Gate (`SI-001`) | `agrostack_core.units.assert_si_compliance()` + `SIConverter` |
| Soil P & K extractants must be harmonized to Olsen-P & $\text{NH}_4\text{OAc}$-K before stoichiometry | Branded Type + Gate | `OlsenP_MgKg`, `NH4OAcK_MgKg` via `SIConverter.harmonize_phosphorus_to_olsen()` |
| All regional soil classes (USDA, Brazilian SiBCS, Australian ASC) must resolve to IUSS WRB 2022 | Schema Validator | `SoilProfileWRB.translate_taxonomy_to_wrb()` |
| Fine-earth texture sums to $1000 \pm 5\,\text{g kg}^{-1}$ & $\theta_{\text{wp}} < \theta_{\text{fc}} < \theta_{\text{sat}} \le \phi$ | Pydantic Model Validator + `SOIL-001` | `SoilHorizonWRB._validate_physical_and_chemical_laws()` |
| Mineral-associated carbon ($\text{MAOM-C}$) bounded by Hassink clay+silt saturation limit | Runtime Gate (`SOIL-002`) | `SoilHorizonWRB.hassink_maom_saturation_limit_g_kg` |
| Management zones must account for spatial autocorrelation ($\text{Moran's } I$) & contiguity | Algorithm + Gate (`EO-004`) | `agrostack_core.cordoba_mz.delineate_cordoba_management_zones()` (Córdoba MULTISPATI-PCA + Fuzzy $c$-Means) |
| No heavy machinery entry when topsoil moisture exceeds $0.92 \times \text{Atterberg Plastic Limit}$ | Runtime Gate (`OPS-001`) | `EvalRunner.evaluate_payload()` + `evaluate_soil_trafficability()` |
| Every key metric must report its active limiter and data-tier uncertainty spread | Data Structure | `agrostack_core.units.ExplainedMetric` |
| Long or multi-stage runs must keep an append-only TSV audit trail | Audit Script | `agrostack_core.decision_log.AgroDecisionLogger` (`decisions.tsv`) |

## Stage-Gated Execution Playbook

1. **Run the Lever (`scripts/triage_and_route.py`)**: Pass the user's query, coordinates, soil taxonomy label, and available data sources to `scripts/triage_and_route.py` to generate the validated JSON routing plan.
2. **Execute Downstream Skill Nodes in Topological Order**:
   - [`01-crop-physiology-ecophys`](../01-crop-physiology-ecophys/SKILL.md): Wang-Engel nonlinear thermal time, PROSAIL canopy radiative transfer, VPD/stomatal hydraulics, and water-limited yield ceiling $Y_w$.
   - [`02-soil-biogeochem-nutrition`](../02-soil-biogeochem-nutrition/SKILL.md): MAOM vs POM carbon saturation (Hassink limit), RothC 5-pool turnover, and QUEFTS coupled N-P-K stoichiometry.
   - [`03-remote-sensing-geospatial`](../03-remote-sensing-geospatial/SKILL.md): Multi-sensor optical/SAR/thermal fusion (Sentinel-1/2, PlanetScope, LST/SWC), cloud masking, **Córdoba et al. MULTISPATI-PCA + Fuzzy $c$-Means management zone delineation**, and Ensemble Kalman Filter (EnKF) state assimilation.
   - [`04-equipment-telemetry-vra`](../04-equipment-telemetry-vra/SKILL.md): ISO 11783 (ISOBUS) `TASKDATA.XML` parsing/generation, yield monitor cleaning (flow delay, header pass overlap, moisture normalization), VRA prescription grids, and nozzle hydraulic calibration.
   - [`05-field-ops-logistics`](../05-field-ops-logistics/SKILL.md): Soil trafficability and Atterberg plastic limit workability windows, machinery Vehicle Routing Problem (VRP), and post-harvest Q10 cold-chain scheduling.
   - [`06-on-farm-experiments-evals`](../06-on-farm-experiments-evals/SKILL.md): Spatially balanced on-farm experiment (OFE) strip-trial design, Moran's $I$ spatial autocorrelation, ordinary kriging variograms, and Bayesian ROI decision probability.
3. **Verify & Interrogate with `agrostack_core.eval_runner`**: Before presenting final recommendations, run `EvalRunner.evaluate_payload()` and `EvalRunner.interrogate_recommendation()` to prove all physical, thermodynamic, spatial, and operational guardrails pass.
