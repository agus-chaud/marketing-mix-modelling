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

---

## DEC-005: Descartar la columna `market` en staging

**Área:** importacion | **Fase:** T2 | **Fecha:** 2026-10-10 | **Estado:** Vigente

**Decisión:** `stg_neobank__weekly` no incluye `market`; además renombra `weekstart` a `week_start`. El resto de las 29 columnas pasan sin cambios.

**Alternativa descartada:** Conservar `market` por si se suman otros países.

**Por qué la descartamos:** `count(DISTINCT market) = 1` (siempre "DE") en las 104 filas: una columna constante no aporta información al modelo. Si se agrega otro país, la fuente cambia y el staging se revisa igual.

**Conclusión:** Si una columna es constante en toda la fuente, excluirla en staging y documentar el conteo que lo demuestra.

**Código afectado:** `dbt/models/staging/stg_neobank__weekly.sql`.

---
