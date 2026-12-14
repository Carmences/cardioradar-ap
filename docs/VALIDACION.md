# Protocolo de validación de CardioRadar AP

Generado por `python -m cardioradar validar` el 2026-11-14. Todas las cifras de este documento salen de ejecutar el código del repositorio: si cambia el motor, cambian aquí.

## Qué demuestra cada nivel y qué no

Un motor de reglas basado en guías no se valida como un modelo predictivo. No hay que demostrar que predice mejor (SCORE2 ya está validado por sus autores), sino cuatro cosas distintas, cada una con su prueba:

| Nivel | Pregunta | Contra qué se enfrenta | Resultado hoy | Criterio de aceptación |
|---|---|---|---|---|
| 1. Verificación | ¿Calcula lo que dicen las fuentes? | Ejemplos publicados de SCORE2; clasificación KDIGO de 25.800 filas etiquetadas | SCORE2 4/4 exactos; coherencia 12/12; KDIGO 100,0 % de acuerdo (κ = 1,00) | 100 % (cualquier discrepancia es un error de código) |
| 2. Propiedades | ¿Se cumple el diseño con cualquier paciente? | 8 invariantes sobre el cupo (1.505 pacientes, 18.470 comprobaciones) | 8/8 sin ningún fallo | 0 fallos |
| 3. Datos ajenos | ¿Se comporta con sentido en datos que no hemos generado nosotros? | Dos conjuntos públicos: 7.000 filas con etiqueta de evento CV y 1.750 pacientes con 4 visitas | Grado frente a etiqueta: AUC 0,63. Con señal renal al mes 12, progresión al mes 18 en el 20,6 % frente al 11,2 % | Exploratorio: datos sintéticos, sin criterio de aceptación |
| 4. Sensibilidad | ¿Cuánto dependen las salidas de nuestras decisiones de diseño? | Se mueve cada parámetro que es decisión del equipo y se cuenta cuántos pacientes cambian | Pasar la vigencia de 12 a 24 meses cambia la prioridad del 8,8 % | Documentar; decide el equipo clínico |
| 5. Validación clínica | ¿Concuerda con el criterio de los profesionales de medicina y de enfermería? | Panel de 30 casos, modo sombra, datos reales (SIDIAP) | Pendiente: plan abajo | κ ≥ 0,6 con el panel; ningún P4 perdido |

## Nivel 1 · Verificación

| Comprobación | Esperado | Obtenido |  |
|---|---|---|---|
| SCORE2 · hombre · región de riesgo baja | 5,9 % | 5,9 % | ✔ |
| SCORE2 · hombre · región de riesgo muy alta | 14,0 % | 14,0 % | ✔ |
| SCORE2 · mujer · región de riesgo baja | 4,2 % | 4,2 % | ✔ |
| SCORE2 · mujer · región de riesgo muy alta | 13,7 % | 13,7 % | ✔ |
| SCORE2 crece con la edad | se cumple | se cumple | ✔ |
| SCORE2 crece con la PAS | se cumple | se cumple | ✔ |
| SCORE2 crece con el colesterol total | se cumple | se cumple | ✔ |
| SCORE2 baja con el HDL | se cumple | se cumple | ✔ |
| Fumar aumenta SCORE2 en ambos sexos | se cumple | se cumple | ✔ |
| SCORE2-OP crece con la PAS | se cumple | se cumple | ✔ |
| La diabetes aumenta SCORE2-OP | se cumple | se cumple | ✔ |
| SCORE2-Diabetes crece con la HbA1c | se cumple | se cumple | ✔ |
| SCORE2-Diabetes crece al bajar el FGe | se cumple | se cumple | ✔ |
| Diagnóstico de diabetes más antiguo, más riesgo | se cumple | se cumple | ✔ |
| Las cuatro regiones ordenan el riesgo | se cumple | se cumple | ✔ |
| CKD-EPI baja al subir la creatinina | se cumple | se cumple | ✔ |

Los cuatro ejemplos son los que publica el artículo original de SCORE2 (persona de 50 años, fumadora, PAS 140 mmHg, colesterol total 5,5 mmol/L, HDL 1,3 mmol/L). SCORE2-Diabetes no publica un ejemplo resuelto: sus coeficientes están transcritos del material suplementario y **queda pendiente contrastar 10 casos a mano con la calculadora oficial de la ESC**.

**Clasificación KDIGO.** Sobre 25.800 filas etiquetadas por sus autores con categoría G, categoría A y nivel de riesgo: acuerdo en G 100,0 %, en A 100,0 % y en el nivel de riesgo 100,0 % (0 discrepancias).

