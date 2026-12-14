"""Bandeja de CardioRadar AP: lo que ven los profesionales de medicina y de enfermería al empezar la jornada.

    streamlit run app/streamlit_app.py

Toda la lógica está en el paquete ``cardioradar``; esta pantalla solo pinta y recoge pulsaciones.
"""
from __future__ import annotations

import re
import sys
import tempfile
from functools import partial
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import streamlit as st

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from cardioradar import __version__, bandeja, demo                      # noqa: E402
from cardioradar.adaptadores import equipo                              # noqa: E402
from cardioradar.ajustes import PARAMS, marcadores, perfiles_peticion, protocolo  # noqa: E402
from cardioradar.fuentes import separar                                 # noqa: E402
from cardioradar.interoperabilidad import bundle                        # noqa: E402
from cardioradar.motor import evaluar_cupo                              # noqa: E402
from cardioradar.planificador import deciden, planificar                # noqa: E402
from cardioradar.series import n, serie_fge                             # noqa: E402

ROL = {"MED": "Medicina", "ENF": "Enfermería"}
CONFIANZA = {"C": "confirmado", "P": "provisional", "N": "no clasificable"}
VISTAS = ["📥 Bandeja de la semana", "🧾 Ficha del paciente", "📊 Cupo", "🔬 Validación", "📖 Protocolo y marcadores"]
# Decimales con los que se escribe cada valor en la historia clínica
DECIMALES = {"pas": 0, "pad": 0, "ct": 0, "hdl": 0, "ldl": 0, "tg": 0, "no_hdl": 0, "fge": 0, "uacr": 0, "glucosa": 0,
             "imc": 1, "hba1c": 1, "creatinina": 2, "potasio": 1, "apob": 0, "lpa": 0, "pcr": 1, "perimetro": 0, "ntprobnp": 0}
NOMBRE_P = {4: "Seguridad", 3: "Preferente", 2: "Programada", 1: "Oportunista", 0: "Sin acción"}

st.set_page_config(page_title="CardioRadar AP", page_icon="🫀", layout="wide")


# ── Accesibilidad ────────────────────────────────────────────────────────────────────────
# El color nunca es la única señal: cada prioridad y cada estado lleva siempre su texto.
# Las paletas alternativas usan colores que se distinguen con cada tipo de daltonismo.
SIMBOLOS = {
    "Estándar": {"P": {4: "🔴", 3: "🟠", 2: "🟡", 1: "⚪", 0: "✅"},
                 "E": {"vigente": "🟢", "antiguo": "🟡", "caducado": "🔴", "ausente": "🔴", "no": "⚪", "usa": "🔵"},
                 "graf": "#0E7471"},
    # Rojo-verde: azul y naranja se distinguen bien; el más urgente, el más oscuro
    "Rojo-verde (protanopia, deuteranopia)": {"P": {4: "⚫", 3: "🟠", 2: "🔵", 1: "⚪", 0: "✔️"},
                                              "E": {"vigente": "🔵", "antiguo": "🟠", "caducado": "⚫", "ausente": "⚫",
                                                    "no": "⚪", "usa": "🔵"},
                                              "graf": "#0072B2"},
    # Azul-amarillo: rojo, negro y gris se distinguen bien
    "Azul-amarillo (tritanopia)": {"P": {4: "🔴", 3: "⚫", 2: "🟤", 1: "⚪", 0: "✔️"},
                                   "E": {"vigente": "⚫", "antiguo": "🟤", "caducado": "🔴", "ausente": "🔴",
                                         "no": "⚪", "usa": "⚫"},
                                   "graf": "#CC3311"},
    # Sin color: solo formas y texto, también para lectores de pantalla
    "Sin color (solo símbolos y texto)": {"P": {4: "‼", 3: "▲", 2: "■", 1: "○", 0: "✓"},
                                          "E": {"vigente": "✓", "antiguo": "◐", "caducado": "✗", "ausente": "✗",
                                                "no": "–", "usa": "✓"},
                                          "graf": "#333333"},
}
TAMANO = {"Normal": 100, "Grande": 118, "Muy grande": 135}
# Temas de toda la interfaz: fondo, recuadros, tablas, gráficos y botones.
# (base, fondo, recuadros, texto, color principal)
TEMAS = {
    "Claro (blanco)": ("light", "#FFFFFF", "#F0F2F6", "#1F1F1F", "#C23B4E"),
    "Oscuro (negro)": ("dark", "#121212", "#262730", "#FAFAFA", "#FF6B81"),
    "Sepia": ("light", "#F4ECD8", "#E9DDBF", "#3B2F1E", "#8B4513"),
    "Crema (amarillo suave)": ("light", "#FFF8DC", "#F3E9B8", "#2B2B2B", "#7A5C00"),
    "Azul suave": ("light", "#EAF2FB", "#D6E4F5", "#0F2A47", "#1F5FA8"),
    "Verde suave": ("light", "#EAF5EC", "#D5EAD9", "#173D22", "#1E6B3A"),
    "Rosa suave": ("light", "#FBEAEA", "#F3D3D3", "#4A1414", "#9E2A2B"),
    "Gris": ("light", "#E8E8E8", "#D4D4D4", "#111111", "#333333"),
    "Alto contraste (negro y amarillo)": ("dark", "#000000", "#1A1A1A", "#FFFF00", "#FFFF00"),
    "Personalizado": None,
}


