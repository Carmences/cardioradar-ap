"""Nivel 3: propiedades que el motor debe cumplir con cualquier paciente.

No comparan con una verdad externa: comprueban que el diseño se cumple siempre. Se ejecutan
sobre cualquier cupo, también sobre los datos reales del equipo.
"""
from __future__ import annotations

import json
from collections import Counter
from copy import deepcopy
from datetime import date, timedelta

from ..ajustes import marcadores, perfiles_peticion, temporal
from ..catalogo import COMPLEMENTARIOS, PERFIL_DE, exigibles
from ..dominio import Paciente, Resultado
from ..motor import evaluar_paciente

_RANGO_CONFIANZA = {"N": 0, "P": 1, "C": 2}
_TEXTO = {k: v["texto"] for k, v in perfiles_peticion().items()}
_TEXTOS_COMPLEMENTARIOS = {_TEXTO[m["perfil_peticion"]] for m in marcadores()
                           if m["nivel"] == "complementario" and m.get("perfil_peticion")}


def _propuesto(r: Resultado) -> set[str]:
    """Todo lo que la propuesta pide de forma obligatoria (no opcional) o que ya está en curso."""
    return {d.split(" · ")[0] for i in r.propuesta.items for d in i.detalle} | {_TEXTO[x] for x in r.propuesta.en_curso}


def _resultado(nombre: str, casos: int, fallos: list) -> dict:
    return {"propiedad": nombre, "casos": casos, "fallos": len(fallos), "ejemplos": fallos[:3], "ok": not fallos}


def determinismo(pacientes, hoy):
    fallos = [p.id for p in pacientes[:300]
              if json.dumps(evaluar_paciente(p, hoy).a_dict(), sort_keys=True, default=str)
              != json.dumps(evaluar_paciente(p, hoy).a_dict(), sort_keys=True, default=str)]
    return _resultado("Mismos datos, misma salida", min(len(pacientes), 300), fallos)


def ninguna_alerta_sin_accion(pacientes, hoy):
    """Todo paciente con prioridad tiene algo que autorizar (o ya está en curso)."""
    fallos, n = [], 0
    for p in pacientes:
        r = evaluar_paciente(p, hoy)
        if r.propuesta.prioridad > 0:
            n += 1
            if not r.propuesta.items and not r.propuesta.en_curso:
                fallos.append(p.id)
    return _resultado("Toda prioridad lleva una actuación autorizable", n, fallos)


def nucleo_completo_confirma(pacientes, hoy):
    fallos, n = [], 0
    for p in pacientes:
        r = evaluar_paciente(p, hoy)
        if not r.cobertura.brechas and r.riesgo.grado is not None and not r.riesgo.cota_minima:
            n += 1
            if r.riesgo.confianza != "C":
                fallos.append(p.id)
    return _resultado("Núcleo completo y vigente ⇒ grado confirmado, haya o no complementarios", n, fallos)


def complementario_ausente_es_silencio(pacientes, hoy):
    """Sin ningún complementario: la cobertura del núcleo no cambia y nunca se exige un complementario."""
    fallos = []
    for p in pacientes:
        antes = evaluar_paciente(p, hoy)
        q = deepcopy(p)
        for m in COMPLEMENTARIOS:
            q.series.pop(m, None)
        despues = evaluar_paciente(q, hoy)
        if (despues.cobertura.estados != antes.cobertura.estados
                or _propuesto(despues) & _TEXTOS_COMPLEMENTARIOS
                or any(x.codigo == "D1" for x in despues.propuesta.reglas) != any(x.codigo == "D1" for x in antes.propuesta.reglas)):
            fallos.append(p.id)
    return _resultado("Un complementario ausente no genera actuaciones (ni petición obligatoria ni cambio en el núcleo)", len(pacientes), fallos)


