# Registro de Decisiones Técnicas — detalle completo

**Este es el archivo de detalle.** `decisions.md` tiene el índice, el resumen
corto de cada decisión y la lista de pendientes reales — es el que conviene
leer primero. Acá está el razonamiento completo de cada una: alternativa
descartada, cifras exactas, lección aprendida y código afectado. Mismos IDs que
`decisions.md`, en el mismo orden. Las decisiones superadas NO se borran.

---

## DEC-001: Dataset principal neobank-de-mmm (Kaggle)

**Área:** transversal | **Fase:** planificación | **Fecha:** 2026-10-10 | **Estado:** Vigente

**Decisión:** Usar `paolobaldriga/neobank-de-mmm` (Kaggle, CC BY-SA 4.0): 104 semanas, 8 canales, 10+ controles y el script generador (`neobank_de_dgp.py`) con todos los parámetros verdaderos.

**Alternativa descartada:** Meridian `geo_all_channels.csv`, un simulador propio, otros datasets de Kaggle (`mmm-weekly-data-geoindia`, `nafees2006/mmm-dataset`) y Conjura (datos reales de e-commerce).

**Por qué la descartamos:**

| Opción | Ground truth | Gasto por canal | Problema principal |
|---|---|---|---|
| neobank-de-mmm | Sí (script generador) | 8 canales | 4 descargas, poco validado por la comunidad |
| Meridian `geo_all_channels` | No (verificado: sin archivos de parámetros en el repo) | 5 canales | No permite medir recuperación de parámetros |
| Simulador propio | Sí | A elección | ~1 día de 7 para construirlo; el usuario lo rechazó |
| `mmm-weekly-data-geoindia` | Parcial | Solo impresiones | Sin gasto no hay ROI en euros |
| Conjura | No | Google/Meta/TikTok | Sin verdad conocida, sin TV |

**Conclusión:** Siempre elegir para un proyecto de validación de MMM un dataset con verdad conocida; si la descripción pública contradice al script generador, manda el script.

**Lección aprendida:** La descripción de Kaggle habla de tasas BCE 2%→4%→3,25% y de la crisis SVB (2023); el script usa −0,5%→2% y eventos 2021–2022. La documentación pública puede estar desactualizada respecto de los datos.

---

## DEC-002: DuckDB + dbt para preparar datos, Python para modelar

**Área:** transversal | **Fase:** planificación | **Fecha:** 2026-10-10 | **Estado:** Vigente

**Decisión:** Preparar los datos con SQL en DuckDB orquestado por dbt-duckdb (fuentes, staging, tests, marts) y usar Python (PyMC-Marketing) solo para modelar sobre la tabla final.

**Alternativa descartada:** Todo el flujo en pandas dentro de notebooks.

**Por qué la descartamos:** Con 104 filas pandas alcanza técnicamente, pero el aviso pide "Python, SQL" y "validar calidad de datos". dbt aporta tests declarativos y transformaciones versionadas; pandas no muestra SQL ni separa preparación de modelado.

**Conclusión:** Preferir que toda transformación de datos viva en un modelo dbt y que los notebooks solo lean tablas finales; si falta tiempo, este es el primer componente a recortar.

---

## DEC-003: Adaptar el pipeline ds-* a un MMM bayesiano

**Área:** transversal | **Fase:** planificación | **Fecha:** 2026-10-10 | **Estado:** Vigente

**Decisión:** Usar ds-01, ds-03/04/05 (variantes dbt), ds-documentar-decision y ds-readme; saltear ds-07 y ds-08; reemplazar ds-09 por modelado con PyMC-Marketing.

**Alternativa descartada:** Correr el pipeline completo ds-01 a ds-14 tal cual.

**Por qué la descartamos:** ds-08 es para clasificación binaria desbalanceada; ds-07 preselecciona con RFE, que no aplica a un modelo con adstock y saturación; ds-09 está orientado a scikit-learn y no cubre modelos bayesianos. ds-10 a ds-14 (despliegue) quedan fuera del alcance de una semana.

**Conclusión:** Nunca forzar una fase del pipeline que no corresponde al tipo de problema; registrar la fase salteada y el motivo.

---

## DEC-004: Ground truth sellado hasta ajustar el modelo

**Área:** evaluacion | **Fase:** planificación | **Fecha:** 2026-10-10 | **Estado:** Vigente

**Decisión:** Guardar `neobank_de_ground_truth.json` en `99_otros/ground_truth_SELLADO/` y no abrirlo hasta T8, después de ajustar el modelo.

**Alternativa descartada:** Consultar los parámetros verdaderos durante la especificación del modelo.

**Por qué la descartamos:** Mirar la verdad antes de ajustar sesga la elección de priors y especificación hacia la respuesta conocida, y la recuperación de parámetros deja de ser una validación. El propio JSON advierte: "Do not open this file before fitting your model".

**Conclusión:** Nunca usar el ground truth para elegir priors, controles o especificación; solo para evaluar un modelo ya ajustado.


**Nota posterior (T8, 2026-10-13):** el ground truth se abrió con OK del usuario, después de commitear las estimaciones de los dos modelos (`acc8d9c`, DEC-017).
---

## DEC-005: Descartar la columna `market` en staging

**Área:** importacion | **Fase:** T2 | **Fecha:** 2026-10-10 | **Estado:** Vigente

**Decisión:** `stg_neobank__weekly` no incluye `market`; además renombra `weekstart` a `week_start`. El resto de las 29 columnas pasan sin cambios.

**Alternativa descartada:** Conservar `market` por si se suman otros países.

