# Protocolo de actuación

Generado desde `config/protocolo.json`. No editar a mano.

Cada regla dice qué la dispara, qué deja preparado el sistema, quién lo autoriza y cuándo se da por cerrada. El sistema nunca prescribe ni cita por su cuenta: prepara, y un profesional sanitario autoriza.

## Principios

- **El sistema prepara; un profesional sanitario autoriza.** Ninguna petición, cita, interconsulta o cambio en la historia sale sin que alguien pulse el botón. El motor nunca prescribe: ante una oportunidad terapéutica deja la ficha preparada y decide el profesional de medicina.
- **Un paciente, un paquete.** Todas las reglas activas de un paciente se funden en, como mucho, una actuación de cada tipo: una sola petición con todas las pruebas, una sola cita de enfermería con todas las tareas, una sola revisión médica.
- **No se duplica.** Una prueba ya solicitada no se vuelve a pedir: aparece como «en curso». Una prueba que tiene fecha mínima (por ejemplo, repetir a los 90 días) se pide con esa fecha.
- **Bucle cerrado sin estado.** El motor vuelve a evaluar a todo el cupo cada noche. Cuando llega el resultado, la regla que lo pidió deja de cumplirse y la propuesta desaparece sola, o da paso a la siguiente.
- **El descarte se respeta.** Si el profesional sanitario descarta una propuesta, la regla calla 90 días. Las reglas basadas en una medida vuelven antes si llega una medida nueva; las basadas en el estado del paciente (tratamiento, historia, hábitos) esperan los 90 días. Una intolerancia registrada calla la regla para siempre.
- **Sin dato vigente no hay propuesta de tratamiento.** Las oportunidades terapéuticas solo se proponen con datos de menos de 12 meses. Con datos antiguos, lo que se prepara es la analítica para actualizarlos.
- **Un marcador complementario ausente no genera actuaciones.** Los marcadores 13-23 nunca generan una petición obligatoria. Solo se sugieren como opcionales dentro de una petición que ya iba a hacerse.

## Escala de prioridad

| Prioridad | Significado |
|---|---|
| P4 | Seguridad: actuar en un máximo de 2 días laborables |
| P3 | Preferente: actuar en un máximo de 14 días |
| P2 | Programada: actuar en un máximo de 30 días |
| P1 | Oportunista: en la próxima visita del paciente, sin cita propia |
| P0 | Sin acción |

## Tipos de actuación

| Actuación | Botón | Autoriza | Qué pasa después |
|---|---|---|---|
| Petición de analítica | Autorizar petición | Medicina (enfermería la revisa y cita la extracción) | Administración cita la extracción. Al llegar el resultado, el motor lo lee esa noche. |
| Consulta de enfermería | Autorizar cita | Enfermería | Administración cita. Una sola visita agrupa todas las tareas presenciales del paciente. |
| Revisión médica | Revisado: decidir | Medicina | El profesional de medicina acepta, modifica o descarta con motivo. El sistema nunca prescribe. |
| Actualización de la historia | Registrar en la historia | Medicina si es un diagnóstico; enfermería si es un dato | El cambio queda registrado con autor y fecha. |
| Interconsulta | Enviar interconsulta | Medicina | Se envía el borrador ya redactado. |
| Verificación de dato | Dato verificado | Enfermería | El dato corregido vuelve a entrar en el cálculo. |

## Reglas


