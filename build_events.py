from pathlib import Path
import json
import pandas as pd

BASE = Path(
    r"D:\road safety\imptc_samples\0002_20230523_111106"
)

# Load proximity observations
df = pd.read_csv(BASE / "potential_conflicts.csv")

# Match track IDs even if leading zeros are missing
def get_classes(folder):
    classes = {}

    for file in (BASE / folder).glob("*/track.json"):
        with open(file, encoding="utf-8") as f:
            overview = json.load(f)["overview"]

        track_id = int(file.parent.name)
        classes[track_id] = overview["class_name"]

    return classes

vehicles = get_classes("vehicles")
vrus = get_classes("vrus")

df["vehicle_class"] = df["vehicle_id"].astype(int).map(vehicles)
df["vru_class"] = df["vru_id"].astype(int).map(vrus)

# Save all labelled observations
df.to_csv(BASE / "labelled_conflicts.csv", index=False)

print("Vehicle categories:")
print(df["vehicle_class"].value_counts())

print("\nVRU categories:")
print(df["vru_class"].value_counts())

print("\nLabelled observations:", len(df))