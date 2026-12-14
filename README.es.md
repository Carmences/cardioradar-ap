# CardioRadar AP

[English](README.md) · **Español**

**Motor nocturno que revisa todo el cupo de Atención Primaria y deja preparado, para cada paciente con riesgo cardio-renal-metabólico, lo que hay que hacer: los profesionales de medicina y de enfermería solo autorizan.**

> No innovamos en predecir mejor el riesgo, que ya sabemos calcular. Innovamos en que ese riesgo se convierta en una acción hecha, para el paciente que hoy nadie ve.

Proyecto de equipo desarrollado en 48 horas por el **Grupo 46** durante el hackathon de Boehringer Ingelheim España (noviembre de 2026), Reto 1: «¿Cuántos pacientes en riesgo pasan desapercibidos cada día?». Sin afiliación con Boehringer Ingelheim ni respaldo de la compañía.

> [!WARNING]
> **Prototipo de hackathon. No es un producto sanitario ni sirve para uso clínico.** Todos los datos de este repositorio son sintéticos. La validación clínica (nivel 5, ver abajo) no se ha hecho.

![Bandeja de la semana](docs/img/bandeja.png)

## El problema clínico

En un cupo de Atención Primaria de unos 1.500 pacientes, muchas personas con riesgo cardiovascular, renal o metabólico no tienen seguimiento: un filtrado renal que cae año tras año sin dejar de parecer «aceptable», una albuminuria que nadie ha pedido a un paciente con diabetes o pacientes que llevan años sin acudir a consulta. Los datos ya están en la historia clínica, pero dispersos, y ningún profesional tiene tiempo de revisar 1.500 historias.

En nuestro cupo sintético calibrado (1.505 pacientes), por ejemplo, 88 de los 136 pacientes con diabetes no tenían albuminuria en el último año, aunque la guía la pide cada año.

## Qué hace

Cada noche, para cada paciente del cupo:

```mermaid
flowchart LR
    A[Historia clínica<br>23 marcadores] --> B[Control de calidad<br>dato imposible → cuarentena]
    B --> C[Cobertura del núcleo<br>marcadores 1-12]
    C --> D[Salida 2<br>grado de riesgo + confianza]
    D --> E[49 reglas de detección]
    E --> F[Salida 1<br>paquete de actuación]
    F --> G[Lista semanal<br>con tope de capacidad]
    G --> H{{El profesional<br>autoriza o descarta}}
    H -. el resultado llega a la historia .-> A
```

| | Qué responde | Ejemplo real del motor (`python -m cardioradar demo`) |
|---|---|---|
| **Salida 1 · Qué hacer y por qué** | Prioridad P0-P4, quién decide, en qué plazo y qué queda preparado para autorizar | «P3 · Medicina · 14 días. FGe 68 → 52 (−24 % en 6 meses). Queda preparado: revisión médica, petición de analítica (creatinina con FGe, cociente albúmina/creatinina, potasio), actualización de la historia.» |
| **Salida 2 · Grado de riesgo global** | G1-G4 según las guías ESC, con su confianza: confirmado, provisional o no clasificable | «G3 alto, confirmado. SCORE2-Diabetes = 12,4 %. Núcleo 12/12 vigente.» |

- **23 marcadores**, divididos en *núcleo* (1-12: edad, sexo, tabaquismo, presión arterial, IMC, LDL, HDL, HbA1c, creatinina/FGe, cociente albúmina/creatinina en orina, colesterol total, triglicéridos) y *complementarios* (13-23). Un marcador del núcleo que falta nunca se asume normal: la prueba se añade a la petición y el grado pasa a «provisional». Un complementario que falta no genera nada.
- **49 reglas**, cada una con su disparador, lo que deja preparado, quién la autoriza, cuándo se cierra y de qué guía sale ([docs/PROTOCOLO_ACTUACION.md](docs/PROTOCOLO_ACTUACION.md)). El sistema nunca prescribe: ante una oportunidad terapéutica prepara una ficha para el profesional de medicina.
- **Reparto entre medicina y enfermería**, con un tope semanal por profesional. Los casos de seguridad (síntoma de alarma, PA ≥180/110, potasio alto, hipoglucemias) entran siempre.

![Ficha de un paciente: Joan (DEMO-01)](docs/img/ficha_joan.png)

## Datos

