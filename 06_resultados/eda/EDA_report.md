# Informe de EDA — MMM neobank

Análisis exploratorio de solo lectura sobre `stg_neobank__weekly` (104 semanas, 2021-01-04 a 2022-12-26).
Cada pregunta tiene su consulta SQL en `analysis/sql/eda/`, su bloque en `analysis/eda.py` y sus figuras en `06_resultados/eda/figs/`.

Para reproducir una pregunta (desde la raíz del proyecto, con el Python del entorno `mmm_argentina`):

```
python analysis/eda.py --block q1
```

## Roles de las variables

| Rol | Columnas |
|---|---|
| Target | `kyc_completed` |
| Excluidas (consecuencia del target) | `first_deposit`, `mau_delta` |
| Medios | 7 gastos en EUR + `tv_grp` (GRP) |
| Controles continuos | BCE, confianza GfK, DAX, temperatura, Google Trends, desempleo, ranking en la app |
| Control sospechoso | `referral_count` (ver Q5) |
| Flags 0/1 | Navidad, enero, verano, COVID, Ucrania, competencia, PSD2, suba BCE, outlier de gasto |
| Estacionalidad | `sin52`, `cos52` |

Consulta: `analysis/sql/eda/00_typing.sql`.

---

## Q1 — ¿Cómo evolucionan las altas?

**Qué se buscó:** separar lo que no es marketing (tendencia, estacionalidad, eventos), porque eso debe quedar en la base del modelo.

**Evidencia:** `01_q1_kpi_weekly.sql`, `02_q1_kpi_by_year.sql`, `03_q1_kpi_by_event.sql`; figura `Q1_kpi_weekly_events.png`.

| Hallazgo | Cifra |
|---|---|
| Tendencia creciente | media semanal 17.335 (2021) → 20.898 (2022): +20,6% |
| Estacionalidad | verano −1.534 vs resto; Navidad +1.433 vs resto |
| Ola COVID | media móvil de ~14.700 a ~19.000 en el primer trimestre de 2021 |

**Lectura:** las comparaciones "semana con evento vs resto" están confundidas por la tendencia. El COVID da −1.733 aunque empujó registros, porque cayó al inicio de la serie, cuando la base era más baja. PSD2 da +3.386 inflado porque arranca en septiembre de 2021 y se queda con todo el crecimiento posterior.

**Para el modelado:** incluir tendencia explícita; si se reservan las últimas semanas de 2022 para validar, el modelo deberá extrapolar al tramo más alto de la serie.

---

## Q2 — ¿Cuándo prende y apaga cada canal?

**Qué se buscó:** el modelo aprende el efecto de un canal comparando semanas con y sin gasto; un canal que no varía es difícil de medir.

**Evidencia:** `04_q2_media_activity.sql`, `05_q2_media_weekly.sql`; figuras `Q2_media_flighting.png`, `Q2_budget_share.png`.

| Canal | Semanas activas | % presupuesto EUR | CV | Patrón |
|---|---|---|---|---|
| Google Generic | 104 | 40,7% | 0,24 | siempre prendido, oscila |
| Google Brand | 104 | 17,3% | 0,08 | siempre prendido, casi plano |
| Meta | 60 | 17,0% | 0,92 | en tandas |
| Apple Search | 104 | 8,5% | 0,12 | siempre prendido, casi plano |
| Google UAC | 69 | 8,0% | 0,78 | en tandas |
| OOH | 68 | 6,0% | 0,97 | en tandas |
| TikTok | 40 | 2,4% | 1,53 | en tandas cortas, pico jul-2022 |
| TV | 36 | (GRP) | 1,43 | en tandas de 4 semanas |

**Lectura:** los canales en tandas (Meta, UAC, OOH, TikTok, TV) se pueden identificar bien. Brand y Apple Search están siempre prendidos y casi planos: su efecto se puede confundir con la base.

**Para el modelado:** esperar incertidumbre alta en Brand y Apple Search; un canal siempre prendido es buen candidato para el lift test (T7).

---

## Q3 — ¿Los canales se mueven juntos?

**Qué se buscó:** si dos canales suben y bajan al mismo tiempo, el modelo no puede separar sus efectos (multicolinealidad). También se midió la correlación de cada canal con la tendencia temporal.

**Evidencia:** `06_q3_media_correlation.sql`; figura `Q3_media_correlation.png`.

