# ¿Qué publicidad trae clientes de verdad?

**Un banco digital simulado gasta unos 141.000 € por semana en publicidad. Este proyecto estima cuántos clientes trae cada canal y recomienda cómo repartir mejor esa plata.**

![Cambio de gasto recomendado por canal: sacar 16.800 euros por semana de Google genérico y repartirlos entre Google marca, Google apps, Apple Search, vía pública y TikTok. Resultado: 227 clientes nuevos más por semana con el mismo presupuesto](docs/img/plan_presupuesto.png)

`Python` · `SQL` · `dbt` · `DuckDB` · `PyMC-Marketing` · `GitHub Actions`

> Trabajar con datos simulados permite algo imposible con datos reales: comparar lo que dice el modelo con la respuesta correcta.

## El proyecto en un minuto

- **El problema.** El banco se anuncia en 8 canales a la vez (los 7 del gráfico y TV, que no se mide en euros). Cuando llega un cliente nuevo, no se sabe cuál lo trajo.
- **La solución.** Un *Marketing Mix Model*: un modelo estadístico que usa 104 semanas de historia para separar el aporte de cada canal.
- **El resultado.** Mover el gasto según el modelo suma 227 clientes por semana, cerca del 1%. Es el 72% de la mejora máxima posible.

## Lo que aprendí

1. **Predecir bien no es entender bien.** El modelo predice con un 11,7% de error, pero se equivoca en un 45% al estimar el aporte de cada canal. Sin conocer la verdad, ese segundo error no se ve.
2. **Un experimento mal diseñado empeora las cosas.** Simulé apagar los anuncios de marca en Google durante 8 semanas. Ese diseño detecta el efecto solo el 12% de las veces, y usarlo para ajustar el modelo lo hizo menos preciso.
3. **Un resultado puede ser suerte.** Repetí la evaluación en 30 datasets nuevos, con las reglas escritas de antemano. El modelo original siguió siendo el mejor de cinco.
4. **Hay que compararse con algo simple.** En esos 30 datasets el modelo suma 205 clientes por semana, y recortar 30% el canal más grande suma 178. La diferencia puede ser azar.

## Qué hay adentro

| Parte | Qué muestra |
|---|---|
| [SQL y dbt](dbt/) | Limpieza de datos con 31 tests automáticos |
| [Modelo bayesiano](03_notebooks/03_MMM_Base.ipynb) | Estimación del aporte de cada canal, con su margen de error |
| [Diseño de experimentos](03_notebooks/09_Potencia_Experimento.ipynb) | Qué prueba habría servido, calculado antes de gastar |
| [Evaluación en 30 datasets](03_notebooks/08_Evaluacion_Muchos_Datasets.ipynb) | Comparación de cinco versiones del modelo |
| [Informe para negocio](06_resultados/presupuesto/informe_presupuesto.md) | La recomendación, sin tecnicismos |
| [Código](src/mmm_neobank/) y [tests](tests/) | Se verifican solos en cada cambio, con GitHub Actions |

**Para seguir leyendo:** [guía desde cero](docs/guia.md) · [resultados completos](docs/resultados.md) · [por qué se tomó cada decisión](decisions.md)

## Cómo correrlo

Con Python 3.12, desde la raíz del repo:

```bash
pip install -r requirements.txt
python 04_scripts/generar_datos.py                      # crea los datos
dbt build --project-dir dbt --profiles-dir dbt          # los limpia y los valida
python -m pytest                                        # prueba el código
```

Después se pueden abrir los notebooks en orden, del `01` al `09`. Los detalles están en [cómo reproducir](docs/reproducir.md).

## Límites

- Los datos simulados validan el método, no un negocio real.
- El modelo subestima TV, TikTok y Meta, y sobrestima Apple Search.
- Sus resultados dependen mucho de los supuestos iniciales. [Todos los límites](docs/resultados.md#limitaciones).

**Próximo paso:** repetir el análisis con los clientes que además hacen su primer depósito.

## Licencia

Código: [MIT](LICENSE). Datos: [neobank-de-mmm](https://www.kaggle.com/datasets/paolobaldriga/neobank-de-mmm), de Paolo Baldriga, con licencia CC BY-SA 4.0. Esa licencia cubre también los archivos derivados: `02_datos/01_Originales/`, `01_Documentos/` y `99_otros/ground_truth_SELLADO/`.
