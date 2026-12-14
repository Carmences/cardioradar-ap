"""Conversión de unidades. El motor trabaja en mg/dL, % (HbA1c) y mg/g (UACR)."""
from __future__ import annotations

from typing import Optional


def colesterol_mmol(mg_dl: Optional[float]) -> Optional[float]:
    return None if mg_dl is None else mg_dl / 38.67


def hba1c_ifcc(pct: Optional[float]) -> Optional[float]:
    """% NGSP -> mmol/mol IFCC (ecuación maestra IFCC-NGSP)."""
    return None if pct is None else 10.929 * (pct - 2.15)


def uacr_mg_g(valor: Optional[float], unidad: str) -> Optional[float]:
    if valor is None:
        return None
    if unidad == "mg/g":
        return valor
    if unidad == "mg/mmol":
        return valor * 8.84
    raise ValueError(f"Unidad de UACR no admitida: {unidad!r}. El dato se rechaza, no se adivina.")