| Par | Correlación (r de Pearson) |
|---|---|
| Google Brand — tendencia | **0,57** |
| Apple Search — tendencia | **0,45** |
| OOH — TV | 0,36 (máxima entre canales) |
| Apple Search — Google Brand | 0,30 |
| Google Generic — tendencia | 0,26 |
| Resto de pares de canales | entre −0,20 y 0,24 |

**Lectura:** entre canales la correlación es baja (máximo |r| = 0,36): la pauta se planificó de forma independiente y el modelo podrá separar los canales entre sí. El riesgo está en otro lado: **Brand y Apple Search se mueven con la tendencia** (r = 0,57 y 0,45). Como las altas también crecen con la tendencia (Q1), el modelo puede atribuir a Brand crecimiento que es del negocio.

**Para el modelado:** la tendencia tiene que entrar al modelo como variable propia; priors conservadores para Brand y Apple Search; el lift test (T7) es la forma de corregir este sesgo.

---

## Q4 — ¿Qué relación hay entre gasto y altas?

**Qué se buscó:** una primera pista de qué canales se asocian con las altas y si el efecto aparece con rezago (adstock). No es una medición causal.

**Método:** antes de correlacionar se quitó la tendencia lineal del KPI (*detrend*: KPI menos su recta de tendencia), para que el crecimiento compartido no infle las correlaciones. Se correlacionó el KPI de cada semana con el gasto de 0 a 4 semanas antes.

**Evidencia:** `07_q4_kpi_media_lags.sql`, `08_q4_kpi_controls.sql`; figura `Q4_kpi_media_lags.png`.

**1. Sin quitar la tendencia, Brand y Apple parecen funcionar; quitándola, no muestran nada.**

| Canal | r sin quitar tendencia | r sin tendencia |
|---|---|---|
| Google Brand | 0,27 | −0,07 |
| Apple Search | 0,26 | 0,01 |
| OOH | 0,19 | 0,27 |
| Google UAC | 0,20 | 0,17 |
| TV | 0,13 | 0,15 |

**2. Algunos canales mantienen la correlación varias semanas después (pista de adstock).**

| Canal | rezago 0 | rezago 1 | rezago 2 | rezago 3 |
|---|---|---|---|---|
| OOH | 0,27 | 0,27 | 0,23 | 0,25 |
| TV | 0,15 | 0,14 | 0,15 | 0,05 |
| Meta | 0,09 | 0,09 | 0,12 | 0,16 |

**3. Controles: dos correlaciones espurias por tendencia compartida.**

| Control | r sin quitar tendencia | r sin tendencia |
|---|---|---|
| Tasa BCE | 0,46 | 0,11 |
| Confianza GfK | −0,38 | 0,06 |
| Temperatura | −0,24 | −0,34 |
| Google Trends | 0,02 | 0,32 |
| Ranking en la app | −0,07 | −0,31 |

**Lectura:**
- Todas las correlaciones con canales son débiles (|r| ≤ 0,27). Es esperable: las altas dependen de 8 canales, eventos, estacionalidad y un ruido de ~12% a la vez, y una correlación de a pares no puede aislar nada de eso. **No indica que los canales no funcionen.**
- La tasa BCE y la confianza GfK se correlacionan con las altas solo porque las tres cambian a lo largo de 2022. Sin tendencia, la relación casi desaparece.
- La temperatura (−0,34) refleja la caída de verano; Google Trends (0,32) y el ranking de la app (−0,31) sí se asocian con las semanas buenas y malas una vez quitada la tendencia.

**Para el modelado:** usar adstock con memoria de varias semanas (TV, OOH, Meta); no elegir controles por su correlación cruda; las magnitudes las tiene que estimar el modelo multivariado, no esta tabla.

---

## Q5 — ¿`referral_count` es causa o consecuencia de las altas?

**Qué se buscó:** decidir si `referral_count` puede entrar al modelo como control. Un control válido tiene que *causar* altas; si solo acompaña al crecimiento o es consecuencia de él, le roba crédito a los canales y a la tendencia.

**Evidencia:** `09_q5_referral_lead_lag.sql`, `10_q5_referral_weekly.sql`; figura `Q5_referral_vs_signups.png`.

| Comparación | r sin quitar tendencia | r sin tendencia |
|---|---|---|
| Referidos vs altas de la semana anterior | 0,45 | −0,17 |
| Referidos vs altas de la misma semana | 0,48 | −0,10 |
| Referidos vs altas de la semana siguiente | 0,53 | 0,06 |
| Referidos vs tendencia temporal | **0,91** | — |
| Altas vs tendencia temporal | 0,57 | — |

