import pandas as pd
import pytest

from modelo import DATOS, ETIQUETAS
from prediccion import (MAX_PALABRAS, MIN_PALABRAS, Predictor, segmentos_resaltados,
                        unir_titulo_cuerpo, validar_longitud)


@pytest.fixture(scope="module")
def predictor():
    return Predictor()


@pytest.fixture(scope="module")
def noticia():
    fila = pd.read_csv(DATOS / "test.csv").iloc[0]
    return fila["Título"], fila["Cuerpo"]


@pytest.mark.parametrize("texto, esperado", [
    ("", "vacio"),
    ("   \n ", "vacio"),
    ("palabra " * (MIN_PALABRAS - 1), "corto"),
    ("palabra " * MIN_PALABRAS, "ok"),
    ("palabra " * MAX_PALABRAS, "ok"),
    ("palabra " * (MAX_PALABRAS + 1), "largo"),
])
def test_validar_longitud(texto, esperado):
    assert validar_longitud(texto) == esperado


def test_unir_titulo_cuerpo_sin_titulo_no_deja_punto_suelto():
    assert unir_titulo_cuerpo("", " cuerpo ") == "cuerpo"
    assert unir_titulo_cuerpo("Título", "cuerpo") == "Título. cuerpo"


def test_las_probabilidades_suman_uno_y_la_etiqueta_es_la_mayor(predictor, noticia):
    r = predictor.analizar(*noticia)
    assert sum(r["probabilidades"].values()) == pytest.approx(1.0)
    assert set(r["probabilidades"]) == set(ETIQUETAS)
    assert r["etiqueta"] == max(r["probabilidades"], key=r["probabilidades"].get)


def test_la_etiqueta_coincide_con_el_modelo_entrenado(predictor, noticia):
    texto = unir_titulo_cuerpo(*noticia)
    assert predictor.analizar(*noticia)["etiqueta"] == predictor.modelo.predict([texto])[0]


def test_los_terminos_son_positivos_y_estan_ordenados(predictor, noticia):
    pesos = [w for _, w in predictor.analizar(*noticia)["terminos"]]
    assert pesos and all(w > 0 for w in pesos)
    assert pesos == sorted(pesos, reverse=True)


def test_los_segmentos_reconstruyen_el_texto_original(predictor, noticia):
    r = predictor.analizar(*noticia)
    assert "".join(s for s, _ in r["segmentos"]) == unir_titulo_cuerpo(*noticia)
    intensidades = [i for _, i in r["segmentos"] if i is not None]
    assert intensidades and all(0 < i <= 1 for i in intensidades)


def test_segmentos_sin_terminos_devuelven_el_texto_entero():
    assert segmentos_resaltados("hola mundo", []) == [("hola mundo", None)]


def test_texto_demasiado_corto_lanza_error(predictor):
    with pytest.raises(ValueError):
        predictor.analizar("Titular", "demasiado corto")


def test_incluye_el_resultado_del_lexico(predictor, noticia):
    lex = predictor.analizar(*noticia)["lexico"]
    assert lex["etiqueta"] in ETIQUETAS
    assert isinstance(lex["palabras_encontradas"], list)


def test_el_resultado_incluye_el_nivel_de_confianza(predictor, noticia):
    assert predictor.analizar(*noticia)["confianza"] in {"baja", "media", "alta"}


def test_rango_de_entrenamiento(predictor):
    minimo, maximo = predictor.rango_entrenamiento
    assert 0 < minimo < maximo