## Nivel 2 · Propiedades del diseño

| Propiedad | Comprobaciones | Fallos |
|---|---|---|
| Mismos datos, misma salida | 300 | 0 |
| Toda prioridad lleva una actuación autorizable | 1.456 | 0 |
| Núcleo completo y vigente ⇒ grado confirmado, haya o no complementarios | 273 | 0 |
| Un complementario ausente no genera actuaciones (ni petición obligatoria ni cambio en el núcleo) | 1.505 | 0 |
| Núcleo ausente ⇒ se pide, y nunca se confirma un grado más bajo | 6.821 | 0 |
| Empeorar un valor nunca baja el grado | 5.809 | 0 |
| Bucle cerrado: con el dato registrado, la petición desaparece sola | 1.156 | 0 |
| Ninguna prueba se pide dos veces ni se repite si ya está solicitada | 1.150 | 0 |

Estas pruebas ya han servido: en su primera ejecución encontraron tres defectos de diseño que se corrigieron antes de esta versión (un LDL ausente permitía confirmar un grado más bajo; una regla exigía glucosa, que es un marcador complementario; y un criterio de grado apoyado en datos antiguos tapaba a otro firme) y dos errores en las propias pruebas.

## Nivel 3 · Datos ajenos

**Aviso.** Los dos conjuntos son sintéticos (generados por sus autores, no extraídos de historias reales). Sirven para ensayar el protocolo y ver que el motor no hace nada absurdo con datos que no hemos fabricado nosotros. **No son una validación clínica** y no deben presentarse como tal.

### Salida 2 frente a una etiqueta de evento cardiovascular mayor (7.000 filas)

| Grado del motor | Filas | Etiquetadas «riesgo alto» |
|---|---|---|
| G1 bajo | 159 | 35,2 % |
| G2 moderado | 496 | 23,8 % |
| G3 alto | 1.377 | 31,4 % |
| G4 muy alto | 3.338 | 56,2 % |
| No clasificable | 1.630 | 30,2 % |

Prevalencia de la etiqueta: 42,5 %. AUC del grado: **0,63** (la edad sola: 0,58). La discriminación es modesta y el orden no es monótono en los grados bajos, que tienen pocas filas. Es lo esperable: la etiqueta se generó con variables que el grado no usa (troponina, fracción de eyección, síntomas) y el grado ESC es una categoría de cuatro niveles, no una probabilidad. Lo que sí se ve es que G4 concentra la etiqueta de riesgo alto. «No clasificable» agrupa a menores de 40 años sin criterio clínico y a filas cuyo perfil lipídico es imposible y el control de calidad retira.

### ¿Las señales de trayectoria se anticipan? Corte temporal (1.750 pacientes)

El motor solo ve las visitas de los meses 0, 6 y 12. Después se mira el mes 18.

| Grupo al mes 12 | Pacientes | Etiquetados «progresión moderada o rápida» al mes 18 | Cambio medio de FGe de 12 a 18 meses |
|---|---|---|---|
| Con alguna señal renal (R1, R2, R4, R5) | 961 | 20,6 % | −1,0 |
| Sin señal renal | 789 | 11,2 % | −2,3 |
| Regla R1 activa | 23 | 95,7 % | 1,1 |
| Regla R2 activa | 391 | 16,9 % | −1,7 |
| Regla R4 activa | 607 | 26,0 % | −0,5 |
| Regla R5 activa | 115 | 2,6 % | −1,3 |

Lectura honesta: los pacientes con señal acaban etiquetados como progresión casi el doble de veces (20,6 % frente a 11,2 %; AUC de la prioridad 0,62), pero su FGe no cae más en los seis meses siguientes: cae menos. Es regresión a la media, y en un conjunto sintético no se puede separar del ruido con que se generó. La conclusión útil es de método: este mismo guion, sobre una cohorte real con seguimiento (SIDIAP), responde a la pregunta de verdad. En este conjunto no hay medicación ni entrevista, así que 18 reglas quedan como «no evaluables» y el motor lo declara en lugar de inventar.

### Lo que encuentra el control de calidad

En 7.000 visitas, el 69,1 % trae un FGe que se aparta más de un 20 % del que corresponde a su creatinina, edad y sexo (CKD-EPI), y 1.532 de 1.750 pacientes tienen algún dato imposible (por ejemplo, HDL + LDL mayor que el colesterol total). El motor lo detecta, retira el dato del cálculo y propone verificarlo. Con datos reales esta misma tabla es el informe de calidad del registro del centro.

