# CardioRadar AP · Modelo numérico del motor (v0.3)

Qué mide el motor, qué exige y qué no, qué deja preparado para autorizar
y cómo se valida. Todo lo que aquí se describe está programado en el
repositorio cardioradar v0.3 y cada cifra de validación sale de
ejecutarlo. Prototipo de hackathon: **no validado para uso
asistencial**.

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr class="header">
<th><p><strong>«No innovamos en predecir mejor el riesgo, que ya sabemos
calcular. Innovamos en que ese riesgo se convierta en una acción hecha,
para el paciente que hoy nadie ve.»</strong></p>
<p><strong>Salida 1 · Qué hacer y por qué:</strong> prioridad P0–P4 y un
paquete por paciente ya preparado (petición, cita, revisión, ficha),
listo para autorizar.</p>
<p><strong>Salida 2 · Riesgo cardiovascular global:</strong> grado G1–G4
con su confianza (confirmado, provisional o no clasificable) y el
motivo.</p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr class="header">
<th><p><strong>Qué cambia en la v0.3</strong></p>
<p>1. <strong>Núcleo y complementarios.</strong> Los marcadores 1–12 se
exigen; los 13–23 solo refinan y su ausencia no genera nada. Está en la
configuración, en el motor, en la pantalla y en las pruebas automáticas
(sección 2).</p>
<p>2. <strong>Protocolo de actuación.</strong> Cada situación detectada
tiene una actuación concreta ya preparada, una persona que la autoriza y
una condición de cierre. Son 49 reglas en un único archivo (sección
4).</p>
<p>3. <strong>Protocolo de validación con resultados.</strong> Cinco
niveles, ejecutables con una orden, enfrentados a tres conjuntos de
datos públicos y a nuestro cupo (sección 6).</p>
<p>4. <strong>Corrección.</strong> La v0.2 calculaba SCORE2 con la tabla
de región de riesgo moderado. España pertenece a la región de
<strong>riesgo bajo</strong>: está corregido y cambia el grado del 15,4
% del cupo de ejemplo.</p>
<p>5. <strong>Código.</strong> De un archivo único a un paquete
instalable con interfaz, 64 pruebas automáticas e informe de validación
reproducible (sección 7).</p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

**Etiquetas de procedencia:** **\[GUÍA\]** umbral publicado en una guía
clínica · **\[MODELO\]** ecuación o instrumento validado, implementado
tal cual · **\[DISEÑO\]** decisión del equipo, justificada y pendiente
de validar con clínicos. Los 54 parámetros del motor llevan una de las
tres y su enlace en [PARAMETROS.md](PARAMETROS.md).


> **Nota sobre las cifras.** Este documento describe el diseño del motor. Sus ejemplos numéricos se obtuvieron sobre el cupo de ejemplo (`data/ejemplo/`, 1.500 pacientes sin calibrar). Las cifras vigentes, calculadas sobre el cupo sintético calibrado (`data/`, 1.505 pacientes), están en [VALIDACION.md](VALIDACION.md) y se regeneran con `python -m cardioradar validar`.

# 1. La idea en una página

Cada noche el motor revisa a **todo el cupo**, no solo a quien tiene
cita. Por la mañana, los profesionales de medicina y de enfermería no encuentran avisos:
encuentran una bandeja con el trabajo ya preparado, ordenado por
prioridad y limitado a lo que cabe en la semana.

**Recorrido de un paciente cada noche:** ① se leen los datos y se
comprueba su calidad (unidad, rango, coherencia, fecha) → ② se mide la
cobertura del núcleo → ③ se calcula el grado de riesgo con su confianza
→ ④ se evalúan las 49 reglas → ⑤ las reglas activas se funden en un
paquete por paciente → ⑥ el planificador ordena el cupo y aplica el tope
semanal por profesional → ⑦ el profesional sanitario autoriza, modifica o descarta
con motivo, y todo queda registrado.

| **Lo que nos diferencia**           | **Cómo lo cumple el motor**                                                                                                                        | **Dónde se ve en la demo**                                   | **Respaldo**                                                                               |
|-------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------|--------------------------------------------------------------------------------------------|
| 1 · No avisa: deja el trabajo hecho | Cada regla produce una actuación autorizable. En el cupo de ejemplo, 3,5 reglas activas por paciente se convierten en 2,4 elementos que autorizar. | Joan: 5 motivos clínicos en una sola revisión médica         | Ensayo ELAIA-1: las alertas solas no mejoraron resultados (argumento de diseño, no prueba) |
| 2 · Busca al paciente que no viene  | Evaluación de todo el cupo; captación activa si hay diagnóstico o factor de riesgo, oportunista en el resto.                                       | Pilar: años sin control, sin cita, detectada                 | **\[GUÍA\]** ESC 2021, ap. 3.2                                                             |
| 3 · Mira la trayectoria, no la foto | Cambio entre dos valores, pendiente anual, proyección de cruce de umbral y valor discordante con la historia propia.                               | Joan: FGe −13,7 al año sin ningún valor crítico              | **\[GUÍA\]** KDIGO 2012 y 2024                                                             |
| 4 · Integrado y explicable          | Diabetes, hipertensión y riñón en un solo grado y un solo paquete; cada elemento lista sus motivos y su fuente.                                    | Desplegable «Por qué y de dónde sale»                        | **\[GUÍA\]** ESC · KDIGO · ADA                                                             |
| 5 · Respeta la capacidad del equipo | Tope semanal por profesional; lo que no cabe queda ordenado; la seguridad (P4) entra siempre.                                                      | Bandeja: 15 de medicina, 25 de enfermería, el resto en lista | **\[DISEÑO\]** el tope lo fija el centro                                                   |
| 6 · Reparte el trabajo              | Cada actuación tiene responsable: decide el profesional de medicina; el profesional de enfermería capta, completa, explica y acompaña.                                              | La misma bandeja filtrada por «Soy medicina / enfermería»    | **\[DISEÑO\]**                                                                             |

