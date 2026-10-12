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
