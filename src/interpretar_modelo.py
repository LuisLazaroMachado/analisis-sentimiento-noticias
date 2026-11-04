"""Palabras más influyentes por clase.

Usa a propósito el modelo SIN balanceo de clases (el inicial): es el que se
analizó para la hipótesis del README. Toda la evaluación se hace sobre train.
"""

import numpy as np
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_validate

from modelo import ETIQUETAS, SEMILLA, cargar_particion, construir_modelo


def main():
    X, y = cargar_particion("train")
    modelo = construir_modelo(class_weight=None)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEMILLA)

    res = cross_validate(modelo, X, y, cv=cv, scoring=["accuracy", "f1_macro"])
    for m in ("accuracy", "f1_macro"):
        s = res[f"test_{m}"]
        print(f"{m}: {s.mean():.3f} ± {s.std():.3f}")

    pred = cross_val_predict(modelo, X, y, cv=cv)
    print(classification_report(y, pred, labels=ETIQUETAS))
    print(confusion_matrix(y, pred, labels=ETIQUETAS))

    modelo.fit(X, y)
    vocab = np.array(modelo[0].get_feature_names_out())
    coef = modelo[-1].coef_
    for i, clase in enumerate(modelo[-1].classes_):
        top = vocab[np.argsort(coef[i])[-10:][::-1]]
        print(clase, ":", ", ".join(top))


if __name__ == "__main__":
    main()
