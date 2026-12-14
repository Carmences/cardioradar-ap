# CardioRadar AP · Flujo asistencial

Cómo se integra CardioRadar AP en el trabajo diario de un equipo de Atención Primaria: quién hace qué, cuándo y con qué herramienta. El principio que guía el flujo es que **el sistema revisa y prepara, y los profesionales deciden**.

## 1. Quién participa

| Perfil | Papel en el flujo | Qué puede validar | Qué no hace |
|---|---|---|---|
| **Profesional de medicina de familia** | Decide: confirma diagnósticos, ajusta tratamientos y firma peticiones e interconsultas | Revisión médica, petición de analítica, interconsulta y registro de diagnósticos en la historia | — |
| **Profesional de enfermería** | Capta, completa, explica y acompaña: cita al paciente, hace la toma protocolizada y la entrevista de hábitos, educa y hace el seguimiento | Consulta de enfermería, verificación de un dato dudoso y registro de datos (no de diagnósticos) | No firma peticiones de pruebas ni decide tratamientos |
| **Personal administrativo** | Tramita lo ya validado: citas y extracciones | — | No ve el contenido clínico de las propuestas |
| **CardioRadar AP** | Revisa el cupo cada noche, gradúa el riesgo, detecta lo pendiente y prepara las actuaciones | — | No diagnostica, no prescribe y no envía nada sin validación |

> Quién puede validar cada tipo de actuación se define en la configuración (`config/protocolo.json`), de modo que cada servicio de salud lo ajusta a sus propios protocolos.
>
> **En la aplicación, cada perfil solo puede autorizar lo que le corresponde.** El profesional de enfermería ve las actuaciones de medicina del paciente, pero sus botones aparecen bloqueados, y al revés. Si en un paciente deciden los dos perfiles, aparece en ambas bandejas y la columna «Decide» muestra «Medicina y enfermería».

## 2. El ciclo de un día

```mermaid
flowchart TD
    N["🌙 Noche: el motor revisa todo el cupo<br>(también a quien no tiene cita)"] --> B["☀️ Mañana: bandeja de la semana<br>por perfil, con tope de capacidad"]
    B --> M["Medicina: revisa la ficha<br>y firma, modifica o descarta"]
    B --> E["Enfermería: cita, toma de PA,<br>entrevista, verifica datos"]
    M -->|firma petición o cita| A["Administración: cita<br>la extracción o la consulta"]
    E --> A
    A --> R["Llega el resultado a la historia"]
    R -->|la noche siguiente| N
```

| Momento | Qué ocurre | Quién |
|---|---|---|
| **Noche** | El motor lee la historia de todo el cupo, controla la calidad de los datos, calcula el grado de riesgo (G1–G4), evalúa las 49 reglas y agrupa lo que haya que hacer en un **único paquete por paciente** | CardioRadar AP |
| **Inicio de la jornada (unos 10 minutos)** | Cada profesional abre la pestaña de CardioRadar AP en la historia y ve **su bandeja**: los casos que decide su perfil, primero los de seguridad y después los de la semana, ordenados por prioridad y riesgo. Al seleccionar un paciente se abre su ficha; también se le puede buscar por número de historia | Medicina y enfermería |
| **Durante la jornada** | Valida, modifica o descarta las propuestas. Cada validación genera la tarea siguiente: una petición firmada pasa a administración para citar la extracción | Medicina, enfermería y administración |
| **En consulta** | Al abrir la historia de un paciente que tiene propuestas pendientes, la pestaña las muestra: se resuelven en esa misma visita (**oportunistas**) | Quien atienda al paciente |
| **Llegada de resultados** | Esa noche el motor vuelve a evaluar: si el dato pedido ya está, la propuesta desaparece sola o da paso a la siguiente | CardioRadar AP |

## 3. Prioridades y plazos

| Prioridad | Significado | Actuar en un máximo de | Ejemplo |
|---|---|---|---|
| **P4 · Seguridad** | Revisión médica preferente. **Entra siempre**, aunque se supere el tope semanal | 2 días laborables | Síntoma de alarma en la entrevista, PA ≥180/110, potasio alto, hipoglucemias |
| **P3 · Preferente** | Hay que actuar pronto: decisión clínica o control atrasado en un paciente de riesgo alto | 14 días | FGe que cae más del 20 %, diabetes con ERC sin iSGLT2, PA fuera de objetivo sin control desde hace meses |
| **P2 · Programada** | Faltan datos, hay que confirmar un valor o hacer un control | 30 días | Analítica de más de 12 meses, primera albuminuria alterada |
| **P1 · Oportunista** | Se resuelve en la próxima visita del paciente, sin cita propia | Próxima visita | Consejo breve sobre hábitos |
| **P0** | Sin acción | — | Paciente al día y en objetivos |

