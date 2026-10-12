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
| DEC-004 | evaluacion | Ground truth sellado hasta T8 |
| DEC-005 | importacion | Staging sin `market` (1 valor distinto en 104 filas) |
| DEC-006 | calidad-datos | 23 tests `error` + 1 `warn`: PASS=24 (incluye el modelo), WARN=1, ERROR=0 |
| DEC-007 | calidad-datos | Outliers de gasto marcados con flag (7 de 104 semanas), sin corregir |
| DEC-008 | calidad-datos | El warehouse no imputa ni winsoriza (0% de nulos) |
| DEC-009 | seleccion-variables | Fuera del modelo: `first_deposit`, `mau_delta`, `referral_count` (r = 0,91 con la tendencia) |
| DEC-010 | modelado | Holdout temporal: últimas 13 semanas (1 trimestre, 12,5%); tendencia explícita `time_index` |
| DEC-011 | setup | Sin g++: PyTensor 3.3.3 compila con Numba; el entorno se usa siempre activado (MKL necesita `Library\bin` en el PATH) |

---

## Pendientes reales

| Decisión | Área |
|---|---|
| `numpy` mezclado: 2.4.6 por pip (pymc-marketing pide `<2.5`) sobre 2.5.3 de conda; `pip check` pasa, revisar si aparece un error de DLL | setup |
| El `.gitignore` excluye el CSV original: decidir si se versiona para que CI pueda correr `dbt build` | transversal |
| Pipeline de covariables argentinas: postergado porque el dataset es alemán | transversal |
| Segundo MMM con target `first_deposit` (T11): definir si reutiliza la especificación de T8 | modelado |

---

## Decisiones

**DEC-001 — Dataset neobank-de-mmm.** Se usa el dataset de Kaggle de un neobanco alemán: 104 semanas, 8 canales y el script que generó los datos. **Por qué:** es el único candidato con verdad conocida y gasto en euros; Meridian no trae parámetros (verificado en su repo). **Regla:** para validar un MMM, siempre datos con verdad conocida; si la descripción contradice al script, manda el script.

**DEC-002 — DuckDB + dbt para datos, Python para modelar.** Toda la preparación es SQL versionado en dbt; PyMC-Marketing solo lee la tabla final. **Por qué:** con 104 filas pandas alcanza, pero el aviso pide SQL y validación de datos, que dbt cubre con tests. **Regla:** las transformaciones viven en dbt; si falta tiempo, es lo primero que se recorta.

**DEC-003 — Pipeline ds-* adaptado.** Se usan ds-01, ds-03/04/05 dbt, ds-documentar-decision y ds-readme; se saltean ds-07/ds-08 y ds-09 se reemplaza. **Por qué:** ds-08 es para clasificación y ds-07/ds-09 asumen scikit-learn, no un MMM bayesiano. **Regla:** nunca forzar una fase que no corresponde; registrar cuál se saltea y por qué.

**DEC-004 — Ground truth sellado.** El JSON de parámetros verdaderos queda en `99_otros/ground_truth_SELLADO/` hasta T8. **Por qué:** mirarlo antes sesga priors y especificación, y la validación pierde valor. **Regla:** el ground truth solo evalúa un modelo ya ajustado.

**DEC-005 — Staging sin `market`.** `stg_neobank__weekly` descarta `market` y renombra `weekstart` a `week_start`. **Por qué:** `market` vale "DE" en las 104 filas. **Regla:** columnas constantes se excluyen en staging, con el conteo que lo demuestra.

**DEC-006 — Severidad de los tests.** 23 tests en `error` (clave, nulos, dummies, gasto ≥ 0, depósitos ≤ altas, calendario continuo) y 1 en `warn` (gasto atípico). **Por qué:** duplicados o huecos rompen el adstock y deben frenar el build; un gasto atípico es plausible. **Regla:** `error` para lo que invalida el análisis, `warn` para lo sospechoso pero plausible.

**DEC-007 — Outliers marcados, no corregidos.** `is_suspect_media_outlier` marca 7 de 104 semanas (6,7%) sin tocar valores. **Por qué:** coinciden con cambios de presupuesto planificados, y esa variación es la que identifica el efecto de cada canal. **Regla:** nunca recortar gasto atípico en staging; marcarlo y decidir en modelado.

**DEC-008 — Sin imputación ni winsorizing en el warehouse.** Staging valida y marca; hoy hay 0% de nulos. **Por qué:** son decisiones de modelado que dependen del corte temporal. **Regla:** imputar, recortar o escalar solo en modelado.

**DEC-009 — Fuera del modelo: post-tratamiento y proxies de tendencia.** No entran `first_deposit`, `mau_delta` ni `referral_count`. **Por qué:** las dos primeras ocurren después del registro; `referral_count` tiene r = 0,91 con la tendencia y sin ella su correlación con las altas es casi nula (−0,17 a 0,06). **Regla:** nunca usar como control algo posterior al target o que copia la tendencia; revisar siempre la correlación sin tendencia.

**DEC-010 — Holdout de 13 semanas.** El mart marca las últimas 13 semanas (oct–dic 2022) como `is_holdout` y agrega la tendencia `time_index`. **Por qué:** un trimestre es la unidad de planificación y deja 91 semanas para aprender; el costo es que el holdout es el tramo más alto (+20% vs entrenamiento). **Regla:** en series de tiempo, validar siempre con las semanas finales y reajustar con todo para estimar efectos.

**DEC-011 — Sin g++; entorno siempre activado.** No se instala compilador: PyTensor 3.3.3 elige `NumbaLinker` por defecto y el aviso "g++ not available" solo afecta al backend C, que no se usa. El bloqueo real era otro: `pm.sample` fallaba con `WinError 0xc06d007f` porque MKL (`mkl_rt.3.dll`) no encontraba su DLL de hilos cuando Python corría sin activar el entorno. **Por qué:** con el PATH de `conda activate`, un modelo de prueba muestreó 4 cadenas × 1.000 draws en 11 s con r-hat 1,00; sin el PATH, falla siempre. **Regla:** correr scripts, notebooks y kernels siempre desde el entorno activado; diagnosticar el error real antes de instalar lo que sugiere un warning.

---
