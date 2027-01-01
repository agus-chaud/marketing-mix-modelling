# Pre-registro: evaluación en 30 datasets y potencia del experimento

**Fecha:** 2026-12-31 · **Estado:** ninguna de las dos evaluaciones corrió todavía.

Este archivo fija qué se compara y con qué regla **antes** de ver los resultados. Se versiona en un commit propio.

**Qué se sabía al escribirlo.** La verdad está abierta desde la T8, así que esto no es una prueba a ciegas. Además hubo un piloto con 12 sorteos de ruido sobre el dataset original: el modelo base tuvo un error medio de 47%, los priors por gasto 67%, y el base le ganó al calibrado en 5 de 8 casos. Los datasets 9001 a 9004 se usaron para probar el código y no entran en la evaluación.

## Parte 1. Cinco versiones del modelo en 30 datasets

**Datasets.** Semillas 101 a 130 de `run_lab(seed)`. Cambian el gasto, los controles y el ruido. No cambian las curvas de los canales, el calendario ni el momento en que cada canal se prende y se apaga. Las altas verdaderas de cada canal suman lo mismo en todos.

| Versión | Qué cambia respecto del modelo base (DEC-012) |
|---|---|
| `base` | Nada |
| `calibrado` | Suma el go-dark de 8 semanas, medido con el método del notebook 04 |
| `calibrado_ideal` | Suma un experimento imaginario: sin sesgo y con desvío de 500 altas por semana |
| `priors_iguales` | Mismo prior para los 8 canales (σ = 0,2125) |
| `priors_por_gasto` | Prior proporcional al gasto de cada canal, la idea del ejemplo oficial de PyMC-Marketing |

Las dos versiones de priors mantienen la suma de σ del modelo base (1,7), para cambiar una sola cosa.

**Muestreo.** 4 cadenas, 500 de calentamiento y 500 muestras, `target_accept` 0,95. Es más corto que en los notebooks para poder correr 150 ajustes.

**Reglas:**

1. **Medida principal:** error relativo por canal, `|estimado − verdad| / verdad`, promediado entre los 8 canales de cada dataset.
2. **Comparación:** cada versión contra `base`, dataset por dataset. Una diferencia se considera real si el intervalo del 95% de la diferencia media (bootstrap de los 30 datasets) no incluye el cero.
3. **Sesgo y cobertura por canal:** estimado sobre verdad, y porcentaje de datasets con la verdad dentro del intervalo del 90%.
4. **Decisión de negocio:** ganancia real del reparto que recomienda cada versión (reglas de DEC-019), contra la regla simple del notebook 07 y contra el máximo posible.
5. **Experimento descartado:** si el efecto medido es cero o negativo, no sirve para calibrar una curva creciente. El analista se queda con `base`, y ese dataset cuenta igual.
6. **Convergencia:** se informan todos los datasets. Si algún ajuste tiene r-hat > 1,01, se repite la comparación principal sin esos datasets y se informa si cambia la conclusión.

**Lo que se espera:** `calibrado` no mejora a `base`; `calibrado_ideal` mejora en Brand y casi no cambia el promedio; `priors_por_gasto` empeora. En `priors_iguales` no hay una expectativa clara.

## Parte 2. Potencia de tres diseños para medir Brand

**Potencia:** porcentaje de repeticiones en que el intervalo del 90% del efecto queda por encima de cero. Objetivo: 80%. Se hacen 2.000 repeticiones por diseño, con duraciones de 8, 16, 24 y 52 semanas. Solo cambia el ruido.

| Diseño | Cómo funciona | Cómo se mide |
|---|---|---|
| Apagado continuo | Brand apagado todo el período | Notebook 04: predecir las altas con Brand prendido y restar |
| Encendido y apagado | Bloques de 4 semanas apagado y 4 prendido | La misma regresión, con una variable que indica "apagado" |
| Por regiones | Brand apagado en 8 de 16 regiones iguales | Diferencia entre las dos mitades, antes y durante el test |

En los tres se excluye la semana posterior a cada cambio, por el arrastre.

**Supuesto del diseño por regiones.** El generador es de un solo mercado, así que hay que suponer cuánto del ruido semanal es común a todo el país. Lo común se cancela al comparar regiones; lo propio de cada región, no. Se informan tres casos: 0%, 50% y 90% de la varianza en común. El ruido nacional es el mismo en los tres.

**Lo que se espera:** ningún diseño nacional de 8 semanas llega al 80%, y el resultado por regiones depende sobre todo del supuesto.