def _luminancia(hex_):
    r, g, b = (int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4   # noqa: E731
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def _mezcla(a, b, t):
    pa, pb = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(pa, pb))


def tema_personalizado(fondo):
    """Elige texto negro o blanco según el contraste con el fondo (WCAG) y deriva los recuadros."""
    oscuro = _luminancia(fondo) < 0.18
    texto = "#FFFFFF" if oscuro else "#000000"
    return ("dark" if oscuro else "light", fondo, _mezcla(fondo, texto, 0.10), texto, _mezcla(texto, "#1F5FA8", 0.35))

with st.sidebar:
    st.title("🫀 CardioRadar AP")
    st.caption(f"v{__version__} · prototipo de hackathon · datos sintéticos · no apto para uso asistencial")
    with st.expander("♿ Accesibilidad", expanded=False):
        tema = st.selectbox("Colores de la pantalla", list(TEMAS), key="acc_tema",
                            help="Cambia el fondo, los recuadros, las tablas y los botones de toda la aplicación.")
        fondo_libre = st.color_picker("Color de fondo", "#F4ECD8", key="acc_fondo") if tema == "Personalizado" else None
        vision = st.selectbox("Visión del color", list(SIMBOLOS), key="acc_vision",
                              help="Cambia los colores de prioridades y estados por otros que se distinguen con cada tipo de daltonismo.")
        tamano = st.radio("Tamaño del texto", list(TAMANO), horizontal=True, key="acc_tamano")
        contraste = st.toggle("Bordes y texto reforzados", key="acc_contraste",
                              help="Texto con contraste máximo, bordes gruesos en recuadros y botones y foco del teclado muy visible.")
        lector = st.toggle("Tablas para lector de pantalla", key="acc_lector",
                           help="Muestra las tablas como texto, que los lectores de pantalla (NVDA, JAWS, VoiceOver) leen celda a celda. "
                                "En este modo se abre la ficha con el buscador de la ficha del paciente.")
    origen = st.radio("Datos", ["Cupo calibrado del equipo (1.505 sintéticos)", "Cupo de ejemplo (1.500 sintéticos)",
                                "Tres casos de referencia", "Subir CSV"])
    subidos = (None, None)
    if origen == "Subir CSV":
        subidos = (st.file_uploader("pacientes.csv", type="csv"), st.file_uploader("seguimiento.csv (opcional)", type="csv"))
    hoy = st.date_input("Fecha de la evaluación nocturna", demo.HOY, format="DD/MM/YYYY")
    soy = st.radio("Soy", ["Medicina", "Enfermería", "Todo el equipo (solo consulta)"], horizontal=True,
                   help="Muestra los pacientes con actuaciones que corresponde decidir a ese perfil (columna «Decide»). "
                        "Cada perfil solo puede autorizar las actuaciones de su competencia.")
    st.subheader("Capacidad semanal")
    capacidad = {"MED": st.number_input("Casos de medicina", 1, 200, PARAMS["capacidad_semana_demo"]["MED"]),
                 "ENF": st.number_input("Casos de enfermería", 1, 200, PARAMS["capacidad_semana_demo"]["ENF"])}
    st.caption("El equipo asistencial establece el número máximo de casos semanales por perfil profesional. Los casos de seguridad (P4) se incluyen siempre, aunque se supere dicho máximo.")

SIM = SIMBOLOS[vision]
BASE, FONDO, RECUADRO, TEXTO, PRINCIPAL = TEMAS[tema] or tema_personalizado(fondo_libre)
if vision != "Estándar" and tema != "Alto contraste (negro y amarillo)":
    PRINCIPAL = SIM["graf"] if BASE == "light" else "#FFFFFF"      # botones y selecciones sin rojo-verde
# El tema se aplica a toda la interfaz (también tablas y gráficos). Es una opción del servidor:
# en un despliegue compartido, cada sesión vuelve a aplicar el suyo en cada interacción.
_opciones = {"theme.base": BASE, "theme.backgroundColor": FONDO, "theme.secondaryBackgroundColor": RECUADRO,
             "theme.textColor": TEXTO, "theme.primaryColor": PRINCIPAL}
