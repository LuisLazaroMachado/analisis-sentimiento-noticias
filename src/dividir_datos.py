"""Divide el set limpio en data/train.csv (80%) y data/test.csv (20%), estratificado."""

import pandas as pd
from sklearn.model_selection import train_test_split

from modelo import DATOS, SEMILLA


def main():
    df = pd.read_csv(DATOS / "noticias_etiquetadas_limpio.csv")

    train, test = train_test_split(
        df, test_size=0.2, stratify=df["Tono General"], random_state=SEMILLA
    )

    train.to_csv(DATOS / "train.csv", index=False, encoding="utf-8")
    test.to_csv(DATOS / "test.csv", index=False, encoding="utf-8")

    print(train.shape, test.shape)
    print(train["Tono General"].value_counts())
    print(test["Tono General"].value_counts())


if __name__ == "__main__":
    main()
