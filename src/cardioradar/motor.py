"""Punto de entrada del motor: un paciente entra, dos salidas salen.

    calidad del dato → cobertura del núcleo → grado (salida 2) → protocolo (salida 1)

El motor no guarda estado: cada noche vuelve a evaluar a todo el cupo con los datos que haya.
Si la prueba pedida ya tiene resultado, la regla que la pidió deja de cumplirse sola.
"""
from __future__ import annotations

from datetime import date
from typing import Iterable

from . import calidad, catalogo, protocolo, riesgo
from .dominio import Paciente, Resultado


def evaluar_paciente(p: Paciente, hoy: date) -> Resultado:
    limpio, hallazgos = calidad.revisar(p, hoy)
    if limpio.fumador is None and limpio.entrevista and limpio.entrevista.tabaco:
        limpio.fumador = limpio.entrevista.tabaco == "actual"
    cobertura = catalogo.cobertura(limpio, hoy)
    grado = riesgo.grado_global(limpio, hoy)
    propuesta = protocolo.construir(limpio, hoy, grado, cobertura, hallazgos)
    return Resultado(id=p.id, riesgo=grado, cobertura=cobertura, hallazgos_calidad=hallazgos, propuesta=propuesta)


def evaluar_cupo(pacientes: Iterable[Paciente], hoy: date) -> list[Resultado]:
    return [evaluar_paciente(p, hoy) for p in pacientes]
