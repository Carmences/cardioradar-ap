"""Línea de órdenes: ``python -m cardioradar <orden>``."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path

from . import __version__, documentacion, sintetico
from .adaptadores import equipo
from .demo import HOY, casos
from .motor import evaluar_cupo, evaluar_paciente
from .planificador import planificar
from .protocolo import ROLES

RAIZ = Path(__file__).resolve().parents[2]
CONFIANZA = {"C": "confirmado", "P": "provisional", "N": "no clasificable"}


def _fecha(texto: str) -> date:
    return date.fromisoformat(texto)


def imprimir(r, archivo=sys.stdout) -> None:
    p = lambda *a: print(*a, file=archivo)
    g = r.riesgo
    p(f"\n━━ {r.id} " + "━" * max(4, 70 - len(r.id)))
    p(f"Salida 2 · Riesgo: {g.texto}" + ("" if g.confianza == "N" else f" ({CONFIANZA[g.confianza]})")
      + (f" · {'; '.join(g.motivos)}" if g.motivos else ""))
    p(f"Núcleo: {r.cobertura.texto} vigentes" + (f" · por completar: {', '.join(r.cobertura.brechas)}" if r.cobertura.brechas else "")
      + (f" · complementarios presentes: {', '.join(r.cobertura.complementarios_presentes)}" if r.cobertura.complementarios_presentes else ""))
    p(f"Salida 1 · {r.propuesta.resumen}")
    for i in r.propuesta.items:
        plazo = f"en {i.plazo_dias} días" if i.plazo_dias else "sin cita propia"
        p(f"  [{i.boton}]  {i.titulo} · {ROLES[i.autoriza]} · {plazo}")
        for d in i.detalle:
            p(f"      • {d}")
        for o in i.opcionales:
            p(f"      ○ opcional: {o}")
        for m in i.motivos:
            p(f"      por qué: {m}")
        p(f"      fuentes: {' · '.join(i.fuentes)}")
    if r.propuesta.en_curso:
        p(f"  Ya solicitado, no se repite: {', '.join(r.propuesta.en_curso)}")
    if r.propuesta.no_evaluables:
        p(f"  Reglas no evaluables por falta de datos: {', '.join(r.propuesta.no_evaluables)}")


def _cargar(args):
    pacientes, informe = equipo.cargar(args.pacientes, args.seguimiento)
    return pacientes, informe


def orden_demo(args):
    for paciente in casos():
        imprimir(evaluar_paciente(paciente, HOY))


def orden_diagnosticar(args):
    _, informe = _cargar(args)
    print(informe.texto())


def orden_evaluar(args):
    pacientes, informe = _cargar(args)
    resultados = evaluar_cupo(pacientes, args.hoy)
    plan = planificar(resultados, pacientes, args.hoy)
    if args.paciente:
        for r in resultados:
            if r.id == args.paciente:
                imprimir(r)
        return
    if args.salida:
        ruta = Path(args.salida)
        if ruta.suffix == ".json":
            ruta.write_text(json.dumps([r.a_dict() for r in resultados], ensure_ascii=False, indent=1), encoding="utf-8")
        else:
            with open(ruta, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["patient_id", "prioridad", "rol", "plazo_dias", "grado", "confianza", "modelo", "riesgo_pct",
                            "nucleo", "brechas", "reglas", "actuaciones", "resumen"])
                for r in resultados:
                    w.writerow([r.id, r.propuesta.prioridad, r.propuesta.rol or "", r.propuesta.plazo_dias or "",
                                r.riesgo.texto, r.riesgo.confianza, r.riesgo.modelo or "", r.riesgo.riesgo_pct or "",
                                r.cobertura.texto, "|".join(r.cobertura.brechas),
                                "|".join(x.codigo for x in r.propuesta.reglas),
                                "|".join(i.tipo for i in r.propuesta.items), r.propuesta.resumen])
        print(f"Escrito {ruta} ({len(resultados)} pacientes)")
    print(f"{len(resultados)} pacientes evaluados a fecha {args.hoy.isoformat()}")
    print(f"Esta semana: {len(plan.esta_semana)} (medicina {plan.uso['MED']}/{plan.capacidad['MED']}, "
          f"enfermería {plan.uso['ENF']}/{plan.capacidad['ENF']}) · en espera: {len(plan.en_espera)} · "
          f"oportunistas: {len(plan.oportunistas)} · sin acción: {len(plan.sin_accion)}")
    for r in plan.esta_semana[: args.mostrar]:
        imprimir(r)


def orden_sintetico(args):
    a, b = sintetico.escribir(args.salida, args.n, args.hoy, args.semilla)
    print(f"Escritos {a} y {b}")


def orden_validar(args):
    from .validacion import informe
    r = informe.ejecutar(args.pacientes, args.seguimiento, args.hoy, args.externos)
    informe.escribir(r, args.salida, Path(args.salida).with_name("validacion_resultados.json"))
    fallos = sum(p["fallos"] for p in r["propiedades"]) + sum(not e["ok"] for e in r["ejemplos"] + r["coherencia"])
    print(f"Escrito {args.salida}. Fallos de verificación y propiedades: {fallos}")
    return 1 if fallos else 0


def orden_docs(args):
    for ruta in documentacion.generar(args.salida):
        print(f"Escrito {ruta}")


def main(argv=None) -> int:
    ej = RAIZ / "data" / "ejemplo"
    ap = argparse.ArgumentParser(prog="cardioradar", description=f"CardioRadar AP {__version__} · prototipo, no apto para uso asistencial")
    sub = ap.add_subparsers(dest="orden", required=True)

    def con_datos(sp):
        sp.add_argument("--pacientes", default=str(ej / "pacientes.csv"))
        sp.add_argument("--seguimiento", default=str(ej / "seguimiento.csv"))
        sp.add_argument("--hoy", type=_fecha, default=HOY, help="fecha de evaluación (AAAA-MM-DD)")
        return sp

    sub.add_parser("demo", help="tres casos de referencia").set_defaults(f=orden_demo)
    con_datos(sub.add_parser("diagnosticar", help="qué columnas del CSV reconoce el motor")).set_defaults(f=orden_diagnosticar)
    sp = con_datos(sub.add_parser("evaluar", help="evalúa un cupo y planifica la semana"))
    sp.add_argument("--salida", help="fichero .csv o .json con el resultado")
    sp.add_argument("--paciente", help="muestra solo este identificador")
    sp.add_argument("--mostrar", type=int, default=3, help="cuántas fichas imprimir")
    sp.set_defaults(f=orden_evaluar)
    sp = sub.add_parser("sintetico", help="genera un cupo sintético en el formato del equipo")
    sp.add_argument("--n", type=int, default=1500)
    sp.add_argument("--salida", default=str(ej))
    sp.add_argument("--hoy", type=_fecha, default=HOY)
    sp.add_argument("--semilla", type=int, default=7)
    sp.set_defaults(f=orden_sintetico)
    sp = con_datos(sub.add_parser("validar", help="ejecuta el protocolo de validación y escribe docs/VALIDACION.md"))
    sp.add_argument("--externos", default=str(RAIZ / "data" / "raw"))
    sp.add_argument("--salida", default=str(RAIZ / "docs" / "VALIDACION.md"))
    sp.set_defaults(f=orden_validar)
    sp = sub.add_parser("docs", help="regenera la documentación clínica desde la configuración")
    sp.add_argument("--salida", default=str(RAIZ / "docs"))
    sp.set_defaults(f=orden_docs)
    args = ap.parse_args(argv)
    return args.f(args) or 0