**Por qué la descartamos:** `count(DISTINCT market) = 1` (siempre "DE") en las 104 filas: una columna constante no aporta información al modelo. Si se agrega otro país, la fuente cambia y el staging se revisa igual.

**Conclusión:** Si una columna es constante en toda la fuente, excluirla en staging y documentar el conteo que lo demuestra.

**Código afectado:** `dbt/models/staging/stg_neobank__weekly.sql`.

---

## DEC-006: Severidad de los tests de calidad

**Área:** calidad-datos | **Fase:** T3 | **Fecha:** 2026-10-10 | **Estado:** Vigente

**Decisión:** 23 tests con severidad `error` (clave primaria `week_start`, `not_null` en KPI y 8 medios, dummies en {0,1}, gasto ≥ 0, `first_deposit ≤ kyc_completed`, calendario semanal continuo en lunes) y 1 test `warn` (semanas con gasto atípico).

**Alternativa descartada:** Todos los tests en `warn`, o el test de outliers en `error`.

**Por qué la descartamos:** Una semana duplicada, un gasto negativo o un hueco en el calendario invalidan el MMM (la serie de adstock se corre); deben frenar el build. Un gasto atípico es plausible (cambios de presupuesto) y no invalida el dato: frenar el build por eso bloquearía sin motivo. Resultado actual: PASS=24 (1 modelo + 23 tests), WARN=1 (7 semanas), ERROR=0, idéntico en dos corridas.

**Conclusión:** Siempre `error` para lo que vuelve imposible o inválido el análisis; `warn` para lo sospechoso pero plausible.

**Código afectado:** `dbt/models/staging/_stg__models.yml`, `dbt/tests/*.sql`.

---

## DEC-007: Outliers de gasto se marcan, no se corrigen

**Área:** calidad-datos | **Fase:** T3 | **Fecha:** 2026-10-10 | **Estado:** Vigente

**Decisión:** Agregar `is_suspect_media_outlier` en staging (regla 1,5×IQR sobre Google Brand, Apple Search, TikTok y OOH). Marca 7 de 104 semanas (6,7%); los valores no se modifican.

**Alternativa descartada:** Recortar (winsorizar) o eliminar esas semanas.

**Por qué la descartamos:** Las 7 semanas coinciden con cambios de presupuesto planificados: TikTok en semanas 77–78 (ventana de refuerzo 75–85), OOH en la semana 57 (refuerzo 50–60) y Brand/Apple a fines de 2022 por la rampa de crecimiento. En un MMM esa variación es la que permite identificar el efecto de cada canal: recortarla destruye información.

**Conclusión:** Nunca recortar ni borrar gasto atípico en staging; marcarlo con un flag y decidir en modelado con evidencia.

**Lección aprendida:** Los ceros de gasto (TikTok 64 semanas, TV 68, Meta 44, OOH 36, UAC 35) son semanas apagadas, no faltantes. Imputarlos inventaría pauta inexistente.

**Código afectado:** `dbt/models/staging/stg_neobank__weekly.sql` (CTEs `fences` y `flagged`), `dbt/tests/warn_media_outlier_weeks.sql`.

---

## DEC-008: El warehouse no imputa ni winsoriza

**Área:** calidad-datos | **Fase:** T3 | **Fecha:** 2026-10-10 | **Estado:** Vigente

**Decisión:** Staging solo valida y marca: no hay imputación, recorte, normalización ni escalado. Hoy no hay nulos (0% en 30 columnas), así que nada queda pendiente de imputar.

**Alternativa descartada:** Imputar, winsorizar y escalar en staging.

**Por qué la descartamos:** Son decisiones de modelado: dependen del corte temporal de validación y PyMC-Marketing escala internamente las variables. Hacerlo en el warehouse ocultaría la señal estacional y mezclaría preparación con modelado.

**Conclusión:** Nunca imputar, winsorizar ni escalar en staging o intermediate; hacerlo en la fase de modelado, con corte temporal.

---

## DEC-009: Excluir del modelo variables post-tratamiento y proxies de tendencia

**Área:** seleccion-variables | **Fase:** T4 | **Fecha:** 2026-10-12 | **Estado:** Vigente

**Decisión:** No usar como variables explicativas `first_deposit`, `mau_delta` ni `referral_count`. El target es `kyc_completed`.

**Alternativa descartada:** Incluirlas como controles porque se correlacionan con las altas (`referral_count` r = 0,48 con las altas de la misma semana).

**Por qué la descartamos:** `first_deposit` y `mau_delta` ocurren después del registro y dependen de él (variables post-tratamiento): explicarían el resultado con el propio resultado. `referral_count` tiene r = 0,91 con la tendencia temporal y su correlación con las altas cae a entre −0,17 y 0,06 al quitar la tendencia: no aporta señal semana a semana y competiría con la tendencia por el mismo crecimiento.

**Conclusión:** Nunca incluir como control una variable que ocurre después del target o que es casi una copia de la tendencia; comprobar siempre su correlación sin tendencia antes de aceptarla.

**Código afectado:** `analysis/sql/eda/09_q5_referral_lead_lag.sql`; selección de columnas del mart en T5.

---

## DEC-010: Holdout temporal de 13 semanas y mart de modelado

**Área:** modelado | **Fase:** T5 | **Fecha:** 2026-10-12 | **Estado:** Vigente

**Decisión:** El mart `mart_mmm__weekly` marca con `is_holdout` las últimas 13 semanas (2022-10-03 a 2022-12-26) y agrega `time_index` (0..103) como tendencia explícita. El holdout solo mide error de predicción; las estimaciones finales y la comparación con el ground truth se hacen reajustando con las 104 semanas.