for _k, _v in _opciones.items():
    st._config.set_option(_k, _v)
if st.session_state.get("_tema_aplicado") != _opciones:
    st.session_state._tema_aplicado = _opciones
    st.rerun()
css = [f"html {{ font-size: {TAMANO[tamano]}%; }}",
       f"*:focus-visible {{ outline: 3px solid {PRINCIPAL} !important; outline-offset: 2px; }}"]
if contraste:
    css += [f".stApp p, .stApp li, .stApp label, .stApp span, .stApp h1, .stApp h2, .stApp h3, .stApp h4, "
            f"[data-testid='stMetricValue'], [data-testid='stMetricLabel'], [data-testid='stCaptionContainer'] "
            f"{{ color: {TEXTO} !important; opacity: 1 !important; }}",
            f"[data-testid='stExpander'], [data-testid='stVerticalBlockBorderWrapper'], [data-testid='stDataFrame'], "
            f"[data-testid='stAlert'], div[data-baseweb='select'] > div, input {{ border: 2px solid {TEXTO} !important; }}",
            f".stButton button, [data-testid='stPopover'] button {{ border: 2px solid {TEXTO} !important; font-weight: 700; }}",
            f"*:focus-visible {{ outline: 4px solid {TEXTO} !important; }}"]
st.markdown("<style>" + "\n".join(css) + "</style>", unsafe_allow_html=True)


def simbolo_p(P: int) -> str:
    return f"{SIM['P'][P]} P{P} · {NOMBRE_P[P]}"


def simbolo_e(estado) -> str:
    textos = {"vigente": "vigente", "antiguo": "antiguo", "caducado": "caducado", "ausente": "ausente"}
    return f"{SIM['E'].get(estado, SIM['E']['no'])} {textos.get(estado, 'no exigible')}"


def tabla(filas: list[dict], clave: str, alto: int | None = None, enlazar: bool = True) -> None:
    """Tabla interactiva (con salto a la ficha) o, en modo lector de pantalla, tabla de texto."""
    if not filas:
        st.caption("No hay pacientes en esta lista.")
        return
    if lector:
        st.table(filas)
        return
    kwargs = {"hide_index": True, "width": "stretch"}
    if alto:
        kwargs["height"] = alto
    if enlazar:
        ids = [f["Paciente"] for f in filas]
        st.dataframe(filas, key=clave, on_select=partial(abrir_ficha, clave, ids), selection_mode="single-row",
                     alt=f"Tabla de {len(filas)} pacientes; al seleccionar una fila se abre su ficha", **kwargs)
    else:
        st.dataframe(filas, alt=f"Tabla de {len(filas)} filas", **kwargs)


def abrir_ficha(clave: str, ids: list[str]) -> None:
    """Al seleccionar una fila de la bandeja, salta a la ficha de ese paciente."""
    filas = st.session_state[clave]["selection"]["rows"]
    if filas:
        st.session_state.paciente = ids[filas[0]]
        st.session_state.vista = VISTAS[1]


# ── Datos ────────────────────────────────────────────────────────────────────────────────
def cargar(origen: str, subidos) -> None:
    """Carga los pacientes una vez por origen; después viven en la sesión (se pueden autorizar cosas)."""
    clave = origen + "".join(f.name + str(f.size) for f in subidos if f)
    if st.session_state.get("clave") == clave:
        return
    if origen == "Tres casos de referencia":
        pacientes, informe = demo.casos(), None
    elif origen == "Subir CSV" and subidos[0]:
        with tempfile.TemporaryDirectory() as d:
            rutas = []
            for f in subidos:
                rutas.append(Path(d) / f.name if f else None)
                if f:
                    rutas[-1].write_bytes(f.getvalue())
            pacientes, informe = equipo.cargar(rutas[0], rutas[1])
    elif origen.startswith("Cupo calibrado"):
        # Cupo sintético calibrado con prevalencias españolas (docs/fuentes_datos.md)
        pacientes, informe = equipo.cargar(RAIZ / "data/pacientes.csv", RAIZ / "data/observaciones.csv")
    else:
        pacientes, informe = equipo.cargar(RAIZ / "data/ejemplo/pacientes.csv", RAIZ / "data/ejemplo/seguimiento.csv")
    st.session_state.update(clave=clave, pacientes=pacientes, informe=informe, eventos=[])
    st.session_state.pop("paciente", None)


