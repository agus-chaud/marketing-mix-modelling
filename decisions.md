# Registro de Decisiones Técnicas

Por qué se tomó cada decisión, el código ya explica qué se hizo.
Formato corto: decisión → por qué (con la cifra clave) → regla a futuro.

**El razonamiento completo, con todas las cifras, alternativas descartadas y
código afectado, está en [`decisions_detalle.md`](decisions_detalle.md)** —
mismos IDs, mismo orden. Las decisiones superadas no se borran de ninguno de
los dos archivos.

---

## Índice

| ID | Área | Decisión |
|----|------|----------|
| DEC-001 | transversal | Dataset neobank-de-mmm: 104 semanas, 8 canales, ground truth en el script generador |
| DEC-002 | transversal | DuckDB + dbt para preparar datos; Python (PyMC-Marketing) solo para modelar |
| DEC-003 | transversal | Pipeline ds-* adaptado: sin ds-07/ds-08, ds-09 reemplazado por PyMC-Marketing |
| DEC-004 | evaluacion | Ground truth sellado hasta T8 (abierto tras el pre-registro, DEC-017) |
| DEC-005 | importacion | Staging sin `market` (1 valor distinto en 104 filas) |
| DEC-006 | calidad-datos | 23 tests `error` + 1 `warn`: PASS=24 (incluye el modelo), WARN=1, ERROR=0 |
| DEC-007 | calidad-datos | Outliers de gasto marcados con flag (7 de 104 semanas), sin corregir |
| DEC-008 | calidad-datos | El warehouse no imputa ni winsoriza (0% de nulos) |
| DEC-009 | seleccion-variables | Fuera del modelo: `first_deposit`, `mau_delta`, `referral_count` (r = 0,91 con la tendencia) |
| DEC-010 | modelado | Holdout temporal: últimas 13 semanas (1 trimestre, 12,5%); tendencia explícita `time_index` |
| DEC-011 | setup | Sin g++: PyTensor 3.3.3 compila con Numba; el entorno se usa siempre activado (MKL necesita `Library\bin` en el PATH) |
| DEC-023 | evaluacion | Evaluación en 30 datasets y potencia del experimento: se mantiene el modelo base; el go-dark de 8 semanas detecta el efecto el 12% de las veces |
| DEC-022 | transversal | Código del modelo en `src/mmm_neobank/`, con tests; guía para juniors y README corto |
| DEC-021 | transversal | Datos generados con el script del dataset, versiones fijadas y CI; verdad del glosario movida a la carpeta sellada; resultados con referencias simples |
| DEC-020 | optimizacion | Recomendación de presupuesto: de Google Generic hacia TikTok, UAC y OOH; ganancia real +227 altas/semana (prometía +646) |
| DEC-019 | optimizacion | Reparto del mismo presupuesto semanal (últimas 13 semanas) entre 7 canales en euros, ±30% por canal, TV fuera; recomendación pre-registrada y contrastada con la verdad |
| DEC-018 | optimizacion | La reasignación de presupuesto (T9) usa el MMM base, con advertencia explícita sobre Meta, TV y Apple Search |
| DEC-017 | evaluacion | Ground truth: verdad por canal y efecto real de Brand con el script del laboratorio; veredicto con la regla pre-registrada (gana el MMM base) |
| DEC-016 | modelado | MMM calibrado solo con el lift test de Brand (`add_lift_test_measurements`), sin sumar las 8 semanas del experimento como datos |
| DEC-015 | transversal | Documentación separada: README público (hallazgos y decisiones) y APRENDIZAJES.md personal, fuera de git |
| DEC-014 | evaluacion | Efecto de Brand estimado a mano en PyMC (serie de tiempo interrumpida), sin CausalPy: 4.542 altas/semana (real: 1.258, ver DEC-017) |
| DEC-013 | evaluacion | Lift test simulado por un "laboratorio ciego": Brand apagado 8 semanas en 2023, fuera del período observado |
| DEC-012 | modelado | MMM base: adstock geométrico (8 sem.), saturación logística, tendencia como control, 7 controles causales; priors de canal σ 0,25 (Brand y Apple 0,1) |