**Alternativa descartada:** Holdout de 8 semanas, validación rodante con varios cortes, o selección aleatoria de semanas.

**Por qué la descartamos:** 13 semanas son un trimestre, la unidad de planificación de presupuesto, y el 12,5% de los datos: deja 91 semanas para aprender. 8 semanas dan una evaluación más ruidosa. La validación rodante exige ajustar el modelo bayesiano varias veces (minutos cada uno) dentro de un plazo de una semana. Un corte aleatorio usaría el futuro para predecir el pasado. Costo aceptado: el holdout es el tramo más alto de la serie (media 22.424 vs 18.644 en entrenamiento, +20%) e incluye 2 semanas de Navidad, así que el error será mayor que en el resto.

**Conclusión:** En series de tiempo, siempre validar con las semanas finales, nunca con un corte aleatorio; usar el holdout solo para medir predicción y reajustar con todos los datos para estimar efectos.

**Código afectado:** `dbt/models/marts/mart_mmm__weekly.sql`, `dbt/models/marts/_marts__models.yml`, `dbt/tests/assert_mart_holdout_is_last_quarter.sql`.

---

## DEC-011: Sin compilador g++; el entorno se usa siempre activado

**Área:** setup | **Fase:** T6 | **Fecha:** 2026-10-12 | **Estado:** Vigente

**Decisión:** No se instala g++ en `mmm_argentina`. PyTensor 3.3.3 compila los grafos con Numba (`pytensor.function` usa `NumbaLinker` con `linker=auto`), así que el aviso "g++ not available" solo indica que el backend C no está disponible. Todo script, notebook o kernel se ejecuta con el entorno activado (`conda activate mmm_argentina`), porque MKL necesita `Library\bin` en el PATH.

**Alternativa descartada:** Instalar un compilador MinGW desde conda-forge (`m2w64-toolchain` o similar) para habilitar el backend C; o esquivar el error pasando `blas_cores=None` a `pm.sample`.

**Por qué la descartamos:** El compilador no resuelve el fallo observado: `pm.sample` cortaba con `OSError: WinError 0xc06d007f` en `threadpoolctl` al consultar los hilos de `mkl_rt.3.dll`. Se reprodujo aislado: cargar `mkl_rt.3.dll` sin `Library\bin` en el PATH falla; con el PATH devuelve 4 hilos. Con el PATH de un entorno activado, un modelo de prueba (Normal con 100 observaciones) muestreó 4 cadenas × 1.000 draws en 11 s con r-hat 1,00 y ESS > 3.800. `blas_cores=None` evitaría el síntoma pero deja una DLL que falla al cargar. Instalar un toolchain agrega cientos de MB para un backend que no se usa.

**Conclusión:** Diagnosticar el error real antes de instalar lo que sugiere un warning. Los entornos conda en Windows se usan activados; un `python.exe` invocado por ruta no carga las DLL de `Library\bin`.

**Pendiente asociado:** `numpy` 2.4.6 instalado por pip (pymc-marketing exige `numpy<2.5`) convive con numpy 2.5.3 de conda (MKL); hay dos BLAS cargados (OpenBLAS de numpy y MKL). `pip check` no reporta conflictos; se revisa si aparece otro error de DLL.

**Código afectado:** ninguno (configuración del entorno). Verificación en `odd/tasks/mmm-neobank.md` (T6).

---

## DEC-012: Especificación del MMM base

**Área:** modelado | **Fase:** T6 | **Fecha:** 2026-10-12 | **Estado:** Vigente

**Decisión:** El MMM base (PyMC-Marketing 1.2.0, `pymc_marketing.mmm.MMM`) usa:
- Target `kyc_completed`; 8 canales (7 en euros + `tv_grp` en GRP).
- `GeometricAdstock(l_max=8)` con prior por defecto `Beta(1, 3)`.
- `LogisticSaturation()` con `saturation_lam` por defecto `Gamma(3, 1)`.
- `yearly_seasonality=2` (4 términos de Fourier), sin `sin52`/`cos52`.
- Controles: `trend` (= `time_index` / 103), `is_xmas`, `covid_digital_dummy`, `ukraine_shock_dummy`, `competitor_campaign`, `regulatory_update_dummy`, `ecb_hike_dummy`.
- Priors: intercepto `Normal(0,5; 0,2)`; `saturation_beta` `HalfNormal(σ = 0,25)` y `σ = 0,1` para `google_brand_spend` y `apple_search_spend`; `gamma_control` `Normal(0; 0,5)`; `gamma_fourier` `Laplace(0; 0,2)`; ruido `HalfNormal(0,2)`.
- Muestreo: 4 cadenas, 1.000 de calentamiento, 1.000 guardadas, `target_accept=0.99`, semilla 42.
- Ajuste con 91 semanas → evaluación en 13 de holdout → reajuste con 104.

**Alternativa descartada:**
1. Priors de canal σ = 0,5 (Brand y Apple 0,2), la propuesta inicial.
2. Saturación Hill.
3. Controles macro (BCE, GfK, desempleo, DAX), temperatura, Google Trends y ranking de la app.
4. `target_accept=0.90` y `0.97`.

