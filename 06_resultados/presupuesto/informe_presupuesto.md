# Informe: cómo repartir el presupuesto de marketing

**Para:** equipo de marketing y dirección · **Fecha:** 2026-10-13 · **Base:** `03_notebooks/06_Presupuesto.ipynb` (DEC-018, DEC-019)

## La respuesta corta

Con el mismo presupuesto semanal (unos 141.000 €, sin TV) se pueden conseguir **más altas moviendo plata de Google Generic hacia TikTok, Google UAC y OOH.**

En este caso podemos medir el resultado contra la verdad, porque los datos son simulados: el cambio suma **unas 230 altas por semana**, cerca de **3.000 por trimestre**, sin gastar más.

## Qué cambiar

| Canal | Qué hacer | Por qué |
|---|---|---|
| TikTok | Subir hasta +30% | Es el canal donde 1.000 € extra traen más altas |
| Google UAC | Subir hasta +30% | Segundo mejor rendimiento por euro extra |
| OOH | Subir hasta +30% | Buen rendimiento por euro extra |
| Google Generic | Bajar hasta −30% | Es el canal donde el último euro rinde menos: ya está cerca de su techo |
| Meta | No recortar | El modelo la subestima; su rendimiento real es mejor de lo que muestra |
| Google Brand y Apple Search | No subir sin un experimento | El modelo no puede medirlos bien porque siempre están prendidos |
| TV | Sin cambios | Falta el costo por punto de audiencia (GRP) para compararla en euros |

![Promesa vs realidad](figs/T9_04_promise_vs_reality.png)

## Cuánto confiar en el número

- El modelo prometía unas **650 altas por semana**, con un rango de 40 a 1.260. La ganancia real fue de **227**, dentro de ese rango pero lejos del centro.
- **Conviene comunicar el rango, no el promedio.** La dirección del cambio es confiable; el tamaño, no tanto.
- Con un modelo perfecto, el máximo posible con estas reglas era de 314 altas por semana. La recomendación capturó el 72%.

## Por qué los cambios tienen un tope de ±30%

El modelo aprendió de lo que el negocio gastó en los últimos dos años. Si un canal se mueve muy lejos de ese rango, el modelo estaría adivinando. Cambios moderados limitan el riesgo.

## Próximo paso recomendado

Aplicar el cambio en una parte del mercado (algunas regiones) y dejar el resto igual durante 6 a 8 semanas. Comparar las dos partes mide la ganancia real con datos propios y permite ajustar el modelo.
