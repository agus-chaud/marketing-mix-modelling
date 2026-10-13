# Pre-registro de la recomendación de presupuesto (T9.2)

**Fecha:** 2026-10-13 · **Estado:** la recomendación todavía no se comparó con el script generador.

Este archivo fija la recomendación del MMM base y la ganancia que promete **antes** de medirla con la verdad. Fuente: `03_notebooks/06_Presupuesto.ipynb`, secciones 1–5 (MMM base con 104 semanas, semilla 42; reglas de DEC-019).

## 1. Recomendación

Mismo presupuesto semanal: 140.964 € (promedio de las últimas 13 semanas, sin TV). Límite de ±30% por canal.

| Canal | Actual (€/semana) | Recomendado (€/semana) | Cambio |
|---|---|---|---|
| `google_brand_spend` | 23.204 | 30.165 | +30% |
| `google_generic_spend` | 56.050 | 39.235 | −30% |
| `google_uac_spend` | 12.623 | 16.410 | +30% |
| `meta_spend` | 27.679 | 27.324 | −1% |
| `apple_search_spend` | 12.441 | 16.173 | +30% |
| `tiktok_spend` | 2.388 | 3.104 | +30% |
| `ooh_spend` | 6.579 | 8.553 | +30% |

## 2. Lo que promete el modelo

- Ganancia: **+646 altas por semana** (intervalo del 90%: +41 a +1.264).
- Probabilidad de que el nuevo reparto traiga más altas, según el modelo: 96%.

## 3. Cómo se va a evaluar (fijado antes de mirar)

1. **Ganancia real:** altas por semana con el reparto recomendado menos altas con el actual, usando las curvas verdaderas del generador (adstock normalizado + Hill) con gasto constante.
2. **Éxito:** la ganancia real es positiva.
3. **Calibración de la promesa:** si la ganancia real cae dentro del intervalo del 90% del modelo.
4. **Techo:** el mejor reparto posible con la verdad, con los mismos límites (±30%, mismo presupuesto, TV fuera). Se reporta qué parte de ese techo capturó la recomendación.
5. **Expectativa declarada:** la recomendación le saca plata a Google Generic, que el modelo subestima (−39% en la T8), y le da más a Apple Search, que sobrestima (+99%). Por eso se espera una ganancia real menor que la prometida, y posiblemente negativa.

Ningún número de este archivo se modifica después de ver la verdad.
