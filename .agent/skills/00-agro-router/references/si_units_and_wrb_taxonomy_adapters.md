# Canonical SI Unit Conversions, Soil Extractant Harmonization & IUSS WRB 2022 Taxonomy Adapters

## 1. Canonical SI Agronomy Units & Regional Conversion Formulas

| Physical Quantity | Canonical SI Unit | Banned Imperial / Regional Input | Exact Conversion Formula to Canonical SI |
|---|---|---|---|
| Grain Yield (Maize / Sorghum / Rye, $56\text{ lb bu}^{-1}$) | $\text{kg ha}^{-1}$ | $\text{bu ac}^{-1}$ | $\text{kg ha}^{-1} = \text{bu ac}^{-1} \times 62.768$ |
| Grain Yield (Wheat / Soybean / Potato / Pea, $60\text{ lb bu}^{-1}$) | $\text{kg ha}^{-1}$ | $\text{bu ac}^{-1}$ | $\text{kg ha}^{-1} = \text{bu ac}^{-1} \times 67.251$ |
| Grain Yield (Barley, $48\text{ lb bu}^{-1}$) | $\text{kg ha}^{-1}$ | $\text{bu ac}^{-1}$ | $\text{kg ha}^{-1} = \text{bu ac}^{-1} \times 53.801$ |
| Grain Yield (Canola / Rapeseed, $50\text{ lb bu}^{-1}$) | $\text{kg ha}^{-1}$ | $\text{bu ac}^{-1}$ | $\text{kg ha}^{-1} = \text{bu ac}^{-1} \times 56.043$ |
| Grain Yield (Paddy Rice, $45\text{ lb bu}^{-1}$) | $\text{kg ha}^{-1}$ | $\text{bu ac}^{-1}$ | $\text{kg ha}^{-1} = \text{bu ac}^{-1} \times 50.438$ |
| Brazilian $60\text{-kg}$ Bags per Hectare | $\text{kg ha}^{-1}$ | $\text{sacas ha}^{-1}$ | $\text{kg ha}^{-1} = \text{sacas ha}^{-1} \times 60.0$ |
| Brazilian Sacas per Alqueire Paulista ($2.42\text{ ha}$) | $\text{kg ha}^{-1}$ | $\text{sacas alqueire}^{-1}$ | $\text{kg ha}^{-1} = \text{sacas} \times 24.793$ |
| Brazilian Sacas per Alqueire Mineiro/Goiano ($4.84\text{ ha}$) | $\text{kg ha}^{-1}$ | $\text{sacas alqueire}^{-1}$ | $\text{kg ha}^{-1} = \text{sacas} \times 12.397$ |
| Chinese Jin per Mu ($1\text{ jin} = 0.5\text{ kg}, 1\text{ ha} = 15\text{ mu}$) | $\text{kg ha}^{-1}$ | $\text{jin mu}^{-1}$ | $\text{kg ha}^{-1} = \text{jin mu}^{-1} \times 7.50$ |
| European / South Asian Metric Quintal per Hectare | $\text{kg ha}^{-1}$ | $\text{q ha}^{-1}$ | $\text{kg ha}^{-1} = \text{q ha}^{-1} \times 100.0$ |
| Mass Application Rate | $\text{kg ha}^{-1}$ | $\text{lb ac}^{-1}$ | $\text{kg ha}^{-1} = \text{lb ac}^{-1} \times 1.12085$ |
| Liquid Spray Volume | $\text{L ha}^{-1}$ | $\text{gal ac}^{-1}$ ($\text{GPA}$) | $\text{L ha}^{-1} = \text{GPA} \times 9.35396$ |
| Field Area | $\text{ha}$ | $\text{acres}$ | $\text{ha} = \text{acres} \times 0.404686$ |
| Water Depth / Rainfall / $ET$ | $\text{mm}$ | $\text{inches}$ | $\text{mm} = \text{inches} \times 25.4$ |
| Temperature | $^\circ\text{C}$ ($\text{degC}$) | $^\circ\text{F}$ or $\text{K}$ | $^\circ\text{C} = (^\circ\text{F} - 32) \times \frac{5}{9} = \text{K} - 273.15$ |
| Pressure / VPD / Nozzle / Soil Potential | $\text{kPa}$ | $\text{psi}$ or $\text{bar}$ | $\text{kPa} = \text{psi} \times 6.89476 = \text{bar} \times 100.0$ |
| Solar Radiation | $\text{MJ m}^{-2}\text{ d}^{-1}$ | $\text{W m}^{-2}$ (daily mean) or $\text{Langley}$ | $\text{MJ m}^{-2}\text{ d}^{-1} = \text{W m}^{-2} \times 0.0864 = \text{Ly} \times 0.04184$ |

