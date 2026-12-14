# CardioRadar AP – Propuesta de valor

Grupo 46 · Hackathon (noviembre de 2026) · Reto 1

**CardioRadar AP es una herramienta de apoyo a la decisión clínica, complementaria a la historia clínica electrónica de Atención Primaria, que revisa de forma automática y periódica la totalidad del cupo asignado, identifica a los pacientes con riesgo cardiovascular no detectado y prepara las actuaciones necesarias para su validación por los profesionales sanitarios.**

## 1. Problema

Cada profesional de medicina de familia tiene asignado un cupo aproximado de 1.500 pacientes y dispone de un tiempo de consulta limitado. La información clínica se encuentra dispersa en la historia, lo que dificulta la revisión sistemática de analíticas previas y de su evolución. En consecuencia, resultados analíticos aparentemente dentro de la normalidad pueden ocultar un riesgo cardiovascular elevado:

- **Infrautilización de la albuminuria.** A nivel internacional, el cociente albúmina/creatinina solo se solicita al 35,1 % de las personas con diabetes y al 4,1 % de las personas con hipertensión (Shin et al., *Hypertension* 2021).
- **Deterioro renal silente.** El 14,6 % de los pacientes atendidos en Atención Primaria en España presenta enfermedad renal crónica (estudio IBERICAN, *Med Clin* 2021). Una reducción progresiva del filtrado glomerular puede pasar inadvertida mientras los valores permanecen por encima del umbral de 60 mL/min/1,73 m².
- **Diabetes no diagnosticada.** Aproximadamente el 6,0 % de la población adulta española presenta diabetes no conocida, sobre una prevalencia total del 13,8 % (estudio di@bet.es, *Diabetologia* 2012).
- **Pérdida de seguimiento.** Los pacientes que no acuden a consulta quedan fuera de cualquier evaluación oportunista y, con frecuencia, contactan con el sistema cuando el problema ya está establecido.

**Caso ilustrativo:** varón de 61 años con diabetes tipo 2, cuyo filtrado glomerular estimado desciende de 74 a 68 y a 52 mL/min/1,73 m² en 18 meses, con albuminuria persistente y sin tratamiento con iSGLT2. Ningún valor aislado activa una alarma; la trayectoria, en cambio, sí es significativa.

## 2. Usuarios

| Perfil | Función | Información que recibe |
| --- | --- | --- |
| **Profesional de medicina de familia** (usuario principal) | Toma de decisiones: confirmación diagnóstica, ajuste terapéutico y firma de peticiones | Panel integrado en la historia clínica con el grado de riesgo, la evolución de los parámetros y la propuesta de actuación; pacientes de prioridad alta |
| **Profesional de enfermería de Atención Primaria** | Captación activa, entrevista clínica, educación sanitaria y seguimiento | Listado priorizado de pacientes para captación y citación; entrevista estructurada de hábitos de vida |
| **Personal administrativo** | Gestión de citas y volantes | Citas y peticiones preparadas para su tramitación |

La herramienta asume la revisión sistemática de la información; la decisión clínica corresponde al profesional de medicina, y la captación y el acompañamiento del paciente, al profesional de enfermería.

## 3. Solución propuesta

Con periodicidad diaria, CardioRadar AP procesa los datos ya registrados en la historia clínica y genera, para cada paciente del cupo, dos resultados independientes:

1. **Grado de riesgo cardiovascular (G1–G4).** Se calcula con las escalas validadas de la Sociedad Europea de Cardiología (SCORE2, SCORE2-OP y SCORE2-Diabetes) y con los criterios de riesgo establecidos por las guías (enfermedad cardiovascular previa, enfermedad renal crónica, diabetes con lesión de órgano diana). Se acompaña de un nivel de confianza: confirmado, provisional o no clasificable por datos insuficientes.
2. **Prioridad de actuación (P0–P4).** Determina qué actuación procede, qué profesional es responsable y en qué plazo: por ejemplo, confirmar un descenso del filtrado, solicitar la albuminuria pendiente o valorar una oportunidad terapéutica.

Los resultados se presentan en tres modalidades:

- **Revisión de la cartera:** listado priorizado de la totalidad del cupo, incluidos los pacientes sin contacto reciente, gestionado por enfermería.
- **Agrupación de peticiones:** las pruebas pendientes se agrupan en un único volante por paciente para su firma conjunta por el profesional de medicina.
- **Apoyo en consulta:** al abrir la historia de un paciente, se muestra su grado de riesgo, la evolución de los parámetros, el motivo de la priorización y la propuesta de actuación.

**Ninguna petición, prescripción o comunicación se emite sin la validación del profesional responsable.** La herramienta prioriza, justifica y prepara; no diagnostica ni prescribe.

## 4. Alineación con el reto

