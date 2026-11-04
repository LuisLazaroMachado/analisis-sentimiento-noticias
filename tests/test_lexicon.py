import numpy as np
import pytest

from lexicon import UMBRAL_ORIGINAL, AnalizadorLexicon, calcular_balances, predecir_por_umbral


@pytest.fixture(scope="module")
def lex():
    return AnalizadorLexicon()


def test_limpiar_texto_quita_puntuacion_y_pasa_a_minusculas(lex):
    assert lex.limpiar_texto("¡Éxito, total!") == ["éxito", "total"]


def test_limpiar_texto_tolera_valores_nulos(lex):
    assert lex.limpiar_texto(float("nan")) == []


def test_palabra_positiva_suma_a_positivo(lex):
    assert lex.analizar_sentimiento(["gran", "éxito"]) == (1.0, 0)


def test_palabra_negativa_suma_a_negativo(lex):
    assert lex.analizar_sentimiento(["crisis"]) == (0, 1.0)


def test_negacion_invierte_el_sentimiento_hasta_dos_palabras_antes(lex):
    assert lex.analizar_sentimiento(["no", "hay", "crisis"]) == (1.0, 0)


def test_negacion_lejana_no_aplica(lex):
    assert lex.analizar_sentimiento(["no", "hay", "ya", "crisis"]) == (0, 1.0)


def test_intensificador_multiplica_por_1_5(lex):
    assert lex.analizar_sentimiento(["muy", "grave"]) == (0, 1.5)


def test_texto_vacio_es_neutro_con_balance_cero(lex):
    assert lex.clasificar_noticia("", "") == ("neutra", 0)


def test_el_titulo_pesa_el_doble_que_el_cuerpo(lex):
    _, en_titulo = lex.clasificar_noticia("éxito", "casa")
    _, en_cuerpo = lex.clasificar_noticia("casa", "éxito")
    assert en_titulo == pytest.approx(2 * en_cuerpo)


def test_tono_cambia_segun_el_signo_del_balance(lex):
    assert lex.clasificar_noticia("éxito y victoria", "")[0] == "positiva"
    assert lex.clasificar_noticia("crisis y fraude", "")[0] == "negativa"


@pytest.mark.parametrize("balance, esperado", [
    (0.60, "Positivo"),
    (-0.60, "Negativo"),
    (0.50, "Neutro"),    # el umbral es estricto: exactamente 0.5 sigue siendo neutro
    (0.0, "Neutro"),
])
def test_predecir_por_umbral(balance, esperado):
    assert predecir_por_umbral([balance], UMBRAL_ORIGINAL)[0] == esperado


def test_calcular_balances_devuelve_un_valor_por_fila():
    import pandas as pd
    df = pd.DataFrame({"Título": ["éxito", "crisis"], "Cuerpo": ["", ""]})
    balances = calcular_balances(df)
    assert isinstance(balances, np.ndarray)
    assert balances[0] > 0 > balances[1]
