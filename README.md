# ¿En qué canales conviene invertir? Marketing Mix Model de un neobanco

**Modelo que estima cuántas altas trae cada canal de marketing y cómo repartir mejor el presupuesto.**

`SQL` · `DuckDB` · `dbt` · `Python` · `PyMC-Marketing`

- **Problema:** el neobanco invierte en 8 canales y no sabe cuáles generan altas de verdad.
- **Solución:** datos preparados con DuckDB y dbt (31 tests), un modelo bayesiano y un experimento para contrastarlo.
- **Resultado:** repartir mejor el mismo presupuesto suma 227 altas por semana (cerca del 1%), el 72% de la mejora máxima posible.

Usa 104 semanas (2021–2022) de un neobanco alemán simulado, lo que permite comparar cada estimación con el valor real.

**¿Primera vez con un MMM?** Empezá por la [guía](docs/guia.md): explica el proyecto y los conceptos desde cero.

## Hallazgos clave

![Altas atribuidas a cada canal por los dos modelos, contra el valor real](06_resultados/calibracion/figs/T8_06_truth_vs_models.png)

- **El modelo base es el más cercano a la verdad, y no por casualidad.** En el dataset original su error medio por canal fue del 45%, contra 59% del modelo calibrado con el experimento. En 30 datasets nuevos, ninguna de las otras cuatro versiones lo mejoró: 48% de error contra 50% a 69% ([notebook 08](03_notebooks/08_Evaluacion_Muchos_Datasets.ipynb)).
- **El experimento sobrestimó a Google Brand 3,6 veces** (4.542 altas por semana contra 1.258 reales), y calibrar con él le pasó ese error al modelo. El experimento casi no tenía chances: con 8 semanas detecta el efecto el 12% de las veces. Solo comparar regiones llega al 80% ([notebook 09](03_notebooks/09_Potencia_Experimento.ipynb)).
- **Predecir bien no alcanza.** Los dos modelos predicen con 11,7% de error y atribuyen distinto. Una regresión sin ningún canal ya logra 12,9%.
- **La recomendación de presupuesto funciona, con una ganancia menor que la prometida:** +227 altas por semana contra +646. Solo el 0,6% de los repartos al azar la iguala, aunque recortar 30% el canal más grande ya suma 220 ([notebook 07](03_notebooks/07_Referencias_Simples.ipynb)). En los 30 datasets el modelo gana 205 y la regla simple 178: no alcanza para afirmar que el modelo es mejor.

Más: [resultados en detalle](docs/resultados.md) · [informe para negocio](06_resultados/presupuesto/informe_presupuesto.md) · [decisiones técnicas](decisions.md) · [diccionario de datos](01_Documentos/neobank_de_glossary.md)

## Estructura

```
docs/            guía para empezar y resultados en detalle
03_notebooks/    01 datos · 02 EDA · 03 modelo base · 04 experimento · 05 calibración y verdad · 06 presupuesto · 07 referencias · 08 evaluación en 30 datasets · 09 potencia del experimento
src/mmm_neobank/ código que comparten los notebooks
tests/           tests de Python
dbt/             limpieza, tabla de modelado y tests de datos
analysis/        consultas SQL y gráficos del EDA
04_scripts/      generar los datos, correr consultas SQL y repetir la evaluación
06_resultados/   informes, tablas y figuras
99_otros/        parámetros verdaderos: no abrir antes de ajustar un modelo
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
4. Correr los notebooks `01` a `09` en orden. El 05 es el más lento: unos 15 minutos (4 ajustes MCMC).
   Los notebooks 05 y 06 leen el pre-registro del historial de git, así que necesitan un clon
   completo (sin `--depth`).
5. Opcional: repetir la evaluación. Los notebooks 08 y 09 leen sus resultados ya guardados.
   ```bash
   python 04_scripts/evaluar_muchos_datasets.py --workers 4   # unos 30 minutos
   python 04_scripts/potencia_experimento.py                  # menos de un minuto
   ```
   El primero saltea los datasets que ya están en `06_resultados/evaluacion/`. Para empezar de cero,
   usar otra carpeta con `--out`.

En otro sistema operativo el muestreo varía apenas: en Linux, Brand da 141.600 altas en lugar de 144.722,
con las mismas conclusiones. Los notebooks sobrescriben figuras y tablas versionadas; para descartar esos
cambios: `git restore 06_resultados`.

Los tests de Python tardan unos segundos y necesitan los pasos 1 a 3: `python -m pytest`. GitHub Actions
repite todo eso en cada pull request.

## Limitaciones y próximos pasos
- Los datos son simulados: validan el método, no un negocio real.
- **El sellado de la verdad no fue completo.** Hasta la DEC-021, el glosario y la descripción del dataset incluían los ROAS y adstock verdaderos, fuera de la carpeta sellada. El pre-registro prueba que las estimaciones no cambiaron después, no que nadie haya visto esos valores antes.
- Con 104 semanas no se identifican el arrastre ni los canales siempre prendidos.
- El experimento es una sola serie, sin grupo de control. Su contrafactual quedó alto por el ruido de ese sorteo, y la prueba placebo era demasiado ancha para detectarlo.
- Los 30 datasets son del mismo negocio, con las mismas curvas verdaderas: la evaluación cubre otros sorteos, no otras empresas.
- El modelo base depende mucho de sus priors: con el mismo prior para todos los canales, el error sube de 48% a 69%.
- La especificación base subestima TV, TikTok y Meta y sobrestima Apple Search. En promedio de 30 datasets ve el 31%, 45% y 46% de las altas de los tres primeros, y 1,9 veces las de Apple.
- `tv_grp` está en GRP y necesita un costo por punto para calcular su ROI.

**Próximos pasos:** T11 MMM sobre `first_deposit`.

## Licencia

El código de este repo tiene licencia [MIT](LICENSE). El dataset [neobank-de-mmm](https://www.kaggle.com/datasets/paolobaldriga/neobank-de-mmm), de Paolo Baldriga, es CC BY-SA 4.0. Esa licencia, y no la MIT, cubre sus archivos y los que derivan de ellos: `02_datos/01_Originales/`, `01_Documentos/` y `99_otros/ground_truth_SELLADO/`.
