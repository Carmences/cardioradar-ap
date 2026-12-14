# CardioRadar AP · Cupo sintético: fuentes, calibración y contenido

Este documento describe el cupo sintético utilizado por el prototipo: cómo se genera, con qué fuentes se ha calibrado, qué supuestos incorpora y qué contiene cada archivo.

**Resumen:** cupo de Atención Primaria de 1.500 pacientes ficticios, más 5 casos de demostración, con 1 a 3 analíticas por paciente en los últimos 3 años. **No contiene ningún dato real.** Las prevalencias se han calibrado con estudios españoles publicados en Atención Primaria, y las medias y diferencias entre grupos con una cohorte pública.

**Generación:** `python -m src.generar_datos` (semilla fija, 46: el resultado es reproducible). La fecha de referencia del cupo es el 14/11/2026.

## 1. Prevalencias españolas usadas

| Indicador | Valor usado | Fuente | Cupo generado |
| --- | --- | --- | --- |
| Edad media y % de mujeres en AP | 57,4 ± 15,5 años; 54,5 % mujeres | IBERICAN, características basales (n = 6.007). Semergen 2017;43(Espec Congr 1):49 | 56,9 años; 56,3 % |
| Hipertensión arterial | 48 % | IBERICAN (3.860 de 8.066 pacientes). Semergen 2019;45(Espec Congr 1):62 | 50,1 % |
| Diabetes (conocida + no conocida) | 13,8 %, de la que 6,0 puntos no está diagnosticada (≈ 57 % conocida) | di@bet.es. Soriguer et al., Diabetologia 2012;55:88-93 | 14,9 % (60 % conocida) |
| Prediabetes | 14,8 % | di@bet.es (citado en el consenso de la SED, PMC6983698) | ≈ 15 % |
| Enfermedad cardiovascular establecida | 16,0 % | IBERICAN (1.290 de 8.066). Semergen, 42.º Congreso Nacional (comunicación 482/1225) | 17,6 % |
| Enfermedad renal crónica (FGe < 60 o UACR ≥ 30) | 14,6 % | IBERICAN. Llisterri et al., Med Clin (Barc) 2021;156(4):157-165 y Semergen 2019;45(Espec Congr 4):23 | 15,9 % |
| Tabaquismo actual | ≈ 17,7 % | IBERICAN, grupo sin cardiopatía. Semergen, III Jornadas SEMERGEN La Rioja (comunicación 447/9) | 16,2 % |
| Obesidad (IMC ≥ 30) | ≈ 34,6 % | IBERICAN, misma comunicación | 34,9 % |
| Sedentarismo | ≈ 29 % | IBERICAN, misma comunicación | 31,1 % |

## 2. Petición de albuminuria (la brecha que detecta la herramienta)

| Indicador | Valor usado | Fuente | Cupo generado |
| --- | --- | --- | --- |
| Diabéticos con UACR en el último año | 35,1 % | Shin et al., *Hypertension* 2021;78(4):1042-1052 (CKD Prognosis Consortium, casi 4 millones de pacientes) | 34,3 % |
| Hipertensos sin diabetes con UACR en el último año | 4,1 % | Ídem | 4,9 % |
| Prevalencia de UACR ≥ 30 | 32,1 % en diabetes; 21,8 % en hipertensión | Ídem | Usada para calibrar el valor real de UACR |

**Limitación:** Shin et al. (2021) es un metaanálisis internacional. Se utiliza en ausencia de una cifra española equivalente sobre la frecuencia de solicitud del cociente albúmina/creatinina.

## 3. Medias y diferencias entre grupos

Tomadas de la cohorte pública **Chronic_Disease_EHR** (Kaggle; 1.750 pacientes × 4 visitas):
- HbA1c 5,6 ± 0,6 % sin diabetes y 7,1 ± 0,8 % con diabetes.
- PAS 126 ± 14 mmHg sin HTA y 139 ± 16 mmHg con HTA.
- Colesterol total 188 ± 34, HDL 48 ± 11 y triglicéridos 166 ± 57 mg/dL.
- Actividad física y consumo de alcohol.