---

## Pendientes reales

| Decisión | Área |
|---|---|
| `numpy` mezclado: 2.4.6 por pip (pymc-marketing pide `<2.5`) sobre 2.5.3 de conda; `pip check` pasa, revisar si aparece un error de DLL | setup |
| Pipeline de covariables argentinas: postergado porque el dataset es alemán | transversal |
| Segundo MMM con target `first_deposit` (T11): definir si reutiliza la especificación del MMM base (DEC-012), que ganó contra la verdad | modelado |
| Errores de la especificación base: Meta y TV −71%, Apple Search +99% (DEC-017). Revisar priors y adstock cambia DEC-012: requiere OK | modelado |

---

## Decisiones

**DEC-001 — Dataset neobank-de-mmm.** Se usa el dataset de Kaggle de un neobanco alemán: 104 semanas, 8 canales y el script que generó los datos. **Por qué:** es el único candidato con verdad conocida y gasto en euros; Meridian no trae parámetros (verificado en su repo). **Regla:** para validar un MMM, siempre datos con verdad conocida; si la descripción contradice al script, manda el script.

**DEC-002 — DuckDB + dbt para datos, Python para modelar.** Toda la preparación es SQL versionado en dbt; PyMC-Marketing solo lee la tabla final. **Por qué:** con 104 filas pandas alcanza, pero el aviso pide SQL y validación de datos, que dbt cubre con tests. **Regla:** las transformaciones viven en dbt; si falta tiempo, es lo primero que se recorta.

**DEC-003 — Pipeline ds-* adaptado.** Se usan ds-01, ds-03/04/05 dbt, ds-documentar-decision y ds-readme; se saltean ds-07/ds-08 y ds-09 se reemplaza. **Por qué:** ds-08 es para clasificación y ds-07/ds-09 asumen scikit-learn, no un MMM bayesiano. **Regla:** nunca forzar una fase que no corresponde; registrar cuál se saltea y por qué.

**DEC-004 — Ground truth sellado.** El JSON de parámetros verdaderos queda en `99_otros/ground_truth_SELLADO/` hasta T8 (excepción acotada en DEC-013: un laboratorio ciego usa el script para simular el experimento). **Por qué:** mirarlo antes sesga priors y especificación, y la validación pierde valor. **Regla:** el ground truth solo evalúa un modelo ya ajustado. **Nota (T8):** se abrió el 2026-10-13, después de commitear las estimaciones (DEC-017).

**DEC-005 — Staging sin `market`.** `stg_neobank__weekly` descarta `market` y renombra `weekstart` a `week_start`. **Por qué:** `market` vale "DE" en las 104 filas. **Regla:** columnas constantes se excluyen en staging, con el conteo que lo demuestra.

**DEC-006 — Severidad de los tests.** 23 tests en `error` (clave, nulos, dummies, gasto ≥ 0, depósitos ≤ altas, calendario continuo) y 1 en `warn` (gasto atípico). **Por qué:** duplicados o huecos rompen el adstock y deben frenar el build; un gasto atípico es plausible. **Regla:** `error` para lo que invalida el análisis, `warn` para lo sospechoso pero plausible.

**DEC-007 — Outliers marcados, no corregidos.** `is_suspect_media_outlier` marca 7 de 104 semanas (6,7%) sin tocar valores. **Por qué:** coinciden con cambios de presupuesto planificados, y esa variación es la que identifica el efecto de cada canal. **Regla:** nunca recortar gasto atípico en staging; marcarlo y decidir en modelado.

**DEC-008 — Sin imputación ni winsorizing en el warehouse.** Staging valida y marca; hoy hay 0% de nulos. **Por qué:** son decisiones de modelado que dependen del corte temporal. **Regla:** imputar, recortar o escalar solo en modelado.

