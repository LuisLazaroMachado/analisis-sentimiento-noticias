import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score
from lexicon import AnalizadorLexicon

train = pd.read_csv("data/train.csv")
analizador = AnalizadorLexicon()
train["balance"] = [analizador.clasificar_noticia(t, c)[1]
                    for t, c in zip(train["Título"], train["Cuerpo"])]

def predecir(balance, t):
    return np.where(balance > t, "Positivo",
           np.where(balance < -t, "Negativo", "Neutro"))

print("umbral  accuracy  f1_macro")
for t in np.arange(0.0, 0.65, 0.05):
    pred = predecir(train["balance"], t)
    acc = accuracy_score(train["Tono General"], pred)
    f1 = f1_score(train["Tono General"], pred, average="macro")
    print(f"{t:.2f}    {acc:.3f}     {f1:.3f}")