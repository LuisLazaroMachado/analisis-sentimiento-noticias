"""Demo en Streamlit: tono de una noticia en español, con explicación del modelo.

Ejecutar:  streamlit run app.py
"""

import random
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import vistas  # noqa: E402
from modelo import DATOS  # noqa: E402
from prediccion import (Predictor, cargar_metricas, contar_palabras,  # noqa: E402
                        unir_titulo_cuerpo, validar_longitud)

st.set_page_config(page_title="Tono de noticias · Análisis de sentimiento", layout="wide")


@st.cache_resource(show_spinner="Entrenando el modelo…")
def cargar_predictor():
    return Predictor()


@st.cache_data
def cargar_ejemplos():
    """Noticias del conjunto de test: el modelo no las vio al entrenar."""
    df = pd.read_csv(DATOS / "test.csv")
    return df[["Título", "Cuerpo", "Tono General"]].to_dict("records")


def usar_ejemplo():
    ejemplo = random.choice(cargar_ejemplos())
    st.session_state.titulo = ejemplo["Título"]
    st.session_state.cuerpo = ejemplo["Cuerpo"]
    st.session_state.ejemplo = ejemplo


predictor = cargar_predictor()
metricas = cargar_metricas()
st.session_state.setdefault("titulo", "")
st.session_state.setdefault("cuerpo", "")

st.markdown(vistas.css_html(), unsafe_allow_html=True)
st.markdown(vistas.cabecera(predictor.n_entrenamiento, metricas), unsafe_allow_html=True)

col_entrada, col_resultado = st.columns([5, 7], gap="large")

with col_entrada:
    titulo = st.text_input("Título (opcional)", key="titulo")
    cuerpo = st.text_area("Texto de la noticia", key="cuerpo", height=360,
                          placeholder="Pega aquí el cuerpo de la noticia…")

    texto = unir_titulo_cuerpo(titulo, cuerpo)
    estado = validar_longitud(texto)
    st.markdown(vistas.contador(contar_palabras(texto), estado), unsafe_allow_html=True)

    col_analizar, col_ejemplo = st.columns(2)
    analizar = col_analizar.button("Analizar", type="primary", disabled=estado != "ok")
    col_ejemplo.button("Cargar ejemplo", on_click=usar_ejemplo)

if analizar:
    with st.spinner("Analizando…"):
        st.session_state.resultado = {"texto": texto, "datos": predictor.analizar(titulo, cuerpo)}

with col_resultado:
    guardado = st.session_state.get("resultado")
    if guardado and guardado["texto"] == texto:
        ejemplo = st.session_state.get("ejemplo")
        real = None
        if ejemplo and unir_titulo_cuerpo(ejemplo["Título"], ejemplo["Cuerpo"]) == texto:
            real = ejemplo["Tono General"]
        st.markdown(vistas.resultado_completo(guardado["datos"], metricas, real), unsafe_allow_html=True)
    elif guardado:
        st.markdown('<div class="nz-vacio"><b>El texto cambió</b>Pulsa «Analizar» para actualizar el resultado.</div>',
                    unsafe_allow_html=True)
    else:
        st.markdown(vistas.vacio(), unsafe_allow_html=True)

st.markdown(vistas.pie(predictor.rango_entrenamiento, predictor.n_entrenamiento), unsafe_allow_html=True)
