"""Limpia data/noticias_con_tono.xlsx y genera data/noticias_etiquetadas_limpio.csv."""

import pandas as pd

from modelo import DATOS


def main():
    df = pd.read_excel(DATOS / "noticias_con_tono.xlsx")
    print("Antes:", df.shape)

    # 1. Fila corrupta (columnas desplazadas)
    df = df[df["Tono General"] != "1"]

    # 2. Noticias sin cuerpo
    df = df.dropna(subset=["Cuerpo"]).copy()

    # 3. Normalizar etiquetas (neutro -> Neutro, positivo -> Positivo)
    df["Tono General"] = df["Tono General"].str.strip().str.capitalize()

    print("Después:", df.shape)
    print(df["Tono General"].value_counts())

    # 4. Duplicados (evita fuga de datos entre train y test)
    print("Duplicados por título:", df["Título"].duplicated().sum())
    print("Duplicados por cuerpo:", df["Cuerpo"].duplicated().sum())

    df = df.drop_duplicates(subset=["Título"]).drop_duplicates(subset=["Cuerpo"])

    print("Final:", df.shape)
    print(df["Tono General"].value_counts())

    # 5. Guardar
    df.to_csv(DATOS / "noticias_etiquetadas_limpio.csv", index=False, encoding="utf-8")


if __name__ == "__main__":
    main()
