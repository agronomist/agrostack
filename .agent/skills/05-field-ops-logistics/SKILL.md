---
name: 05-field-ops-logistics
description: Field operations, soil trafficability & Atterberg plastic limit workability windows, Capacitated Vehicle Routing Problem (CVRP) machinery fleet routing, and post-harvest Q10 cold-chain shelf-life scheduling skill for agrostack in strict SI units.
file_names:
  - scripts/field_ops_scheduler.py
  - references/trafficability_and_q10_coldchain_specs.md
---
# 05-field-ops-logistics: Soil Trafficability, Machinery VRP & Post-Harvest Cold-Chain Scheduling

Use this skill whenever scheduling tillage, seeding, spraying, or harvest operations across weather windows, preventing irreversible subsoil compaction, routing multi-field machinery or grain-cart fleets, or scheduling post-harvest precooling and cold chains.

## 1. Soil Trafficability & Atterberg Plastic Limit Workability Gate

Entering a field when topsoil or upper subsoil moisture exceeds the **Lower Plastic Limit ($\text{PL}$, gravimetric $\%$)** causes plastic shear deformation, smearing, and irreversible pore collapse:
1. **Pedotransfer Atterberg Plastic Limit ($\text{PL}$, $\%\,w/w$)**:
   $$\text{PL} \, (\%) = 11.2 + 0.31 \times (\%\,\text{clay}) + 1.85 \times (\%\,\text{SOC})$$
   (with swelling $2:1$ `Vertisol` and allophanic `Andosol` modifiers).
2. **Trafficability Safety Threshold**:
   - Convert volumetric water content $\theta_v$ ($\text{m}^3\text{ m}^{-3}$) to gravimetric water content $w = \frac{\theta_v}{\rho_b} \times 100$ ($\%$).
   - **GO Window**: $w \le 0.85 \times \text{PL}$ and Tire/Track Ground Contact Stress $\sigma_{\max} < \text{Preconsolidation Stress } \sigma_p$ ($\text{kPa}$).
   - **CAUTION (Low-Pressure Track / CTF Only)**: $0.85 \times \text{PL} < w \le 0.92 \times \text{PL}$.
   - **NO-GO (Compaction Block)**: $w > 0.92 \times \text{PL}$. `EvalRunner` blocks machinery entry when $w > 0.92 \times \text{PL}$.

## 2. Capacitated Vehicle Routing Problem (CVRP) for Field & Harvest Fleet Logistics

For a fleet of harvesters, sprayers, or tender vehicles servicing $M$ spatially dispersed parcels or unload waypoints:
- Compute geodesic pairwise distances ($\text{km}$) and hopper/tank demand ($\text{kg}$ or $\text{L}$).
- Construct initial routes via **Clarke-Wright Savings Heuristic** ($s_{ij} = d_{0i} + d_{0j} - d_{ij}$) respecting vehicle payload capacity $C_{\max}$ ($\text{kg}$) and working shift duration $T_{\max}$ ($\text{hr}$).
- Refine each route with **2-Opt Intra-Route Local Search** to minimize non-working road transit and turnaround idle time.

## 3. Post-Harvest $Q_{10}$ Respiration & Cold-Chain Precooling Kinetics

Perishable produce and high-moisture grain lose marketable shelf life exponentially with field heat according to van 't Hoff's $Q_{10}$ temperature coefficient ($Q_{10} \in [2.0, 3.2]$):
$$R(T) = R(T_{\text{ref}}) \times Q_{10}^{\frac{T - T_{\text{ref}}}{10}}$$
Cumulative shelf-life loss during a field-to-precooler delay $\Delta t_{\text{delay}}$ ($\text{hr}$) at ambient temperature $T_{\text{amb}}$ ($\text{degC}$) reduces remaining storage life at cold-chain target temperature $T_{\text{cold}}$ ($\text{degC}$).

## Stage-Gate Guardrails

- **GATE-OPS-1**: Never approve heavy machinery entry (`machinery_entry_approved = True`) when gravimetric soil water content exceeds $0.92 \times \text{PL}$.
- **GATE-OPS-2**: Every CVRP route must satisfy $\sum_{i \in \text{route}} q_i \le C_{\max}$ ($\text{kg}$) and total route time $\le T_{\max}$ ($\text{hr}$).
- **GATE-OPS-3**: Cold-chain precooling delay must keep cumulative field-heat respiration loss below $12\%$ of total shelf life.