Esta cohorte no se utiliza para la variación entre visitas de un mismo paciente, ya que en ella la PAS varía de media 22 mmHg entre visitas, un valor no plausible. La variación intraindividual sigue la variabilidad biológica descrita en la literatura:
- creatinina/FGe: alrededor del 5 %;
- UACR: alrededor del 33 % (Waikar et al., *Am J Kidney Dis* 2018);
- PAS: ± 8 mmHg; lípidos: alrededor del 6 %.

Su origen y licencia deben confirmarse antes de citarla como fuente externa.

## 4. Supuestos de diseño (marcados en el código como `# SUPUESTO`)

Los siguientes valores no proceden de una fuente publicada. Son supuestos razonables para la demostración y pueden modificarse en `src/generar_datos.py`.

- **Contacto:** 12 % de pacientes sin contacto en más de 3 años («los que no vienen»).
- **Antecedentes y hábitos:**
  - 15 % con antecedentes familiares de ECV precoz.
  - Dieta: 40 % adecuada, 40 % mejorable, 20 % inadecuada.
  - Minutos de actividad, horas de sueño y puntuación MEDAS-14 derivados de esas categorías.
  - 10 % convive con un fumador y 3 % vapea.
- **Síntomas y adherencia:**
  - Síntomas: alrededor del 1,5 % (10 % si hay ECV o IC).
  - 30 % no adherentes según Morisky-Green entre quienes tienen tratamiento.
  - Insulina o sulfonilurea en el 30 % de los diabéticos, con hipoglucemias en el 10 % de ellos.
- **Medicación:**
  - Estatina, IECA/ARA-II e iSGLT2 en proporciones orientativas.
  - 4 % con un fármaco iniciado hace menos de 60 días.
  - Intolerancias del 2–3 %.
- **Historia y seguimiento:**
  - Microangiopatía en diabéticos: 0 territorios el 70 %, 1 el 18 %, 2 el 8 %, 3 el 4 %.
  - ECG registrado en el 70 % de hipertensos y diabéticos (15 % alterado).
  - 15 % con una cita o petición abierta.
- **Codificación en la HCE:** HTA diagnosticada en el 90 % de los hipertensos y ERC codificada en alrededor del 40 % de los casos con criterios analíticos. La infracodificación está documentada, pero la cifra exacta es un supuesto.

## 5. Qué contiene la base

Las columnas siguen los bloques del «Modelo numérico del motor» (H historia, L laboratorio, M medicación, E entrevista, S seguimiento).

**`data/pacientes.csv`, una fila por paciente:**

| Bloque | Columnas |
| --- | --- |
| Identificación | `paciente_id`, `nombre`, `edad`, `sexo` |
| H · Historia | `dx_hta`, `dx_dm`, `dm_anios`, `edad_dx_dm`, `dx_erc`, `dx_ecv`, `dx_ic`, `dx_dislipemia`, `microangiopatia_territorios`, `ant_familiares_ecv_precoz`, `fecha_ecg`, `ecg_alterado` |
| M · Medicación | `estatina`, `antihta`, `ieca_ara2`, `isglt2`, `arm`, `insulina_su`, `fecha_inicio_estatina`, `fecha_inicio_ieca_ara2`, `fecha_inicio_isglt2`, `intolerancia_estatina`, `intolerancia_isglt2`, `intolerancia_ieca_ara2` |
| E · Entrevista | `tabaco`, `fumador`, `anios_sin_fumar`, `convive_fumador`, `vapeo`, `actividad_fisica`, `actividad_min_semana`, `sueno_horas`, `dieta`, `medas14`, `alcohol`, `sintoma_dolor_toracico`, `sintoma_disnea`, `sintoma_sincope`, `sintoma_palpitaciones`, `sintoma_edemas`, `hipoglucemias`, `morisky_no_adherente`, `fecha_entrevista` |
| S · Seguimiento | `ultima_visita` |

**Resto de archivos:**
- `data/observaciones.csv` (L · Laboratorio y constantes): una fila por medición, con su código LOINC, alineado con el JSON de parámetros (LDL calculado 13457-7, FGe CKD-EPI 62238-1, no-HDL 43396-1).
  - **Núcleo:** PAS, PAD, colesterol total, HDL, LDL, no-HDL, triglicéridos, glucosa, HbA1c, creatinina, FGe, UACR, IMC y potasio.
  - **Refinadores, en una parte de los pacientes:** perímetro abdominal, ApoB, PCR-us y Lp(a).
  - **NT-proBNP:** solo si hay sospecha.
  - **Fuera de la base, por no ser de cribado en AP:** troponina, cistatina C y GDF-15.