- **Cupo sintético calibrado** (`data/`): 1.505 pacientes sintéticos generados para reproducir prevalencias españolas publicadas (IBERICAN, di@bet.es y otras; método y fuentes en [docs/fuentes_datos.md](docs/fuentes_datos.md)). Los nombres de los pacientes son inventados.
- **Cupo de ejemplo** (`data/ejemplo/`): 1.500 pacientes sintéticos que usan las pruebas automáticas.
- **Conjuntos públicos para la validación** (niveles 1 y 3): tres conjuntos de Kaggle que se descargan con `scripts/descargar_datos.sh`. **No se redistribuyen** en este repositorio y mantienen su propia licencia.

## Método

Reglas derivadas de guías clínicas, no un modelo predictivo:

- **Ecuaciones publicadas, sin lógica propia:** SCORE2, SCORE2-OP, SCORE2-Diabetes, CKD-EPI, clasificación KDIGO y Life's Essential 8.
- **El «qué» está en JSON y el «cuándo» en Python.** Un profesional de enfermería puede cambiar una prueba, un plazo o un texto en `src/cardioradar/config/` sin tocar código. Una prueba automática comprueba que cada regla del JSON tiene su función y al revés.
- **Ningún número sin fuente.** Cada uno de los 54 parámetros lleva su tipo (GUÍA, MODELO o DISEÑO) y su enlace. La documentación clínica se genera desde la configuración y la integración continua falla si no está al día.
- **Motor sin estado y determinista:** mismos datos, misma salida. Lo ya solicitado no se repite, lo descartado calla 90 días y la propuesta desaparece cuando llega el resultado.
- **Sin dependencias:** el motor usa solo la biblioteca estándar de Python. La interfaz usa Streamlit.
- **Interoperabilidad:** las propuestas se exportan como recursos FHIR R4 en borrador con códigos LOINC (estructura de referencia, no validada contra un servidor).

## Resultados: validación en cinco niveles

Un motor de reglas basado en guías no se valida como un modelo predictivo. El informe completo, con cifras reales, está en [docs/VALIDACION.md](docs/VALIDACION.md) y se regenera con una orden.

| Nivel | Contra qué | Resultado |
|---|---|---|
| 1. Verificación | Ejemplos publicados de SCORE2; 25.800 filas con la clasificación KDIGO etiquetada | 4/4 exactos; KDIGO 100 % de acuerdo (κ = 1,00) |
| 2. Propiedades del diseño | 8 invariantes, 18.470 comprobaciones sobre el cupo calibrado (1.505 pacientes) | 0 fallos |
| 3. Datos ajenos | Dos conjuntos públicos (7.000 filas; 1.750 pacientes con 4 visitas) | Exploratorio: AUC 0,63 del grado frente a la etiqueta de evento |
| 4. Sensibilidad | Cada decisión de diseño, movida una a una | Pasar la vigencia de 12 a 24 meses cambia la prioridad del 8,8 % |
| 5. Validación clínica | Panel de 30 casos, modo sombra, cohorte real | **No realizada.** Plan y umbrales en el informe |

64 pruebas automáticas se ejecutan en cada cambio con GitHub Actions.

## Limitaciones

- Los conjuntos públicos usados en la validación son **sintéticos**. Sirven para verificar el código y ensayar el protocolo, no como validación clínica.
- El cupo calibrado es sintético: sus cifras describen el comportamiento del motor, no la carga de un centro real.
- La escala P0-P4, las vigencias, el tope semanal y la detección de valores discordantes son decisiones de diseño (marcadas `DISEÑO`) pendientes de validar con clínicos.
- SCORE2-Diabetes está transcrito del material suplementario del artículo; no se ha contrastado con la calculadora oficial de la ESC.
- La exportación FHIR no se ha validado contra un servidor.
- Como producto sería software sanitario sujeto al Reglamento (UE) 2017/745 (evaluación preliminar: clase IIa, regla 11; ver [docs/regulacion_rgpd_mdr.md](docs/regulacion_rgpd_mdr.md)).

## Siguiente versión (no iniciada)

1. Validación clínica: panel de 30 casos a doble ciego con profesionales de medicina y enfermería.
2. Contrastar SCORE2-Diabetes con la calculadora oficial de la ESC.
3. Fijar con un equipo clínico la vigencia del dato y el tope semanal.
4. Validar la exportación FHIR contra un servidor de pruebas.

## Cómo ejecutarlo

Necesita Python 3.10 o posterior. Desde la carpeta del repositorio (PowerShell de Windows, macOS o Linux):