**Por qué la descartamos:**
1. El prior predictive check (escala del modelo: 1 = mejor semana de entrenamiento, 24.494 altas; media observada 0,76) dio una mediana simulada de 1,6 con σ = 0,5/0,2; con 0,25/0,1 queda cerca de 1. La suma de 8 efectos máximos de hasta 0,5 cada uno superaba lo plausible.
2. Hill tiene 3 parámetros por canal; con 91 semanas la logística (2) ya queda poco informada (en el prototipo `saturation_lam` ≈ su prior).
3. El ranking de la app es consecuencia de las altas (post-tratamiento); Google Trends puede ser generado por la propia pauta (mediador); temperatura y dummies de estación duplican la estacionalidad de Fourier; BCE y GfK solo correlacionan por la tendencia compartida (EDA Q4) y competirían con `trend`; el DAX no tiene un camino causal claro.
4. Con 0,90 el prototipo tuvo 8 divergencias sobre 4.000 muestras. Con 0,97 el ajuste de 91 semanas quedó en cero, pero el de 104 tuvo 1. Con 0,99 el de 104 mantiene 1 divergencia (0,025%), en una sola cadena y sin ningún parámetro de canal fuera de los percentiles 3–97: es aislada, no un embudo sistemático. Se acepta en el modelo base con r-hat 1,003 y ESS > 1.600, y se revisa en T8.

**Resultados:** MAPE de entrenamiento 8,5% (R² 0,52), MAPE de holdout 11,7%, modelo de 104 semanas 8,7%. Los medios explican ~36% de las altas. La posterior de `saturation_beta` de Brand y Apple Search es igual al prior (relación de desvíos posterior/prior 0,93 y 0,97, contra 0,39–0,61 en el resto): su atribución (~7% cada uno) sale del prior. `adstock_alpha` queda cerca de su prior (medias 0,23–0,42 vs 0,25).

**Conclusión:** Los controles se eligen por su rol causal (confusor sí; mediador o consecuencia no). Todo prior se valida con un prior predictive check antes de ajustar, y se corrige ahí, nunca después de ver el ajuste. Los controles no se escalan automáticamente: llevarlos a la escala 0–1.

**Código afectado:** `03_notebooks/03_MMM_Base.ipynb`; `06_resultados/modelado/` (figuras T6_01–T6_06, métricas y contribuciones). Los modelos no se guardan: el entorno no tiene backend NetCDF (`h5netcdf`/`netCDF4`); con la misma semilla, el reajuste es reproducible.

---

## DEC-013: Lift test simulado con un laboratorio ciego

**Área:** evaluacion | **Fase:** T7 | **Fecha:** 2026-10-12 | **Estado:** Vigente

**Decisión:** El experimento de calibración es un *go-dark* de Google Brand: `google_brand_spend` = 0 durante 8 semanas nuevas (2023-01-02 a 2023-02-20), con el resto de los canales, controles, estacionalidad, tendencia y ruido siguiendo el proceso del script generador. Lo simula un agente separado ("laboratorio ciego") que sí lee `neobank_de_dgp.py`. El laboratorio entrega solo las 8 semanas observadas (`02_datos/01_Originales/experimento_brand_off_2023.csv`, mismas 31 columnas que el CSV original). Su script queda en `99_otros/ground_truth_SELLADO/laboratorio/lab_brand_go_dark.py`. El analista no ve parámetros, contrafactual ni diferencia entre escenarios.

**Alternativa descartada:** (B) suponer el efecto de Brand; (C) simular el experimento en T8, después de abrir el ground truth; simular el apagado dentro de 2021–2022.

**Por qué la descartamos:** (B) calibraría el modelo con un supuesto propio y la comparación de T8 perdería sentido. (C) obliga a ver los parámetros verdaderos antes de construir el modelo calibrado, lo que puede sesgarlo. Un apagado dentro del período observado permitiría restar la semana original (Brand prendido) menos la simulada (Brand apagado) con el mismo ruido y obtener el efecto exacto, algo imposible en un experimento real. Con semanas nuevas y ruido nuevo (semilla propia del laboratorio), el efecto hay que estimarlo como en la práctica: comparando lo observado contra lo que se esperaba sin el experimento.

**Controles del laboratorio:** las 104 semanas regeneradas coinciden con el CSV original en las 31 columnas (diferencia máxima de `kyc_completed` = 0). Las 8 semanas continúan los procesos del script (medios, macro, calendario, arrastre de las últimas semanas de 2022). `gfk_consumer_confidence` y `ecb_deposit_rate_pct` siguen las reglas del script más allá de su tabla (valor plano y último valor, respectivamente). No se copió ninguna variable de 2022.

**Conclusión:** Cuando la validación depende de una verdad sellada, separar roles: quien genera los datos del experimento no informa la verdad, y quien analiza solo recibe lo que daría un experimento real.

**Código afectado:** `02_datos/01_Originales/experimento_brand_off_2023.csv` (gitignored, `*.csv`); `99_otros/ground_truth_SELLADO/laboratorio/lab_brand_go_dark.py`.

---

## DEC-014: Efecto de Brand con una serie de tiempo interrumpida hecha en PyMC

**Área:** evaluacion | **Fase:** T7 | **Fecha:** 2026-10-12 | **Estado:** Vigente

**Decisión:** El efecto del go-dark de Brand (DEC-013) se estima en `03_notebooks/04_Lift_Test_Brand.ipynb` con una regresión bayesiana en PyMC 6.3.2:
- Entrenamiento en las 104 semanas, con Brand prendido.
- Variables: `trend` (= `time_index`/103), `sin52`, `cos52`, armónico semestral, 7 dummies de eventos y los otros 7 canales divididos por su máximo.
- Priors: intercepto `Normal(0,6; 0,3)`, coeficientes `Normal(0; 0,3)`, ruido `HalfNormal(0,2)`, en escala de la mejor semana.
- Proyección a las 8 semanas de 2023: efecto = contrafactual − observado.
- Brand no entra como variable: al estar siempre prendido, su aporte queda en la base del modelo, así que la proyección representa "Brand como siempre".
- Efecto principal: semanas 2 a 8. Tabla para la T8: `x` = 23.204 (gasto medio de las últimas 13 semanas), `delta_x` = −23.204, `delta_y` = −4.542, `sigma` = 1.463.