cargar(origen, subidos)
pacientes = st.session_state.pacientes
por_id = {p.id: p for p in pacientes}
# Número de historia clínica sintético y estable: el que se teclea en el buscador de la ficha
NHC = {pid: str(2_800_001 + k) for k, pid in enumerate(sorted(por_id))}
resultados = evaluar_cupo(pacientes, hoy)
plan = planificar(resultados, pacientes, hoy, capacidad)
res_por_id = {r.id: r for r in resultados}
mi_rol = {"Medicina": "MED", "Enfermería": "ENF"}.get(soy)


def visibles(lista):
    """El filtro por profesional sigue la columna «Decide»: aparece en la bandeja de cada perfil que decide algo."""
    return [r for r in lista if mi_rol is None or mi_rol in deciden(r)]


def decide_txt(r) -> str:
    roles = deciden(r)
    return "Medicina y enfermería" if len(roles) == 2 else (ROL[roles[0]] if roles else "—")


def riesgo_txt(r) -> str:
    return r.riesgo.texto if r.riesgo.confianza == "N" else f"{r.riesgo.texto} · {CONFIANZA[r.riesgo.confianza]}"


def antes_del(plazo_dias) -> str:
    if not plazo_dias:
        return "en la próxima visita"
    return f"{(hoy + timedelta(days=plazo_dias)).strftime('%d/%m/%Y')} ({plazo_dias} días)"


def nucleo_txt(r) -> str:
    texto = f"{r.cobertura.texto} vigentes"
    return texto if "fge" in r.cobertura.estados else texto + " · renal no exigible"


def fila(r) -> dict:
    motivo = (r.propuesta.reglas[0].titulo if r.propuesta.reglas else "—") if not r.propuesta.determinantes else \
        next(x.titulo for x in r.propuesta.reglas if x.codigo == r.propuesta.determinantes[0])
    preparado = " + ".join(f"{i.titulo.split(' (')[0]} ({'firma' if i.tipo == 'PETICION' else 'valida'} {ROL[i.autoriza].lower()})"
                           for i in r.propuesta.items) or "en curso"
    return {"N.º historia": NHC[r.id], "Paciente": r.id, "Prioridad": simbolo_p(r.propuesta.prioridad),
            "Riesgo": riesgo_txt(r), "Actuar antes del": antes_del(r.propuesta.plazo_dias),
            "Decide": decide_txt(r), "Motivo principal": motivo,
            "Queda preparado": preparado, "Núcleo": nucleo_txt(r)}


if "vista" not in st.session_state:
    st.session_state.vista = VISTAS[0]
    # Enlace directo desde la historia clínica: ?paciente=<código o n.º de historia> abre su ficha
    pedido = st.query_params.get("paciente")
    por_nhc = {v: k for k, v in NHC.items()}
    pedido = por_nhc.get(pedido, pedido)
    if pedido in res_por_id:
        st.session_state.paciente, st.session_state.vista = pedido, VISTAS[1]
vista = st.radio("Ir a", VISTAS, horizontal=True, key="vista", label_visibility="collapsed")
semana_todo = plan.esta_semana
semana = visibles(semana_todo)

