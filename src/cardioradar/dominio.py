"""Modelo de datos. Sin lógica clínica."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field, is_dataclass
from datetime import date
from typing import Any, Optional

Serie = list[tuple[date, float]]

SINTOMAS_ALARMA = ("dolor_toracico", "disnea", "sincope", "palpitaciones", "edemas")
CLASES_FARMACO = ("srra", "isglt2", "estatina", "antihta", "insulina_su", "arm")


@dataclass
class Medicacion:
    activo: bool = False
    inicio: Optional[date] = None


@dataclass
class Entrevista:
    """Entrevista de enfermería de 5 minutos (hábitos LE8, síntomas y adherencia)."""
    fecha: Optional[date] = None
    actividad_min_semana: Optional[float] = None
    sueno_horas: Optional[float] = None
    medas14: Optional[int] = None
    tabaco: Optional[str] = None            # nunca | exfumador | actual
    anios_sin_fumar: Optional[float] = None
    convive_fumador: bool = False
    vapeo: bool = False
    sintomas: frozenset = frozenset()
    hipoglucemias: bool = False
    no_adherente: Optional[bool] = None


@dataclass
class Paciente:
    id: str
    edad: int
    sexo: str                                # "H" | "M"
    dm2: bool = False
    hta: bool = False
    erc_dx: Optional[bool] = None            # None = no se sabe si está codificado
    ecva: bool = False                       # enfermedad CV aterosclerótica documentada
    fumador: Optional[bool] = None
    edad_dx_dm: Optional[int] = None
    microangiopatia_territorios: int = 0
    series: dict[str, Serie] = field(default_factory=dict)
    lpa_unidad: str = "mg/dL"
    meds: dict[str, Medicacion] = field(default_factory=dict)
    intolerancias: set = field(default_factory=set)
    entrevista: Optional[Entrevista] = None
    fecha_ecg: Optional[date] = None
    peticiones_abiertas: set = field(default_factory=set)   # perfiles ya solicitados
    descartes: dict[str, date] = field(default_factory=dict)  # regla -> fecha de descarte
    hba1c_objetivo: Optional[float] = None
    en_cola_desde: Optional[date] = None
    no_disponible: set = field(default_factory=set)   # campos que la fuente de datos no trae

    def serie(self, marcador: str) -> Serie:
        return sorted(self.series.get(marcador, []))

    def ultimo(self, marcador: str) -> tuple[Optional[date], Optional[float]]:
        s = self.serie(marcador)
        return s[-1] if s else (None, None)

    def toma(self, clase: str) -> bool:
        return self.meds.get(clase, Medicacion()).activo

    def inicio(self, clase: str) -> Optional[date]:
        m = self.meds.get(clase)
        return m.inicio if m and m.activo else None


@dataclass
class Cobertura:
    """Estado del núcleo exigible para el perfil del paciente."""
    perfiles: list[str]
    estados: dict[str, str]                  # marcador -> vigente | antiguo | caducado | ausente
    brechas: list[str]                       # exigibles que no están vigentes
    complementarios_presentes: list[str]

    @property
    def exigibles(self) -> int:
        return len(self.estados)

    @property
    def vigentes(self) -> int:
        return sum(1 for e in self.estados.values() if e == "vigente")

    @property
    def texto(self) -> str:
        return f"{self.vigentes}/{self.exigibles}"


@dataclass
class Riesgo:
    """Salida 2: grado de riesgo cardiovascular global."""
    grado: Optional[int]
    texto: str
    confianza: str                           # C confirmado | P provisional | N no clasificable
    modelo: Optional[str]
    riesgo_pct: Optional[float]
    motivos: list[str]
    cota_minima: bool = False
    fuera_de_poblacion: bool = False
    modo: str = "C"                          # A datos vigentes | B alguno antiguo | C falta alguno
    suelo: Optional[int] = None              # grado mínimo fijado por diagnóstico o daño de órgano


@dataclass
class ReglaActiva:
    codigo: str
    familia: str
    prioridad: int
    rol: str
    titulo: str
    acciones: list[dict]
    cierre: str
    fuente: str
    url: Optional[str] = None
    opcional: bool = False


@dataclass
class Item:
    """Un paso de la propuesta que alguien autoriza con una sola pulsación."""
    tipo: str
    titulo: str
    detalle: list[str]
    autoriza: str
    boton: str
    plazo_dias: Optional[int]
    motivos: list[str]
    fuentes: list[str]
    opcionales: list[str] = field(default_factory=list)
    no_antes_de: Optional[date] = None
    estado: str = "preparada"
    pruebas: list[str] = field(default_factory=list)   # claves de config/marcadores.json (para la integración)
    reglas: list[str] = field(default_factory=list)    # códigos de las reglas que lo motivan


@dataclass
class Propuesta:
    """Salida 1: prioridad y paquete de actuación listo para autorizar."""
    prioridad: int
    rol: Optional[str]
    plazo_dias: Optional[int]
    resumen: str
    determinantes: list[str]
    items: list[Item]
    reglas: list[ReglaActiva]
    no_evaluables: list[str]
    silenciadas: list[str] = field(default_factory=list)
    en_curso: list[str] = field(default_factory=list)       # pruebas ya solicitadas: no se duplican


@dataclass
class Resultado:
    id: str
    riesgo: Riesgo
    cobertura: Cobertura
    hallazgos_calidad: list[dict]
    propuesta: Propuesta

    def a_dict(self) -> dict:
        return _serializar(self)


def _serializar(x: Any) -> Any:
    if is_dataclass(x) and not isinstance(x, type):
        d = {k: _serializar(v) for k, v in asdict(x).items()}
        if isinstance(x, Cobertura):
            d["texto"] = x.texto
        return d
    if isinstance(x, dict):
        return {str(k): _serializar(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, set, frozenset)):
        return [_serializar(v) for v in x]
    if isinstance(x, date):
        return x.isoformat()
    return x
