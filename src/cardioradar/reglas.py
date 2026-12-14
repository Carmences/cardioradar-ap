"""Reglas de detección: el «cuándo».

Cada regla es una función pequeña registrada con su código. El «qué se hace» (prioridad,
rol, pruebas, texto, fuente) vive en ``config/protocolo.json`` y lo puede editar el equipo
clínico sin tocar código. Una prueba automática comprueba que ambos lados coinciden.

Una regla devuelve:
  None   no evaluable: falta un dato del núcleo o la fuente no trae esa información
  False  evaluable y no procede (o es un complementario ausente: silencio)
  dict   procede; el diccionario lleva el detalle y, si la regla es dinámica, su prioridad
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from statistics import median
from typing import Callable, Optional

from .ajustes import PARAMS
from .catalogo import PERFIL_DE
from .dominio import Cobertura, Paciente, Riesgo
from .modelos import le8
from .modelos.renal import categoria_a, categoria_g, intervalo_control_dias
from .riesgo import entradas_grado
from .series import n, frescura, pendiente_anual, persistente, serie_fge, tiene_erc

REGISTRO: dict[str, Callable] = {}
CONSULTA = {"toma_pa", "peso_talla", "tabaquismo", "ampa", "ecg", "entrevista"}


def regla(codigo: str):
    def registrar(f):
        REGISTRO[codigo] = f
        return f
    return registrar


@dataclass
class Contexto:
    """Todo lo que una regla necesita. Las reglas no leen nada fuera de aquí."""
    p: Paciente
    hoy: date
    riesgo: Riesgo
    cobertura: Cobertura
    hallazgos: list[dict]
    activas: set = field(default_factory=set)        # códigos ya activos (orden del protocolo)
    pendientes: list[dict] = field(default_factory=list)  # indicaciones posibles con datos antiguos

    def serie(self, m: str):
        return serie_fge(self.p) if m == "fge" else self.p.serie(m)

    def v(self, m: str) -> Optional[float]:
        """Último valor utilizable (no caducado)."""
        s = self.serie(m)
        return s[-1][1] if s and frescura(s[-1][0], self.hoy) != "caducado" else None

    def fecha(self, m: str) -> Optional[date]:
        s = self.serie(m)
        return s[-1][0] if s else None

    def dias(self, m: str) -> Optional[int]:
        f = self.fecha(m)
        return None if f is None else (self.hoy - f).days

    def vigente(self, *marcadores: str) -> bool:
        return all(frescura(self.fecha(m), self.hoy) == "vigente" for m in marcadores)

    def sabe(self, campo: str) -> bool:
        """False si la fuente de datos no trae ese campo (la regla es no evaluable)."""
        return campo not in self.p.no_disponible

    def puede(self, clase: str) -> bool:
        return not self.p.toma(clase) and clase not in self.p.intolerancias

    @property
    def G(self) -> Optional[int]:
        return self.riesgo.grado

    @property
    def erc(self) -> bool:
        return tiene_erc(self.p)

    def captacion_activa(self) -> bool:
        """¿Se le busca (cita propia) o se espera a que venga?

        ESC 2021: evaluación sistemática para quien tiene un diagnóstico o un factor de riesgo
        mayor conocido; cribado oportunista para el resto. Se usa el último valor conocido aunque
        sea antiguo: precisamente por eso hay que actualizarlo.
        """
        p = self.p
        pas, pad, imc = p.ultimo("pas")[1], p.ultimo("pad")[1], p.ultimo("imc")[1]
        return bool(p.dm2 or p.hta or p.ecva or self.erc or p.fumador or p.toma("estatina") or p.toma("antihta")
                    or (pas is not None and pas >= PARAMS["pa_hta"][0]) or (pad is not None and pad >= PARAMS["pa_hta"][1])
                    or (imc is not None and imc >= PARAMS["obesidad_imc"]) or self.riesgo.suelo)

    def reciente(self, m: str) -> bool:
        d = self.dias(m)
        return d is not None and d <= PARAMS["seguridad_recencia_dias"]

    def indicador_lipidico(self) -> Optional[tuple[str, float, float]]:
        """(nombre, valor, objetivo) del indicador de control lipídico según el grado.

        Con triglicéridos >200 mg/dL el LDL calculado pierde fiabilidad: se usa ApoB si existe
        y, si no, colesterol no-HDL (ESC/EAS 2019).
        """
        if self.G is None:
            return None
        g, tg = str(self.G), self.v("tg")
        if tg is not None and tg > PARAMS["tg_cambia_indicador"]:
            apob, ct, hdl = self.v("apob"), self.v("ct"), self.v("hdl")
            if apob is not None and g in PARAMS["apob_objetivo"]:
                return "ApoB", apob, PARAMS["apob_objetivo"][g]
            if ct is not None and hdl is not None and g in PARAMS["no_hdl_objetivo"]:
                return "colesterol no-HDL", ct - hdl, PARAMS["no_hdl_objetivo"][g]
        ldl = self.v("ldl")
        return None if ldl is None else ("LDL", ldl, PARAMS["ldl_objetivo"][g])


def _prioridad_por_retraso(ciclos: float, grado: Optional[int]) -> int:
    matriz = PARAMS["matriz_retraso"]
    fila = matriz["alto"] if grado is not None and grado >= 3 else matriz["bajo"]
    return fila[sum(ciclos >= c for c in matriz["cortes"])]


def _fmt_fecha(f: date) -> str:
    return f.strftime("%d/%m/%Y")


# ───────────────────────── Seguridad ─────────────────────────
@regla("S1")
def s1(c):
    e = c.p.entrevista
    if e is None:
        return None
    if not e.sintomas or (e.fecha and (c.hoy - e.fecha).days > PARAMS["seguridad_recencia_dias"]):
        return False
    return {"detalle": ", ".join(sorted(s.replace("_", " ") for s in e.sintomas)), "fecha": e.fecha}


@regla("S2")
def s2(c):
    pas, pad = c.v("pas"), c.v("pad")
    if pas is None:
        return None
    lim_s, lim_d = PARAMS["pa_seguridad"]
    if pas < lim_s and (pad or 0) < lim_d:
        return False
    return {"detalle": f"{n(pas, 0)}/{n(pad, 0)}" if pad is not None else f"{n(pas, 0)}",
            "P": 4 if c.reciente("pas") else 3, "fecha": c.fecha("pas")}


@regla("S3a")
def s3a(c):
    k = c.v("k")
    if k is None:
        return False            # el potasio es auxiliar: sin dato, silencio (K2 lo pide tras un inicio)
    if not c.sabe("meds"):
        return None
    if k <= PARAMS["k_revision"] or not (c.p.toma("srra") or c.p.toma("arm")):
        return False
    return {"detalle": f"{n(k)}", "P": 4 if c.reciente("k") else 3, "fecha": c.fecha("k")}


def _fge_tras_inicio(c):
    """(antes, después, fecha) si hay un FGe previo al inicio de IECA/ARA-II y otro en los 90 días siguientes."""
    inicio, s = c.p.inicio("srra"), c.serie("fge")
    if not inicio:
        return None
    antes = [(f, v) for f, v in s if f <= inicio]
    limite = inicio + timedelta(days=PARAMS["fge_cambio_agudo_dias"])
    despues = [(f, v) for f, v in s if inicio < f <= limite]
    if not antes or not despues or despues[-1] != s[-1]:
        return None
    return antes[-1][1], despues[-1][1], despues[-1][0]


@regla("S3b")
def s3b(c):
    if not c.sabe("meds") or not c.p.inicio("srra"):
        return None if not c.sabe("meds") else False
    x = _fge_tras_inicio(c)
    if x is None:
        return False
    antes, despues, f = x
    caida = (antes - despues) / antes * 100
    if caida <= PARAMS["fge_cambio_hemodinamico_pct"]:
        return False
    return {"detalle": f"{n(antes)} → {n(despues)} (−{caida:.0f} %)", "fecha": f}


@regla("S3c")
def s3c(c):
    e = c.p.entrevista
    if e is None or not c.sabe("meds"):
        return None
    return {"fecha": e.fecha} if e.hipoglucemias and c.p.toma("insulina_su") else False


# ───────────────────────── Cambio reciente y trayectoria renal ─────────────────────────
@regla("R1")
def r1(c):
    s = c.serie("fge")
    if len(s) < 2 or c.v("fge") is None:
        return None
    if "S3b" in c.activas:
        return False
    (f0, v0), (f1, v1) = s[-2], s[-1]
    caida = (v0 - v1) / v0 * 100
    tras_inicio = _fge_tras_inicio(c) is not None     # un descenso de hasta el 30 % tras IECA/ARA-II es esperable
    umbral = PARAMS["fge_cambio_hemodinamico_pct"] if tras_inicio else PARAMS["fge_cambio_pct"]
    if caida <= umbral or not (v1 < 60 or c.erc or c.p.dm2 or c.p.hta):
        return False
    agudo = (f1 - f0).days <= PARAMS["fge_cambio_agudo_dias"] and c.reciente("fge")
    meses = max(1, round((f1 - f0).days / 30.4))
    return {"detalle": f"{n(v0)} → {n(v1)} (−{caida:.0f} % en {meses} meses)", "P": 4 if agudo else 3, "fecha": f1}


@regla("R2")
def r2(c):
    s = c.serie("uacr")
    if len(s) < 2 or c.v("uacr") is None:
        return None
    (_, v0), (f1, v1) = s[-2], s[-1]
    if v1 < 30 or v1 < PARAMS["uacr_factor"] * max(v0, 1):
        return False
    return {"detalle": f"{n(v0)} → {n(v1)} mg/g", "fecha": f1}


@regla("R3")
def r3(c):
    s, fge = c.serie("fge"), c.v("fge")
    if fge is None:
        return None
    if fge >= 30 or any(v < 30 for _, v in s[:-1]):
        return False
    return {"detalle": f"{n(fge)}", "fecha": c.fecha("fge")}


@regla("R4")
def r4(c):
    s = c.serie("fge")
    pend = pendiente_anual(s)
    if pend is None or c.v("fge") is None:
        return None
    anios = (s[-1][0] - s[0][0]).days / 365.25
    caida = s[0][1] - s[-1][1]
    # Robustez frente al ruido: pendiente, último valor <90 y caída total coherente con la pendiente
    if pend > PARAMS["fge_pendiente_rapida"] or s[-1][1] >= 90 or caida < -PARAMS["fge_pendiente_rapida"] * anios:
        return False
    return {"detalle": f"{n(pend, 1, True)} ml/min/1,73 m² al año ({len(s)} valores en {n(anios, 1)} años)", "fecha": s[-1][0]}


@regla("R5")
def r5(c):
    s, fge = c.serie("fge"), c.v("fge")
    pend = pendiente_anual(s)
    if pend is None or fge is None:
        return None
    if fge < 60 or pend >= 0 or "R4" in c.activas:
        return False
    dias = (fge - 60) / -pend * 365
    if dias > PARAMS["horizonte_proyeccion_dias"]:
        return False
    return {"detalle": f"FGe {n(fge)}, {n(pend, 1, True)} al año: cruce estimado en {dias / 30.4:.0f} meses", "fecha": s[-1][0]}


# ───────────────────────── Oportunidades terapéuticas ─────────────────────────
def _oportunidad(c, procede: bool, datos: tuple[str, ...], etiqueta: str, extra: Optional[dict] = None):
    """Una indicación solo llega al profesional de medicina con datos vigentes; con datos antiguos, primero se actualizan."""
    if not procede:
        return False
    if c.vigente(*datos):
        return extra or {}
    c.pendientes.append({"etiqueta": etiqueta, "marcadores": [m for m in datos if not c.vigente(m)]})
    return False


def _ficha_renal(c):
    return {"fge": f"{n(c.v('fge'))}", "uacr": f"{n(c.v('uacr'))} mg/g"}


@regla("T1")
def t1(c):
    fge, uacr = c.v("fge"), c.v("uacr")
    if fge is None or uacr is None or not c.sabe("meds"):
        return None
    procede = c.p.dm2 and c.erc and fge >= PARAMS["fge_min_isglt2"] and c.puede("isglt2")
    return _oportunidad(c, procede, ("fge", "uacr"), "iSGLT2 en diabetes con ERC", _ficha_renal(c))


@regla("T2")
def t2(c):
    fge, uacr = c.v("fge"), c.v("uacr")
    if fge is None or uacr is None or not c.sabe("meds"):
        return None
    procede = (not c.p.dm2 and c.erc and uacr >= PARAMS["uacr_isglt2"]
               and fge >= PARAMS["fge_min_isglt2"] and c.puede("isglt2"))
    return _oportunidad(c, procede, ("fge", "uacr"), "iSGLT2 en ERC con albuminuria", _ficha_renal(c))


@regla("T3")
def t3(c):
    uacr = c.v("uacr")
    if uacr is None or not c.sabe("meds"):
        return None
    cronica = persistente(c.serie("uacr"), lambda v: v >= 30)
    procede = cronica and (uacr > 300 or ((c.p.dm2 or c.p.hta) and uacr >= 30)) and c.puede("srra")
    return _oportunidad(c, procede, ("uacr",), "IECA/ARA-II por albuminuria")


@regla("T4")
def t4(c):
    ind = c.indicador_lipidico()
    if ind is None or not c.sabe("meds"):
        return None
    nombre, valor, objetivo = ind
    # En >=70 años sin enfermedad que fije el grado, iniciar estatina es recomendación IIb (ESC 2021):
    # se deja al criterio clínico y el motor no lo propone por su cuenta.
    solo_edad = c.riesgo.modelo == "SCORE2-OP" and (c.riesgo.suelo or 0) < 3
    procede = c.G >= 3 and valor > objetivo and c.puede("estatina") and not solo_edad
    if procede and c.riesgo.confianza != "C":
        c.pendientes.append({"etiqueta": "estatina", "marcadores": list(c.cobertura.brechas)})
        return False
    return {"grado": c.riesgo.texto, "indicador": f"{nombre} {n(valor)} mg/dL (objetivo <{n(objetivo)})"} if procede else False


@regla("H1")
def h1(c):
    pas = c.v("pas")
    if pas is None or c.G is None or not c.sabe("meds"):
        return None
    procede = c.G >= 3 and c.p.toma("antihta") and pas >= PARAMS["pa_hta"][0] and "S2" not in c.activas
    if procede and (c.riesgo.confianza != "C" or not c.vigente("pas")):
        c.pendientes.append({"etiqueta": "intensificación antihipertensiva", "marcadores": list(c.cobertura.brechas)})
        return False
    return {"grado": c.riesgo.texto, "detalle": f"{n(pas, 0)}", "fecha": c.fecha("pas")} if procede else False


@regla("T0")
def t0(c):
    if not c.pendientes:
        return False
    marcadores = list(dict.fromkeys(m for x in c.pendientes for m in x["marcadores"]))
    perfiles = list(dict.fromkeys(PERFIL_DE[m] for m in marcadores if m in PERFIL_DE))
    return {"detalle": "; ".join(dict.fromkeys(x["etiqueta"] for x in c.pendientes)),
            "pruebas": [x for x in perfiles if x not in CONSULTA],
            "consulta": [x for x in perfiles if x in CONSULTA]}


@regla("X-NT")
def x_nt(c):
    nt = c.v("ntprobnp")
    if nt is None or nt < PARAMS["ntprobnp_umbral"]:
        return False            # complementario ausente: silencio
    return {"detalle": f"{n(nt)}", "fecha": c.fecha("ntprobnp")}


# ───────────────────────── Confirmación ─────────────────────────
@regla("C1")
def c1(c):
    pas, pad = c.v("pas"), c.v("pad")
    if pas is None:
        return None
    lim_s, lim_d = PARAMS["pa_hta"]
    if c.p.hta or "S2" in c.activas or (pas < lim_s and (pad or 0) < lim_d):
        return False
    return {"detalle": f"{n(pas, 0)}/{n(pad, 0)}" if pad is not None else f"{n(pas, 0)}", "fecha": c.fecha("pas")}


@regla("C2")
def c2(c):
    fge, uacr = c.v("fge"), c.v("uacr")
    if fge is None and uacr is None:
        return None
    partes, pruebas, fechas = [], [], []
    if fge is not None and fge < 60 and not persistente(c.serie("fge"), lambda v: v < 60):
        partes.append(f"FGe {n(fge)}"); pruebas.append("funcion_renal")
        fechas.append(min(f for f, v in c.serie("fge") if v < 60))
    if uacr is not None and uacr >= 30 and not persistente(c.serie("uacr"), lambda v: v >= 30):
        partes.append(f"UACR {n(uacr)} mg/g"); pruebas.append("uacr")
        fechas.append(min(f for f, v in c.serie("uacr") if v >= 30))
    if not partes:
        return False
    no_antes = max(fechas) + timedelta(days=PARAMS["persistencia_dias"])
    return {"detalle": " y ".join(partes), "pruebas": pruebas, "no_antes": no_antes,
            "no_antes_txt": _fmt_fecha(no_antes), "fecha": max(fechas)}


@regla("C3")
def c3(c):
    hba1c = c.v("hba1c")
    if hba1c is None:
        return None
    altas = [f for f, v in c.serie("hba1c") if v >= PARAMS["hba1c_diagnostico"]]
    if c.p.dm2 or hba1c < PARAMS["hba1c_diagnostico"] or len(altas) >= 2:
        return False
    return {"detalle": f"{n(hba1c)}", "fecha": c.fecha("hba1c")}


@regla("C4")
def c4(c):
    glucosa = c.v("glucosa")
    if glucosa is None or c.p.dm2 or glucosa < PARAMS["glucosa_prediabetes"] or c.vigente("hba1c"):
        return False            # la glucosa es complementaria: solo actúa si existe y no hay HbA1c
    return {"detalle": f"{n(glucosa)}", "fecha": c.fecha("glucosa")}


@regla("C5")
def c5(c):
    nombres = {"pas": "PAS", "hba1c": "HbA1c", "ldl": "LDL"}
    cubierto = {"pas": {"S2"}, "hba1c": {"C3"}, "ldl": set()}
    partes, pruebas, consulta, evaluable = [], [], [], False
    for m, limite in PARAMS["discordancia"].items():
        s = c.serie(m)
        if len(s) < PARAMS["discordancia_min_previos"] + 1 or not c.vigente(m):
            continue
        evaluable = True
        base, ultimo = median(v for _, v in s[:-1]), s[-1][1]
        salto = ultimo - base
        if cubierto[m] & c.activas or salto <= 0:
            continue
        if ("abs" in limite and salto >= limite["abs"]) or ("pct" in limite and salto / base * 100 >= limite["pct"]):
            partes.append(f"{nombres[m]} {n(ultimo)} frente a una mediana previa de {n(base)}")
            (consulta if PERFIL_DE[m] in CONSULTA else pruebas).append(PERFIL_DE[m])
    if not partes:
        return False if evaluable else None
    return {"detalle": "; ".join(partes), "pruebas": pruebas, "consulta": consulta}


# ───────────────────────── Fuera de objetivo y cambios de medicación ─────────────────────────
def _fuera_de_objetivo(c) -> list[str]:
    fuera = []
    pas, hba1c = c.v("pas"), c.v("hba1c")
    if pas is not None and c.p.hta and pas >= PARAMS["pa_hta"][0] and not {"S2", "H1"} & c.activas:
        fuera.append(f"PAS {n(pas, 0)} (objetivo <{PARAMS['pa_hta'][0]})")
    objetivo = c.p.hba1c_objetivo or PARAMS["hba1c_objetivo_defecto"]
    if hba1c is not None and c.p.dm2 and hba1c > objetivo:
        fuera.append(f"HbA1c {n(hba1c)} % (objetivo ≤{n(objetivo)})")
    ind = c.indicador_lipidico()
    if ind and c.p.toma("estatina") and ind[1] > ind[2]:
        fuera.append(f"{ind[0]} {n(ind[1])} mg/dL (objetivo <{n(ind[2])})")
    return fuera


def _no_adherente(c) -> bool:
    return bool(c.p.entrevista and c.p.entrevista.no_adherente)


@regla("K1")
def k1(c):
    fuera = _fuera_de_objetivo(c)
    if not fuera:
        return None if c.v("pas") is None and c.v("hba1c") is None and c.v("ldl") is None else False
    return False if _no_adherente(c) else {"detalle": "; ".join(fuera)}


@regla("K1a")
def k1a(c):
    fuera = _fuera_de_objetivo(c)
    if c.p.entrevista is None:
        return None
    return {"detalle": "; ".join(fuera)} if fuera and _no_adherente(c) else False


def _sin_control_tras(c, clase: str, marcadores: tuple[str, ...], dias: int):
    inicio = c.p.inicio(clase)
    if not c.sabe("meds"):
        return None
    if not inicio or (c.hoy - inicio).days <= dias or (c.hoy - inicio).days > PARAMS["vigencia_dias"]:
        return False
    if any(f > inicio for m in marcadores for f, _ in c.serie(m)):
        return False
    return (c.hoy - inicio).days


@regla("K2")
def k2(c):
    for clase, nombre in (("srra", "IECA/ARA-II"), ("arm", "Antialdosterónico")):
        d = _sin_control_tras(c, clase, ("fge", "creatinina", "k"), PARAMS["post_inicio_dias"])
        if d is None:
            return None
        if d:
            return {"detalle": f"{nombre} iniciado hace {d} días"}
    return False


@regla("K6")
def k6(c):
    d = _sin_control_tras(c, "estatina", ("ldl", "ct"), PARAMS["post_estatina_dias"])
    return d if d in (None, False) else {"detalle": str(d)}


@regla("K3")
def k3(c):
    pas = c.v("pas")
    if pas is None or not c.sabe("meds"):
        return None
    lo, hi = PARAMS["pas_objetivo_tratado"]
    return {"detalle": f"{n(pas, 0)} mmHg"} if c.p.toma("antihta") and lo <= pas < hi else False


@regla("K4")
def k4(c):
    hba1c = c.v("hba1c")
    if hba1c is None:
        return None
    pre = PARAMS["hba1c_prediabetes"] <= hba1c < PARAMS["hba1c_diagnostico"]
    return {"detalle": f"{n(hba1c)}"} if pre and not c.p.dm2 else False


@regla("K5")
def k5(c):
    s = c.serie("hba1c")
    if len(s) < 2 or c.v("hba1c") is None:
        return None
    (f0, v0), (f1, v1) = s[-2], s[-1]
    sube = ((f1 - f0).days <= PARAMS["hba1c_subida_ventana_dias"]
            and v1 - v0 >= PARAMS["hba1c_subida_puntos"] and v1 >= PARAMS["hba1c_prediabetes"])
    return {"detalle": f"{n(v0)} → {n(v1)} %"} if sube and not c.p.dm2 and "C3" not in c.activas else False


# ───────────────────────── Estilo de vida ─────────────────────────
@regla("E0")
def e0(c):
    if not c.sabe("entrevista"):
        return None
    return {} if c.p.entrevista is None and not c.riesgo.fuera_de_poblacion else False


@regla("E1")
def e1(c):
    if c.p.fumador is None:
        return None
    return {"P": 2 if (c.G or 0) >= 3 else 1} if c.p.fumador else False


@regla("E2")
def e2(c):
    puntos = le8.conductas(c.p.entrevista)
    if puntos is None:
        return None
    if puntos >= PARAMS["le8_umbral"][0]:
        return False
    # Con datos clínicos escasos, la entrevista es lo único que hay: la intervención sube a P2
    return {"detalle": str(puntos), "P": 2 if c.riesgo.confianza == "N" else 1}


@regla("E3")
def e3(c):
    puntos = le8.conductas(c.p.entrevista)
    if puntos is None:
        return None
    bajo, alto = PARAMS["le8_umbral"]
    return {"detalle": str(puntos)} if bajo <= puntos < alto else False


# ───────────────────────── Núcleo ausente o caducado ─────────────────────────
NOMBRE_CORTO = {"tabaquismo": "tabaquismo", "pas": "PA", "imc": "IMC", "ct": "colesterol total", "hdl": "HDL",
                "ldl": "LDL", "tg": "triglicéridos", "hba1c": "HbA1c", "fge": "FGe", "uacr": "UACR"}


@regla("D1")
def d1(c):
    if c.riesgo.fuera_de_poblacion or not c.cobertura.brechas:
        return False
    criticos = set(entradas_grado(c.p)) | {"tabaquismo"}
    perfiles = list(dict.fromkeys(PERFIL_DE[m] for m in c.cobertura.brechas))
    partes = [f"{NOMBRE_CORTO[m]} ({c.cobertura.estados[m]})" for m in c.cobertura.brechas]
    return {"detalle": ", ".join(partes),
            "pruebas": [x for x in perfiles if x not in CONSULTA],
            "consulta": [x for x in perfiles if x in CONSULTA],
            "P": 2 if criticos & set(c.cobertura.brechas) and c.captacion_activa() else 1}


# ───────────────────────── Incoherencia de datos e historia sin actualizar ─────────────────────────
def _calidad(codigo: str):
    def f(c):
        encontrados = [h["mensaje"] for h in c.hallazgos if h["codigo"] == codigo]
        return {"detalle": "; ".join(encontrados)} if encontrados else False
    return f


for _codigo in ("Q1", "Q2", "Q3", "Q4", "Q6"):
    REGISTRO[_codigo] = _calidad(_codigo)


@regla("Q5a")
def q5a(c):
    fge, uacr = c.v("fge"), c.v("uacr")
    if c.p.erc_dx is None or (fge is None and uacr is None):
        return None
    if c.p.erc_dx or not c.erc:
        return False
    cat = " ".join(x for x in (categoria_g(fge) if fge is not None else None,
                               categoria_a(uacr) if uacr is not None else None) if x)
    return {"detalle": cat}


@regla("Q5b")
def q5b(c):
    if c.v("hba1c") is None:
        return None
    altas = [(f, v) for f, v in c.serie("hba1c") if v >= PARAMS["hba1c_diagnostico"]]
    if c.p.dm2 or len(altas) < 2:
        return False
    return {"detalle": " y ".join(f"{n(v)} % el {_fmt_fecha(f)}" for f, v in altas[-2:])}


@regla("M1")
def m1(c):
    if not c.sabe("fecha_ecg"):
        return None
    return {} if c.p.hta and c.p.fecha_ecg is None else False


@regla("M2")
def m2(c):
    return {} if c.p.dm2 and c.p.edad_dx_dm is None and c.riesgo.modelo == "SCORE2-Diabetes" else False


# ───────────────────────── Seguimiento atrasado ─────────────────────────
def _retraso(c, marcador: str, intervalo: int):
    if marcador in c.cobertura.brechas:      # ya lo cubre D1 con la misma petición
        return False
    ciclos = c.dias(marcador) / intervalo          # veces que se ha superado el intervalo recomendado
    P = _prioridad_por_retraso(ciclos, c.G)
    texto = f"{n(c.dias(marcador) / 30.4, 0)} meses (se recomienda cada {n(intervalo / 30.4, 0)} meses)"
    return {"detalle": texto, "P": P} if P > 0 else False


@regla("V-HbA1c")
def v_hba1c(c):
    hba1c = c.v("hba1c")
    if hba1c is None:
        return None
    if not c.p.dm2:
        return False
    objetivo = c.p.hba1c_objetivo or PARAMS["hba1c_objetivo_defecto"]
    plan = PARAMS["hba1c_intervalo_dias"]
    return _retraso(c, "hba1c", plan["en_objetivo"] if hba1c <= objetivo else plan["fuera_de_objetivo"])


@regla("V-RENAL")
def v_renal(c):
    fge, uacr = c.v("fge"), c.v("uacr")
    if fge is None or uacr is None:
        return None
    if not c.erc or "uacr" in c.cobertura.brechas:
        return False
    return _retraso(c, "fge", intervalo_control_dias(fge, uacr))


@regla("V-PA")
def v_pa(c):
    pas = c.v("pas")
    if pas is None:
        return None
    if not c.p.hta or pas < PARAMS["pa_hta"][0]:
        return False
    return _retraso(c, "pas", PARAMS["pa_seguimiento_no_controlada_dias"])


# ───────────────────────── Complementarios opcionales (solo se añaden a una petición ya existente) ─────
@regla("X1")
def x1(c):
    return {} if not c.p.serie("lpa") and not c.riesgo.fuera_de_poblacion else False


@regla("X2")
def x2(c):
    fge, uacr = c.v("fge"), c.v("uacr")
    if fge is None or uacr is None or c.p.serie("fge_cr_cis"):
        return False
    return {} if 45 <= fge < 60 and uacr < 30 else False


@regla("X3")
def x3(c):
    tg = c.v("tg")
    return {} if tg is not None and tg > PARAMS["tg_cambia_indicador"] and not c.p.serie("apob") else False
