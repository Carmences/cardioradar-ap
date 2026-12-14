"""Formato del equipo: ``pacientes.csv`` (una fila por paciente) y ``seguimiento.csv`` (histórico).

Las columnas se reconocen por alias (``config/mapeos/equipo.json``). ``seguimiento.csv`` puede
venir en formato largo (paciente, fecha, marcador, valor) o ancho (paciente, fecha, una columna
por marcador): se detecta solo. El informe de carga dice qué se ha reconocido y qué no.
"""
from __future__ import annotations

import csv
import unicodedata
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from ..ajustes import mapeo
from ..dominio import Entrevista, Medicacion, Paciente


@dataclass
class InformeCarga:
    pacientes: int = 0
    reconocidas: dict[str, str] = field(default_factory=dict)     # columna del CSV -> campo del motor
    ignoradas: list[str] = field(default_factory=list)
    no_disponible: list[str] = field(default_factory=list)       # bloques que la fuente no trae
    valores_sin_fecha: int = 0
    valores_ilegibles: int = 0
    avisos: list[str] = field(default_factory=list)

    def texto(self) -> str:
        lineas = [f"Pacientes cargados: {self.pacientes}",
                  f"Columnas reconocidas ({len(self.reconocidas)}): "
                  + ", ".join(f"{c}→{d}" for c, d in sorted(self.reconocidas.items())),
                  f"Columnas ignoradas ({len(self.ignoradas)}): " + (", ".join(self.ignoradas) or "ninguna"),
                  "Bloques que la fuente no trae (sus reglas quedan como «no evaluables»): "
                  + (", ".join(self.no_disponible) or "ninguno"),
                  f"Valores descartados por no tener fecha: {self.valores_sin_fecha}",
                  f"Valores ilegibles: {self.valores_ilegibles}"]
        return "\n".join(lineas + self.avisos)


def normalizar(texto: str) -> str:
    sin_acentos = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return "_".join(sin_acentos.strip().lower().replace("-", " ").replace("/", " ").split())


def leer_csv(ruta: Path) -> list[dict]:
    with open(ruta, newline="", encoding="utf-8-sig") as f:
        muestra = f.read(4096)
        f.seek(0)
        delimitador = ";" if muestra.count(";") > muestra.count(",") else ","
        return [{normalizar(k): (v or "").strip() for k, v in fila.items() if k}
                for fila in csv.DictReader(f, delimiter=delimitador)]


def a_fecha(texto: str) -> Optional[date]:
    for formato in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(texto[:10], formato).date()
        except ValueError:
            continue
    return None


def a_numero(texto: str) -> Optional[float]:
    try:
        return float(texto.replace(",", "."))
    except ValueError:
        return None


class _Lector:
    def __init__(self, columnas: set[str], informe: InformeCarga):
        self.m, self.columnas, self.informe = mapeo("equipo"), columnas, informe
        self.v = self.m["valores"]

    def columna(self, alias: list[str], destino: str) -> Optional[str]:
        for a in alias:
            if a in self.columnas:
                self.informe.reconocidas[a] = destino
                return a
        return None

    def booleano(self, texto: str) -> Optional[bool]:
        t = normalizar(texto)
        return True if t in self.v["si"] else False if t in self.v["no"] else None


