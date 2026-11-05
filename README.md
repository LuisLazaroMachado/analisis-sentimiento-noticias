# Análisis de sentimiento en noticias latinoamericanas

[![CI](https://github.com/LuisLazaroMachado/analisis-sentimiento-noticias/actions/workflows/ci.yml/badge.svg)](https://github.com/LuisLazaroMachado/analisis-sentimiento-noticias/actions/workflows/ci.yml)

Clasificación del tono (**Positivo / Neutro / Negativo**) de 991 noticias en español de 8 países, comparando un baseline basado en léxico con un modelo supervisado (TF-IDF + regresión logística).

**Resultado principal:** el modelo supervisado alcanza **F1 macro 0.58** (accuracy 0.59) en un conjunto de test que no se tocó durante el desarrollo. El léxico queda en F1 macro 0.40.

## Demo

**[Probar la demo en vivo](https://analysis-sentimiento-noticias-luis-lazaro.streamlit.app)**: pega una noticia en español (250 a 1000 palabras) y el modelo estima su tono, muestra qué tan seguro está y subraya las palabras que más pesaron en la decisión. Las apps gratuitas de Streamlit se duermen tras un tiempo sin visitas, así que la primera carga puede tardar unos segundos.

[![Demo: análisis del tono de una noticia](docs/dashboard.png)](https://analysis-sentimiento-noticias-luis-lazaro.streamlit.app)

## Resultados

Evaluación sobre 199 noticias de test (split estratificado 80/20, `random_state=42`).

| Modelo | Accuracy | F1 macro |
|---|---|---|
| Baseline mayoritario | 0.397 | 0.189 |
| Léxico original (umbral 0.5) | 0.402 | 0.395 |
| Léxico calibrado (umbral 0.15) | 0.397 | 0.395 |
| **TF-IDF + Regresión Logística** | **0.588** | **0.582** |

Con 199 noticias, el intervalo de confianza al 95% de la accuracy del modelo es aproximadamente 0.52 a 0.66. La diferencia frente al léxico (~19 puntos) es mayor que ese margen.

Desempeño del modelo por clase en test:

| Clase | Precision | Recall | F1 |
|---|---|---|---|
| Negativo | 0.56 | 0.54 | 0.55 |
| Neutro | 0.54 | 0.58 | 0.56 |
| Positivo | 0.65 | 0.63 | 0.64 |

Matriz de confusión (filas = real, columnas = predicho; orden Negativo, Neutro, Positivo):

```
[[30 14 12]
 [12 37 15]
 [12 17 50]]
```

## Datos

999 noticias con etiqueta de tono (Positivo / Neutro / Negativo) de medios de Argentina, Chile, Colombia, Ecuador, México, Paraguay, Perú y Uruguay. Procedencia y limpieza en [`data/README.md`](data/README.md).

Limpieza aplicada al set etiquetado: 1 fila corrupta (columnas desplazadas), 2 noticias sin cuerpo y 5 títulos duplicados eliminados (999 → 991: 394 Positivo, 319 Neutro, 278 Negativo), divididos en 792 noticias de entrenamiento y 199 de test. Los duplicados se eliminan antes de dividir para evitar fuga de datos entre train y test.

## Metodología

1. **Baseline léxico:** diccionario de ~70 palabras positivas y negativas, con manejo básico de negaciones e intensificadores, y doble peso para el título.
2. **Calibración del umbral** del léxico, solo sobre train.
3. **Modelo supervisado:** TF-IDF (unigramas y bigramas, `min_df=2`, `sublinear_tf`) + regresión logística con `class_weight="balanced"` y `C=1`.
4. **Selección de configuración** mediante validación cruzada estratificada de 5 folds, solo sobre train. El vectorizador está dentro del `Pipeline` para no filtrar información entre folds.
5. **Evaluación final en test, una sola vez.** Los hiperparámetros se congelaron antes de ver el test.

## Hallazgos

- **El léxico tiene señal débil y baja cobertura.** En el 24% de las noticias no se activa ninguna palabra del diccionario (balance exactamente 0).
- **La calibración del umbral no generalizó.** Mejoró el resultado en train (accuracy 0.42 → 0.48), pero en test volvió a 0.40. Era ajuste a los datos de entrenamiento.
- **El balanceo de clases fue la mejora más útil.** En validación cruzada, el F1 macro pasó de 0.537 a 0.594. Sin balanceo, el modelo clasificaba como Positivo (la clase mayoritaria) buena parte de las noticias negativas (recall de Negativo en validación cruzada: 0.31 sin balanceo, 0.54 con balanceo; en test, con balanceo, también 0.54).
- **Las etiquetas parecen reflejar el tema más que el tono léxico (hipótesis).** En el modelo inicial (sin balanceo de clases), las palabras más influyentes de la clase Neutro son deportivas (`partidos`, `copa`, `torneo`, `libertadores`), mientras que Negativo se asocia con `víctima`, `hospital`, `emergencia` y Positivo con `crecimiento`, `destacó`, `desarrollo`, `obras`. No se verificó con los criterios del etiquetado, porque no están documentados.

## Limitaciones

- Dataset pequeño (991 noticias) y un único split. El resultado en test tiene un margen de error amplio.
- El criterio de etiquetado no está documentado, así que "tono" puede no coincidir con lo que mide un léxico.
- No se probaron modelos de embeddings ni transformers, ni se hizo análisis de errores por país o por medio.
- El modelo no filtra palabras vacías, por lo que la explicación por palabras de la demo incluye términos como «no» o «es».

## Reproducir

Requiere Python 3.12. Los comandos se ejecutan desde la raíz del repositorio.

```bash
git clone https://github.com/LuisLazaroMachado/analisis-sentimiento-noticias
cd analisis-sentimiento-noticias
pip install -r requirements-dev.txt   # incluye pytest

python src/limpiar_datos.py        # genera data/noticias_etiquetadas_limpio.csv
python src/dividir_datos.py        # genera data/train.csv y data/test.csv
python src/evaluar_test.py         # tabla final de resultados
pytest                             # tests
streamlit run app.py               # demo local
```

El resultado de `evaluar_test.py` debe coincidir con la tabla de Resultados; `pytest` lo comprueba.

Scripts opcionales: `calibrar_umbral.py`, `comparar_configuraciones.py` (selección de hiperparámetros), `analizar_confianza.py` (acierto por nivel de confianza, usado en la demo) e `interpretar_modelo.py` (palabras más influyentes por clase).

## Estructura

```
.github/   CI con GitHub Actions
app.py     demo en Streamlit
data/      datos de entrada y particiones train/test
src/       baseline léxico, modelo, predicción, vistas y scripts del pipeline
docs/      captura de la demo
tests/     tests de datos, léxico, modelo, predicción y vistas
results/   métricas de la evaluación final (metricas.json)
```

## Uso de asistencia de IA

Este proyecto se desarrolló con la asistencia de Claude (Anthropic) como mentor técnico y revisor de código. Los experimentos se ejecutaron y validaron localmente.

## Autor y licencia

**Luis Isaac Lazaro Machado** — [GitHub](https://github.com/LuisLazaroMachado)

El código se distribuye bajo licencia MIT (ver [LICENSE](LICENSE)). Los datos tienen condiciones propias, descritas en [`data/README.md`](data/README.md).
