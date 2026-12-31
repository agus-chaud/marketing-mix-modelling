# ¿En qué canales conviene invertir? Marketing Mix Model de un neobanco

**Modelo que estima cuántas altas trae cada canal de marketing y cómo repartir mejor el presupuesto.**

`SQL` · `DuckDB` · `dbt` · `Python` · `PyMC-Marketing`

- **Problema:** el neobanco invierte en 8 canales y no sabe cuáles generan altas de verdad.
- **Solución:** datos preparados con DuckDB y dbt (31 tests), un modelo bayesiano y un experimento para contrastarlo.
- **Resultado:** repartir mejor el mismo presupuesto suma 227 altas por semana (cerca del 1%), el 72% de la mejora máxima posible.

Usa 104 semanas (2021–2022) de un neobanco alemán simulado, lo que permite comparar cada estimación con el valor real.

Diccionario: [`01_Documentos/neobank_de_glossary.md`](01_Documentos/neobank_de_glossary.md)

## Hallazgos clave

- **El MMM base fue el más cercano a la verdad.** Error medio por canal del 45%, contra 59% del calibrado. Los dos ganan 4 de 8 canales; la regla se fijó antes de abrir el ground truth.
- **El experimento go-dark sobrestimó a Google Brand 3,6 veces**: estimó 4.542 altas por semana y el efecto real es de 1.258. El contrafactual salió 2.098 altas más alto y el ruido sumó 1.185.
- **Calibrar con ese experimento empeoró a Brand**: el error de su contribución pasó del 16% (base) al 134% (calibrado).
- **Los dos modelos predicen igual** (MAPE 11,7% en un holdout de 13 semanas), aunque atribuyen distinto: el error de predicción no sirve para elegir la atribución. Una regresión
  sin ningún canal ya logra 12,9%, y un modelo perfecto daría 12,2% por el ruido.
- **Reasignar el mismo presupuesto suma 227 altas por semana en la realidad** (de Google Generic hacia TikTok, UAC y OOH). El modelo prometía 646: la dirección fue correcta, el tamaño, optimista. Solo el 0,6% de los repartos al azar llega a esa ganancia, aunque recortar 30% el canal más grande ya suma 220 ([notebook 07](03_notebooks/07_Referencias_Simples.ipynb)).
- **Brand y Apple Search no se pueden medir con datos observacionales**: están siempre prendidos y casi planos, así que su efecto sale del prior.

## Problema y enfoque
Un MMM reparte las altas semanales entre canales, base y factores externos. A diferencia de la atribución multi-touch, no necesita tracking individual, mide canales offline y estima el efecto incremental. Tres riesgos principales:

- **La tendencia:** las altas crecen +20,6% interanual, y Brand y Apple crecen con ella
  (r = 0,57 y 0,45).
- **Canales sin variación:** sin semanas de contraste, su efecto queda determinado por el prior.
- **Controles que son consecuencia del KPI.**