- `data/seguimiento.csv` (S · Seguimiento): citas y peticiones abiertas (analítica, cita de enfermería o de medicina, interconsulta), para que el motor no duplique.
- `data/verdad_oculta.csv`: **solo para validar.** Recoge las condiciones reales de cada paciente, también las no diagnosticadas. El motor no la lee.
- `data/calibracion_resumen.csv`: la tabla «Objetivo frente a cupo generado».

## 6. Casos de demostración

| ID | Paciente | Situación clínica | Salida esperada del motor |
| --- | --- | --- | --- |
| DEMO-01 | Joan, 61 años, DM2 desde los 52 | FGe 74 → 68 → 52 en 18 meses; UACR 110 y 120; con ARA-II y estatina, sin iSGLT2 | SCORE2-Diabetes G3 (C); P4 por caída de FGe; oportunidad de iSGLT2 |
| DEMO-02 | María, 52 años, fumadora | PAS 138, CT 232, HDL 44, LDL 150 y UACR 38, todo de hace 16 meses | Modo B: G3 provisional; P2 actualizar analítica antes de decidir estatina |
| DEMO-03 | Pilar, 47 años | 4 años sin analítica ni cita; entrevista: 20 min/semana, fumadora, 5,5 h de sueño, MEDAS 5 | Modo C: no clasificable; P2 de enfermería y volante completo |
| DEMO-04 | Rosa, 66 años, DM2 + HTA | 3 UACR altos y FGe 53: daño renal confirmado sin diagnóstico ni tratamiento protector | Suelo G4; P3 por iSGLT2 e IECA/ARA-II |
| DEMO-05 | Teresa, 71 años, con ERC | IECA iniciado hace 5 semanas sin control posterior y potasio previo de 5,3 | P2 por el control a los 28 días; seguridad |

Las salidas esperadas corresponden a la especificación del motor («Modelo numérico del motor»), con SCORE2 calibrado para la región de riesgo bajo de la ESC 2021, a la que pertenece España.

## 7. Referencias y enlaces

- IBERICAN, ERC en AP (Med Clin 2021): https://www.elsevier.es/es-revista-medicina-clinica-english-edition--462-articulo-prevalence-chronic-kidney-disease-associated-S2387020621000152
- IBERICAN, ERC 14,6 % (Semergen 2019): https://www.elsevier.es/es-revista-medicina-familia-semergen-40-congresos-1-er-congreso-nacional-medico-farmaceutico-118-sesion-comunicaciones-6287-comunicacion-factores-asociados-de-forma-independiente-75773-pdf
- IBERICAN, HTA 48 % (Semergen 2019): https://www.elsevier.es/es-revista-medicina-familia-semergen-40-congresos-41-congreso-nacional-semergen-105-sesion-riesgo-cardiovascular-5606-comunicacion-hipertension-arterial-y-riesgo-cardiovascular-66221-pdf
- IBERICAN, ECV 16 %: https://www.elsevier.es/es-revista-medicina-familia-semergen-40-congresos-42-congreso-nacional-virtual-semergen-141-sesion-estudios-6716-comunicacion-perfil-clinico-y-manejo-de-80983-pdf
- IBERICAN, factores de riesgo según cardiopatía: https://www.elsevier.es/es-revista-medicina-familia-semergen-40-congresos-iii-jornadas-semergen-la-rioja-127-sesion-comunicaciones--6323-comunicacion-prevalencia-de-factores-de-riesgo-76401-pdf
- IBERICAN, edad y sexo: https://www.elsevier.es/es-revista-medicina-familia-semergen-40-congresos-39-congreso-nacional-semergen-55-sesion-atencion-factores-riesgo-cardiovascular-3598-comunicacion-caracteristicas-de-los-pacientes-mayores-42243-pdf
- di@bet.es (Diabetologia 2012): https://pmc.ncbi.nlm.nih.gov/articles/PMC3228950
- di@bet.es, prediabetes 14,8 %: https://pmc.ncbi.nlm.nih.gov/articles/PMC6983698
- Shin 2021 (Hypertension): https://doi.org/10.1161/HYPERTENSIONAHA.121.17323