**Prioridad y grado de riesgo son dos cosas distintas.** El grado (G1–G4) mide el riesgo cardiovascular a 10 años. La prioridad mide la urgencia de actuar. Un paciente de riesgo bajo puede necesitar actuar ya (por ejemplo, por una caída rápida del filtrado o una sospecha de insuficiencia cardíaca), y uno de riesgo alto bien controlado puede no tener nada pendiente. El grado sí influye en la prioridad de tres maneras:

- **Suelo por grado:** con riesgo muy alto (G4), nada pendiente baja de P2. Es configurable por grado (`suelo_prioridad_por_grado`).
- **Controles atrasados:** el mismo retraso en un control da más prioridad con riesgo alto (G3–G4) que con riesgo bajo.
- **Orden de la bandeja:** a igual prioridad, primero el de mayor riesgo y después el que más lleva esperando.

La fecha «Actuar antes del» de la bandeja se cuenta desde la revisión de esa noche.

Los umbrales clínicos proceden de guías (KDIGO 2024, ESC 2021–2024, ADA). **Los plazos son decisiones de diseño** pendientes de validar con los equipos.

## 4. Qué hace cada profesional con cada actuación

| Actuación preparada | Botón | Quién valida | Qué pasa después |
|---|---|---|---|
| **Revisión médica**: ficha con motivos, valores y opción a valorar según la guía | «Revisado: decidir» | Medicina | El profesional de medicina acepta, modifica o descarta con motivo. **El sistema nunca prescribe** |
| **Petición de analítica**: un único volante con todas las pruebas que faltan y sus códigos LOINC | «Autorizar petición» | **Medicina firma**; enfermería la revisa y cita la extracción | Administración cita la extracción |
| **Consulta de enfermería**: una sola visita que agrupa todas las tareas presenciales (PA protocolizada, peso y talla, ECG, entrevista de hábitos y consejo) | «Autorizar cita» | Enfermería | Administración cita la consulta |
| **Actualización de la historia**: texto propuesto para la lista de problemas | «Registrar en la historia» | Medicina si es un diagnóstico; enfermería si es un dato | Queda registrado con autor y fecha |
| **Interconsulta**: borrador con la serie de valores y el tratamiento | «Enviar interconsulta» | Medicina | Se envía el borrador ya redactado |
| **Verificación de dato**: un valor incoherente sale del cálculo | «Dato verificado» | Enfermería | El dato corregido vuelve a entrar en el cálculo |

**Firma en bloque:** medicina puede firmar a la vez todas las peticiones de analítica preparadas de la semana, por ejemplo las que solo completan datos que faltan, después de revisarlas.

## 5. Reglas que protegen la carga de trabajo

- **Un paciente, un paquete:** todas las reglas activas de un paciente se juntan en, como mucho, una actuación de cada tipo: un volante, una cita de enfermería y una revisión médica.
- **Tope semanal por perfil:** el equipo fija cuántos casos caben por semana para cada profesional (por ejemplo, 15 de medicina y 25 de enfermería). Lo que no cabe queda **ordenado en una lista** y sube puestos con el tiempo de espera.
- **No se duplica:** lo que ya está pedido aparece como «en curso» y no se vuelve a pedir.
- **El descarte se respeta:** al descartar se elige un motivo (*ya está hecho o previsto · no procede en este paciente · el paciente lo rechaza · contraindicación o intolerancia · dato erróneo*). La propuesta no vuelve hasta pasados 90 días, salvo que llegue un dato nuevo. Una intolerancia registrada la silencia de forma permanente.
- **Sin datos vigentes no hay tratamiento:** con datos de más de 12 meses, lo primero que se propone es actualizar la analítica.

## 6. Recorridos de los casos de demostración

| Caso | Qué detecta el motor | Recorrido |
|---|---|---|
| **Joan**, 61 años, diabetes tipo 2 | FGe 68 → 52 (−24 % en 8 meses), progresión rápida, ERC sin codificar y sin iSGLT2 | **Medicina** (P3, 14 días): revisa la ficha y decide sobre el iSGLT2 → firma la petición (creatinina, albuminuria y potasio) → registra «ERC G3a A2» → **enfermería** lo cita para la extracción y para consejo |
| **María**, 52 años, fumadora | Grado G3 provisional con datos de 16 meses: posible estatina, pero con datos antiguos | **Enfermería** (P2, 30 días): consulta para PA, consejo antitabaco y entrevista → **medicina** firma la analítica → con los datos nuevos, el motor propone (o no) la estatina |
| **Pilar**, 47 años | 4 años sin analítica ni visita; malos hábitos en la entrevista | **Captación activa por enfermería** (P2): llamada y cita → entrevista y consejo → **medicina** firma el volante completo |
| **Rosa**, 66 años, diabetes e HTA | Albuminuria confirmada y FGe 53 sin diagnóstico ni tratamiento protector | **Medicina** (P3): valora iSGLT2 e IECA/ARA-II y registra el diagnóstico |
| **Teresa**, 71 años, ERC | IECA iniciado hace 5 semanas sin control analítico posterior | **Medicina** (P2): firma el control de creatinina y potasio → **enfermería** cita la extracción |