El dataset trae su script generador, así que cada estimación se puede contrastar con la verdad. El archivo con la verdad quedó sellado hasta pre-registrar las estimaciones (T8), con una salvedad: ver [Limitaciones](#limitaciones-y-próximos-pasos).

```mermaid
flowchart LR
    A[CSV Kaggle] --> B[DuckDB] --> C[dbt: source → staging → mart] --> D[MMM PyMC-Marketing]
    E[Go-dark de Brand<br/>8 semanas] --> F[Serie de tiempo interrumpida] --> G[Lift test]
    G --> H[MMM calibrado]
    D --> H
    H --> I[Comparación con la verdad]
    D --> I
```

| Fase | Qué se hizo |
|---|---|
| T2–T3 Datos | Source y staging en dbt; 31 tests. Último build: PASS=32 (2 modelos + 30 tests), WARN=1, ERROR=0 |
| T4 EDA | 5 preguntas en SQL, hipótesis H1–H5 ([informe](06_resultados/eda/EDA_report.md)) |
| T5 Mart | Tendencia explícita (`time_index`) y holdout de las últimas 13 semanas |
| T6 MMM base | Ajuste con 91 semanas, evaluación en 13, reajuste con 104 |
| T7 Experimento | Go-dark simulado por un laboratorio ciego; efecto estimado en PyMC |
| T8 Calibración y verdad | Mismo MMM con y sin lift test; estimaciones pre-registradas antes de abrir el ground truth |
| T9 Presupuesto | Optimizador de PyMC-Marketing con ±30% por canal; recomendación pre-registrada y medida con la verdad ([informe](06_resultados/presupuesto/informe_presupuesto.md)) |

## Errores comunes evitados

| Decisión | Por qué / evidencia | DEC |
|---|---|---|
| Cero de gasto ≠ faltante | TikTok tiene 64 semanas en 0 y TV, 68: son canales apagados; imputar inventaría pauta | 008 |
| Outliers de gasto marcados, no borrados | 7 de 104 semanas; son cambios de presupuesto planificados que identifican el efecto | 007 |
| Tendencia explícita | "COVID vs resto" da −1.733 aunque el COVID empujó altas: la base era más baja | 010 |
| Sin controles macro | BCE r 0,46 → 0,11 y GfK −0,38 → 0,06 al quitar la tendencia: correlación espuria | 012 |
| Sin variables post-tratamiento | `first_deposit` y `mau_delta` ocurren después del alta | 009 |
| Sin proxies de tendencia | `referral_count`: r 0,91 con el tiempo; −0,17 a 0,06 con las altas sin tendencia | 009 |
| Controles por rol causal | `app_store_rank` es consecuencia de las altas; `google_trends` puede ser mediador | 012 |
| Holdout temporal | Últimas 13 semanas, el tramo más alto (+20% sobre el entrenamiento) | 010 |
| Priors validados antes de ajustar | Prior predictive: 1,56 → 1,02 veces la mejor semana (la real promedio es 0,76) | 012 |
| Controles escalados a mano | PyMC-Marketing no escala controles: `trend` = `time_index`/103 | 012 |
| Divergencias analizadas | 8 → 0 subiendo `target_accept`; 1 aislada en 104 semanas, sin parámetros extremos | 012 |
| Calibración con una sola diferencia | Mismo modelo y semilla; el lift test no se suma también como datos (doble conteo) | 016 |
| Optimización con límites | ±30% por canal y TV fuera (GRP sin costo por punto): el modelo no extrapola lejos de lo observado | 019 |
| Pre-registro antes de abrir la verdad | Estimaciones y regla de evaluación commiteadas; el reajuste las reproduce con diferencia 0 | 017 |
| Experimento fuera del período, con laboratorio ciego | Dentro del período se podría restar con el mismo ruido; la regeneración del laboratorio coincide (diferencia 0) | 013 |

Índice completo: [`decisions.md`](decisions.md) (DEC-001 a DEC-021).

## Resultados

| Área | Hallazgo | Interpretación |
|---|---|---|
| Convergencia | r-hat ≤ 1,003, ESS > 1.500, 0 divergencias | Resultados confiables |
| Predicción | MAPE 8,5% en entrenamiento y 11,7% en holdout; R² 0,52 | Predice semanas nuevas cerca del piso de ruido (12,2%), pero eso no valida la atribución: sin medios se logra 12,9% |
| Identificación | Posterior ≈ prior en Brand, Apple y adstock (0,23–0,42 vs 0,25) | Los datos no informan esos parámetros |
| Atribución | Los medios explican ~36% de las altas | Intervalos de 2 a 3 veces la media |
| Experimento | Brand: 4.542 altas por semana; real 1.258 | Un solo experimento, muy lejos de la verdad: contrafactual alto y ruido desfavorable |
| Calibración | Brand: 1.438 → 2.884 altas por semana; MAPE igual | El MMM sigue al experimento, también en su error |
| Verdad por canal | Error medio 45% (base) y 59% (calibrado); verdad dentro del 90% en 6 de 8 | Meta y TV subestimados 71%, Apple sobrestimado al doble |
| Presupuesto | Prometido +646 altas/semana (90%: 41–1.264); real +227; máximo posible +314 | Captura el 72% del techo: acierta el orden del próximo euro en los extremos |

Figuras: [modelo](06_resultados/modelado/figs/) · [experimento](06_resultados/experimento/figs/) ·
[calibración y verdad](06_resultados/calibracion/figs/) · [presupuesto](06_resultados/presupuesto/figs/) ·
[EDA](06_resultados/eda/figs/)

## Estructura

```
01_Documentos/   glosario del dataset
02_datos/        crudos y mmm.duckdb (se generan, no se versionan)
03_notebooks/    01 carga y calidad · 02 EDA · 03 MMM base · 04 lift test · 05 calibración y verdad · 06 presupuesto · 07 referencias simples
04_scripts/      generar los datos y correr consultas SQL
06_resultados/   informes y figuras
99_otros/        parámetros verdaderos: no abrir antes de ajustar un modelo
analysis/sql/    consultas de importación, calidad y EDA
dbt/             staging, mart y tests
```

## Cómo reproducir

Todos los comandos se corren desde la raíz del repo. No hace falta una cuenta de Kaggle.

1. Crear el entorno, con las versiones fijadas en `requirements.txt`:
   ```bash
   conda create -n mmm_argentina python=3.12
   conda activate mmm_argentina
   pip install -r requirements.txt
   python -m ipykernel install --user --name mmm_argentina
   ```
   En Windows, trabajar siempre con el entorno activado: MKL necesita `Library\bin` en el PATH
   (DEC-011). No instalar CausalPy acá, porque baja PyMC a la versión 5 (DEC-014).
2. Generar los datos: las 104 semanas y las 8 del experimento. El script no muestra los parámetros
   verdaderos.
   ```bash
   python 04_scripts/generar_datos.py
   ```
   También sirve el CSV original de [Kaggle](https://www.kaggle.com/datasets/paolobaldriga/neobank-de-mmm)
   en `02_datos/01_Originales/`: el script conserva los archivos que ya existen.
3. Construir el warehouse y correr los tests. Resultado esperado: PASS=32, WARN=1, ERROR=0.
   ```bash
   dbt build --project-dir dbt --profiles-dir dbt
   ```
4. Correr los notebooks `01` a `07` en orden. El 05 es el más lento: unos 15 minutos (4 ajustes MCMC).
   Los notebooks 05 y 06 leen el pre-registro del historial de git, así que necesitan un clon
   completo (sin `--depth`).

En otro sistema operativo el muestreo varía apenas: en Linux, Brand da 141.600 altas en lugar de 144.722,
con las mismas conclusiones. Los notebooks sobrescriben figuras y tablas versionadas; para descartar esos
cambios: `git restore 06_resultados`.

GitHub Actions repite los pasos 1 a 3 en cada pull request.

## Limitaciones y próximos pasos
- Los datos son simulados: validan el método, no un negocio real.
- **El sellado de la verdad no fue completo.** Hasta la DEC-021, el glosario y la descripción del dataset incluían los ROAS y adstock verdaderos, fuera de la carpeta sellada. El pre-registro prueba que las estimaciones no cambiaron después, no que nadie haya visto esos valores antes.
- Con 104 semanas no se identifican el arrastre ni los canales siempre prendidos.
- El experimento es una sola serie, sin grupo de control: su contrafactual se sesgó y la prueba placebo era demasiado ancha para detectarlo.
- La especificación base subestima Meta y TV (−71%) y sobrestima Apple Search (+99%); la verdad queda fuera del intervalo del 90% en Meta y TV.
- `tv_grp` está en GRP y necesita un costo por punto para calcular su ROI.

**Próximos pasos:** código compartido y guía de lectura · evaluación en muchos datasets simulados y potencia del experimento · T11 MMM sobre `first_deposit`.
