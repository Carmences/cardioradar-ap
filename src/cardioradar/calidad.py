"""Control de calidad del dato, antes de cualquier cálculo.

Un dato imposible no se usa: se pone en cuarentena y se propone verificarlo.
Un dato dudoso se usa, pero se avisa. Devuelve una copia limpia del paciente.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import date

from .ajustes import PARAMS, auxiliares, marcadores
from .dominio import Paciente
from .modelos.renal import ECUACIONES_FGE
from .series import n

_RANGOS: dict[str, tuple[float, float]] = {}
for _m in marcadores() + auxiliares():
    r = _m.get("plausible")
    if isinstance(r, dict):
        _RANGOS.update({k: tuple(v) for k, v in r.items()})
    elif r:
        _RANGOS[_m["id"]] = tuple(r)


def _hallazgo(codigo: str, mensaje: str, cuarentena: bool) -> dict:
    return {"codigo": codigo, "mensaje": mensaje, "cuarentena": cuarentena}


def revisar(p: Paciente, hoy: date) -> tuple[Paciente, list[dict]]:
    limpio, hallazgos = deepcopy(p), []

    # Q1 valores fuera del rango plausible o con fecha futura: cuarentena
    for marcador, serie in list(limpio.series.items()):
        lo, hi = _RANGOS.get(marcador, (float("-inf"), float("inf")))
        buenos = []
        for fecha, valor in serie:
            if fecha > hoy:
                hallazgos.append(_hallazgo("Q1", f"{marcador} con fecha futura ({fecha.isoformat()})", True))
            elif not lo <= valor <= hi:
                hallazgos.append(_hallazgo("Q1", f"{marcador} = {n(valor)} el {fecha.isoformat()}", True))
            else:
                buenos.append((fecha, valor))
        limpio.series[marcador] = buenos

    # Q2 PAD mayor o igual que PAS en la misma toma: cuarentena de la toma
    pad = dict(limpio.series.get("pad", []))
    malas = {f for f, v in limpio.series.get("pas", []) if f in pad and pad[f] >= v}
    for f in sorted(malas):
        hallazgos.append(_hallazgo("Q2", f"PAS {n(dict(limpio.series['pas'])[f])} / PAD {n(pad[f])} el {f.isoformat()}", True))
    for m in ("pas", "pad"):
        limpio.series[m] = [(f, v) for f, v in limpio.series.get(m, []) if f not in malas]

    # Q3 perfil lipídico imposible (fracción mayor que el total): cuarentena del perfil de ese día
    ct, hdl, ldl = (dict(limpio.series.get(m, [])) for m in ("ct", "hdl", "ldl"))
    malos = set()
    for f, total in ct.items():
        h, l = hdl.get(f), ldl.get(f)
        if (h is not None and h >= total) or (l is not None and l >= total) or \
                (h is not None and l is not None and h + l > total * (1 + PARAMS["lipidos_tolerancia_pct"] / 100)):
            malos.add(f)
            hallazgos.append(_hallazgo("Q3", f"CT {n(total)}, HDL {h}, LDL {l} el {f.isoformat()}", True))
    for m in ("ct", "hdl", "ldl", "tg"):
        limpio.series[m] = [(f, v) for f, v in limpio.series.get(m, []) if f not in malos]

    # Q4 FGe informado frente a CKD-EPI recalculado con la creatinina del mismo día: aviso
    fge, crea = limpio.serie("fge"), dict(limpio.series.get("creatinina", []))
    if fge and fge[-1][0] in crea:
        f, informado = fge[-1]
        calculado = ECUACIONES_FGE[PARAMS["ecuacion_fge"]](crea[f], limpio.edad, limpio.sexo)
        if abs(informado - calculado) / calculado * 100 > PARAMS["fge_discrepancia_pct"]:
            hallazgos.append(_hallazgo("Q4", f"FGe informado {n(informado)}, calculado {calculado:.0f} "
                                             f"con creatinina {n(crea[f])}", False))

    # Q6 tabaquismo contradictorio entre ficha y entrevista: aviso
    e = limpio.entrevista
    if e and e.tabaco and limpio.fumador is not None and (e.tabaco == "actual") != limpio.fumador:
        hallazgos.append(_hallazgo("Q6", f"ficha: {'fumador' if limpio.fumador else 'no fumador'}; "
                                         f"entrevista: {e.tabaco}", False))

    # Edad al diagnóstico imposible: se ignora (el modelo dará una cota mínima)
    if limpio.edad_dx_dm is not None and not 0 < limpio.edad_dx_dm <= limpio.edad:
        hallazgos.append(_hallazgo("Q1", f"edad al diagnóstico de diabetes = {limpio.edad_dx_dm}", True))
        limpio.edad_dx_dm = None
    return limpio, hallazgos
