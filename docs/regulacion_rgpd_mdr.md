# CardioRadar AP · Marco regulatorio y protección de datos

Este documento recoge la evaluación regulatoria preliminar de CardioRadar AP como producto. El prototipo del hackathon **no es un producto sanitario con marcado CE, usa exclusivamente datos sintéticos y no debe utilizarse en la práctica asistencial**.

## 1. Finalidad prevista

La finalidad prevista determina la cualificación y la clase del producto, por lo que se redacta de forma deliberadamente acotada:

> CardioRadar AP es un software de apoyo a la decisión clínica destinado a profesionales sanitarios de Atención Primaria. A partir de los datos ya registrados en la historia clínica electrónica, estima el riesgo cardiovascular global de cada paciente del cupo mediante escalas validadas (SCORE2, SCORE2-OP y SCORE2-Diabetes), identifica pruebas pendientes, valores alterados sin valorar, trayectorias de deterioro renal y oportunidades terapéuticas recogidas en guías clínicas, y prepara propuestas de actuación (peticiones, citas, revisiones y anotaciones) para que el profesional responsable las valide, modifique o descarte. **No emite diagnósticos ni prescribe tratamientos, y ninguna actuación se ejecuta sin la validación de un profesional.**

- **Usuarios previstos:** profesionales de medicina de familia y de enfermería de Atención Primaria. El personal administrativo solo tramita lo ya validado.
- **Población:** adultos asignados al cupo. Las escalas de riesgo se aplican a partir de los 40 años, según su población de validación.
- **Entorno:** integrado en la historia clínica del servicio de salud, dentro de su infraestructura.

## 2. Reglamento (UE) 2017/745 sobre productos sanitarios (MDR)

### 2.1 Cualificación como producto sanitario

Según la guía **MDCG 2019-11 rev.1 (junio de 2025)**, un software es producto sanitario cuando tiene una finalidad médica propia y actúa sobre datos de un paciente concreto para generar información que apoya decisiones diagnósticas o terapéuticas. CardioRadar AP cumple estos criterios: calcula un riesgo individual y propone actuaciones clínicas para cada paciente. No se limita a almacenar, archivar o mostrar datos sin transformarlos.

**Conclusión:** software que es producto sanitario por sí mismo (MDSW).

### 2.2 Clasificación: regla 11 del anexo VIII

| Criterio de la regla 11 | Aplicación a CardioRadar AP |
|---|---|
| Software que proporciona información para tomar decisiones con fines diagnósticos o terapéuticos → **clase IIa** | Aplica: el grado de riesgo y las propuestas orientan decisiones clínicas |
| Clase IIb si esas decisiones pueden causar un deterioro grave del estado de salud o una intervención quirúrgica | **Previsiblemente no aplica:** prioriza actividades preventivas en un horizonte de semanas, toda propuesta requiere validación profesional y los casos de seguridad se derivan a revisión médica preferente |
| Clase III si pueden causar la muerte o un deterioro irreversible | No aplica |

**Clasificación previsible: clase IIa**, que exige la intervención de un organismo notificado. La propuesta de la Comisión de diciembre de 2025 para revisar la regla 11 está en tramitación. Si se aprueba, habrá que revisar la clasificación.

### 2.3 Obligaciones principales para la clase IIa

| Requisito | Referencia |
|---|---|
| Sistema de gestión de la calidad | ISO 13485 |
| Ciclo de vida del software | IEC 62304 |
| Gestión de riesgos | ISO 14971 |
| Ingeniería de la usabilidad | IEC 62366-1 |
| Seguridad del software sanitario | IEC 82304-1 |
| Evaluación clínica del software | MDCG 2020-1: asociación clínica válida, validación técnica y rendimiento clínico |
| Documentación técnica, declaración UE de conformidad y marcado CE | MDR, anexos II y III |
| Registro en EUDAMED e identificación única (UDI) | MDR |
| Seguimiento poscomercialización y vigilancia | MDR, artículos 83 a 92 |
| Normativa nacional | Real Decreto 192/2023, de productos sanitarios; autoridad competente: AEMPS |

