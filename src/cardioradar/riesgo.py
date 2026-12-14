"""Salida 2: grado de riesgo cardiovascular global G1-G4 con su confianza.

  grado = máximo(suelo clínico, grado del modelo)
  suelo  = grado mínimo que fija un diagnóstico o un daño de órgano (guías ESC)
  modelo = SCORE2, SCORE2-OP o SCORE2-Diabetes, según edad y diabetes
Nunca se devuelve «bajo» por falta de datos: sin base suficiente, el grado es «no clasificable».
"""
from __future__ import annotations

from datetime import date
from typing import Optional

from .ajustes import PARAMS
from .catalogo import en_poblacion_diana
from .dominio import Paciente, Riesgo
from .modelos import score2 as m
from .series import n, frescura, persistente, serie_fge, tiene_erc

GRADOS = {1: "G1 bajo", 2: "G2 moderado", 3: "G3 alto", 4: "G4 muy alto"}
ENTRADAS = {"SCORE2": ("pas", "ct", "hdl"), "SCORE2-OP": ("pas", "ct", "hdl"),
            "SCORE2-Diabetes": ("pas", "ct", "hdl", "hba1c", "fge")}


def modelo_aplicable(p: Paciente) -> Optional[str]:
    if p.ecva or p.edad < 40:
        return None
    if p.edad >= 70:
        return "SCORE2-OP"
    return "SCORE2-Diabetes" if p.dm2 else "SCORE2"


def entradas_grado(p: Paciente) -> tuple[str, ...]:
    """Marcadores del núcleo que pueden cambiar el grado de este paciente."""
    if p.ecva:
        return ()                # el grado ya es el máximo: ningún dato pendiente puede cambiarlo
    base = ENTRADAS.get(modelo_aplicable(p), ())
    suelo = ("ldl",)             # un LDL >190 mg/dL fija por sí solo un grado alto
    renal = ("fge", "uacr") if (p.dm2 or p.hta or tiene_erc(p)) else ()
    return tuple(dict.fromkeys(base + suelo + renal))


def _ultimo(p: Paciente, marcador: str, hoy: date):
    serie = serie_fge(p) if marcador == "fge" else p.serie(marcador)
    if not serie:
        return None, "ausente"
    return serie[-1][1], frescura(serie[-1][0], hoy)


def suelo_clinico(p: Paciente, hoy: date) -> tuple[Optional[int], Optional[str], bool]:
    """Devuelve (grado mínimo, motivo, firme). «Firme» = no depende de datos antiguos.

    Se evalúan todos los criterios y se queda el de mayor grado; a igual grado, el firme.
    """
    if p.ecva:
        return 4, "Enfermedad cardiovascular aterosclerótica documentada [GUÍA ESC 2021]", True
    candidatos: list[tuple[int, bool, str]] = []
    fge_s, uacr_s = serie_fge(p), p.serie("uacr")
    fge, f_fge = _ultimo(p, "fge", hoy)
    uacr, f_uacr = _ultimo(p, "uacr", hoy)
    usable = ("vigente", "antiguo")
    if f_fge in usable and f_uacr in usable:
        firme = f_fge == "vigente" and f_uacr == "vigente"
        # Un valor alterado solo cuenta si es persistente (dos determinaciones separadas 90 días)
        fge_ok = fge >= 60 or persistente(fge_s, lambda v: v < 60)
        alb_ok = uacr < 30 or persistente(uacr_s, lambda v: v >= 30)
        if fge_ok and alb_ok:
            if p.dm2 and (fge < 45 or (fge < 60 and 30 <= uacr <= 300) or uacr > 300):
                candidatos.append((4, firme, "Diabetes con daño grave de órgano diana [GUÍA ESC 2023]"))
            elif not p.dm2 and (fge < 30 or (fge < 45 and uacr > 30)):
                candidatos.append((4, firme, "Enfermedad renal crónica grave [GUÍA ESC 2021]"))
            elif not p.dm2 and (fge < 45 or (fge < 60 and 30 <= uacr <= 300) or uacr > 300):
                candidatos.append((3, firme, "Enfermedad renal crónica moderada [GUÍA ESC 2021]"))
    if p.dm2 and p.microangiopatia_territorios >= 3:
        candidatos.append((4, True, "Diabetes con microangiopatía en tres territorios [GUÍA ESC 2023]"))
    aislado = PARAMS["factor_aislado"]
    for marcador, etiqueta in (("ct", "colesterol total"), ("ldl", "LDL"), ("pas", "PAS"), ("pad", "PAD")):
        valor, estado = _ultimo(p, marcador, hoy)
        limite = aislado[marcador]
        if estado in usable and (valor > limite if marcador in ("ct", "ldl") else valor >= limite):
            candidatos.append((3, estado == "vigente", f"Factor aislado muy elevado: {etiqueta} {n(valor)} [GUÍA ESC 2021]"))
    limite = PARAMS["lpa_suelo"].get(p.lpa_unidad)
    if p.serie("lpa") and limite and p.serie("lpa")[-1][1] >= limite:      # la Lp(a) no caduca: es un rasgo estable
        candidatos.append((3, True, f"Lp(a) muy elevada: {n(p.serie('lpa')[-1][1])} {p.lpa_unidad} [GUÍA EAS 2022]"))
    if not candidatos:
        return None, None, False
    grado, firme, motivo = max(candidatos, key=lambda c: (c[0], c[1]))
    return grado, motivo, firme