def nucleo_ausente_es_brecha(pacientes, hoy):
    """Quitar un marcador exigible del núcleo: aparece su prueba y el grado nunca queda confirmado más bajo."""
    fallos, n = [], 0
    for p in pacientes:
        antes = evaluar_paciente(p, hoy)
        if antes.riesgo.texto == "Fuera de población diana":   # menores de 40 sin criterio: SCORE2 no aplica
            continue
        for m in exigibles(p):
            if m in ("edad", "sexo") or antes.cobertura.estados.get(m) != "vigente":
                continue
            q = deepcopy(p)
            q.series.pop(m, None)
            if m == "fge":
                q.series.pop("fge_cr_cis", None)
            if m == "tabaquismo":
                q.fumador = None
                if q.entrevista:
                    q.entrevista.tabaco = None
            if m not in exigibles(q):      # p. ej. sin FGe deja de cumplir criterios de ERC
                continue
            n += 1
            d = evaluar_paciente(q, hoy)
            pedido = _TEXTO[PERFIL_DE[m]] in _propuesto(d)
            baja_confirmada = (d.riesgo.confianza == "C" and antes.riesgo.grado is not None
                               and d.riesgo.grado is not None and d.riesgo.grado < antes.riesgo.grado)
            sube_confianza = _RANGO_CONFIANZA[d.riesgo.confianza] > _RANGO_CONFIANZA[antes.riesgo.confianza]
            if not pedido or baja_confirmada or sube_confianza:
                fallos.append(f"{p.id}:{m}")
    return _resultado("Núcleo ausente ⇒ se pide, y nunca se confirma un grado más bajo", n, fallos)


def monotonia(pacientes, hoy):
    """Empeorar un valor nunca baja el grado."""
    peor = {"pas": lambda v: v + 30, "ct": lambda v: v + 60, "hba1c": lambda v: v + 2,
            "fge": lambda v: v * 0.6, "uacr": lambda v: v * 4 + 30, "ldl": lambda v: v + 60}
    fallos, n = [], 0
    for p in pacientes:
        antes = evaluar_paciente(p, hoy)
        if antes.riesgo.grado is None:
            continue
        for m, f in peor.items():
            if not p.serie(m):
                continue
            q = deepcopy(p)
            q.series[m] = [(fecha, f(v)) for fecha, v in q.series[m]]
            if m == "fge":
                q.series.pop("creatinina", None)
            if m == "ldl" and q.serie("ct"):      # el colesterol total sube lo mismo: el perfil sigue siendo coherente
                q.series["ct"] = [(fecha, v + 60) for fecha, v in q.series["ct"]]
            n += 1
            d = evaluar_paciente(q, hoy)
            if d.riesgo.grado is None or d.riesgo.grado < antes.riesgo.grado:
                fallos.append(f"{p.id}:{m}")
    return _resultado("Empeorar un valor nunca baja el grado", n, fallos)


def bucle_cerrado(pacientes, hoy):
    """Si llegan hoy los datos que faltaban, mañana el motor deja de pedirlos."""
    fallos, n = [], 0
    relleno = {"pas": 128, "pad": 78, "imc": 26, "ct": 190, "hdl": 52, "ldl": 110, "tg": 120,
               "hba1c": 5.5, "fge": 85, "uacr": 8}
    for p in pacientes:
        r = evaluar_paciente(p, hoy)
        if not r.cobertura.brechas:
            continue
        n += 1
        q = deepcopy(p)
        for m in r.cobertura.brechas:
            if m == "tabaquismo":
                q.fumador = False
            else:
                q.series.setdefault(m, []).append((hoy, relleno[m]))
                if m == "pas":
                    q.series.setdefault("pad", []).append((hoy, relleno["pad"]))
        d = evaluar_paciente(q, hoy + timedelta(days=1))
        # Solo cuenta como fallo que vuelva a pedirse lo que ya ha llegado; otro dato que
        # caduca justo ese día (vigencia de 365 días) genera, con razón, una petición nueva.
        if set(r.cobertura.brechas) & set(d.cobertura.brechas):
            fallos.append(p.id)
    return _resultado("Bucle cerrado: con el dato registrado, la petición desaparece sola", n, fallos)


