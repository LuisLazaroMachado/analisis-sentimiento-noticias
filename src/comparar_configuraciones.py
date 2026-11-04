"""Compara configuraciones del modelo por validación cruzada de 5 folds, solo en train."""

from sklearn.model_selection import StratifiedKFold, cross_validate

from modelo import SEMILLA, cargar_particion, construir_modelo


def main():
    X, y = cargar_particion("train")
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEMILLA)

    print("class_weight   C     accuracy  f1_macro")
    for cw in (None, "balanced"):
        for C in (1, 5, 20):
            res = cross_validate(construir_modelo(C, cw), X, y, cv=cv,
                                 scoring=["accuracy", "f1_macro"])
            print(f"{str(cw):<12} {C:<5} {res['test_accuracy'].mean():.3f}"
                  f"     {res['test_f1_macro'].mean():.3f}")


if __name__ == "__main__":
    main()