**DEC-009 — Fuera del modelo: post-tratamiento y proxies de tendencia.** No entran `first_deposit`, `mau_delta` ni `referral_count`. **Por qué:** las dos primeras ocurren después del registro; `referral_count` tiene r = 0,91 con la tendencia y sin ella su correlación con las altas es casi nula (−0,17 a 0,06). **Regla:** nunca usar como control algo posterior al target o que copia la tendencia; revisar siempre la correlación sin tendencia.

**DEC-010 — Holdout de 13 semanas.** El mart marca las últimas 13 semanas (oct–dic 2022) como `is_holdout` y agrega la tendencia `time_index`. **Por qué:** un trimestre es la unidad de planificación y deja 91 semanas para aprender; el costo es que el holdout es el tramo más alto (+20% vs entrenamiento). **Regla:** en series de tiempo, validar siempre con las semanas finales y reajustar con todo para estimar efectos.

**DEC-011 — Sin g++; entorno siempre activado.** No se instala compilador: PyTensor 3.3.3 elige `NumbaLinker` por defecto y el aviso "g++ not available" solo afecta al backend C, que no se usa. El bloqueo real era otro: `pm.sample` fallaba con `WinError 0xc06d007f` porque MKL (`mkl_rt.3.dll`) no encontraba su DLL de hilos cuando Python corría sin activar el entorno. **Por qué:** con el PATH de `conda activate`, un modelo de prueba muestreó 4 cadenas × 1.000 draws en 11 s con r-hat 1,00; sin el PATH, falla siempre. **Regla:** correr scripts, notebooks y kernels siempre desde el entorno activado; diagnosticar el error real antes de instalar lo que sugiere un warning.

**DEC-012 — Especificación del MMM base.** `GeometricAdstock(l_max=8)`, `LogisticSaturation()`, `yearly_seasonality=2` y como controles `trend` (= `time_index`/103), `is_xmas` y 5 dummies de shocks externos. Quedan afuera `app_store_rank` (consecuencia de las altas), `google_trends_neobank` (la pauta genera búsquedas), temperatura y dummies de verano/enero (los cubre la estacionalidad), BCE/GfK/desempleo (copian la tendencia) y DAX (sin camino causal). Priors de `saturation_beta`: HalfNormal σ = 0,25, y σ = 0,1 para Brand y Apple Search. **Por qué:** el prior predictive check con σ = 0,5/0,2 simulaba una semana típica de 1,6 veces la mejor semana real; con 0,25/0,1 la mediana queda cerca de 1. Brand y Apple van más ajustados porque son planos (CV 0,08 y 0,12) y se mueven con la tendencia (r = 0,57 y 0,45). `target_accept=0.99` porque con 0,90 hubo 8 divergencias; el ajuste de 104 semanas mantiene 1 divergencia aislada (0,025%, sin patrón), aceptada para el modelo base. Resultado: MAPE de holdout 11,7%; la posterior de Brand y Apple es igual al prior (relación de anchos 0,93 y 0,97). **Regla:** controles por lógica causal, nunca por correlación cruda; todo prior pasa por un prior predictive check antes de ajustar.

**DEC-013 — Lift test con laboratorio ciego.** Un agente separado (el "laboratorio") usó el script generador para simular 8 semanas nuevas (2023-01-02 a 2023-02-20) con `google_brand_spend` = 0 y el resto "como siempre". Entregó solo esas 8 semanas observadas en `02_datos/01_Originales/experimento_brand_off_2023.csv`; su script quedó en la carpeta sellada. **Por qué:** el experimento nunca ocurrió y solo el script sabe cuánto aporta Brand. Inventar el efecto sería calibrar con un supuesto propio; esperar a T8 obligaría a ver el ground truth antes de calibrar. Las semanas son posteriores a los datos para que no se pueda restar "con Brand" menos "sin Brand" en la misma semana. Control: la regeneración de las 104 semanas originales coincide exactamente (diferencia máxima 0). **Regla:** excepción acotada a DEC-004; el analista nunca ve parámetros ni el contrafactual, solo los datos que daría un experimento real.

