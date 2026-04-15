import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("data/processed/dataset_modelo.csv")
df["fecha"] = pd.to_datetime(df["fecha"])

# --------------------------------------------------
# 1. Series de tiempo
# --------------------------------------------------
plt.figure(figsize=(12,5))
plt.plot(df["fecha"], df["equipo1"], label="Equipo 1")
plt.plot(df["fecha"], df["equipo2"], label="Equipo 2")
plt.legend()
plt.title("Evolución precios equipos")
plt.show()

# --------------------------------------------------
# 2. Correlación
# --------------------------------------------------
corr = df[["equipo1", "equipo2", "x", "y", "z"]].corr()

plt.figure(figsize=(6,5))
sns.heatmap(corr, annot=True, cmap="coolwarm")
plt.title("Correlación")
plt.show()

# --------------------------------------------------
# 3. Scatter clave
# --------------------------------------------------
sns.pairplot(df[["equipo1", "equipo2", "x", "y", "z"]])
plt.show()