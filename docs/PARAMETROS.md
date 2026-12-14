# Parámetros del motor

Generado desde `config/parametros.json`. No editar a mano.

Origen: **guía clínica** (umbral publicado), **modelo validado** (coeficiente o corte de un modelo publicado) o **decisión del equipo** (pendiente de validar; la última columna explica por qué se eligió ese valor).

| Parámetro | Valor | Origen | Fuente o justificación |
|---|---|---|---|
| region_score2 | `baja` | Guía clínica | España pertenece al grupo de países de riesgo bajo en SCORE2 y SCORE2-OP (ESC 2021). Parámetro configurable por país. (https://academic.oup.com/eurheartj/article/42/34/3227/6358713) |
| vigencia_dias | `365` | Decisión del equipo (pendiente de validar) | Cadencia anual de control en ADA/KDIGO/ESC; se analiza la sensibilidad a 730 días |
| antiguedad_max_dias | `1095` | Decisión del equipo (pendiente de validar) | Un dato de más de 3 años no entra en ningún cálculo |
| persistencia_dias | `90` | Guía clínica | KDIGO: cronicidad = alteración durante al menos 3 meses (https://kdigo.org/wp-content/uploads/2024/03/KDIGO-2024-CKD-Guideline.pdf) |
| poblacion_diana_edad_min | `40` | Modelo validado | SCORE2 está validado a partir de 40 años (https://academic.oup.com/eurheartj/article/43/3/241/6433491) |
| nucleo_exigible | `{'tabaquismo': {'general': 'registrado'}, 'pas': {'general': 365}, 'imc': {'general': 1095, 'dm2': 365, 'hta': 365, 'erc': 365}, 'ct': {'general': 365}, 'hdl': {'general': 365}, 'ldl': {'general': 365}, 'tg': {'general': 365}, 'hba1c': {'general': 1095, 'dm2': 365}, 'fge': {'dm2': 365, 'hta': 365, 'erc': 365}, 'uacr': {'dm2': 365, 'hta': 365, 'erc': 365}}` | Guía clínica + Decisión del equipo (pendiente de validar) | Días máximos por perfil. Renal anual en diabetes (ADA), HTA (ESC 2024) y ERC (KDIGO). HbA1c de cribado cada 3 años sin diabetes (ADA). Resto: vigencia general (decisión del equipo). |
| score2_umbrales | `{'<50': [2.5, 7.5], '50-69': [5.0, 10.0], '>=70': [7.5, 15.0]}` | Guía clínica | ESC 2021: umbrales de riesgo alto y muy alto por edad (https://academic.oup.com/eurheartj/article/42/34/3227/6358713) |
| score2d_umbrales | `[5.0, 10.0, 20.0]` | Guía clínica | ESC 2023: <5 bajo, 5-<10 moderado, 10-<20 alto, >=20 muy alto (https://academic.oup.com/eurheartj/article/44/39/4043/7238227) |
| lpa_suelo | `{'mg/dL': 180, 'nmol/L': 430}` | Guía clínica | EAS 2022: Lp(a) muy elevada equivale a riesgo alto (https://eas-society.org/wp-content/uploads/2024/01/ehac361.pdf) |
| lpa_modificador | `{'mg/dL': 50, 'nmol/L': 125}` | Guía clínica | EAS 2022 (https://eas-society.org/wp-content/uploads/2024/01/ehac361.pdf) |
| factor_aislado | `{'ct': 310, 'ldl': 190, 'pas': 180, 'pad': 110}` | Guía clínica | ESC 2021: un factor muy elevado clasifica como riesgo alto (https://academic.oup.com/eurheartj/article/42/34/3227/6358713) |
| fge_cambio_pct | `20` | Guía clínica | KDIGO 2024 PP 2.1.3: un cambio de FGe >20 % supera la variabilidad esperada (https://kdigo.org/wp-content/uploads/2024/03/KDIGO-2024-CKD-Guideline.pdf) |
| fge_cambio_hemodinamico_pct | `30` | Guía clínica | KDIGO 2024 PP 2.1.4: >30 % tras iniciar un fármaco con efecto hemodinámico (https://kdigo.org/wp-content/uploads/2024/03/KDIGO-2024-CKD-Guideline.pdf) |
| fge_cambio_agudo_dias | `90` | Guía clínica + Decisión del equipo (pendiente de validar) | KDIGO define enfermedad renal aguda/subaguda como <3 meses; por debajo de 90 días el cambio es P4 (https://kdigo.org/wp-content/uploads/2024/03/KDIGO-2024-CKD-Guideline.pdf) |
| uacr_factor | `2` | Guía clínica | KDIGO 2024: duplicación de la albuminuria (https://kdigo.org/wp-content/uploads/2024/03/KDIGO-2024-CKD-Guideline.pdf) |
| fge_pendiente_rapida | `-5.0` | Guía clínica | KDIGO 2012: progresión rápida = descenso sostenido >5 ml/min/1,73 m2 al año (https://kdigo.org/wp-content/uploads/2017/02/KDIGO_2012_CKD_GL.pdf) |
| pendiente_min_puntos | `3` | Decisión del equipo (pendiente de validar) | Mínimo de valores para ajustar una pendiente |
| pendiente_min_dias | `365` | Decisión del equipo (pendiente de validar) | Mínimo de tiempo observado para hablar de descenso sostenido |
| horizonte_proyeccion_dias | `730` | Decisión del equipo (pendiente de validar) | Proyección lineal a 24 meses |
| hba1c_subida_puntos | `0.5` | Decisión del equipo (pendiente de validar) | Ascenso de HbA1c considerado relevante |
| hba1c_subida_ventana_dias | `400` | Decisión del equipo (pendiente de validar) | Ventana entre dos HbA1c |
| ldl_objetivo | `{'1': 116, '2': 100, '3': 70, '4': 55}` | Guía clínica | ESC/EAS 2019 (https://academic.oup.com/eurheartj/article/41/1/111/5556353) |
| no_hdl_objetivo | `{'2': 130, '3': 100, '4': 85}` | Guía clínica | ESC/EAS 2019 (https://academic.oup.com/eurheartj/article/41/1/111/5556353) |
| apob_objetivo | `{'2': 100, '3': 80, '4': 65}` | Guía clínica | ESC/EAS 2019 (https://academic.oup.com/eurheartj/article/41/1/111/5556353) |
| tg_cambia_indicador | `200` | Guía clínica | ESC/EAS 2019: con TG altos el LDL infraestima; usar ApoB o no-HDL (https://academic.oup.com/eurheartj/article/41/1/111/5556353) |
| hba1c_objetivo_defecto | `7.0` | Guía clínica | ADA Standards (https://professional.diabetes.org/standards-of-care) |
| hba1c_diagnostico | `6.5` | Guía clínica | ADA Standards: >=6,5 % en dos determinaciones (https://professional.diabetes.org/standards-of-care) |
| hba1c_prediabetes | `5.7` | Guía clínica | ADA Standards (https://professional.diabetes.org/standards-of-care) |
| glucosa_diagnostico | `126` | Guía clínica | ADA Standards (https://professional.diabetes.org/standards-of-care) |
| glucosa_prediabetes | `100` | Guía clínica | ADA Standards (https://professional.diabetes.org/standards-of-care) |
| pa_hta | `[140, 90]` | Guía clínica | ESC 2024 (https://academic.oup.com/eurheartj/article/45/38/3912/7741010) |
| pa_seguridad | `[180, 110]` | Guía clínica | ESC 2024 (https://academic.oup.com/eurheartj/article/45/38/3912/7741010) |
| pas_objetivo_tratado | `[130, 140]` | Guía clínica | ESC 2024: objetivo 120-129 si se tolera; >=140 no controlada (https://academic.oup.com/eurheartj/article/45/38/3912/7741010) |
| k_revision | `5.5` | Guía clínica | ESC IC 2021 (https://academic.oup.com/eurheartj/article/42/36/3599/6358045) |
| ntprobnp_umbral | `125` | Guía clínica | ESC IC 2021: umbral ambulatorio para descartar IC (https://academic.oup.com/eurheartj/article/42/36/3599/6358045) |
| post_inicio_dias | `28` | Guía clínica | KDIGO 2024: creatinina y potasio a las 2-4 semanas de iniciar IECA/ARA-II (https://kdigo.org/wp-content/uploads/2024/03/KDIGO-2024-CKD-Guideline.pdf) |
| post_estatina_dias | `84` | Guía clínica | ESC/EAS 2019: perfil lipídico a las 8 (±4) semanas de iniciar o ajustar (https://academic.oup.com/eurheartj/article/41/1/111/5556353) |
| fge_min_isglt2 | `20` | Guía clínica | KDIGO 2024 rec. 3.7.1 (https://kdigo.org/wp-content/uploads/2024/03/KDIGO-2024-CKD-Guideline.pdf) |
| uacr_isglt2 | `200` | Guía clínica | KDIGO 2024 rec. 3.7.1 (https://kdigo.org/wp-content/uploads/2024/03/KDIGO-2024-CKD-Guideline.pdf) |
| fge_discrepancia_pct | `20` | Decisión del equipo (pendiente de validar) | Diferencia entre FGe informado y CKD-EPI recalculado que obliga a verificar |
| ecuacion_fge | `ckd_epi_2009` | Decisión del equipo (pendiente de validar) | Ecuación usada solo para el control de coherencia; configurable (ckd_epi_2021) |
| matriz_retraso | `{'cortes': [1.0, 1.5, 2.0], 'bajo': [0, 1, 1, 2], 'alto': [0, 1, 2, 3]}` | Decisión del equipo (pendiente de validar) | Retraso = días desde el último control / intervalo recomendado |
| suelo_prioridad_por_grado | `{'4': 2}` | Decisión del equipo (pendiente de validar) | Con riesgo muy alto (G4), toda actuación pendiente tiene al menos prioridad P2 (30 días) y no queda como oportunista: en riesgo muy alto el control intensivo de los factores es prioritario (ESC 2021). Los grados sin suelo siguen la prioridad de cada regla |
| plazo_dias | `{'4': 2, '3': 14, '2': 30, '1': 90}` | Decisión del equipo (pendiente de validar) | Plazo máximo por prioridad. P1 es oportunista: se resuelve en el próximo contacto y no crea cita propia |
| silencio_descarte_dias | `90` | Decisión del equipo (pendiente de validar) | Tras descartar una propuesta con motivo, no se vuelve a proponer durante este periodo, salvo que llegue un dato nuevo |
| capacidad_semana_demo | `{'MED': 15, 'ENF': 25, 'ADM': 40}` | Decisión del equipo (pendiente de validar) | Valores de demostración; cada centro fija los suyos |
| le8_umbral | `[50, 80]` | Modelo validado | LE8: <50 bajo, 50-79 moderado, >=80 alto (https://www.ahajournals.org/doi/10.1161/CIR.0000000000001078) |
| seguridad_recencia_dias | `90` | Decisión del equipo (pendiente de validar) | Un valor de seguridad solo es P4 si tiene menos de 90 días; si es más antiguo y no hay control posterior, pasa a P3 |
| discordancia | `{'pas': {'abs': 30}, 'hba1c': {'abs': 1.5}, 'ldl': {'pct': 40}}` | Decisión del equipo (pendiente de validar) | Último valor frente a la mediana de los 3 o más valores previos del propio paciente. Solo empeoramientos. Antes de actuar, se repite. |
| discordancia_min_previos | `3` | Decisión del equipo (pendiente de validar) | Mínimo de valores previos para comparar con la trayectoria propia |
| pa_seguimiento_no_controlada_dias | `90` | Guía clínica | ESC 2024: control cada 1-3 meses hasta alcanzar el objetivo de PA (https://academic.oup.com/eurheartj/article/45/38/3912/7741010) |
| hba1c_intervalo_dias | `{'en_objetivo': 180, 'fuera_de_objetivo': 90}` | Guía clínica | ADA Standards: HbA1c al menos 2 veces al año en objetivo; trimestral si no (https://professional.diabetes.org/standards-of-care) |
| lipidos_tolerancia_pct | `5` | Decisión del equipo (pendiente de validar) | HDL + LDL no puede superar el colesterol total; se tolera un 5 % por redondeo y por LDL medido directamente |
| obesidad_imc | `30` | Guía clínica | Definición de obesidad de la OMS (IMC >=30 kg/m²); factor de riesgo mayor en ESC 2021 |
| captacion_activa | `con_diagnostico_o_factor_de_riesgo` | Guía clínica | ESC 2021, apartado 3.2: la evaluación sistemática se dirige a quien tiene algún factor de riesgo mayor; en población general sin factores conocidos no parece coste-efectiva y se recomienda el cribado oportunista. Por eso el núcleo incompleto es P2 (cita) con diagnóstico o factor de riesgo y P1 (próximo contacto) en el resto. (https://academic.oup.com/eurheartj/article/42/34/3227/6358713) |
