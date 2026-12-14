"""Nivel 2: comportamiento del motor con datos ajenos (conjuntos públicos de Kaggle)."""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date
from statistics import mean

from ..adaptadores import kaggle
from ..modelos.renal import ECUACIONES_FGE
from ..motor import evaluar_cupo
from .metricas import auc

HOY = date(2026, 11, 14)
SENALES_RENALES = ("R1", "R2", "R4", "R5")


def mace(ruta) -> dict:
    """Salida 2 frente a una etiqueta externa de riesgo de evento cardiovascular mayor."""
    pacientes, etiquetas = kaggle.mace_transversal(ruta, HOY)
    resultados = evaluar_cupo(pacientes, HOY)
    por_grado = defaultdict(list)
    for r, y in zip(resultados, etiquetas):
        por_grado[r.riesgo.texto].append(y)
    clasificados = [(r.riesgo.grado, y) for r, y in zip(resultados, etiquetas) if r.riesgo.grado]
    return {"n": len(pacientes), "prevalencia": mean(etiquetas),
            "por_grado": {g: {"n": len(v), "alto": mean(v)} for g, v in sorted(por_grado.items())},
            "auc_grado": auc([g for g, _ in clasificados], [y for _, y in clasificados]),
            "auc_edad": auc([p.edad for p in pacientes], etiquetas),
            "confianza": dict(Counter(r.riesgo.confianza for r in resultados))}


def ehr_anticipacion(ruta, corte: int = 12) -> dict:
    """Corte temporal: el motor ve hasta el mes 12; se mira qué pasa en el mes 18."""
    pacientes, futuro = kaggle.ehr_longitudinal(ruta, hasta_mes=corte)
    hoy = kaggle.fecha_corte(corte)
    resultados = evaluar_cupo(pacientes, hoy)
    filas = []
    for r in resultados:
        fut = futuro[r.id]
        codigos = {x.codigo for x in r.propuesta.reglas}
        filas.append({"senal": bool(codigos & set(SENALES_RENALES)), "codigos": codigos,
                      "cambio": fut["fge_final"] - fut["fge_ultimo_visto"],
                      "progresa": fut["etiqueta_final"] in ("Moderate_Progression", "Rapid_Progression"),
                      "P": r.propuesta.prioridad})
    def resumen(grupo):
        return {"n": len(grupo), "cambio_medio": mean(f["cambio"] for f in grupo) if grupo else None,
                "progresa": mean(f["progresa"] for f in grupo) if grupo else None}
    con, sin = [f for f in filas if f["senal"]], [f for f in filas if not f["senal"]]
    por_regla = {c: resumen([f for f in filas if c in f["codigos"]]) for c in SENALES_RENALES}
    return {"n": len(filas), "corte_mes": corte, "con_senal": resumen(con), "sin_senal": resumen(sin),
            "por_regla": por_regla, "prioridad": dict(sorted(Counter(f["P"] for f in filas).items())),
            "auc_prioridad": auc([f["P"] for f in filas], [f["progresa"] for f in filas]),
            "reglas": dict(Counter(c for f in filas for c in f["codigos"]).most_common()),
            "no_evaluables": sorted(set(resultados[0].propuesta.no_evaluables))}


def calidad_del_dato(ruta_ehr) -> dict:
    """Lo que encuentra el control de calidad en un conjunto ajeno."""
    pacientes, _ = kaggle.ehr_longitudinal(ruta_ehr)
    resultados = evaluar_cupo(pacientes, kaggle.fecha_corte(18))
    hallazgos = Counter(h["codigo"] for r in resultados for h in r.hallazgos_calidad)
    # FGe informado frente a CKD-EPI recalculado en todas las visitas
    difs = []
    for p in pacientes:
        crea = dict(p.series["creatinina"])
        for f, v in p.series["fge"]:
            calc = ECUACIONES_FGE["ckd_epi_2009"](crea[f], p.edad, p.sexo)
            difs.append(abs(v - calc) / calc * 100)
    return {"pacientes": len(pacientes), "hallazgos": dict(hallazgos),
            "pacientes_con_hallazgo": sum(1 for r in resultados if r.hallazgos_calidad),
            "fge_incoherente_pct": sum(d > 20 for d in difs) / len(difs), "visitas": len(difs)}
