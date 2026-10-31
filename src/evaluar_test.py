import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.pipeline import make_pipeline
from lexicon import AnalizadorLexicon

train = pd.read_csv("data/train.csv")
test = pd.read_csv("data/test.csv")
X_train = train["Título"] + ". " + train["Cuerpo"]
X_test = test["Título"] + ". " + test["Cuerpo"]
y_train, y_test = train["Tono General"], test["Tono General"]

resultados = {}

# 1. Baseline mayoritario
base = DummyClassifier(strategy="most_frequent").fit(np.zeros((len(y_train), 1)), y_train)
resultados["Mayoritario"] = base.predict(np.zeros((len(y_test), 1)))

# 2. Léxico: umbral original y calibrado
analizador = AnalizadorLexicon()
balance = np.array([analizador.clasificar_noticia(t, c)[1]
                    for t, c in zip(test["Título"], test["Cuerpo"])])

def por_umbral(b, t):
    return np.where(b > t, "Positivo", np.where(b < -t, "Negativo", "Neutro"))

resultados["Léxico (umbral 0.5)"] = por_umbral(balance, 0.5)
resultados["Léxico (umbral 0.15)"] = por_umbral(balance, 0.15)

# 3. Modelo supervisado
modelo = make_pipeline(
    TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
    LogisticRegression(max_iter=1000, C=1, class_weight="balanced"),
).fit(X_train, y_train)
pred_modelo = modelo.predict(X_test)
resultados["TF-IDF + LogReg"] = pred_modelo

print(f"{'Modelo':<24}{'accuracy':>9}{'f1_macro':>10}")
for nombre, pred in resultados.items():
    acc = accuracy_score(y_test, pred)
    f1 = f1_score(y_test, pred, average="macro")
    print(f"{nombre:<24}{acc:>9.3f}{f1:>10.3f}")

etiquetas = ["Negativo", "Neutro", "Positivo"]
print(classification_report(y_test, pred_modelo, labels=etiquetas))
print(confusion_matrix(y_test, pred_modelo, labels=etiquetas))