"""Busca el umbral del léxico que mejor funciona en train (nunca en test)."""

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score

from lexicon import calcular_balances, predecir_por_umbral
from modelo import DATOS


def main():
    train = pd.read_csv(DATOS / "train.csv")
    balance = calcular_balances(train)

    print("umbral  accuracy  f1_macro")
    for t in np.arange(0.0, 0.65, 0.05):
        pred = predecir_por_umbral(balance, t)
        acc = accuracy_score(train["Tono General"], pred)
        f1 = f1_score(train["Tono General"], pred, average="macro")
        print(f"{t:.2f}    {acc:.3f}     {f1:.3f}")


if __name__ == "__main__":
    main()