**Lectura:**
- `referral_count` es casi una copia de la tendencia (r = 0,91): sube de forma pareja durante los dos años.
- Su correlación con las altas (~0,5) desaparece al quitar la tendencia (entre −0,17 y 0,06). Semana a semana, los referidos no acompañan las subidas y bajadas de las altas: no hay señal de que las causen.
- La comparación con rezagos no alcanza para probar la dirección causal: sin tendencia, ninguna de las tres supera |r| = 0,17. La evidencia decisiva es la redundancia con la tendencia.

**Para el modelado:** excluir `referral_count`. Junto con la tendencia, competiría con ella (r = 0,91) y el modelo repartiría el crecimiento entre las dos de forma arbitraria. Decisión DEC-009.

---

## Hipótesis para el modelado

Todas tienen nivel de evidencia **exploratoria**: surgen de correlaciones y gráficos, no de un modelo. La columna *Estado tras T8* resume lo que mostró el MMM base (`03_notebooks/03_MMM_Base.ipynb`, DEC-012) y su contraste con el ground truth (`03_notebooks/05_MMM_Calibrado.ipynb`, DEC-017).

| ID | Hipótesis | Evidencia | Cómo se valida | Estado tras T8 |
|---|---|---|---|---|
| H1 | Sin tendencia explícita, el modelo sobrestima Google Brand y Apple Search | Q3 (r con tendencia 0,57 y 0,45); Q4 (r cae a −0,07 y 0,01 sin tendencia) | Modelo con y sin tendencia; contraste con ground truth en T8 | **Parcial.** Con la tendencia en el modelo, Brand queda cerca de la verdad (+16%), pero Apple Search igual se sobrestima al doble (+99%). No se ajustó un modelo sin tendencia |
| H2 | TV, OOH y Meta tienen efecto arrastre de varias semanas | Q4 (r estable hasta rezago 2–3) | Adstock estimado por el modelo (T6) | **Confirmada por la verdad, no por el modelo.** El arrastre real es largo (TV 0,88, Meta 0,65, OOH 0,55), pero `adstock_alpha` (0,23–0,31) quedó en el prior. TV y Meta terminan subestimados un 71% |
| H3 | Brand y Apple Search tendrán la mayor incertidumbre de ROI | Q2 (CV 0,08 y 0,12, siempre prendidos) | Ancho del intervalo posterior en T6; lift test en T7 | **Confirmada.** La posterior de su efecto es casi igual al prior (relación de anchos 0,93 y 0,97, contra 0,39–0,61 en los demás canales). La verdad lo confirma: Apple Search tiene el mayor error (+99%) |
| H4 | Temperatura y estacionalidad explican la caída de verano | Q1 (verano −1.534); Q4 (temperatura r = −0,34 sin tendencia) | Contribución de controles en T6 | **Rechazada para la temperatura.** En el generador, el verano resta 750 altas por semana en la base y la temperatura apenas −18 por desvío: la caída es estacional |
| H5 | `referral_count` sesgaría el modelo si se incluye | Q5 (r = 0,91 con tendencia) | Opcional: ajustar con y sin la variable y comparar con ground truth | **Confirmada.** El efecto causal verdadero es casi nulo (2 altas por referido); excluirla fue correcto (DEC-009) |

## Pendientes para las fases siguientes

| Hallazgo | Columnas | Fase | Estado |
|---|---|---|---|
| Incluir tendencia como variable propia | `week_start` | T5/T6 | Hecho: `trend` = `time_index`/103 como control (DEC-010, DEC-012) |
| Excluir variables post-tratamiento y proxies de tendencia | `first_deposit`, `mau_delta`, `referral_count` | T5 | Hecho (DEC-009) |
| Elegir controles por lógica causal, no por correlación cruda | controles macro | T6 | Hecho: 7 controles; macro, temperatura, Google Trends y ranking de la app fuera (DEC-012) |
| Definir semanas de validación (las finales de 2022 son las más altas de la serie) | `week_start` | antes de T6 | Hecho: holdout de 13 semanas, MAPE 11,7% (DEC-010) |
| Candidato a lift test: canal siempre prendido (Brand o Apple Search) | `google_brand_spend`, `apple_search_spend` | T7 | Hecho para Brand (T7, DEC-013/DEC-014): apagado 8 semanas, efecto 4.542 altas/semana, 3,3 veces lo que estimaba el MMM base. Contra la verdad (T8, DEC-017): el efecto real es 1.258; el experimento estaba sesgado |
