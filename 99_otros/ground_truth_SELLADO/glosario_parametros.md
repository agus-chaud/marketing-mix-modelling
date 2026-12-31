# Glosario: parámetros verdaderos (SELLADO)

> No abrir antes de ajustar un modelo. Esta sección estaba en `01_Documentos/neobank_de_glossary.md` hasta la DEC-021.
> Sus cifras de ROAS y participación son de otra versión del dataset y difieren de `neobank_de_ground_truth.json`, que es la fuente que usa el proyecto.

---

## Data Generating Process Summary

```
adstock(x; alpha, L=8) = normalized geometric adstock
saturation(z; ec, slope) = Hill function: z^slope / (z^slope + ec^slope)
  where z = adstocked_spend / mean(adstocked_spend)

contribution_ch = beta_ch × saturation(adstock(spend_ch))

KPI = (baseline_trend + seasonality + events + controls + Σ contributions) × lognormal(σ=0.12)
```

**Baseline share:** ~41% of KYC  
**Media total share:** ~38% of KYC  
**Controls + events share:** ~21% of KYC  
**Noise:** lognormal σ=0.12, CV(KYC) ≈ 17%

---

## Parameter Recovery Targets

*From `neobank_de_ground_truth.json` — revealed here for reference. In a proper parameter recovery exercise, do not consult this until after fitting.*

| Channel | True ROAS (KYC/EUR) | True contrib share | Adstock α | Hill ec | Hill slope |
|---------|--------------------|--------------------|-----------|---------|------------|
| google_brand | 0.049 | 5.3% | 0.35 | 0.7 | 1.6 |
| google_generic | 0.035 | 8.9% | 0.50 | 1.0 | 1.3 |
| google_uac | 0.093 | 4.9% | 0.60 | 1.1 | 1.4 |
| meta | 0.063 | 6.7% | 0.65 | 1.2 | 1.2 |
| apple_search | 0.058 | 3.1% | 0.45 | 0.9 | 1.5 |
| tiktok | 0.147 | 2.7% | 0.72 | 1.3 | 1.1 |
| tv_grp | 27.0 KYC/GRP | 4.0% | 0.88 | 0.8 | 1.0 |
| ooh | 0.061 | 2.2% | 0.55 | 1.0 | 1.2 |

**ROI ranking (true):** TikTok > UAC > OOH ≈ Apple ≈ Meta > Brand > Generic

---

## Suggested Experiments

1. **Baseline recovery:** Does your model recover a baseline share near 41%?
2. **ROI ranking:** Does the model rank TikTok as the most efficient channel?
3. **Adstock identification:** Can you distinguish fast-decay (Brand α=0.35) from slow-decay (TV α=0.88)?
4. **Structural break:** Does including `regulatory_update_dummy` improve fit? What happens to baseline if you omit it?
5. **Endogeneity trap:** Run with/without `referral_count` as control. How much does paid ROAS change?
6. **Prior sensitivity:** Flat priors vs informative priors — which recovers the ROI ranking better?
7. **Framework comparison:** Fit with Google Meridian and PyMC-Marketing. Which framework recovers parameters more accurately on this dataset?
