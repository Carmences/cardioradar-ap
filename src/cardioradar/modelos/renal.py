"""Clasificación renal KDIGO y ecuaciones de filtrado."""
from __future__ import annotations

CATEGORIAS_G = ("G1", "G2", "G3a", "G3b", "G4", "G5")
CATEGORIAS_A = ("A1", "A2", "A3")
# Mapa de riesgo KDIGO (fila = categoría G, columna = categoría A)
_MAPA = {
    "G1": ("bajo", "moderado", "alto"), "G2": ("bajo", "moderado", "alto"),
    "G3a": ("moderado", "alto", "muy alto"), "G3b": ("alto", "muy alto", "muy alto"),
    "G4": ("muy alto",) * 3, "G5": ("muy alto",) * 3,
}
# Controles al año recomendados (KDIGO 2024, figura de frecuencia de monitorización)
_CONTROLES_ANIO = {"G1": (1, 1, 2), "G2": (1, 1, 2), "G3a": (1, 2, 3), "G3b": (2, 3, 3),
                   "G4": (3, 3, 4), "G5": (4, 4, 4)}


def categoria_g(fge: float) -> str:
    return ("G1" if fge >= 90 else "G2" if fge >= 60 else "G3a" if fge >= 45
            else "G3b" if fge >= 30 else "G4" if fge >= 15 else "G5")


def categoria_a(uacr: float) -> str:
    return "A1" if uacr < 30 else "A2" if uacr <= 300 else "A3"


def riesgo_kdigo(fge: float, uacr: float) -> str:
    return _MAPA[categoria_g(fge)][CATEGORIAS_A.index(categoria_a(uacr))]


def intervalo_control_dias(fge: float, uacr: float) -> int:
    return round(365 / _CONTROLES_ANIO[categoria_g(fge)][CATEGORIAS_A.index(categoria_a(uacr))])


def ckd_epi_2009(creatinina_mg_dl: float, edad: int, sexo: str) -> float:
    k, a, f = (0.7, -0.329, 1.018) if sexo == "M" else (0.9, -0.411, 1.0)
    r = creatinina_mg_dl / k
    return 141 * min(r, 1) ** a * max(r, 1) ** -1.209 * 0.993 ** edad * f


def ckd_epi_2021(creatinina_mg_dl: float, edad: int, sexo: str) -> float:
    k, a, f = (0.7, -0.241, 1.012) if sexo == "M" else (0.9, -0.302, 1.0)
    r = creatinina_mg_dl / k
    return 142 * min(r, 1) ** a * max(r, 1) ** -1.200 * 0.9938 ** edad * f


ECUACIONES_FGE = {"ckd_epi_2009": ckd_epi_2009, "ckd_epi_2021": ckd_epi_2021}
