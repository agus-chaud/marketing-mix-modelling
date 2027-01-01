# Cómo reproducir el proyecto

Todos los comandos se corren desde la raíz del repo. No hace falta una cuenta de Kaggle.

## 1. Crear el entorno

```bash
conda create -n mmm_argentina python=3.12
conda activate mmm_argentina
pip install -r requirements.txt
python -m ipykernel install --user --name mmm_argentina
```

En Windows, trabajar siempre con el entorno activado (DEC-011). No instalar CausalPy acá: baja PyMC a la versión 5 (DEC-014).

## 2. Generar los datos

```bash
python 04_scripts/generar_datos.py
```

Crea las 104 semanas y las 8 del experimento, sin mostrar los parámetros verdaderos. También sirve el CSV original de [Kaggle](https://www.kaggle.com/datasets/paolobaldriga/neobank-de-mmm) en `02_datos/01_Originales/`: el script conserva los archivos que ya existen.

## 3. Construir la base y correr los tests

```bash
dbt build --project-dir dbt --profiles-dir dbt   # esperado: PASS=32, WARN=1, ERROR=0
python -m pytest                                 # unos segundos
```

GitHub Actions repite los pasos 1 a 3 en cada pull request.

## 4. Correr los notebooks

Del `01` al `09`, en orden. El 05 es el más lento: unos 15 minutos.

- Los notebooks 05 y 06 leen el pre-registro del historial de git: necesitan un clon completo, sin `--depth`.
- Los notebooks sobrescriben figuras y tablas versionadas. Para descartar esos cambios: `git restore 06_resultados`.
- En otro sistema operativo los números varían apenas. En Linux, Brand da 141.600 altas en lugar de 144.722, con las mismas conclusiones.

## 5. Opcional: repetir la evaluación

Los notebooks 08 y 09 leen resultados ya guardados. Para volver a calcularlos:

```bash
python 04_scripts/evaluar_muchos_datasets.py --workers 4   # unos 30 minutos
python 04_scripts/potencia_experimento.py                  # menos de un minuto
```

El primero saltea los datasets que ya están en `06_resultados/evaluacion/`. Para empezar de cero, usar otra carpeta con `--out`.

## Estructura del repo

```
docs/            guía, resultados completos y esta página
03_notebooks/    01 datos · 02 exploración · 03 modelo base · 04 experimento · 05 calibración y verdad
                 06 presupuesto · 07 referencias simples · 08 evaluación en 30 datasets · 09 potencia
src/mmm_neobank/ código que comparten los notebooks
tests/           tests de Python
dbt/             limpieza, tabla de modelado y tests de datos
analysis/        consultas SQL y gráficos de la exploración
04_scripts/      generar datos, correr consultas, repetir la evaluación
06_resultados/   informes, tablas y figuras
99_otros/        parámetros verdaderos: no abrir antes de ajustar un modelo
```
