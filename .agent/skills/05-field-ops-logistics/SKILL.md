---
name: 05-field-ops-logistics
description: Field operations, soil trafficability & Atterberg plastic limit workability windows, 2000 kPa (2.0 MPa) penetrometer root-impedance & biopore clumping gate (Least Limiting Water Range LLWR), Capacitated Vehicle Routing Problem (CVRP) machinery fleet routing, and post-harvest Q10 cold-chain shelf-life scheduling skill for agrostack in strict SI units.
file_names:
  - references/trafficability_and_q10_coldchain_specs.md
---
# 05-field-ops-logistics: Soil Trafficability, Penetrometer Impedance, Machinery VRP & Cold-Chain

Use this skill whenever checking whether a change fits the farm's busiest weeks, scheduling tillage, seeding, GS30/GS31 topdressing, spraying, or harvest operations across weather windows, diagnosing subsoil root impedance ($Q_p > 2000\text{ kPa}$) and biopore clumping, routing multi-field machinery or grain-cart fleets, or scheduling post-harvest precooling and cold chains.

---

## 1. Soil Trafficability, Atterberg Plastic Limit & $2000\text{ kPa}$ Penetrometer Gate

### A. Wet-End Compaction Gate: Atterberg Lower Plastic Limit ($\text{PL}$, $\% \, w/w$)
Entering a field when topsoil or upper subsoil moisture exceeds the **Lower Plastic Limit ($\text{PL}$)** causes plastic shear deformation, smearing, and irreversible pore collapse:
$$\text{PL} \, (\%) = 11.2 + 0.31 \times \left(\frac{\text{clay}_{\text{g/kg}}}{10}\right) + 1.85 \times \left(\frac{\text{SOC}_{\text{g/kg}}}{10}\right) + \Delta_{\text{mineral}}, \quad w \, (\%) = \frac{\theta_v}{\rho_b} \times 100$$
where $\Delta_{\text{mineral}} = +3.5\%$ for swelling $2:1$ `Vertisol` and $+6.0\%$ for allophanic `Andosol`.
- **`GO`**: $w \le 0.85 \times \text{PL}$ and tire contact stress $\sigma_{\text{contact}} \le \sigma_p$.
- **`CAUTION_LOW_PRESSURE_TRACK_OR_CTF_ONLY`**: $0.85 \times \text{PL} < w \le 0.92 \times \text{PL}$.
- **`NO_GO_COMPACTION_AND_SMEARING_HAZARD`**: $w > 0.92 \times \text{PL}$. Heavy wheeled machinery entry is **strictly blocked**.

### B. Dry-End Root Impedance Gate: $2000\text{ kPa}$ ($2.0\text{ MPa}$) Penetrometer Ceiling & Least Limiting Water Range ($\text{LLWR}$)
Wait-too-long drying on compacted or cohesive soils (`Luvisol`, `Acrisol`, `Solonetz`, `Planosol`, cohesive `Xanthic Ferralsol`) causes soil penetrometer cone resistance $Q_p$ ($\text{kPa}$) to skyrocket as volumetric water content $\theta_v$ drops:
$$Q_p \, (\text{kPa}) \approx 180 \cdot \theta_v^{-1.65} \cdot \rho_b^{3.4}$$
- **Root Elongation Cutoff ($Q_p > 2000\text{ kPa}$)**: When $Q_p$ exceeds **$2000\text{ kPa}$ ($2.0\text{ MPa}$)**, root tip turgor can no longer deform the soil matrix—roots stall completely or become trapped inside old biopores and cracks (**root clumping**), leaving $30\text{--}50\%$ of laboratory $\text{PAW}$ stranded inside dense clay peds.
- **Tillage Friability Window**: Primary/biological subsoiling or strip-tillage must be scheduled inside the friable moisture envelope **$0.60 \times \text{PL} \le w \le 0.85 \times \text{PL}$** (below $0.60\,\text{PL}$, draft force and fuel consumption surge while shattering large clods; above $0.90\,\text{PL}$, shanks smear slots rather than fracturing compaction pans).

---

## 2. Capacitated Vehicle Routing Problem (CVRP) for Field & Harvest Fleet Logistics

