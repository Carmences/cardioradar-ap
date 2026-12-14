"""Métricas sin dependencias externas."""
from __future__ import annotations

from collections import Counter
from typing import Sequence


def auc(puntuaciones: Sequence[float], positivos: Sequence[bool]) -> float:
    """Área bajo la curva ROC por el estadístico de Mann-Whitney (con empates)."""
    orden = sorted(range(len(puntuaciones)), key=lambda i: puntuaciones[i])
    rangos, i = [0.0] * len(orden), 0
    while i < len(orden):
        j = i
        while j + 1 < len(orden) and puntuaciones[orden[j + 1]] == puntuaciones[orden[i]]:
            j += 1
        for k in range(i, j + 1):
            rangos[orden[k]] = (i + j) / 2 + 1
        i = j + 1
    n_pos = sum(positivos)
    n_neg = len(positivos) - n_pos
    suma = sum(r for r, y in zip(rangos, positivos) if y)
    return (suma - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)


def kappa(a: Sequence, b: Sequence) -> float:
    """Kappa de Cohen entre dos clasificaciones."""
    n = len(a)
    acuerdo = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    azar = sum(ca[k] * cb.get(k, 0) for k in ca) / n ** 2
    return (acuerdo - azar) / (1 - azar) if azar < 1 else 1.0


def pct(parte: float, total: float) -> str:
    return "n/d" if not total else f"{100 * parte / total:.1f} %".replace(".", ",")