# ── Bandeja ──────────────────────────────────────────────────────────────────────────────
if vista == VISTAS[0]:
    st.subheader("Revisión nocturna del cupo completada. Actuaciones preparadas para su validación por los profesionales responsables.")
    # La lista de la semana se fija al empezar la jornada: revisar a un paciente no debe cambiar el total del contador
    clave_semana = (st.session_state.clave, hoy, plan.capacidad["MED"], plan.capacidad["ENF"])
    if st.session_state.get("semana_fija", {}).get("clave") != clave_semana:
        st.session_state.semana_fija = {"clave": clave_semana,
                                        "MED": {r.id for r in semana_todo if "MED" in deciden(r)},
                                        "ENF": {r.id for r in semana_todo if "ENF" in deciden(r)},
                                        "P4": {r.id for r in semana_todo if r.propuesta.prioridad == 4}}
    fija = st.session_state.semana_fija

    def revisados(rol):
        """Pacientes de la semana en los que decide `rol` y en los que ese perfil ya ha autorizado o descartado algo."""
        suyos = fija[rol]
        hechos = {e.paciente for e in st.session_state.eventos if e.profesional == ROL[rol]} & suyos
        return len(hechos), len(suyos)
    med_h, med_t = revisados("MED")
    enf_h, enf_t = revisados("ENF")
    mios_rol = [e for e in st.session_state.eventos if mi_rol and e.profesional == ROL[mi_rol]]
    pendientes_mios = [(r, i) for r in semana for i in r.propuesta.items if i.autoriza == mi_rol]
    p4 = fija["P4"]
    p4_h = len({e.paciente for e in st.session_state.eventos} & p4)
    contadores = {
        "Medicina · revisados esta semana": (f"{med_h}/{med_t}",
            f"Pacientes de esta semana en los que decide medicina y en los que ya ha autorizado o descartado algo. "
            f"Asignados: {med_t} (tope fijado: {plan.capacidad['MED']}; la seguridad entra aunque lo supere)."),
        "Enfermería · revisados esta semana": (f"{enf_h}/{enf_t}",
            f"Pacientes de esta semana en los que decide enfermería y en los que ya ha autorizado o descartado algo. "
            f"Asignados: {enf_t} (tope fijado: {plan.capacidad['ENF']})."),
        "Seguridad (P4) revisados": (f"{p4_h}/{len(p4)}", "Casos de seguridad de esta semana ya atendidos por algún perfil."),
        "En espera para próximas semanas": (len(plan.en_espera),
            "Pacientes con algo pendiente que no caben en el tope de esta semana. Quedan ordenados por prioridad, "
            "riesgo y tiempo de espera, y entran en las semanas siguientes."),
        "Para la próxima visita (sin cita)": (len(plan.oportunistas),
            "Pacientes con actuaciones oportunistas (P1): no generan cita; se resuelven cuando el paciente acuda "
            "a consulta por cualquier otro motivo."),
        "Actuaciones pendientes del perfil": (len(pendientes_mios), "Actuaciones de la bandeja que corresponde autorizar al perfil seleccionado y que siguen pendientes."),
        "Actuaciones registradas por el perfil": (len(mios_rol), "Autorizaciones y descartes registrados por el perfil seleccionado en esta sesión."),
        "Pacientes evaluados por el sistema": (len(resultados), "Pacientes del cupo evaluados en la revisión nocturna."),
    }
    por_defecto = ["Medicina · revisados esta semana", "Enfermería · revisados esta semana",
                   "En espera para próximas semanas", "Para la próxima visita (sin cita)"]
    with st.popover("⚙️ Elegir contadores"):
        elegidos = st.multiselect("Contadores visibles", list(contadores), por_defecto, key="contadores",
                                  help="Permite seleccionar y ordenar los contadores de la parte superior de la bandeja. "
                                       "El icono ❔ de cada contador explica qué contabiliza.")
    if elegidos:
        cols = st.columns(len(elegidos))
        for col, nombre in zip(cols, elegidos):
            valor, ayuda = contadores[nombre]
            col.metric(nombre, valor, help=ayuda)
    if mi_rol:
        hechos, total = (med_h, med_t) if mi_rol == "MED" else (enf_h, enf_t)
        if total:
            st.progress(hechos / total, text=f"Pacientes revisados por el perfil esta semana: {hechos} de {total}")
    extra = {x: plan.desborde_p4[x] for x in ("MED", "ENF")}
    st.caption(f"Esta semana: {plan.uso['MED']} pacientes con actuaciones que decide medicina (tope {plan.capacidad['MED']}"
               + (f"; {extra['MED']} casos de seguridad lo superan" if extra['MED'] else "") + f") y {plan.uso['ENF']} para enfermería "
               f"(tope {plan.capacidad['ENF']}" + (f"; {extra['ENF']} casos de seguridad lo superan" if extra['ENF'] else "") + "). "
               "Si en un paciente deciden ambos perfiles, computa en los dos. Los casos de seguridad (P4) se incluyen siempre; "
               "el resto de pacientes que superan el máximo semanal quedan en espera, ordenados, para las semanas siguientes.")
    with st.expander("Guía de lectura de la bandeja"):
        st.markdown(
            "- **Prioridad**: urgencia de la actuación. "
            + " · ".join(f"{SIM['P'][k]} P{k} {NOMBRE_P[k].lower()}: {protocolo()['escala'][str(k)].split(': ', 1)[-1]}"
                         for k in (4, 3, 2, 1)) + ".\n"
            "- **Riesgo**: grado de riesgo cardiovascular global (G1 bajo – G4 muy alto) y grado de certeza de la estimación. "
            "Es independiente de la prioridad: un paciente de riesgo bajo puede requerir una actuación inmediata (por ejemplo, "
            "ante un descenso rápido del filtrado) y uno de riesgo alto bien controlado puede no tener actuaciones pendientes. "
            "En pacientes de riesgo muy alto (G4), ninguna actuación pendiente tiene prioridad inferior a P2.\n"
            "- **Actuar antes del**: fecha límite para realizar la actuación preparada, contada desde la revisión nocturna.\n"
            "- **Decide**: perfiles profesionales con actuaciones que decidir o autorizar en el paciente; si son ambos, el "
            "paciente aparece en las dos bandejas. El filtro «Soy» se basa en esta columna. Cada perfil solo autoriza las "
            "actuaciones de su competencia.\n"
            "- **Núcleo**: marcadores básicos vigentes sobre los exigibles según el perfil clínico del paciente. Son 12; el "
            "filtrado glomerular (FGe) y la albuminuria solo se exigen en presencia de diabetes, hipertensión o enfermedad renal "
            "(ADA, ESC 2024, KDIGO 2024); en ausencia de estos diagnósticos se exigen 10.\n"
            "- **Orden**: prioridad, seguida del grado de riesgo y del tiempo en espera.")
    if not lector:
        st.info("Para abrir la ficha de un paciente, marque la casilla de su fila.")
    peticiones = [(por_id[r.id], i) for r in semana_todo for i in r.propuesta.items
                  if i.tipo == "PETICION" and i.autoriza == "MED"]
    if peticiones and mi_rol == "MED":
        if st.button(f"Firmar en bloque las {len(peticiones)} peticiones de analítica preparadas esta semana "
                     "(incluye las de los casos de enfermería)", key="bloque"):
            st.session_state.eventos += [bandeja.autorizar(p_, i_, hoy, "Medicina") for p_, i_ in peticiones]
            st.rerun()
    if any(plan.desborde_p4.values()):
        st.warning("Hay casos de seguridad que superan el máximo semanal; se incluyen igualmente.")
    st.markdown(f"**Para esta semana ({len(semana)})** · ordenados por prioridad, riesgo y tiempo en espera")
    tabla([fila(r) for r in semana], "t_semana", 420)
    espera = visibles(plan.en_espera)
    with st.expander(f"En espera para próximas semanas, por orden de prioridad ({len(espera)})"):
        tabla([fila(r) for r in espera[:300]], "t_espera")
    oport = visibles(plan.oportunistas)
    with st.expander(f"Para la próxima visita (sin cita): se resuelven cuando el paciente acuda por otro motivo ({len(oport)})"):
        tabla([fila(r) for r in oport[:300]], "t_oport")
    if st.session_state.get("informe") is not None:
        with st.expander("Informe de carga de los datos: columnas reconocidas por el sistema"):
            st.text(st.session_state.informe.texto())