### 2.4 Cómo responde el diseño actual

- **Explicabilidad:** cada propuesta indica su motivo, los valores en que se basa y su fuente (guía, modelo publicado o decisión de diseño).
- **Trazabilidad:** los 54 parámetros y las 49 reglas están en archivos de configuración versionados, con su referencia.
- **Verificación reproducible:** 64 pruebas automáticas y un informe de validación que se regenera con una orden ([VALIDACION.md](VALIDACION.md)).
- **Supervisión humana:** nada se ejecuta sin validación. El descarte exige un motivo y queda registrado.
- **Restricciones de seguridad:** no propone tratamiento con datos no vigentes, tiene en cuenta las intolerancias registradas y el inicio reciente de fármacos, y los casos de seguridad tienen un plazo de 2 días laborables.

## 3. Reglamento (UE) 2024/1689 de inteligencia artificial

- **¿Es un sistema de IA?** No está claro. El motor aplica reglas definidas por expertos y ecuaciones publicadas, sin aprendizaje a partir de datos. Las directrices de la Comisión sobre la definición de sistema de IA (febrero de 2025) excluyen los sistemas basados en reglas definidas solo por personas que ejecutan operaciones de forma automática, pero no aclaran del todo el caso de los sistemas expertos. **Por prudencia, se trata como si lo fuera.**
- **Consecuencia:** un sistema de IA que es producto sanitario de clase IIa con organismo notificado se considera **de alto riesgo** (artículo 6, apartado 1, y anexo I).
- **Plazo:** tras el Reglamento Ómnibus de IA (Reglamento (UE) 2026/1744), las obligaciones de alto riesgo para productos del anexo I se aplican desde el **2 de agosto de 2028**.
- **Requisitos que ya cubre el diseño:** supervisión humana, registro de actividad, transparencia hacia el usuario y documentación técnica. Se evaluarán dentro de la misma evaluación de conformidad del MDR.
- Si en el futuro se añaden modelos de aprendizaje automático, el producto entrará sin duda en el ámbito del reglamento.

## 4. Protección de datos: RGPD (Reglamento (UE) 2016/679) y LOPDGDD (Ley Orgánica 3/2018)

### 4.1 Roles y base jurídica

| Aspecto | Planteamiento |
|---|---|
| Responsable del tratamiento | El servicio de salud de la comunidad autónoma |
| Encargado del tratamiento | El proveedor de CardioRadar AP, con contrato de encargo (art. 28 RGPD) |
| Base de licitud | Cumplimiento de una misión en interés público y ejercicio de poderes públicos (art. 6.1.e RGPD) |
| Excepción para datos de salud | Asistencia sanitaria y gestión de los servicios sanitarios (art. 9.2.h RGPD), por profesionales sujetos a secreto (art. 9.3) |
| Normativa sanitaria | Ley 41/2002, de autonomía del paciente, sobre el acceso a la historia clínica con fines asistenciales |

La finalidad es la misma que ya ampara el acceso del profesional a la historia clínica: la asistencia del paciente. **No se usan datos para otros fines** (investigación, entrenamiento de modelos o fines comerciales) sin una base jurídica propia.

### 4.2 Decisiones automatizadas (art. 22 RGPD)

No hay decisiones basadas únicamente en un tratamiento automatizado. El sistema propone, y el profesional decide, firma o descarta. La intervención humana es real y está documentada en el registro de actuaciones.

### 4.3 Evaluación de impacto (art. 35 RGPD)

**Es obligatoria antes de implantarlo,** porque supone un tratamiento a gran escala de categorías especiales de datos y una evaluación sistemática de personas. Debe analizar al menos:

- el riesgo de etiquetado o estigmatización de pacientes por su grado de riesgo;
- los errores por datos de baja calidad, que el motor mitiga con su control de calidad;
- el acceso indebido;
- el posible sesgo en subgrupos (mujeres, jóvenes, personas mayores de 70 años).

### 4.4 Medidas técnicas y organizativas