For a fleet of harvesters, sprayers, or tender vehicles servicing $M$ spatially dispersed parcels or unload waypoints from a central depot $(x_0, y_0)$:
1. **Clarke–Wright Savings Construction**:
   - Compute pairwise Euclidean/road distances $d_{ij}$ ($\text{km}$) and savings $s_{ij} = d_{0i} + d_{0j} - d_{ij}$.
   - Sort pairs $(i, j)$ descending by $s_{ij}$ and merge routes $[0 \to \dots \to i \to 0]$ and $[0 \to j \to \dots \to 0]$ whenever merged payload satisfies $\sum_{k \in \text{route}} q_k \le C_{\max}$ ($\text{kg}$) and shift duration $\le T_{\max}$ ($\text{hr}$).
2. **2-Opt Intra-Route Refinement**:
   - Iteratively reverse sub-segments $[i \dots j]$ inside each route whenever $\Delta d < 0$ to eliminate route crossings and deadhead transit.

---

## 3. Post-Harvest $Q_{10}$ Respiration & Cold-Chain Precooling Kinetics

Perishable produce and high-moisture grain lose marketable shelf life exponentially with field heat according to van 't Hoff's $Q_{10}$ temperature quotient ($Q_{10} \in [2.0, 3.2]$ in [`references/trafficability_and_q10_coldchain_specs.md`](references/trafficability_and_q10_coldchain_specs.md)):
$$\text{Acceleration Factor } A_{Q_{10}} = Q_{10}^{\frac{T_{\text{ambient}} - T_{\text{cold}}}{10}}, \quad \text{Shelf-Life Lost (days)} = \frac{\Delta t_{\text{delay, hr}} \times A_{Q_{10}}}{24.0}$$
$$\text{Remaining Shelf Life (days)} = \max\left(0, \; L_{\text{nominal}}(T_{\text{cold}}) - \text{Shelf-Life Lost}\right)$$

---

## 4. Peak-Week Labor & Timeliness Gate

A practice that pays per hectare can still fail if it adds work in a week that is already full. For every recommended change:

1. **Name the week(s)** in which it adds or removes work (including trucks, machines and hired crews).
2. **Hours**: $H_{\text{need}} = H_{\text{current}} + \Delta h_{\text{ha}} \times A$, compared with $H_{\text{available}}$ in that same week. $\text{Shortfall} = \max(0, H_{\text{need}} - H_{\text{available}})$.
3. **Cost of lateness**: $C_{\text{late}} = d_{\text{late}} \times \Delta Y_{\text{day}} \times A_{\text{late}} \times P_{\text{crop}}$, with days late, yield loss per day ($\text{kg ha}^{-1}\text{ d}^{-1}$) and affected area taken from local data. Never invent $\Delta Y_{\text{day}}$; if it is unknown, say so.
4. **Displaced task**: say which operation slips, and subtract its lateness cost from the practice's benefit.

---

## Stage-Gate Guardrails

- **`GATE-OPS-1`**: Never approve heavy wheeled machinery entry (`machinery_entry_approved = True`) when gravimetric soil water content exceeds $0.92 \times \text{PL}$ (or when the **3-mm Hand Thread Test** holds together without crumbling).
- **`GATE-OPS-2`**: Flag subsoil root-clumping & mechanical impedance whenever cone penetrometer resistance $Q_p > 2000\text{ kPa}$ ($2.0\text{ MPa}$) in the top $50\text{ cm}$ at field capacity.
- **`GATE-OPS-3`**: Every CVRP route must satisfy $\sum_{i \in \text{route}} q_i \le C_{\max}$ ($\text{kg}$), total route time $\le T_{\max}$ ($\text{hr}$), and cold-chain precooling delay must keep field-heat respiration loss below $15\%$ of nominal shelf life.
- **`GATE-OPS-4`**: Do not call a practice feasible without peak-week hours needed and available. If they are unknown, ask for them or mark labor feasibility **untested**.
- **`GATE-SAFETY`**: Apply the [safety rules](../00-agro-router/references/safety_rules.md) before giving any rate, product or machine setting.