def _grado_modelo(p: Paciente, modelo: str, v: dict) -> tuple[float, int, bool]:
    region, cota = PARAMS["region_score2"], False
    if modelo == "SCORE2-Diabetes":
        edad_dx = p.edad_dx_dm
        if edad_dx is None:        # sin edad al diagnóstico: se asume diagnóstico actual = riesgo mínimo
            edad_dx, cota = p.edad, True
        r = m.score2_diabetes(p.edad, p.sexo, p.fumador, v["pas"], v["ct"], v["hdl"], edad_dx,
                              v["hba1c"], v["fge"], region)
        a, b, c = PARAMS["score2d_umbrales"]
        return r, (1 if r < a else 2 if r < b else 3 if r < c else 4), cota
    if modelo == "SCORE2-OP":
        r = m.score2_op(p.edad, p.sexo, p.fumador, v["pas"], v["ct"], v["hdl"], p.dm2, region)
        banda = ">=70"
    else:
        r = m.score2(p.edad, p.sexo, p.fumador, v["pas"], v["ct"], v["hdl"], region)
        banda = "<50" if p.edad < 50 else "50-69"
    alto, muy_alto = PARAMS["score2_umbrales"][banda]
    return r, (2 if r < alto else 3 if r < muy_alto else 4), cota


def grado_global(p: Paciente, hoy: date) -> Riesgo:
    if not en_poblacion_diana(p):
        return Riesgo(None, "Fuera de población diana", "N", None, None,
                      ["Menor de 40 años sin diabetes, hipertensión, ERC ni enfermedad cardiovascular"],
                      fuera_de_poblacion=True)
    modelo = modelo_aplicable(p)
    suelo, motivo, firme = suelo_clinico(p, hoy)
    riesgo_pct, grado_modelo, cota, modo = None, None, False, "C"
    if modelo:
        datos = {c: _ultimo(p, c, hoy) for c in ENTRADAS[modelo]}
        estados = [e for _, e in datos.values()]
        if p.fumador is not None and not any(e in ("ausente", "caducado") for e in estados):
            modo = "A" if all(e == "vigente" for e in estados) else "B"
            riesgo_pct, grado_modelo, cota = _grado_modelo(p, modelo, {c: v for c, (v, _) in datos.items()})
    candidatos = [g for g in (suelo, grado_modelo) if g is not None]
    if not candidatos:
        motivo_n = ("Menor de 40 años: SCORE2 no es aplicable y no hay criterio clínico que fije un grado [GUÍA ESC 2021]"
                    if modelo is None else
                    "Faltan entradas del modelo y no hay ningún criterio clínico que fije un grado")
        return Riesgo(None, "No clasificable", "N", modelo, None, [motivo_n], modo=modo)
    grado = max(candidatos)
    completos = p.fumador is not None and not cota and \
        all(_ultimo(p, c, hoy)[1] == "vigente" for c in entradas_grado(p))
    techo_firme = grado == 4 and suelo == 4 and firme     # ningún dato pendiente puede cambiar un G4 confirmado
    confianza = "C" if (completos or techo_firme) else "P"
    motivos = [x for x in (motivo, f"{modelo} = {n(riesgo_pct)} %" + (" (cota mínima)" if cota else "")
                           if riesgo_pct is not None else None) if x]
    lpa, limite = p.ultimo("lpa")[1], PARAMS["lpa_modificador"].get(p.lpa_unidad)
    if lpa is not None and limite and limite <= lpa < PARAMS["lpa_suelo"][p.lpa_unidad] and grado < 4:
        motivos.append(f"Lp(a) {n(lpa)} {p.lpa_unidad}: modificador de riesgo, a valorar por el profesional de medicina [GUÍA EAS 2022]")
    return Riesgo(grado, GRADOS[grado], confianza, modelo, riesgo_pct, motivos, cota_minima=cota, modo=modo,
                  suelo=suelo)
