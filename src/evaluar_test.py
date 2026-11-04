"""Evaluación final en test (se ejecuta una sola vez, con la configuración ya congelada).

Imprime la tabla de resultados y guarda results/metricas.json.
"""

import json

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score

from lexicon import UMBRAL_ORIGINAL, calcular_balances, predecir_por_umbral
from modelo import DATOS, ETIQUETAS, RESULTADOS, cargar_particion, construir_modelo

# Umbral elegido en train con calibrar_umbral.py
UMBRAL_CALIBRADO = 0.15


def main():
    X_train, y_train = cargar_particion("train")
    X_test, y_test = cargar_particion("test")
    test = pd.read_csv(DATOS / "test.csv")

    resultados = {}

    # 1. Baseline mayoritario
    base = DummyClassifier(strategy="most_frequent").fit(np.zeros((len(y_train), 1)), y_train)
    resultados["Mayoritario"] = base.predict(np.zeros((len(y_test), 1)))

    # 2. Léxico: umbral original y calibrado
    balance = calcular_balances(test)
    resultados[f"Léxico (umbral {UMBRAL_ORIGINAL})"] = predecir_por_umbral(balance, UMBRAL_ORIGINAL)
    resultados[f"Léxico (umbral {UMBRAL_CALIBRADO})"] = predecir_por_umbral(balance, UMBRAL_CALIBRADO)

    # 3. Modelo supervisado
    modelo = construir_modelo().fit(X_train, y_train)
    pred_modelo = modelo.predict(X_test)
    resultados["TF-IDF + LogReg"] = pred_modelo

    print(f"{'Modelo':<24}{'accuracy':>9}{'f1_macro':>10}")
    metricas = {}
    for nombre, pred in resultados.items():
        acc = accuracy_score(y_test, pred)
        f1 = f1_score(y_test, pred, average="macro")
        metricas[nombre] = {"accuracy": round(acc, 4), "f1_macro": round(f1, 4)}
        print(f"{nombre:<24}{acc:>9.3f}{f1:>10.3f}")

    print(classification_report(y_test, pred_modelo, labels=ETIQUETAS))
    matriz = confusion_matrix(y_test, pred_modelo, labels=ETIQUETAS)
    print(matriz)

    RESULTADOS.mkdir(exist_ok=True)
    salida = {
        "n_test": int(len(y_test)),
        "modelos": metricas,
        "por_clase": {
            clase: {k: round(v, 4) for k, v in valores.items()}
            for clase, valores in classification_report(
                y_test, pred_modelo, labels=ETIQUETAS, output_dict=True).items()
            if clase in ETIQUETAS
        },
        "matriz_confusion": {"etiquetas": ETIQUETAS, "valores": matriz.tolist()},
    }
    (RESULTADOS / "metricas.json").write_text(
        json.dumps(salida, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
