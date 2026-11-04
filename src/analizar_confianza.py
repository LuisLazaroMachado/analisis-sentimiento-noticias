"""Acierto del modelo según su probabilidad máxima (validación cruzada, solo train).

Justifica los niveles de confianza baja / media / alta que muestra la demo.
"""

import numpy as np
from sklearn.model_selection import StratifiedKFold, cross_val_predict

from modelo import SEMILLA, cargar_particion, construir_modelo
from prediccion import UMBRAL_CONFIANZA_ALTA, UMBRAL_CONFIANZA_MEDIA


def main():
    X, y = cargar_particion("train")
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEMILLA)
    proba = cross_val_predict(construir_modelo(), X, y, cv=cv, method="predict_proba")
    clases = np.array(sorted(set(y)))
    acierto = clases[proba.argmax(axis=1)] == y.values
    maxima = proba.max(axis=1)

    print("prob. máxima        n   acierto")
    tramos = [("baja", 0, UMBRAL_CONFIANZA_MEDIA),
              ("media", UMBRAL_CONFIANZA_MEDIA, UMBRAL_CONFIANZA_ALTA),
              ("alta", UMBRAL_CONFIANZA_ALTA, 1.01)]
    for nombre, lo, hi in tramos:
        sel = (maxima >= lo) & (maxima < hi)
        print(f"{nombre:<6} [{lo:.2f}, {min(hi, 1):.2f})  {sel.sum():4d}   {acierto[sel].mean():.2f}")


if __name__ == "__main__":
    main()
