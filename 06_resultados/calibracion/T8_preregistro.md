# Pre-registro de estimaciones (T8.3)

**Fecha:** 2026-10-13 · **Estado del ground truth:** sellado (`99_otros/ground_truth_SELLADO/` y el diccionario de verdad de `neobank_de_dgp.py` sin abrir).

Este archivo fija las estimaciones de los dos modelos **antes** de ver la verdad. Se versiona en un commit propio: la fecha y el hash del commit prueban que los números no se ajustaron después. Fuente: `03_notebooks/05_MMM_Calibrado.ipynb` (ajustes con 104 semanas, semilla 42; especificación DEC-012; calibración DEC-016).

## 1. Altas atribuidas por canal en 104 semanas

Media e intervalo del 90%. ROAS = altas por cada 1.000 € gastados (TV: por cada 1.000 GRP).

| Canal | Base | Calibrado | ROAS base | ROAS calibrado |
|---|---|---|---|---|
| `google_brand_spend` | 144.722 (9.176–392.157) | 291.684 (72.720–517.192) | 63,9 | 128,8 |
| `google_generic_spend` | 126.060 (7.793–386.241) | 117.577 (6.852–373.515) | 23,7 | 22,1 |
| `google_uac_spend` | 143.797 (41.848–313.174) | 141.069 (40.201–304.981) | 137,2 | 134,6 |
| `meta_spend` | 45.693 (5.077–103.101) | 44.914 (4.470–104.709) | 20,6 | 20,2 |
| `apple_search_spend` | 144.684 (10.355–382.662) | 137.838 (8.944–371.420) | 129,9 | 123,8 |
| `tiktok_spend` | 55.744 (10.604–124.498) | 54.764 (10.081–119.543) | 179,8 | 176,6 |
| `tv_grp` | 26.735 (2.454–62.041) | 26.817 (2.780–62.365) | 8.145,5 | 8.170,4 |
| `ooh_spend` | 38.094 (2.862–97.850) | 38.831 (3.284–101.216) | 48,6 | 49,6 |

## 2. Efecto de apagar Google Brand

Altas perdidas por semana al pasar de 23.204 € a 0 (media e intervalo del 90%).

| Fuente | Altas por semana |
|---|---|
| MMM base | 1.438 (92–3.885) |
| MMM calibrado | 2.884 (735–5.109) |
| Experimento (T7) | 4.542 (2.171–6.972) |

## 3. Cómo se va a evaluar (fijado antes de mirar)

1. **Unidad de comparación:** altas atribuidas y ROAS por canal en las 104 semanas, calculados con los parámetros verdaderos del script generador. No se comparan parámetros crudos: el generador usa saturación Hill y el modelo, logística.
2. **Error por canal:** error relativo de la media, `|estimado − verdad| / verdad`.
3. **Cobertura:** si la verdad cae dentro del intervalo del 90% de cada modelo.
4. **Ganador por canal:** el modelo con menor error relativo. **Ganador global:** el que gana en más canales; en caso de empate, el de menor error medio.
5. **Brand:** se compara el efecto de apagarlo (sección 2) contra el efecto verdadero en las 8 semanas del experimento, calculado con el script del laboratorio. Con eso también se evalúa la estimación de la T7 (4.542).
6. **Expectativa declarada:** el calibrado debería acercarse más en Brand; en el resto de los canales se espera poca diferencia entre los dos modelos.

Ningún número de este archivo se modifica después de abrir el ground truth.
