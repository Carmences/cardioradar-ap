"""Separa la fuente publicada del origen de cada criterio.

En la configuración, cada regla, parámetro o marcador lleva etiquetas como
«[GUÍA] KDIGO 2024 · P4 si ocurre en <90 días [DISEÑO]». Para el profesional:

- **Fuente** es solo lo que se puede consultar: una guía o un modelo publicado.
- **Origen** dice de dónde sale el criterio: guía clínica, modelo validado o
  decisión del equipo (pendiente de validar), con el detalle de esa decisión.

Una decisión del equipo nunca se presenta como fuente.
"""
from __future__ import annotations

import re

_ETIQUETA = re.compile(r"\[(GUÍA|MODELO|DISEÑO)\]")
NOMBRE = {"GUÍA": "Guía clínica", "MODELO": "Modelo validado", "DISEÑO": "Decisión del equipo"}


def separar(texto: str) -> tuple[str, str]:
    """Devuelve (fuente, origen) a partir de un texto etiquetado."""
    referencias, diseno, tipos = [], [], []
    actual = None
    for trozo in (t.strip() for t in (texto or "").split(" · ") if t.strip()):
        etiquetas = _ETIQUETA.findall(trozo)
        limpio = _ETIQUETA.sub("", trozo).strip(" :;,")
        if "DISEÑO" in etiquetas:
            diseno.append(limpio) if limpio else None
            tipos.append("DISEÑO")
            continue
        actual = etiquetas[0] if etiquetas else actual
        if actual:
            tipos.append(actual)
        if limpio:
            referencias.append(limpio)
    orden = [t for t in ("GUÍA", "MODELO") if t in tipos]
    origen = " + ".join(NOMBRE[t] if k == 0 else NOMBRE[t].lower() for k, t in enumerate(orden))
    if "DISEÑO" in tipos:
        detalle = "decisión del equipo, pendiente de validar" + (f" ({'; '.join(diseno)})" if diseno else "")
        origen = (origen + " + " + detalle) if origen else detalle[0].upper() + detalle[1:]
    return ("; ".join(referencias) if referencias else "Sin fuente publicada"), (origen or "—")


def fuente(texto: str) -> str:
    return separar(texto)[0]


def origen_tipo(tipo: str) -> str:
    """Tipo de un parámetro (GUÍA, MODELO, DISEÑO o combinaciones) en palabras."""
    partes = [NOMBRE.get(t.strip(), t.strip()) for t in (tipo or "").split("+")]
    texto = " + ".join(partes)
    return texto.replace("Decisión del equipo", "Decisión del equipo (pendiente de validar)")