### Seguridad

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| S1 | Síntoma de alarma declarado en la entrevista: … | P4 | **Revisión médica**. Valoración clínica preferente. Nota preparada con el síntoma, la fecha de la entrevista y los últimos valores. Si el síntoma es actual, se sigue el circuito de urgencias del centro. | Medicina | El profesional de medicina registra la valoración. | Sin fuente publicada | Decisión del equipo, pendiente de validar (seguridad) |
| S2 | PA … (>=180/110) | según caso | **Revisión médica**. Valoración preferente de PA muy elevada.<br>**Consulta de enfermería**: Toma de PA protocolizada (3 lecturas, media de las 2 últimas). Repetir la toma de PA antes de la valoración. | Medicina | Nueva PA registrada y valoración médica. | ESC 2024 | Guía clínica |
| S3a | Potasio … mmol/L con IECA/ARA-II o antialdosterónico | según caso | **Revisión médica**. Revisar el tratamiento que retiene potasio.<br>**Petición de analítica**: Potasio sérico, Creatinina sérica con FGe (CKD-EPI). Repetir para confirmar | Medicina | Potasio de control posterior. | ESC IC 2021 | Guía clínica |
| S3b | FGe … tras iniciar IECA/ARA-II | P4 | **Revisión médica**. Descenso mayor del 30 % tras el inicio: revisar dosis, volemia y fármacos concomitantes.<br>**Petición de analítica**: Creatinina sérica con FGe (CKD-EPI), Potasio sérico. Repetir para confirmar | Medicina | FGe de control posterior. | KDIGO 2024 PP 2.1.4 | Guía clínica |
| S3c | Hipoglucemias declaradas con insulina o sulfonilurea | P4 | **Revisión médica**. Revisar pauta hipoglucemiante y objetivo individual de HbA1c. | Medicina | El profesional de medicina registra la revisión. | ADA Standards | Guía clínica |

### Cambio reciente

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| R1 | FGe … | según caso | **Revisión médica**. Descenso mayor que la variabilidad esperada: buscar causa (fármacos, AINE, deshidratación, obstrucción).<br>**Petición de analítica**: Creatinina sérica con FGe (CKD-EPI), Cociente albúmina/creatinina en orina (muestra aislada, primera de la mañana), Potasio sérico. Confirmar el descenso | Medicina | Nuevo FGe que confirme o descarte el descenso. | KDIGO 2024 PP 2.1.3 | Guía clínica + decisión del equipo, pendiente de validar (P4 si ocurre en <90 días) |
| R2 | UACR duplicada: … | P3 | **Revisión médica**. Albuminuria en aumento: revisar control de PA, glucemia y tratamiento nefroprotector.<br>**Petición de analítica**: Cociente albúmina/creatinina en orina (muestra aislada, primera de la mañana). Confirmar en una segunda muestra | Medicina | Nueva UACR. | KDIGO 2024 | Guía clínica |
| R3 | FGe …: por debajo de 30 por primera vez | P3 | **Interconsulta**. Borrador de interconsulta a Nefrología con la serie de FGe, UACR, PA y tratamiento.<br>**Petición de analítica**: Creatinina sérica con FGe (CKD-EPI), Cociente albúmina/creatinina en orina (muestra aislada, primera de la mañana), Potasio sérico | Medicina | Interconsulta enviada o descartada con motivo. | KDIGO 2024: criterios de derivación | Guía clínica |

### Trayectoria

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| R4 | Descenso sostenido del FGe: … | P3 | **Revisión médica**. Progresión rápida (más de 5 ml/min/1,73 m² al año) sin ningún valor crítico aislado: revisar nefroprotección. | Medicina | El profesional de medicina registra la revisión; la regla calla hasta un dato nuevo. | KDIGO 2012 (>5/año) | Guía clínica + decisión del equipo, pendiente de validar (criterios de robustez) |
| R5 | La tendencia del FGe cruzaría 60 en menos de 24 meses (…) | P2 | **Petición de analítica**: Creatinina sérica con FGe (CKD-EPI), Cociente albúmina/creatinina en orina (muestra aislada, primera de la mañana). Adelantar el control a 6 meses | Enfermería | Nuevo FGe. | Sin fuente publicada | Decisión del equipo, pendiente de validar (proyección lineal) |

