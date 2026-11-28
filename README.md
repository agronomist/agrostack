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
3. **The Global Crop Physiology & Agronomy Canon (Sadras, Slafer, Otegui, Cassman, Passioura, Hall & Giller)**:
   - **Gustavo Slafer**: Independent pre-anthesis phasic partitioning ($\text{Em--TS}$ vs. $\text{TS--An}$ stem elongation under $Ppd\text{-}1 \times Vrn\text{-}1$); Fischer–Slafer Grain Number identity ($GN = \text{SDW}_a \times \text{FE}$); floret primordia survival; **GS30/GS31 Floret-Rescue Phasic N Split ($60\%$ of N at GS31)**; constitutive distal (F3/F4) vs. proximal (F1/F2) carpel/ovary size (Calderini, Savin & Slafer 1999); and post-anthesis sink limitation + stem $\text{WSC}$ buffering (Borrás, Slafer & Otegui 2004).
   - **Victor Sadras**: Water–Nitrogen Co-Limitation Index ($C_{\text{WN}} = 1 - |S_W - S_N|$) and Lemaire–Sadras Allometric Critical N Dilution ($\text{NNI} = \%N / a W^{-b}$); French & Schultz / Sadras & Angus Boundary-Line $WUE_b$ ($Y_{w,b} = TE_{\text{VPD}} \times (W - E_{\text{loss}})$) with `Attack the Premise` diagnostics; Jarvis–McNaughton communal canopy decoupling ($\Omega$); and Finlay–Wilkinson Phenotypic Plasticity Slope ($b$) & Environmental Crossover Yield ($Y_{\text{crossover}}$).
   - **María Elena Otegui**: Individual-plant hyperbolic threshold response of kernel set ($KN_p$) to plant growth rate around silking ($\text{PGR}_s$, $\text{g plant}^{-1}\text{ d}^{-1}$) with a sharp **Ear Barrenness Cliff** ($\text{PGR}_{\text{barren}} \approx 1.0\text{ g plant}^{-1}\text{ d}^{-1}$); Anther–Silk Interval ($\text{ASI}$) pollination synchrony; and the Jensen's-inequality **Stand Uniformity Penalty** (why a dominant neighbor on the plateau never compensates for a late-emerging dominated runt).
   - **Kenneth G. Cassman**: The **$80\text{--}85\%$ Exploitable Yield Ceiling ($Y_E$)** (bounding fertilizer targets before marginal recovery collapses and $\text{N}$ leaching / $\text{N}_2\text{O}$ emissions spike); multiplicative decomposition of Agronomic Efficiency ($\text{AE}_N = \text{RE}_N \times \text{PE}_N$); and indigenous N supply ($S_N$) driven by the fast labile $(\text{POM} + \text{BIO})$ mineralization flush synchronized with rapid crop uptake.
   - **John B. Passioura**: The **$30\%$ Post-Anthesis Water Banking Rule** ($f_{\text{post}} = T_{\text{post}} / T_{\text{total}} \ge 0.30$ in $Y_w = T \times TE \times \text{HI}$); seminal root metaxylem hydraulic metering; and **Penetrometer Root Impedance ($Q_p > 2000\text{ kPa} = 2.0\text{ MPa}$) & Biopore Root Clumping**, discounting laboratory $\text{PAW}$ to real field **Extractable Soil Water ($\text{ESW} = \kappa_{\text{root}} \cdot \text{PAW}$)**.
   - **Antonio J. Hall**: Post-anthesis **Specific Leaf Nitrogen ($\text{SLN}$, $\text{g N m}^{-2}\text{ leaf}$)** stay-green dynamics vs. Rubisco self-cannibalization; and **Acute Midday Heat-Shock Episodes ($T_{\text{organ}} > 35^\circ\text{C}$)** accounting for radiative heating of low-transpiring reproductive organs ($T_{\text{spike/capitulum/ear}} \approx T_{\text{air,max}} + 3\text{ to }6^\circ\text{C}$).
   - **Ken E. Giller**: Within-farm soil fertility gradients (**Homefields vs. Non-Responsive Degraded Outfields** requiring **ISFM** manure + lime + legume rehabilitation before mineral NPK); the **`NUANCES` Crop-Residue vs. Livestock Fodder Mass-Balance Gate** (routing grazed stover through the kraal manure loop rather than assuming imaginary mulch); **Mechanistic Biological Nitrogen Fixation ($\text{BNF}$, $\%\text{Ndfa}$ gated by Olsen-P/Mo/inoculant vs. Nitrogen Harvest Index $\text{NHI}$)**; and the **Smallholder Value–Cost Ratio ($\text{VCR} \ge 2.0\text{--}3.0$), Bottle-Cap Hill Micro-Dosing & Whole-Farm Household Living-Income Viability Gate**.
4. **Córdoba et al. (2013/2016) Spatial Management Zone Delineation (`03`)**:
   - Replaces fragmented pixel quantiles with **MULTISPATI-PCA** ($\text{Variance} \times \text{Moran's } I$), **Fuzzy $c$-Means** validated by **Fuzziness Performance Index ($\text{FPI}$)** and **Normalized Classification Entropy ($\text{NCE}$)**, and $3 \times 3$ Queen-contiguity modal smoothing.
5. **Tailgate Farm Metaphors, Practical Bag/Row Dosing & 5-Minute Boot-Leather Checks (`07`)**:
   - Modeled after `pstack`'s `/bro` and `/teach`, translates every mechanism into vivid farm metaphors (*Two Horses Pulling One Plow*, *Building Baby Cribs in the Ear*, *The Barren Runt in a Crowded Corn Row*, *The 80% Sweet-Spot Speed Limit*, *The Concrete Clay-Block Trap*, *Melting Down the Solar Panels*), **5-minute zero-cost physical checks**, and commercial **$50\text{-kg bag ha}^{-1}$ + smallholder $\text{g per } 10\text{-m row}$** dosing guides.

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
