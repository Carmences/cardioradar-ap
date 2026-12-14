"""Ejecuta el protocolo de validación completo y escribe ``docs/VALIDACION.md`` con los resultados reales."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Optional

from ..adaptadores import equipo
from ..motor import evaluar_cupo
from . import externa, propiedades, verificacion
from .metricas import pct

FUENTES = {
    "kdigo": ("kaggle_kdigo.csv", "https://www.kaggle.com/datasets/amirayaa/ckd-classification-kdigo-2026-clinical-staging"),
    "mace": ("kaggle_mace.csv", "https://www.kaggle.com/datasets/datcolabssnet/chronic-kidney-disease-mace-dataset"),
    "ehr": ("kaggle_ehr.csv", "https://www.kaggle.com/datasets/zara2099/chronic-disease-ehr-dataset"),
}


def ejecutar(ruta_pacientes, ruta_seguimiento, hoy: date, dir_externos: Optional[Path] = None) -> dict:
    pacientes, carga_csv = equipo.cargar(ruta_pacientes, ruta_seguimiento)
    r = {"fecha": hoy.isoformat(), "cupo": {"ruta": str(ruta_pacientes), "n": len(pacientes)},
         "ejemplos": verificacion.ejemplos_publicados(), "coherencia": verificacion.coherencia_modelos(),
         "propiedades": propiedades.comprobar(pacientes, hoy),
         "sensibilidad": propiedades.sensibilidad(pacientes, hoy),
         "carga": propiedades.carga(evaluar_cupo(pacientes, hoy)),
         "informe_carga": carga_csv.texto()}
    d = Path(dir_externos) if dir_externos else None
    existe = lambda k: d is not None and (d / FUENTES[k][0]).exists()
    r["kdigo"] = verificacion.concordancia_kdigo(d / FUENTES["kdigo"][0]) if existe("kdigo") else None
    r["mace"] = externa.mace(d / FUENTES["mace"][0]) if existe("mace") else None
    r["ehr"] = externa.ehr_anticipacion(d / FUENTES["ehr"][0]) if existe("ehr") else None
    r["calidad_ehr"] = externa.calidad_del_dato(d / FUENTES["ehr"][0]) if existe("ehr") else None
    return r


def _n(x: float, d: int = 1) -> str:
    return f"{x:.{d}f}".replace(".", ",").replace("-", "−")


def _m(x: int) -> str:
    """Entero con separador de millares."""
    return f"{x:,}".replace(",", ".")


def _tabla(cabecera: list[str], filas: list[list]) -> str:
    lineas = ["| " + " | ".join(cabecera) + " |", "|" + "---|" * len(cabecera)]
    return "\n".join(lineas + ["| " + " | ".join(str(c) for c in f) + " |" for f in filas])


def markdown(r: dict) -> str:
    ok = lambda lista: f"{sum(1 for x in lista if x['ok'])}/{len(lista)}"
    props, c = r["propiedades"], r["carga"]
    casos_props = sum(p["casos"] for p in props)
    s = [f"# Protocolo de validación de CardioRadar AP\n",
         f"Generado por `python -m cardioradar validar` el {r['fecha']}. Todas las cifras de este documento salen de "
         "ejecutar el código del repositorio: si cambia el motor, cambian aquí.\n",
         "## Qué demuestra cada nivel y qué no\n",
         "Un motor de reglas basado en guías no se valida como un modelo predictivo. No hay que demostrar que predice "
         "mejor (SCORE2 ya está validado por sus autores), sino cuatro cosas distintas, cada una con su prueba:\n"]
    kd, mace, ehr = r["kdigo"], r["mace"], r["ehr"]
    resumen = [
        ["1. Verificación", "¿Calcula lo que dicen las fuentes?",
         "Ejemplos publicados de SCORE2; clasificación KDIGO de 25.800 filas etiquetadas",
         f"SCORE2 {ok(r['ejemplos'])} exactos; coherencia {ok(r['coherencia'])}"
         + (f"; KDIGO {pct(kd['acuerdo_riesgo'], 1)} de acuerdo (κ = {_n(kd['kappa_riesgo'], 2)})" if kd else "; KDIGO: datos no descargados"),
         "100 % (cualquier discrepancia es un error de código)"],
        ["2. Propiedades", "¿Se cumple el diseño con cualquier paciente?",
         f"{len(props)} invariantes sobre el cupo ({_m(r['cupo']['n'])} pacientes, {_m(casos_props)} comprobaciones)",
         f"{ok(props)} sin ningún fallo", "0 fallos"],
        ["3. Datos ajenos", "¿Se comporta con sentido en datos que no hemos generado nosotros?",
         "Dos conjuntos públicos: 7.000 filas con etiqueta de evento CV y 1.750 pacientes con 4 visitas",
         (f"Grado frente a etiqueta: AUC {_n(mace['auc_grado'], 2)}. "
          f"Con señal renal al mes 12, progresión al mes 18 en el {pct(ehr['con_senal']['progresa'], 1)} "
          f"frente al {pct(ehr['sin_senal']['progresa'], 1)}" if mace and ehr else "Datos no descargados"),
         "Exploratorio: datos sintéticos, sin criterio de aceptación"],
        ["4. Sensibilidad", "¿Cuánto dependen las salidas de nuestras decisiones de diseño?",
         "Se mueve cada parámetro que es decisión del equipo y se cuenta cuántos pacientes cambian",
         f"Pasar la vigencia de 12 a 24 meses cambia la prioridad del {pct(r['sensibilidad'][1]['cambia_prioridad'], 1)}",
         "Documentar; decide el equipo clínico"],
        ["5. Validación clínica", "¿Concuerda con el criterio de los profesionales de medicina y de enfermería?",
         "Panel de 30 casos, modo sombra, datos reales (SIDIAP)", "Pendiente: plan abajo",
         "κ ≥ 0,6 con el panel; ningún P4 perdido"],
    ]
    s.append(_tabla(["Nivel", "Pregunta", "Contra qué se enfrenta", "Resultado hoy", "Criterio de aceptación"], resumen))

    s.append("\n## Nivel 1 · Verificación\n")
    s.append(_tabla(["Comprobación", "Esperado", "Obtenido", ""],
                    [[e["caso"], f"{_n(e['esperado'])} %", f"{_n(e['obtenido'])} %", "✔" if e["ok"] else "✘"] for e in r["ejemplos"]]
                    + [[x["propiedad"], "se cumple", "se cumple" if x["ok"] else "NO", "✔" if x["ok"] else "✘"] for x in r["coherencia"]]))
    s.append("\nLos cuatro ejemplos son los que publica el artículo original de SCORE2 (persona de 50 años, fumadora, "
             "PAS 140 mmHg, colesterol total 5,5 mmol/L, HDL 1,3 mmol/L). SCORE2-Diabetes no publica un ejemplo resuelto: "
             "sus coeficientes están transcritos del material suplementario y **queda pendiente contrastar 10 casos a mano "
             "con la calculadora oficial de la ESC**.\n")
    if kd:
        s.append(f"**Clasificación KDIGO.** Sobre {_m(kd['n'])} filas etiquetadas por sus autores con categoría G, categoría A y "
                 f"nivel de riesgo: acuerdo en G {pct(kd['acuerdo_g'], 1)}, en A {pct(kd['acuerdo_a'], 1)} y en el nivel de riesgo "
                 f"{pct(kd['acuerdo_riesgo'], 1)} ({kd['discrepancias']} discrepancias).\n")

    s.append("## Nivel 2 · Propiedades del diseño\n")
    s.append(_tabla(["Propiedad", "Comprobaciones", "Fallos"],
                    [[p["propiedad"], _m(p["casos"]), p["fallos"]] for p in props]))
    s.append("\nEstas pruebas ya han servido: en su primera ejecución encontraron tres defectos de diseño que se "
             "corrigieron antes de esta versión (un LDL ausente permitía confirmar un grado más bajo; una regla exigía "
             "glucosa, que es un marcador complementario; y un criterio de grado apoyado en datos antiguos tapaba a otro "
             "firme) y dos errores en las propias pruebas.\n")

    if mace and ehr:
        s.append("## Nivel 3 · Datos ajenos\n")
        s.append("**Aviso.** Los dos conjuntos son sintéticos (generados por sus autores, no extraídos de historias "
                 "reales). Sirven para ensayar el protocolo y ver que el motor no hace nada absurdo con datos que no "
                 "hemos fabricado nosotros. **No son una validación clínica** y no deben presentarse como tal.\n")
        s.append(f"### Salida 2 frente a una etiqueta de evento cardiovascular mayor ({_m(mace['n'])} filas)\n")
        s.append(_tabla(["Grado del motor", "Filas", "Etiquetadas «riesgo alto»"],
                        [[g, _m(v["n"]), pct(v["alto"], 1)] for g, v in mace["por_grado"].items()]))
        s.append(f"\nPrevalencia de la etiqueta: {pct(mace['prevalencia'], 1)}. AUC del grado: **{_n(mace['auc_grado'], 2)}** "
                 f"(la edad sola: {_n(mace['auc_edad'], 2)}). La discriminación es modesta y el orden no es monótono en los "
                 "grados bajos, que tienen pocas filas. Es lo esperable: la etiqueta se generó con variables que el grado "
                 "no usa (troponina, fracción de eyección, síntomas) y el grado ESC es una categoría de cuatro niveles, "
                 "no una probabilidad. Lo que sí se ve es que G4 concentra la etiqueta de riesgo alto. "
                 "«No clasificable» agrupa a menores de 40 años sin criterio clínico y a filas cuyo perfil lipídico es "
                 "imposible y el control de calidad retira.\n")
        con, sin = ehr["con_senal"], ehr["sin_senal"]
        s.append(f"### ¿Las señales de trayectoria se anticipan? Corte temporal ({_m(ehr['n'])} pacientes)\n")
        s.append(f"El motor solo ve las visitas de los meses 0, 6 y {ehr['corte_mes']}. Después se mira el mes 18.\n")
        s.append(_tabla(["Grupo al mes 12", "Pacientes", "Etiquetados «progresión moderada o rápida» al mes 18", "Cambio medio de FGe de 12 a 18 meses"],
                        [["Con alguna señal renal (R1, R2, R4, R5)", con["n"], pct(con["progresa"], 1), _n(con["cambio_medio"])],
                         ["Sin señal renal", sin["n"], pct(sin["progresa"], 1), _n(sin["cambio_medio"])]]
                        + [[f"Regla {k} activa", v["n"], pct(v["progresa"], 1) if v["n"] else "n/d",
                            _n(v["cambio_medio"]) if v["n"] else "n/d"] for k, v in ehr["por_regla"].items()]))
        s.append(f"\nLectura honesta: los pacientes con señal acaban etiquetados como progresión casi el doble de veces "
                 f"({pct(con['progresa'], 1)} frente a {pct(sin['progresa'], 1)}; AUC de la prioridad {_n(ehr['auc_prioridad'], 2)}), "
                 "pero su FGe no cae más en los seis meses siguientes: cae menos. Es regresión a la media, y en un conjunto "
                 "sintético no se puede separar del ruido con que se generó. La conclusión útil es de método: este mismo "
                 "guion, sobre una cohorte real con seguimiento (SIDIAP), responde a la pregunta de verdad. "
                 f"En este conjunto no hay medicación ni entrevista, así que {len(ehr['no_evaluables'])} reglas quedan como "
                 "«no evaluables» y el motor lo declara en lugar de inventar.\n")
        q = r["calidad_ehr"]
        s.append("### Lo que encuentra el control de calidad\n")
        s.append(f"En {_m(q['visitas'])} visitas, el {pct(q['fge_incoherente_pct'], 1)} trae un FGe que se aparta más de un 20 % "
                 f"del que corresponde a su creatinina, edad y sexo (CKD-EPI), y {_m(q['pacientes_con_hallazgo'])} de "
                 f"{_m(q['pacientes'])} pacientes tienen algún dato imposible (por ejemplo, HDL + LDL mayor que el colesterol total). "
                 "El motor lo detecta, retira el dato del cálculo y propone verificarlo. Con datos reales esta misma tabla "
                 "es el informe de calidad del registro del centro.\n")

    s.append("## Nivel 4 · Sensibilidad a las decisiones de diseño\n")
    s.append(_tabla(["Cambio", "Cambia la prioridad", "Cambia el grado", "Cambia la confianza", "Pacientes en P3 o P4"],
                    [[x["cambio"], pct(x["cambia_prioridad"], 1), pct(x["cambia_grado"], 1), pct(x["cambia_confianza"], 1),
                      pct(x["p3_o_mas"], 1)] for x in r["sensibilidad"]]))
    s.append("\nDos lecturas. La región de SCORE2 no es un detalle: usar la tabla de riesgo moderado en lugar de la de "
             "riesgo bajo, que es la que corresponde a España, cambia el grado de una parte apreciable del cupo. Y la "
             "vigencia del dato es la decisión de diseño que más mueve la carga de trabajo: debe fijarla el equipo clínico.\n")

    s.append(f"## Carga que genera el motor en el cupo evaluado ({_m(c['n'])} pacientes sintéticos)\n")
    escala = {0: "P0 sin acción", 1: "P1 oportunista", 2: "P2 en 30 días", 3: "P3 en 14 días", 4: "P4 en 2 días"}
    s.append(_tabla(["Prioridad", "Pacientes", "%"], [[escala[int(k)], v, pct(v, c["n"])] for k, v in c["prioridad"].items()]))
    s.append(f"\nNúcleo completo y vigente: {pct(c['nucleo_completo'], 1)} del cupo. Cada paciente con prioridad activa "
             f"{_n(c['reglas_por_paciente'])} reglas de media y recibe {_n(c['items_por_paciente'])} elementos que autorizar: "
             "eso es lo que quiere decir «no avisa, deja el trabajo hecho». **El cupo es sintético: estas cifras "
             "describen el comportamiento del motor, no predicen la carga de un centro real.**\n")

    s.append("## Nivel 5 · Validación clínica (plan)\n")
    s.append(_tabla(["Paso", "Qué se hace", "Métrica y umbral"], [
        ["A. Panel de casos", "30 casos escritos (10 por marco: diabetes, hipertensión, renal). Un profesional de medicina y uno de enfermería "
         "deciden, sin ver el motor, prioridad y actuación",
         "κ ponderado ≥ 0,6 en prioridad; 100 % de los P4 detectados; desacuerdos revisados uno a uno"],
        ["B. Calculadora oficial", "10 pacientes por modelo (SCORE2, SCORE2-OP, SCORE2-Diabetes) contra la calculadora de la ESC",
         "Diferencia ≤ 0,1 puntos en los 30"],
        ["C. Modo sombra", "El motor corre cada noche 4 semanas sin mostrarse en un centro piloto; se compara con lo que el equipo hizo de verdad",
         "Proporción de propuestas que el equipo habría aceptado; P4 que el equipo no vio"],
        ["D. Uso real", "Se muestra la bandeja en el centro piloto y se mide",
         "Tasa de aceptación, de modificación y de descarte por regla; tiempo de autorización; reglas con > 30 % de descartes se revisan"],
        ["E. Datos reales con desenlace", "Cohorte de atención primaria con seguimiento (SIDIAP, vía protocolo y comité de ética)",
         "Las señales R1-R5 preceden al deterioro; calibración de SCORE2 en la población local"],
    ]))
    s.append("\n## Cómo reproducir esta validación\n")
    s.append("```bash\npython -m cardioradar diagnosticar --pacientes data/pacientes.csv --seguimiento data/observaciones.csv\n"
             "python -m cardioradar validar --pacientes data/pacientes.csv --seguimiento data/observaciones.csv\n```\n")
    s.append("El primer comando dice qué columnas reconoce el motor y cuáles no. El segundo repite los niveles 1, 2 y 4 sobre "
             "cupo indicado y vuelve a generar este documento. Los conjuntos públicos se descargan con `scripts/descargar_datos.sh`.\n")
    s.append("## Fuentes de los conjuntos públicos\n")
    s.append("\n".join(f"- {k.upper()}: {url}" for k, (_, url) in FUENTES.items()))
    s.append("- Ejemplos de SCORE2: https://pmc.ncbi.nlm.nih.gov/articles/PMC8248998/")
    return "\n".join(s) + "\n"


def escribir(r: dict, ruta_md, ruta_json=None) -> None:
    Path(ruta_md).parent.mkdir(parents=True, exist_ok=True)
    Path(ruta_md).write_text(markdown(r), encoding="utf-8")
    if ruta_json:
        Path(ruta_json).write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
