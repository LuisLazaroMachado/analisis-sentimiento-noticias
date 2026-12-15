[English](README.md) · **Español**

# Análisis de sentimiento en noticias latinoamericanas

[![CI](https://github.com/LuisLazaroMachado/analisis-sentimiento-noticias/actions/workflows/ci.yml/badge.svg)](https://github.com/LuisLazaroMachado/analisis-sentimiento-noticias/actions/workflows/ci.yml)

Una demo web y un experimento reproducible que estiman si una noticia en español tiene un tono **Positivo, Neutro o Negativo**, y muestran qué palabras pesaron en la respuesta. Parte de 991 noticias etiquetadas de 8 países.

`Python` · `scikit-learn` · `pandas` · `Streamlit` · `pytest` · `GitHub Actions`

**Resultado principal:** el modelo supervisado alcanza **F1 macro 0.58** (accuracy 0.59) en un conjunto de test apartado durante el desarrollo, frente a 0.40 de un baseline basado en diccionario y 0.19 de responder siempre la más frecuente de las tres clases.

**[Probar la demo en vivo](https://analysis-sentimiento-noticias-luis-lazaro.streamlit.app)**. Las apps gratuitas de Streamlit se duermen tras un tiempo sin visitas, así que la primera carga puede tardar unos segundos.

Para probarla sin escribir nada: **Cargar ejemplo** y luego **Analizar**. Un texto propio necesita entre 250 y 1000 palabras.

| La demo con una noticia del conjunto de test clasificada correctamente |
|---|
| [![Demo: análisis del tono de una noticia, con probabilidades y palabras resaltadas](docs/dashboard.png)](https://analysis-sentimiento-noticias-luis-lazaro.streamlit.app) |

## Problema y solución

- **Problema:** estimar el tono de una noticia en español y saber cuánto fiarse de la estimación.
- **Baseline:** un diccionario propio de palabras positivas y negativas, con negaciones e intensificadores.
- **Solución:** un modelo TF-IDF + regresión logística, comparado con ese baseline sobre datos reservados para la prueba final.
- **Demo:** se pega una noticia (250 a 1000 palabras) y devuelve el tono, las probabilidades, un nivel de confianza y las palabras resaltadas.

## Puntos destacados

- **Explica cada predicción:** la contribución de cada término es su valor TF-IDF × el coeficiente del modelo ([`src/prediccion.py`](src/prediccion.py)).
- **Avisa cuando duda:** niveles de confianza baja, media y alta, con el acierto medido para cada uno en validación cruzada ([`src/analizar_confianza.py`](src/analizar_confianza.py)).
- **Evaluación cuidada:** duplicados eliminados antes de dividir, configuración elegida solo con datos de entrenamiento y dos métodos de referencia para comparar ([`src/evaluar_test.py`](src/evaluar_test.py)).
- **Con tests:** 58 tests, incluida una prueba de regresión sobre las métricas publicadas del modelo, ejecutados por GitHub Actions ([`tests/`](tests/)).
- **Hallazgos sin adornos:** también se cuenta lo que no funcionó, como una calibración de umbral que no generalizó.

| Modelo | Accuracy | F1 macro |
|---|---|---|
| Baseline mayoritario | 0.397 | 0.189 |
| Diccionario original (umbral 0.5) | 0.402 | 0.395 |
| Diccionario calibrado (umbral 0.15) | 0.397 | 0.395 |
| **TF-IDF + regresión logística** | **0.588** | **0.582** |

<sub>199 noticias de test, split estratificado 80/20, `random_state=42`.</sub>

**Para leerlo con cautela:** es un único split (intervalo de confianza al 95% de la accuracy del modelo: aproximadamente 0.52 a 0.66) y el criterio de etiquetado no está documentado. El dataset etiquetado lo creó el docente de un curso.

## Arquitectura

```mermaid
flowchart LR
    X[("Noticias etiquetadas<br/>.xlsx")] --> C["Limpieza y división<br/>pandas · openpyxl · scikit-learn"]
    C --> TR[("train.csv")]
    C --> TE[("test.csv")]
    TR --> M["TF-IDF + regresión logística<br/>scikit-learn"]
    M --> E["Evaluación final<br/>metricas.json"]
    TE --> E
    L["Baseline de diccionario<br/>Python"] --> E
    M --> P["Predicción y explicación<br/>NumPy"]
    L --> P
    P --> V["Vistas HTML y CSS"]
    V --> A["Demo web<br/>Streamlit"]
    CI["GitHub Actions<br/>pytest"] -. comprueba .-> E
```

## Tecnologías

| Tecnología | Dónde | Para qué |
|---|---|---|
| Python 3.12 | [`src/`](src/), [`app.py`](app.py) | Todo el proyecto |
| scikit-learn | [`src/modelo.py`](src/modelo.py), [`src/dividir_datos.py`](src/dividir_datos.py), scripts de evaluación | TF-IDF, regresión logística, split estratificado, validación cruzada, métricas |
| pandas | scripts de datos, [`src/prediccion.py`](src/prediccion.py), [`app.py`](app.py) | Carga y limpieza de las noticias |
| NumPy | [`src/lexicon.py`](src/lexicon.py), [`src/prediccion.py`](src/prediccion.py), scripts de análisis | Umbrales y contribución de los términos |
| openpyxl | [`src/limpiar_datos.py`](src/limpiar_datos.py) (a través de pandas) | Leer la hoja de cálculo original |
| Streamlit | [`app.py`](app.py) | Demo web |
| HTML y CSS | [`src/vistas.py`](src/vistas.py) | Diseño propio de la demo |
| pytest | [`tests/`](tests/) | Tests automáticos |
| GitHub Actions | [`.github/workflows/ci.yml`](.github/workflows/ci.yml) | Tests y evaluación en cada push a `main` y en los pull requests |

## En detalle

<details>
<summary><b>Cómo funciona el modelo y por qué se hizo así</b></summary>

1. **Entrada:** título y cuerpo unidos en un solo texto.
2. **Características:** TF-IDF de unigramas y bigramas (`min_df=2`, `sublinear_tf`).
3. **Clasificador:** regresión logística con `class_weight="balanced"` y `C=1`.
4. **Selección:** validación cruzada estratificada de 5 folds, solo sobre train.
5. **Evaluación final:** una sola vez en test, con los hiperparámetros congelados de antemano.

Por qué:

- **El vectorizador está dentro del `Pipeline`**, para no filtrar información entre folds.
- **Los duplicados se eliminan antes de dividir**, para que una noticia no pueda estar a la vez en train y en test.
- **Las clases se balancean** porque, sin ello, muchas noticias negativas se clasificaban como Positivo, la clase mayoritaria.
- **La demo entrena el modelo al arrancar** con `train.csv` y lo guarda en caché, así que es el mismo modelo cuyas métricas se publican aquí.

Archivos: [`src/modelo.py`](src/modelo.py), [`src/comparar_configuraciones.py`](src/comparar_configuraciones.py).

</details>

<details>
<summary><b>Resultados completos: por clase y matriz de confusión</b></summary>

Modelo supervisado en test:

| Clase | Precision | Recall | F1 |
|---|---|---|---|
| Negativo | 0.56 | 0.54 | 0.55 |
| Neutro | 0.54 | 0.58 | 0.56 |
| Positivo | 0.65 | 0.63 | 0.64 |

Matriz de confusión (filas = real, columnas = predicho):

| | Negativo | Neutro | Positivo |
|---|---|---|---|
| **Negativo** | 30 | 14 | 12 |
| **Neutro** | 12 | 37 | 15 |
| **Positivo** | 12 | 17 | 50 |

Con 199 noticias, el intervalo de confianza al 95% de la accuracy del modelo es aproximadamente 0.52 a 0.66. La diferencia frente al diccionario (unos 19 puntos de accuracy) es mayor que ese margen.

</details>

<details>
<summary><b>Hallazgos</b></summary>

- **El diccionario da una señal débil.** En el 24% de las noticias su balance es exactamente 0, y en el 15% no aparece ninguna de sus palabras.
- **La calibración del umbral no generalizó.** La accuracy subió de 0.42 a 0.48 en train, pero en test se quedó en 0.40: era ajuste a los datos de entrenamiento.
- **El balanceo de clases fue la mejora más útil.** En validación cruzada, el F1 macro pasó de 0.537 a 0.594. El recall de las noticias negativas pasó de 0.31 a 0.54 (también 0.54 en test).
- **Las etiquetas parecen reflejar el tema más que el tono (hipótesis).** En el modelo inicial, sin balanceo, las palabras más influyentes de Neutro son deportivas (`partidos`, `copa`, `torneo`, `libertadores`), Negativo se asocia con `víctima`, `hospital`, `emergencia` y Positivo con `crecimiento`, `destacó`, `desarrollo`, `obras`. No se pudo verificar, porque los criterios de etiquetado no están documentados.

</details>

<details>
<summary><b>El baseline de diccionario</b></summary>

- Unas 70 palabras positivas y negativas en español.
- Una negación hasta dos palabras antes (`no`, `sin`, `nunca`…) invierte el signo.
- Un intensificador justo antes (`muy`, `totalmente`…) multiplica el peso por 1.5.
- El título cuenta el doble que el cuerpo.
- La puntuación se normaliza por la longitud del texto y se compara con un umbral.

La demo muestra su respuesta junto a la del modelo. Archivo: [`src/lexicon.py`](src/lexicon.py).

</details>

<details>
<summary><b>La demo web</b></summary>

- La lógica de predicción ([`src/prediccion.py`](src/prediccion.py)) no depende de Streamlit, así que se prueba por separado.
- El resaltado usa el mismo patrón de palabras que el vectorizador, y los fragmentos resaltados reconstruyen exactamente el texto original.
- El texto del usuario se escapa como HTML antes de mostrarse.
- Una escala de tono muestra las tres probabilidades; su franja se ensancha cuando el modelo duda.
- «Cargar ejemplo» carga una noticia de test que el modelo no usó al entrenar, e indica si la predicción coincide con su etiqueta.
- El diseño se adapta a pantallas estrechas y respeta la preferencia de movimiento reducido.

Archivos: [`app.py`](app.py), [`src/vistas.py`](src/vistas.py).

</details>

<details>
<summary><b>Datos</b></summary>

999 noticias con etiqueta Positivo, Neutro o Negativo, de medios de Argentina, Chile, Colombia, Ecuador, México, Paraguay, Perú y Uruguay.

La limpieza eliminó 1 fila corrupta (columnas desplazadas), 2 noticias sin cuerpo y 5 títulos duplicados. Quedan 991 noticias (394 Positivo, 319 Neutro, 278 Negativo): 792 de entrenamiento y 199 de test.

Procedencia y condiciones de uso: [`data/README.md`](data/README.md).

</details>

<details>
<summary><b>Habilidades que muestra el proyecto</b></summary>

- **Machine learning y NLP:** clasificación de texto, análisis de sentimiento en español, TF-IDF, regresión logística, baseline basado en reglas, validación cruzada, selección de hiperparámetros, manejo del desbalance de clases, evaluación de modelos, explicabilidad.
- **Datos:** limpieza de datos, eliminación de duplicados, división estratificada, prevención de fuga de datos, análisis exploratorio de errores.
- **Frontend:** Streamlit, HTML y CSS propios, diseño adaptable, accesibilidad de movimiento reducido.
- **Seguridad:** escape de la entrada del usuario para evitar inyección de HTML.
- **Calidad y herramientas:** tests unitarios y de regresión con pytest, integración continua con GitHub Actions, dependencias fijadas, experimentos reproducibles, Git.
- **Producto:** demo web pública, validación de la entrada, comunicación clara de la incertidumbre y las limitaciones.

</details>

<details>
<summary><b>Qué comprueban los tests</b></summary>

58 tests en [`tests/`](tests/):

- **Datos:** solo las etiquetas esperadas, sin títulos ni cuerpos compartidos entre train y test, split estratificado 80/20, sin textos vacíos.
- **Diccionario:** limpieza del texto, negaciones, intensificadores, peso del título y umbrales.
- **Modelo:** la accuracy y el F1 macro en test se mantienen a 0.01 o menos de las cifras publicadas, y el F1 macro supera al del diccionario en más de 0.10.
- **Predicción:** límites de longitud, probabilidades, orden de los términos y reconstrucción del texto resaltado.
- **Vistas:** escape del texto del usuario, bloques HTML bien formados y mensajes.

</details>

<details>
<summary><b>Limitaciones y próximos pasos</b></summary>

Limitaciones:

- Dataset pequeño (991 noticias) y un único split, así que el resultado en test tiene un margen de error amplio.
- El criterio de etiquetado no está documentado, así que «tono» puede no coincidir con lo que mide un diccionario.
- La mayoría de las predicciones son de confianza baja: en validación cruzada, 552 de 792 quedaron en ese nivel, con un acierto de 0.50.
- No se eliminan las palabras vacías, así que términos como «no» o «es» pueden aparecer en la explicación.

Próximos pasos:

- Probar modelos de embeddings o transformers.
- Analizar los errores por país y por medio.

</details>

<details>
<summary><b>Cómo ejecutarlo</b></summary>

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

El resultado de `evaluar_test.py` debe coincidir con la tabla de resultados; `pytest` comprueba las cifras del modelo supervisado.

Scripts opcionales en `src/`: `calibrar_umbral.py`, `comparar_configuraciones.py` (selección de hiperparámetros), `analizar_confianza.py` (acierto por nivel de confianza), `interpretar_modelo.py` (palabras más influyentes por clase) y `hallazgos.py` (cobertura del diccionario y recall en noticias negativas).

```
.github/   CI con GitHub Actions
app.py     demo en Streamlit
data/      datos de entrada y particiones train/test
src/       baseline de diccionario, modelo, predicción, vistas y scripts del pipeline
docs/      captura de la demo
tests/     tests de datos, diccionario, modelo, predicción y vistas
results/   métricas de la evaluación final (metricas.json)
```

</details>

## Autor y licencia

**Luis Isaac Lazaro Machado** · [GitHub](https://github.com/LuisLazaroMachado)

El código se distribuye bajo licencia MIT (ver [LICENSE](LICENSE)). Los datos tienen condiciones propias, descritas en [`data/README.md`](data/README.md).