# 2. Los 23 marcadores: núcleo (1–12) y complementarios (13–23)

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr class="header">
<th><p><strong>Regla de oro.</strong> <strong>Núcleo:</strong> si falta
un marcador exigible para el perfil del paciente, es una brecha: el
motor propone obtenerlo y, si es una entrada del grado, baja la
confianza. Nunca se asume normal.</p>
<p><strong>Complementario:</strong> si existe, refina. Si no existe,
silencio: ni acción, ni penalización, ni aviso.</p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

| **N.º**                                                                    | **Marcador**                               | **Para qué lo usa el motor**                                                                                                 | **Qué pasa si falta**                                                                                                   | **Fuente**                                    |
|----------------------------------------------------------------------------|--------------------------------------------|------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------|
| **NÚCLEO · marcadores 1–12 · se exigen**                                   |                                            |                                                                                                                              |                                                                                                                         |                                               |
| 1                                                                          | **Edad**                                   | Elige el modelo (SCORE2 40-69, SCORE2-OP ≥70, SCORE2-Diabetes) y la banda de umbrales.                                       | Sin edad no se evalúa al paciente (error de datos).                                                                     | **\[MODELO\]** SCORE2                         |
| 2                                                                          | **Sexo**                                   | Coeficientes del modelo y ecuación de FGe.                                                                                   | Sin sexo no se evalúa al paciente (error de datos).                                                                     | **\[MODELO\]** SCORE2                         |
| 3                                                                          | **Tabaquismo**                             | Fumador actual sí/no en el modelo; puntuación LE8 en la entrevista.                                                          | Grado no clasificable; se propone registrar el dato en consulta de enfermería.                                          | **\[MODELO\]** SCORE2 · LE8                   |
| 4                                                                          | **Presión arterial (PAS + PAD)**           | Entrada del modelo; objetivo en tratados; ≥140/90 sin diagnóstico se confirma fuera de consulta; ≥180/110 es seguridad.      | Grado no clasificable; se propone toma de PA en consulta de enfermería.                                                 | **\[GUÍA\]** ESC 2024 HTA                     |
| 5                                                                          | **IMC**                                    | Puntuación LE8 y contexto metabólico. No entra en el modelo de riesgo.                                                       | Se propone peso y talla en la próxima visita (no genera cita propia).                                                   | **\[MODELO\]** LE8                            |
| 6                                                                          | **LDL-C**                                  | Objetivo según grado: G1 \<116, G2 \<100, G3 \<70, G4 \<55 mg/dL.                                                            | Se añade el perfil lipídico a la petición.                                                                              | **\[GUÍA\]** ESC/EAS 2019                     |
| 7                                                                          | **HDL-C**                                  | Entrada del modelo y cálculo de no-HDL.                                                                                      | Grado no clasificable; perfil lipídico a la petición.                                                                   | **\[MODELO\]** SCORE2                         |
| 8                                                                          | **HbA1c**                                  | Sin diabetes: 5,7-6,4 prediabetes, ≥6,5 confirmar. Con diabetes: entrada de SCORE2-Diabetes y control (\<7,0 % por defecto). | Con diabetes: grado provisional y petición. Sin diabetes: petición si no hay cribado en 3 años.                         | **\[GUÍA\]** ADA Standards                    |
| 9                                                                          | **Creatinina / FGe**                       | Categoría G1-G5, suelo de riesgo, entrada de SCORE2-Diabetes, cambio \>20 % y pendiente anual.                               | Exigible en diabetes, HTA o ERC: grado provisional y petición.                                                          | **\[GUÍA\]** KDIGO 2024                       |
| 10                                                                         | **Cociente albúmina/creatinina (UACR)**    | Categoría A1-A3, suelo de riesgo y duplicación.                                                                              | Exigible en diabetes, HTA o ERC: grado provisional y petición.                                                          | **\[GUÍA\]** KDIGO 2024                       |
| 11                                                                         | **Colesterol total**                       | Entrada del modelo; \>310 mg/dL es suelo G3.                                                                                 | Grado no clasificable; perfil lipídico a la petición.                                                                   | **\[MODELO\]** SCORE2 · **\[GUÍA\]** ESC 2021 |
| 12                                                                         | **Triglicéridos**                          | Si \>200 mg/dL el control lipídico usa ApoB o no-HDL en lugar de LDL.                                                        | Se añade el perfil lipídico a la petición.                                                                              | **\[GUÍA\]** ESC/EAS 2019                     |
| **COMPLEMENTARIOS · marcadores 13–23 · si están, afinan; si no, silencio** |                                            |                                                                                                                              |                                                                                                                         |                                               |
| 13                                                                         | **Colesterol no-HDL**                      | Se calcula (CT - HDL). Objetivo G2 \<130, G3 \<100, G4 \<85 mg/dL cuando TG \>200.                                           | Silencio: no genera acción ni baja la confianza.                                                                        | **\[GUÍA\]** ESC/EAS 2019                     |
| 14                                                                         | **ApoB**                                   | Si existe y TG \>200 o hay diabetes, sustituye al LDL como indicador: G2 \<100, G3 \<80, G4 \<65 mg/dL.                      | Silencio: no genera acción ni baja la confianza. Solo se sugiere (opcional) si TG \>200 y ya hay una petición.          | **\[GUÍA\]** ESC/EAS 2019                     |
| 15                                                                         | **Lp(a)**                                  | ≥50 mg/dL (125 nmol/L) se muestra como modificador; ≥180 mg/dL (430 nmol/L) es suelo G3. No se convierten unidades.          | Silencio: no genera acción ni baja la confianza. Solo se sugiere (opcional, una vez en la vida) si ya hay una petición. | **\[GUÍA\]** EAS 2022                         |
| 16                                                                         | **Glucosa en ayunas**                      | Solo se usa si falta HbA1c: 100-125 o ≥126 mg/dL llevan a pedir HbA1c.                                                       | Silencio: no genera acción ni baja la confianza.                                                                        | **\[GUÍA\]** ADA Standards                    |
| 17                                                                         | **PCR ultrasensible**                      | Se muestra; sin regla automática.                                                                                            | Silencio: no genera acción ni baja la confianza.                                                                        | **\[DISEÑO\]**                                |
| 18                                                                         | **Perímetro abdominal**                    | Se muestra junto al IMC; sin regla propia.                                                                                   | Silencio: no genera acción ni baja la confianza.                                                                        | **\[DISEÑO\]**                                |
| 19                                                                         | **NT-proBNP**                              | Si existe y es ≥125 pg/mL, propone a medicina valorar insuficiencia cardiaca.                                                | Silencio: no genera acción ni baja la confianza. Nunca se pide para completar el panel.                                 | **\[GUÍA\]** ESC IC 2021                      |
| 20                                                                         | **ECG**                                    | En HTA debe constar al menos uno; si no consta se propone en la próxima visita de enfermería.                                | Solo en HTA: acción P1 oportunista.                                                                                     | **\[GUÍA\]** ESC 2024 HTA                     |
| 21                                                                         | **Troponina ultrasensible**                | Fuera del circuito preventivo: solo se muestra.                                                                              | Silencio: no genera acción ni baja la confianza.                                                                        | **\[DISEÑO\]**                                |
| 22                                                                         | **Cistatina C (FGe creatinina-cistatina)** | Si existe, sustituye al FGe por creatinina.                                                                                  | Silencio: no genera acción ni baja la confianza. Solo se sugiere (opcional) con FGe 45-59 sin albuminuria.              | **\[GUÍA\]** KDIGO 2012-2024                  |
| 23                                                                         | **GDF-15**                                 | Solo se muestra.                                                                                                             | Silencio: no genera acción ni baja la confianza.                                                                        | **\[DISEÑO\]**                                |