## 7. Accesibilidad

La interfaz incluye un panel de accesibilidad para profesionales con problemas de visión:

- **Colores de la pantalla:** cambian toda la interfaz (fondo, recuadros, tablas, gráficos y botones). Hay temas claro, oscuro, sepia, crema, azul, verde, rosa, gris y alto contraste negro y amarillo, y un color de fondo **personalizado**: el texto se pone negro o blanco según el contraste con el fondo elegido.
- **Visión del color:** paletas alternativas para daltonismo rojo-verde (protanopia, deuteranopia) y azul-amarillo (tritanopia), y un modo sin color, solo con símbolos y texto. El color nunca es la única señal: cada prioridad y cada estado llevan siempre su texto.
- **Tamaño del texto:** normal, grande o muy grande.
- **Bordes y texto reforzados:** contraste máximo del texto, bordes gruesos y foco del teclado bien visible.
- **Tablas para lector de pantalla:** muestra las tablas como texto, que NVDA, JAWS o VoiceOver leen celda a celda.

Pendiente: una auditoría con las pautas WCAG 2.2 (nivel AA) y pruebas con usuarios con baja visión.

## 8. Contadores de la bandeja

Cada profesional elige qué contadores ve en la parte superior de su bandeja (⚙️ Elegir contadores). Cada uno explica qué cuenta al pasar el ratón por ❔:

| Contador | Qué cuenta |
|---|---|
| **Medicina · revisados esta semana** | Empieza en 0 y sube a medida que el profesional de medicina autoriza o descarta algo en sus pacientes de la semana (por ejemplo, 12/60). El total se fija al empezar la jornada |
| **Enfermería · revisados esta semana** | Lo mismo para enfermería |
| **Seguridad (P4) revisados** | Casos de seguridad de la semana ya atendidos |
| **En espera para próximas semanas** | Pacientes con algo pendiente que no caben en el tope de esta semana; quedan ordenados y entran en las siguientes |
| **Para la próxima visita (sin cita)** | Pacientes con actuaciones oportunistas: no generan cita y se resuelven cuando el paciente acuda por otro motivo |
| **Actuaciones pendientes del perfil** · **Actuaciones registradas por el perfil** | Actuaciones pendientes y actuaciones ya registradas por el perfil seleccionado |

Además, una barra muestra el avance del perfil elegido en «Soy».

## 9. Encaje en la historia clínica

- **Integración:** una pestaña más dentro de la historia clínica de Atención Primaria, sin otra aplicación ni otras credenciales. El intercambio de datos se hace con HL7 FHIR y códigos LOINC.
- **Sin introducción manual de datos:** usa lo que ya está registrado. La entrevista de hábitos (Life's Essential 8) forma parte de la valoración habitual de enfermería.
- **Registro:** cada validación, modificación o descarte queda registrado con autor, fecha y motivo. Sirve para auditar y para los indicadores.

## 10. Indicadores para un piloto

Son indicadores de proceso, medibles en pocos meses:

1. Porcentaje de pacientes con diabetes o hipertensión con albuminuria en el último año.
2. Porcentaje de valores alterados repetidos para confirmarlos en el plazo que marca la guía.
3. Porcentaje de pacientes con criterio analítico de ERC que la tienen registrada como diagnóstico.
4. Porcentaje de pacientes con indicación según guía que reciben iSGLT2, IECA/ARA-II o estatina.
5. Porcentaje de propuestas aceptadas, modificadas y descartadas, y sus motivos.
6. Minutos diarios dedicados a la bandeja y número de pacientes sin contacto reciente captados.

## 11. Pendiente de validar con profesionales

- Los plazos de cada prioridad y el tope semanal por perfil.
- Qué actuaciones puede validar enfermería según el protocolo de cada servicio de salud.
- La vigencia de los datos (12 meses), que es la decisión de diseño que más cambia la carga ([VALIDACION.md](VALIDACION.md), nivel 4).
- La comprensión de la ficha y de la bandeja: panel de 30 casos a doble ciego y prueba de usabilidad con profesionales de medicina y enfermería.
