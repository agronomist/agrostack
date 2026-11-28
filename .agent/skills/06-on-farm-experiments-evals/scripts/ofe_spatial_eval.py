#!/usr/bin/env python3
"""Spatially Explicit On-Farm Experimentation (OFE), Moran's I, Ordinary Kriging & Bayesian ROI Engine.

Implements:
1. Spatially balanced Latin-square / systematic mirror strip-trial design aligned with implement and harvester swaths (m)
2. Global Moran's I spatial autocorrelation statistic with inverse-distance weights and Z-score test
3. Spherical variogram + 1D/2D Ordinary Kriging predictor with Lagrange multiplier unbiasedness constraint
4. Spatial Generalized Least Squares (GLS) / detrended treatment effect estimator and Conjugate Bayesian ROI calculator
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def design_spatially_balanced_strip_trial(
    treatment_rates_kg_ha: list[float],
    replicates: int = 4,
    implement_width_m: float = 18.0,
    harvester_header_width_m: float = 9.0,
    strip_length_m: float = 400.0,
) -> dict[str, Any]:
    """Generate a mirror-balanced strip trial design that cancels linear spatial fertility trends."""
    if len(treatment_rates_kg_ha) < 2:
        raise ValueError("At least 2 treatment rates are required for an on-farm strip trial.")
    if implement_width_m < harvester_header_width_m:
        raise ValueError("Implement width must be >= harvester header width for clean core pass harvesting.")

    # Use mirrored palindromic blocks (e.g. A-B-C | C-B-A | B-C-A | A-C-B) to orthogonalize against linear spatial gradients
    k_treat = len(treatment_rates_kg_ha)
    base_indices = list(range(k_treat))
    strip_layout: list[dict[str, Any]] = []

    for rep in range(replicates):
        if rep % 2 == 0:
            order = base_indices[rep % k_treat :] + base_indices[: rep % k_treat]
        else:
            shifted = base_indices[(rep - 1) % k_treat :] + base_indices[: (rep - 1) % k_treat]
            order = list(reversed(shifted))

        for pos_in_rep, t_idx in enumerate(order):
            strip_idx = len(strip_layout) + 1
            x_center_m = (strip_idx - 0.5) * implement_width_m
            rate = treatment_rates_kg_ha[t_idx]
            strip_layout.append(
                {
                    "strip_id": f"STRIP-{strip_idx:02d}",
                    "replicate_block": rep + 1,
                    "x_center_m": round(x_center_m, 2),
                    "strip_width_m": implement_width_m,
                    "core_harvest_swath_m": harvester_header_width_m,
                    "treatment_code": f"T{t_idx + 1}",
                    "rate_kg_ha": round(rate, 2),
                    "strip_area_ha": round((implement_width_m * strip_length_m) / 10000.0, 4),
                }
            )

    x_vals = np.array([s["x_center_m"] for s in strip_layout], dtype=float)
    r_vals = np.array([s["rate_kg_ha"] for s in strip_layout], dtype=float)
    corr_x_rate = float(np.corrcoef(x_vals, r_vals)[0, 1]) if np.std(r_vals) > 0 else 0.0

    return {
        "n_strips": len(strip_layout),
        "replicates": replicates,
        "treatment_rates_kg_ha": treatment_rates_kg_ha,
        "implement_width_m": implement_width_m,
        "harvester_header_width_m": harvester_header_width_m,
        "spatial_trend_orthogonality_r": round(corr_x_rate, 4),
        "spatial_balance_passed": abs(corr_x_rate) < 0.25,
        "strips": strip_layout,
    }


def compute_morans_i(
    coords_m: np.ndarray,
    values: np.ndarray,
    bandwidth_m: float = 75.0,
) -> dict[str, Any]:
    """Compute Global Moran's I spatial autocorrelation statistic with row-standardized inverse-distance weights."""
    n = int(values.size)
    if n < 5:
        raise ValueError("At least 5 spatial observations required to compute Moran's I.")

    y_dev = values - np.mean(values)
    denom = float(np.sum(y_dev**2))
    if denom < 1e-12:
        return {"morans_i": 0.0, "expected_i": round(-1.0 / (n - 1), 4), "z_score": 0.0, "spatially_autocorrelated": False}

    # Pairwise Euclidean distance matrix
    diff = coords_m[:, None, :] - coords_m[None, :, :]
    dist_mat = np.sqrt(np.sum(diff**2, axis=-1))

    # Inverse-distance weights within bandwidth_m (zero on diagonal)
    W = np.where((dist_mat > 0.0) & (dist_mat <= bandwidth_m), 1.0 / np.maximum(1.0, dist_mat), 0.0)
    row_sums = np.sum(W, axis=1, keepdims=True)
    W = np.where(row_sums > 0, W / np.maximum(1e-12, row_sums), 0.0)
    w_total = float(np.sum(W))

    num = float(y_dev @ W @ y_dev)
    morans_i = (n / max(1e-12, w_total)) * (num / denom)
    expected_i = -1.0 / (n - 1)

    # Normal approximation variance under randomization
    s1 = 0.5 * float(np.sum((W + W.T) ** 2))
    s2 = float(np.sum((np.sum(W, axis=1) + np.sum(W, axis=0)) ** 2))
    var_i = max(1e-8, ((n * s1 - s2 + 3.0 * w_total**2) / ((n - 1) * (n + 1) * w_total**2)) - expected_i**2)
    z_score = (morans_i - expected_i) / math.sqrt(var_i)

    return {
        "n_observations": n,
        "morans_i": round(float(morans_i), 4),
        "expected_i": round(expected_i, 4),
        "z_score": round(float(z_score), 3),
        "spatially_autocorrelated": abs(z_score) > 1.96,
    }


