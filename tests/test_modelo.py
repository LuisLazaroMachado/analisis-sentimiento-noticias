"""Prueba de regresión: las cifras del README deben seguir reproduciéndose."""

import pandas as pd
import pytest
from sklearn.metrics import accuracy_score, f1_score

from lexicon import UMBRAL_ORIGINAL, calcular_balances, predecir_por_umbral
from modelo import DATOS, cargar_particion, construir_modelo


@pytest.fixture(scope="module")
def predicciones():
    X_train, y_train = cargar_particion("train")
    X_test, y_test = cargar_particion("test")
    modelo = construir_modelo().fit(X_train, y_train)
    return y_test, modelo.predict(X_test)


def test_metricas_del_modelo_coinciden_con_el_readme(predicciones):
    y_test, pred = predicciones
    # Tolerancia de 1 punto: absorbe diferencias numéricas entre versiones de librerías.
    assert accuracy_score(y_test, pred) == pytest.approx(0.588, abs=0.01)
    assert f1_score(y_test, pred, average="macro") == pytest.approx(0.582, abs=0.01)


def test_el_modelo_supera_claramente_al_lexico(predicciones):
    y_test, pred = predicciones
    test = pd.read_csv(DATOS / "test.csv")
    pred_lexico = predecir_por_umbral(calcular_balances(test), UMBRAL_ORIGINAL)
    f1_modelo = f1_score(y_test, pred, average="macro")
    f1_lexico = f1_score(y_test, pred_lexico, average="macro")
    assert f1_modelo - f1_lexico > 0.10