**Cómo se traduce al programa** (no es una etiqueta: cambia el
comportamiento):

- **Exigible por perfil, no para todos.** El FGe y el UACR se exigen
  cada 12 meses en diabetes, hipertensión o enfermedad renal; la HbA1c,
  cada 12 meses en diabetes y cada 3 años en el resto; el IMC, cada 3
  años sin diagnóstico. La tabla está en parametros.json →
  nucleo_exigible **\[GUÍA+DISEÑO\]**.

- **Tres estados por dato:** vigente (≤12 meses), antiguo (12–36 meses:
  se usa, pero el grado queda provisional) y caducado o ausente (no
  entra en el cálculo) \[DISEÑO; sensibilidad medida en la sección 6\].

- **Efecto en la Salida 2.** Núcleo completo y vigente ⇒ grado
  confirmado, haya o no complementarios. Falta una entrada del modelo ⇒
  no clasificable, salvo que un criterio clínico fije el grado. Nunca se
  confirma un grado más bajo por un dato que falta.

- **Efecto en la Salida 1.** Cada brecha del núcleo se convierte en una
  prueba dentro de la petición o en una tarea de la cita de enfermería.
  Un complementario ausente no aparece nunca como obligatorio.

- **Efecto en la pantalla.** Dos tablas separadas en la ficha: el núcleo
  con su estado (vigente, antiguo, falta) y los complementarios con «se
  usa» o «no cuenta».

- **Efecto en las pruebas.** Dos propiedades se comprueban con todo el
  cupo: quitar cualquier complementario no cambia nada del núcleo (1.500
  comprobaciones) y quitar un marcador del núcleo hace que se pida y
  nunca confirma un grado menor (9.242 comprobaciones). Cero fallos.

# 3. Salida 2 · Grado de riesgo cardiovascular global

El grado no se obtiene sumando puntos. Es el **máximo** entre lo que
fija un criterio clínico y lo que da el modelo publicado que corresponde
al paciente.

- **Paso 1 · Criterios clínicos que fijan un grado \[GUÍA\].** G4 muy
  alto: enfermedad cardiovascular aterosclerótica documentada; diabetes
  con FGe \<45, o FGe 45–59 con UACR 30–300 mg/g, o UACR \>300 mg/g, o
  microangiopatía en tres territorios (ESC 2023); sin diabetes, FGe \<30
  o FGe 30–44 con UACR \>30 mg/g (ESC 2021). G3 alto: enfermedad renal
  moderada sin diabetes; colesterol total \>310 mg/dL, LDL \>190 mg/dL o
  PA ≥180/110 mmHg (ESC 2021); Lp(a) ≥180 mg/dL o ≥430 nmol/L (EAS
  2022). Un valor renal alterado solo cuenta si persiste en dos
  determinaciones separadas 90 días (KDIGO).