def ordinary_kriging_spherical(
    known_coords_m: np.ndarray,
    known_values: np.ndarray,
    target_coords_m: np.ndarray,
    nugget_c0: float = 25000.0,
    partial_sill_c1: float = 180000.0,
    range_a_m: float = 90.0,
) -> dict[str, Any]:
    """Solve Ordinary Kriging linear system with a Spherical covariance kernel and Lagrange unbiasedness constraint."""
    n = int(known_values.size)
    sill = nugget_c0 + partial_sill_c1

    def _spherical_cov(d: np.ndarray) -> np.ndarray:
        hr = np.clip(d / max(1.0, range_a_m), 0.0, 1.0)
        gamma = np.where(d == 0.0, 0.0, nugget_c0 + partial_sill_c1 * (1.5 * hr - 0.5 * (hr**3)))
        return sill - gamma

    diff_kk = known_coords_m[:, None, :] - known_coords_m[None, :, :]
    dist_kk = np.sqrt(np.sum(diff_kk**2, axis=-1))

    # Build (N+1) x (N+1) Ordinary Kriging matrix with Lagrange multiplier row/col
    K_mat = np.ones((n + 1, n + 1), dtype=float)
    K_mat[:n, :n] = _spherical_cov(dist_kk)
    # Add small diagonal regularization for numerical stability
    K_mat[:n, :n] += np.eye(n) * 1e-4
    K_mat[n, n] = 0.0

    preds: list[float] = []
    krig_stds: list[float] = []

    for t_pt in target_coords_m:
        dist_kt = np.sqrt(np.sum((known_coords_m - t_pt[None, :]) ** 2, axis=-1))
        rhs = np.ones(n + 1, dtype=float)
        rhs[:n] = _spherical_cov(dist_kt)
        weights = np.linalg.solve(K_mat, rhs)
        w_vec = weights[:n]
        lagrange_mu = weights[n]

        pred_val = float(np.dot(w_vec, known_values))
        krig_var = max(0.0, float(sill - np.dot(w_vec, rhs[:n]) - lagrange_mu))
        preds.append(round(pred_val, 1))
        krig_stds.append(round(math.sqrt(krig_var), 1))

    return {
        "variogram_model": "spherical",
        "nugget_c0": nugget_c0,
        "partial_sill_c1": partial_sill_c1,
        "range_a_m": range_a_m,
        "predicted_values_kg_ha": preds,
        "kriging_std_error_kg_ha": krig_stds,
    }