**Alternativa descartada:** CausalPy (`InterruptedTimeSeries`) en este entorno o en un entorno aparte; usar las 8 semanas como efecto principal.

**Por qué la descartamos:** Instalar CausalPy 0.9.0 en `mmm_argentina` bajaría pymc 6.3.2 → 5.28.5, pytensor 3.3.3 → 2.38.3 y arviz 1.3 → 0.23 (verificado con `pip install --dry-run`), y rompería PyMC-Marketing 1.2.0. El entorno aparte se descartó por decisión del usuario: el método a mano es el mismo que aplica CausalPy y deja visible cada pieza. La semana 1 todavía recibe el arrastre de diciembre: su efecto es −1.058 (intervalo de −5.381 a +3.255). Incluirla baja el promedio a 3.842 y mezcla la transición con el efecto estable que compara `add_lift_test_measurements` (curva de saturación en `x` vs `x + delta_x`).

**Evidencia:**
- Placebo (entrenar 0–95, predecir 96–103, sin intervención): −1.061 altas por semana, 90% de −3.640 a +1.531.
- Experimento: r-hat máximo 1,004, ESS > 1.800, 0 divergencias.
- Efecto en semanas 2–8: 4.542 por semana (90% de 2.171 a 6.972; desvío 1.463), 17,2% del contrafactual, 196 altas por cada 1.000 € semanales.
- Con las 8 semanas: 3.842 (de 1.588 a 6.142).
- El MMM base atribuía a Brand 1.392 por semana (de 88 a 3.771): el experimento da 3,3 veces más.

**Conclusión:** Validar todo estimador contrafactual con una prueba placebo antes de leer el efecto. Cuando dos dependencias no conviven, resolver el método con las herramientas del entorno o aislarlo; nunca degradar el entorno principal. El experimento corrige el prior conservador de un canal que siempre está prendido.

**Límites:** una sola serie, sin grupo de control; el contrafactual extrapola tendencia y estacionalidad aprendidas con dos eneros; los otros canales entran de forma lineal.

**Nota posterior (T8, 2026-10-13):** contra el ground truth, el efecto real de Brand en las semanas 2–8 es de 1.258 altas por semana. La estimación (4.542) lo sobrestimó 3,6 veces y la verdad quedó fuera de su intervalo del 90%. El error de 3.284 se descompone en contrafactual demasiado alto (+2.098) y ruido desfavorable (+1.185). El placebo, con un intervalo de unas ±2.600 altas, no podía detectar un sesgo de ese tamaño. La decisión de método se mantiene; el resultado queda corregido por DEC-017.

**Código afectado:** `03_notebooks/04_Lift_Test_Brand.ipynb`; `06_resultados/experimento/` (figuras T7_01–T7_03, `lift_test_brand.csv` y `T7_weekly_effect.csv`, gitignored).

---

## DEC-015: README público y aprendizajes personales separados

**Área:** transversal | **Fase:** documentación | **Fecha:** 2026-10-12 | **Estado:** Vigente

**Decisión:** Dos documentos con públicos distintos:
- `README.md` (versionado, español neutro): hallazgos clave, problema y enfoque, tabla de decisiones con evidencia y DEC, resultados, estructura, cómo reproducir, limitaciones.
- `APRENDIZAJES.md` (en `.gitignore`, verificado con `git check-ignore`): el proyecto en 8 líneas, trucos de SQL, dbt y PyMC, 10 preguntas probables de entrevista y errores propios corregidos. Enlaza a `lessons.md` en vez de duplicarlo.

**Alternativa descartada:** un único README con secciones de aprendizaje; una primera versión larga del README (decisiones en párrafos, árbol de carpetas completo) y de APRENDIZAJES (40 preguntas).

**Por qué la descartamos:** el lector del README (reclutador o entrevistador) necesita evidencia del criterio, no el proceso de estudio. Las versiones largas se recortaron a pedido del usuario: decisiones en una tabla con su porqué y su cifra, y solo las 10 preguntas más probables para un puesto de MMM.

**Conclusión:** separar documentación pública y personal; en la pública, cada cifra sale de un archivo del proyecto (informes, decisiones, salidas de notebooks).

**Código afectado:** `README.md`, `APRENDIZAJES.md`, `.gitignore`.

---

## DEC-016: MMM calibrado solo con el lift test

**Área:** modelado | **Fase:** calibración (T8) | **Fecha:** 2026-10-13 | **Estado:** Vigente

**Decisión:** El MMM calibrado usa la misma especificación y semilla que el base (DEC-012) y agrega una sola pieza: la medición del go-dark de Brand cargada con `MMM.add_lift_test_measurements` (distribución por defecto Gamma).
- Orden verificado en el código instalado de pymc-marketing 1.2.0 (`mmm/mmm.py`): `build_model(X, y)` → `add_lift_test_measurements(df)` → `fit(X, y)`. Sin modelo construido, `add_lift_test_measurements` lanza `RuntimeError`; `fit` reutiliza el modelo ya construido (`model_builder.py`), así que la medición no se pierde.
- Unidades: `x` y `delta_x` en euros, `delta_y` y `sigma` en altas. La librería divide por `scalers._channel` y `scalers._target`, y compara valores absolutos.
- La medición restringe solo la curva de saturación (sin adstock). Es válido porque `GeometricAdstock` normaliza por defecto: con gasto constante, el adstock converge al gasto semanal. Por eso el lift usa el efecto estable (semanas 2–8, DEC-014).

