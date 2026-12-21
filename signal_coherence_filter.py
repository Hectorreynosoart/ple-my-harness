"""
Filtro de Coherencia de Fase para Series Reales / CSV (v1.3.0-signal-filter)
Incluye:
1. Carga de series reales desde CSV (por filas o columnas) con limpieza de NaN.
2. Remoción de tendencia (lineal o polinómica) antes del análisis de fase.
3. Calibración de umbral óptimo (supervisada por F1 o no supervisada por Otsu).
4. Separación de trayectorias coherentes vs. ruidosas/inconsistentes.

Autor: Héctor Bienvenido Reynoso Rodríguez
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
import numpy as np


@dataclass
class FilterSummary:
    threshold_q: float
    k_penalty: float
    detrend_degree: int | None
    coherent_indices: list[int]
    noisy_indices: list[int]
    scores: list[float]


def load_series_from_csv(
    csv_path: str,
    orientation: str = "rows",
    skip_header: bool = True,
) -> tuple[list[str], np.ndarray]:
    """
    Carga series numéricas desde un archivo CSV.
    - orientation='rows': cada fila es una serie temporal (opcionalmente con ID en col 0).
    - orientation='cols': cada columna es una serie temporal.
    """
    raw_rows: list[list[str]] = []
    with open(csv_path, mode="r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.reader(fh)
        for idx, row in enumerate(reader):
            if idx == 0 and skip_header:
                continue
            if any(cell.strip() for cell in row):
                raw_rows.append(row)

    if not raw_rows:
        raise ValueError("El archivo CSV no contiene filas de datos válidas.")

    labels: list[str] = []
    numeric_matrix: list[list[float]] = []

    if orientation == "rows":
        for r_idx, row in enumerate(raw_rows):
            try:
                float(row[0])
                labels.append(f"serie_{r_idx}")
                vals = row
            except ValueError:
                labels.append(row[0].strip() or f"serie_{r_idx}")
                vals = row[1:]

            parsed = [float(x) if x.strip() not in ("", "NA", "NaN", "null") else np.nan for x in vals]
            numeric_matrix.append(parsed)
        data = np.asarray(numeric_matrix, dtype=float)
    elif orientation == "cols":
        n_cols = len(raw_rows[0])
        labels = [f"col_{c}" for c in range(n_cols)]
        cols: list[list[float]] = [[] for _ in range(n_cols)]
        for row in raw_rows:
            for c in range(n_cols):
                cell = row[c].strip() if c < len(row) else ""
                cols[c].append(float(cell) if cell not in ("", "NA", "NaN", "null") else np.nan)
        data = np.asarray(cols, dtype=float)
    else:
        raise ValueError("orientation debe ser 'rows' o 'cols'.")

    # Interpolación lineal simple para valores NaN aislados por serie
    for i in range(data.shape[0]):
        row = data[i]
        nans = np.isnan(row)
        if np.all(nans):
            data[i] = 0.0
        elif np.any(nans):
            x_idx = np.arange(row.size)
            row[nans] = np.interp(x_idx[nans], x_idx[~nans], row[~nans])
            data[i] = row

    return labels, data


def detrend_series(series: np.ndarray, degree: int | None = 1) -> np.ndarray:
    """
    Elimina tendencia polinómica de grado `degree` (1 = lineal, 2 = cuadrática).
    Si degree es None, devuelve la serie original sin modificar.
    """
    arr = np.asarray(series, dtype=float)
    if degree is None or arr.size <= degree + 1:
        return arr.copy()
    x = np.arange(arr.size, dtype=float)
    coeffs = np.polyfit(x, arr, deg=degree)
    trend = np.polyval(coeffs, x)
    return arr - trend


def compute_series_coherence(
    series: np.ndarray,
    k_penalty: float = 1.2,
    detrend_degree: int | None = 1,
) -> float:
    """Calcula el índice de coherencia de fase C en [0, 1] tras remover tendencia."""
    clean = detrend_series(series, degree=detrend_degree)
    if clean.size < 4:
        return 0.0

    diffs = np.diff(clean)
    scale = float(np.std(diffs)) + 1e-12
    med = float(np.median(diffs))
    norm_dev = (diffs - med) / scale

    amplitudes = 1.0 / (1.0 + (diffs / scale) ** 2)
    phases = np.arctan2(diffs, scale) - k_penalty * norm_dev

    phasor = np.mean(amplitudes * np.exp(1j * phases))
    return float(np.clip(np.abs(phasor), 0.0, 1.0))


def otsu_threshold(scores: np.ndarray) -> float:
    """Estima un umbral óptimo no supervisado maximizando varianza entre clases."""
    vals = np.sort(np.asarray(scores, dtype=float))
    if vals.size < 2 or np.allclose(vals[0], vals[-1]):
        return 0.45

    best_thresh = float(np.median(vals))
    best_var = -1.0
    for i in range(1, vals.size):
        thresh = 0.5 * (vals[i - 1] + vals[i])
        w0 = i / vals.size
        w1 = 1.0 - w0
        if w0 == 0.0 or w1 == 0.0:
            continue
        mu0 = float(np.mean(vals[:i]))
        mu1 = float(np.mean(vals[i:]))
        between_var = w0 * w1 * (mu0 - mu1) ** 2
        if between_var > best_var:
            best_var = between_var
            best_thresh = float(thresh)

    return float(np.clip(best_thresh, 0.05, 0.95))


def calibrate_optimal_parameters(
    trajectories: np.ndarray,
    labels: np.ndarray | None = None,
    detrend_degree: int | None = 1,
) -> tuple[float, float]:
    """
    Determina (q_threshold, k_penalty) óptimos:
    - Si `labels` (1 = coherente, 0 = ruidosa) está presente: maximiza F1 en rejilla.
    - Si `labels` es None: usa k=1.2 y umbral no supervisado Otsu.
    """
    if labels is None:
        k_default = 1.2
        scores = np.array(
            [compute_series_coherence(tr, k_penalty=k_default, detrend_degree=detrend_degree) for tr in trajectories]
        )
        return otsu_threshold(scores), k_default

    y_true = np.asarray(labels, dtype=int)
    best_f1 = -1.0
    best_q = 0.45
    best_k = 1.2

    for k in np.linspace(0.8, 1.6, 9):
        scores = np.array(
            [compute_series_coherence(tr, k_penalty=float(k), detrend_degree=detrend_degree) for tr in trajectories]
        )
        for q in np.linspace(0.20, 0.80, 61):
            y_pred = (scores >= q).astype(int)
            tp = int(np.sum((y_pred == 1) & (y_true == 1)))
            fp = int(np.sum((y_pred == 1) & (y_true == 0)))
            fn = int(np.sum((y_pred == 0) & (y_true == 1)))
            denom = 2 * tp + fp + fn
            f1 = (2.0 * tp / denom) if denom > 0 else 0.0
            if f1 > best_f1:
                best_f1 = f1
                best_q = float(q)
                best_k = float(k)

    return round(best_q, 4), round(best_k, 4)


def filter_trajectories(
    trajectories: np.ndarray,
    q_threshold: float | None = None,
    k_penalty: float = 1.2,
    detrend_degree: int | None = 1,
    labels: np.ndarray | None = None,
) -> FilterSummary:
    """Filtra y clasifica trayectorias en coherentes vs. ruidosas/inconsistentes."""
    if q_threshold is None:
        q_threshold, k_penalty = calibrate_optimal_parameters(
            trajectories, labels=labels, detrend_degree=detrend_degree
        )

    scores = [
        round(compute_series_coherence(tr, k_penalty=k_penalty, detrend_degree=detrend_degree), 4)
        for tr in trajectories
    ]
    coherent = [i for i, sc in enumerate(scores) if sc >= q_threshold]
    noisy = [i for i, sc in enumerate(scores) if sc < q_threshold]

    return FilterSummary(
        threshold_q=round(q_threshold, 4),
        k_penalty=round(k_penalty, 4),
        detrend_degree=detrend_degree,
        coherent_indices=coherent,
        noisy_indices=noisy,
        scores=scores,
    )


def run_demo_with_trends(seed: int = 2026) -> None:
    """Demostración con series con tendencia fuerte + ruido + calibración óptima."""
    rng = np.random.default_rng(seed)
    t = np.linspace(0.0, 6.0 * np.pi, 50)

    # Series coherentes con tendencia lineal pronunciada (sin detrending parecerían inestables)
    coherent_with_trend = [
        0.35 * t + np.sin(t) + 0.06 * rng.standard_normal(t.size)
        for _ in range(4)
    ]
    # Series ruidosas / inconsistentes con tendencia y fase errática
    noisy_with_trend = [
        0.35 * t + np.sin(t + rng.uniform(0, 2 * np.pi)) + 0.95 * rng.standard_normal(t.size)
        for _ in range(4)
    ]

    dataset = np.array(coherent_with_trend + noisy_with_trend)
    ground_truth = np.array([1, 1, 1, 1, 0, 0, 0, 0])

    summary = filter_trajectories(dataset, q_threshold=None, detrend_degree=1, labels=ground_truth)
    print(f"Umbral óptimo Q: {summary.threshold_q} | k óptimo: {summary.k_penalty} | Detrend grado: {summary.detrend_degree}")
    print("Puntajes por serie:", summary.scores)
    print("Series coherentes (esperado [0, 1, 2, 3]):", summary.coherent_indices)
    print("Series ruidosas   (esperado [4, 5, 6, 7]):", summary.noisy_indices)


def main() -> None:
    parser = argparse.ArgumentParser(description="Filtro de coherencia de fase para series reales / CSV")
    parser.add_argument("--csv", type=str, help="Ruta a archivo CSV con series temporales")
    parser.add_argument("--orientation", choices=["rows", "cols"], default="rows")
    parser.add_argument("--detrend-degree", type=int, default=1, help="Grado polinómico de tendencia (0, 1, 2; -1 para desactivar)")
    parser.add_argument("--threshold", type=float, default=None, help="Umbral manual Q en (0, 1); omitir para calibración automática")
    parser.add_argument("--k-penalty", type=float, default=1.2)
    parser.add_argument("--demo", action="store_true", help="Ejecuta demostración con series con tendencia")
    args = parser.parse_args()

    degree = None if args.detrend_degree < 0 else args.detrend_degree

    if args.demo or not args.csv:
        run_demo_with_trends()
        return

    labels, data = load_series_from_csv(args.csv, orientation=args.orientation)
    summary = filter_trajectories(
        data,
        q_threshold=args.threshold,
        k_penalty=args.k_penalty,
        detrend_degree=degree,
    )
    print(f"Archivo: {args.csv} | Umbral Q: {summary.threshold_q} | k: {summary.k_penalty}")
    print("Coherentes:", [labels[i] for i in summary.coherent_indices])
    print("Ruidosas/inconsistentes:", [labels[i] for i in summary.noisy_indices])


if __name__ == "__main__":
    main()
