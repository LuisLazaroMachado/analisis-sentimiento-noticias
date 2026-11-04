"""Lógica de la demo: predicción de tono con explicación. No depende de Streamlit.

Se entrena con data/train.csv (el mismo modelo cuyas métricas reporta el README).
"""

import json
import re

import numpy as np
import pandas as pd

from lexicon import UMBRAL_ORIGINAL, AnalizadorLexicon, predecir_por_umbral
from modelo import DATOS, RESULTADOS, construir_modelo, texto_completo

MIN_PALABRAS = 250
MAX_PALABRAS = 1000
TOP_TERMINOS = 12

# Niveles de confianza según la probabilidad máxima del modelo. El acierto por nivel
# se midió con validación cruzada de 5 folds sobre train (ver analizar_confianza.py).
UMBRAL_CONFIANZA_MEDIA = 0.45
UMBRAL_CONFIANZA_ALTA = 0.55
ACIERTO_POR_NIVEL = {"baja": 0.50, "media": 0.79, "alta": 0.95}

_PALABRA = re.compile(r"\b\w\w+\b")  # mismo patrón de tokenización que TfidfVectorizer


def contar_palabras(texto):
    return len(texto.split())


def validar_longitud(texto):
    """Devuelve 'vacio', 'corto', 'largo' u 'ok'."""
    n = contar_palabras(texto)
    if n == 0:
        return "vacio"
    if n < MIN_PALABRAS:
        return "corto"
    if n > MAX_PALABRAS:
        return "largo"
    return "ok"


def unir_titulo_cuerpo(titulo, cuerpo):
    """Misma construcción que usó el entrenamiento: 'Título. Cuerpo'."""
    titulo, cuerpo = titulo.strip(), cuerpo.strip()
    return f"{titulo}. {cuerpo}" if titulo else cuerpo


def nivel_confianza(probabilidad_maxima):
    """'baja', 'media' o 'alta' según la probabilidad de la clase predicha."""
    if probabilidad_maxima >= UMBRAL_CONFIANZA_ALTA:
        return "alta"
    if probabilidad_maxima >= UMBRAL_CONFIANZA_MEDIA:
        return "media"
    return "baja"


def cargar_metricas():
    """Métricas guardadas por evaluar_test.py, o None si no existen."""
    ruta = RESULTADOS / "metricas.json"
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else None


class Predictor:
    def __init__(self):
        train = pd.read_csv(DATOS / "train.csv")
        self.modelo = construir_modelo().fit(texto_completo(train), train["Tono General"])
        self.vectorizador = self.modelo[0]
        self.clasificador = self.modelo[-1]
        self.clases = list(self.clasificador.classes_)
        self.vocabulario = np.array(self.vectorizador.get_feature_names_out())
        self.n_entrenamiento = len(train)
        longitudes = texto_completo(train).str.split().str.len()
        self.rango_entrenamiento = (int(longitudes.min()), int(longitudes.max()))
        self._lexicon = AnalizadorLexicon()

    def analizar(self, titulo, cuerpo):
        texto = unir_titulo_cuerpo(titulo, cuerpo)
        estado = validar_longitud(texto)
        if estado != "ok":
            raise ValueError(f"Texto no válido para el modelo: {estado}")

        X = self.vectorizador.transform([texto])
        probas = self.clasificador.predict_proba(X)[0]
        idx = int(np.argmax(probas))
        etiqueta = self.clases[idx]

        # Contribución de cada término a la clase predicha: valor TF-IDF × coeficiente.
        fila = X.tocoo()
        contrib = fila.data * self.clasificador.coef_[idx][fila.col]
        orden = np.argsort(contrib)[::-1]
        terminos = [(str(self.vocabulario[fila.col[i]]), float(contrib[i]))
                    for i in orden[:TOP_TERMINOS] if contrib[i] > 0]

        return {
            "etiqueta": etiqueta,
            "confianza": nivel_confianza(float(probas[idx])),
            "probabilidades": {c: float(p) for c, p in zip(self.clases, probas)},
            "terminos": terminos,
            "segmentos": segmentos_resaltados(texto, terminos),
            "n_palabras": contar_palabras(texto),
            "lexico": self._resultado_lexico(titulo, cuerpo),
        }

    def _resultado_lexico(self, titulo, cuerpo):
        tono, balance = self._lexicon.clasificar_noticia(titulo, cuerpo)
        palabras = self._lexicon.limpiar_texto(titulo) + self._lexicon.limpiar_texto(cuerpo)
        encontradas = sorted({p for p in palabras
                              if p in self._lexicon.palabras_positivas
                              or p in self._lexicon.palabras_negativas})
        return {
            "etiqueta": str(predecir_por_umbral([balance], UMBRAL_ORIGINAL)[0]),
            "balance": float(balance),
            "palabras_encontradas": encontradas,
        }


def segmentos_resaltados(texto, terminos):
    """Parte el texto en [(fragmento, intensidad 0-1 o None)].

    Solo resalta unigramas; los bigramas aparecen en la lista de términos.
    Unir los fragmentos devuelve exactamente el texto original.
    """
    pesos = {t: w for t, w in terminos if " " not in t}
    maximo = max(pesos.values(), default=0.0)
    segmentos, pos = [], 0
    for m in _PALABRA.finditer(texto):
        peso = pesos.get(m.group().lower())
        if peso is None:
            continue
        if m.start() > pos:
            segmentos.append((texto[pos:m.start()], None))
        segmentos.append((m.group(), peso / maximo))
        pos = m.end()
    if pos < len(texto):
        segmentos.append((texto[pos:], None))
    return segmentos