**Alternativa descartada:** sumar además las 8 semanas del experimento (Brand = 0) como filas de entrenamiento.

**Por qué la descartamos:**
- Doble conteo: `delta_y` y `sigma` se estimaron con esas mismas semanas; usarlas dos veces angosta los intervalos sin información nueva.
- Leakage temporal: son de 2023, posteriores al holdout de 13 semanas de 2022.
- Comparación sucia: base y calibrado diferirían en dos cosas (lift test y datos nuevos).

**Conclusión:** comparar modelos que difieren en una sola pieza. La variante con las semanas del experimento como datos queda como prueba opcional, separada.

**Límite conocido:** la serie interrumpida de la T7 se entrenó con las 104 semanas, holdout incluido. El holdout del modelo calibrado recibe esa información de forma indirecta (solo a través de la curva de Brand); su MAPE puede ser levemente optimista.

**Código afectado:** `03_notebooks/05_MMM_Calibrado.ipynb`.

---

## DEC-017: Evaluación contra la verdad con la regla pre-registrada

**Área:** evaluación | **Fase:** ground truth (T8.4–T8.5) | **Fecha:** 2026-10-13 | **Estado:** Vigente

**Decisión:**
- La verdad por canal se calcula ejecutando `99_otros/ground_truth_SELLADO/laboratorio/lab_brand_go_dark.py` en memoria (salida a un archivo temporal): adstock normalizado + Hill con los parámetros del generador. Los `beta` coinciden con `neobank_de_ground_truth.json` y la regeneración coincide con el CSV original.
- El efecto real del go-dark se obtiene con dos versiones de las mismas semanas: Brand con el gasto que habría tenido (se conserva antes de ponerlo en cero) y Brand apagado. La resta es el efecto; base, otros canales, controles y ruido se cancelan.
- Las estimaciones se leen con `git show acc8d9c:...`. El reajuste con la semilla 42 las reproduce con diferencia 0.
- Se aplica sin cambios la regla de `T8_preregistro.md`: error relativo por canal, cobertura del 90%, ganador por cantidad de canales y desempate por error medio.

**Resultados:**
- Efecto real de Brand (semanas 2–8): 1.258 altas por semana. T7: 4.542 (90%: 2.171–6.972), 3,6 veces más. Error de 3.284 = contrafactual demasiado alto (+2.098) + ruido desfavorable (+1.185).
- Efecto de apagar Brand según el MMM: base 1.438, calibrado 2.884.
- Contribución total (104 semanas): Brand verdad 124.800, base 144.722 (16%), calibrado 291.684 (134%).
- Canales ganados 4 a 4; error medio 44,9% (base) contra 58,7% (calibrado): **gana el base**. La verdad cae en el intervalo del 90% en 6 de 8 canales en los dos modelos.
- Errores compartidos: Meta y TV −71% (fuera del intervalo), Apple Search +99% (base) y +89% (calibrado), Google Generic −39% y −43%.
- Parte del KPI explicada por medios: verdad 44,5%, base 36,5%, calibrado 42,9%.

**Alternativa descartada:** comparar parámetros crudos (`alpha`, `lam`, `beta`) contra los del generador; elegir un criterio nuevo después de ver la verdad (por ejemplo, el total de medios, donde el calibrado queda mejor).

**Por qué la descartamos:** con formas funcionales distintas (Hill vs logística) los parámetros no significan lo mismo; cambiar el criterio después de mirar es sobreajustar la evaluación.

**Conclusión:** la expectativa pre-registrada no se cumplió y se reporta así. El experimento heredó un sesgo del contrafactual que la prueba placebo, con un intervalo de unas ±2.600 altas, no podía detectar; la calibración lo trasladó al MMM.

**Código afectado:** `03_notebooks/05_MMM_Calibrado.ipynb` (secciones 10–13); `06_resultados/calibracion/` (figuras `T8_05`, `T8_06`; `T8_truth_vs_models.csv`, `T8_experiment_vs_truth.csv`).

---

## DEC-018: La reasignación de presupuesto usa el MMM base

**Área:** optimización | **Fase:** T9 | **Fecha:** 2026-10-13 | **Estado:** Vigente

**Decisión:** La T9 (reasignación de presupuesto) parte del MMM base ajustado con 104 semanas (especificación DEC-012, semilla 42). Elegido por el usuario.

**Alternativa descartada:** usar el MMM calibrado con el lift test (DEC-016).

**Por qué la descartamos:** según la evaluación pre-registrada (DEC-017), el base tiene menor error medio por canal (44,9% contra 58,7%). El calibrado le atribuye a Brand más del doble de su contribución real (291.684 contra 124.800 altas), porque hereda el sesgo del experimento de la T7.

**Conclusión:** el modelo para decidir es el que mejor se acercó a la verdad, no el que tiene más fuentes de información. Las recomendaciones deben advertir los errores conocidos del base: Meta y TV subestimados un 71% (la verdad queda fuera del intervalo del 90%) y Apple Search sobrestimado un 99%. Mover presupuesto hacia Apple o sacarlo de Meta y TV tiene, por lo tanto, más riesgo del que muestra el modelo.

**Código afectado:** T9 (por crear).

---

## DEC-019: Cómo se optimiza el presupuesto

**Área:** optimización | **Fase:** T9 | **Fecha:** 2026-10-13 | **Estado:** Vigente