## Nivel 4 · Sensibilidad a las decisiones de diseño

| Cambio | Cambia la prioridad | Cambia el grado | Cambia la confianza | Pacientes en P3 o P4 |
|---|---|---|---|---|
| Valores actuales | 0,0 % | 0,0 % | 0,0 % | 21,5 % |
| Vigencia de 12 a 24 meses | 8,8 % | 0,0 % | 9,8 % | 26,9 % |
| Región SCORE2 moderada en vez de baja | 2,2 % | 12,2 % | 0,0 % | 23,2 % |
| Cambio de FGe relevante: 25 % en vez de 20 % | 0,1 % | 0,0 % | 0,0 % | 21,4 % |
| Pendiente rápida: −4 en vez de −5 al año | 0,2 % | 0,0 % | 0,0 % | 21,7 % |
| Ecuación CKD-EPI 2021 en el control de calidad | 0,0 % | 0,0 % | 0,0 % | 21,5 % |

Dos lecturas. La región de SCORE2 no es un detalle: usar la tabla de riesgo moderado en lugar de la de riesgo bajo, que es la que corresponde a España, cambia el grado de una parte apreciable del cupo. Y la vigencia del dato es la decisión de diseño que más mueve la carga de trabajo: debe fijarla el equipo clínico.

## Carga que genera el motor en el cupo evaluado (1.505 pacientes sintéticos)

| Prioridad | Pacientes | % |
|---|---|---|
| P0 sin acción | 49 | 3,3 % |
| P1 oportunista | 241 | 16,0 % |
| P2 en 30 días | 891 | 59,2 % |
| P3 en 14 días | 288 | 19,1 % |
| P4 en 2 días | 36 | 2,4 % |

Núcleo completo y vigente: 23,2 % del cupo. Cada paciente con prioridad activa 3,2 reglas de media y recibe 2,2 elementos que autorizar: eso es lo que quiere decir «no avisa, deja el trabajo hecho». **El cupo es sintético: estas cifras describen el comportamiento del motor, no predicen la carga de un centro real.**

## Nivel 5 · Validación clínica (plan)

| Paso | Qué se hace | Métrica y umbral |
|---|---|---|
| A. Panel de casos | 30 casos escritos (10 por marco: diabetes, hipertensión, renal). Un profesional de medicina y uno de enfermería deciden, sin ver el motor, prioridad y actuación | κ ponderado ≥ 0,6 en prioridad; 100 % de los P4 detectados; desacuerdos revisados uno a uno |
| B. Calculadora oficial | 10 pacientes por modelo (SCORE2, SCORE2-OP, SCORE2-Diabetes) contra la calculadora de la ESC | Diferencia ≤ 0,1 puntos en los 30 |
| C. Modo sombra | El motor corre cada noche 4 semanas sin mostrarse en un centro piloto; se compara con lo que el equipo hizo de verdad | Proporción de propuestas que el equipo habría aceptado; P4 que el equipo no vio |
| D. Uso real | Se muestra la bandeja en el centro piloto y se mide | Tasa de aceptación, de modificación y de descarte por regla; tiempo de autorización; reglas con > 30 % de descartes se revisan |
| E. Datos reales con desenlace | Cohorte de atención primaria con seguimiento (SIDIAP, vía protocolo y comité de ética) | Las señales R1-R5 preceden al deterioro; calibración de SCORE2 en la población local |

## Cómo reproducir esta validación

```bash
python -m cardioradar diagnosticar --pacientes data/pacientes.csv --seguimiento data/observaciones.csv
python -m cardioradar validar --pacientes data/pacientes.csv --seguimiento data/observaciones.csv
```

El primer comando dice qué columnas reconoce el motor y cuáles no. El segundo repite los niveles 1, 2 y 4 sobre cupo indicado y vuelve a generar este documento. Los conjuntos públicos se descargan con `scripts/descargar_datos.sh`.

## Fuentes de los conjuntos públicos

- KDIGO: https://www.kaggle.com/datasets/amirayaa/ckd-classification-kdigo-2026-clinical-staging
- MACE: https://www.kaggle.com/datasets/datcolabssnet/chronic-kidney-disease-mace-dataset
- EHR: https://www.kaggle.com/datasets/zara2099/chronic-disease-ehr-dataset
- Ejemplos de SCORE2: https://pmc.ncbi.nlm.nih.gov/articles/PMC8248998/