**DEC-014 — Efecto de Brand con una regresión propia en PyMC.** El contrafactual (altas con Brand prendido) se estima con una regresión bayesiana entrenada en las 104 semanas (tendencia, estacionalidad, eventos y los otros 7 canales) y proyectada a las 8 semanas del experimento. El efecto principal usa las semanas 2 a 8: **4.542 altas por semana** (90%: 2.171 a 6.972), 17% de las altas esperadas. **Por qué:** CausalPy 0.9.0 bajaría PyMC de 6.3.2 a 5.28.5 y rompería el MMM; el método es el mismo que CausalPy usa para series interrumpidas. La semana 1 se excluye porque todavía recibe el arrastre de diciembre (efecto −1.058). Una prueba placebo en las semanas 96–103 da −1.061 (−3.640 a +1.531), sin efecto. **Regla:** validar el método con un placebo antes de leer el efecto; medir el efecto estable, no la transición, cuando se compara contra una curva de saturación. **Nota (T8):** el efecto real era 1.258 altas por semana; la estimación quedó sesgada por un contrafactual alto (+2.098) y ruido desfavorable (+1.185). El método sigue vigente, pero su resultado no (DEC-017).

**DEC-015 — README público y aprendizajes personales separados.** `README.md` (versionado) presenta hallazgos, decisiones con su evidencia y cómo reproducir, en español neutro. `APRENDIZAJES.md` (en `.gitignore`, igual que `lessons.md`) guarda el resumen para entrevistas, preguntas probables y errores propios corregidos. **Por qué:** el README es para reclutadores y entrevistadores, y cada oración tiene que aportar un dato del proyecto; la preparación personal y los errores de aprendizaje no le sirven a ese lector. **Regla:** toda cifra del README sale de un archivo del proyecto; lo personal no se versiona.

**DEC-016 — Calibrar solo con el lift test.** El MMM calibrado repite la especificación de DEC-012 y suma una sola cosa: la medición del experimento de Brand (`x` 23.204 €, `delta_x` −23.204, `delta_y` −4.542, `sigma` 1.463) con `add_lift_test_measurements` (orden `build_model` → `add_lift_test_measurements` → `fit`; unidades originales, la librería escala por dentro). **Por qué:** el lift test ya resume esas 8 semanas; sumarlas también como filas usa la misma evidencia dos veces y vuelve al modelo demasiado seguro. Además son de 2023, posteriores al holdout, y mezclarían dos cambios en la comparación base vs calibrado. **Regla:** cambiar una sola cosa entre dos modelos que se comparan; no contar la misma evidencia dos veces.

**DEC-017 — Evaluación contra la verdad con la regla pre-registrada.** La contribución verdadera de cada canal y el efecto real del go-dark se calculan con el script del laboratorio (Brand prendido vs apagado en las mismas semanas); las estimaciones se leen del commit del pre-registro (`acc8d9c`). Resultado: el efecto real de Brand es 1.258 altas por semana; la T7 estimó 4.542 (3,6 veces más, fuera de su intervalo del 90%). El MMM base gana: empate 4 a 4 en canales y menor error medio (45% contra 59%); en Brand, 16% de error contra 134%. **Por qué:** comparar contribuciones, no parámetros (Hill vs logística), y no cambiar la regla después de ver la verdad. **Regla:** un experimento es otra estimación con su propio sesgo; antes de calibrar, medir qué sesgo podría detectar el placebo.

