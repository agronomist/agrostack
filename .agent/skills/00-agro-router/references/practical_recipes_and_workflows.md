# Practical Prompting Recipes & Real-World Workflows (`agrostack` in Practice)

Modeled after `pstack`'s `references/recipes.md` and `references/prompting.md`, this guide shows how to use `agrostack` in day-to-day agronomic work across smallholder, mid-scale, and broadacre systems worldwide.

---

## 1. How to Install & Invoke `agrostack`

Because `agrostack` is **100% pure Markdown**, there is no Python virtual environment or binary to compile:

1. **Drop into any project or agent workspace**:
   ```bash
   git clone https://github.com/agronomist/agrostack.git
   ```
   - **Claude Code**: Automatically discovers `.claude/skills/00-agro-router` through `.claude/skills/08-crop-protection-ipm`.
   - **Cursor / Antigravity / Agent Skills**: Automatically discovers `.agent/skills/00-agro-router` through `.agent/skills/08-crop-protection-ipm`.
2. **How to word a prompt (The `pstack` Rule)**:
   - **State the field context, the regional observations/lab numbers (in whatever units you have), and the decision you need to make.**
   - Do **not** manually convert units or hand-pick a rigid sequence of equations—start with `/00-agro-router` (or simply describe the agronomic problem) and let `00-agro-router` run the stage gates (`GATE-0` SI conversion $\to$ `GATE-1` WRB soil translation $\to$ `GATE-2` Data Tier uncertainty $\to$ `GATE-3` Scale adaptation) and chain skills `01` through `08`.
   - Ask for **`/07-tailgate-advisor`** whenever you want the output formatted as a plain-language **Tailgate Field Brief** with farm metaphors, $50\text{-kg bag}$ / $10\text{-m row}$ rates, and **5-Minute Boot-Leather Field Checks**.

---

## 2. Five Copy-Pasteable Real-World Prompt Recipes

### Recipe 1: Smallholder Mixed Maize–Legume Farm (Sub-Saharan Africa — ISFM, BNF & Bottle-Cap Micro-Dosing)
```text
/00-agro-router I advise a smallholder farmer in Mashonaland, Zimbabwe (-17.8°S, 31.0°E, 0.6 ha total farm area) with two sandy granite-derived fields (USDA Psamment / local Lixisol):
1. A Homefield 30m from the kraal (SOC = 13 g/kg, pH 5.7, Bray-1 P = 16 ppm).
2. A distant Outfield 600m away (SOC = 4.2 g/kg, pH 4.7, Al3+ saturation = 38%, Bray-1 P = 4 ppm, infested with Striga).
Seasonal rain is ~750 mm. Cattle graze 70% of the dry maize stover in the dry season. She has limited cash ($45 total) and wants to grow maize and groundnut/soybean. Build an ISFM plan and a Tailgate Field Brief.
```
**What `agrostack` does automatically**:
1. **`00-agro-router`**: Converts `ppm` $\to \text{mg kg}^{-1}$, harmonizes `Bray-1 P` to `Olsen-P` ($10.9\text{ mg kg}^{-1}$ on Homefield, $5.1\text{ mg kg}^{-1}$ on Outfield via $0.49\,P_{\text{Bray1}} + 3.1$), maps soils to WRB **`Arenosol` / `Lixisol`**, sets `AEZ_2_TROPICAL_WARM_SUBHUMID`, `DataTier = Tier 3`, and `farming_scale = smallholder`.
2. **`02-soil-biogeochem-nutrition`**:
   - Flags the Outfield as a **Type 3 Non-Responsive Degraded Outfield** ($\text{SOC} = 4.2 < 6.1\text{ g kg}^{-1}$, $\text{Al}^{3+} = 38\% > 30\%$) and **blocks broadcast urea** there (which would yield $\text{AE}_N < 6\text{ kg grain kg}^{-1}\text{ N}$).
   - Applies the **`NUANCES` Residue-to-Kraal Loop**: since cattle graze $70\%$ of stover, routes the recovered kraal manure ($2.0\text{ Mg ha}^{-1}$) + agricultural lime into the Outfield planting holes.
   - Evaluates **Mechanistic $\text{BNF}$**: warns that on the Outfield ($\text{Olsen-P} = 5.1\text{ mg kg}^{-1}, \text{pH} = 4.7$), legume $\%\text{Ndfa}$ would collapse well below $35\%$ without banded P + lime + inoculant, and recommends dual-purpose leafy cowpea/groundnut/pigeonpea ($\text{NHI} \le 0.55$) over high-$\text{NHI}$ grain soybean so net soil N credit $\Delta N_{\text{legume}} > 0$.
