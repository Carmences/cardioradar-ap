"""Carga de la configuración declarativa.

Todos los números del motor viven en ``config/*.json`` con su procedencia:
  GUÍA    umbral publicado en una guía clínica
  MODELO  coeficiente o punto de corte de un modelo validado
  DISEÑO  decisión del equipo, justificada y pendiente de validar
El código no contiene umbrales clínicos: los lee de aquí.
"""
from __future__ import annotations

import json
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

DIR_CONFIG = Path(__file__).parent / "config"


@lru_cache(maxsize=None)
def _leer(nombre: str) -> dict:
    return json.loads((DIR_CONFIG / nombre).read_text(encoding="utf-8"))


def parametros_con_fuente() -> dict:
    """Parámetros completos: valor, tipo de procedencia y fuente."""
    return {k: v for k, v in _leer("parametros.json").items() if isinstance(v, dict)}


@lru_cache(maxsize=None)
def _valores_base() -> dict:
    return {k: v["valor"] for k, v in parametros_con_fuente().items()}


class _Parametros(dict):
    """Diccionario de valores. Admite sobrescritura temporal para análisis de sensibilidad."""

    def con(self, **cambios) -> "_Parametros":
        nuevo = _Parametros(self)
        nuevo.update(cambios)
        return nuevo


PARAMS = _Parametros(_valores_base())


@contextmanager
def temporal(**cambios):
    """Sobrescribe parámetros dentro de un bloque ``with`` (análisis de sensibilidad y pruebas)."""
    previos = {k: PARAMS[k] for k in cambios}
    PARAMS.update(cambios)
    try:
        yield PARAMS
    finally:
        PARAMS.update(previos)


def marcadores() -> list[dict]:
    return _leer("marcadores.json")["marcadores"]


def auxiliares() -> list[dict]:
    return _leer("marcadores.json")["auxiliares"]


def perfiles_peticion() -> dict:
    return _leer("marcadores.json")["perfiles_peticion"]


def protocolo() -> dict:
    return _leer("protocolo.json")


def mapeo(nombre: str) -> dict:
    return _leer(f"mapeos/{nombre}.json")
