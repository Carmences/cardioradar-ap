"""Lo que ocurre cuando el profesional sanitario pulsa un botón.

El motor no guarda estado; el estado vive en la historia clínica. Este módulo es el contrato
mínimo con ella: qué se apunta al autorizar o descartar, y qué queda en el registro de auditoría.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Optional

from .dominio import Item, Paciente
from .protocolo import CITA

MOTIVOS_DESCARTE = ("Ya está hecho o previsto", "No procede en este paciente", "El paciente lo rechaza",
                    "Contraindicación o intolerancia", "Dato erróneo")
_FARMACO_DE = {"T1": "isglt2", "T2": "isglt2", "T3": "srra", "T4": "estatina"}


@dataclass(frozen=True)
class Evento:
    """Una línea del registro de auditoría."""
    fecha: date
    paciente: str
    accion: str                 # autorizado | descartado
    tipo: str
    detalle: tuple[str, ...]
    reglas: tuple[str, ...]
    profesional: str
    motivo: Optional[str] = None


def autorizar(p: Paciente, item: Item, hoy: date, profesional: str) -> Evento:
    """Autorizar una petición la deja «en curso»: el motor no la vuelve a proponer."""
    if item.tipo == "PETICION":
        p.peticiones_abiertas |= set(item.pruebas)
    elif item.tipo == "CONSULTA_ENF":
        p.peticiones_abiertas.add(CITA)
    else:                       # revisión, ficha, interconsulta o verificación: queda hecha
        p.descartes.update({codigo: hoy for codigo in item.reglas})
    return Evento(hoy, p.id, "autorizado", item.tipo, tuple(item.detalle), tuple(item.reglas), profesional)


def descartar(p: Paciente, item: Item, hoy: date, profesional: str, motivo: str) -> Evento:
    """Descartar calla las reglas del elemento. Una intolerancia las calla para siempre."""
    p.descartes.update({codigo: hoy for codigo in item.reglas})
    if motivo == "Contraindicación o intolerancia":
        p.intolerancias |= {_FARMACO_DE[c] for c in item.reglas if c in _FARMACO_DE}
    return Evento(hoy, p.id, "descartado", item.tipo, tuple(item.detalle), tuple(item.reglas), profesional, motivo)
