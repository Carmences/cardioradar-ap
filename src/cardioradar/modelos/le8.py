"""Life's Essential 8 (AHA 2022): puntuación de las cuatro conductas, de 0 a 100.

La dieta se puntúa con MEDAS-14 reescalado a la tabla MEPA de 16 ítems de LE8,
que es una adaptación del equipo pendiente de validar.
"""
from __future__ import annotations

from typing import Optional

from ..dominio import Entrevista


def actividad(min_moderada: float) -> int:
    for limite, puntos in ((150, 100), (120, 90), (90, 80), (60, 60), (30, 40), (1, 20)):
        if min_moderada >= limite:
            return puntos
    return 0


def nicotina(estado: str, anios_sin_fumar: Optional[float] = None,
             convive_fumador: bool = False, vapeo: bool = False) -> int:
    if estado == "actual":
        puntos = 0
    elif estado == "exfumador":
        a = anios_sin_fumar if anios_sin_fumar is not None else 0
        puntos = 75 if a >= 5 else 50 if a >= 1 else 25
    else:
        puntos = 100
    if vapeo:
        puntos = min(puntos, 25)
    if convive_fumador and puntos > 0:
        puntos -= 20
    return max(puntos, 0)


def sueno(horas: float) -> int:
    if 7 <= horas < 9:
        return 100
    if 9 <= horas < 10:
        return 90
    if 6 <= horas < 7:
        return 70
    if 5 <= horas < 6 or horas >= 10:
        return 40
    if 4 <= horas < 5:
        return 20
    return 0


def dieta_medas(medas14: int) -> int:
    e = round(medas14 * 16 / 14)
    return 100 if e >= 15 else 80 if e >= 12 else 50 if e >= 8 else 25 if e >= 4 else 0


def conductas(e: Optional[Entrevista]) -> Optional[int]:
    """Media de las cuatro conductas. None si la entrevista no está completa."""
    if e is None or None in (e.actividad_min_semana, e.sueno_horas, e.medas14, e.tabaco):
        return None
    partes = (actividad(e.actividad_min_semana),
              nicotina(e.tabaco, e.anios_sin_fumar, e.convive_fumador, e.vapeo),
              sueno(e.sueno_horas), dieta_medas(e.medas14))
    return round(sum(partes) / 4)
