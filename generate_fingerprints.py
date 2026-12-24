
import pandas as pd
from pathlib import Path

BASE = Path(r"D:\ROADMEMORY")

df = pd.read_csv(BASE / "combined_conflicts.csv")

# Keep pedestrians and two-wheelers
df = df[
    df["vru_class"].isin(["person", "motorcycle", "scooter"])
]

# Generate fingerprints for each pair in each sequence
fingerprints = df.groupby(
    [
        "sequence_id",
        "vehicle_id",
        "vru_id",
        "vehicle_class",
        "vru_class"
    ]
).agg(
    observation_count=("distance_m", "count"),
    min_distance=("distance_m", "min"),
    avg_distance=("distance_m", "mean"),
    avg_vehicle_speed=("vehicle_speed", "mean"),
    avg_vru_speed=("vru_speed", "mean")
).reset_index()

fingerprints.to_csv(
    BASE / "combined_fingerprints.csv",
    index=False
)

print("Total fingerprints:", len(fingerprints))

print("\nFingerprints by road-user category:")
print(fingerprints["vru_class"].value_counts())

print("\nFingerprints by sequence:")
print(fingerprints.groupby("sequence_id").size())

print("\nSaved: combined_fingerprints.csv")
