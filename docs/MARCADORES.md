# Los 23 marcadores: núcleo y complementarios

Generado desde `config/marcadores.json`. No editar a mano.

**Núcleo (1-12).** Marcadores 1-12. Si falta uno exigible para el perfil del paciente, el motor lo trata como brecha: propone obtenerlo y, si es entrada del grado, baja la confianza. Nunca se asume normal.

**Complementarios (13-23).** Marcadores 13-23. Si están disponibles, afinan la valoración. Su ausencia no genera actuaciones, penalizaciones ni avisos.

## Núcleo

| N.º | Marcador | Unidad | Para qué lo usa el motor | Si falta | Fuente | Origen |
|---|---|---|---|---|---|---|
| 1 | Edad | — | Elige el modelo (SCORE2 40-69, SCORE2-OP >=70, SCORE2-Diabetes) y la banda de umbrales. | Sin edad no se evalúa al paciente (error de datos). | SCORE2 | Modelo validado |
| 2 | Sexo | — | Coeficientes del modelo y ecuación de FGe. | Sin sexo no se evalúa al paciente (error de datos). | SCORE2 | Modelo validado |
| 3 | Tabaquismo | — | Fumador actual sí/no en el modelo; puntuación LE8 en la entrevista. | Grado no clasificable; se propone registrar el dato en consulta de enfermería. | SCORE2; LE8 | Modelo validado |
| 4 | Presión arterial (PAS + PAD) | mmHg | Entrada del modelo; objetivo en tratados; >=140/90 sin diagnóstico se confirma fuera de consulta; >=180/110 es seguridad. | Grado no clasificable; se propone toma de PA en consulta de enfermería. | ESC 2024 HTA | Guía clínica |
| 5 | IMC | kg/m2 | Puntuación LE8 y contexto metabólico. No entra en el modelo de riesgo. | Se propone peso y talla en la próxima visita (no genera cita propia). | LE8 | Modelo validado |
| 6 | LDL-C | mg/dL | Objetivo según grado: G1 <116, G2 <100, G3 <70, G4 <55 mg/dL. | Se añade el perfil lipídico a la petición. | ESC/EAS 2019 | Guía clínica |
| 7 | HDL-C | mg/dL | Entrada del modelo y cálculo de no-HDL. | Grado no clasificable; perfil lipídico a la petición. | SCORE2 | Modelo validado |
| 8 | HbA1c | % | Sin diabetes: 5,7-6,4 prediabetes, >=6,5 confirmar. Con diabetes: entrada de SCORE2-Diabetes y control (<7,0 % por defecto). | Con diabetes: grado provisional y petición. Sin diabetes: petición si no hay cribado en 3 años. | ADA Standards | Guía clínica |
| 9 | Creatinina / FGe | ml/min/1,73 m2 | Categoría G1-G5, suelo de riesgo, entrada de SCORE2-Diabetes, cambio >20 % y pendiente anual. | Exigible en diabetes, HTA o ERC: grado provisional y petición. | KDIGO 2024 | Guía clínica |
| 10 | Cociente albúmina/creatinina (UACR) | mg/g | Categoría A1-A3, suelo de riesgo y duplicación. | Exigible en diabetes, HTA o ERC: grado provisional y petición. | KDIGO 2024 | Guía clínica |
| 11 | Colesterol total | mg/dL | Entrada del modelo; >310 mg/dL es suelo G3. | Grado no clasificable; perfil lipídico a la petición. | SCORE2; ESC 2021 | Guía clínica + modelo validado |
| 12 | Triglicéridos | mg/dL | Si >200 mg/dL el control lipídico usa ApoB o no-HDL en lugar de LDL. | Se añade el perfil lipídico a la petición. | ESC/EAS 2019 | Guía clínica |

## Complementarios

| N.º | Marcador | Unidad | Para qué lo usa el motor | Si falta | Fuente | Origen |
|---|---|---|---|---|---|---|
| 13 | Colesterol no-HDL | mg/dL | Se calcula (CT - HDL). Objetivo G2 <130, G3 <100, G4 <85 mg/dL cuando TG >200. | Sin efecto: no genera actuaciones ni reduce la confianza. | ESC/EAS 2019 | Guía clínica |
| 14 | ApoB | mg/dL | Si existe y TG >200 o hay diabetes, sustituye al LDL como indicador: G2 <100, G3 <80, G4 <65 mg/dL. | Sin efecto: no genera actuaciones ni reduce la confianza. Solo se sugiere (opcional) si TG >200 y ya hay una petición. | ESC/EAS 2019 | Guía clínica |
| 15 | Lp(a) | mg/dL o nmol/L | >=50 mg/dL (125 nmol/L) se muestra como modificador; >=180 mg/dL (430 nmol/L) es suelo G3. No se convierten unidades. | Sin efecto: no genera actuaciones ni reduce la confianza. Solo se sugiere (opcional, una vez en la vida) si ya hay una petición. | EAS 2022 | Guía clínica |
| 16 | Glucosa en ayunas | mg/dL | Solo se usa si falta HbA1c: 100-125 o >=126 mg/dL llevan a pedir HbA1c. | Sin efecto: no genera actuaciones ni reduce la confianza. | ADA Standards | Guía clínica |
| 17 | PCR ultrasensible | mg/L | Se muestra; sin regla automática. | Sin efecto: no genera actuaciones ni reduce la confianza. | Sin fuente publicada | Decisión del equipo, pendiente de validar |
| 18 | Perímetro abdominal | cm | Se muestra junto al IMC; sin regla propia. | Sin efecto: no genera actuaciones ni reduce la confianza. | Sin fuente publicada | Decisión del equipo, pendiente de validar |
| 19 | NT-proBNP | pg/mL | Si existe y es >=125 pg/mL, propone a medicina valorar insuficiencia cardiaca. | Sin efecto: no genera actuaciones ni reduce la confianza. Nunca se pide para completar el panel. | ESC IC 2021 | Guía clínica |
| 20 | ECG | — | En HTA debe constar al menos uno; si no consta se propone en la próxima visita de enfermería. | Solo en HTA: acción P1 oportunista. | ESC 2024 HTA | Guía clínica |
| 21 | Troponina ultrasensible | ng/L | Fuera del circuito preventivo: solo se muestra. | Sin efecto: no genera actuaciones ni reduce la confianza. | Sin fuente publicada | Decisión del equipo, pendiente de validar |
| 22 | Cistatina C (FGe creatinina-cistatina) | ml/min/1,73 m2 | Si existe, sustituye al FGe por creatinina. | Sin efecto: no genera actuaciones ni reduce la confianza. Solo se sugiere (opcional) con FGe 45-59 sin albuminuria. | KDIGO 2012-2024 | Guía clínica |
| 23 | GDF-15 | pg/mL | Solo se muestra. | Sin efecto: no genera actuaciones ni reduce la confianza. | Sin fuente publicada | Decisión del equipo, pendiente de validar |
