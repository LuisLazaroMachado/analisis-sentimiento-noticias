import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import make_pipeline

train = pd.read_csv("data/train.csv")
X = train["Título"] + ". " + train["Cuerpo"]
y = train["Tono General"]
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

print("class_weight   C     accuracy  f1_macro")
for cw in (None, "balanced"):
    for C in (1, 5, 20):
        modelo = make_pipeline(
            TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
            LogisticRegression(max_iter=1000, C=C, class_weight=cw),
        )
        res = cross_validate(modelo, X, y, cv=cv, scoring=["accuracy", "f1_macro"])
        print(f"{str(cw):<12} {C:<5} {res['test_accuracy'].mean():.3f}     {res['test_f1_macro'].mean():.3f}")