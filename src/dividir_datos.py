import pandas as pd
from sklearn.model_selection import train_test_split

df = pd.read_csv("data/noticias_etiquetadas_limpio.csv")

train, test = train_test_split(
    df, test_size=0.2, stratify=df["Tono General"], random_state=42
)

train.to_csv("data/train.csv", index=False, encoding="utf-8")
test.to_csv("data/test.csv", index=False, encoding="utf-8")

print(train.shape, test.shape)
print(train["Tono General"].value_counts())
print(test["Tono General"].value_counts())