**DEC-018 — La T9 usa el MMM base.** El presupuesto se reasigna con el modelo base (DEC-012), no con el calibrado. **Por qué:** contra la verdad, el base tiene menor error medio por canal (45% contra 59%) y el calibrado hereda el sesgo del experimento en Brand (134% de error contra 16%). **Regla:** toda recomendación de la T9 aclara que Meta y TV están subestimados (−71%) y Apple Search sobrestimado (~+99%) en este modelo.

**DEC-019 — Cómo se optimiza el presupuesto.** Se reparte el mismo gasto semanal (promedio de las últimas 13 semanas) entre los 7 canales medidos en euros, para una ventana de 13 semanas, con `mmm.budget_optimizer(...).allocate_budget(...)`. Cada canal puede moverse ±30% de su gasto actual; TV queda fuera porque se mide en GRP y no hay costo por punto. La recomendación se commitea antes de evaluarla con el script generador. **Por qué:** fuera del rango de gasto observado, el modelo extrapola; y los errores conocidos (DEC-017) hacen riesgosos los cambios grandes. **Regla:** optimizar con límites cerca de lo observado y medir la recomendación contra la realidad, no contra el propio modelo.

**DEC-020 — La recomendación de presupuesto y su resultado real.** El MMM base recomienda Google Generic −30% y Brand, UAC, Apple Search, TikTok y OOH +30% (Meta −1%), con el mismo gasto semanal. Prometía +646 altas por semana (90%: +41 a +1.264); con las curvas verdaderas gana **+227** (dentro del intervalo), el 72% del máximo posible con las mismas reglas (+314). **Por qué funciona:** el optimizador depende del rendimiento del próximo euro, y el modelo ordenó bien los extremos (TikTok y UAC arriba, Generic abajo); falló en Meta (17 contra 38 altas por cada 1.000 €) y Apple (49 contra 36). **Regla:** comunicar la dirección del cambio y la ganancia como rango; no subir Brand ni Apple sin experimento; no recortar Meta.

**DEC-021 — Repo reproducible y resultados con referencias.** Los datos se generan con `04_scripts/generar_datos.py`, las versiones se fijan en `requirements.txt` y GitHub Actions corre `dbt build`. Los parámetros verdaderos que estaban en el glosario y en la descripción del dataset pasan a la carpeta sellada. El notebook 07 compara el MAPE y la ganancia de presupuesto con referencias simples. **Por qué:** la instalación había dejado de funcionar (`arviz-stats` 1.4.0 rompe `pymc-marketing` 1.2.0); la verdad estaba a la vista desde el primer commit; y sin referencia el 11,7% parecía validar los canales, cuando una regresión sin medios da 12,9%. **Regla:** fijar todas las versiones; nada de la verdad fuera de la carpeta sellada; todo resultado se informa junto a una referencia simple.

---

**DEC-022 — Código compartido, tests y guía.** La especificación del modelo, el ajuste, las métricas y las curvas verdaderas pasan a `src/mmm_neobank/`; los notebooks 03, 05, 06 y 07 las importan. El README se acorta: el detalle va a `docs/resultados.md` y la explicación desde cero, a `docs/guia.md`. **Por qué:** el modelo estaba copiado en tres notebooks, y un cambio en uno solo habría roto la comparación entre fases sin aviso. **Regla:** lo que usan dos notebooks va en `src/`; una refactorización se acepta solo si los resultados no cambian.

---

**DEC-023 — Evaluación en 30 datasets y potencia del experimento.** Cinco versiones del modelo se comparan en 30 datasets nuevos con reglas pre-registradas (`01b7147`), y se simula la potencia de tres diseños para medir Brand. Resultado: ninguna versión mejora al modelo base (48,0% de error; el calibrado, 50,2%); el go-dark de 8 semanas detecta el efecto el 12% de las veces, y solo comparar regiones llega al 80%. **Por qué:** la DEC-017 salía de un solo sorteo. **Regla:** no elegir entre modelos con un solo dataset simulado, y calcular la potencia antes de correr un experimento.

---
