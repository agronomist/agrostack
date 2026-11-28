# `agrostack` — Globally Calibrated Pure-Markdown Agentic Skill Suite for Agriculture

`agrostack` is an open-source, modular, stage-gated **100% pure-Markdown agentic skill suite** modeled after [`pstack`](https://github.com/cursor/plugins/tree/main/pstack) (by poteto), designed exclusively for **global agriculture** across Claude Code (`.claude/skills/`), Cursor, and Agent Skills-compatible environments (`.agent/skills/`).

Zero Python packages or virtual environments are required—**the LLM agent is the execution engine**, equipped directly in its context window with mechanistic equations, pedotransfer lookup tables, stage-gate guardrails, adversarial environmental stress tests, and plain-language farm metaphors.

---

## Five Non-Negotiable Global Pillars

1. **Strict SI Agronomy Units & Soil Extractant Harmonization (`GATE-0`)**:
   - Mass / Yield / Application Rates: $\text{kg ha}^{-1}$ (with exact conversion tables from $\text{bu ac}^{-1}$, Brazilian $60\text{-kg sacas ha}^{-1}$ & $\text{alqueires}$, Chinese $\text{jin mu}^{-1}$, and $\text{quintals ha}^{-1}$, plus stoichiometric $\text{P}_2\text{O}_5 \leftrightarrow \text{P}$ and $\text{K}_2\text{O} \leftrightarrow \text{K}$).
   - Soil Chemical Extractant Pedotransfer Regressions: Harmonizes **Mehlich-1**, **Mehlich-3**, **Bray-1**, **Bray-2**, **Resin-IAC** (Brazil), **Colwell + PBI** (Australia), and **CAL** (Central Europe) into canonical **Olsen-P ($\text{mg kg}^{-1}$)** and **1 M $\text{NH}_4\text{OAc}$-K ($\text{mg kg}^{-1}$)**.
   - Water / Radiation / Temperature / Pressure: $\text{mm}$, $\text{MJ m}^{-2}\text{ d}^{-1}$, $^\circ\text{C}$, $\text{kPa}$.
2. **IUSS World Reference Base (WRB 2022) Soil Taxonomy (`GATE-1`)**:
   - Native support for all 32 WRB Reference Soil Groups (`Ferralsol`, `Vertisol`, `Chernozem`, `Phaeozem`, `Acrisol`, `Lixisol`, `Luvisol`, `Nitisol`, `Andosol`, `Arenosol`, `Solonetz`, `Calcisol`, etc.) with cross-taxonomy adapters from **USDA Soil Taxonomy**, **Brazilian Embrapa SiBCS** (*Latossolo*, *Argissolo*, *Nitossolo*, etc.), and **Australian Soil Classification (ASC)** (*Vertosol*, *Sodosol*, *Kurosol*, *Ferrosol*, *Kandosol*, etc.).
3. **Victor Sadras & Gustavo Slafer Ecophysiology Synthesis (`01` & `02` & `06`)**:
   - **Gustavo Slafer's Independent Pre-Anthesis Phasic Partitioning**: Separates $\text{Em--TS}$ (Vegetative / Spikelet Initiation) from $\text{TS--An}$ (Terminal Spikelet to Anthesis / Stem Elongation & Floret Survival) under independent Photoperiod ($Ppd\text{-}1$) and Vernalization ($Vrn\text{-}1$) control.
   - **Fischer–Slafer Grain Number Identity & Floret Survival**: $GN = \text{SDW}_a \times \text{FE}$ (Spike Dry Weight at Anthesis $\times$ Fruiting Efficiency), modeling floret primordia overproduction ($8\text{--}11\text{ florets/spikelet}$) vs. late stem-elongation abortion and **GS30/GS31 Floret-Rescue Phasic N Split ($60\%$ of N at GS31)**.
   - **Constitutive Distal (F3/F4) Carpel/Ovary Size vs. Post-Anthesis Sink Limitation**: Models pre-anthesis booting carpel temperature sensitivity (Calderini, Savin & Slafer 1999), smaller constitutive ovary size of rescued distal F3/F4 florets, and stem Water-Soluble Carbohydrate ($\text{WSC}$) buffering (Borrás, Slafer & Otegui 2004).
   - **Victor Sadras's Water–Nitrogen Co-Limitation ($C_{\text{WN}} = 1 - |S_W - S_N|$) & Allometric $\text{NNI}$ ($\%N_c = a W^{-b}$)**: Replaces Liebig's single-limiting barrel stave with resource co-limitation and N-driven canopy shading ($15\text{--}22\text{ mm}$ bare-soil evaporation savings).
   - **French & Schultz / Sadras & Angus Boundary-Line $WUE_b$, Post-Anthesis Haying-Off & Phenotypic Plasticity Crossover ($Y_{\text{crossover}}$)**: Benchmarks yield against $Y_{w,b} = TE_{\text{VPD}} \times (W - E_{\text{loss}})$, triggers `Attack the Premise` when $Y_a < 0.70 \, Y_{w,b}$, flags post-anthesis haying-off ($f_{\text{post}} < 0.25$), and maps the Finlay–Wilkinson plasticity slope ($b$) and environmental crossover yield ($Y_{\text{crossover}}$) across management zones.
4. **Córdoba et al. (2013/2016) Spatial Management Zone Delineation (`03`)**:
   - Replaces fragmented pixel quantiles with **MULTISPATI-PCA** ($\text{Variance} \times \text{Moran's } I$), **Fuzzy $c$-Means** validated by **Fuzziness Performance Index ($\text{FPI}$)** and **Normalized Classification Entropy ($\text{NCE}$)**, and $3 \times 3$ Queen-contiguity modal smoothing.
5. **Tailgate Farm Metaphors, Practical Bag/Row Dosing & 5-Minute Boot-Leather Checks (`07`)**:
   - Modeled after `pstack`'s `/bro` and `/teach`, translates every mechanism into vivid farm metaphors (*Two Horses Pulling One Plow*, *Building Baby Cribs in the Ear*, *The Egg-Carton Slot Size*, *Potter's Clay vs. Crumbling Cake*), **5-minute zero-cost physical checks** (the **Pocket-Knife GS31 Stem-Split Check**, the **3-mm Hand Thread Test**, the **Clear-Jar Slake Test**), and commercial **$50\text{-kg bag ha}^{-1}$ + smallholder $\text{g per } 10\text{-m row}$** dosing guides.

---

## Pure-Markdown Repository Structure

```text
agrostack/
├── README.md
├── .agent/skills/                     # Primary Agent Skills suite
│   ├── 00-agro-router/                # Master orchestrator, worker.md contract, SI/WRB adapters & /interrogate playbook
│   │   ├── SKILL.md
│   │   ├── worker.md
│   │   ├── playbooks/
│   │   │   └── adversarial-interrogation.md
│   │   └── references/
│   │       ├── aez_tier_routing_matrix.md
│   │       └── si_units_and_wrb_taxonomy_adapters.md
│   ├── 01-crop-physiology-ecophys/    # Wang-Engel, Slafer Em-TS/TS-An & SDW_a*FE, Sadras WUE_b & haying-off, PROSAIL, VPD/Omega
│   │   ├── SKILL.md
│   │   └── references/
│   │       └── global_cultivar_cardinal_parameters.md
│   ├── 02-soil-biogeochem-nutrition/  # Hassink MAOM/POM, RothC 5-pool, QUEFTS NPK, Sadras NNI/C_WN, Slafer GS31 Phasic N Split
│   │   ├── SKILL.md
│   │   └── references/
│   │       └── wrb_pedotransfer_and_quefts_priors.md
│   ├── 03-remote-sensing-geospatial/  # Sentinel-1/2 + Thermal LST fusion, Córdoba MULTISPATI-PCA + Fuzzy c-Means, EnKF
│   │   ├── SKILL.md
│   │   └── references/
│   │       └── multisensor_band_and_sar_specs.md
│   ├── 04-equipment-telemetry-vra/    # Combine yield monitor cleaning, ISO 11783 TASKDATA.XML DDIs, ISO 10625 nozzles
│   │   ├── SKILL.md
│   │   └── references/
│   │       └── iso11783_ddi_and_nozzle_standards.md
│   ├── 05-field-ops-logistics/        # Atterberg Plastic Limit trafficability gate, Clarke-Wright + 2-Opt CVRP, Q10 cold-chain
│   │   ├── SKILL.md
│   │   └── references/
│   │       └── trafficability_and_q10_coldchain_specs.md
│   ├── 06-on-farm-experiments-evals/  # Mirror strip-trials (OFE), Moran's I, Ordinary Kriging, Sadras Plasticity Crossover, Bayesian ROI
│   │   ├── SKILL.md
│   │   └── references/
│   │       └── spatial_ofe_and_bayesian_roi_methods.md
│   └── 07-tailgate-advisor/           # Plain-language farm metaphors, 5-minute boot-leather checks & 50-kg bag / 10-m row guides
│       ├── SKILL.md
│       └── references/
│           └── farm_metaphor_dictionary.md
└── .claude/skills/                    # Symlinks to .agent/skills/ for Claude Code & Cursor portability
```

---

## Stage-Gated Skill DAG

```mermaid
flowchart TD
    U["User Query / Field Observations / Lab Report"] --> R["00-agro-router<br/>SI Harmonization + WRB Translation + AEZ/Tier DAG"]
    R --> S1["01-crop-physiology-ecophys<br/>Wang-Engel + Slafer Em-TS/TS-An & SDW_a*FE + Sadras WUE_b + PROSAIL"]
    R --> S2["02-soil-biogeochem-nutrition<br/>MAOM/POM Hassink + RothC + QUEFTS + Sadras C_WN + Slafer GS31 Split"]
    S1 --> S3["03-remote-sensing-geospatial<br/>Sentinel-1/2 + Córdoba MULTISPATI-PCA Fuzzy c-Means + EnKF"]
    S2 --> S4["04-equipment-telemetry-vra<br/>Yield Monitor Cleaning + ISO 11783 TASKDATA.XML + ISO 10625 Nozzles"]
    S3 --> S4
    S2 --> S5["05-field-ops-logistics<br/>Atterberg Plastic Limit Trafficability + Capacitated VRP + Q10 Cold-Chain"]
    S3 --> S5
    S4 --> S6["06-on-farm-experiments-evals<br/>Mirror Strip Trials + Moran's I + Kriging + Sadras Plasticity Crossover + Bayesian ROI"]
    S1 & S2 & S3 & S4 & S5 & S6 --> S7["07-tailgate-advisor<br/>Farm Metaphors + 5-Min Boot-Leather Checks + 50-kg Bag / 10-m Row Dosing"]
```