def no_se_duplican_peticiones(pacientes, hoy):
    fallos, n = [], 0
    for p in pacientes:
        r = evaluar_paciente(p, hoy)
        pedidas = [x for i in r.propuesta.items if i.tipo == "PETICION" for x in i.detalle]
        if not pedidas:
            continue
        n += 1
        q = deepcopy(p)
        q.peticiones_abiertas = set(perfiles_peticion())
        d = evaluar_paciente(q, hoy)
        if len(pedidas) != len(set(pedidas)) or any(i.tipo == "PETICION" for i in d.propuesta.items):
            fallos.append(p.id)
    return _resultado("Ninguna prueba se pide dos veces ni se repite si ya está solicitada", n, fallos)


PROPIEDADES = (determinismo, ninguna_alerta_sin_accion, nucleo_completo_confirma, complementario_ausente_es_silencio,
               nucleo_ausente_es_brecha, monotonia, bucle_cerrado, no_se_duplican_peticiones)


def comprobar(pacientes: list[Paciente], hoy: date) -> list[dict]:
    return [f(pacientes, hoy) for f in PROPIEDADES]


def sensibilidad(pacientes: list[Paciente], hoy: date) -> list[dict]:
    """Cuánto cambian las salidas al mover los parámetros de diseño menos respaldados."""
    base = [evaluar_paciente(p, hoy) for p in pacientes]
    def comparar(nombre, **cambios):
        with temporal(**cambios):
            nuevo = [evaluar_paciente(p, hoy) for p in pacientes]
        n = len(base)
        return {"cambio": nombre,
                "cambia_prioridad": sum(a.propuesta.prioridad != b.propuesta.prioridad for a, b in zip(base, nuevo)) / n,
                "cambia_grado": sum(a.riesgo.grado != b.riesgo.grado for a, b in zip(base, nuevo)) / n,
                "cambia_confianza": sum(a.riesgo.confianza != b.riesgo.confianza for a, b in zip(base, nuevo)) / n,
                "p3_o_mas": sum(b.propuesta.prioridad >= 3 for b in nuevo) / n}
    from ..ajustes import PARAMS
    exig_730 = {m: {k: (730 if v == 365 else v) for k, v in d.items()} for m, d in PARAMS["nucleo_exigible"].items()}
    return [
        {"cambio": "Valores actuales", "cambia_prioridad": 0, "cambia_grado": 0, "cambia_confianza": 0,
         "p3_o_mas": sum(b.propuesta.prioridad >= 3 for b in base) / len(base)},
        comparar("Vigencia de 12 a 24 meses", vigencia_dias=730, nucleo_exigible=exig_730),
        comparar("Región SCORE2 moderada en vez de baja", region_score2="moderada"),
        comparar("Cambio de FGe relevante: 25 % en vez de 20 %", fge_cambio_pct=25),
        comparar("Pendiente rápida: −4 en vez de −5 al año", fge_pendiente_rapida=-4.0),
        comparar("Ecuación CKD-EPI 2021 en el control de calidad", ecuacion_fge="ckd_epi_2021"),
    ]


def carga(resultados: list[Resultado]) -> dict:
    """Qué trabajo genera el motor y de qué tipo."""
    n = len(resultados)
    con_p = [r for r in resultados if r.propuesta.prioridad > 0]
    return {"n": n,
            "prioridad": dict(sorted(Counter(r.propuesta.prioridad for r in resultados).items())),
            "grado": dict(sorted(Counter(r.riesgo.texto for r in resultados).items())),
            "confianza": dict(sorted(Counter(r.riesgo.confianza for r in resultados).items())),
            "nucleo_completo": sum(1 for r in resultados if not r.cobertura.brechas) / n,
            "brechas": dict(Counter(m for r in resultados for m in r.cobertura.brechas).most_common()),
            "items": dict(Counter(i.tipo for r in resultados for i in r.propuesta.items).most_common()),
            "reglas_por_paciente": sum(len(r.propuesta.reglas) for r in con_p) / max(len(con_p), 1),
            "items_por_paciente": sum(len(r.propuesta.items) for r in con_p) / max(len(con_p), 1),
            "reglas": dict(Counter(x.codigo for r in resultados for x in r.propuesta.reglas).most_common()),
            "rol": dict(Counter(r.propuesta.rol for r in con_p if r.propuesta.prioridad >= 2))}
