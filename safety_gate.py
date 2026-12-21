import numpy as np
from coherence_applied_math import phase_coherence, CoherenceReport
from signal_coherence_filter import compute_series_coherence


def verificar_consenso_ingenieria(
    branches: list[list[float]],
    q_threshold: float = 0.45,
    phase_penalty: float = 1.15,
) -> dict:
    """Evalúa N trayectorias candidatas generadas por el agente para un cálculo crítico."""
    arr = np.asarray(branches, dtype=float)
    report: CoherenceReport = phase_coherence(
        arr,
        q_threshold=q_threshold,
        phase_penalty=phase_penalty,
    )

    if report.passed_threshold:
        return {
            "status": "APROBADO",
            "coherence": round(report.coherence, 4),
            "active_branches": report.active_branches,
            "instruction": "Consenso estable. Avanza al siguiente paso de diseño.",
        }

    return {
        "status": "RECHAZADO_AUTOCORRECCION",
        "coherence": round(report.coherence, 4),
        "active_branches": report.active_branches,
        "instruction": (
            "Inconsistencia numérica detectada (C < Q_umbral). "
            "Descarta las ramas ruidosas y revisa: (1) cotas del plano PDF/CAD, "
            "(2) tabla de normativa aplicable y (3) conversiones de unidades."
        ),
    }


def detectar_bucle_inutil(
    metricas_convergencia: list[float],
    q_minimo: float = 0.40,
    detrend_degree: int = 1,
) -> dict:
    """Analiza la serie de errores, residuos o costos para detectar oscilaciones sin convergencia."""
    if len(metricas_convergencia) < 4:
        return {"oscilando": False, "coherence": 1.0}

    score = compute_series_coherence(
        np.asarray(metricas_convergencia, dtype=float),
        k_penalty=1.2,
        detrend_degree=detrend_degree,
    )
    oscilando = score < q_minimo
    return {
        "oscilando": oscilando,
        "coherence": round(score, 4),
        "accion": "DETENER_Y_REDIRIGIR" if oscilando else "CONTINUAR",
    }