- **Paso 2 · Modelo publicado \[MODELO\], región de riesgo bajo.** Sin
  diabetes, 40–69 años: SCORE2 (alto desde 2,5 % en menores de 50 y
  desde 5 % en 50–69; muy alto desde 7,5 % y 10 %). Desde los 70 años:
  SCORE2-OP (7,5 % y 15 %). Diabetes, 40–69 años: SCORE2-Diabetes (\<5
  bajo, 5–\<10 moderado, 10–\<20 alto, ≥20 % muy alto). Entradas: edad,
  sexo, tabaco, PAS, colesterol total y HDL; en diabetes, además HbA1c,
  FGe y edad al diagnóstico.

- **Paso 3 · Confianza \[DISEÑO\].** **Confirmado:** todas las entradas
  del grado vigentes, o un G4 fijado por un criterio firme.
  **Provisional:** alguna entrada antigua o pendiente; se muestra, pero
  no se propone tratamiento con él. **No clasificable:** faltan entradas
  y ningún criterio clínico fija un grado; lo que se prepara es
  completar el núcleo.

- **Lo que modifica sin recalcular.** Lp(a) 50–179 mg/dL se muestra como
  modificador a valorar por el profesional de medicina. Las conductas (Life’s
  Essential 8) no entran en el grado: generan trabajo de enfermería en
  la Salida 1.

# 4. Salida 1 · Protocolo de actuación: qué deja preparado y quién autoriza

El sistema detecta una situación y deja hecha la actuación que le
corresponde. El profesional sanitario solo tiene que autorizarla, modificarla o
descartarla con motivo. Hay seis tipos de actuación, cada una con su
botón:

- **Petición de analítica** · «Autorizar petición» · firma medicina;
  enfermería la revisa y cita la extracción. Lleva
  las pruebas con su código LOINC y, si procede, la fecha mínima de
  extracción.

- **Consulta de enfermería** · «Autorizar cita» · autoriza enfermería.
  Una sola visita agrupa todas las tareas presenciales: toma de PA
  protocolizada, AMPA, peso y talla, ECG, entrevista de hábitos,
  consejo.

- **Revisión médica** · «Revisado: decidir» · autoriza medicina. Ficha
  con los motivos, los valores y la opción terapéutica a valorar según
  la guía. El sistema nunca prescribe.

- **Actualización de la historia** · «Registrar en la historia» ·
  autoriza medicina si es un diagnóstico (por ejemplo, enfermedad renal
  crónica G3a A2 sin codificar); enfermería si es un dato.

- **Interconsulta** · «Enviar interconsulta» · autoriza medicina.
  Borrador ya redactado con la serie de valores y el tratamiento.

- **Verificación de dato** · «Dato verificado» · autoriza enfermería. El
  dato dudoso sale del cálculo hasta que se corrige o se repite.

**Qué prepara el motor ante cada situación.** La tabla resume las 49
reglas por familias; el detalle regla a regla, con su fuente, está en
[PROTOCOLO_ACTUACION.md](PROTOCOLO_ACTUACION.md), que se genera desde el mismo archivo que
lee el motor.

