import pandas as pd
import pytest

from modelo import DATOS, ETIQUETAS


@pytest.fixture(scope="module")
def train():
    return pd.read_csv(DATOS / "train.csv")


@pytest.fixture(scope="module")
def test():
    return pd.read_csv(DATOS / "test.csv")


def test_las_etiquetas_son_solo_las_esperadas(train, test):
    assert set(train["Tono General"]) | set(test["Tono General"]) == set(ETIQUETAS)


def test_no_hay_fuga_de_datos_entre_train_y_test(train, test):
    assert not set(train["Título"]) & set(test["Título"])
    assert not set(train["Cuerpo"]) & set(test["Cuerpo"])


def test_la_particion_es_80_20(train, test):
    proporcion_test = len(test) / (len(train) + len(test))
    assert proporcion_test == pytest.approx(0.20, abs=0.01)


def test_la_particion_esta_estratificada(train, test):
    p_train = train["Tono General"].value_counts(normalize=True)
    p_test = test["Tono General"].value_counts(normalize=True)
    assert (p_train - p_test).abs().max() < 0.02


def test_no_hay_cuerpos_vacios(train, test):
    for df in (train, test):
        assert df["Cuerpo"].notna().all()
        assert df["Título"].notna().all()
