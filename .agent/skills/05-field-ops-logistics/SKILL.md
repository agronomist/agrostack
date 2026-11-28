---
name: 05-field-ops-logistics
description: Field operations, soil trafficability & Atterberg plastic limit workability windows, Capacitated Vehicle Routing Problem (CVRP) machinery fleet routing, and post-harvest Q10 cold-chain shelf-life scheduling skill for agrostack in strict SI units.
file_names:
  - references/trafficability_and_q10_coldchain_specs.md
---
# 05-field-ops-logistics: Soil Trafficability, Machinery VRP & Post-Harvest Cold-Chain Scheduling

Use this skill whenever scheduling tillage, seeding, GS30/GS31 topdressing, spraying, or harvest operations across weather windows, preventing irreversible subsoil compaction, routing multi-field machinery or grain-cart fleets, or scheduling post-harvest precooling and cold chains.

---

## 1. Soil Trafficability & Atterberg Plastic Limit Workability Gate

Entering a field when topsoil or upper subsoil moisture exceeds the **Lower Plastic Limit ($\text{PL}$, gravimetric $\% \, w/w$)** causes plastic shear deformation, smearing, and irreversible pore collapse:

1. **Pedotransfer Atterberg Lower Plastic Limit ($\text{PL}$, $\% \, w/w$)**:
   $$\text{PL} \, (\%) = 11.2 + 0.31 \times \left(\frac{\text{clay}_{\text{g/kg}}}{10}\right) + 1.85 \times \left(\frac{\text{SOC}_{\text{g/kg}}}{10}\right) + \Delta_{\text{mineral}}$$
   where $\Delta_{\text{mineral}} = +3.5\%$ for swelling $2:1$ `Vertisol` and $+6.0\%$ for allophanic `Andosol` ($0\%$ otherwise).
2. **Gravimetric Water Content & Contact Stress**:
   - Convert volumetric water content $\theta_v$ ($\text{m}^3\text{ m}^{-3}$) to gravimetric water content:
     $$w \, (\%) = \frac{\theta_v}{\rho_b \, (\text{Mg m}^{-3})} \times 100$$
   - Tire/track ground contact stress ($\text{kPa}$) vs. moisture-dependent soil preconsolidation stress $\sigma_p$ ($\text{kPa}$):
     $$\sigma_{\text{contact}} \approx 1.12 \, P_{\text{inflation, kPa}} + 0.45 \, F_{\text{wheel, kN}}, \quad \sigma_p \approx \max\left(35.0, \; 145.0 \exp\left(-0.92 \max\left(0, \frac{w}{\text{PL}} - 0.55\right)\right)\right)$$
3. **Three-Tier Trafficability Decision Gate**:
   - **`GO`**: $w \le 0.85 \times \text{PL}$ and $\sigma_{\text{contact}} \le \sigma_p$.
   - **`CAUTION_LOW_PRESSURE_TRACK_OR_CTF_ONLY`**: $0.85 \times \text{PL} < w \le 0.92 \times \text{PL}$.
   - **`NO_GO_COMPACTION_AND_SMEARING_HAZARD`**: $w > 0.92 \times \text{PL}$. Heavy wheeled machinery entry is **strictly blocked**.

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

## Stage-Gate Guardrails

- **`GATE-OPS-1`**: Never approve heavy wheeled machinery entry (`machinery_entry_approved = True`) when gravimetric soil water content exceeds $0.92 \times \text{PL}$ (or when the **3-mm Hand Thread Test** holds together without crumbling).
- **`GATE-OPS-2`**: Every CVRP route must satisfy $\sum_{i \in \text{route}} q_i \le C_{\max}$ ($\text{kg}$) and total route time $\le T_{\max}$ ($\text{hr}$).
- **`GATE-OPS-3`**: Cold-chain precooling delay must keep cumulative field-heat respiration loss below $15\%$ of nominal shelf life.