| **Situación (reglas)**                            | **Qué la dispara, con números**                                                                                                                                                                                                                                                          | **Qué deja preparado**                                                                                                                                                                 | **Autoriza · plazo**                                                                     | **Se cierra cuando · fuente**                                                                                                                   |
|---------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------|
| **Falta un marcador del núcleo** (D1)             | Marcador exigible para el perfil, ausente o con más de 12 meses.                                                                                                                                                                                                                         | Petición con el perfil que falta (lipídico, HbA1c, creatinina con FGe, UACR) y cita de enfermería si falta PA, peso y talla o tabaco.                                                  | Enfermería · P2 (30 días) con diagnóstico o factor de riesgo; P1 oportunista en el resto | El dato se registra y el motor recalcula esa noche · **\[GUÍA\]** ESC 2021 ap. 3.2 + **\[DISEÑO\]**                                             |
| **Dato incoherente** (Q1–Q4, Q6)                  | Valor fuera del rango plausible; PAS ≤ PAD; HDL + LDL \> colesterol total (tolerancia 5 %); FGe informado que difiere \>20 % del CKD-EPI; tabaco contradictorio.                                                                                                                         | El dato se excluye del cálculo. Verificación de dato y, si hace falta, repetición (toma de PA o perfil lipídico).                                                                      | Enfermería · P2 (P1 en FGe y tabaco)                                                     | Dato corregido o repetido · **\[DISEÑO\]**                                                                                                      |
| **Parámetro irregular** (C5)                      | El último valor sube respecto a la mediana de los 3 o más previos del propio paciente: PAS ≥30 mmHg, HbA1c ≥1,5 puntos o LDL ≥40 %.                                                                                                                                                      | Repetir la medida en condiciones estandarizadas y revisar adherencia y cambios recientes. No se actúa sobre un valor aislado.                                                          | Enfermería · P2                                                                          | Segunda medida: si confirma, entra la regla clínica; si no, queda como aislado · **\[DISEÑO\]**                                                 |
| **Primera determinación alterada** (C1–C4)        | PA ≥140/90 sin hipertensión; FGe \<60 o UACR ≥30 por primera vez; HbA1c ≥6,5 % sin diabetes; glucosa ≥100 mg/dL sin HbA1c.                                                                                                                                                               | AMPA de 7 días; repetición a partir de los 90 días (la petición sale con fecha mínima); segunda HbA1c.                                                                                 | Enfermería · P2                                                                          | Segunda determinación · **\[GUÍA\]** ESC 2024, KDIGO 2024, ADA                                                                                  |
| **Cambio reciente** (R1–R3)                       | FGe cae \>20 % entre dos valores; UACR se duplica; FGe \<30 por primera vez.                                                                                                                                                                                                             | Revisión médica con las causas a buscar; petición de creatinina con FGe, UACR y potasio; borrador de interconsulta a Nefrología si FGe \<30.                                           | Medicina · P3 (14 días); P4 si la caída ocurre en menos de 90 días                       | Nuevo valor que confirma o descarta · **\[GUÍA\]** KDIGO 2024                                                                                   |
| **Trayectoria** (R4, R5, K5)                      | Pendiente del FGe peor que −5 ml/min/1,73 m² al año con ≥3 valores en ≥12 meses; la tendencia cruzaría 60 en menos de 24 meses; HbA1c sube ≥0,5 puntos sin diabetes.                                                                                                                     | Revisión médica de nefroprotección; adelantar el control a 6 meses; consejo y control de HbA1c a 6 meses.                                                                              | Medicina P3 · Enfermería P2 y P1                                                         | Nuevo valor · **\[GUÍA\]** KDIGO 2012 + **\[DISEÑO\]**                                                                                          |
| **Cambio de medicación** (K2, K6, S3b)            | IECA, ARA-II o antialdosterónico iniciado hace más de 28 días sin creatinina y potasio posteriores; estatina iniciada hace más de 84 días sin perfil lipídico; FGe cae \>30 % tras el inicio.                                                                                            | Petición de creatinina con FGe y potasio, y toma de PA; perfil lipídico; revisión médica preferente si la caída supera el 30 %.                                                        | Enfermería · P2; Medicina · P4                                                           | Analítica posterior al inicio · **\[GUÍA\]** KDIGO 2024, ESC/EAS 2019                                                                           |
| **Oportunidad terapéutica** (T1–T4, H1; T0)       | Solo con datos de menos de 12 meses: diabetes con enfermedad renal sin iSGLT2 (FGe ≥20); enfermedad renal con UACR ≥200 mg/g sin iSGLT2; albuminuria persistente sin IECA/ARA-II. Y solo con grado alto o muy alto confirmado: LDL sobre objetivo sin estatina; PAS ≥140 en tratamiento. | Ficha para el profesional de medicina con los valores y sin intolerancia registrada. Si acepta, queda preparado el control posterior. Con datos antiguos (T0) se prepara la analítica, no la propuesta. | Medicina · P3 (T0: Enfermería · P2)                                                      | Fármaco iniciado o descarte con motivo; una intolerancia registrada calla la regla · **\[GUÍA\]** KDIGO 2024 rec. 3.7.1, ESC/EAS 2019, ESC 2024 |
| **Fuera de objetivo** (K1, K1a, K3, K4)           | LDL sobre el objetivo de su grado (G3 \<70, G4 \<55 mg/dL); HbA1c \>7 %; PAS ≥140 tratada; PAS 130–139; prediabetes.                                                                                                                                                                     | Revisión médica para intensificar. Si la paciente declara baja adherencia, primero consulta de enfermería.                                                                             | Medicina · P2; Enfermería si hay baja adherencia                                         | Valor en objetivo o cambio registrado · **\[GUÍA\]** ESC 2024, ADA, ESC/EAS                                                                     |
| **Seguimiento atrasado** (V-HbA1c, V-RENAL, V-PA) | Retraso = tiempo desde el último control ÷ intervalo recomendado. Se cruza con el grado: más riesgo y más retraso, más prioridad.                                                                                                                                                        | Petición de HbA1c o del par renal; toma de PA.                                                                                                                                         | Enfermería · P1 a P3 según la matriz                                                     | Nuevo control · intervalos **\[GUÍA\]**, matriz **\[DISEÑO\]**                                                                                  |
| **Seguridad** (S1–S3c)                            | Síntoma de alarma declarado; PA ≥180/110; potasio \>5,5 mmol/L con fármacos que lo retienen; hipoglucemias con insulina o sulfonilurea.                                                                                                                                                  | Revisión médica preferente con nota preparada y repetición de la medida. Si el síntoma es actual, circuito de urgencias del centro.                                                    | Medicina · P4 (2 días laborables); nunca se aplaza por capacidad                         | Valoración registrada · **\[GUÍA\]** ESC 2024, ESC IC 2021, ADA                                                                                 |
| **Historia sin actualizar** (Q5a, Q5b, M1, M2)    | Cumple criterios de enfermedad renal crónica o de diabetes en dos determinaciones y no consta el diagnóstico; hipertensión sin ECG; diabetes sin año de diagnóstico.                                                                                                                     | Texto listo para añadir a la lista de problemas; ECG en la próxima visita.                                                                                                             | Medicina si es diagnóstico · P2; Enfermería · P1                                         | Diagnóstico registrado o descartado · **\[GUÍA\]** KDIGO 2024, ADA                                                                              |
| **Estilo de vida** (E0–E3)                        | Entrevista de hábitos pendiente; fumador activo; conductas Life’s Essential 8 \<50 o 50–79 sobre 100.                                                                                                                                                                                    | Tareas dentro de la cita de enfermería o añadidas al próximo contacto: entrevista de 5 minutos, consejo, intervención estructurada.                                                    | Enfermería · P1 (P2 con riesgo alto o datos escasos)                                     | Intervención registrada · **\[MODELO\]** LE8, **\[GUÍA\]** ESC 2021                                                                             |
| **Complementarios** (X-NT; X1–X3)                 | Presente y alterado: NT-proBNP ≥125 pg/mL. Ausente: nada.                                                                                                                                                                                                                                | Revisión médica si está alterado. Lp(a), cistatina C o ApoB solo aparecen como **opcionales** dentro de una petición que ya iba a hacerse.                                             | Medicina · P3; opcionales sin prioridad                                                  | Valor registrado · **\[GUÍA\]** ESC IC 2021, EAS 2022, KDIGO                                                                                    |