### Oportunidad terapéutica

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| T1 | Diabetes tipo 2 con ERC y sin iSGLT2 | P3 | **Revisión médica**. Valorar iniciar iSGLT2. Ficha preparada: FGe {fge}, UACR {uacr}, sin intolerancia registrada. | Medicina | Fármaco iniciado o descarte con motivo. | KDIGO 2024 rec. 3.7.1 | Guía clínica |
| T2 | ERC con UACR >=200 mg/g y sin iSGLT2 | P3 | **Revisión médica**. Valorar iniciar iSGLT2. Ficha preparada: FGe {fge}, UACR {uacr}. | Medicina | Fármaco iniciado o descarte con motivo. | KDIGO 2024 rec. 3.7.1 | Guía clínica |
| T3 | Albuminuria sin IECA/ARA-II | P3 | **Revisión médica**. Valorar iniciar IECA o ARA-II. Si se acepta, el sistema deja preparada la petición de creatinina y potasio a las 2-4 semanas. | Medicina | Fármaco iniciado o descarte con motivo. | KDIGO 2024 cap. 3 | Guía clínica |
| T4 | Riesgo grado confirmado, indicador y sin estatina | P3 | **Revisión médica**. Valorar iniciar estatina. Si se acepta, el sistema deja preparado el perfil lipídico a las 8 semanas. | Medicina | Fármaco iniciado o descarte con motivo. | ESC/EAS 2019 | Guía clínica |
| H1 | Riesgo grado confirmado con PAS … en tratamiento | P3 | **Revisión médica**. PA no controlada en paciente de riesgo alto: revisar adherencia e intensificar.<br>**Consulta de enfermería**: AMPA 7 días (2 tomas mañana y noche; se descarta el primer día). AMPA para confirmar fuera de consulta. | Medicina | PA en objetivo o cambio de tratamiento registrado. | ESC 2024 | Guía clínica |

### Dato desactualizado

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| T0 | Posible indicación de tratamiento (…) con datos de más de 12 meses | P2 | **Petición de analítica**: las pruebas que falten. Actualizar antes de decidir tratamiento<br>**Consulta de enfermería**: las pruebas que falten. Completar en consulta de enfermería. | Enfermería | Analítica nueva: el motor recalcula el grado y, si se confirma, propone la revisión a medicina. | Sin fuente publicada | Decisión del equipo, pendiente de validar (no tratar con datos antiguos) |

### Complementario presente

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| X-NT | NT-proBNP … pg/mL (>=125) | P3 | **Revisión médica**. Valorar sospecha de insuficiencia cardiaca (ecocardiograma según criterio clínico). | Medicina | El profesional de medicina registra la valoración. | ESC IC 2021 | Guía clínica |

### Confirmación

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| C1 | PA … sin diagnóstico de hipertensión | P2 | **Consulta de enfermería**: AMPA 7 días (2 tomas mañana y noche; se descarta el primer día). Confirmar fuera de consulta: entregar AMPA e instrucciones; cita de lectura de resultados. | Enfermería | Media de AMPA registrada (>=135/85 confirma). | ESC 2024 | Guía clínica |
| C2 | …: primera determinación alterada | P2 | **Petición de analítica**: las pruebas que falten. Repetir a partir de {no_antes} (3 meses después de la primera) | Enfermería | Segunda determinación separada al menos 90 días. | KDIGO 2024: cronicidad | Guía clínica |
| C3 | HbA1c … % sin diagnóstico de diabetes | P2 | **Petición de analítica**: HbA1c. Segunda determinación para confirmar | Enfermería | Segunda HbA1c: si es >=6,5 %, el motor propone registrar el diagnóstico. | ADA Standards: dos resultados | Guía clínica |
| C4 | Glucosa en ayunas … mg/dL sin HbA1c reciente | P2 | **Petición de analítica**: HbA1c | Enfermería | HbA1c registrada. | ADA Standards | Guía clínica |

### Parámetro irregular

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| C5 | Valor discordante con la trayectoria del paciente: … | P2 | **Petición de analítica**: las pruebas que falten. Repetir antes de actuar<br>**Consulta de enfermería**: las pruebas que falten. Repetir la medida en condiciones estandarizadas y revisar adherencia y cambios recientes. | Enfermería | Segunda medida: si se confirma, entra la regla clínica correspondiente; si no, el valor queda como aislado. | Sin fuente publicada | Decisión del equipo, pendiente de validar (comparación con la mediana propia (config/parametros.json: discordancia)) |

