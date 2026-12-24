
import pandas as pd
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN

BASE = Path(r"D:\ROADMEMORY")

df = pd.read_csv(BASE / "combined_fingerprints.csv")

features = [
    "observation_count",
    "min_distance",
    "avg_distance",
    "avg_vehicle_speed",
    "avg_vru_speed"
]

X = df[features].fillna(0)

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

model = DBSCAN(
    eps=0.9,
    min_samples=3
)

df["cluster"] = model.fit_predict(X_scaled)

df.to_csv(
    BASE / "combined_clustered_conflicts.csv",
    index=False
)

print("\nCLUSTER COUNTS")
print(df["cluster"].value_counts().sort_index())

print("\nCLUSTER CHARACTERISTICS")
print(
    df[df["cluster"] != -1]
    .groupby("cluster")[features]
    .mean()
    .round(2)
)

print("\nROAD USER DISTRIBUTION")
print(
    pd.crosstab(
        df["cluster"],
        df["vru_class"]
    )
)

print("\nSaved: combined_clustered_conflicts.csv")