def evaluate_bayesian_agronomic_roi(
    observed_delta_yields_kg_ha: list[float],
    prior_mean_delta_kg_ha: float = 250.0,
    prior_std_delta_kg_ha: float = 300.0,
    crop_price_per_kg: float = 0.24,
    marginal_treatment_cost_per_ha: float = 68.0,
) -> dict[str, Any]:
    """Perform Conjugate Gaussian Bayesian update on strip-trial yield response (kg ha^-1) and compute ROI probability."""
    obs = np.array(observed_delta_yields_kg_ha, dtype=float)
    n_obs = int(obs.size)
    sample_mean = float(np.mean(obs))
    sample_var = float(np.var(obs, ddof=1)) if n_obs > 1 else 250.0**2

    prior_prec = 1.0 / (prior_std_delta_kg_ha**2)
    lik_prec = n_obs / max(1.0, sample_var)
    post_prec = prior_prec + lik_prec
    post_var = 1.0 / post_prec
    post_std_kg_ha = math.sqrt(post_var)
    post_mean_kg_ha = post_var * (prior_prec * prior_mean_delta_kg_ha + lik_prec * sample_mean)

    breakeven_yield_kg_ha = marginal_treatment_cost_per_ha / max(1e-6, crop_price_per_kg)
    expected_net_return_per_ha = post_mean_kg_ha * crop_price_per_kg - marginal_treatment_cost_per_ha
    net_return_std_per_ha = post_std_kg_ha * crop_price_per_kg

    # Standard Normal CDF via math.erf: Phi(z) = 0.5 * (1 + erf(z / sqrt(2)))
    z_be = (breakeven_yield_kg_ha - post_mean_kg_ha) / max(1e-6, post_std_kg_ha)
    prob_positive_roi = 1.0 - 0.5 * (1.0 + math.erf(z_be / math.sqrt(2.0)))

    ci_95_low_kg_ha = post_mean_kg_ha - 1.96 * post_std_kg_ha
    ci_95_high_kg_ha = post_mean_kg_ha + 1.96 * post_std_kg_ha

    if prob_positive_roi >= 0.85:
        decision = "ADOPT_FULL_FIELD"
    elif prob_positive_roi >= 0.65:
        decision = "ADOPT_HIGH_RESPONSE_ZONES_ONLY"
    elif prob_positive_roi >= 0.40:
        decision = "INCONCLUSIVE_RETAIN_BASELINE"
    else:
        decision = "REJECT_TREATMENT"

    return {
        "n_paired_replicates": n_obs,
        "sample_mean_delta_yield_kg_ha": round(sample_mean, 1),
        "posterior_mean_delta_yield_kg_ha": round(post_mean_kg_ha, 1),
        "posterior_std_delta_yield_kg_ha": round(post_std_kg_ha, 1),
        "credible_interval_95_delta_yield_kg_ha": [round(ci_95_low_kg_ha, 1), round(ci_95_high_kg_ha, 1)],
        "crop_price_per_kg": crop_price_per_kg,
        "marginal_treatment_cost_per_ha": marginal_treatment_cost_per_ha,
        "breakeven_yield_gain_kg_ha": round(breakeven_yield_kg_ha, 1),
        "expected_net_return_per_ha": round(expected_net_return_per_ha, 2),
        "net_return_std_per_ha": round(net_return_std_per_ha, 2),
        "prob_positive_net_return": round(prob_positive_roi, 4),
        "agronomic_decision": decision,
    }


