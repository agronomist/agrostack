# Spatially Explicit On-Farm Experimentation (OFE) & Bayesian ROI Reference

## 1. Equipment Swath Alignment Matrix for Strip Trials

| Implement Width $w_{\text{imp}}$ ($\text{m}$) | Combine Header Width $w_{\text{harv}}$ ($\text{m}$) | Least Common Multiple Strip Width $w_{\text{strip}}$ ($\text{m}$) | Pure Core Harvest Passes per Strip | Guard/Border Passes Discarded |
|---|---|---|---|---|
| $12.0$ (24-row planter / boom) | $6.0$ (12-row head) | $12.0$ | $1$ center pass ($6.0\text{ m}$) | $2 \times 3.0\text{ m}$ edges |
| $18.0$ (36-row planter / spreader) | $9.0$ (18-row head) | $18.0$ | $1$ center pass ($9.0\text{ m}$) | $2 \times 4.5\text{ m}$ edges |
| $24.0$ (broadacre boom) | $12.0$ (40-ft draper) | $24.0$ | $1$ center pass ($12.0\text{ m}$) | $2 \times 6.0\text{ m}$ edges |
| $2.0$ (smallholder 4-row / manual) | $2.0$ (manual quadrat / plot reaper) | $4.0$ | $1$ center quadrat ($2.0\text{ m}$) | $2 \times 1.0\text{ m}$ border rows |

## 2. Bayesian Agronomic Decision Thresholds

| Posterior Probability $P(\text{Net Return} > 0)$ | Risk-Adjusted Agronomic Recommendation |
|---|---|
| $P(\text{NR} > 0) \ge 0.85$ | **ADOPT FULL FIELD**: Strong positive expected return; update next season's baseline VRA curve. |
| $0.65 \le P(\text{NR} > 0) < 0.85$ | **ADOPT IN HIGH-RESPONSE ZONES ONLY**: Restrict treatment to responsive WRB soil/vigor zones and re-test. |
| $0.40 \le P(\text{NR} > 0) < 0.65$ | **INCONCLUSIVE / RETAIN BASELINE**: Marginal yield gain does not reliably cover input cost $\Delta C$. |
| $P(\text{NR} > 0) < 0.40$ | **REJECT TREATMENT**: Input dose is unprofitable or causes yield penalty; lower application rate. |