# ── Ficha ────────────────────────────────────────────────────────────────────────────────
elif vista == VISTAS[1]:
    # El orden del buscador se fija al empezar la jornada. Si cambiara al revisar a un paciente (porque sale de la
    # lista de la semana), el desplegable volvería al primero y se perdería la ficha que se está revisando.
    clave_orden = (st.session_state.clave, hoy, plan.capacidad["MED"], plan.capacidad["ENF"], mi_rol)
    if st.session_state.get("orden_ficha", {}).get("clave") != clave_orden:
        ids_semana = [r.id for r in semana]
        st.session_state.orden_ficha = {"clave": clave_orden,
                                        "ids": ids_semana + sorted(set(res_por_id) - set(ids_semana), key=lambda x: NHC[x])}
    orden = st.session_state.orden_ficha["ids"]
    if st.session_state.get("paciente") not in res_por_id:
        st.session_state.paciente = orden[0]
    elegido = st.selectbox(
        "Paciente (búsqueda por número de historia clínica o código)", orden, key="paciente",
        format_func=lambda pid: f"{NHC[pid]} · {pid} · P{res_por_id[pid].propuesta.prioridad} · {res_por_id[pid].riesgo.texto}")
    r, p = res_por_id[elegido], por_id[elegido]
    st.caption(f"N.º de historia clínica {NHC[elegido]} (sintético)")
    izq, der = st.columns(2, gap="large")

    with izq:
        st.markdown("#### Salida 2 · Grado de riesgo cardiovascular global")
        st.markdown(f"### {riesgo_txt(r)}")
        st.caption(f"Núcleo vigente: {r.cobertura.texto} de los exigibles para su perfil"
                   + ("" if "fge" in r.cobertura.estados else
                      " (el filtrado y la albuminuria solo se exigen con diabetes, hipertensión o enfermedad renal)"))
        for motivo in r.riesgo.motivos:
            st.caption("• " + re.sub(r"\[(?:GUÍA|MODELO) ([^\]]+)\]", r"(\1)", motivo).replace("[DISEÑO]", "(decisión del equipo)"))
        dx = [t for t, ok in (("diabetes tipo 2", p.dm2), ("hipertensión", p.hta), ("ERC codificada", p.erc_dx),
                              ("enfermedad CV", p.ecva)) if ok]
        st.caption(f"{p.edad} años · {'mujer' if p.sexo == 'M' else 'hombre'} · " + (", ".join(dx) or "sin diagnósticos del marco")
                   + (" · trata: " + ", ".join(k for k, m in p.meds.items() if m.activo) if any(m.activo for m in p.meds.values()) else ""))

        st.markdown("#### Núcleo (marcadores 1-12): se exige")
        filas_nucleo = []
        for m in (x for x in marcadores() if x["nivel"] == "nucleo"):
            if m["id"] in ("edad", "sexo"):
                valor, fecha = (f"{p.edad} años" if m["id"] == "edad" else p.sexo), "—"
            elif m["id"] == "tabaquismo":
                valor, fecha = ("—" if p.fumador is None else "fumador" if p.fumador else "no fumador"), "—"
            else:
                f, v = p.ultimo(m["id"])
                valor, fecha = (f"{n(v, DECIMALES.get(m['id'], 1))} {m.get('unidad') or ''}" if v is not None else "—"), (f.strftime("%d/%m/%Y") if f else "—")
            filas_nucleo.append({"N.º": m["n"], "Marcador": m["nombre"], "Último valor": valor, "Fecha": fecha,
                                 "Estado": simbolo_e(r.cobertura.estados.get(m["id"]))})
        tabla(filas_nucleo, "t_nucleo", 458, enlazar=False)

        st.markdown("#### Complementarios (13-23): afinan la valoración si están disponibles; su ausencia no genera actuaciones")
        presentes = set(r.cobertura.complementarios_presentes)
        filas_comp = []
        for m in (x for x in marcadores() if x["nivel"] == "complementario"):
            f, v = p.ultimo(m["id"])
            if m["id"] == "no_hdl" and p.ultimo("ct")[1] is not None and p.ultimo("hdl")[1] is not None:
                v = p.ultimo("ct")[1] - p.ultimo("hdl")[1]          # se deriva del núcleo
            filas_comp.append({"N.º": m["n"], "Marcador": m["nombre"],
                               "Valor": f"{n(v, DECIMALES.get(m['id'], 1))} {m.get('unidad') or ''}" if v is not None else ("registrado" if m["id"] in presentes else "—"),
                               "Estado": f"{SIM['E']['usa']} se usa" if m["id"] in presentes else f"{SIM['E']['no']} no cuenta"})
        tabla(filas_comp, "t_comp", 422, enlazar=False)
        fge = serie_fge(p)
        if len(fge) >= 2:
            st.markdown("#### Trayectoria del FGe")
            st.line_chart({"FGe (ml/min/1,73 m²)": {f.isoformat(): v for f, v in fge}}, height=220, color=SIM["graf"])
            if lector:
                st.table([{"Fecha": f.strftime("%d/%m/%Y"), "FGe (ml/min/1,73 m²)": n(v, 0)} for f, v in fge])

    with der:
        st.markdown("#### Salida 1 · Actuaciones propuestas y motivo")
        st.markdown(f"**{simbolo_p(r.propuesta.prioridad)}** · actuar antes del {antes_del(r.propuesta.plazo_dias)}"
                    if r.propuesta.prioridad else f"**{simbolo_p(0)}**")
        (st.error if r.propuesta.prioridad == 4 else st.warning if r.propuesta.prioridad == 3 else st.info)(r.propuesta.resumen)
        if not r.propuesta.items and r.propuesta.prioridad == 0:
            st.success("No hay actuaciones pendientes. El sistema volverá a revisar al paciente en la próxima revisión nocturna.")
        for k, item in enumerate(r.propuesta.items):
            with st.container(border=True):
                accion = "firma" if item.tipo == "PETICION" else "valida"
                st.markdown(f"**{item.titulo}** · {accion} {ROL[item.autoriza].lower()} · actuar antes del {antes_del(item.plazo_dias)}")
                st.markdown("\n".join(f"- {d}" for d in item.detalle))
                for o in item.opcionales:
                    st.checkbox(f"Añadir (opcional): {o}", key=f"opc-{elegido}-{k}-{o}")
                with st.expander("Justificación y fuentes"):
                    st.markdown("\n".join(f"- {m}" for m in item.motivos))
                    partes = [separar(f) for f in item.fuentes]
                    refs = list(dict.fromkeys(x for f, _ in partes for x in f.split("; ") if x != "Sin fuente publicada"))
                    st.caption("Fuentes: " + (" · ".join(refs) if refs else "sin fuente publicada"))
                    st.caption("Origen: " + " · ".join(dict.fromkeys(o for _, o in partes)))
                puede = mi_rol == item.autoriza
                if not puede:
                    st.caption(f"🔒 Lo {accion} {ROL[item.autoriza].lower()}. " +
                               ("Seleccione un perfil profesional en «Soy» para autorizar." if mi_rol is None else
                                "El perfil seleccionado puede consultar esta actuación, pero no autorizarla."))
                b1, b2 = st.columns([2, 3])
                if b1.button(item.boton, key=f"ok-{elegido}-{k}", type="primary", width="stretch", disabled=not puede):
                    st.session_state.eventos.append(bandeja.autorizar(p, item, hoy, ROL[item.autoriza]))
                    st.rerun()
                with b2.popover("Descartar con motivo", width="stretch", disabled=not puede):
                    motivo = st.radio("Motivo", bandeja.MOTIVOS_DESCARTE, key=f"motivo-{elegido}-{k}")
                    if st.button("Confirmar descarte", key=f"no-{elegido}-{k}"):
                        st.session_state.eventos.append(bandeja.descartar(p, item, hoy, ROL[item.autoriza], motivo))
                        st.rerun()
        if r.propuesta.en_curso:
            textos = perfiles_peticion()
            st.success("Ya solicitado (no se duplica): " + "; ".join(textos[x]["texto"] for x in r.propuesta.en_curso))
        if r.propuesta.silenciadas:
            st.caption("Propuestas descartadas o resueltas (no se vuelven a proponer durante 90 días): " + ", ".join(r.propuesta.silenciadas))
        for h in r.hallazgos_calidad:
            st.caption(f"Control de calidad · {h['codigo']}: {h['mensaje']}")
        if r.propuesta.no_evaluables:
            st.caption("Reglas no evaluables por falta de datos (el sistema lo indica y no realiza estimaciones): " + ", ".join(r.propuesta.no_evaluables))
        mios = [e for e in st.session_state.eventos if e.paciente == elegido]
        if mios:
            with st.expander(f"Registro de auditoría ({len(mios)})", expanded=True):
                tabla([{"Fecha": e.fecha.strftime("%d/%m/%Y"), "Acción": e.accion, "Qué": e.tipo, "Quién": e.profesional,
                        "Motivo": e.motivo or "", "Reglas": ", ".join(e.reglas)} for e in mios], "t_audit", enlazar=False)
        with st.expander("Información que recibiría la historia clínica (FHIR R4, borrador)"):
            st.json(bundle(r, hoy), expanded=False)