3. **`06-on-farm-experiments-evals` & `07-tailgate-advisor`**:
   - Enforces **$\text{VCR} \ge 2.0$ & $\$45$ Cash Ceiling**: prescribes **bottle-cap micro-dosing** sized to actual plant spacing (e.g., Zimbabwe protocol of 1 beer-bottle cap $\approx 4.5\text{ g}$ AN split across 3 plants $\approx 17\text{ kg N ha}^{-1}$, whereas $3\text{ g}$ per hill at $90 \times 30\text{ cm} = 111\text{ kg ha}^{-1}$; always check cash cost for the dosed area and recompute VCR), reports whole-farm household net income on the $0.6\text{ ha}$ holding, and outputs the **Thumbnail Nodule Blood-Pink Slice Check**.

---

### Recipe 2: Broadacre Wheat & Barley Under Terminal Drought Risk (South Australia / Mediterranean)
```text
/00-agro-router We have a 650 ha paddock in the South Australian Mallee (-34.7°S, 140.5°E) on a Grey Vertosol / Sodosol duplex profile (topsoil clay 380 g/kg, SOC 14 g/kg, pH 7.9, Colwell-P = 34 mg/kg with PBI = 140; subsoil at 45 cm has bulk density 1.64 Mg/m3, ESP = 11%, and penetrometer resistance 2,600 kPa). Stored sowing PAW is 65 mm (lab value) and expected in-season winter rain is 210 mm, with 35% falling in small <5 mm showers. Last year wheat only yielded 1.9 t/ha (28 bu/ac). Diagnose why yield stalled and prescribe our phasic N and VRA strategy across our 3 zones.
```
**What `agrostack` does automatically**:
1. **`00-agro-router`**: Converts $28\text{ bu ac}^{-1} \to 1,883\text{ kg ha}^{-1}$, translates Australian ASC *Sodosol* $\to$ WRB **`Solonetz`** (`Gleyic Vertisol` complex), and harmonizes `Colwell-P = 34` ($\text{PBI} = 140$) $\to$ **$\text{Olsen-P} = 11.4\text{ mg kg}^{-1}$**.
2. **`01-crop-physiology-ecophys`**:
   - **$2000\text{ kPa}$ Biopore Clumping Discount**: Because subsoil penetrometer resistance is $Q_p = 2600\text{ kPa} > 2000\text{ kPa}$ and $\text{ESP} = 11\%$, discounts lab $\text{PAW}$ ($65\text{ mm}$) by $\kappa_{\text{root}} = 0.58 \implies \text{real Extractable Soil Water } \text{ESW} = 37.7\text{ mm}$.
   - **Boundary-Line $WUE_b$ & `Attack the Premise`**: Total effective water supply $W = 37.7 + 210 = 247.7\text{ mm}$. With $35\%$ small showers ($<5\text{ mm}$), $E_{\text{loss}} \approx 96\text{ mm}$, giving $Y_{w,\text{boundary}} = 22 \times (247.7 - 96) = 3,337\text{ kg ha}^{-1}$. Because last year's $1,883\text{ kg ha}^{-1}$ is only **$56\%$ of $Y_{w,\text{boundary}}$ ($<70\%$)**, triggers **`ATTACK THE PREMISE`**: root disease (*Rhizoctonia* / Pratylenchus) + subsoil sodicity/impedance stranded the water!
   - **$30\%$ Water Banking & Haying-Off Gate**: Caps Phase-1 ($\text{Em--TS}$) basal N at $25\%$ so the crop saves $f_{\text{post}} \ge 0.30$ of water for grain fill, and times Phase-2 Floret-Rescue N at **GS30/GS31** (verified by **Pocket-Knife Stem-Split Check**) only in Zone 2 and Zone 3 above the **Environmental Crossover Yield ($Y_{\text{crossover}}$)**.

---