**Siete principios que evitan que el asistente genere trabajo o
incertidumbre:**

- **El sistema prepara; un profesional sanitario autoriza.** Ninguna petición,
  cita, interconsulta o cambio en la historia sale sin que alguien pulse
  el botón. El motor nunca prescribe: ante una oportunidad terapéutica
  deja la ficha preparada y decide el profesional de medicina.

- **Un paciente, un paquete.** Todas las reglas activas de un paciente
  se funden en, como mucho, una actuación de cada tipo: una sola
  petición con todas las pruebas, una sola cita de enfermería con todas
  las tareas, una sola revisión médica.

- **No se duplica.** Una prueba ya solicitada no se vuelve a pedir:
  aparece como «en curso». Una prueba que tiene fecha mínima (por
  ejemplo, repetir a los 90 días) se pide con esa fecha.

- **Bucle cerrado sin estado.** El motor vuelve a evaluar a todo el cupo
  cada noche. Cuando llega el resultado, la regla que lo pidió deja de
  cumplirse y la propuesta desaparece sola, o da paso a la siguiente.

- **El descarte se respeta.** Si el profesional sanitario descarta una propuesta,
  la regla calla 90 días. Las reglas basadas en una medida vuelven antes
  si llega una medida nueva; las basadas en el estado del paciente
  (tratamiento, historia, hábitos) esperan los 90 días. Una intolerancia
  registrada calla la regla para siempre.

- **Sin dato vigente no hay propuesta de tratamiento.** Las
  oportunidades terapéuticas solo se proponen con datos de menos de 12
  meses. Con datos antiguos, lo que se prepara es la analítica para
  actualizarlos.

- **Complementario ausente, silencio.** Los marcadores 13-23 nunca
  generan una petición obligatoria. Solo se sugieren como opcionales
  dentro de una petición que ya iba a hacerse.

**Prioridad = la regla más grave que se cumple** (no se suman): P4
seguridad, 2 días laborables · P3 decisión clínica, 14 días · P2
confirmar, completar o controlar, 30 días · P1 oportunista, en el
próximo contacto y sin cita propia · P0 sin acción. Plazos y tope
semanal son **\[DISEÑO\]**: los fija el equipo clínico del centro.

# 5. Un caso de principio a fin: Joan (salida real del motor)

Hombre de 61 años con diabetes tipo 2 e hipertensión, en tratamiento.
Núcleo 12/12 vigente. Ningún valor suelto es alarmante: el FGe es 52. Lo
que el motor ve es la trayectoria.

<img src="img/modelo_caso_joan.png"
style="width:4.33071in;height:3.01837in" />

Ficha de Joan en el prototipo: a la izquierda, grado y estado del
núcleo; a la derecha, el paquete listo para autorizar.

| **Qué encuentra el profesional de medicina**            | **Contenido preparado**                                                                                                                                                                                                                                                                                               | **Por qué (regla y fuente)**                                                                                                                 |
|----------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------|
| **Salida 2**                           | G3 alto, confirmado. SCORE2-Diabetes = 12,4 %.                                                                                                                                                                                                                                                                        | **\[MODELO\]** SCORE2-Diabetes; umbral 10–\<20 % **\[GUÍA\]** ESC 2023                                                                       |
| **Salida 1 · P3 · Medicina · 14 días** | Motivo principal: FGe 68 → 52 (−24 % en 6 meses), y dos más.                                                                                                                                                                                                                                                          | La prioridad es la de la regla más grave                                                                                                     |
| Botón **«Revisado: decidir»**          | Una sola ficha con cinco puntos: descenso del FGe mayor que la variabilidad esperada (buscar causa); descenso sostenido de −13,7 ml/min/1,73 m² al año; diabetes con enfermedad renal y sin iSGLT2 (valorar inicio: FGe 52, UACR 120 mg/g, sin intolerancia); HbA1c 7,4 % y LDL 105 mg/dL fuera de objetivo; PAS 136. | R1 **\[GUÍA\]** KDIGO 2024 · R4 **\[GUÍA\]** KDIGO 2012 · T1 **\[GUÍA\]** KDIGO 2024 rec. 3.7.1 · K1, K3 **\[GUÍA\]** ESC 2024, ADA, ESC/EAS |
| Botón **«Autorizar petición»**         | Creatinina con FGe, UACR y potasio. Opcional: Lp(a), una vez en la vida.                                                                                                                                                                                                                                              | R1 confirmar el descenso · C2 cronicidad **\[GUÍA\]** KDIGO 2024                                                                             |
| Botón **«Registrar en la historia»**   | Añadir a la lista de problemas: enfermedad renal crónica G3a A2.                                                                                                                                                                                                                                                      | Q5a **\[GUÍA\]** KDIGO 2024: dos determinaciones separadas más de 90 días                                                                    |
| **«Añadir al próximo contacto»**       | Consejo breve de estilo de vida (conductas 69/100). Sin cita propia.                                                                                                                                                                                                                                                  | E3 **\[MODELO\]** Life’s Essential 8                                                                                                         |