**Decisión:**
- API verificada en el código instalado de pymc-marketing 1.2.0: `mmm.budget_optimizer(start_date, end_date, budgets_to_optimize=mask)` y `.allocate_budget(total_budget, budget_bounds)`. `BudgetOptimizerWrapper` está deprecado.
- `total_budget` es el gasto de **una semana**: el optimizador repite el reparto en cada semana de la ventana (`optimization_variables.py`, `expand_dims` sobre la fecha).
- Presupuesto: gasto semanal promedio de las últimas 13 semanas en los 7 canales en euros. Ventana: 13 semanas (2023-01-02 a 2023-03-27).
- Límites: ±30% del gasto actual por canal. TV fuera del reparto (máscara `False` y límites (0, 0), que la API exige igual).
- Modelo: MMM base con 104 semanas (DEC-012, DEC-018).
- Evaluación: la recomendación y la ganancia que promete el modelo se commitean primero; después se calcula la ganancia real con el script generador (curvas Hill verdaderas, gasto constante).

**Alternativa descartada:** límites amplios (de 0 al presupuesto total por canal); incluir TV con un costo por punto inventado; evaluar la recomendación solo con el propio modelo.

**Por qué la descartamos:** con límites amplios, el optimizador lleva canales a gastos que el modelo nunca vio; inventar el costo de TV mezclaría GRP con euros; medir con el mismo modelo que recomienda siempre da ganancia positiva.

**Código afectado:** `03_notebooks/06_Presupuesto.ipynb`; `06_resultados/presupuesto/`.

---

## DEC-020: La recomendación de presupuesto y su resultado real

**Área:** optimización | **Fase:** T9 | **Fecha:** 2026-10-13 | **Estado:** Vigente

**Decisión:** La recomendación del MMM base, pre-registrada en `9cedff1` (`06_resultados/presupuesto/T9_preregistro.md`), se evalúa con las curvas verdaderas (adstock normalizado + Hill, gasto constante) y se compara con el mejor reparto posible usando la verdad con las mismas reglas (SLSQP, ±30%, mismo presupuesto, TV fuera).

**Resultados:**
- Presupuesto: 140.964 € por semana. Reparto recomendado: Generic 56.050 → 39.235 (−30%); Brand, UAC, Apple Search, TikTok y OOH +30%; Meta −1%.
- Ganancia prometida: +646 altas por semana (90%: +41 a +1.264; 96% de probabilidad de ganar). Ganancia real: **+227**, dentro del intervalo. Máximo posible: +314 (la recomendación captura el 72%).
- Por canal (real): Generic −466, UAC +223, Brand +163, Apple +117, TikTok +113, OOH +91, Meta −14.
- Altas por cada 1.000 € extra (modelo / verdad): TikTok 188/151, UAC 98/66, OOH 49/49, Apple 49/36, Brand 26/28, Meta 17/38, Generic 11/23. El modelo acierta el primero, el segundo y el último del ranking.
- Reparto ideal con la verdad: Meta +23%, Apple +16%, Brand −4%, Generic −25%, UAC, TikTok y OOH +30%.

**Alternativa descartada:** comunicar la ganancia prometida (+646) como resultado esperado.

**Por qué la descartamos:** la verdad dio menos de la mitad. El modelo sobrestima el rendimiento de los canales chicos con curva empinada y su centro es optimista; el rango sí contuvo la verdad.

**Conclusión:** un MMM con errores de atribución grandes (DEC-017) puede dar una buena dirección de reparto si ordena bien el rendimiento del próximo euro. El tamaño de la ganancia se comunica como rango y se valida con un experimento por regiones.

**Expectativa pre-registrada:** "ganancia real menor que la prometida y posiblemente negativa". Se cumplió la primera parte; no fue negativa, porque Apple Search tiene presupuesto chico y su error pesa poco.

**Código afectado:** `03_notebooks/06_Presupuesto.ipynb` (secciones 6–9); `06_resultados/presupuesto/` (`informe_presupuesto.md`, figuras `T9_01`–`T9_04`, `T9_*.csv`).

---

## DEC-021: Repo reproducible y resultados con referencias

**Área:** transversal | **Fase:** T10 | **Fecha:** 2026-12-31 | **Estado:** Vigente

**Decisión:**
- `04_scripts/generar_datos.py` crea `neobank_de_mmm_104w.csv` (con el generador del dataset) y `experimento_brand_off_2023.csv` (con el laboratorio de la DEC-013). No edita el generador ni imprime parámetros.
- `requirements.in` lista las dependencias directas y `requirements.txt` fija todas las versiones.
- GitHub Actions instala el entorno, importa PyMC-Marketing, genera los datos y corre `dbt build`.
- La sección de parámetros verdaderos del glosario y la descripción de Kaggle pasan a `99_otros/ground_truth_SELLADO/`.
- `03_notebooks/07_Referencias_Simples.ipynb` compara los resultados con métodos simples.

**Alternativa descartada:** versionar los CSV; descargar de Kaggle en CI; borrar los parámetros del glosario sin aclararlo.

**Por qué la descartamos:** el generador ya está en el repo y da los mismos datos, sin credenciales. Borrar sin aclarar escondería una falla real del sellado: los valores están en el historial desde `aa462ad`.

**Alcance de la falla del sellado:** el glosario mostraba ROAS, participación, adstock y saturación por canal. Sus ROAS son de otra versión del dataset (Brand 0,049 contra 0,055 del JSON), pero el orden de los canales es casi el mismo. El único dato de esa documentación que aparece citado antes de la T8 es el ruido de ~12%, en el informe de EDA. No hay forma de probar que el resto no se haya visto.

**Referencias (con la verdad ya abierta, solo para interpretar):**
- MAPE del holdout: promedio 17,8%; últimas 13 semanas 15,3%; año anterior con crecimiento 13,9%; regresión sin medios 12,9%; MMM base 11,7%; señal verdadera 12,2%.
- Presupuesto: MMM +227 altas por semana; recortar 30% el canal más grande, +220; reparto al azar promedio, −76; solo el 0,6% del azar llega a +227.

