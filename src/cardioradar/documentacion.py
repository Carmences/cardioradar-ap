"""Genera la documentación clínica a partir de la configuración: una sola fuente de verdad."""
from __future__ import annotations

from pathlib import Path

from .ajustes import marcadores, parametros_con_fuente, perfiles_peticion, protocolo, _leer
from .fuentes import origen_tipo, separar

ROLES = {"MED": "Medicina", "ENF": "Enfermería"}


def _tabla(cabecera, filas) -> str:
    limpio = lambda x: str(x).replace("|", "/").replace("\n", " ")
    return "\n".join(["| " + " | ".join(cabecera) + " |", "|" + "---|" * len(cabecera)]
                     + ["| " + " | ".join(limpio(c) for c in f) + " |" for f in filas])


def marcadores_md() -> str:
    oro = _leer("marcadores.json")["regla_de_oro"]
    s = ["# Los 23 marcadores: núcleo y complementarios\n",
         "Generado desde `config/marcadores.json`. No editar a mano.\n",
         f"**Núcleo (1-12).** {oro['nucleo']}\n", f"**Complementarios (13-23).** {oro['complementario']}\n"]
    for nivel, titulo in (("nucleo", "Núcleo"), ("complementario", "Complementarios")):
        s.append(f"## {titulo}\n")
        s.append(_tabla(["N.º", "Marcador", "Unidad", "Para qué lo usa el motor", "Si falta", "Fuente", "Origen"],
                        [[m["n"], m["nombre"], m.get("unidad") or "—", m["uso"], m["si_falta"], *separar(m["fuente"])]
                         for m in marcadores() if m["nivel"] == nivel]))
        s.append("")
    return "\n".join(s)


def protocolo_md() -> str:
    p, textos = protocolo(), perfiles_peticion()
    s = ["# Protocolo de actuación\n", "Generado desde `config/protocolo.json`. No editar a mano.\n",
         "Cada regla dice qué la dispara, qué deja preparado el sistema, quién lo autoriza y cuándo se da por cerrada. "
         "El sistema nunca prescribe ni cita por su cuenta: prepara, y un profesional sanitario autoriza.\n",
         "## Principios\n", "\n".join(f"- **{x['nombre']}.** {x['texto']}" for x in p["principios"]),
         "\n## Escala de prioridad\n", _tabla(["Prioridad", "Significado"], [[f"P{k}", v] for k, v in p["escala"].items()]),
         "\n## Tipos de actuación\n",
         _tabla(["Actuación", "Botón", "Autoriza", "Qué pasa después"],
                [[t["nombre"], t["boton"], t["autoriza"], t["despues"]] for t in p["tipos_actuacion"].values()]),
         "\n## Reglas\n"]
    familia = None
    for r in p["reglas"]:
        if r["familia"] != familia:
            familia = r["familia"]
            s.append(f"\n### {familia.capitalize()}\n")
            s.append("| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |\n|---|---|---|---|---|---|---|---|")
        preparado = []
        for a in r["acciones"]:
            nombre = p["tipos_actuacion"][a["tipo"]]["nombre"]
            pruebas = ", ".join(textos[x]["texto"] for x in a.get("pruebas") or [])
            if a.get("dinamica"):
                pruebas = "las pruebas que falten"
            preparado.append(f"**{nombre}**" + (f": {pruebas}" if pruebas else "") +
                             (f". {a.get('texto') or a.get('nota')}" if (a.get("texto") or a.get("nota")) else ""))
        P = "según caso" if r["P"] == "dinámica" else f"P{r['P']}" + (" (opcional)" if r.get("opcional") else "")
        fila = [r["codigo"], r["titulo"].replace("{detalle}", "…").replace("{", "").replace("}", ""), P,
                "<br>".join(preparado), ROLES[r["rol"]], r["cierre"], *separar(r["fuente"])]
        s.append("| " + " | ".join(str(c).replace("|", "/") for c in fila) + " |")
    return "\n".join(s) + "\n"


def parametros_md() -> str:
    filas = [[k, f"`{v['valor']}`", origen_tipo(v["tipo"]), v["fuente"].replace("[DISEÑO]", "(decisión del equipo)").replace("[GUÍA]", "").replace("[MODELO]", "").strip()
              + (f" ({v['url']})" if v.get("url") else "")]
             for k, v in parametros_con_fuente().items()]
    return ("# Parámetros del motor\n\nGenerado desde `config/parametros.json`. No editar a mano.\n\n"
            "Origen: **guía clínica** (umbral publicado), **modelo validado** (coeficiente o corte de un modelo publicado) "
            "o **decisión del equipo** (pendiente de validar; la última columna explica por qué se eligió ese valor).\n\n"
            + _tabla(["Parámetro", "Valor", "Origen", "Fuente o justificación"], filas) + "\n")


def generar(directorio) -> list[Path]:
    d = Path(directorio)
    d.mkdir(parents=True, exist_ok=True)
    salida = []
    for nombre, f in (("MARCADORES.md", marcadores_md), ("PROTOCOLO_ACTUACION.md", protocolo_md), ("PARAMETROS.md", parametros_md)):
        (d / nombre).write_text(f(), encoding="utf-8")
        salida.append(d / nombre)
    return salida