| Requisito del enunciado | Respuesta de CardioRadar AP |
| --- | --- |
| «Una albuminuria que nadie ha valorado» | Identifica la albuminuria no solicitada o alterada sin valorar y prepara su petición o repetición |
| «Una función renal que va deteriorándose poco a poco» | Analiza la trayectoria del filtrado glomerular: descenso superior al 20 % o pérdida sostenida mayor de 5 mL/min/año (KDIGO), antes de alcanzar el umbral de 60 |
| «Un corazón que empieza a fallar» | Los síntomas registrados en la entrevista y el NT-proBNP, cuando está disponible, se clasifican como prioridad de seguridad (P4) |
| «Información fragmentada en distintos sistemas» | Integra analíticas, diagnósticos, tratamiento, entrevista y citas en una única vista |
| Objetivo 1: detección temprana y automática | Revisión diaria de la totalidad del cupo sin intervención manual |
| Objetivo 2: priorización y apoyo a la decisión | Prioridad P0–P4 con el motivo y la referencia de cada actuación |
| Objetivo 3: integración sin carga administrativa | Funcionamiento integrado en la historia clínica, sin introducción manual de datos y con las actuaciones preparadas |
| «Automatizar lo repetitivo» | Automatiza la revisión de analíticas, el cálculo del riesgo, la detección de pruebas pendientes y la preparación de volantes |

## 5. Innovación

**La innovación no reside en una nueva estimación del riesgo, ya disponible mediante escalas validadas, sino en la transformación de ese riesgo en actuaciones concretas, dirigidas también a los pacientes que actualmente no son evaluados.**

| # | Elemento diferencial | Frente a las soluciones habituales | Se ve en el prototipo |
| --- | --- | --- | --- |
| 1 | **Preparación de las actuaciones, no solo avisos.** Volante único, nota clínica y propuesta de cita listos para su validación | Las alertas aisladas no han demostrado mejorar los resultados clínicos (ensayo ELAIA-1: alertas en la historia clínica para lesión renal aguda en 6.030 pacientes hospitalizados, sin reducción de la progresión, la diálisis ni la mortalidad; Wilson et al., *BMJ* 2021) | El paquete del paciente: petición, cita y nota en una sola ficha |
| 2 | **Captación activa.** Evaluación de la totalidad del cupo, no solo de los pacientes citados | La mayoría de herramientas actúan únicamente durante la consulta | La bandeja de la semana, que incluye a quien no tiene cita |
| 3 | **Análisis de la trayectoria.** Detección del deterioro antes de que se alcancen los umbrales diagnósticos | Las herramientas habituales se limitan a señalar valores fuera de rango | El caso de Joan: FGe 68 → 52 (−24 % en 8 meses) |
| 4 | **Integración y explicabilidad.** Escalas validadas y referencia a la guía clínica en cada actuación | Modelos opacos, de difícil justificación clínica y regulatoria | «Por qué y de dónde sale» en cada actuación |
| 5 | **Adecuación a la capacidad asistencial.** Límite semanal de actuaciones por perfil profesional; las prioridades de seguridad no se aplazan | Sistemas que generan más tareas de las que pueden atenderse | El tope semanal por profesional en la bandeja |
| 6 | **Distribución del trabajo por perfiles.** Medicina decide, enfermería capta y acompaña, administración tramita | Herramientas dirigidas exclusivamente al profesional de medicina | Quién firma cada actuación: medicina o enfermería |

## 6. Propuesta de valor

| Destinatario | Valor aportado |
| --- | --- |
| **Paciente** | Detección del riesgo antes del evento cardiovascular o renal; captación aunque no acuda a consulta; información comprensible y acompañamiento de enfermería en la modificación de hábitos |
| **Profesional de medicina de familia** | Priorización justificada de los pacientes; eliminación de la revisión manual de historias; actuaciones preparadas para su validación, con referencia a la evidencia |
| **Profesional de enfermería** | Listado de captación priorizado y entrevista estructurada; mayor visibilidad y registro de su actividad preventiva |
| **Sistema sanitario** | Mejora de los indicadores de calidad (pruebas actualizadas, enfermedad renal codificada, tratamientos protectores indicados); reducción de eventos evitables y de su coste; optimización de la capacidad de enfermería |

## 7. Impacto medible

**Resultados de la herramienta sobre un cupo sintético de 1.505 pacientes**, calibrado con prevalencias españolas publicadas (IBERICAN, di@bet.es) y con la frecuencia de solicitud de albuminuria descrita en la literatura (Shin et al., 2021):

| Hallazgo | Pacientes |
| --- | --- |
| Pacientes con diabetes sin albuminuria en el último año | 88 de 136 |
| Pacientes con hipertensión, sin diabetes, sin albuminuria en el último año | 643 de 677 |
| Enfermedad renal crónica no codificada en la historia | 143 de 239 |
| Diabetes no diagnosticada | 90 de 224 |
| Pacientes de 40 años o más sin contacto en los últimos 3 años | 147 |
| Pacientes con deterioro rápido de la función renal | 42 |

Estas cifras proceden de datos sintéticos e ilustran el orden de magnitud del problema; no constituyen resultados clínicos.

**Indicadores propuestos para el estudio piloto.** Se trata de indicadores de proceso, medibles en meses. No se plantea como objetivo la reducción de eventos cardiovasculares, ya que ningún ensayo de este tipo lo ha demostrado hasta la fecha.

