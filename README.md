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

- **El modelo base fue el más cercano a la verdad:** error medio por canal del 45%, contra 59% del modelo calibrado con el experimento. Meta y TV quedan muy subestimados en los dos.
- **El experimento sobrestimó a Google Brand 3,6 veces** (4.542 altas por semana contra 1.258 reales), y calibrar con él le pasó ese error al modelo.
- **Predecir bien no alcanza.** Los dos modelos predicen con 11,7% de error y atribuyen distinto. Una regresión sin ningún canal ya logra 12,9%.
- **La recomendación de presupuesto funciona, con una ganancia menor que la prometida:** +227 altas por semana contra +646. Solo el 0,6% de los repartos al azar la iguala, aunque recortar 30% el canal más grande ya suma 220 ([notebook 07](03_notebooks/07_Referencias_Simples.ipynb)).

Más: [resultados en detalle](docs/resultados.md) · [informe para negocio](06_resultados/presupuesto/informe_presupuesto.md) · [decisiones técnicas](decisions.md) · [diccionario de datos](01_Documentos/neobank_de_glossary.md)

## Estructura

```
docs/            guía para empezar y resultados en detalle
03_notebooks/    01 datos · 02 EDA · 03 modelo base · 04 experimento · 05 calibración y verdad · 06 presupuesto · 07 referencias
src/mmm_neobank/ código que comparten los notebooks
tests/           tests de Python
dbt/             limpieza, tabla de modelado y tests de datos
analysis/        consultas SQL y gráficos del EDA
04_scripts/      generar los datos y correr consultas SQL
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
4. Correr los notebooks `01` a `07` en orden. El 05 es el más lento: unos 15 minutos (4 ajustes MCMC).
   Los notebooks 05 y 06 leen el pre-registro del historial de git, así que necesitan un clon
   completo (sin `--depth`).

En otro sistema operativo el muestreo varía apenas: en Linux, Brand da 141.600 altas en lugar de 144.722,
con las mismas conclusiones. Los notebooks sobrescriben figuras y tablas versionadas; para descartar esos
cambios: `git restore 06_resultados`.

Los tests de Python tardan unos segundos y necesitan los pasos 1 a 3: `python -m pytest`. GitHub Actions
repite todo eso en cada pull request.

## Limitaciones y próximos pasos
- Los datos son simulados: validan el método, no un negocio real.
- **El sellado de la verdad no fue completo.** Hasta la DEC-021, el glosario y la descripción del dataset incluían los ROAS y adstock verdaderos, fuera de la carpeta sellada. El pre-registro prueba que las estimaciones no cambiaron después, no que nadie haya visto esos valores antes.
- Con 104 semanas no se identifican el arrastre ni los canales siempre prendidos.
- El experimento es una sola serie, sin grupo de control: su contrafactual se sesgó y la prueba placebo era demasiado ancha para detectarlo.
- La especificación base subestima Meta y TV (−71%) y sobrestima Apple Search (+99%); la verdad queda fuera del intervalo del 90% en Meta y TV.
- `tv_grp` está en GRP y necesita un costo por punto para calcular su ROI.

**Próximos pasos:** evaluación en muchos datasets simulados y potencia del experimento · T11 MMM sobre `first_deposit`.

## Licencia

El código de este repo tiene licencia [MIT](LICENSE). El dataset [neobank-de-mmm](https://www.kaggle.com/datasets/paolobaldriga/neobank-de-mmm), de Paolo Baldriga, es CC BY-SA 4.0. Esa licencia, y no la MIT, cubre sus archivos y los que derivan de ellos: `02_datos/01_Originales/`, `01_Documentos/` y `99_otros/ground_truth_SELLADO/`.