**Conclusión:** el holdout detecta un modelo roto, pero no valida la atribución por canal.

**Código afectado:** `04_scripts/generar_datos.py`, `requirements.in`, `requirements.txt`, `.github/workflows/ci.yml`, `lab_brand_go_dark.py` (ruta), glosario, README, notebook 07.

---

## DEC-022: Código compartido, tests y guía

**Área:** transversal | **Fase:** posterior a T10 | **Fecha:** 2026-12-31 | **Estado:** Vigente

**Decisión:**
- `src/mmm_neobank/` tiene cuatro archivos: `datos.py` (columnas y carga), `modelo.py` (DEC-012, ajuste, diagnósticos, curvas), `metricas.py` (error y contribución) y `verdad.py` (curvas verdaderas). Los notebooks 03, 05, 06 y 07 los importan.
- `tests/` corre en segundos y sin MCMC. Cubre el holdout, las variables prohibidas, los priors, la saturación, el adstock, los límites del presupuesto y las cifras del README (227, 45% y 59%).
- `docs/guia.md` explica el proyecto desde cero y `docs/resultados.md` recibe las tablas que estaban en el README.

**Alternativa descartada:** convertir el proyecto en un paquete instalable; mover también el modelo del notebook 04; ocultar en el módulo los gráficos y las explicaciones.

**Por qué la descartamos:** instalar un paquete suma un paso sin beneficio para siete notebooks. El modelo del 04 se usa una sola vez. Los notebooks son didácticos y tienen que seguir contando la historia.

**Verificación:** en el mismo entorno (Linux), el modelo anterior y el nuevo tienen la misma log-probabilidad y, con la misma semilla, dan exactamente las mismas muestras. Los notebooks completos llegan a las mismas conclusiones. Una de las corridas del código anterior dio valores del modelo calibrado distintos en cerca de 1% (Brand: 293.835 contra 290.498 altas); al repetirla dio los mismos que el código nuevo. Es una variación entre ejecuciones de causa no identificada, no un efecto del cambio. Los resultados guardados en los notebooks 03, 05 y 06 siguen siendo los de la corrida original en Windows.

**Código afectado:** `src/mmm_neobank/`, `tests/`, `docs/`, notebooks 03, 05, 06 y 07, `README.md`, `.github/workflows/ci.yml`, `requirements.in`, `requirements.txt`.

---

## DEC-023: Evaluación en 30 datasets y potencia del experimento

**Área:** transversal | **Fase:** posterior a T10 | **Fecha:** 2026-12-31 | **Estado:** Vigente

**Decisión:**
- Se mantiene el modelo base (DEC-012 y DEC-018). Se comparó con otras cuatro versiones en 30 datasets nuevos (semillas 101 a 130), con la regla escrita antes de correr en `06_resultados/evaluacion/preregistro.md` (commit `01b7147`).
- Un experimento de Brand necesita un diseño por regiones, y solo si el ruido es casi todo común entre ellas. No se recomienda repetir el go-dark nacional.

**Evidencia:**

| Versión | Error medio | Diferencia con base (95%) |
|---|---|---|
| `base` | 48,0% | |
| `calibrado` | 50,2% | +2,2 puntos (1,3 a 3,4) |
| `calibrado_ideal` | 49,7% | +1,7 puntos (0,5 a 3,2) |
| `priors_iguales` | 69,0% | +21,0 puntos (19,1 a 22,8) |
| `priors_por_gasto` | 63,7% | +15,7 puntos (13,0 a 18,1) |

- El experimento dio un efecto cero o negativo en 11 de los 30 datasets. Ahí el analista se queda con `base`, según la regla.
- Potencia del go-dark: 12% con 8 semanas y 16% con 52. Por regiones: 84% con 16 semanas si el 90% del ruido es común, y 58% con 52 semanas si es el 50%.
- Ganancia real del presupuesto: `base` +205 altas por semana, regla simple +178, máximo +295. La diferencia de +27 (95%: −10 a +60) no permite afirmar que el modelo sea mejor.

**Lo que no salió como se esperaba:** el experimento ideal no mejoró a Brand. Su error pasó de 13% a 27%, porque un desvío de 500 altas es grande frente a un efecto de 1.257 y el prior ya estaba cerca.

**Matiza a la DEC-017:** la distancia entre los dos modelos fue de 14 puntos en el dataset original y es de 2 en promedio. El contrafactual de la T7 quedó alto por el ruido de ese sorteo: al repetirlo, el sesgo medio del método es hacia abajo (−692 altas).

**Convergencia:** 11 de 139 ajustes con r-hat entre 1,01 y 1,014. Sin esos 8 datasets, la conclusión no cambia.

**Alternativa descartada:** más datasets o más muestras por ajuste; un generador propio por regiones.

**Por qué la descartamos:** con 30 datasets los intervalos ya separan las versiones. Un generador por regiones obligaría a inventar diferencias entre ellas que el dataset no informa; el supuesto del ruido común queda explícito y con tres valores.

**Límite:** los 30 datasets comparten curvas verdaderas y calendario. Es evidencia sobre otros sorteos del mismo negocio.

**Código afectado:** `src/mmm_neobank/experimento.py`, `src/mmm_neobank/verdad.py`, `src/mmm_neobank/modelo.py`, `04_scripts/evaluar_muchos_datasets.py`, `04_scripts/potencia_experimento.py`, notebooks 08 y 09, `tests/test_experimento.py`, `README.md`, `docs/`.

---
