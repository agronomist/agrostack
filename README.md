# `agrostack` — Globally Calibrated Agentic Skill Suite for Precision & Smallholder Agriculture

`agrostack` is an open-source, modular, stage-gated agentic skill suite and mechanistic evaluation engine modeled after [`pstack`](https://github.com/cursor/plugins/tree/main/pstack) (by poteto), designed exclusively for **global agriculture**.

Unlike US-centric agronomy wrappers that assume imperial units (`bu/ac`, `lbs/ac`, `inches`, `°F`, `psi`), USDA-only soil classifications, or linear Growing Degree Days (GDD), `agrostack` enforces four non-negotiable global pillars at every stage gate:

1. **Strict SI Agronomy Units & Branded Types (`GATE-0`)**:
   - Mass / Yield / Fertilizer Application: $\text{kg ha}^{-1}$ (with deterministic adapters from $\text{bu ac}^{-1}$, Brazilian $60\text{-kg sacas ha}^{-1}$ and $\text{alqueires}$, Chinese $\text{jin mu}^{-1}$, and European/South Asian $\text{quintals ha}^{-1}$, plus stoichiometric $\text{P}_2\text{O}_5 \leftrightarrow \text{P}$ and $\text{K}_2\text{O} \leftrightarrow \text{K}$ conversions).
   - Soil Chemical Extractant Harmonization (`OlsenP_MgKg`, `NH4OAcK_MgKg`): Pedotransfer regressions harmonizing **Olsen**, **Bray-1**, **Bray-2**, **Mehlich-1**, **Mehlich-3**, **Resin-IAC** (Brazil), **Colwell + PBI** (Australia), **CAL** (Central Europe), and **1 M $\text{NH}_4\text{OAc}$**.
   - Water / Radiation / Temperature / Pressure: $\text{mm}$, $\text{MJ m}^{-2}$, $^\circ\text{C}$, $\text{kPa}$.
2. **IUSS World Reference Base (WRB 2022) Soil Taxonomy (`GATE-1`)**:
   - Native support for all 32 WRB Reference Soil Groups (`Ferralsol`, `Vertisol`, `Chernozem`, `Phaeozem`, `Acrisol`, `Lixisol`, `Luvisol`, `Andosol`, `Arenosol`, `Solonetz`, `Calcisol`, etc.) with automated cross-taxonomy translators from **USDA Soil Taxonomy**, **Brazilian Embrapa SiBCS** (*Latossolo*, *Argissolo*, *Nitossolo*, etc.), and **Australian Soil Classification (ASC)** (*Vertosol*, *Sodosol*, *Kurosol*, *Ferrosol*, *Kandosol*, etc.).
3. **FAO Agro-Ecological Zone (AEZ) & Data-Tier DAG Routing (`GATE-2` & `GATE-3`)**:
   - Dynamically routes across **Tier 1 Global Gridded Priors** (SoilGrids 250m, ERA5-Land, CHIRPS, Sentinel-1/2 with $1.85\times$ uncertainty inflation), **Tier 2 Regional Hybrid** ($1.35\times$), and **Tier 3 Local Lab/Sensor Calibrated** ($1.00\times$) across **Smallholder** ($<5\text{ ha}$), **Mid-Scale** ($5\text{--}200\text{ ha}$), and **Broadacre** ($>200\text{ ha}$) farming systems.
4. **Tailgate Farm Metaphors & 5-Minute Boot-Leather Verification (`07-tailgate-advisor`)**:
   - Modeled after `pstack`'s `/bro` and `/teach`, translates every mechanistic output and active biophysical limiter (`ExplainedMetric`) into plain-spoken farm metaphors, 5-minute zero-cost physical checks (e.g., the 3-mm Casagrande hand thread test for soil trafficability), and stoichiometric commercial fertilizer bag ($50\text{-kg bags ha}^{-1}$) + smallholder row ($\text{g per } 10\text{-m row}$) guides.

---

## Repository Architecture

```text
agrostack/
├── README.md                          # Architecture overview, global calibration philosophy, quickstart
├── pyproject.toml                     # Shared dependencies (pydantic, xarray, rasterio, scipy, pytest, pyyaml)
├── agrostack_core/
│   ├── __init__.py
│   ├── units.py                       # Strict SI unit enforcement, Branded SI Types, ExplainedMetric & extractant registry
│   ├── schemas.py                     # Pydantic v2 domain models (FieldBoundary, SoilProfileWRB, MachineryTelemetry, CropCycle)
│   ├── cordoba_mz.py                  # Córdoba et al. (2013/2016) MULTISPATI-PCA + Fuzzy c-Means management zone delineation
│   ├── decision_log.py                # Append-only TSV audit trail logger (/show-me-your-work)
│   ├── tailgate_explainer.py          # Farm-metaphor translator, boot-leather checks & 50-kg bag / 10-m row dosing engine
│   ├── dag_router.py                  # Dynamic workflow router based on data tier (Tier 1 Global Gridded vs Tier 3 Local Lab/Sensor)
│   └── eval_runner.py                 # Automated mechanistic, spatial & adversarial (--interrogate) guardrail runner
├── .agent/skills/                     # Primary Agent Skills suite (mirrored via symlinks in .claude/skills/)
│   ├── 00-agro-router/                # Master orchestrator, worker.md contract & /correct structural rule table
│   ├── 01-crop-physiology-ecophys/    # Thermal time (Wang-Engel), PROSAIL radiative transfer, VPD/stomatal hydraulics, GxExM
│   ├── 02-soil-biogeochem-nutrition/  # MAOM vs POM carbon saturation (Hassink), RothC 5-pool kinetics, QUEFTS stoichiometry
│   ├── 03-remote-sensing-geospatial/  # Multi-sensor fusion (Sentinel-1/2, LST/SWC), Córdoba MULTISPATI-PCA zones, EnKF assimilation
│   ├── 04-equipment-telemetry-vra/    # ISOXML / ISO 11783 (ISOBUS) parsing, yield monitor cleaning, VRA maps, ISO 10625 nozzles
│   ├── 05-field-ops-logistics/        # Machinery routing (CVRP), workability windows (Atterberg plastic limit), Q10 cold-chain
│   ├── 06-on-farm-experiments-evals/  # Spatially balanced mirror strip-trials (OFE), Moran's I, ordinary kriging, Bayesian ROI
│   └── 07-tailgate-advisor/           # Plain-language farm metaphors, 5-minute boot-leather checks & practical bag/row dosing
├── .claude/skills/                    # Cross-tool symlinks to .agent/skills/ for Claude Code & Cursor portability
└── tests/
    └── test_agrostack.py              # End-to-end unit, mechanistic, spatial, and architectural verification suite
```

---

## Stage-Gated Skill DAG

```mermaid
flowchart TD
    U["User Query / Telemetry / Lab Report"] --> R["00-agro-router<br/>SI Harmonization + WRB Translation + AEZ/Tier DAG"]
    R --> S1["01-crop-physiology-ecophys<br/>Wang-Engel Thermal Time + PROSAIL + Medlyn VPD + GxExM Yw"]
    R --> S2["02-soil-biogeochem-nutrition<br/>MAOM/POM Hassink Saturation + RothC 5-Pool + QUEFTS NPK"]
    S1 --> S3["03-remote-sensing-geospatial<br/>Sentinel-1/2 + Córdoba MULTISPATI-PCA Fuzzy c-Means + EnKF"]
    S2 --> S4["04-equipment-telemetry-vra<br/>Yield Monitor Cleaning + ISO 11783 TASKDATA.XML + ISO 10625 Nozzles"]
    S3 --> S4
    S2 --> S5["05-field-ops-logistics<br/>Atterberg Plastic Limit Trafficability + Capacitated VRP + Q10 Cold-Chain"]
    S3 --> S5
    S4 --> S6["06-on-farm-experiments-evals<br/>Spatially Balanced Strip Trials + Moran's I + Ordinary Kriging + Bayesian ROI"]
    S1 & S2 & S3 & S4 & S5 & S6 --> S7["07-tailgate-advisor<br/>Plain-Language Farm Metaphors + 5-Min Boot-Leather Checks + Bag/Row Dosing"]
    S1 & S2 & S3 & S4 & S5 & S6 & S7 --> E["agrostack_core.eval_runner<br/>Mechanistic Guardrails + Adversarial Interrogation"]
```

---

## Quickstart (with `uv`)

```bash
# 1. Run the automated test & mechanistic guardrail suite
uv run pytest

# 2. Run the repository architecture audit & adversarial stress-tester (--interrogate)
uv run python3 -m agrostack_core.eval_runner --repo-root . --interrogate

# 3. Generate a plain-language Tailgate Field Brief with farm metaphors & 5-minute boot-leather checks
uv run python3 .agent/skills/07-tailgate-advisor/scripts/tailgate_brief.py --markdown

# 4. Compile a stage-gated DAG for a Brazilian Cerrado Latossolo (Rhodic Dystric Ferralsol)
uv run python3 .agent/skills/00-agro-router/scripts/triage_and_route.py \
  --query "Optimize QUEFTS NPK and variable-rate application with Sentinel-1 SAR EnKF assimilation" \
  --lat -12.54 --lon -55.72 --area-ha 450 \
  --soil-system SiBCS --soil-label "Latossolo Vermelho Distrófico" \
  --p-mg-kg 11.5 --p-extractor Mehlich-1 --local-lab --in-situ

# 5. Run individual domain skill lever scripts
uv run python3 .agent/skills/01-crop-physiology-ecophys/scripts/ecophys_engine.py --pathway C4 --rue 4.1
uv run python3 .agent/skills/02-soil-biogeochem-nutrition/scripts/soil_biogeochem_engine.py --crop maize --target-yield 9500
uv run python3 .agent/skills/03-remote-sensing-geospatial/scripts/eo_fusion_enkf.py --cloud-fraction 0.85
uv run python3 .agent/skills/04-equipment-telemetry-vra/scripts/isobus_vra_engine.py --urea-rate-kg-ha 220
uv run python3 .agent/skills/05-field-ops-logistics/scripts/field_ops_scheduler.py --theta-vol 0.24 --wrb-group Ferralsol
uv run python3 .agent/skills/06-on-farm-experiments-evals/scripts/ofe_spatial_eval.py --replicates 6
```
