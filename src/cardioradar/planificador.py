"""Lista semanal con tope de capacidad por profesional.

P4 (seguridad) entra siempre y, si desborda la capacidad, se señala.
P3 y P2 entran por orden mientras quede hueco en **todos** los perfiles que deciden algo en el paciente
(si en un paciente deciden medicina y enfermería, ocupa un hueco de cada uno); el resto espera y sube puestos.
P1 no ocupa hueco: se resuelve cuando el paciente acude por otro motivo.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from .ajustes import PARAMS
from .dominio import Paciente, Resultado


@dataclass
class Plan:
    esta_semana: list[Resultado] = field(default_factory=list)
    en_espera: list[Resultado] = field(default_factory=list)
    oportunistas: list[Resultado] = field(default_factory=list)
    sin_accion: list[Resultado] = field(default_factory=list)
    uso: dict[str, int] = field(default_factory=dict)
    capacidad: dict[str, int] = field(default_factory=dict)
    desborde_p4: dict[str, int] = field(default_factory=dict)


def _orden(r: Resultado, espera_dias: int):
    """Primero lo más urgente; a igual prioridad, mayor riesgo; después, quien más lleva esperando."""
    return (-r.propuesta.prioridad, -(r.riesgo.grado or 0), -espera_dias, r.id)


def deciden(r: Resultado) -> list[str]:
    """Perfiles que tienen algo que decidir o autorizar en el paquete del paciente."""
    roles = {i.autoriza for i in r.propuesta.items} | ({r.propuesta.rol} if r.propuesta.rol else set())
    return [x for x in ("MED", "ENF") if x in roles]


def planificar(resultados: list[Resultado], pacientes: list[Paciente], hoy: date,
               capacidad: Optional[dict[str, int]] = None) -> Plan:
    capacidad = capacidad or PARAMS["capacidad_semana_demo"]
    espera = {p.id: (hoy - p.en_cola_desde).days if p.en_cola_desde else 0 for p in pacientes}
    plan = Plan(uso={"MED": 0, "ENF": 0}, capacidad={r: capacidad[r] for r in ("MED", "ENF")},
                desborde_p4={"MED": 0, "ENF": 0})
    for r in sorted(resultados, key=lambda r: _orden(r, espera.get(r.id, 0))):
        P, roles = r.propuesta.prioridad, deciden(r)
        if P == 0:
            plan.sin_accion.append(r)
        elif P == 1:
            plan.oportunistas.append(r)
        elif P == 4 or all(plan.uso[x] < plan.capacidad[x] for x in roles):
            for x in roles:
                if plan.uso[x] >= plan.capacidad[x]:
                    plan.desborde_p4[x] += 1
                plan.uso[x] += 1
            plan.esta_semana.append(r)
        else:
            plan.en_espera.append(r)
    return plan