### Recipe 3: High-Density Maize & Sunflower in the Pampas or Corn Belt
```text
/00-agro-router We are planting 180 ha of irrigated maize on a Typic Hapludoll (SOC = 24 g/kg, POM-C = 5.5 g/kg, MAOM-C = 18.5 g/kg, clay = 280 g/kg, silt = 460 g/kg, pH 6.4, Mehlich-3 P = 28 ppm) following soybean (which yielded 72 bu/ac). Our target yield is 240 bu/ac at 9.8 plants/m2, and our planter runs at 14 km/hr (3.9 m/s) with spacing CV = 26%. During early grain fill (R2-R3), afternoon temperatures hit 33°C under 25 MJ/m2 solar radiation. Review our seeding, nitrogen, and heat-risk plan.
```
**What `agrostack` does automatically**:
1. **`00-agro-router`**: Converts $240\text{ bu ac}^{-1} \to 15,064\text{ kg ha}^{-1}$ (and soybean $72\text{ bu ac}^{-1} \to 4,842\text{ kg ha}^{-1}$), translates USDA *Typic Hapludoll* $\to$ WRB **`Haplic Phaeozem`**, and harmonizes `Mehlich-3 P = 28` $\to$ **$\text{Olsen-P} = 15.6\text{ mg kg}^{-1}$** ($0.47\,P_{\text{M3}} + 2.4$).
2. **`04-equipment-telemetry-vra` & `01-crop-physiology-ecophys`**:
   - **Barrenness & Planter Speed Alert (`GATE-VRA-3`)**: Running the planter at $3.9\text{ m s}^{-1}$ with $\text{CV}_{\text{spacing}} = 26\% > 20\%$ at $9.8\text{ plants m}^{-2}$ pushes late-emerging dominated plants below silking threshold ($\text{PGR}_{\text{barren}} = 1.0\text{ g plant}^{-1}\text{ d}^{-1}$), creating $8\text{--}12\%$ barren stalks that dominant neighbors cannot compensate for! Recommends slowing to $\le 2.5\text{ m s}^{-1}$ ($\text{CV} \le 16\%$).
   - **Reproductive Organ Heat-Shock Alert (`GATE-ECOPHYS-1`)**: At $T_{\text{air,max}} = 33^\circ\text{C}$ and $\text{SRAD} = 25\text{ MJ m}^{-2}\text{ d}^{-1}$, sunlit tassel/ear-tip organ temperature hits $T_{\text{organ}} \approx 36.8^\circ\text{C} > 35^\circ\text{C}$, trimming kernel weight and requiring adequate Phase-3 N so Specific Leaf Nitrogen stays above $\text{SLN} \ge 1.6\text{ g N m}^{-2}$ (preventing Rubisco self-cannibalization).
3. **`02-soil-biogeochem-nutrition`**:
   - Checks previous $4,842\text{ kg ha}^{-1}$ soybean N balance: at $\text{NHI} = 0.82$ and $\%\text{Ndfa} = 60\%$, net soil N credit is small or near zero ($\Delta N_{\text{legume}} = N_{\text{shoot}}[1.5(0.60) - 0.82] = +0.08\,N_{\text{shoot}}$ before post-harvest losses, or $-0.04\,N_{\text{shoot}}$ under the conservative $1.30$ belowground bound — the Soybean Bank-Account Illusion!), while fast labile $\text{POM-C} = 5.5\text{ g kg}^{-1}$ supplies the V6–V10 mineralization flush.
   - Applies **$85\%$ Exploitable Yield Ceiling ($Y_E$)** and synchronizes $65\%$ of N at V6–V10 rapid uptake to achieve $\text{RE}_N \approx 0.68$.

---

