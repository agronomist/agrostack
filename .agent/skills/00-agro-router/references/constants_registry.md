# Constants Registry

Covers the main constants that drive rates and field decisions. It is not yet complete.

- `exact`: follows from definitions or stoichiometry.
- `published`: checked against the linked source, valid only in the stated range.
- `heuristic`: not verified against a source. Treat as a prior and calibrate locally. This does not mean it is wrong.

| ID | Where | Constant | Drives | Status | Source | Valid range |
|---|---|---|---|---|---|---|
| K01 | si_units | Oxide to element factors | all fertilizer rates | exact | IUPAC atomic weights | any |
| K02 | si_units | Unit and bushel conversions | all inputs | exact | unit definitions | stated test weight |
| K03 | 07 | Product rate from nutrient content | bag and row doses | exact | stoichiometry | stated grade |
| K04 | 02 | Maize critical N curve 3.4 W^-0.37 | N status | published | https://doi.org/10.1023/A:1004783431055 | irrigated maize, W 1-22 Mg/ha; 3.4 below 1 |
| K05 | si_units | Soil P and K extractant regressions | P and K rates | heuristic | some rows name a paper; not checked | unknown |
| K06 | 02 reference | Fertilizer recovery r_N, r_P, r_K by soil group | N, P, K rates | heuristic | none given | unknown |
| K07 | 02 reference | QUEFTS a and d envelopes | N, P, K rates | heuristic | none given | unknown |
| K08 | 02 | Soil N supply coefficients 3.2 and 14.5 | N rate | heuristic | none given | unknown |
| K09 | 02 | Target yield 0.80-0.85 of water-limited or potential | N, P, K rates | heuristic | not checked | unknown |
| K10 | 02 | N split 25-30 / 60-65 / 0-10 percent | N timing | heuristic | none given | unknown |
| K11 | 02 | Non-responsive soil and Al saturation thresholds | blocks NPK | heuristic | none given | unknown |
| K12 | 02 | Legume N fixation limits and 1.30 belowground factor | N credit | heuristic | none given | unknown |
| K13 | 06 | Value-cost ratio 2.0 and 3.0 | purchase decision | heuristic | not checked | smallholder |
| K14 | 06 | Micro-dose 2-3 g per hill | smallholder rate | heuristic | none given | depends on plant spacing |
| K15 | router | Data tier multipliers 1.85 and 1.35 | uncertainty | heuristic | none given | unknown |
| K16 | 01 | Kernel set and barrenness thresholds | seeding rate | heuristic | none given | unknown |
| K17 | 04 | Mean plant growth rate floor 1.45 g per plant per day | seeding rate | heuristic | none given | maize |
| K18 | 05 | Plastic limit regression and 0.92 gate | field entry | heuristic | none given | unknown |
| K19 | 05 | Penetrometer equation and 2000 kPa limit | tillage, rooting | heuristic | none checked | unknown |
| K20 | 03 | LAI and soil water retrievals from optical and radar | zone and model inputs | heuristic | none given | unknown |
| K21 | 02 | N balance example references: NUE 0.50-0.90, output >80, surplus <80 kg N/ha/yr | N balance reading | published | https://www.eunep.com/wp-content/uploads/2023/12/NUE-Guidance-Document.pdf | illustrative example cropping system; not a local target |
