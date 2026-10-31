import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import make_pipeline

train = pd.read_csv("data/train.csv")
X = train["Título"] + ". " + train["Cuerpo"]
y = train["Tono General"]

modelo = make_pipeline(
    TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
    LogisticRegression(max_iter=1000),
)

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
res = cross_validate(modelo, X, y, cv=cv, scoring=["accuracy", "f1_macro"])

for m in ("accuracy", "f1_macro"):
    s = res[f"test_{m}"]
    print(f"{m}: {s.mean():.3f} ± {s.std():.3f}")

import numpy as np
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import cross_val_predict

pred = cross_val_predict(modelo, X, y, cv=cv)
etiquetas = ["Negativo", "Neutro", "Positivo"]
print(classification_report(y, pred, labels=etiquetas))
print(confusion_matrix(y, pred, labels=etiquetas))

modelo.fit(X, y)
vocab = np.array(modelo[0].get_feature_names_out())
coef = modelo[-1].coef_
for i, clase in enumerate(modelo[-1].classes_):
    top = vocab[np.argsort(coef[i])[-10:][::-1]]
    print(clase, ":", ", ".join(top))