### Recipe 4: Tropical Cerrado Double-Crop Soybean–Maize Safrinha Under 85% Monsoon Cloud Cover (Brazil — Zones, SAR EnKF & Trafficability)
```text
/00-agro-router On our 420 ha talhão in Sorriso, Mato Grosso (-12.5°S, -55.7°W) on a Latossolo Vermelho Distrófico (clay = 540 g/kg, silt = 160 g/kg, sand = 300 g/kg, BD = 1.18 Mg/m3, SOC = 21 g/kg, pH 5.3, Mehlich-1 P = 9.5 mg/kg, Resin K = 68 mg/kg), optical Sentinel-2 has been 85% cloudy for 18 days. Sentinel-1 SAR shows mean VH = -13.9 dB, VV = -8.8 dB. Volumetric topsoil moisture after yesterday's storm is 0.34 m3/m3. Can our sprayer enter today, and how should we zone our VRA topdressing?
```
**What `agrostack` does automatically**:
1. **`00-agro-router`**: Translates Brazilian SiBCS *Latossolo Vermelho Distrófico* $\to$ WRB **`Rhodic Dystric Ferralsol`**, harmonizes `Mehlich-1 P = 9.5` (clay-buffered at $540\text{ g kg}^{-1}$ clay) $\to$ **$\text{Olsen-P} = 8.7\text{ mg kg}^{-1}$** ($r_P = 0.12$).
2. **`03-remote-sensing-geospatial`**: Masks cloudy Sentinel-2 pixels (`SCL 8/9/10`), switches to **Sentinel-1 C-band SAR Dual-Pol $\text{RVI}$** + EnKF assimilation, and delineates 3 contiguous **MULTISPATI-PCA + Fuzzy $c$-Means** management zones ($\text{FPI} \le 0.25, \text{NCE} \le 0.25$).
3. **`05-field-ops-logistics` (`GATE-OPS-1`)**: With $\text{OM} = 1.724 \times 2.1 = 3.62\%$, computes Atterberg Plastic Limit $\text{PL} = 14.22 + 0.005(54)^2 + 3.63(3.62) - 0.048(54)(3.62) = 32.6\%$ and gravimetric moisture $w = \frac{0.34}{1.18} \times 100 = 28.8\%$. Since $\frac{w}{\text{PL}} = 0.885$ is between $0.85$ and $0.90$, issues **`CAUTION_LOW_PRESSURE_TRACK_OR_CTF_ONLY`** and prescribes the **3-mm Hand Thread Test** before letting the sprayer off the headland.

---

### Recipe 5: Analyzing an On-Farm Strip Trial for Economic Crossover (Plasticity & Bayesian ROI)
```text
/00-agro-router We ran a 6-replicate mirror strip trial (A-B | B-A, 18m spreader width, 9m combine header) testing 140 vs 200 kg N/ha across our 3 zones. Paired yields (Control vs Enriched in kg/ha) from lowest to highest potential blocks were:
Block 1 (Zone 1 ridge): 6,800 vs 6,620
Block 2 (Zone 1 ridge): 7,400 vs 7,380
Block 3 (Zone 2 mid-slope): 8,100 vs 8,340
Block 4 (Zone 2 mid-slope): 8,900 vs 9,380
Block 5 (Zone 3 bottomland): 9,600 vs 10,310
Block 6 (Zone 3 bottomland): 10,200 vs 11,100
Grain price is $0.24/kg and the extra 60 kg N/ha costs $68/ha. Where should we adopt the 200 kg N/ha rate?
```
**What `agrostack` does automatically**:
1. **`06-on-farm-experiments-evals`**:
   - Computes break-even yield gain $\Delta Y_{\text{BE}} = \frac{68}{0.24} = +283.3\text{ kg ha}^{-1}$.
   - Fits a **Reaction Norm ($Y_{\text{treated}} = \alpha + b \cdot Y_{\text{control}}$)**: finds plasticity slope **$b = 1.321$** and **Environmental Crossover Yield $Y_{\text{crossover}} = 7,394\text{ kg ha}^{-1}$** (and **Economic Break-Even Environment Yield $Y_{\text{env,BE}} = 8,277\text{ kg ha}^{-1}$**).
   - Proves that on **Zone 1 ($<7,394\text{ kg ha}^{-1}$)**, the extra $60\text{ kg N ha}^{-1}$ averaged **$-100\text{ kg ha}^{-1}$** (blocks: $-180$ and $-20$; two blocks cannot establish haying-off), whereas on **Zone 3 ($>8,277\text{ kg ha}^{-1}$)** it gained $+805\text{ kg ha}^{-1}$ ($P(\text{Net Return} > 0) = 0.96$).
   - Emits a zone-specific VRA prescription that adopts $200\text{ kg N ha}^{-1}$ in Zone 3, keeps $140\text{ kg N ha}^{-1}$ in lower Zone 2, and flags lower rates on the Zone 1 ridge for testing, since nothing below $140\text{ kg N ha}^{-1}$ was trialled.
