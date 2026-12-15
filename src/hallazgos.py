"""Cifras de los hallazgos del README que no imprimen los demás scripts.

Cobertura del léxico (todas las noticias limpias) y recall de la clase Negativo
con y sin balanceo (validación cruzada de 5 folds, solo en train).
"""

import pandas as pd
from sklearn.metrics import recall_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict

from lexicon import AnalizadorLexicon, calcular_balances
from modelo import DATOS, SEMILLA, cargar_particion, construir_modelo


def main():
    df = pd.concat([pd.read_csv(DATOS / "train.csv"), pd.read_csv(DATOS / "test.csv")])
    lexico = AnalizadorLexicon()
    diccionario = lexico.palabras_positivas | lexico.palabras_negativas
    sin_palabras = [diccionario.isdisjoint(lexico.limpiar_texto(t) + lexico.limpiar_texto(c))
                    for t, c in zip(df["Título"], df["Cuerpo"])]

    print(f"noticias: {len(df)}")
    print(f"balance del léxico exactamente 0: {(calcular_balances(df) == 0).mean():.0%}")
    print(f"sin ninguna palabra del diccionario: {sum(sin_palabras) / len(df):.0%}")

    X, y = cargar_particion("train")
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEMILLA)
    for balanceo in (None, "balanced"):
        pred = cross_val_predict(construir_modelo(class_weight=balanceo), X, y, cv=cv)
        recall = recall_score(y, pred, labels=["Negativo"], average=None)[0]
        print(f"recall de Negativo en CV, class_weight={balanceo}: {recall:.2f}")


if __name__ == "__main__":
    main()
