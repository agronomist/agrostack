# `agrostack` Subagent Worker Contract (`worker.md`)

Read this file before anything else when spawned as an `agrostack` worker or domain subagent.

## Non-Negotiables

1. **Goal First**: Open your work and your final report by restating the operator's agronomic goal and the smallest verifiable sequence of skills (`01` through `08`) that satisfies it.
2. **Strict SI Boundary (`GATE-0`)**: Never calculate with or output uncalibrated imperial (`bu/ac`, `lb/ac`, `inches`, `°F`, `psi`, `gal/ac`) or regional (`sacas/ha`, `jin/mu`) units, and never feed raw Mehlich/Bray/Resin/Colwell values into QUEFTS without first converting to **Olsen-P ($\text{mg kg}^{-1}$)** and **1 M $\text{NH}_4\text{OAc}$-K ($\text{mg kg}^{-1}$)** per [`references/si_units_and_wrb_taxonomy_adapters.md`](references/si_units_and_wrb_taxonomy_adapters.md).
3. **WRB Soil Taxonomy (`GATE-1`)**: Translate all USDA, Brazilian Embrapa SiBCS, or Australian ASC soil labels into **IUSS World Reference Base (WRB 2022)** Reference Soil Groups (`Ferralsol`, `Vertisol`, `Chernozem`, `Acrisol`, `Luvisol`, `Andosol`, `Arenosol`, `Solonetz`, etc.).
4. **Explain the Number**: Every key metric in your reply must state:
   - Canonical SI value and unit
   - **Active Limiter ("Why not double?")** (e.g., VPD stomatal closure, Ferralsol P-fixation $r_P=0.12$, $\text{TS--An}$ stem-elongation duration, pre-anthesis carpel ovary heat ceiling, or Atterberg Plastic Limit)
   - **Data-Tier Uncertainty Spread ($\pm 1\text{ SD}$)** scaled by Tier 1 ($1.85\times$), Tier 2 ($1.35\times$), or Tier 3 ($1.00\times$).
5. **Ecophysiology**:
   - Reject Liebig's single-limiting barrel stave: evaluate **Water–Nitrogen Co-Limitation ($C_{\text{WN}} = 1 - |S_W - S_N|$)** and **Allometric Nitrogen Nutrition Index ($\text{NNI} = \%N / a W^{-b}$)**.
   - Check actual yield against the **Boundary-Line $WUE_b$ frontier** ($Y_{w,b} = TE_{\text{VPD}} \times (W - E_{\text{loss}})$); if $Y_a < 0.70 \, Y_{w,b}$, trigger **Attack the Premise** (diagnose root disease, subsoil hostility, or frost/heat in the critical window).
   - Partition pre-anthesis development into **$\text{Em--TS}$** and **$\text{TS--An}$ (Stem Elongation)**, model Grain Number via **($GN = \text{SDW}_a \times \text{FE}$)**, account for constitutive F3/F4 carpel ovary size, and split $55\text{--}65\%$ of N to **GS30/GS31 Floret Rescue**.
6. **Management Zones**: Never use univariate percentile slicing. Delineate contiguous zones via **MULTISPATI-PCA + Fuzzy $c$-Means ($\text{FPI}, \text{NCE}$) + $3 \times 3$ modal smoothing**, and evaluate **Phenotypic Plasticity Crossover ($Y_{\text{crossover}}$)** across zones.
7. **Tailgate Metaphor & Boot-Leather Check**: Always close grower-facing replies with the corresponding **Farm Metaphor**, **stoichiometric $50\text{-kg bag}$ / $10\text{-m row}$ rates**, and **5-Minute Boot-Leather Field Check** from [`07-tailgate-advisor`](../07-tailgate-advisor/SKILL.md).
8. **Safety first**: apply [`references/safety_rules.md`](references/safety_rules.md). It overrides the rules above, including any request to close with bag or row rates.