### Fuera de objetivo

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| K1 | Fuera de objetivo: … | P2 | **Revisión médica**. Revisar e intensificar según objetivo individual. | Medicina | Valor en objetivo o cambio de tratamiento registrado. | ESC 2024; ADA; ESC/EAS | Guía clínica |
| K1a | Fuera de objetivo con baja adherencia declarada: … | P2 | **Consulta de enfermería**. Revisar adherencia y barreras antes de intensificar el tratamiento. | Enfermería | Adherencia reevaluada. | Sin fuente publicada | Decisión del equipo, pendiente de validar (adherencia antes de intensificar) |

### Cambio de medicación

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| K2 | … sin control analítico posterior | P2 | **Petición de analítica**: Creatinina sérica con FGe (CKD-EPI), Potasio sérico<br>**Consulta de enfermería**: Toma de PA protocolizada (3 lecturas, media de las 2 últimas) | Enfermería | Creatinina y potasio posteriores al inicio. | KDIGO 2024 (2-4 semanas) | Guía clínica |
| K6 | Estatina iniciada hace … días sin perfil lipídico posterior | P2 | **Petición de analítica**: Perfil lipídico (colesterol total, HDL, LDL, triglicéridos) | Enfermería | Perfil lipídico posterior al inicio. | ESC/EAS 2019 (8 ± 4 semanas) | Guía clínica |

### Seguimiento

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| K3 | PAS tratada … (130-139) | P1 | **Revisión médica**. Optimizar hacia 120-129 si se tolera. | Medicina | PA en objetivo. | ESC 2024 | Guía clínica |
| K4 | Prediabetes (HbA1c … %) | P1 | **Consulta de enfermería**. Consejo de estilo de vida y control anual de HbA1c. | Enfermería | HbA1c anual. | ADA Standards | Guía clínica |

### Trayectoria

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| K5 | HbA1c en ascenso: … | P1 | **Consulta de enfermería**. Consejo de estilo de vida; adelantar el control de HbA1c a 6 meses. | Enfermería | Nueva HbA1c. | Sin fuente publicada | Decisión del equipo, pendiente de validar |

### Estilo de vida

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| E0 | Entrevista de hábitos pendiente | P1 | **Consulta de enfermería**: Entrevista de hábitos de 5 minutos (actividad, tabaco, sueño, dieta MEDAS-14, síntomas, adherencia). El formulario llega precargado con lo que ya consta en la historia. | Enfermería | Entrevista registrada. | LE8 | Modelo validado |
| E1 | Fumador activo | según caso | **Consulta de enfermería**. Consejo breve y oferta de deshabituación. | Enfermería | Intervención registrada. | ESC 2021 | Guía clínica |
| E2 | LE8-conductas …/100 (bajo) | según caso | **Consulta de enfermería**. Intervención estructurada de estilo de vida. | Enfermería | Intervención registrada. | LE8 | Modelo validado |
| E3 | LE8-conductas …/100 (moderado) | P1 | **Consulta de enfermería**. Consejo breve de estilo de vida. | Enfermería | Consejo registrado. | LE8 | Modelo validado |

### Núcleo ausente o caducado

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| D1 | Núcleo por completar: … | según caso | **Petición de analítica**: las pruebas que falten<br>**Consulta de enfermería**: las pruebas que falten. Completar en consulta de enfermería. | Enfermería | Dato registrado: el motor recalcula esa misma noche. | ESC 2021 ap. 3.2: captación activa con diagnóstico o factor de riesgo; oportunista en el resto | Guía clínica + decisión del equipo, pendiente de validar (núcleo exigible por perfil) |

### Incoherencia de datos

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| Q1 | Valor fuera del rango plausible: … | P2 | **Verificación de dato**. El valor se excluye del cálculo. Confirmar si es un error de registro y corregir o repetir. | Enfermería | Dato corregido o repetido. | Sin fuente publicada | Decisión del equipo, pendiente de validar (rangos en config/marcadores.json) |
| Q2 | PA incoherente: … | P2 | **Verificación de dato**. La toma se excluye del cálculo.<br>**Consulta de enfermería**: Toma de PA protocolizada (3 lecturas, media de las 2 últimas). Repetir la toma de PA. | Enfermería | Nueva toma válida. | Sin fuente publicada | Decisión del equipo, pendiente de validar |
| Q3 | Perfil lipídico incoherente: … | P2 | **Verificación de dato**. El perfil se excluye del cálculo.<br>**Petición de analítica**: Perfil lipídico (colesterol total, HDL, LDL, triglicéridos). Repetir | Enfermería | Perfil lipídico válido. | Sin fuente publicada | Decisión del equipo, pendiente de validar |
| Q4 | FGe informado y creatinina no coinciden: … | P1 | **Verificación de dato**. Comprobar la ecuación del laboratorio o el valor registrado. Se mantiene el FGe informado. | Enfermería | Dato verificado. | Sin fuente publicada | Decisión del equipo, pendiente de validar (tolerancia 20 %) |

