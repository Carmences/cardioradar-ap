"""Utilidades sobre series temporales de un marcador."""
from __future__ import annotations

from datetime import date
from typing import Callable, Optional

from .ajustes import PARAMS
from .dominio import Paciente, Serie


def n(valor: float, decimales: Optional[int] = None, signo: bool = False) -> str:
    """Número con coma decimal, como se escribe en una historia clínica en español."""
    txt = f"{valor:g}" if decimales is None else f"{valor:.{decimales}f}"
    if signo and valor > 0:
        txt = "+" + txt
    return txt.replace(".", ",").replace("-", "−")


def frescura(fecha: Optional[date], hoy: date, requerido: Optional[int] = None) -> str:
    """vigente | antiguo | caducado | ausente, según la antigüedad del dato."""
    if fecha is None:
        return "ausente"
    dias = (hoy - fecha).days
    if dias <= (requerido if requerido is not None else PARAMS["vigencia_dias"]):
        return "vigente"
    return "antiguo" if dias <= PARAMS["antiguedad_max_dias"] else "caducado"


def persistente(serie: Serie, condicion: Callable[[float], bool]) -> bool:
    """Cronicidad KDIGO: dos valores que cumplen la condición separados al menos 90 días."""
    fechas = sorted(f for f, v in serie if condicion(v))
    return len(fechas) >= 2 and (fechas[-1] - fechas[0]).days >= PARAMS["persistencia_dias"]


def pendiente_anual(serie: Serie) -> Optional[float]:
    """Pendiente por mínimos cuadrados, en unidades por año. None si no hay base suficiente."""
    s = sorted(serie)
    if len(s) < PARAMS["pendiente_min_puntos"] or (s[-1][0] - s[0][0]).days < PARAMS["pendiente_min_dias"]:
        return None
    x = [(f - s[0][0]).days / 365.25 for f, _ in s]
    y = [v for _, v in s]
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxx = sum((xi - mx) ** 2 for xi in x)
    return sum((xi - mx) * (yi - my) for xi, yi in zip(x, y)) / sxx


def serie_fge(p: Paciente) -> Serie:
    """FGe efectivo: creatinina-cistatina si existe y es al menos tan reciente; si no, creatinina."""
    cr, cis = p.serie("fge"), p.serie("fge_cr_cis")
    if cis and (not cr or cis[-1][0] >= cr[-1][0]):
        return cis
    return cr


def tiene_erc(p: Paciente) -> bool:
    """ERC por diagnóstico codificado o por criterios analíticos persistentes."""
    return bool(p.erc_dx) or persistente(serie_fge(p), lambda v: v < 60) \
        or persistente(p.serie("uacr"), lambda v: v >= 30)
