**English** · [Español](README.es.md)

# Sentiment analysis of Latin American news

[![CI](https://github.com/LuisLazaroMachado/analisis-sentimiento-noticias/actions/workflows/ci.yml/badge.svg)](https://github.com/LuisLazaroMachado/analisis-sentimiento-noticias/actions/workflows/ci.yml)

A web demo and a reproducible experiment that estimate whether a Spanish-language news article is **Positive, Neutral or Negative**, and show which words drove the answer. It is built on 991 labelled articles from 8 countries.

`Python` · `scikit-learn` · `pandas` · `Streamlit` · `pytest` · `GitHub Actions`

**Main result:** the supervised model reaches **0.58 macro F1** (0.59 accuracy) on a held-out test set, against 0.40 for a dictionary-based baseline and 0.19 for always answering the most frequent of the three classes.

**[Try the live demo](https://analysis-sentimiento-noticias-luis-lazaro.streamlit.app)** (interface in Spanish). Free Streamlit apps go to sleep when unused, so the first load can take a few seconds.

To try it without writing anything: click **Cargar ejemplo** (load example), then **Analizar** (analyse). Your own text needs 250 to 1000 words.

| The demo on a correctly classified article from the test set |
|---|
| [![Demo: tone analysis of a news article, with probabilities and highlighted words](docs/dashboard.png)](https://analysis-sentimiento-noticias-luis-lazaro.streamlit.app) |

## Problem and solution

- **Problem:** estimating the tone of a news article in Spanish, and knowing how far to trust the estimate.
- **Baseline:** a hand-made dictionary of positive and negative words, with negations and intensifiers.
- **Solution:** a TF-IDF + logistic regression model, compared against that baseline on data kept apart for the final test.
- **Demo:** paste an article (250 to 1000 words) and get the tone, the probabilities, a confidence level and the highlighted words.

## Highlights

- **Explains each prediction:** every term's contribution is its TF-IDF value × the model coefficient ([`src/prediccion.py`](src/prediccion.py)).
- **Says when it is unsure:** low, medium and high confidence levels, with the accuracy measured for each in cross-validation ([`src/analizar_confianza.py`](src/analizar_confianza.py)).
- **Careful evaluation:** duplicates removed before splitting, configuration chosen on training data only, and two baseline methods to compare against ([`src/evaluar_test.py`](src/evaluar_test.py)).
- **Tested:** 58 tests, including a regression test on the model's published metrics, run by GitHub Actions ([`tests/`](tests/)).
- **Honest findings:** what did not work is reported too, such as a threshold calibration that did not generalise.

| Model | Accuracy | Macro F1 |
|---|---|---|
| Majority-class baseline | 0.397 | 0.189 |
| Original dictionary (threshold 0.5) | 0.402 | 0.395 |
| Calibrated dictionary (threshold 0.15) | 0.397 | 0.395 |
| **TF-IDF + logistic regression** | **0.588** | **0.582** |

<sub>199 test articles, stratified 80/20 split, `random_state=42`.</sub>

**Read with care:** this is a single split (95% confidence interval for the model's accuracy: about 0.52 to 0.66), and the labelling criteria are not documented. The labelled dataset was created by a course teacher.

## Architecture

```mermaid
flowchart LR
    X[("Labelled articles<br/>.xlsx")] --> C["Cleaning and split<br/>pandas · openpyxl · scikit-learn"]
    C --> TR[("train.csv")]
    C --> TE[("test.csv")]
    TR --> M["TF-IDF + logistic regression<br/>scikit-learn"]
    M --> E["Final evaluation<br/>metricas.json"]
    TE --> E
    L["Dictionary baseline<br/>Python"] --> E
    M --> P["Prediction and explanation<br/>NumPy"]
    L --> P
    P --> V["HTML and CSS views"]
    V --> A["Web demo<br/>Streamlit"]
    CI["GitHub Actions<br/>pytest"] -. checks .-> E
```

## Technologies

| Technology | Where | What for |
|---|---|---|
| Python 3.12 | [`src/`](src/), [`app.py`](app.py) | The whole project |
| scikit-learn | [`src/modelo.py`](src/modelo.py), [`src/dividir_datos.py`](src/dividir_datos.py), evaluation scripts | TF-IDF, logistic regression, stratified split, cross-validation, metrics |
| pandas | data scripts, [`src/prediccion.py`](src/prediccion.py), [`app.py`](app.py) | Loading and cleaning the articles |
| NumPy | [`src/lexicon.py`](src/lexicon.py), [`src/prediccion.py`](src/prediccion.py), analysis scripts | Thresholds and term contributions |
| openpyxl | [`src/limpiar_datos.py`](src/limpiar_datos.py) (through pandas) | Reading the original spreadsheet |
| Streamlit | [`app.py`](app.py) | Web demo |
| HTML and CSS | [`src/vistas.py`](src/vistas.py) | Custom design of the demo |
| pytest | [`tests/`](tests/) | Automated tests |
| GitHub Actions | [`.github/workflows/ci.yml`](.github/workflows/ci.yml) | Tests and evaluation on pushes to `main` and on pull requests |

## In detail

<details>
<summary><b>How the model works, and why it was built this way</b></summary>

1. **Input:** title and body joined into one text.
2. **Features:** TF-IDF on single words and word pairs (`min_df=2`, `sublinear_tf`).
3. **Classifier:** logistic regression with `class_weight="balanced"` and `C=1`.
4. **Selection:** stratified 5-fold cross-validation, on the training set only.
5. **Final evaluation:** once on the test set, with hyperparameters frozen beforehand.

Why:

- **The vectorizer sits inside the `Pipeline`**, so no information leaks from one fold to another.
- **Duplicates are removed before splitting**, so the same article cannot be in both train and test.
- **Classes are balanced** because, without it, many negative articles were classified as Positive, the majority class.
- **The demo trains the model at start-up** from `train.csv` and caches it, so it is the same model whose metrics are reported here.

Files: [`src/modelo.py`](src/modelo.py), [`src/comparar_configuraciones.py`](src/comparar_configuraciones.py).

</details>

<details>
<summary><b>Full results: per class and confusion matrix</b></summary>

Supervised model on the test set:

| Class | Precision | Recall | F1 |
|---|---|---|---|
| Negative | 0.56 | 0.54 | 0.55 |
| Neutral | 0.54 | 0.58 | 0.56 |
| Positive | 0.65 | 0.63 | 0.64 |

Confusion matrix (rows = actual, columns = predicted):

| | Negative | Neutral | Positive |
|---|---|---|---|
| **Negative** | 30 | 14 | 12 |
| **Neutral** | 12 | 37 | 15 |
| **Positive** | 12 | 17 | 50 |

With 199 articles, the 95% confidence interval of the model's accuracy is roughly 0.52 to 0.66. The gap to the dictionary (about 19 points of accuracy) is larger than that margin.

</details>

<details>
<summary><b>Findings</b></summary>

- **The dictionary gives a weak signal.** In 24% of articles its balance is exactly 0, and in 15% not a single dictionary word appears.
- **Calibrating its threshold did not generalise.** Accuracy rose from 0.42 to 0.48 on the training set, but stayed at 0.40 on test: it was fitting the training data.
- **Class balancing was the most useful improvement.** Cross-validated macro F1 went from 0.537 to 0.594. Recall on negative articles went from 0.31 to 0.54 (also 0.54 on test).
- **Labels seem to follow topic more than tone (a hypothesis).** In the initial, unbalanced model, the strongest words for Neutral are about sport (`partidos`, `copa`, `torneo`, `libertadores`), Negative goes with `víctima`, `hospital`, `emergencia`, and Positive with `crecimiento`, `destacó`, `desarrollo`, `obras`. It could not be checked, because the labelling criteria are not documented.

</details>

<details>
<summary><b>The dictionary baseline</b></summary>

- About 70 positive and negative words in Spanish.
- A negation up to two words before (`no`, `sin`, `nunca`…) flips the sign.
- An intensifier just before (`muy`, `totalmente`…) multiplies the weight by 1.5.
- The title counts twice as much as the body.
- The score is normalised by text length and compared with a threshold.

The demo shows its answer next to the model's. File: [`src/lexicon.py`](src/lexicon.py).

</details>

<details>
<summary><b>The web demo</b></summary>

- Prediction logic ([`src/prediccion.py`](src/prediccion.py)) does not depend on Streamlit, so it is tested on its own.
- Highlighting uses the same word pattern as the vectorizer, and the highlighted fragments rebuild the original text exactly.
- User text is HTML-escaped before it is displayed.
- A tone scale shows the three probabilities; its band widens when the model is unsure.
- "Cargar ejemplo" loads a test article the model did not train on, and shows whether the prediction matches its label.
- The layout adapts to narrow screens and respects the reduced-motion setting.

Files: [`app.py`](app.py), [`src/vistas.py`](src/vistas.py).

</details>

<details>
<summary><b>Data</b></summary>

999 news articles labelled Positive, Neutral or Negative, from media in Argentina, Chile, Colombia, Ecuador, Mexico, Paraguay, Peru and Uruguay.

Cleaning removed 1 corrupted row (shifted columns), 2 articles with no body and 5 duplicated titles. That leaves 991 articles (394 Positive, 319 Neutral, 278 Negative): 792 for training and 199 for testing.

Source and terms of use: [`data/README.md`](data/README.md) (in Spanish).

</details>

<details>
<summary><b>Skills shown in this project</b></summary>

- **Machine learning and NLP:** text classification, sentiment analysis in Spanish, TF-IDF, logistic regression, rule-based baseline, cross-validation, hyperparameter selection, class imbalance handling, model evaluation, model explainability.
- **Data:** data cleaning, deduplication, stratified splitting, data leakage prevention, exploratory error analysis.
- **Frontend:** Streamlit, custom HTML and CSS, responsive design, reduced-motion accessibility.
- **Security:** escaping of user input to prevent HTML injection.
- **Quality and tools:** unit and regression testing with pytest, continuous integration with GitHub Actions, pinned dependencies, reproducible experiments, Git.
- **Product:** a public web demo, input validation, clear communication of uncertainty and limitations.

</details>

<details>
<summary><b>What the tests check</b></summary>

58 tests in [`tests/`](tests/):

- **Data:** expected labels only, no shared titles or bodies between train and test, 80/20 stratified split, no empty texts.
- **Dictionary:** text cleaning, negations, intensifiers, title weight and thresholds.
- **Model:** test accuracy and macro F1 stay within 0.01 of the published figures, and macro F1 beats the dictionary by more than 0.10.
- **Prediction:** length limits, probabilities, ordering of terms and reconstruction of the highlighted text.
- **Views:** escaping of user text, well-formed HTML blocks and messages.

</details>

<details>
<summary><b>Limitations and next steps</b></summary>

Limitations:

- Small dataset (991 articles) and a single split, so the test result has a wide margin of error.
- The labelling criteria are not documented, so "tone" may not match what a dictionary measures.
- Most predictions are low-confidence: in cross-validation, 552 of 792 fell in that level, where accuracy was 0.50.
- Stop words are not removed, so words such as «no» or «es» can appear in the explanation.

Next steps:

- Try embeddings or transformer models.
- Analyse errors by country and by news outlet.

</details>

<details>
<summary><b>How to run it</b></summary>

Requires Python 3.12. Run the commands from the repository root.

```bash
git clone https://github.com/LuisLazaroMachado/analisis-sentimiento-noticias
cd analisis-sentimiento-noticias
pip install -r requirements-dev.txt   # includes pytest

python src/limpiar_datos.py        # creates data/noticias_etiquetadas_limpio.csv
python src/dividir_datos.py        # creates data/train.csv and data/test.csv
python src/evaluar_test.py         # final results table
pytest                             # tests
streamlit run app.py               # local demo
```

The output of `evaluar_test.py` should match the results table; `pytest` checks the supervised model's figures.

Optional scripts in `src/`: `calibrar_umbral.py`, `comparar_configuraciones.py` (hyperparameter selection), `analizar_confianza.py` (accuracy per confidence level), `interpretar_modelo.py` (strongest words per class) and `hallazgos.py` (dictionary coverage and recall on negative articles).

```
.github/   CI with GitHub Actions
app.py     Streamlit demo
data/      input data and train/test splits
src/       dictionary baseline, model, prediction, views and pipeline scripts
docs/      demo screenshot
tests/     data, dictionary, model, prediction and view tests
results/   final evaluation metrics (metricas.json)
```

</details>

## Author and license

**Luis Isaac Lazaro Machado** · [GitHub](https://github.com/LuisLazaroMachado)

The code is released under the MIT license (see [LICENSE](LICENSE)). The data has its own terms, described in [`data/README.md`](data/README.md).