def run_ofe_spatial_pipeline(
    control_rate_kg_ha: float = 140.0,
    enriched_rate_kg_ha: float = 200.0,
    replicates: int = 6,
    crop_price_per_kg: float = 0.24,
    marginal_cost_per_ha: float = 68.0,
    seed: int = 42,
) -> dict[str, Any]:
    """Execute end-to-end OFE strip design, spatial autocorrelation Moran's I, detrended treatment response, Kriging, and Bayesian ROI."""
    rng = np.random.default_rng(seed)
    design = design_spatially_balanced_strip_trial(
        treatment_rates_kg_ha=[control_rate_kg_ha, enriched_rate_kg_ha],
        replicates=replicates,
        implement_width_m=18.0,
        harvester_header_width_m=9.0,
    )

    strips = design["strips"]
    coords_m = np.array([[s["x_center_m"], 200.0] for s in strips], dtype=float)
    is_enriched = np.array([1.0 if s["rate_kg_ha"] > control_rate_kg_ha else 0.0 for s in strips])

    # Simulate realistic spatially autocorrelated field yield gradient (+1200 kg ha^-1 across field)
    # and Sadras phenotypic plasticity (b > 1): treatment lift increases in high-water-holding zones
    spatial_fertility_gradient = 720.0 * np.sin(coords_m[:, 0] / 85.0) + 4.5 * coords_m[:, 0]
    env_baseline = 7600.0 + spatial_fertility_gradient
    # Plasticity reaction norm: below ~7400 kg ha^-1 (dry ridge), extra N risks haying-off; above 8000 kg ha^-1, strong lift
    plastic_treatment_lift = -2380.0 + 0.32 * env_baseline
    observed_yields_kg_ha = (
        env_baseline
        + plastic_treatment_lift * is_enriched
        + rng.normal(0.0, 95.0, size=len(strips))
    )

    # Raw OLS residual Moran's I (shows strong spatial autocorrelation before spatial detrending)
    ols_mean_t0 = float(np.mean(observed_yields_kg_ha[is_enriched == 0]))
    ols_mean_t1 = float(np.mean(observed_yields_kg_ha[is_enriched == 1]))
    ols_resid = observed_yields_kg_ha - np.where(is_enriched == 1, ols_mean_t1, ols_mean_t0)
    moran_raw = compute_morans_i(coords_m, ols_resid, bandwidth_m=60.0)

    # Block-paired spatial detrending across adjacent replicate blocks
    paired_deltas_kg_ha: list[float] = []
    block_control_yields: list[float] = []
    block_treated_yields: list[float] = []
    for rep in range(1, replicates + 1):
        rep_indices = [idx for idx, s in enumerate(strips) if s["replicate_block"] == rep]
        y_t1 = [observed_yields_kg_ha[i] for i in rep_indices if is_enriched[i] == 1.0]
        y_t0 = [observed_yields_kg_ha[i] for i in rep_indices if is_enriched[i] == 0.0]
        if y_t1 and y_t0:
            c_mean = float(np.mean(y_t0))
            t_mean = float(np.mean(y_t1))
            block_control_yields.append(c_mean)
            block_treated_yields.append(t_mean)
            paired_deltas_kg_ha.append(t_mean - c_mean)

    # Ordinary kriging prediction at unsampled midpoints
    target_coords = np.array([[45.0, 200.0], [90.0, 200.0], [135.0, 200.0]], dtype=float)
    kriging_res = ordinary_kriging_spherical(
        known_coords_m=coords_m,
        known_values=observed_yields_kg_ha,
        target_coords_m=target_coords,
    )

    roi_res = evaluate_bayesian_agronomic_roi(
        observed_delta_yields_kg_ha=paired_deltas_kg_ha,
        crop_price_per_kg=crop_price_per_kg,
        marginal_treatment_cost_per_ha=marginal_cost_per_ha,
    )

    from agrostack_core.sadras_ecophys import evaluate_phenotypic_plasticity_and_crossover

    plasticity_res = evaluate_phenotypic_plasticity_and_crossover(
        control_env_yields_kg_ha=block_control_yields,
        treated_yields_kg_ha=block_treated_yields,
        crop_price_per_kg=crop_price_per_kg,
        marginal_treatment_cost_per_ha=marginal_cost_per_ha,
        cordoba_zone_mean_yields_kg_ha={
            "ZONE_1_LOW_POTENTIAL": 7150.0,
            "ZONE_2_MEDIUM_POTENTIAL": 8350.0,
            "ZONE_3_HIGH_POTENTIAL": 9650.0,
        },
    )

    return {
        "strip_trial_design": design,
        "raw_ols_residual_morans_i": moran_raw,
        "paired_block_yield_deltas_kg_ha": [round(d, 1) for d in paired_deltas_kg_ha],
        "ordinary_kriging_interpolation": kriging_res,
        "bayesian_roi_evaluation": roi_res,
        "sadras_phenotypic_plasticity_crossover": plasticity_res.to_dict(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="06-on-farm-experiments-evals Spatial OFE + Moran's I + Kriging + Bayesian ROI")
    parser.add_argument("--control-rate", type=float, default=140.0, help="Control N rate (kg ha^-1)")
    parser.add_argument("--enriched-rate", type=float, default=200.0, help="Enriched N rate (kg ha^-1)")
    parser.add_argument("--replicates", type=int, default=6, help="Number of spatial replicate blocks")
    parser.add_argument("--crop-price", type=float, default=0.24, help="Crop price per kg (currency kg^-1)")
    parser.add_argument("--marginal-cost", type=float, default=68.0, help="Marginal treatment cost per ha (currency ha^-1)")
    args = parser.parse_args()

    result = run_ofe_spatial_pipeline(
        control_rate_kg_ha=args.control_rate,
        enriched_rate_kg_ha=args.enriched_rate,
        replicates=args.replicates,
        crop_price_per_kg=args.crop_price,
        marginal_cost_per_ha=args.marginal_cost,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