- **Minimización:** solo se usan los 23 marcadores, los diagnósticos, la medicación y los datos de la entrevista necesarios para las reglas.
- **Localización:** el procesamiento ocurre dentro de la infraestructura del servicio de salud, sin transferencia de datos a terceros ni fuera de la UE.
- **Acceso:** por perfil profesional (medicina, enfermería, administración) y solo a los pacientes del propio cupo.
- **Auditoría:** registro de quién valida, modifica o descarta cada propuesta y cuándo.
- **Seguridad:** cumplimiento del **Esquema Nacional de Seguridad** (Real Decreto 311/2022) en la categoría que corresponda.
- **Transparencia:** información a los pacientes sobre el uso de herramientas de apoyo a la decisión en la información sobre protección de datos del servicio de salud (arts. 13 y 14 RGPD).
- **Derechos:** se ejercen ante el servicio de salud por las vías habituales.

## 5. Espacio Europeo de Datos de Salud: Reglamento (UE) 2025/327

- Está en vigor desde marzo de 2025 y se aplica de forma progresiva entre 2027 y 2034.
- Para integrarse con la historia clínica, CardioRadar AP usa estándares abiertos: HL7 FHIR R4 y códigos LOINC. Esto lo alinea con el formato europeo de intercambio que exige el reglamento.
- Un producto sanitario que declare interoperabilidad con sistemas de historia clínica deberá cumplir los requisitos esenciales de interoperabilidad que establece el reglamento. Hay que revisarlo cuando se publiquen los actos de ejecución.

## 6. Estado del prototipo

| Aspecto | Estado en el hackathon |
|---|---|
| Datos | Exclusivamente sintéticos: cupo de 1.505 pacientes generado y calibrado ([fuentes_datos.md](fuentes_datos.md)) y conjuntos públicos sintéticos para verificación. Ningún dato real de pacientes |
| Uso | Demostración. Rótulo «no apto para uso asistencial» visible en la interfaz |
| Marcado CE | No. Es un prototipo de investigación y desarrollo |
| Validación clínica | Pendiente: panel de 30 casos a doble ciego y, después, estudio en modo sombra |

## 7. Hoja de ruta regulatoria

1. Cerrar la finalidad prevista y la clasificación con un consultor regulatorio.
2. Implantar un sistema de gestión de la calidad (ISO 13485) y el ciclo de vida del software (IEC 62304) desde la primera versión del producto.
3. Hacer la evaluación de impacto en protección de datos con el servicio de salud del centro piloto.
4. Estudio piloto en modo sombra: el motor funciona, pero sus propuestas no llegan a los profesionales; se comparan con su práctica real con la autorización del comité de ética.
5. Reunir la evaluación clínica (MDCG 2020-1) y la documentación técnica para el organismo notificado.
6. Marcado CE, registro en EUDAMED y despliegue progresivo con seguimiento poscomercialización.

## Referencias

1. Reglamento (UE) 2017/745 sobre los productos sanitarios (MDR). https://eur-lex.europa.eu/eli/reg/2017/745/oj
2. MDCG 2019-11 rev.1. Qualification and classification of software (junio de 2025). https://health.ec.europa.eu/latest-updates/update-mdcg-2019-11-rev1-qualification-and-classification-software-regulation-eu-2017745-and-2025-06-17_en
3. MDCG 2020-1. Clinical evaluation of medical device software.
4. Reglamento (UE) 2024/1689 de inteligencia artificial, modificado por el Reglamento (UE) 2026/1744 (Ómnibus de IA).
5. Comisión Europea. Directrices sobre la definición de sistema de inteligencia artificial (febrero de 2025).
6. Reglamento (UE) 2016/679 (RGPD) y Ley Orgánica 3/2018 (LOPDGDD).
7. Ley 41/2002, básica reguladora de la autonomía del paciente.
8. Real Decreto 311/2022, Esquema Nacional de Seguridad.
9. Real Decreto 192/2023, por el que se regulan los productos sanitarios.
10. Reglamento (UE) 2025/327 relativo al Espacio Europeo de Datos de Salud. https://eur-lex.europa.eu/eli/reg/2025/327/oj
