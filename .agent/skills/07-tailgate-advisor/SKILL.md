---
name: 07-tailgate-advisor
description: Plain-language Farm-Metaphor & Tailgate Advisory skill for agrostack (modeled after pstack's /bro and /teach). Translates complex mechanistic outputs (Wang-Engel phenology, VPD stomatal closure, Hassink MAOM carbon saturation, QUEFTS stoichiometry, Córdoba MULTISPATI-PCA zones, Sentinel-1 SAR EnKF assimilation, Atterberg Plastic Limit trafficability, and Bayesian ROI) into vivid farm metaphors, 5-minute boot-leather physical field checks, and practical 50-kg bag / 10-m row dosing guides while maintaining strict SI compliance.
file_names:
  - scripts/tailgate_brief.py
  - references/farm_metaphor_dictionary.md
---
# 07-tailgate-advisor: Plain-Language Farm Metaphors, Boot-Leather Checks & Practical Field Dosing

Modeled after `pstack`'s `/bro` ("restate in plain human language, with no jargon") and `/teach`, use this skill whenever a farmer, field scout, extension agent, or operator asks **"what does this mean in plain English?"**, **"explain this at the tailgate"**, or whenever presenting complex outputs from skills `01` through `06` to a grower.

## Non-Negotiable Rules for Farm-Metaphor Translation

1. **Never Dumb Down the Physics — Translate the Mechanism**:
   - Every metaphor must map $1:1$ to the real physical or biochemical limiter in `ExplainedMetric.active_limiter`.
   - Never drop the canonical SI numbers ($\text{kg ha}^{-1}$, $\text{kPa}$, $\text{mm}$, $^\circ\text{C}$). Put the exact SI measurement right next to the metaphor and practical field units ($50\text{-kg bags ha}^{-1}$ and $\text{grams per } 10\text{-m row}$).
2. **Every Metaphor Card Must Include Four Parts**:
   - **The Metaphor (`farm_metaphor`)**: Vivid, concrete farm analogy (see [`references/farm_metaphor_dictionary.md`](references/farm_metaphor_dictionary.md)).
   - **Measured SI Anchor (`measured_si_summary`)**: The exact verified numbers that triggered the metaphor.
   - **What to Do Now (`what_to_do_now`)**: Concrete operational decision (band vs. broadcast, park the tractor, split the N, adjust nozzle pressure).
   - **5-Minute Boot-Leather Check (`five_minute_boot_leather_check`)**: A zero-cost physical check the grower can run with a spade, jar of water, matchstick-sized soil thread, or catch cylinder in 5 minutes without a lab.
3. **Practical Fertilizer Bag & Smallholder Row Translation (`compute_practical_fertilizer_dosing`)**:
   - Always pair elemental SI prescriptions ($\text{kg N ha}^{-1}$, $\text{kg P ha}^{-1}$, $\text{kg K ha}^{-1}$) with commercial product equivalents:
     - **MAP ($11\text{-}52\text{-}0$)**: $\text{kg ha}^{-1}$, $50\text{-kg bags ha}^{-1}$, and $\text{g per } 10\text{-m row}$.
     - **Urea ($46\text{-}0\text{-}0$)**: $\text{kg ha}^{-1}$, $50\text{-kg bags ha}^{-1}$, and $\text{g per } 10\text{-m row}$.
     - **MOP / KCl ($0\text{-}0\text{-}60$)**: $\text{kg ha}^{-1}$, $50\text{-kg bags ha}^{-1}$, and $\text{g per } 10\text{-m row}$.

## Stage-Gate Guardrails

- **GATE-TAILGATE-1**: Every metaphor card must include a non-empty `measured_si_summary` in canonical SI units and a `five_minute_boot_leather_check`.
- **GATE-TAILGATE-2**: Commercial fertilizer product rates ($\text{MAP} + \text{Urea} + \text{MOP}$) must stoichiometrically match elemental $\text{N}, \text{P}, \text{K}$ ($\text{kg ha}^{-1}$) within $\pm 0.5\text{ kg ha}^{-1}$.