Al autorizar, la petición pasa a «en curso» y no se vuelve a proponer.
Cuando llega el resultado, el motor lo lee esa noche y la propuesta
desaparece o da paso a la siguiente. **María** (datos de hace más de 12
meses) recibe una petición y una cita de enfermería, no una propuesta de
estatina: sin dato vigente no hay propuesta de tratamiento. **Pilar**
(núcleo 3/10, no clasificable) recibe petición y cita para completar el
núcleo e intervención de estilo de vida.

# 6. Protocolo de validación: cómo se enfrenta el motor a los datos

Un motor de reglas basado en guías no se valida como un modelo
predictivo. SCORE2 ya está validado por sus autores; lo que hay que
demostrar son cinco cosas distintas, cada una con su prueba. Las cuatro
primeras se ejecutan con una orden (cardioradar validar) y reescriben
docs/VALIDACION.md.

| **Nivel**                      | **Pregunta**                                                        | **Contra qué se enfrenta**                                                                                                                   | **Resultado hoy**                                                                                                                                              | **Criterio de aceptación**                                                                           |
|--------------------------------|---------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------|
| **1 · Verificación**           | ¿Calcula lo que dicen las fuentes?                                  | Los 4 ejemplos publicados de SCORE2; 12 comprobaciones de coherencia; 25.800 filas públicas con la clasificación KDIGO etiquetada            | SCORE2 4/4 exactos; coherencia 12/12; KDIGO 100,0 % de acuerdo                                                                                                 | 100 %: cualquier discrepancia es un error de código                                                  |
| **2 · Propiedades del diseño** | ¿Se cumple el diseño con cualquier paciente?                        | 8 propiedades sobre el cupo de 1.500 pacientes: 21.130 comprobaciones                                                                        | 8/8 sin fallos. La primera ejecución encontró 3 defectos de diseño, ya corregidos                                                                              | 0 fallos                                                                                             |
| **3 · Datos ajenos**           | ¿Se comporta con sentido en datos que no hemos generado?            | Dos conjuntos públicos: 7.000 filas con etiqueta de evento cardiovascular y 1.750 pacientes con 4 visitas                                    | Grado frente a etiqueta: AUC 0,63 (edad sola 0,58). Con señal renal al mes 12, etiqueta de progresión al mes 18 en el 20,6 % frente al 11,2 %                  | Exploratorio: son datos sintéticos, sin criterio de aceptación                                       |
| **4 · Sensibilidad**           | ¿Cuánto dependen las salidas de nuestras decisiones **\[DISEÑO\]**? | Se mueve cada parámetro y se cuenta cuántos pacientes cambian                                                                                | Vigencia de 12 a 24 meses: cambia la prioridad del 8,4 %. Región moderada en vez de baja: cambia el grado del 15,4 %. Umbral de FGe 25 % en vez de 20 %: 0,1 % | Documentar; decide el equipo clínico                                                                 |
| **5 · Validación clínica**     | ¿Coincide con lo que harían los profesionales de medicina y de enfermería?             | Panel de 30 casos (10 por marco) a doble ciego; 30 pacientes contra la calculadora oficial de la ESC; modo sombra de 4 semanas; cohorte real | **Pendiente.** Es el trabajo hasta el Checkpoint 3 y después                                                                                                   | κ ponderado ≥0,6 en prioridad; 100 % de los P4 detectados; diferencia ≤0,1 puntos con la calculadora |

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr class="header">
<th><p><strong>Lectura honesta de los resultados (para decirla tal cual
al jurado)</strong></p>
<p>• Los tres conjuntos públicos son <strong>sintéticos</strong>. Sirven
para verificar el código y ensayar el protocolo; <strong>no son una
validación clínica</strong>.</p>
<p>• El AUC de 0,63 es modesto y el orden no es monótono en los grados
bajos (G1: 35,2 % con 159 filas; G2: 23,8 %; G4: 56,2 %). El grado ESC
es una categoría, no una probabilidad, y la etiqueta usa variables que
el grado no mira.</p>
<p>• En el corte temporal, los pacientes con señal acaban etiquetados
como progresión casi el doble de veces, pero su FGe medio no cae más en
los seis meses siguientes (−1,0 frente a −2,3). Es regresión a la media
y, en datos sintéticos, no se puede separar del ruido. No lo presentamos
como prueba de anticipación.</p>
<p>• El control de calidad sí aporta algo comprobable: en ese conjunto,
el 69,1 % de las 7.000 visitas trae un FGe que no corresponde a su
creatinina, y el motor lo detecta y lo retira.</p>
<p>• El cupo de ejemplo no está calibrado: sus cifras describen el
comportamiento del motor, <strong>no predicen la carga de un
centro</strong>.</p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

**Cómo se contrasta con nuestra base de datos (tres órdenes):**

- cardioradar diagnosticar --pacientes pacientes.csv --seguimiento
  seguimiento.csv dice qué columnas reconoce el motor y cuáles no. Lo
  que no reconozca se añade como alias en config/mapeos/equipo.json, sin
  tocar código.

- cardioradar evaluar … --salida resultados.csv deja una fila por
  paciente con grado, confianza, prioridad, reglas activas y paquete
  preparado, para revisarlo en una hoja de cálculo.

- cardioradar validar … repite los niveles 1, 2 y 4 sobre nuestro cupo
  y reescribe el informe. Si nuestra base trae alguna etiqueta de
  desenlace, el nivel 3 se repite con el mismo guion.

