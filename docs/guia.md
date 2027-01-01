# Guía para entender el proyecto

Para quien sabe algo de Python y pandas y nunca hizo un Marketing Mix Model. Se lee en unos 10 minutos.

## La historia en seis pasos

Un neobanco invierte en 8 canales de publicidad y quiere saber cuántas **altas** (clientes nuevos verificados, `kyc_completed` en los datos) trae cada uno. Los datos son **simulados**: existe un script que los generó, así que se puede comparar cada estimación con la verdad.

```mermaid
flowchart LR
    A[CSV generado] --> B[DuckDB + dbt] --> D[MMM base]
    E[Brand apagado<br/>8 semanas] --> F[Efecto estimado] --> H[MMM calibrado]
    B --> H
    D --> I[Comparación con la verdad]
    H --> I
    D --> J[Reparto de presupuesto]
    J --> I
```

1. **Datos.** SQL limpia el CSV y arma una tabla con una fila por semana.
2. **Modelo base.** Separa las altas de cada semana entre canales, tendencia, estacionalidad y eventos.
3. **Experimento.** Se simula apagar Google Brand para medir su efecto de forma directa.
4. **Verdad.** El modelo con experimento y el modelo sin experimento se comparan con los valores reales.
5. **Presupuesto.** Con el modelo que ganó, se busca un reparto mejor de la misma plata.
6. **Repetición.** Todo se repite en 30 datasets nuevos, para saber si el resultado fue suerte.

**El resultado menos esperado:** el experimento salió mal y empeoró el modelo. Un experimento también es una estimación, con su propio error. El [notebook 09](../03_notebooks/09_Potencia_Experimento.ipynb) muestra que era esperable: con ese diseño, 88 de cada 100 intentos no detectan nada.

## Conceptos

| Concepto | En simple | Dónde aparece |
|---|---|---|
| MMM | Regresión que reparte las altas semanales entre canales y todo lo demás | Notebook 03 |
| Adstock | La publicidad de hoy sigue trayendo altas las semanas siguientes, cada vez menos | `GeometricAdstock` |
| Saturación | Cada euro extra en un canal rinde menos que el anterior | `LogisticSaturation` |
| Prior | Lo que se supone de un parámetro antes de ver los datos | `build_model_config` |
| Posterior | Lo que se cree del parámetro después de verlos. No es un número: son miles de valores plausibles | `idata.posterior` |
| MCMC | El método que genera esos miles de valores | `fit_mmm` |
| r-hat, ESS, divergencias | Controles de que el MCMC funcionó. Si fallan, los resultados no se leen | `convergence_report` |
| Holdout | Semanas que el modelo no ve, para medir su predicción | `split_holdout` |
| MAPE | Error promedio de la predicción, en porcentaje | `error_metrics` |
| Contrafactual | Lo que habría pasado sin el cambio. No se observa: se estima | Notebook 04 |
| Lift test | Experimento que cambia el gasto de un canal para medir su efecto | Notebooks 04 y 05 |
| Potencia | Probabilidad de que un experimento detecte un efecto que existe. Se calcula antes de hacerlo | Notebook 09 |
| Sesgo | Equivocarse siempre para el mismo lado. Repetir muchas veces lo separa de la mala suerte | Notebook 08 |
| Pre-registro | Escribir la estimación y la regla de evaluación antes de ver la respuesta | Notebooks 05 y 06 |

## Cuatro ideas que conviene llevarse

- **Predecir bien no es atribuir bien.** El modelo base y el calibrado predicen con el mismo error (11,7%) y dan respuestas muy distintas sobre Google Brand.
- **Un canal siempre prendido no se puede medir mirando el pasado.** Si Brand nunca se apagó, los datos no muestran cómo sería el mundo sin él. La estimación sale casi toda del prior.
- **Un solo resultado es una anécdota.** En el dataset original, los dos modelos se separan por 14 puntos de error. En 30 datasets, por 2.
- **Un número necesita una referencia.** El 11,7% parece muy bueno hasta saber que una regresión sin ningún canal logra 12,9%.

## Por dónde leer

| Si tenés | Leé |
|---|---|
| 5 minutos | El [informe de presupuesto](../06_resultados/presupuesto/informe_presupuesto.md), escrito para negocio |
| Una hora | Los notebooks [03](../03_notebooks/03_MMM_Base.ipynb) (modelo) y [08](../03_notebooks/08_Evaluacion_Muchos_Datasets.ipynb) (¿fue suerte?) |
| Una tarde | Los notebooks 01 a 09 en orden. Se leen sin ejecutarlos: los resultados están guardados |
| Una duda del tipo "¿por qué hicieron esto?" | [`decisions.md`](../decisions.md) |

## Dónde está el código

Los notebooks cuentan la historia; las funciones que comparten están en `src/mmm_neobank/`.

| Archivo | Qué tiene |
|---|---|
| [`datos.py`](../src/mmm_neobank/datos.py) | Lista de canales y controles, carga de la tabla, separación del holdout |
| [`modelo.py`](../src/mmm_neobank/modelo.py) | Priors, modelo, ajuste, diagnósticos y curva de cada canal |
| [`metricas.py`](../src/mmm_neobank/metricas.py) | Error de predicción y altas atribuidas por canal |
| [`experimento.py`](../src/mmm_neobank/experimento.py) | Versión rápida de la regresión del notebook 04 y potencia de tres diseños |
| [`verdad.py`](../src/mmm_neobank/verdad.py) | Curvas verdaderas. Solo para evaluar un modelo ya ajustado |

El modelo del notebook 04 es otro, una regresión más simple, y está explicado paso a paso en ese notebook.

Para ajustar el modelo base, en un notebook abierto en la raíz del repo y con los datos ya generados:

```python
import sys
sys.path.insert(0, "src")

from mmm_neobank.datos import TARGET, X_COLS, load_mart
from mmm_neobank.metricas import contribution_table
from mmm_neobank.modelo import convergence_report, fit_mmm

df = load_mart()
mmm, idata = fit_mmm(df[X_COLS], df[TARGET])      # entre 1 y 3 minutos
print(convergence_report(idata)[1])               # primero, los diagnósticos
print(contribution_table(mmm, idata, df[TARGET].sum()).round(2))
```

Para instalar todo: [cómo reproducir](reproducir.md).

## Para practicar

1. **Cambiar un prior.** En `modelo.py`, subí `SIGMA_BRAND` de 0,1 a 0,25 y volvé a ajustar. ¿Cuánto cambian las altas de Brand? ¿Y el error de predicción?
2. **Romper un test.** Agregá `first_deposit` a `CONTROLS` y corré `python -m pytest`. ¿Qué error evita ese test?
3. **Sumar una referencia.** En el notebook 07, agregá otra predicción simple y compará su MAPE.

Para volver atrás: `git restore src 03_notebooks 06_resultados`.
