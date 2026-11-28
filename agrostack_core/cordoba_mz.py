"""Córdoba et al. (2013 / 2016, Precis. Agric.) Multivariate Spatial Management Zone Delineation:
- MULTISPATI-PCA (Dray et al. 2008): Spatial principal components maximizing Moran's I * Variance via sPCA = X^T (W + W^T) X / (2n)
- Fuzzy c-Means (FCM) clustering on spatial principal component scores
- Fuzziness Performance Index (FPI), Normalized Classification Entropy (NCE), and Córdoba Summary Index (SI = (FPI_norm + NCE_norm)/2)
- Contiguity / minimum mapping unit (MMU) spatial modal smoothing for machinery VRA compatibility
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any
import math

import numpy as np


@dataclass(frozen=True)
class ClusterValidityIndices:
    """Fuzzy c-Means cluster validity indices per Córdoba et al. (2013) & Fridgen et al. (2004)."""

    c_clusters: int
    fpi: float
    nce: float
    partition_coefficient_f: float
    partition_entropy_h: float


@dataclass(frozen=True)
class CordobaZoneSummary:
    """Zonal statistics for a single delineated Córdoba management zone."""

    zone_id: str
    cluster_index: int
    pixel_count: int
    area_fraction: float
    area_ha: float
    mean_spca1_score: float
    feature_means: dict[str, float]


@dataclass(frozen=True)
class CordobaMZDelineationResult:
    """Complete output of Córdoba et al. (MULTISPATI-PCA + Fuzzy c-Means) management zone delineation."""

    method: str
    optimal_c_clusters: int
    spatial_weights_bandwidth_m: float
    spca_eigenvalues: list[float]
    spca_morans_i_per_axis: list[float]
    retained_spca_axes: int
    validity_curve: list[ClusterValidityIndices]
    optimal_fpi: float
    optimal_nce: float
    pre_smoothing_morans_i: float
    post_smoothing_morans_i: float
    zones: list[CordobaZoneSummary]
    zone_label_grid: list[list[int]]
    membership_max_confidence_mean: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def build_row_standardized_spatial_weights(
    coords_m: np.ndarray,
    bandwidth_m: float = 45.0,
) -> np.ndarray:
    """Construct row-standardized inverse-distance spatial weight matrix W (n x n) within bandwidth_m."""
    diff = coords_m[:, None, :] - coords_m[None, :, :]
    dist_mat = np.sqrt(np.sum(diff**2, axis=-1))
    W = np.where((dist_mat > 0.0) & (dist_mat <= bandwidth_m), 1.0 / np.maximum(1.0, dist_mat), 0.0)
    row_sums = np.sum(W, axis=1, keepdims=True)
    # If any isolated point has zero neighbors within bandwidth_m, connect to nearest neighbor
    for i in range(W.shape[0]):
        if row_sums[i, 0] <= 1e-12 and W.shape[0] > 1:
            d_row = dist_mat[i].copy()
            d_row[i] = np.inf
            nn = int(np.argmin(d_row))
            W[i, nn] = 1.0
            row_sums[i, 0] = 1.0
    W = W / np.maximum(1e-12, row_sums)
    return W


def multispati_pca(
    features_matrix: np.ndarray,
    W: np.ndarray,
    n_axes: int = 2,
) -> tuple[np.ndarray, list[float], list[float]]:
    """Compute MULTISPATI-PCA (Dray et al. 2008; Córdoba et al. 2013) spatial principal components.

    Standardizes X (n x p) to zero mean and unit variance, then diagonalizes the symmetric
    spatial autocovariance operator:
        M = (1 / (2n)) * X^T (W + W^T) X
    Maximizing v^T M v simultaneously maximizes feature variance Var(Xv) and spatial autocorrelation Moran's I(Xv).
    """
    n, p = features_matrix.shape
    means = np.mean(features_matrix, axis=0, keepdims=True)
    stds = np.std(features_matrix, axis=0, keepdims=True)
    Z = (features_matrix - means) / np.maximum(1e-9, stds)

    W_sym = 0.5 * (W + W.T)
    M = (Z.T @ W_sym @ Z) / float(n)
    # Symmetric eigendecomposition sorted descending by positive spatial eigenvalue
    eigvals, eigvecs = np.linalg.eigh(M)
    order = np.argsort(eigvals)[::-1]
    eigvals = eigvals[order]
    eigvecs = eigvecs[:, order]

    k = min(n_axes, p)
    scores = Z @ eigvecs[:, :k]

    # Compute Moran's I of each retained sPCA score vector
    w_tot = float(np.sum(W))
    morans_per_axis: list[float] = []
    for axis_idx in range(k):
        s_vec = scores[:, axis_idx]
        s_dev = s_vec - np.mean(s_vec)
        denom = float(np.sum(s_dev**2))
        if denom > 1e-12:
            m_i = (n / max(1e-12, w_tot)) * float(s_dev @ W @ s_dev) / denom
        else:
            m_i = 0.0
        morans_per_axis.append(round(m_i, 4))

    return scores, [round(float(v), 5) for v in eigvals[:k]], morans_per_axis


def fuzzy_c_means_clustering(
    data: np.ndarray,
    c_clusters: int,
    m_fuzziness: float = 1.30,
    max_iter: int = 120,
    tol: float = 1e-5,
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray, ClusterValidityIndices]:
    """Run Fuzzy c-Means (Bezdek 1981; Córdoba et al. 2013) with fuzziness exponent m=1.30
    and compute Fuzziness Performance Index (FPI) and Normalized Classification Entropy (NCE).
    """
    n, d = data.shape
    if c_clusters < 2 or c_clusters >= n:
        raise ValueError(f"c_clusters must be in [2, {n - 1}], got {c_clusters}")

    # Deterministic quantile initialization along the dominant 1st sPCA axis
    quantiles = np.linspace(100.0 / (2.0 * c_clusters), 100.0 - 100.0 / (2.0 * c_clusters), c_clusters)
    init_indices = [int(np.argmin(np.abs(data[:, 0] - np.percentile(data[:, 0], q)))) for q in quantiles]
    centers = data[init_indices, :].copy()
    # Add tiny jitter if two quantiles select identical rows
    rng = np.random.default_rng(seed)
    centers += rng.normal(0.0, 1e-4, size=centers.shape)

    power = 2.0 / (m_fuzziness - 1.0)
    U = np.full((n, c_clusters), 1.0 / c_clusters, dtype=float)

    for _ in range(max_iter):
        # Compute Euclidean distance matrix D (n x c)
        diff = data[:, None, :] - centers[None, :, :]
        dist = np.maximum(1e-8, np.sqrt(np.sum(diff**2, axis=-1)))

        # Update membership matrix U_ik = 1 / sum_j (d_ik / d_ij)^(2/(m-1))
        ratio = (dist[:, :, None] / dist[:, None, :]) ** power
        U_new = 1.0 / np.sum(ratio, axis=-1)

        # Update cluster centroids v_k = sum_i (u_ik^m * x_i) / sum_i (u_ik^m)
        um = U_new**m_fuzziness
        centers_new = (um.T @ data) / np.maximum(1e-12, np.sum(um, axis=0)[:, None])

        if float(np.max(np.abs(U_new - U))) < tol:
            U = U_new
            centers = centers_new
            break
        U = U_new
        centers = centers_new

    # Order clusters consistently from lowest to highest along the primary sPCA1 gradient
    c_order = np.argsort(centers[:, 0])
    centers = centers[c_order, :]
    U = U[:, c_order]

    # Compute Bezdek Partition Coefficient F, Fuzziness Performance Index (FPI),
    # Partition Entropy H, and Normalized Classification Entropy (NCE)
    f_stat = float(np.sum(U**2) / n)
    fpi = 1.0 - (c_clusters * f_stat - 1.0) / (c_clusters - 1.0)

    u_safe = np.clip(U, 1e-12, 1.0)
    h_stat = -float(np.sum(u_safe * np.log(u_safe)) / n)
    # Normalized Classification Entropy (Fridgen et al. 2004; Córdoba et al. 2013)
    nce = h_stat / math.log(c_clusters)

    validity = ClusterValidityIndices(
        c_clusters=c_clusters,
        fpi=round(max(0.0, min(1.0, fpi)), 4),
        nce=round(max(0.0, min(1.0, nce)), 4),
        partition_coefficient_f=round(f_stat, 4),
        partition_entropy_h=round(h_stat, 4),
    )
    return U, centers, validity


def modal_spatial_smoothing_2d(label_grid: np.ndarray, passes: int = 1) -> np.ndarray:
    """Apply 3x3 Queen-neighborhood majority-vote modal filter to remove isolated single-pixel speckles
    below machinery minimum mapping unit (MMU), per Córdoba et al. (2016).
    """
    smoothed = label_grid.copy()
    rows, cols = smoothed.shape
    for _ in range(passes):
        nxt = smoothed.copy()
        for r in range(rows):
            r0, r1 = max(0, r - 1), min(rows, r + 2)
            for c in range(cols):
                c0, c1 = max(0, c - 1), min(cols, c + 2)
                window = smoothed[r0:r1, c0:c1].ravel()
                vals, counts = np.unique(window, return_counts=True)
                nxt[r, c] = int(vals[int(np.argmax(counts))])
        smoothed = nxt
    return smoothed


def delineate_cordoba_management_zones(
    feature_grids: dict[str, np.ndarray],
    field_area_ha: float = 120.0,
    cell_size_m: float = 20.0,
    candidate_c_range: tuple[int, ...] = (2, 3, 4, 5),
    m_fuzziness: float = 1.30,
    prefer_c: int | None = None,
) -> CordobaMZDelineationResult:
    """Execute the complete Córdoba et al. (2013/2016) MULTISPATI-PCA + Fuzzy c-Means protocol:
    1. Build 2D spatial coordinate grid and row-standardized inverse-distance spatial weights W.
    2. Compute MULTISPATI-PCA spatial principal components (sPC1, sPC2) maximizing variance * Moran's I.
    3. Evaluate Fuzzy c-Means across candidate cluster counts c in candidate_c_range and select optimal c
       minimizing FPI and NCE (or honor explicit prefer_c when operator-constrained, e.g., 3-zone smallholder guide).
    4. Apply 3x3 modal spatial contiguity smoothing to enforce implement-ready contiguous zones.
    """
    if not feature_grids:
        raise ValueError("feature_grids cannot be empty.")

    feature_names = list(feature_grids.keys())
    first_shape = feature_grids[feature_names[0]].shape
    rows, cols = first_shape
    n_pixels = rows * cols

    # Assemble (n x p) feature matrix and (n x 2) coordinate matrix in meters
    X_cols = []
    for name in feature_names:
        grid = feature_grids[name]
        if grid.shape != first_shape:
            raise ValueError(f"Feature '{name}' shape {grid.shape} != {first_shape}")
        X_cols.append(grid.ravel().astype(float))
    X = np.column_stack(X_cols)

    rr, cc = np.meshgrid(np.arange(rows), np.arange(cols), indexing="ij")
    coords_m = np.column_stack([cc.ravel() * cell_size_m, rr.ravel() * cell_size_m])

    bandwidth_m = 2.2 * cell_size_m
    W = build_row_standardized_spatial_weights(coords_m, bandwidth_m=bandwidth_m)

    n_axes = min(2, X.shape[1])
    spca_scores, eigvals, morans_axes = multispati_pca(X, W, n_axes=n_axes)

    # Evaluate Fuzzy c-Means over candidate c values
    validity_curve: list[ClusterValidityIndices] = []
    fcm_solutions: dict[int, tuple[np.ndarray, np.ndarray, ClusterValidityIndices]] = {}
    for c_val in candidate_c_range:
        if c_val >= n_pixels:
            continue
        U, centers, val = fuzzy_c_means_clustering(
            spca_scores,
            c_clusters=c_val,
            m_fuzziness=m_fuzziness,
        )
        validity_curve.append(val)
        fcm_solutions[c_val] = (U, centers, val)

    if prefer_c is not None and prefer_c in fcm_solutions:
        opt_c = prefer_c
    else:
        # Select c minimizing combined FPI + NCE (Córdoba et al. 2013)
        opt_val = min(validity_curve, key=lambda v: 0.5 * (v.fpi + v.nce))
        opt_c = opt_val.c_clusters

    U_opt, _, val_opt = fcm_solutions[opt_c]
    raw_labels_1d = np.argmax(U_opt, axis=1) + 1  # 1-indexed cluster labels
    raw_label_grid = raw_labels_1d.reshape((rows, cols))

    # Apply 3x3 Queen neighborhood modal smoothing for machinery-contiguous management zones
    smoothed_label_grid = modal_spatial_smoothing_2d(raw_label_grid, passes=1)
    smoothed_labels_1d = smoothed_label_grid.ravel()

    # Compute Moran's I of zone labels before and after modal smoothing
    w_tot = float(np.sum(W))

    def _grid_moran(v_1d: np.ndarray) -> float:
        dev = v_1d.astype(float) - np.mean(v_1d)
        den = float(np.sum(dev**2))
        if den <= 1e-12:
            return 0.0
        return round((n_pixels / max(1e-12, w_tot)) * float(dev @ W @ dev) / den, 4)

    pre_moran = _grid_moran(raw_labels_1d)
    post_moran = _grid_moran(smoothed_labels_1d)

    zone_names = {
        1: "ZONE_1_LOW_POTENTIAL",
        2: "ZONE_2_MEDIUM_POTENTIAL" if opt_c >= 3 else "ZONE_2_HIGH_POTENTIAL",
        3: "ZONE_3_HIGH_POTENTIAL" if opt_c == 3 else "ZONE_3_UPPER_MID_POTENTIAL",
        4: "ZONE_4_HIGH_POTENTIAL",
        5: "ZONE_5_VERY_HIGH_POTENTIAL",
    }

    zones_summary: list[CordobaZoneSummary] = []
    for k_idx in range(1, opt_c + 1):
        mask = smoothed_labels_1d == k_idx
        px_count = int(np.sum(mask))
        frac = px_count / float(n_pixels)
        mean_spca1 = float(np.mean(spca_scores[mask, 0])) if px_count > 0 else 0.0
        feat_means = {
            fname: round(float(np.mean(feature_grids[fname].ravel()[mask])), 3) if px_count > 0 else 0.0
            for fname in feature_names
        }
        zones_summary.append(
            CordobaZoneSummary(
                zone_id=zone_names.get(k_idx, f"ZONE_{k_idx}"),
                cluster_index=k_idx,
                pixel_count=px_count,
                area_fraction=round(frac, 4),
                area_ha=round(field_area_ha * frac, 2),
                mean_spca1_score=round(mean_spca1, 4),
                feature_means=feat_means,
            )
        )

    max_conf_mean = float(np.mean(np.max(U_opt, axis=1)))
    return CordobaMZDelineationResult(
        method="Cordoba_MULTISPATI_PCA_Fuzzy_c_Means",
        optimal_c_clusters=opt_c,
        spatial_weights_bandwidth_m=round(bandwidth_m, 2),
        spca_eigenvalues=eigvals,
        spca_morans_i_per_axis=morans_axes,
        retained_spca_axes=n_axes,
        validity_curve=validity_curve,
        optimal_fpi=val_opt.fpi,
        optimal_nce=val_opt.nce,
        pre_smoothing_morans_i=pre_moran,
        post_smoothing_morans_i=post_moran,
        zones=zones_summary,
        zone_label_grid=smoothed_label_grid.tolist(),
        membership_max_confidence_mean=round(max_conf_mean, 4),
    )