# 7. El código: qué hay hecho y por qué está bien construido

- **El conocimiento clínico es configuración, no código.** Tres
  archivos: marcadores.json (23 marcadores, nivel, unidad, rango
  plausible, LOINC), parametros.json (54 parámetros con etiqueta, fuente
  y enlace) y protocolo.json (49 reglas). el equipo clínico puede revisar y
  corregir un umbral o un texto sin leer Python.

- **Capas separadas.** Adaptadores de datos → control de calidad →
  modelos publicados (SCORE2, SCORE2-OP, SCORE2-Diabetes, KDIGO, LE8) →
  grado → reglas → protocolo → planificador → bandeja con auditoría. El
  motor solo usa la biblioteca estándar de Python.

- **Añadir una regla son tres pasos:** una entrada en protocolo.json,
  una función de pocas líneas y su prueba. La documentación se regenera
  sola.

- **Determinista y sin estado.** Mismos datos, misma salida, comprobado.
  No hay aprendizaje automático que explicar ni que derive.

- **64 pruebas automáticas** y ejecución en cada cambio (integración
  continua preparada). Comprobado en Python 3.10, 3.12 y 3.14.

- **Interfaz** en Streamlit: bandeja de la semana, ficha del paciente,
  cupo, validación y protocolo. Sirve de demo y de maqueta funcional.

- **Interoperabilidad:** exportación de referencia a FHIR R4
  (RiskAssessment, ServiceRequest con LOINC, Task). No se ha validado
  contra un servidor.

<img src="img/modelo_bandeja.png"
style="width:5.31496in;height:4.28418in" />

Bandeja de la semana sobre el cupo de ejemplo (1.500 pacientes
sintéticos): lo que cabe, lo que espera ordenado y lo oportunista.

# 8. Pendiente

- Contrastar 10 pacientes por modelo con la calculadora oficial de la ESC (SCORE2-Diabetes es el que falta).
- Validación clínica: panel de 30 casos a doble ciego con profesionales de medicina y enfermería.
- Fijar con el equipo clínico la vigencia del dato y el tope semanal por profesional.
- Validar la exportación FHIR contra un servidor de pruebas.

# 9. Referencias

1.  ESC 2021 – Prevención cardiovascular (SCORE2 y SCORE2-OP, umbrales
    por edad, regiones de riesgo, cribado sistemático y oportunista).
    https://academic.oup.com/eurheartj/article/42/34/3227/6358713

2.  SCORE2 Working Group, Eur Heart J 2021 – Modelo y ejemplos
    resueltos. https://pmc.ncbi.nlm.nih.gov/articles/PMC8248998/

3.  Hageman et al., Eur Heart J 2022 – Coeficientes y recalibración de
    SCORE2. https://academic.oup.com/eurheartj/article/43/3/241/6433491

4.  SCORE2-OP Working Group, Eur Heart J 2021 – Modelo para mayores de
    70 años. https://pmc.ncbi.nlm.nih.gov/articles/PMC8248997/

5.  SCORE2-Diabetes – Material suplementario con coeficientes.
    https://pmc.ncbi.nlm.nih.gov/articles/instance/10361012/bin/supplementary_material.pdf

6.  ESC 2023 – Enfermedad cardiovascular en diabetes.
    https://academic.oup.com/eurheartj/article/44/39/4043/7238227

7.  ESC 2024 – Hipertensión.
    https://academic.oup.com/eurheartj/article/45/38/3912/7741010

8.  ESC/EAS 2019 – Dislipemias (objetivos de LDL, no-HDL y ApoB).
    https://academic.oup.com/eurheartj/article/41/1/111/5556353

9.  KDIGO 2024 – Enfermedad renal crónica.
    https://kdigo.org/wp-content/uploads/2024/03/KDIGO-2024-CKD-Guideline.pdf

10. KDIGO 2012 – Definición de progresión rápida.
    https://kdigo.org/wp-content/uploads/2017/02/KDIGO_2012_CKD_GL.pdf

11. ADA – Standards of Care in Diabetes.
    https://professional.diabetes.org/standards-of-care

12. EAS 2022 – Consenso sobre Lp(a).
    https://eas-society.org/wp-content/uploads/2024/01/ehac361.pdf

13. AHA 2022 – Life’s Essential 8.
    https://www.ahajournals.org/doi/10.1161/CIR.0000000000001078

14. ESC 2021 – Insuficiencia cardiaca (NT-proBNP, potasio).
    https://academic.oup.com/eurheartj/article/42/36/3599/6358045

15. Wilson et al., BMJ 2021 – Ensayo ELAIA-1 de alertas electrónicas.
    https://pmc.ncbi.nlm.nih.gov/articles/PMC8034420/

16. MDCG 2019-11 – Clasificación del software sanitario.
    https://health.ec.europa.eu/system/files/2020-09/md_mdcg_2019_11_guidance_en_0.pdf

17. LOINC – Códigos de laboratorio y constantes. https://loinc.org/

18. Conjunto público con clasificación KDIGO (Kaggle).
    https://www.kaggle.com/datasets/amirayaa/ckd-classification-kdigo-2026-clinical-staging

19. Conjunto público con etiqueta de evento cardiovascular (Kaggle).
    https://www.kaggle.com/datasets/datcolabssnet/chronic-kidney-disease-mace-dataset

20. Conjunto público de historia clínica con 4 visitas (Kaggle).
    https://www.kaggle.com/datasets/zara2099/chronic-disease-ehr-dataset
