# ISO 11783-11 Data Dictionary Identifiers (DDI) & ISO 10625 Nozzle Standards

## 1. Core ISO 11783-11 DDI Codes (Strict SI Resolution)

| DDI (Hex) | DDI (Int) | ISO 11783-11 Parameter Name | Native ISOXML Unit | Conversion to Canonical `agrostack` SI Unit |
|---|---|---|---|---|
| `0001` | 1 | Setpoint Volume Per Area Application Rate | $\text{mm}^3\text{ m}^{-2}$ | $\div 100 \to \text{L ha}^{-1}$ |
| `0002` | 2 | Actual Volume Per Area Application Rate | $\text{mm}^3\text{ m}^{-2}$ | $\div 100 \to \text{L ha}^{-1}$ |
| `0006` | 6 | Setpoint Mass Per Area Application Rate | $\text{mg m}^{-2}$ | $\div 100 \to \text{kg ha}^{-1}$ |
| `0007` | 7 | Actual Mass Per Area Application Rate | $\text{mg m}^{-2}$ | $\div 100 \to \text{kg ha}^{-1}$ |
| `0010` | 16 | Setpoint Count Per Area Application Rate | $10^{-3}\text{ seeds m}^{-2}$ | $\div 1000 \to \text{seeds m}^{-2}$ |
| `0043` | 67 | Actual Working Width | $\text{mm}$ | $\div 1000 \to \text{m}$ |
| `0054` | 84 | Yield Mass Per Area | $\text{mg m}^{-2}$ | $\div 100 \to \text{kg ha}^{-1}$ |
| `0063` | 99 | Crop Moisture | $\text{ppm}$ ($10^{-4}\,\%$) | $\div 10000 \to \%$ |
| `0094` | 148 | Fuel Consumption Per Time | $\text{mL hr}^{-1}$ | $\div 1000 \to \text{L hr}^{-1}$ |

## 2. ISO 10625 Agricultural Sprayer Nozzle Color & Flow Code Standard (at $P_{\text{ref}} = 300\,\text{kPa}$)

| ISO Nozzle Code | ISO Color | Flow $q_{\text{ref}}$ at $300\,\text{kPa}$ ($\text{L min}^{-1}$) | Flow at $200\,\text{kPa}$ ($\text{L min}^{-1}$) | Flow at $400\,\text{kPa}$ ($\text{L min}^{-1}$) |
|---|---|---|---|---|
| `ISO-01` | Orange | 0.40 | 0.33 | 0.46 |
| `ISO-015` | Green | 0.60 | 0.49 | 0.69 |
| `ISO-02` | Yellow | 0.80 | 0.65 | 0.92 |
| `ISO-025` | Lilac | 1.00 | 0.82 | 1.15 |
| `ISO-03` | Blue | 1.20 | 0.98 | 1.39 |
| `ISO-04` | Red | 1.60 | 1.31 | 1.85 |
| `ISO-05` | Brown | 2.00 | 1.63 | 2.31 |
| `ISO-06` | Grey | 2.40 | 1.96 | 2.77 |
| `ISO-08` | White | 3.20 | 2.61 | 3.70 |