# ── Cupo ─────────────────────────────────────────────────────────────────────────────────
elif vista == VISTAS[2]:
    st.caption("Cupo sintético: describe el comportamiento del sistema y no predice la carga asistencial de un centro real.")
    color = SIM["graf"]
    c1, c2, c3 = st.columns(3)
    c1.markdown("**Prioridad**")
    c1.bar_chart(dict(sorted(Counter(f"P{x.propuesta.prioridad}" for x in resultados).items())), height=260, color=color)
    c2.markdown("**Grado de riesgo**")
    c2.bar_chart(dict(sorted(Counter(x.riesgo.texto for x in resultados).items())), height=260, color=color)
    c3.markdown("**Confianza del grado**")
    c3.bar_chart(dict(Counter(CONFIANZA[x.riesgo.confianza] for x in resultados)), height=260, color=color)
    c1, c2 = st.columns(2)
    c1.markdown("**Qué marcadores del núcleo faltan más**")
    c1.bar_chart(dict(Counter(b for x in resultados for b in x.cobertura.brechas).most_common(10)), height=280, color=color)
    c2.markdown("**Reglas que más se activan**")
    c2.bar_chart(dict(Counter(y.codigo for x in resultados for y in x.propuesta.reglas).most_common(12)), height=280, color=color)
    st.markdown("**Prioridad según el grado de riesgo** (número de pacientes)")
    cruce = Counter((x.riesgo.texto, x.propuesta.prioridad) for x in resultados)
    tabla([{"Grado": g, **{f"P{k}": cruce.get((g, k), 0) for k in (4, 3, 2, 1, 0)}}
           for g in sorted({x.riesgo.texto for x in resultados})], "t_cruce", enlazar=False)

# ── Validación y protocolo (documentos generados por el propio código) ───────────────────
elif vista == VISTAS[3]:
    ruta = RAIZ / "docs/VALIDACION.md"
    st.markdown(ruta.read_text(encoding="utf-8") if ruta.exists() else "El informe se genera con la orden `python -m cardioradar validar`.")
else:
    cual = st.radio("Documento", ["PROTOCOLO_ACTUACION.md", "MARCADORES.md", "PARAMETROS.md"], horizontal=True,
                   format_func=lambda x: {"PROTOCOLO_ACTUACION.md": "Protocolo de actuación", "MARCADORES.md": "Marcadores", "PARAMETROS.md": "Parámetros"}[x])
    ruta = RAIZ / "docs" / cual
    st.markdown(ruta.read_text(encoding="utf-8") if ruta.exists() else "Los documentos se generan con la orden `python -m cardioradar docs`.", unsafe_allow_html=True)