### Historia sin actualizar

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| Q5a | Cumple criterios de ERC … y no consta el diagnóstico | P2 | **Actualización de la historia**. Añadir a la lista de problemas: enfermedad renal crónica {detalle} (dos determinaciones separadas más de 90 días). | Medicina | Diagnóstico registrado o descartado con motivo. | KDIGO 2024: definición de ERC | Guía clínica |
| Q5b | Dos HbA1c >=6,5 % (…) y no consta diabetes | P2 | **Actualización de la historia**. Añadir a la lista de problemas: diabetes mellitus tipo 2, a confirmar por el profesional de medicina. | Medicina | Diagnóstico registrado o descartado con motivo. | ADA Standards | Guía clínica |

### Incoherencia de datos

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| Q6 | Tabaquismo contradictorio entre la ficha y la entrevista | P1 | **Actualización de la historia**. Actualizar el consumo de tabaco con el dato de la entrevista más reciente. | Enfermería | Ficha actualizada. | Sin fuente publicada | Decisión del equipo, pendiente de validar |

### Historia sin actualizar

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| M1 | Hipertensión sin ECG registrado | P1 | **Consulta de enfermería**: ECG de 12 derivaciones | Enfermería | ECG registrado. | ESC 2024 | Guía clínica |
| M2 | Diabetes sin edad al diagnóstico | P1 | **Actualización de la historia**. Registrar el año de diagnóstico. Hasta entonces el riesgo SCORE2-Diabetes se muestra como cota mínima. | Enfermería | Año de diagnóstico registrado. | SCORE2-Diabetes | Modelo validado |

### Seguimiento atrasado

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| V-HbA1c | HbA1c sin control desde hace … | según caso | **Petición de analítica**: HbA1c | Enfermería | Nueva HbA1c. | ADA (3-6 meses) | Guía clínica + decisión del equipo, pendiente de validar (matriz) |
| V-RENAL | FGe y UACR sin control desde hace … | según caso | **Petición de analítica**: Creatinina sérica con FGe (CKD-EPI), Cociente albúmina/creatinina en orina (muestra aislada, primera de la mañana) | Enfermería | Nuevo par renal. | KDIGO 2024 fig. 13 | Guía clínica + decisión del equipo, pendiente de validar (matriz) |
| V-PA | PA fuera de objetivo sin control desde hace … | según caso | **Consulta de enfermería**: Toma de PA protocolizada (3 lecturas, media de las 2 últimas) | Enfermería | Nueva PA. | ESC 2024 (1-3 meses hasta el control) | Guía clínica + decisión del equipo, pendiente de validar (matriz) |

### Complementario opcional

| Código | Disparador | P | Qué deja preparado | Responsable | Cierre | Fuente | Origen |
|---|---|---|---|---|---|---|---|
| X1 | Lp(a) nunca determinada | P0 (opcional) | **Petición de analítica**: Lp(a) (una determinación en la vida) | Medicina | Lp(a) registrada (no se repite). | EAS 2022: una vez en la vida | Guía clínica |
| X2 | FGe 45-59 sin albuminuria: confirmar con cistatina C | P0 (opcional) | **Petición de analítica**: Cistatina C con FGe creatinina-cistatina | Medicina | FGe creatinina-cistatina registrado. | KDIGO 2012 rec. 1.4.3.5 | Guía clínica |
| X3 | Triglicéridos >200: ApoB como indicador de control | P0 (opcional) | **Petición de analítica**: ApoB | Medicina | ApoB registrada. | ESC/EAS 2019 | Guía clínica |
