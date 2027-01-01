# Resultados en detalle

Tablas completas del proyecto. Para empezar, conviene leer la [guía](guia.md).

**En resumen:** el modelo recomienda bien hacia dónde mover el presupuesto, pero estima mal el aporte de varios canales y promete más ganancia de la que consigue. El experimento de Brand no tenía potencia para corregirlo.

## Por qué es difícil

Un MMM reparte las altas semanales entre canales, tendencia y factores externos. No sigue a cada usuario, así que también mide canales como TV. Tres cosas pueden engañarlo:

- **La tendencia:** las altas crecen 20,6% por año, y el gasto en Brand y Apple crece con ellas (r = 0,57 y 0,45).
- **Canales que nunca se apagan:** sin semanas de contraste, su efecto sale casi todo del prior.
- **Variables que son consecuencia de las altas**, usadas como si fueran causa.

Las estimaciones se registraron antes de abrir los valores verdaderos (T8), con una salvedad: ver [Limitaciones](#limitaciones).

## Fases

| Fase | Qué se hizo |
|---|---|
| T2–T3 Datos | Source y staging en dbt; 31 tests. Último build: PASS=32 (2 modelos + 30 tests), WARN=1, ERROR=0 |
| T4 EDA | 5 preguntas en SQL, hipótesis H1–H5 ([informe](../06_resultados/eda/EDA_report.md)) |
| T5 Mart | Tendencia explícita (`time_index`) y holdout de las últimas 13 semanas |
| T6 MMM base | Ajuste con 91 semanas, evaluación en 13, reajuste con 104 |
| T7 Experimento | Go-dark simulado por un laboratorio ciego; efecto estimado en PyMC |
| T8 Calibración y verdad | Mismo MMM con y sin lift test; estimaciones pre-registradas antes de abrir el ground truth |
| T9 Presupuesto | Optimizador de PyMC-Marketing con ±30% por canal; recomendación pre-registrada y medida con la verdad ([informe](../06_resultados/presupuesto/informe_presupuesto.md)) |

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

## Evaluación en 30 datasets

El resultado de un solo dataset puede ser suerte. Se repitió todo en 30 datasets nuevos del mismo negocio, con las reglas [fijadas antes](../06_resultados/evaluacion/preregistro.md). Detalle en el [notebook 08](../03_notebooks/08_Evaluacion_Muchos_Datasets.ipynb).

| Versión | Error medio por canal | Diferencia con `base` (95%) | Ganancia real (altas/semana) |
|---|---|---|---|
| `base` | 48,0% | | +205 |
| `calibrado` con el experimento | 50,2% | +2,2 puntos (1,3 a 3,4) | +194 |
| `calibrado_ideal`, experimento sin sesgo | 49,7% | +1,7 puntos (0,5 a 3,2) | +188 |
| `priors_iguales` | 69,0% | +21,0 puntos (19,1 a 22,8) | +163 |
| `priors_por_gasto` | 63,7% | +15,7 puntos (13,0 a 18,1) | +70 |

Referencias de ganancia: regla simple +178, máximo posible +295. La ventaja de `base` sobre la regla simple es de +27 (95%: −10 a +60).

## Potencia del experimento de Brand

Porcentaje de veces que cada diseño detecta un efecto real de unas 1.260 altas por semana. El objetivo habitual es 80%. Detalle en el [notebook 09](../03_notebooks/09_Potencia_Experimento.ipynb).

| Diseño | 8 semanas | 16 | 24 | 52 |
|---|---|---|---|---|
| Apagado continuo (T7) | 12% | 17% | 15% | 16% |
| Encendido y apagado | 7% | 17% | 20% | 22% |
| Regiones, 0% del ruido en común | 18% | 23% | 28% | 35% |
| Regiones, 50% | 25% | 36% | 42% | 58% |
| Regiones, 90% | 61% | **84%** | **92%** | **99%** |

Figuras: [modelo](../06_resultados/modelado/figs/) · [experimento](../06_resultados/experimento/figs/) ·
[calibración y verdad](../06_resultados/calibracion/figs/) · [presupuesto](../06_resultados/presupuesto/figs/) ·
[evaluación y potencia](../06_resultados/evaluacion/figs/) ·
[EDA](../06_resultados/eda/figs/)

## Limitaciones

- **Datos simulados.** Validan el método, no un negocio real.
- **Un solo negocio.** Los 30 datasets comparten las curvas verdaderas: cubren otros sorteos, no otras empresas.
- **La verdad no estuvo del todo sellada.** Hasta la DEC-021, el glosario y la descripción del dataset incluían los ROAS y adstock verdaderos. El pre-registro prueba que las estimaciones no cambiaron después, no que nadie haya visto esos valores antes.
- **Dependencia del prior.** Con el mismo prior para todos los canales, el error sube de 48% a 69%. Con 104 semanas no se identifican el arrastre ni los canales siempre prendidos.
- **Sesgo por canal.** En promedio de 30 datasets, el modelo ve el 31% de las altas de TV, el 45% de TikTok y el 46% de Meta, y 1,9 veces las de Apple Search.
- **El experimento no tiene grupo de control.** Su contrafactual quedó alto por el ruido de ese sorteo, y la prueba placebo era demasiado ancha para detectarlo.
- **TV no tiene ROI.** Se mide en GRP y falta un costo por punto.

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

Índice completo: [`decisions.md`](../decisions.md) (DEC-001 a DEC-023).