1. Porcentaje de pacientes con diabetes o hipertensión con albuminuria en el último año.
2. Porcentaje de valores alterados repetidos para su confirmación en un plazo de 3 a 6 meses.
3. Porcentaje de enfermedad renal crónica con criterio analítico que consta como diagnóstico registrado.
4. Porcentaje de pacientes con indicación que reciben iSGLT2, IECA/ARA-II o estatina.
5. Porcentaje de propuestas aceptadas por los profesionales y tiempo dedicado a la revisión del cupo.

## 8. Viabilidad e implantación

- **Interoperabilidad:** conexión mediante el estándar HL7 FHIR, con codificación LOINC, a cualquier historia clínica del Sistema Nacional de Salud (AP-Madrid, eCAP, Diraya, entre otras). En consulta se integra como una pestaña adicional, sin aplicaciones ni credenciales adicionales.
- **Datos:** utiliza exclusivamente información ya registrada en Atención Primaria. No requiere introducción manual de datos; la entrevista de hábitos forma parte de la valoración habitual de enfermería.
- **Protección de datos (RGPD y LOPDGDD):**
  - Los datos de salud constituyen una categoría especial. La base de legitimación es la finalidad asistencial, la misma que ampara el acceso del profesional a la historia clínica.
  - El tratamiento se realiza dentro de la infraestructura del servicio de salud, sin transferencia externa de datos.
  - Se aplican los principios de minimización de datos, control de acceso por perfil y registro de auditoría.
  - Con carácter previo a la implantación, se requiere una evaluación de impacto en protección de datos y el cumplimiento del Esquema Nacional de Seguridad.
  - El prototipo utiliza exclusivamente datos sintéticos.
- **Marco regulatorio (Reglamento UE 2017/745, MDR):** software de apoyo a la decisión clínica, previsiblemente clasificado como producto sanitario de clase IIa según la regla 11, que requerirá marcado CE antes de su uso asistencial. El uso previsto es deliberadamente conservador: la herramienta no diagnostica ni prescribe, sino que prioriza, justifica y prepara propuestas sujetas a validación profesional.
- **Seguridad clínica:** incorpora restricciones automáticas (hiperpotasemia, filtrado muy reducido, intolerancias registradas, inicio reciente de tratamiento). No propone tratamiento con datos no vigentes: en ese caso, la primera actuación es la actualización analítica.
- **Plan de implantación:**
  1. Estudio piloto de 3 meses en uno o dos centros de salud.
  2. Validación retrospectiva y prospectiva.
  3. Obtención del marcado CE.
  4. Despliegue progresivo.

## 9. Estado de desarrollo

| Componente | Estado | Responsables |
| --- | --- | --- |
| Cupo sintético calibrado (1.505 pacientes, incluidos 5 casos de demostración) | Completado | Carmen y Lucía |
| Especificación del motor (grado G1–G4 y prioridad P0–P4) y parámetros con su referencia | Completado | Eloi (con una cuarta integrante hasta su baja) |
| Motor programado y conectado al cupo calibrado | Completado | Eloi, Lucía y Carmen |
| Interfaz: bandeja de la semana por perfil, ficha del paciente y autorización o descarte | Completado | Eloi |
| Verificación técnica sobre el cupo calibrado (SCORE2, KDIGO y 8 propiedades del diseño) | Completado: 0 fallos | Lucía |
| Validación de SCORE2-Diabetes frente a la calculadora oficial de la ESC | Pendiente | Lucía |
| Validación clínica: panel de 30 casos a doble ciego | Pendiente | Carmen |
| Documentación del flujo asistencial y del marco regulatorio | En curso | Carmen |

**Casos de demostración:**

- **Caso 1:** deterioro renal progresivo antes de alcanzar el umbral diagnóstico.
- **Caso 2:** datos no vigentes; prioridad de actualización analítica antes de cualquier decisión terapéutica.
- **Caso 3:** paciente sin contacto con el centro en los últimos cuatro años.
- **Caso 4:** lesión renal confirmada sin diagnóstico ni tratamiento protector.
- **Caso 5:** restricciones de seguridad tras el inicio de un tratamiento.

## Referencias

1. Shin JI et al. Albuminuria Testing in Hypertension and Diabetes: An Individual-Participant Data Meta-Analysis in a Global Consortium. *Hypertension*. 2021;78(4):1042-1052. https://doi.org/10.1161/HYPERTENSIONAHA.121.17323
2. Llisterri JL et al. Prevalencia de la enfermedad renal crónica y factores asociados en la población asistida en atención primaria de España: resultados del estudio IBERICAN. *Med Clin (Barc)*. 2021;156(4):157-165.
3. Soriguer F et al. Prevalence of diabetes mellitus and impaired glucose regulation in Spain: the Di@bet.es Study. *Diabetologia*. 2012;55(1):88-93. https://doi.org/10.1007/s00125-011-2336-9
4. Wilson FP et al. Electronic health record alerts for acute kidney injury: multicenter, randomized clinical trial. *BMJ*. 2021;372:m4786. https://doi.org/10.1136/bmj.m4786