def cargar(ruta_pacientes, ruta_seguimiento=None) -> tuple[list[Paciente], InformeCarga]:
    informe = InformeCarga()
    filas = leer_csv(Path(ruta_pacientes))
    if not filas:
        raise ValueError(f"{ruta_pacientes} no tiene filas")
    L = _Lector(set(filas[0]), informe)
    m = L.m
    col_id = L.columna(m["id"], "id")
    if col_id is None:
        raise ValueError(f"No encuentro la columna de identificador. Alias admitidos: {m['id']}")
    campos = {c: L.columna(a, c) for c, a in m["campos"].items()}
    for obligatorio in ("edad", "sexo"):
        if campos[obligatorio] is None:
            raise ValueError(f"Falta la columna obligatoria «{obligatorio}». Alias admitidos: {m['campos'][obligatorio]}")
    marcadores = {c: L.columna(a, c) for c, a in m["marcadores"].items()}
    fechas = {c: L.columna(a, f"fecha de {c}") for c, a in m["fechas"].items()}
    fecha_propia = {c: L.columna([f"fecha_{c}"] + [f"fecha_{a}" for a in m["marcadores"][c]], f"fecha de {c}")
                    for c in m["marcadores"]}
    entrevista = {c: L.columna(a, f"entrevista.{c}") for c, a in m["entrevista"].items()}
    sintomas = {c: L.columna(a, f"síntoma {c}") for c, a in m["sintomas"].items()}
    meds = {c: (L.columna(d["activo"], f"medicación {c}"), L.columna(d["inicio"], f"inicio {c}"))
            for c, d in m["medicacion"].items()}
    intolerancias = {c: L.columna(a, f"intolerancia {c}") for c, a in m["intolerancias"].items()}

    no_disponible = set()
    if not any(a or i for a, i in meds.values()):
        no_disponible.add("meds")
    if not any(entrevista.values()) and not any(sintomas.values()):
        no_disponible.add("entrevista")
    if campos["fecha_ecg"] is None:
        no_disponible.add("fecha_ecg")
    informe.no_disponible = sorted(no_disponible)

    pacientes: dict[str, Paciente] = {}
    for fila in filas:
        valor = lambda col: fila.get(col, "") if col else ""
        edad = a_numero(valor(campos["edad"]))
        sexo = normalizar(valor(campos["sexo"]))
        sexo = "H" if sexo in L.v["hombre"] else "M" if sexo in L.v["mujer"] else None
        if edad is None or sexo is None:
            informe.avisos.append(f"Aviso: paciente {fila[col_id]} sin edad o sexo válidos; no se evalúa.")
            continue
        tabaco = normalizar(valor(campos["tabaquismo"]))
        tabaco = ("actual" if tabaco in L.v["fumador_actual"] else "exfumador" if tabaco in L.v["exfumador"]
                  else "nunca" if tabaco in L.v["nunca"] else None)
        p = Paciente(
            id=fila[col_id], edad=int(edad), sexo=sexo,
            dm2=bool(L.booleano(valor(campos["dm2"]))), hta=bool(L.booleano(valor(campos["hta"]))),
            erc_dx=L.booleano(valor(campos["erc_dx"])), ecva=bool(L.booleano(valor(campos["ecva"]))),
            fumador=None if tabaco is None else tabaco == "actual",
            edad_dx_dm=(lambda x: None if x is None else int(x))(a_numero(valor(campos["edad_dx_dm"]))),
            microangiopatia_territorios=int(a_numero(valor(campos["microangiopatia_territorios"])) or 0),
            lpa_unidad=valor(campos["lpa_unidad"]) or "mg/dL",
            hba1c_objetivo=a_numero(valor(campos["hba1c_objetivo"])),
            fecha_ecg=a_fecha(valor(campos["fecha_ecg"])),
            peticiones_abiertas={x.strip() for x in valor(campos["peticiones_abiertas"]).split("|") if x.strip()},
            en_cola_desde=a_fecha(valor(campos["en_cola_desde"])),
            no_disponible=set(no_disponible))
        for marcador, col in marcadores.items():
            texto = valor(col)
            if not texto:
                continue
            numero = a_numero(texto)
            if numero is None:
                informe.valores_ilegibles += 1
                continue
            tipo = m["tipo_fecha"].get(marcador, "analitica")
            f = (a_fecha(valor(fecha_propia[marcador])) or a_fecha(valor(fechas[tipo]))
                 or a_fecha(valor(fechas["visita"])))
            if f is None:
                informe.valores_sin_fecha += 1
                continue
            p.series.setdefault(marcador, []).append((f, numero))
        for clase, (col_activo, col_inicio) in meds.items():
            inicio = a_fecha(valor(col_inicio))
            activo = L.booleano(valor(col_activo))
            if activo or (inicio and activo is None):
                p.meds[clase] = Medicacion(True, inicio)
        p.intolerancias = {c for c, col in intolerancias.items() if L.booleano(valor(col))}
        if "entrevista" not in no_disponible:
            f_entrevista = a_fecha(valor(entrevista["fecha"]))
            contestada = f_entrevista or any(valor(entrevista[c]) for c in ("actividad_min_semana", "sueno_horas", "medas14"))
            if contestada:
                medas = a_numero(valor(entrevista["medas14"]))
                p.entrevista = Entrevista(
                    fecha=f_entrevista, actividad_min_semana=a_numero(valor(entrevista["actividad_min_semana"])),
                    sueno_horas=a_numero(valor(entrevista["sueno_horas"])),
                    medas14=None if medas is None else int(medas), tabaco=tabaco,
                    anios_sin_fumar=a_numero(valor(entrevista["anios_sin_fumar"])),
                    convive_fumador=bool(L.booleano(valor(entrevista["convive_fumador"]))),
                    vapeo=bool(L.booleano(valor(entrevista["vapeo"]))),
                    sintomas=frozenset(s for s, col in sintomas.items() if L.booleano(valor(col))),
                    hipoglucemias=bool(L.booleano(valor(entrevista["hipoglucemias"]))),
                    no_adherente=L.booleano(valor(entrevista["no_adherente"])))
        pacientes[p.id] = p

    if ruta_seguimiento:
        _cargar_seguimiento(Path(ruta_seguimiento), pacientes, L, informe)
    for p in pacientes.values():      # una fecha, un valor: el seguimiento no duplica la ficha
        p.series = {k: sorted(dict(v).items()) for k, v in p.series.items()}
    informe.pacientes = len(pacientes)
    informe.ignoradas = sorted(L.columnas - set(informe.reconocidas))
    return list(pacientes.values()), informe


def _cargar_seguimiento(ruta: Path, pacientes: dict[str, Paciente], L: _Lector, informe: InformeCarga) -> None:
    filas = leer_csv(ruta)
    if not filas:
        return
    columnas, m = set(filas[0]), L.m
    buscar = lambda alias: next((a for a in alias if a in columnas), None)
    col_id, col_fecha = buscar(m["id"]), buscar(m["seguimiento"]["fecha"])
    if col_id is None or col_fecha is None:
        raise ValueError(f"{ruta.name}: hacen falta una columna de paciente y una de fecha")
    alias_marcador = {a: c for c, lista in m["marcadores"].items() for a in lista}
    col_marcador, col_valor = buscar(m["seguimiento"]["marcador"]), buscar(m["seguimiento"]["valor"])
    largo = col_marcador is not None and col_valor is not None
    informe.avisos.append(f"Seguimiento: {len(filas)} filas en formato {'largo' if largo else 'ancho'}.")
    for fila in filas:
        p, f = pacientes.get(fila[col_id]), a_fecha(fila[col_fecha])
        if p is None or f is None:
            continue
        pares = ([(normalizar(fila[col_marcador]), fila[col_valor])] if largo
                 else [(c, v) for c, v in fila.items() if c in alias_marcador])
        for nombre, texto in pares:
            marcador, numero = alias_marcador.get(nombre), a_numero(texto)
            if marcador and numero is not None:
                p.series.setdefault(marcador, []).append((f, numero))