```bash
python -m pip install -r requirements.txt   # motor + app de Streamlit + pruebas
python -m cardioradar demo                  # tres casos de referencia por consola
python -m pytest -q                         # 64 pruebas automáticas
python -m streamlit run app/streamlit_app.py
```

La app se abre en el navegador con el cupo sintético calibrado. Para abrir directamente la ficha de un paciente: `http://localhost:8501/?paciente=DEMO-01`.

Validación completa (necesita `bash`; en Windows, Git Bash):

```bash
bash scripts/descargar_datos.sh             # descarga los conjuntos públicos en data/raw/
python -m cardioradar validar --pacientes data/pacientes.csv --seguimiento data/observaciones.csv
```

## Estructura del repositorio

```
├── app/              Interfaz en Streamlit: bandeja por perfil, ficha del paciente, validación
├── src/cardioradar/  Motor y su configuración clínica (config/*.json)
├── tests/            64 pruebas automáticas
├── scripts/          Descarga de los conjuntos públicos de validación
├── data/             Cupo sintético calibrado (1.505 pacientes), libro Excel y data/ejemplo/
├── docs/             Documentación clínica, técnica, de producto y regulatoria
└── presentaciones/   Diapositivas de los checkpoints 2 y 3
```

## Privacidad

- **Sin datos de pacientes reales.** Todo lo que hay en `data/` es sintético y los nombres son inventados.
- Los conjuntos públicos no se incluyen; `.gitignore` excluye `data/raw/`, `data/privado/` y `.streamlit/secrets.toml`.
- Sin claves de API, contraseñas ni credenciales en el repositorio.
- La evaluación regulatoria (RGPD, LOPDGDD, MDR, Reglamento de IA y Espacio Europeo de Datos de Salud) está en [docs/regulacion_rgpd_mdr.md](docs/regulacion_rgpd_mdr.md).

## Equipo

Proyecto de equipo del Grupo 46. Este repositorio es una copia, publicada con permiso del equipo, de nuestro repositorio original de equipo, que es privado.

- **Carmen Estades**: enfermería (validez clínica, flujo asistencial y regulación).
- **Eloi Rivas**: biotecnología (especificación del motor, evidencia y presentación).
- **Lucía Rodríguez**: ingeniería de datos (datos, motor e integración).
- Una cuarta integrante participó en la especificación inicial del motor antes de dejar el equipo.

**Mi parte (Carmen):** requisitos y criterio clínico (reglas, escalas de riesgo, flujo de medicina y enfermería, priorización); pruebas funcionales y revisión del prototipo (permisos por perfil, accesibilidad, contadores, textos); gestión del repositorio del equipo; documentación técnica y regulatoria; presentaciones ante el jurado. El reparto por componentes está en [docs/propuesta_valor.md](docs/propuesta_valor.md), apartado 9.

## Fuentes principales

SCORE2 y SCORE2-OP ([ESC 2021](https://academic.oup.com/eurheartj/article/42/34/3227/6358713)) · SCORE2-Diabetes y diabetes ([ESC 2023](https://academic.oup.com/eurheartj/article/44/39/4043/7238227)) · hipertensión ([ESC 2024](https://academic.oup.com/eurheartj/article/45/38/3912/7741010)) · lípidos ([ESC/EAS 2019](https://academic.oup.com/eurheartj/article/41/1/111/5556353)) · enfermedad renal crónica ([KDIGO 2024](https://kdigo.org/wp-content/uploads/2024/03/KDIGO-2024-CKD-Guideline.pdf)) · Lp(a) ([EAS 2022](https://eas-society.org/wp-content/uploads/2024/01/ehac361.pdf)) · diabetes ([ADA Standards of Care](https://professional.diabetes.org/standards-of-care)) · hábitos ([Life's Essential 8](https://www.ahajournals.org/doi/10.1161/CIR.0000000000001078)). Parámetro a parámetro, en [docs/PARAMETROS.md](docs/PARAMETROS.md).

## Licencia

© 2026 equipo de CardioRadar AP (Grupo 46). **Todos los derechos reservados.** No se concede licencia para usar, copiar, modificar ni distribuir este código ni su documentación. Se puede ver el repositorio y hacer un *fork* en GitHub en los términos que permiten las condiciones de uso de GitHub. Los conjuntos públicos que descarga `scripts/descargar_datos.sh` mantienen su propia licencia.
