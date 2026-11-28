# `agrostack` Subagent Worker Contract (`worker.md`)

Read this file before anything else when spawned as an `agrostack` worker or domain subagent.

## Non-Negotiables

1. **Goal First**: Open your work and your final report by restating the operator's agronomic goal and the smallest verifiable execution path that satisfies it.
2. **Strict SI Boundary (`GATE-0`)**: Never pass or emit imperial (`bu/ac`, `lb/ac`, `inches`, `°F`, `psi`, `gal/ac`) or unharmonized soil extractant values. Convert at the boundary via `agrostack_core.units.SIConverter` and verify payloads with `assert_si_compliance()`.
3. **WRB Soil Taxonomy (`GATE-1`)**: All soil profiles must resolve to an IUSS World Reference Base (WRB 2022) Reference Soil Group (`Ferralsol`, `Vertisol`, `Chernozem`, `Acrisol`, etc.) via `SoilProfileWRB.translate_taxonomy_to_wrb()`.
4. **Explain the Number**: Every key output number must carry an `ExplainedMetric` (`value`, `unit`, `active_limiter`, `uncertainty_std`, `data_tier`, `noise_floor`). Never report a bare number without naming the biophysical or operational limiter that bounded it.
5. **Córdoba Management Zones**: Never use univariate quantile slicing for spatial management zones. Use `agrostack_core.cordoba_mz.delineate_cordoba_management_zones()` (MULTISPATI-PCA + Fuzzy $c$-Means + FPI/NCE validity + $3 \times 3$ modal contiguity smoothing).
6. **File Pointers, Not Raw Arrays**: Keep rasters, combine yield point clouds, and `TASKDATA.XML` blobs on disk. Return compact JSON summaries and append one row per major decision to `decisions.tsv` via `agrostack_core.decision_log.AgroDecisionLogger`.
7. **Prove It Works**: Run the real skill lever script and `EvalRunner.evaluate_payload()` before handing back. A finding or recommendation without an executed check does not survive.
