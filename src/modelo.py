"""Piezas compartidas por los scripts: rutas, carga de datos y modelo supervisado."""

from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "data"
RESULTADOS = RAIZ / "results"

ETIQUETAS = ["Negativo", "Neutro", "Positivo"]
SEMILLA = 42


def texto_completo(df):
    """Título y cuerpo concatenados: es la entrada del modelo."""
    return df["Título"] + ". " + df["Cuerpo"]


def cargar_particion(nombre):
    """Carga data/<nombre>.csv ('train' o 'test') y devuelve (textos, etiquetas)."""
    df = pd.read_csv(DATOS / f"{nombre}.csv")
    return texto_completo(df), df["Tono General"]


def construir_modelo(C=1, class_weight="balanced"):
    """TF-IDF (unigramas y bigramas) + regresión logística.

    La configuración por defecto es la elegida por validación cruzada en train
    (ver comparar_configuraciones.py).
    """
    return make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
        LogisticRegression(max_iter=1000, C=C, class_weight=class_weight),
    )