### Oxide-to-Elemental Fertilizer Stoichiometry (IUPAC Atomic Weights)
- **Phosphorus**: $\text{Elemental P } (\text{kg ha}^{-1}) = \text{P}_2\text{O}_5 \times 0.43642 \quad \Longleftrightarrow \quad \text{P}_2\text{O}_5 = \text{P} \times 2.29137$
- **Potassium**: $\text{Elemental K } (\text{kg ha}^{-1}) = \text{K}_2\text{O} \times 0.83015 \quad \Longleftrightarrow \quad \text{K}_2\text{O} = \text{K} \times 1.20459$
- **Calcium / Magnesium / Sulfur**: $\text{Ca} = \text{CaO} \times 0.71469$; $\text{Mg} = \text{MgO} \times 0.60304$; $\text{S} = \text{SO}_3 \times 0.40049$

---

## 2. Soil Chemical Extractant Pedotransfer Harmonization

Before running QUEFTS stoichiometry, convert regional soil test P ($\text{mg kg}^{-1}$) to **Olsen-P equivalent ($\text{mg kg}^{-1}$)** and K to **1 M $\text{NH}_4\text{OAc}$-K equivalent ($\text{mg kg}^{-1}$)**. Linear extractant regressions vary by $>2\times$ across studies due to soil pH, texture, and carbonates ([doi:10.1016/j.geoderma.2021.115339](https://doi.org/10.1016/j.geoderma.2021.115339)): treat all conversions as approximate and prefer local calibrations built directly on the native lab extractant whenever available.

| Source Extractant | Regional Standard & Valid Range | Pedotransfer Equation to Harmonized **Olsen-P ($\text{mg kg}^{-1}$)** | K Harmonization to **$\text{NH}_4\text{OAc}$-K ($\text{mg kg}^{-1}$)** (Heuristic) |
|---|---|---|---|
| **Olsen** ($0.5\text{ M NaHCO}_3$, pH 8.5) | Global neutral / alkaline baseline | $\text{Olsen-P} = P_{\text{Olsen}}$ (exact) | — |
| **Mehlich-3** (Non-calcareous) | North America, Eastern Europe ($n=337, R^2=0.80$, [published](https://doi.org/10.1038/s41597-023-02022-4)) | $\text{Olsen-P} = 0.47 \times P_{\text{M3}} + 2.4$ | $K_{\text{NH4OAc}} = 0.92 \times K_{\text{M3}}$ |
| **Mehlich-3** (Calcareous) | Calcareous plains ($n=114, R^2=0.77$, [published](https://doi.org/10.1038/s41597-023-02022-4)) | $\text{Olsen-P} = 0.41 \times P_{\text{M3}} + 1.1$ | $K_{\text{NH4OAc}} = 0.92 \times K_{\text{M3}}$ |
| **Mehlich-1** (Double Acid) | Brazil Cerrado (Embrapa), SE USA (heuristic screening prior) | $\text{Olsen-P} = 0.58 \times P_{\text{M1}} \times \left(1 + 0.0012 \max(0, \text{clay}_{\text{g/kg}} - 200)\right) + 0.9$ | $K_{\text{NH4OAc}} = 1.05 \times K_{\text{M1}}$ |
| **Resin-P** (Anion-Exchange Resin, non-calcareous) | Brazil / Tropical standard ($\text{pH}\ 5.1\text{--}7.7, n=59, R^2=0.91$, [published](https://doi.org/10.1038/s41597-023-02022-4)) | $\text{Olsen-P} = 0.71 \times P_{\text{Resin}} + 0.1$ | $K_{\text{NH4OAc}} = 0.96 \times K_{\text{Resin}}$ |
| **Bray-1** ($0.03\text{ M NH}_4\text{F} + 0.025\text{ M HCl}$) | Non-calcareous acid-to-neutral soils ($\text{pH} < 7.0, n=436, R^2=0.82$, [published](https://doi.org/10.1038/s41597-023-02022-4)) | $\text{Olsen-P} = 0.49 \times P_{\text{Bray1}} + 3.1$ | — |
| **Bray-2** ($0.03\text{ M NH}_4\text{F} + 0.10\text{ M HCl}$) | Strongly weathered tropical acid soils (heuristic screening prior) | $\text{Olsen-P} = 0.36 \times P_{\text{Bray2}} + 0.8$ | — |
| **Colwell-P + PBI** ($16\text{-hr NaHCO}_3$) | Australia GRDC / CSIRO standard (heuristic screening prior) | $\text{Olsen-P} = 0.37 \times P_{\text{Colwell}} \times \left(\frac{\max(15, \text{PBI})}{100}\right)^{-0.28}$ | $K_{\text{NH4OAc}} = 0.95 \times K_{\text{Colwell}}$ |
| **CAL** (Calcium-Acetate-Lactate) | Germany, Austria, Central Europe (heuristic screening prior) | $\text{Olsen-P} = 0.55 \times P_{\text{CAL}} + 2.1$ | $K_{\text{NH4OAc}} = 1.08 \times K_{\text{CAL}}$ |

---

## 3. Cross-Taxonomy Soil Translation to IUSS World Reference Base (WRB 2022)

| Regional Taxonomy System | Regional Soil Order / Class | Harmonized **IUSS WRB 2022 Reference Soil Group** | Key Diagnostic Qualifiers & Pedogenic Constraint |
|---|---|---|---|
| **Brazilian SiBCS** (Embrapa) | *Latossolo Vermelho* / *Amarelo* | **`Ferralsol`** | `Rhodic` (Vermelho) / `Xanthic` (Amarelo); `Dystric` ($\text{BS}<50\%$) or `Alumic`. Very high sesquioxide P-fixation ($r_P=0.12$). |
| **Brazilian SiBCS** | *Argissolo* | **`Acrisol`** (or **`Lixisol`** if eutrophic) | Textural argic B horizon (`Bt`), low-activity clay; prone to erosion & subsoil $\text{Al}^{3+}$ barrier. |
| **Brazilian SiBCS** | *Nitossolo* | **`Nitisol`** | Shiny polyhedral peds (`Bnit`), high free Fe oxides, deep rootability despite P-fixation ($r_P=0.16$). |
| **Brazilian SiBCS** | *Neossolo Quartzarênico* | **`Arenosol`** | Deep quartz sand ($>700\text{ g kg}^{-1}$ sand); low PAWC & CEC, rapid N/K leaching. |
| **Brazilian SiBCS** | *Chernossolo* | **`Phaeozem`** / **`Chernozem`** | Dark mollic topsoil with high base status and near-saturated MAOM. |
| **Brazilian SiBCS** | *Vertissolo* / *Planossolo* / *Gleissolo* | **`Vertisol`** / **`Planosol`** / **`Gleysol`** | Smectitic shrink-swell (`Vertisol`), abrupt duplex pan (`Planosol`), or hydromorphic (`Gleysol`). |
| **USDA Soil Taxonomy** | *Oxisols* | **`Ferralsol`** | Kaolinitic/oxidic ferralic horizon ($\text{CEC}_{\text{clay}} < 16\text{ cmol(+)/kg}$). |
| **USDA Soil Taxonomy** | *Ultisols* | **`Acrisol`** (if $\text{CEC}_{\text{clay}} < 24$) / **`Alisol`** (if $\ge 24$) | Acidic argic horizon with low base saturation ($<50\%$). |
| **USDA Soil Taxonomy** | *Alfisols* | **`Luvisol`** (if $\text{CEC}_{\text{clay}} \ge 24$) / **`Lixisol`** (if $< 24$) | High-base-status argic subsoil horizon. |
| **USDA Soil Taxonomy** | *Mollisols* (*Udolls* / *Ustolls* / *Borolls*) | **`Phaeozem`** (*Udolls*) / **`Chernozem`** / **`Kastanozem`** | Mollic surface horizon rich in Ca-saturated humic MAOM. |
| **USDA Soil Taxonomy** | *Vertisols* / *Andisols* / *Spodosols* / *Histosols* | **`Vertisol`** / **`Andosol`** / **`Podzol`** / **`Histosol`** | Direct 1:1 diagnostic correspondence. |
| **USDA Soil Taxonomy** | *Aridisols* / *Inceptisols* / *Psamments* | **`Calcisol`** (or `Gypsisol`/`Solonchak`) / **`Cambisol`** / **`Arenosol`** | Arid carbonate/saline accumulation, incipient Bw, or sandy Entisol. |
| **Australian ASC** | *Vertosol* (Black / Grey / Brown) | **`Vertisol`** (`Pellic` / `Gleyic` / `Chromic`) | Cracking smectitic clay; narrow plastic-limit trafficability window. |
| **Australian ASC** | *Sodosol* | **`Solonetz`** | Abrupt texture-contrast duplex profile with sodic B horizon ($\text{ESP} \ge 6\%$, severe root/drainage barrier). |
| **Australian ASC** | *Kurosol* / *Chromosol* | **`Acrisol`** (*Kurosol*, $\text{pH}<5.5$) / **`Luvisol`** (*Chromosol*) | Duplex texture-contrast profiles characteristic of southern & eastern Australian grain belts. |
| **Australian ASC** | *Ferrosol* / *Kandosol* / *Calcarosol* / *Tenosol* | **`Nitisol`** / **`Ferralsol`** / **`Calcisol`** / **`Arenosol`** | High-Fe structured (*Ferrosol*), massive sesquioxidic (*Kandosol*), calcareous Mallee (*Calcarosol* — high boron/alkalinity). |
