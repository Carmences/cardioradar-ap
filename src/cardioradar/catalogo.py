"""Catálogo de los 23 marcadores y cobertura del núcleo.

Regla de oro
  Núcleo (1-12): si falta uno exigible para el perfil del paciente, es una brecha.
      El motor propone obtenerlo y, si es entrada del grado, baja la confianza.
  Complementario (13-23): si existe, refina. Si no existe, silencio.
"""
from __future__ import annotations

from datetime import date

from .ajustes import PARAMS, marcadores
from .dominio import Cobertura, Paciente
from .series import frescura, serie_fge, tiene_erc

MARCADORES = {m["id"]: m for m in marcadores()}
NUCLEO = tuple(m["id"] for m in marcadores() if m["nivel"] == "nucleo")
COMPLEMENTARIOS = tuple(m["id"] for m in marcadores() if m["nivel"] == "complementario")
# Marcador del núcleo -> perfil que aparece en la petición o en la consulta
PERFIL_DE = {m["id"]: m["perfil_peticion"] for m in marcadores() if m.get("perfil_peticion")}
PERFIL_DE["tabaquismo"] = "tabaquismo"


def perfiles(p: Paciente) -> list[str]:
    """Marcos clínicos del paciente. 'general' es toda persona de la población diana."""
    out = ["general"]
    if p.dm2:
        out.append("dm2")
    if p.hta:
        out.append("hta")
    if tiene_erc(p):
        out.append("erc")
    if p.ecva:
        out.append("ecva")
    return out


def en_poblacion_diana(p: Paciente) -> bool:
    return p.edad >= PARAMS["poblacion_diana_edad_min"] or p.dm2 or p.hta or p.ecva or tiene_erc(p)


def exigibles(p: Paciente) -> dict:
    """Marcadores del núcleo exigibles para este paciente y su vigencia máxima en días."""
    marcos = perfiles(p)
    out = {"edad": None, "sexo": None}
    for marcador, por_perfil in PARAMS["nucleo_exigible"].items():
        requisitos = [por_perfil[m] for m in marcos if m in por_perfil]
        if not requisitos:
            continue
        out[marcador] = "registrado" if "registrado" in requisitos else min(requisitos)
    return out


def _fecha_ultimo(p: Paciente, marcador: str):
    serie = serie_fge(p) if marcador == "fge" else p.serie(marcador)
    return serie[-1][0] if serie else None


def cobertura(p: Paciente, hoy: date) -> Cobertura:
    estados = {}
    for marcador, requerido in exigibles(p).items():
        if marcador in ("edad", "sexo"):
            estados[marcador] = "vigente"
        elif marcador == "tabaquismo":
            estados[marcador] = "vigente" if p.fumador is not None else "ausente"
        else:
            estados[marcador] = frescura(_fecha_ultimo(p, marcador), hoy, requerido)
    presentes = [c for c in COMPLEMENTARIOS if p.serie(c)]
    if p.fecha_ecg:
        presentes.append("ecg")
    if "no_hdl" not in presentes and p.serie("ct") and p.serie("hdl"):
        presentes.append("no_hdl")
    return Cobertura(perfiles=perfiles(p), estados=estados,
                     brechas=[m for m, e in estados.items() if e != "vigente"],
                     complementarios_presentes=sorted(presentes))
