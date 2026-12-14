"""Salida 1: de las reglas activas a un paquete de actuación listo para autorizar.

El motor no enumera avisos. Funde todas las reglas activas de un paciente en, como mucho,
seis elementos, uno por tipo de actuación, y cada uno se autoriza con una pulsación:

  PETICION       una sola petición de analítica, sin pruebas duplicadas ni ya solicitadas
  CONSULTA_ENF   una sola visita de enfermería con todas las tareas presenciales
  REVISION_MED   una sola entrada en la bandeja del profesional de medicina con las decisiones pendientes
  FICHA          cambios propuestos en la historia
  INTERCONSULTA  borrador ya redactado
  VERIFICAR      datos en cuarentena que hay que comprobar
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import replace
from datetime import date, timedelta
from typing import Optional

from .ajustes import PARAMS, perfiles_peticion, protocolo
from .dominio import Cobertura, Item, Paciente, Propuesta, ReglaActiva, Riesgo
from .reglas import CONSULTA, REGISTRO, Contexto

ROLES = {"MED": "Medicina", "ENF": "Enfermería"}
CITA = "cita_enfermeria"            # marca en peticiones_abiertas: la visita de enfermería ya está citada
ORDEN_TIPOS = ("REVISION_MED", "INTERCONSULTA", "PETICION", "CONSULTA_ENF", "FICHA", "VERIFICAR")


class _Campos(dict):
    def __missing__(self, clave):
        return ""


def _texto(plantilla: Optional[str], campos: dict) -> str:
    return (plantilla or "").format_map(_Campos(campos)).strip()


def _silenciada(p: Paciente, codigo: str, fecha_dato: Optional[date], hoy: date) -> bool:
    """Un descarte calla la regla 90 días, o hasta que llegue un dato posterior al descarte."""
    descarte = p.descartes.get(codigo)
    if descarte is None or (hoy - descarte).days > PARAMS["silencio_descarte_dias"]:
        return False
    return fecha_dato is None or fecha_dato <= descarte


def _acciones(definicion: dict, r: dict, campos: dict) -> list[dict]:
    out = []
    for a in definicion["acciones"]:
        pruebas = list(a.get("pruebas") or [])
        if a.get("dinamica"):
            pruebas = list(r.get("pruebas" if a["tipo"] == "PETICION" else "consulta", []))
            if not pruebas:
                continue
        out.append({"tipo": a["tipo"], "pruebas": pruebas,
                    "texto": _texto(a.get("texto") or a.get("nota"), campos),
                    "no_antes": r.get("no_antes") if a["tipo"] == "PETICION" else None})
    return out


def activar(ctx: Contexto) -> tuple[list[ReglaActiva], list[str], list[str]]:
    """Evalúa las reglas en el orden del protocolo. Devuelve (activas, no evaluables, silenciadas)."""
    activas, no_evaluables, silenciadas = [], [], []
    for d in protocolo()["reglas"]:
        r = REGISTRO[d["codigo"]](ctx)
        if r is None:
            no_evaluables.append(d["codigo"])
            continue
        if r is False:
            continue
        ctx.activas.add(d["codigo"])
        if _silenciada(ctx.p, d["codigo"], r.get("fecha"), ctx.hoy):
            silenciadas.append(d["codigo"])
            continue
        campos = dict(r, no_antes=r.get("no_antes_txt", ""))
        activas.append(ReglaActiva(
            codigo=d["codigo"], familia=d["familia"],
            prioridad=r["P"] if d["P"] == "dinámica" else d["P"], rol=d["rol"],
            titulo=_texto(d["titulo"], campos), acciones=_acciones(d, r, campos),
            cierre=d["cierre"], fuente=d["fuente"], url=d.get("url"), opcional=d.get("opcional", False)))
    return activas, no_evaluables, silenciadas


def _en_curso(p: Paciente, accion: dict) -> bool:
    if accion["tipo"] == "PETICION":
        return set(accion["pruebas"]) <= p.peticiones_abiertas
    return accion["tipo"] == "CONSULTA_ENF" and CITA in p.peticiones_abiertas


def _plazo(prioridad: int) -> Optional[int]:
    return PARAMS["plazo_dias"].get(str(prioridad)) if prioridad >= 2 else None


def _item(tipo: str, aportes: list[tuple[ReglaActiva, dict]], detalle: list[str], hoy: date,
          opcionales: Optional[list[str]] = None, no_antes: Optional[date] = None,
          pruebas: Optional[list[str]] = None) -> Item:
    definicion = protocolo()["tipos_actuacion"][tipo]
    reglas = list(dict.fromkeys(r.codigo for r, _ in aportes))
    por_codigo = {r.codigo: r for r, _ in aportes}
    P = max(r.prioridad for r, _ in aportes)
    if tipo in ("REVISION_MED", "INTERCONSULTA"):
        autoriza = "MED"
    elif tipo == "PETICION":
        autoriza = "MED"        # la petición de pruebas la firma siempre medicina; enfermería la revisa y cita
    elif tipo == "FICHA":
        autoriza = "MED" if any(r.rol == "MED" for r, _ in aportes) else "ENF"
    else:
        autoriza = "ENF"
    oportunista = P <= 1
    return Item(
        tipo=tipo,
        titulo=definicion["nombre"] if not oportunista else f"{definicion['nombre']} (en el próximo contacto)",
        detalle=detalle, autoriza=autoriza,
        boton="Añadir al próximo contacto" if oportunista and tipo in ("PETICION", "CONSULTA_ENF") else definicion["boton"],
        plazo_dias=_plazo(P),
        motivos=[f"{c} · {por_codigo[c].titulo}" for c in reglas],
        fuentes=list(dict.fromkeys(por_codigo[c].fuente for c in reglas)),
        opcionales=opcionales or [], no_antes_de=no_antes,
        estado="oportunista" if oportunista else "preparada", pruebas=pruebas or [], reglas=reglas)


def _fundir(p: Paciente, activas: list[ReglaActiva], opcionales: list[ReglaActiva], hoy: date):
    textos = perfiles_peticion()
    por_tipo: dict[str, list[tuple[ReglaActiva, dict]]] = defaultdict(list)
    for r in sorted(activas, key=lambda r: -r.prioridad):
        for a in r.acciones:
            por_tipo[a["tipo"]].append((r, a))
    items, en_curso = [], []

    # Petición única: pruebas sin duplicar; lo ya solicitado no se vuelve a pedir
    if por_tipo["PETICION"]:
        pruebas, espera, inmediatas = [], {}, set()
        for r, a in por_tipo["PETICION"]:
            for x in a["pruebas"]:
                if x in p.peticiones_abiertas:
                    en_curso.append(x) if x not in en_curso else None
                    continue
                if x not in pruebas:
                    pruebas.append(x)
                if a["no_antes"] and a["no_antes"] > hoy:
                    espera[x] = max(espera.get(x, a["no_antes"]), a["no_antes"])
                else:
                    inmediatas.add(x)
        # Una prueba solo espera si ninguna otra regla la necesita ya
        espera = {x: f for x, f in espera.items() if x not in inmediatas}
        if pruebas:
            detalle = [textos[x]["texto"] + (f" · no antes del {espera[x].strftime('%d/%m/%Y')}" if x in espera else "")
                       for x in pruebas]
            extra = [textos[x]["texto"] for r in opcionales for a in r.acciones for x in a["pruebas"]
                     if x not in pruebas and x not in p.peticiones_abiertas]
            aportes = [(r, a) for r, a in por_tipo["PETICION"] if set(a["pruebas"]) & set(pruebas)]
            no_antes = max(espera.values()) if espera and set(espera) >= set(pruebas) else None
            items.append(_item("PETICION", aportes, detalle, hoy, list(dict.fromkeys(extra)), no_antes, pruebas))

    # Visita única de enfermería
    if por_tipo["CONSULTA_ENF"] and CITA in p.peticiones_abiertas:
        en_curso.append(CITA)        # la visita ya está citada: las tareas nuevas se suman a ella
    elif por_tipo["CONSULTA_ENF"]:
        tareas = list(dict.fromkeys(x for _, a in por_tipo["CONSULTA_ENF"] for x in a["pruebas"]))
        detalle = [textos[x]["texto"] for x in tareas]
        detalle += [t for t in dict.fromkeys(a["texto"] for _, a in por_tipo["CONSULTA_ENF"])
                    if t and not (t.startswith("Completar en consulta") and detalle)]
        items.append(_item("CONSULTA_ENF", por_tipo["CONSULTA_ENF"], detalle, hoy, pruebas=tareas))

    for tipo in ("REVISION_MED", "INTERCONSULTA", "FICHA", "VERIFICAR"):
        if por_tipo[tipo]:
            detalle = list(dict.fromkeys(f"{r.titulo}. {a['texto']}" for r, a in por_tipo[tipo]))
            items.append(_item(tipo, por_tipo[tipo], detalle, hoy))
    items.sort(key=lambda i: ORDEN_TIPOS.index(i.tipo))
    return items, en_curso


def _resumen(P: int, rol: Optional[str], determinantes: list[ReglaActiva], items: list[Item], en_curso: list[str]) -> str:
    if P == 0:
        return "Sin acción pendiente." + (" Hay pruebas ya solicitadas en curso." if en_curso else "")
    escala = protocolo()["escala"][str(P)]
    motivo = determinantes[0].titulo + (f" (y {len(determinantes) - 1} más)" if len(determinantes) > 1 else "")
    preparado = ", ".join(dict.fromkeys(protocolo()["tipos_actuacion"][i.tipo]["nombre"].lower() for i in items))
    return f"P{P} · {escala} · Decide {ROLES[rol].lower()}. Motivo: {motivo}. Queda preparado: {preparado or 'nada nuevo (ya en curso)'}."


def construir(p: Paciente, hoy: date, riesgo: Riesgo, cobertura: Cobertura, hallazgos: list[dict]) -> Propuesta:
    ctx = Contexto(p=p, hoy=hoy, riesgo=riesgo, cobertura=cobertura, hallazgos=hallazgos)
    todas, no_evaluables, silenciadas = activar(ctx)
    # Suelo por grado: con riesgo muy alto, nada pendiente queda como oportunista
    suelo = PARAMS["suelo_prioridad_por_grado"].get(str(riesgo.grado)) if riesgo.grado else None
    if suelo:
        todas = [replace(r, prioridad=max(r.prioridad, suelo)) if r.prioridad >= 1 else r for r in todas]
    activas = [r for r in todas if not r.opcional]
    opcionales = [r for r in todas if r.opcional]
    items, en_curso = _fundir(p, activas, opcionales, hoy)
    # Una regla cuya única actuación ya está en curso no vuelve a pedir trabajo
    vivas = [r for r in activas if not r.acciones or not all(_en_curso(p, a) for a in r.acciones)]
    P = max((r.prioridad for r in vivas), default=0)
    determinantes = [r for r in vivas if r.prioridad == P] if P else []
    rol = None if not P else "MED" if any(r.rol == "MED" for r in determinantes) else "ENF"
    return Propuesta(prioridad=P, rol=rol, plazo_dias=_plazo(P),
                     resumen=_resumen(P, rol, determinantes, items, en_curso),
                     determinantes=[r.codigo for r in determinantes], items=items, reglas=activas,
                     no_evaluables=no_evaluables, silenciadas=silenciadas, en_curso=en_curso)


def fecha_limite(hoy: date, plazo_dias: Optional[int]) -> Optional[date]:
    return None if plazo_dias is None else hoy + timedelta(days=plazo_dias)
