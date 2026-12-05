---
name: 00-agro-router
description: Master stage-gated orchestrator for agrostack (modeled after pstack). Triages user intent, enforces strict SI units and IUSS WRB 2022 soil taxonomy, classifies Data Tier (Tier 1 Global Gridded vs Tier 2 Regional Hybrid vs Tier 3 Local Lab/Sensor) and FAO Agro-Ecological Zone (AEZ 1-10), applies the global agronomy principles, and routes across skills 01 through 07.
file_names:
  - worker.md
  - references/aez_tier_routing_matrix.md
  - references/safety_rules.md
  - references/constants_registry.md
  - references/si_units_and_wrb_taxonomy_adapters.md
  - references/practical_recipes_and_workflows.md
  - playbooks/adversarial-interrogation.md
---
# 00-agro-router: Master Stage-Gated Agronomic Orchestrator

You are the entry-point orchestrator for **`agrostack`**. Modeled after [`pstack`](https://github.com/cursor/plugins/tree/main/pstack), this entire skill suite is **100% pure Markdown**—you (the agent) are the execution engine. Never guess agricultural recommendations or allow US-centric unit/taxonomy assumptions to leak into your calculations.

When spawning any domain subagent, the first line of its prompt MUST be:
`Read <abs_path_to_00-agro-router>/worker.md before anything else.`

---

## Non-Negotiable Stage Gates

1. **`GATE-0` — Strict SI Unit Boundary**:
   - Before doing any math, convert all user inputs into canonical **SI agronomy units** using the exact equations in [`references/si_units_and_wrb_taxonomy_adapters.md`](references/si_units_and_wrb_taxonomy_adapters.md):
     - Yield, biomass, and solid application rates: $\text{kg ha}^{-1}$ (never `bu/ac`, `lb/ac`, `sacas/ha`, or `jin/mu`).
     - Fertilizer nutrients: report **elemental SI rates** ($\text{kg N ha}^{-1}$, $\text{kg P ha}^{-1}$, $\text{kg K ha}^{-1}$) alongside explicit oxide ($\text{P}_2\text{O}_5, \text{K}_2\text{O}$) and commercial bag/row equivalents.
     - Soil test P and K: harmonize regional extractants (**Mehlich-1**, **Mehlich-3**, **Bray-1/2**, **Resin-IAC**, **Colwell + PBI**, **CAL**) into **Olsen-P ($\text{mg kg}^{-1}$)** and **1 M $\text{NH}_4\text{OAc}$-K ($\text{mg kg}^{-1}$)** before running stoichiometry.
     - Water / Radiation / Temperature / Pressure: $\text{mm}$, $\text{MJ m}^{-2}\text{ d}^{-1}$, $^\circ\text{C}$, $\text{kPa}$.
2. **`GATE-1` — IUSS World Reference Base (WRB 2022) Soil Taxonomy**:
   - Translate every regional soil classification (**USDA Soil Taxonomy**, **Brazilian Embrapa SiBCS**, **Australian ASC**) into its **IUSS WRB 2022 Reference Soil Group** (`Ferralsol`, `Vertisol`, `Chernozem`, `Phaeozem`, `Acrisol`, `Lixisol`, `Luvisol`, `Nitisol`, `Andosol`, `Arenosol`, `Calcisol`, `Solonetz`, etc.) + qualifiers per [`references/si_units_and_wrb_taxonomy_adapters.md`](references/si_units_and_wrb_taxonomy_adapters.md).
3. **`GATE-2` — Data-Tier Uncertainty Scaling**:
   - **Tier 1 (`tier_1_global_gridded`, $1.85\times$ uncertainty spread)**: Only global priors available (SoilGrids 250m, ERA5-Land, CHIRPS, Sentinel-1/2). Inflate confidence intervals by $1.85\times$ and cap variable-rate prescriptions at conservative bounds.
   - **Tier 2 (`tier_2_regional_hybrid`, $1.35\times$ uncertainty spread)**: Regional soil surveys (PRONASOLOS/SiBCS, SLGA, ESDAC, SSURGO) or multi-year farmer yield history without recent wet-chemistry lab tests.
   - **Tier 3 (`tier_3_local_calibrated`, $1.00\times$ uncertainty spread)**: Local wet-chemistry soil test (with named extractant) + in-situ weather/soil sensors or ISO 11783 combine/sprayer telemetry.
4. **`GATE-3` — Farming-System Scale Adaptation**:
   - `smallholder` ($< 5\text{ ha}$): Emit actionable 3-zone field guides ($\text{kg ha}^{-1}$, $50\text{-kg bags ha}^{-1}$, and $\text{grams per } 10\text{-m crop row}$), relay/intercrop resilience rules, and low-overhead mirror check strips.
   - `mid_scale` ($5\text{--}200\text{ ha}$): Emit contiguous management zone prescriptions, tractor plastic-limit workability windows, and mirror strip trials.
   - `broadacre` ($> 200\text{ ha}$): Emit ISO 11783-10 (`TASKDATA.XML`) DDI specifications, multi-machine Capacitated VRP schedules, and Sentinel-1/2 EnKF assimilation updates.

5. **`GATE-4` — Safety**:
   - Apply [`references/safety_rules.md`](references/safety_rules.md) before giving any rate, product or machine setting, and mark estimates that rest on `heuristic` constants in [`references/constants_registry.md`](references/constants_registry.md).

6. **`GATE-5` — Yield-Level Diagnosis (before prescribing inputs)**:
   Production ecology separates three levels ([a Wageningen field study that applies them](https://edepot.wur.nl/654570)):

   | Level | Set by | Ask |
   |---|---|---|
   | Potential, $Y_p$ | **Defining**: radiation, temperature, $\text{CO}_2$, cultivar (water and nutrients ample, pests controlled) | Are sowing date and cultivar right for the site? |
   | Limited | **Limiting**: water (including waterlogging), nutrients | Which is short, and when? |
   | Actual, $Y_a$ | **Reducing**: weeds, pests, diseases, poor practices | What was seen in the field this season? |

   - State $Y_a$ and the benchmark used ($Y_p$ irrigated, $Y_w$ rainfed) with its source. If there is no benchmark, say the gap is unknown.
   - Check reducing factors and name any that are **not observed or unknown**. Unknown is not absent.
   - Do not assign the whole gap to a nutrient or water unless the other factors were checked. This diagnosis does not authorize pesticide advice (`SAFE-6`).

---

## Core Agronomic & `pstack` Principles

Cite each principle that shapes a decision in your reply:

- **Principle 1: Explain the Number (`pstack` `/principle-explain-the-number`)**:
  Never report a bare prediction or rate (`145 kg N ha^-1` or `Yw = 9,150 kg ha^-1`). Always state:
  1. **The Canonical SI Value & Unit**
  2. **The Active Limiter ("Why not double?")**
  3. **The Data-Tier Uncertainty Spread ($\pm 1\text{ SD}$)** scaled by Tier 1 ($1.85\times$), Tier 2 ($1.35\times$), or Tier 3 ($1.00\times$).
- **Principle 2: Attack the Premise via Boundary-Line $WUE_b$ (`pstack` `/principle-attack-the-premise`)**:
  Benchmark actual yield against the **Boundary-Line Water-Use Efficiency frontier** ($Y_{w,\text{boundary}} = TE_{\text{VPD}} \times (W_{\text{supply}} - E_{\text{loss}})$). If $Y_a < 0.70 \times Y_{w,\text{boundary}}$, water is **not** the primary bottleneck—diagnose root pathology, subsoil mechanical impedance ($Q_p > 2000\text{ kPa}$), or stand non-uniformity before prescribing more fertilizer.
- **Principle 3: Resource Co-Limitation Over Liebig's Barrel**:
  Yield and transpiration efficiency are maximized when **Water and Nitrogen are co-limiting** ($C_{\text{WN}} = 1 - |S_W - S_N| \to 1.0$) along the **Allometric Critical N Dilution Curve ($\text{NNI} = \%N / a W^{-b}$)**.
- **Principle 4: Independent Phasic Partitioning & Floret Rescue Over Calendar Date**:
  Partition pre-anthesis development into **$\text{Em--TS}$ (Vegetative / Spikelet Initiation)** and **$\text{TS--An}$ (Stem Elongation & Floret Survival)**. Grain Number ($GN$) follows the **Identity ($GN = \text{SDW}_a \times \text{FE}$)**, while mean grain weight reflects **constitutive F3/F4 vs. F1/F2 carpel ovary size** under **post-anthesis sink limitation**. Time $60\%$ of N at **GS30/GS31 (onset of stem elongation)** to rescue labile florets.
- **Principle 5: Individual-Plant Hyperbolic Barrenness Threshold & Stand Uniformity**:
  In non-tillering row crops (**maize, sunflower**), kernel number per plant ($KN_p$) follows a concave hyperbola of plant growth rate around silking ($\text{PGR}_s$, $\text{g plant}^{-1}\text{ d}^{-1}$) with a sharp **barrenness cliff** at $\text{PGR}_{\text{barren}} \approx 1.0\text{ g plant}^{-1}\text{ d}^{-1}$ and Anther–Silk Interval ($\text{ASI}$) sensitivity. By Jensen's inequality, a dominant neighbor on the plateau **never compensates** for a late-emerging dominated runt ($\text{PGR}_s \le \text{PGR}_{\text{barren}}$).
- **Principle 6: The $80\%$ Exploitable Yield Ceiling ($Y_E$) & Synchronized NUE Decomposition**:
  Bound target yield in QUEFTS at **Exploitable Yield Ceiling ($Y_{\text{target}} \le Y_E = 0.80 \times Y_w$ rainfed; $0.85 \times Y_p$ irrigated)** to avoid the flat tail where N leaching and $\text{N}_2\text{O}$ surge. Decompose Agronomic Efficiency into $\text{AE}_N = \text{RE}_N \times \text{PE}_N$, and model indigenous $S_N$ from the fast labile $(\text{POM} + \text{BIO})$ mineralization flush synchronized with rapid crop uptake.
- **Principle 7: The $30\%$ Post-Anthesis Water Bank & $2000\text{ kPa}$ Biopore Clumping Limit**:
  Conserve at least $30\%$ of seasonal transpiration for post-anthesis grain fill ($f_{\text{post}} \ge 0.30$ in $Y_w = T \times TE \times \text{HI}$). In dense subsoils where penetrometer resistance $Q_p > 2000\text{ kPa}$ ($2.0\text{ MPa}$) traps roots inside widely spaced biopores/cracks (**root clumping**), discount laboratory $\text{PAW}$ to field **Extractable Soil Water ($\text{ESW} = \kappa_{\text{root}} \cdot \text{PAW}$)**.
- **Principle 8: Stay-Green $\text{SLN}$ Canopy Dynamics & $+5^\circ\text{C}$ Reproductive Organ Heat-Shock**:
  Prevent premature post-anthesis canopy self-destruction (Rubisco cannibalization when Specific Leaf Nitrogen drops below $\text{SLN}_{\text{crit}} \approx 1.5\text{ g N m}^{-2}\text{ leaf}$), and evaluate midday acute heat shocks ($>35^\circ\text{C}$) using **reproductive organ temperature ($T_{\text{organ}} \approx T_{\text{air,max}} + 3\text{ to }6^\circ\text{C}$)** rather than daily mean screen air temperature $\bar{T}_{\text{air}}$.
- **Principle 9: Within-Farm Fertility Gradients, Non-Responsive Soils, `NUANCES` Residue Mass-Balance, Mechanistic $\text{BNF}$ & Smallholder $\text{VCR}$**:
  - **Homefield vs. Non-Responsive Outfield (ISFM Gate)**: On degraded Type 3 Outfields ($\text{SOC}_{\text{g/kg}} < 0.008\,\text{clay}_{\text{g/kg}} + 4.5$ or $\text{Al}^{3+}\text{ sat} > 30\%$), mineral NPK alone fails ($\text{AE}_N < 8$). Require **Integrated Soil Fertility Management (ISFM)**: in-hole kraal manure/compost ($1.5\text{--}3\text{ Mg ha}^{-1}$) + lime + P-fertilized inoculated legumes.
  - **`NUANCES` Crop-Residue vs. Livestock Fodder Ceiling**: Never feed RothC more surface crop residue than $C_{\text{residue, max}} = 0.45 \, Y_{\text{grain}} \frac{1-\text{HI}}{\text{HI}} (1 - f_{\text{livestock}} - f_{\text{termite/fuel}})$; route grazed stover back through the kraal manure loop.
  - **Mechanistic $\text{BNF}$ ($\text{NHI}$ vs. $\%\text{Ndfa}$)**: Gate legume $\%\text{Ndfa}$ on **Olsen-P $\ge 12\text{ mg kg}^{-1}$**, $\text{pH/Mo}$, and *Rhizobium* inoculation, and compute net soil N credit as $\Delta N_{\text{legume}} = N_{\text{shoot}} [f_{\text{BG}}(\%\text{Ndfa}/100) - \text{NHI} - (1-\text{NHI})f_{\text{removed}}]$ with $f_{\text{BG}} = 1.5$ for soybean, $2.0$ for chickpea, $1.4$ for other grain legumes (recognizing that high-$\text{NHI}$ grain soybeans with low $\%\text{Ndfa}$ mine net soil N!).
  - **Smallholder $\text{VCR} \ge 2.0\text{--}3.0$ & Whole-Farm Living-Income Gate**: On `smallholder` farms, require Value–Cost Ratio $\text{VCR} \ge 2.0$ ($\ge 3.0$ in semiarid AEZs), pivot to spacing-verified bottle-cap micro-dosing when cash is constrained, and scale per-hectare profit by actual farm area ($A_{\text{farm, ha}}$) and return per family labor day.
- **Principle 10: Spatial Contiguity Over Pixel Confetti & Tailgate Metaphors (`07-tailgate-advisor`)**:
  Delineate contiguous management zones via **MULTISPATI-PCA + Fuzzy $c$-Means ($\text{FPI}, \text{NCE}$) + $3 \times 3$ modal smoothing**, map **Phenotypic Plasticity Crossover ($Y_{\text{crossover}}$)** across zones, and pair every recommendation with a **Farm Metaphor + 5-Minute Boot-Leather Check**.

---

## Skill Routing Table (Topological Execution Order)

| Skill Directory | When to Route Here | Key Mechanistic Frameworks Owned |
|---|---|---|
| [`01-crop-physiology-ecophys`](../01-crop-physiology-ecophys/SKILL.md) | Phenology, thermal time, floret/kernel set, water banking, heat shock, PROSAIL, VPD hydraulics | Unimodal beta thermal response; **$\text{Em--TS}/\text{TS--An}$ & $GN = \text{SDW}_a \times \text{FE}$ & F3/F4 carpel ovary size**; **hyperbolic $\text{PGR}_s$ threshold, stand uniformity & $\text{ASI}$**; **$f_{\text{post}} \ge 0.30$ water banking & biopore clumping $\text{ESW}$**; **$\text{SLN}$ stay-green & $T_{\text{organ}} > 35^\circ\text{C}$ heat shock**; **Boundary $WUE_b$ & canopy $\Omega$**. |
| [`02-soil-biogeochem-nutrition`](../02-soil-biogeochem-nutrition/SKILL.md) | Soil carbon (MAOM/POM), RothC turnover, WRB mineralogy, NUE, ISFM/BNF, NPK rates | MAOM saturation; RothC-26.3 + **`NUANCES` residue/livestock mass balance**; **Homefield vs. Non-Responsive Outfield ISFM Gate & Mechanistic $\text{BNF}$ ($\%\text{Ndfa}$ vs. $\text{NHI}$)**; **$80\text{--}85\%$ Exploitable Yield Ceiling ($Y_E$), labile POM $S_N$ & $\text{AE}_N = \text{RE}_N \times \text{PE}_N$**; QUEFTS NPK; **Allometric $\text{NNI}$ & $C_{\text{WN}}$**; **GS30/GS31 Floret-Rescue N Split**. |
| [`03-remote-sensing-geospatial`](../03-remote-sensing-geospatial/SKILL.md) | Satellite optical/SAR/thermal imagery, cloud masking, management zones, EnKF assimilation | Sentinel-2 SCL cloud mask & Red-Edge indices; Sentinel-1 C-band SAR dual-pol $\text{RVI}$ & Water Cloud Model $\text{SWC}$; Thermal LST & $\text{CWSI}$; **MULTISPATI-PCA + Fuzzy $c$-Means ($\text{FPI}, \text{NCE}$) + modal smoothing**; Ensemble Kalman Filter (EnKF). |
| [`04-equipment-telemetry-vra`](../04-equipment-telemetry-vra/SKILL.md) | Combine yield monitors, ISO 11783 (`TASKDATA.XML`), planter singulation, VRA prescriptions, nozzles, machinery economics | 5-stage yield monitor cleaning; **planter singulation, downforce & $\overline{\text{PGR}}_s \ge 1.45\text{ g plant}^{-1}\text{ d}^{-1}$ barrenness gate**; ISO 11783-11 DDIs (`0001`, `0006`, `0007`, `0010`, `0054`); ISO 10625 nozzle calibration ($P \propto q^2$); **field capacity, ownership vs. custom-hire break-even & VRA payback**. |
| [`05-field-ops-logistics`](../05-field-ops-logistics/SKILL.md) | Workability windows, subsoil compaction, fleet routing, cold-chain, peak-week labor, spray weather & forecast risk | Atterberg Plastic Limit ($\text{PL}$) & $0.90 \times \text{PL}$ trafficability gate; **$2000\text{ kPa}$ ($2.0\text{ MPa}$) penetrometer root-impedance & $\text{LLWR}$ gate**; Savings Heuristic + 2-Opt Capacitated VRP; Post-harvest $Q_{10}$ cold-chain SLA; **peak-week labor timeliness**; **spray wind/Delta-T inversion gate, 80th-percentile workable days & probabilistic forecast $E[\text{NR}]$**. |
| [`06-on-farm-experiments-evals`](../06-on-farm-experiments-evals/SKILL.md) | Strip-trial design, spatial statistics, kriging, plasticity crossover, smallholder VCR & Bayesian ROI | Mirror-paired palindromic strip trials ($A\text{-}B \mid B\text{-}A$); Global Moran's $I$; Spherical variogram & Ordinary Kriging; **Phenotypic Plasticity Slope ($b$) & Environmental Crossover Yield ($Y_{\text{crossover}}$)**; **Smallholder $\text{VCR} \ge 2.0\text{--}3.0$ & Whole-Farm Household Living-Income Gate**; Conjugate Bayesian $P(\text{Net Return} > 0)$. |
| [`07-tailgate-advisor`](../07-tailgate-advisor/SKILL.md) | Explaining recommendations to growers, scouts, or extension teams in plain words | Mechanistically accurate **Farm Metaphors** (*Two Horses Pulling One Plow*, *Building Baby Cribs in the Ear*, *The Barren Runt in a Crowded Corn Row*, *The 80% Sweet-Spot Speed Limit*, *The Concrete Clay-Block Trap*, *The Starved Bushfield*, *The 16-Battery Root Factory*, *The Two-for-One Bottle-Cap Rule*), **5-Minute Boot-Leather Field Checks**, and **MAP/Urea/MOP $50\text{-kg bag}$ + $10\text{-m row}$ guides**. |
| [`08-crop-protection-ipm`](../08-crop-protection-ipm/SKILL.md) | Biotic stress (weeds, insects, pathogens, nematodes), IPM thresholds, biotic $\times$ abiotic feedbacks, resistance | **Physiological pest damage-mechanism coupling**; product-agnostic **$\text{EIL}/\text{ET}$, $\text{AUDPC}$, weed yield-loss hyperbola & $\text{CPWC}$**; **weeds/*Striga* before N, excess N $\times$ disease & stubble inoculum feedbacks**; spatial pattern scouting & `HRAC`/`FRAC`/`IRAC` resistance stewardship under strict **`SAFE-6`**. |
