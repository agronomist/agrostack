# Playbook: Adversarial Agronomic Interrogation (`/interrogate`) & Decision Trail (`/show-me-your-work`)

Modeled after `pstack`'s `/interrogate` and `/show-me-your-work`, every major agronomic prescription or operational schedule must be stress-tested against three environmental adversaries before handoff, and logged to an append-only `decisions.tsv` trail.

---

## 1. Three Mandatory Environmental Adversaries (`/interrogate`)

Before finalizing a fertilizer prescription, sowing density, or machinery schedule, test the recommendation against these three adversarial scenarios. Keep a finding only if the numerical calculation proves the recommendation breaks under that adversary:

### Adversary 1: `ADV-1-FLASH-DROUGHT-AND-HAYING-OFF` (Sadras & Angus Haying-Off Stress Test)
- **Perturbation**: During the critical stem-elongation / flowering window ($\text{TS--An}$), daytime $\text{VPD}$ spikes to $3.4\text{ kPa}$ and post-anthesis available water drops to $f_{\text{post}} = \frac{T_{\text{post}}}{T_{\text{total}}} = 0.18$ (total seasonal water supply $W_{\text{supply}} = 240\text{ mm}$).
- **Calculation**:
  1. Compute drought-capped water-limited yield via the Sadras–Angus boundary line:
     $$Y_{w,\text{drought}} = TE_{\text{VPD}=3.4} \times \max(0, \; W_{\text{supply}} - E_{\text{loss}})$$
  2. Compute maximum crop N sink at drought ceiling: $U_{N,\max} = \frac{Y_{w,\text{drought}}}{52.0}\text{ kg N ha}^{-1}$.
  3. **Pass/Fail Criterion**: If proposed upfront N exceeds $U_{N,\max} + 45\text{ kg N ha}^{-1}$, or if $\text{NNI}_{\text{anthesis}} > 1.0$ while $f_{\text{post}} < 0.25$, flag **Stranded N & Haying-Off Risk**.
  4. **Required Mitigation**: Cap Phase-1 ($\text{Em--TS}$ basal) N at $25\text{--}30\%$, and gate Phase-2 ($\text{GS30/GS31}$ Floret-Rescue) N on root-zone soil water $\ge 0.60 \times \text{PAWC}$ and only in Córdoba zones above the **Sadras Environmental Crossover Yield ($Y_{\text{crossover}}$)**.

### Adversary 2: `ADV-2-CONVECTIVE-STORM-PLASTIC-LIMIT-LOCKOUT` (Trafficability Compaction Stress Test)
- **Perturbation**: A $40\text{ mm}$ rain event raises topsoil ($0\text{--}20\text{ cm}$) volumetric water content to $\theta_v = 0.38\text{ m}^3\text{ m}^{-3}$ right before the scheduled topdressing or fungicide pass.
- **Calculation**:
  1. Compute gravimetric water content: $w = \frac{\theta_v}{\rho_b} \times 100$ ($\%$).
  2. Compute Atterberg Lower Plastic Limit: $\text{PL} = 11.2 + 0.31(\%\text{clay}) + 1.85(\%\text{SOC})$ ($+3.5\%$ if `Vertisol`, $+6.0\%$ if `Andosol`).
  3. **Pass/Fail Criterion**: If $w > 0.92 \times \text{PL}$, ground wheeled machinery entry is **BLOCKED (`NO_GO_COMPACTION_HAZARD`)**.
  4. **Required Mitigation**: Delay ground entry until $w \le 0.92 \times \text{PL}$ (verified by the **3-mm Hand Thread Test**), or switch to aerial/drone application or ultra-low-ground-pressure tracks ($< 55\text{ kPa}$).

### Adversary 3: `ADV-3-BOOTING-HEAT-WAVE-CARPEL-SHRINKAGE` (Slafer & Calderini Pre-Anthesis Ovary Stress Test)
- **Perturbation**: Mean temperature during the 10-day booting-to-anthesis window ($\text{late TS--An}$) rises $6^\circ\text{C}$ above optimum ($>23^\circ\text{C}$ in temperate cereals; $>31^\circ\text{C}$ in maize).
- **Calculation**:
  1. Apply Calderini, Savin & Slafer (1999) maternal carpel/ovary weight penalty:
     $$GW_{\text{pot,heat}} = GW_{\text{pot,opt}} \times \max\left(0.72, \; 1.0 - 0.022 \times (T_{\text{boot}} - T_{\text{boot,opt}})\right)$$
  2. **Pass/Fail Criterion**: Even if post-anthesis grain-filling weather is cool and wet, realized grain weight is permanently capped by $GW_{\text{pot,heat}}$ because annual crops are sink-limited post-anthesis (Borrás, Slafer & Otegui 2004).

---

## 2. Append-Only Seasonal Decision Trail (`decisions.tsv` — `/show-me-your-work`)

For multi-turn or seasonal management runs, maintain an append-only `decisions.tsv` table with six single-line columns (`ts`, `phase`, `decision`, `why`, `evidence`, `result`). Never edit or delete prior rows; supersede a changed call with a new row:

```text
ts	phase	decision	why	evidence	result
2026-11-27T14:00:00Z	03-eo-fusion	switched LAI retrieval to Sentinel-1 SAR RVI + delineated 3 Cordoba MULTISPATI-PCA zones	Sentinel-2 cloud cover was 88% in AEZ_1; sPC1 Moran's I=0.74, FPI=0.22, NCE=0.24	SCL_cloud=0.88, sigma0_VH=-13.8dB	3 contiguous zones delineated
2026-11-27T14:05:00Z	02-nutrition	split 150 kg N/ha into 45 kg basal (Em-TS) + 90 kg at GS31 (TS-An) + 15 kg booting	Slafer floret-rescue rule + Sadras C_WN=0.91 co-limitation on Rhodic Ferralsol	Mehlich1_P=9.5->Olsen_P=8.3 mg/kg, NNI=0.94	rescues F3/F4 florets, avoids haying-off
2026-11-27T14:10:00Z	05-field-ops	blocked wheeled tractor entry on Zone 3 bottomland	gravimetric SWC 26.8% exceeded 0.92 * Plastic Limit (25.3%)	theta_v=0.335, BD=1.25, PL=27.5%	NO_GO_COMPACTION_HAZARD
```
