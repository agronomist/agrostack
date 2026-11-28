# `agrostack` — Globally Calibrated Agentic Skill Suite for Global Agriculture

> **100% Pure-Markdown Agentic Skill Suite** (`.agent/skills/` & `.claude/skills/`) modeled after [`pstack`](https://github.com/cursor/plugins/tree/main/pstack) (by poteto), encoding the mechanistic crop physiology and agronomy canon of **Victor Sadras**, **Gustavo Slafer**, **María Elena Otegui**, **Kenneth G. Cassman**, **John B. Passioura**, **Antonio J. Hall**, **Ken E. Giller**, and **Mariano Córdoba et al.**—with plain-language **Tailgate Farm Metaphors** and **5-Minute Boot-Leather Field Checks**.

---

## About `agrostack`

Most AI agronomy prompts fail in the real world because they default to US-centric imperial units (`bu/ac`, `lbs/ac`, `°F`, `psi`), USDA-only soil names, naive linear Growing Degree Days (GDD), Liebig's single-limiting barrel stave, or univariate satellite pixel slicing—and they speak in academic jargon that is useless at the tailgate or field edge.

**`agrostack`** is a **zero-dependency, 100% pure-Markdown skill suite** for Claude Code, Cursor, Antigravity, and any Agent Skills-compatible assistant. Instead of hiding domain logic inside external scripts, the equations, pedotransfer lookup tables, stage-gate guardrails, adversarial environmental stress tests (`/interrogate`), and farm metaphors live directly inside the Markdown skills so the agent reasons from first principles in its context window.

---

## The Five Pillars of `agrostack`

### 1. Strict SI Agronomy Units & Soil Extractant Harmonization (`GATE-0`)
- **Canonical SI Units Only**: $\text{kg ha}^{-1}$ (mass/yield/rates), $\text{mm}$ (water/rain/$ET$), $\text{MJ m}^{-2}\text{ d}^{-1}$ (solar radiation), $^\circ\text{C}$ (temperature), $\text{kPa}$ (VPD/nozzle/soil pressure), $\text{g kg}^{-1}$ and $\text{mg kg}^{-1}$ (soil carbon & nutrients), $\text{cmol(+)}\text{ kg}^{-1}$ (CEC), and $\text{dS m}^{-1}$ ($\text{EC}_a$).
- **Deterministic Regional Adapters**: Built-in conversion tables from US $\text{bu ac}^{-1}$ (by crop test weight) and $\text{lb ac}^{-1}$, Brazilian $60\text{-kg sacas ha}^{-1}$ and $\text{alqueires}$ (*Paulista*, *Mineiro/Goiano*, *Baiano*), Chinese $\text{jin mu}^{-1}$, and European/South Asian $\text{quintals ha}^{-1}$, plus stoichiometric $\text{P}_2\text{O}_5 \leftrightarrow \text{P}$ ($0.4364$) and $\text{K}_2\text{O} \leftrightarrow \text{K}$ ($0.8301$).
- **Global Soil Extractant Pedotransfer Registry**: Harmonizes **Mehlich-1** (clay-buffered), **Mehlich-3** (acid vs. calcareous), **Bray-1**, **Bray-2**, **Resin-IAC** (Brazil), **Colwell-P + PBI** (Australia), and **CAL** (Central Europe) into canonical **Olsen-P ($\text{mg kg}^{-1}$)** and **1 M $\text{NH}_4\text{OAc}$-K ($\text{mg kg}^{-1}$)**.

### 2. IUSS World Reference Base (WRB 2022) Soil Taxonomy (`GATE-1`)
- Native support for all **32 WRB Reference Soil Groups** (`Ferralsol`, `Vertisol`, `Chernozem`, `Phaeozem`, `Acrisol`, `Lixisol`, `Luvisol`, `Nitisol`, `Andosol`, `Arenosol`, `Solonetz`, `Calcisol`, `Gleysol`, `Planosol`, etc.).
- Cross-taxonomy translation tables from **USDA Soil Taxonomy** (*Oxisols*, *Ultisols*, *Alfisols*, *Mollisols*, *Vertisols*, *Andisols*, *Aridisols*), **Brazilian Embrapa SiBCS** (*Latossolo Vermelho/Amarelo*, *Argissolo*, *Nitossolo*, *Neossolo Quartzarênico*, *Chernossolo*, *Planossolo*), and **Australian Soil Classification (ASC)** (*Vertosol*, *Sodosol*, *Kurosol*, *Chromosol*, *Ferrosol*, *Kandosol*, *Calcarosol*).

### 3. The Global Crop Physiology & Agronomy Canon (`01`, `02`, `04`, `05`, `06`)
| Scientist | Core Mechanistic Frameworks Encoded in `agrostack` |
|---|---|
| **Victor O. Sadras** | **Water–Nitrogen Co-Limitation Index ($C_{\text{WN}} = 1 - \|S_W - S_N\|$)** replacing Liebig's barrel; **Lemaire–Sadras Allometric Critical N Dilution ($\text{NNI} = \%N / a W^{-b}$)**; **French & Schultz / Sadras & Angus Boundary-Line $WUE_b$ ($Y_{w,b} = TE_{\text{VPD}} \times (W - E_{\text{loss}})$)** with `Attack the Premise` diagnostics when $Y_a < 0.70 \, Y_{w,b}$; **Post-Anthesis Haying-Off**; **Jarvis–McNaughton Canopy Aerodynamic Decoupling ($\Omega$)**; and **Finlay–Wilkinson Phenotypic Plasticity Slope ($b$) & Environmental Crossover Yield ($Y_{\text{crossover}}$)**. |
| **Gustavo A. Slafer** | **Independent Pre-Anthesis Phasic Partitioning** separating $\text{Em--TS}$ (Vegetative / Spikelet Initiation) from $\text{TS--An}$ (Terminal Spikelet to Anthesis / Stem Elongation & Floret Survival) under $Ppd\text{-}1 \times Vrn\text{-}1 \times Eps$; **Fischer–Slafer Grain Number Identity ($GN = \text{SDW}_a \times \text{FE}$)**; **Floret Primordia Overproduction vs. Late Stem-Elongation Abortion**; **GS30/GS31 Floret-Rescue Phasic N Split ($60\%$ of N at GS31)**; **Constitutive Distal (F3/F4) vs. Proximal (F1/F2) Carpel/Ovary Grain Weight** (Calderini, Savin & Slafer 1999); and **Post-Anthesis Sink Limitation + Stem $\text{WSC}$ Buffering** (Borrás, Slafer & Otegui 2004). |
| **María Elena Otegui** | **Individual-Plant Hyperbolic Kernel-Set Threshold ($KN_p$ vs. Silking Plant Growth Rate $\text{PGR}_s$, $\text{g plant}^{-1}\text{ d}^{-1}$)** in non-tillering row crops (maize, sunflower) with a sharp **Ear Barrenness Cliff ($\text{PGR}_{\text{barren}} \approx 1.0\text{ g plant}^{-1}\text{ d}^{-1}$)**; **Anther–Silk Interval ($\text{ASI}$) & Pollination Synchrony**; and the **Asymmetric Stand Uniformity Penalty** (why a dominant neighbor on the plateau never compensates for a late-emerging dominated runt when planter spacing $\text{CV} > 20\%$). |
| **Kenneth G. Cassman** | **The $80\text{--}85\%$ Exploitable Yield Ceiling ($Y_E$)** (bounding QUEFTS fertilizer targets before marginal recovery collapses and $\text{N}$ leaching / $\text{N}_2\text{O}$ surge); **Multiplicative Decomposition of Agronomic Efficiency ($\text{AE}_N = \text{RE}_N \times \text{PE}_N$)**; and **Indigenous Soil N Supply ($S_N$)** driven by the fast labile $(\text{POM-C} + \text{BIO})$ mineralization flush synchronized with rapid crop uptake. |
| **John B. Passioura** | **The $30\%$ Post-Anthesis Water Banking Rule ($f_{\text{post}} = T_{\text{post}} / T_{\text{total}} \ge 0.30$ in $Y_w = T \times TE \times \text{HI}$)**; seminal root metaxylem axial hydraulic metering ($R_{\text{xylem}} \propto r^{-4}$); and **Subsoil Penetrometer Root Impedance ($Q_p > 2000\text{ kPa} = 2.0\text{ MPa}$) & Biopore Root Clumping**, discounting laboratory $\text{PAW}$ to real field **Extractable Soil Water ($\text{ESW} = \kappa_{\text{root}} \cdot \text{PAW}$)**. |
| **Antonio J. Hall** | **Specific Leaf Nitrogen ($\text{SLN}$, $\text{g N m}^{-2}\text{ leaf}$) Stay-Green Dynamics** vs. post-anthesis Rubisco self-cannibalization when grain N demand exceeds root N uptake; and **Acute Midday Heat-Shock Episodes ($T_{\text{organ}} > 35^\circ\text{C}$)** accounting for radiative heating of low-transpiring reproductive organs ($T_{\text{spike/capitulum/ear}} \approx T_{\text{air,max}} + 3\text{ to }6^\circ\text{C}$). |
| **Ken E. Giller** | **Within-Farm Soil Fertility Gradients** (**Homefields vs. Non-Responsive Degraded Outfields** requiring **ISFM** manure + lime + legume rehabilitation before mineral NPK); the **`NUANCES` Crop-Residue vs. Livestock Fodder Mass-Balance Gate** (routing grazed stover through the kraal manure loop); **Mechanistic Biological Nitrogen Fixation ($\text{BNF}$, $\%\text{Ndfa}$ gated by Olsen-P/Mo/inoculant vs. Nitrogen Harvest Index $\text{NHI}$)**; and the **Smallholder Value–Cost Ratio ($\text{VCR} \ge 2.0\text{--}3.0$), Bottle-Cap Hill Micro-Dosing & Whole-Farm Household Living-Income Gate**. |

### 4. Córdoba et al. (2013/2016) Spatial Management Zone Delineation (`03`)
- Replaces noisy univariate pixel slicing with **MULTISPATI-PCA** (maximizing $\text{Variance} \times \text{Moran's } I$ across fused Sentinel-2 Red-Edge, Sentinel-1 SAR $\text{RVI}$/$\text{SWC}$, $\text{EC}_a$, and elevation), **Fuzzy $c$-Means** validated by **Fuzziness Performance Index ($\text{FPI}$)** and **Normalized Classification Entropy ($\text{NCE}$)**, and $3 \times 3$ Queen-contiguity modal smoothing.

### 5. Tailgate Farm Metaphors, Practical Bag/Row Dosing & 5-Minute Boot-Leather Checks (`07`)
- Modeled after `pstack`'s `/bro` and `/teach`, translates every mechanism into vivid farm metaphors (*Two Horses Pulling One Plow*, *Building Baby Cribs in the Ear*, *The Egg-Carton Slot Size*, *The Barren Runt in a Crowded Corn Row*, *The 80% Sweet-Spot Speed Limit*, *The Concrete Clay-Block Trap*, *Melting Down the Solar Panels*, *The Starved Bushfield*, *The 16-Battery Root Factory*, *The Two-for-One Bottle-Cap Rule*, *Potter's Clay vs. Crumbling Cake*).
- Pairs every recommendation with a **5-Minute Zero-Cost Physical Field Check** and stoichiometric **MAP ($11\text{-}52\text{-}0$), Urea ($46\text{-}0\text{-}0$), and MOP ($0\text{-}0\text{-}60$)** rates in $\text{kg ha}^{-1}$, **$50\text{-kg bags ha}^{-1}$**, and **smallholder $\text{grams per } 10\text{-m row}$**.

---

## Pure-Markdown Repository Structure

```text
agrostack/
├── README.md
├── .agent/skills/                     # Primary Agent Skills suite
│   ├── 00-agro-router/                # Master orchestrator, worker.md contract, SI/WRB adapters & practical recipes
│   │   ├── SKILL.md
│   │   ├── worker.md
│   │   ├── playbooks/
│   │   │   └── adversarial-interrogation.md
│   │   └── references/
│   │       ├── aez_tier_routing_matrix.md
│   │       ├── practical_recipes_and_workflows.md
│   │       └── si_units_and_wrb_taxonomy_adapters.md
│   ├── 01-crop-physiology-ecophys/    # Wang-Engel, Slafer Em-TS/TS-An & SDW_a*FE, Otegui PGR_s, Passioura ESW, Hall SLN, Sadras WUE_b
│   │   ├── SKILL.md
│   │   └── references/
│   │       └── global_cultivar_cardinal_parameters.md
│   ├── 02-soil-biogeochem-nutrition/  # Hassink MAOM/POM, RothC/NUANCES, QUEFTS, Cassman Y_E/NUE, Giller ISFM/BNF, Slafer GS31 Split
│   │   ├── SKILL.md
│   │   └── references/
│   │       └── wrb_pedotransfer_and_quefts_priors.md
│   ├── 03-remote-sensing-geospatial/  # Sentinel-1/2 + Thermal LST fusion, Córdoba MULTISPATI-PCA + Fuzzy c-Means, EnKF
│   │   ├── SKILL.md
│   │   └── references/
│   │       └── multisensor_band_and_sar_specs.md
│   ├── 04-equipment-telemetry-vra/    # Combine yield monitor cleaning, Otegui seeding uniformity, ISO 11783 TASKDATA.XML, ISO 10625 nozzles
│   │   ├── SKILL.md
│   │   └── references/
│   │       └── iso11783_ddi_and_nozzle_standards.md
│   ├── 05-field-ops-logistics/        # Atterberg Plastic Limit, Passioura 2.0 MPa penetrometer gate, Clarke-Wright + 2-Opt CVRP, Q10 cold-chain
│   │   ├── SKILL.md
│   │   └── references/
│   │       └── trafficability_and_q10_coldchain_specs.md
│   ├── 06-on-farm-experiments-evals/  # Mirror strip-trials (OFE), Moran's I, Ordinary Kriging, Sadras Plasticity Crossover, Giller VCR, Bayesian ROI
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
    R --> S1["01-crop-physiology-ecophys<br/>Wang-Engel + Slafer Em-TS/TS-An & SDW_a*FE + Otegui PGR_s + Passioura ESW + Hall SLN"]
    R --> S2["02-soil-biogeochem-nutrition<br/>MAOM/POM + RothC/NUANCES + QUEFTS + Cassman Y_E/NUE + Giller ISFM/BNF + Slafer GS31 Split"]
    S1 --> S3["03-remote-sensing-geospatial<br/>Sentinel-1/2 + Córdoba MULTISPATI-PCA Fuzzy c-Means + EnKF"]
    S2 --> S4["04-equipment-telemetry-vra<br/>Yield Monitor Cleaning + Otegui Seeding Uniformity + ISO 11783 TASKDATA.XML + Nozzles"]
    S3 --> S4
    S2 --> S5["05-field-ops-logistics<br/>Atterberg Plastic Limit + Passioura 2.0 MPa Penetrometer Gate + CVRP + Q10 Cold-Chain"]
    S3 --> S5
    S4 --> S6["06-on-farm-experiments-evals<br/>Mirror Strip Trials + Moran's I + Kriging + Sadras Plasticity Crossover + Giller VCR + Bayesian ROI"]
    S1 & S2 & S3 & S4 & S5 & S6 --> S7["07-tailgate-advisor<br/>Farm Metaphors + 5-Min Boot-Leather Checks + 50-kg Bag / 10-m Row Dosing"]
```

---

## How to Use `agrostack` in Practice

See [`00-agro-router/references/practical_recipes_and_workflows.md`](.agent/skills/00-agro-router/references/practical_recipes_and_workflows.md) for five complete, copy-pasteable end-to-end recipes across smallholder, mid-scale, and broadacre systems.

### 1. Install into Any Workspace (Zero Dependencies)
```bash
git clone https://github.com/agronomist/agrostack.git
```
- **Claude Code**: Automatically loads `.claude/skills/00-agro-router` through `.claude/skills/07-tailgate-advisor`.
- **Cursor / Antigravity / Agent Skills**: Automatically loads `.agent/skills/00-agro-router` through `.agent/skills/07-tailgate-advisor`.

### 2. How to Prompt `agrostack` (The `pstack` Pattern)
1. **Default Orchestrated Run (`/00-agro-router`)**:
   Give your raw regional numbers (in `bu/ac`, `sacas/ha`, `ppm` Mehlich/Bray/Colwell, USDA/SiBCS/ASC soil names, or satellite readings) and state the decision you need to make. `00-agro-router` automatically converts everything to canonical SI units (`GATE-0`) and IUSS WRB 2022 soil groups (`GATE-1`), scales uncertainty by Data Tier (`GATE-2`), adapts to farming scale (`GATE-3`), and chains the required domain skills (`01` through `07`).
2. **Direct Domain Skill Invocation**:
   - `/01-crop-physiology-ecophys` — Diagnose yield gaps against the Sadras–Angus $WUE_b$ boundary line, partition Slafer's $\text{Em--TS}$ vs. $\text{TS--An}$ floret-survival phases, check Otegui's silking $\text{PGR}_s$ barrenness cliff, discount lab $\text{PAW}$ by Passioura's $2.0\text{ MPa}$ biopore root-clumping factor, or check Hall's $+5^\circ\text{C}$ organ heat shock.
   - `/02-soil-biogeochem-nutrition` — Harmonize soil test P/K, check Hassink's MAOM clay-silt saturation vault, run QUEFTS bounded by Cassman's $80\text{--}85\%$ Exploitable Yield Ceiling ($Y_E$), apply Giller's ISFM non-responsive outfield gate & $\text{BNF}$ balance ($\Delta N_{\text{legume}}$), and split N into Slafer's GS30/GS31 floret-rescue window.
   - `/03-remote-sensing-geospatial` — Fuse Sentinel-2 Red-Edge with all-weather Sentinel-1 SAR $\text{RVI}$ under monsoon clouds and delineate contiguous **Córdoba et al. MULTISPATI-PCA + Fuzzy $c$-Means** management zones.
   - `/04-equipment-telemetry-vra` — Clean raw combine yield monitor logs, check Otegui planter singulation/speed limits, generate ISO 11783-10 `TASKDATA.XML` prescriptions, and select ISO 10625 nozzles.
   - `/05-field-ops-logistics` — Run the $0.92 \times \text{Atterberg Plastic Limit}$ trafficability gate and Passioura's $2.0\text{ MPa}$ penetrometer impedance gate, route machinery fleets via Clarke–Wright + 2-Opt CVRP, and schedule $Q_{10}$ cold-chain precooling.
   - `/06-on-farm-experiments-evals` — Design mirror strip trials ($A\text{-}B \mid B\text{-}A$), map Sadras's Phenotypic Plasticity Crossover Yield ($Y_{\text{crossover}}$) across Córdoba zones, check Giller's smallholder $\text{VCR} \ge 2.0\text{--}3.0$ & whole-farm household income, and compute Bayesian $P(\text{Net Return} > 0)$.
   - `/07-tailgate-advisor` — Translate any technical analysis into plain-spoken **Farm Metaphors**, stoichiometric **MAP/Urea/MOP $50\text{-kg bag}$ & $10\text{-m row}$ guides**, and **5-Minute Boot-Leather Field Checks**.
