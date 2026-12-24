
from pathlib import Path
import json
import math
import pandas as pd

# Dataset location
DATA_BASE = Path(r"D:\road safety\imptc_samples")
OUTPUT = Path(r"D:\ROADMEMORY")

SEQUENCES = [
    "0000_20230322_081506",
    "0001_20230523_105516",
    "0002_20230523_111106",
    "0003_20230523_111514"
]

DISTANCE_THRESHOLD = 5.0


# Calculate speed magnitude
def get_speed(value):
    if isinstance(value, (int, float)):
        return float(value)

    if isinstance(value, list):
        return math.sqrt(
            sum(float(v) ** 2 for v in value)
        )

    return 0.0


# Load all tracks from a folder
def load_tracks(sequence_path, folder):

    tracks = {}

    track_folder = sequence_path / folder

    for file in track_folder.glob("*/track.json"):

        with open(file, encoding="utf-8") as f:
            data = json.load(f)

        overview = data["overview"]

        track_id = int(file.parent.name)
        category = overview.get("class_name", "unknown")

        track_data = data["track_data"]

        # Handle dictionary or list format
        if isinstance(track_data, dict):
            observations = track_data.items()

        elif isinstance(track_data, list):
            observations = [
                (None, item) for item in track_data
            ]

        else:
            continue

        for timestamp_key, observation in observations:

            if not isinstance(observation, dict):
                continue

            timestamp = observation.get("ts", timestamp_key)

            if timestamp is None:
                continue

            coordinates = observation.get("coordinates")

            if not isinstance(coordinates, (list, tuple)):
                continue

            if len(coordinates) < 2:
                continue

            x = float(coordinates[0])
            y = float(coordinates[1])

            speed = get_speed(
                observation.get("velocity", 0)
            )

            tracks.setdefault(str(timestamp), []).append({
                "id": track_id,
                "class": category,
                "x": x,
                "y": y,
                "speed": speed
            })

    return tracks


# Process all four sequences
all_conflicts = []

for sequence in SEQUENCES:

    sequence_path = DATA_BASE / sequence

    print(f"\nProcessing {sequence}...")

    if not sequence_path.exists():
        print("Sequence folder not found. Skipping.")
        continue

    vehicles = load_tracks(sequence_path, "vehicles")
    vrus = load_tracks(sequence_path, "vrus")

    vehicle_count = sum(
        len(items) for items in vehicles.values()
    )

    vru_count = sum(
        len(items) for items in vrus.values()
    )

    print("Vehicle observations:", vehicle_count)
    print("VRU observations:", vru_count)

    conflicts = 0

    common_timestamps = vehicles.keys() & vrus.keys()

    for timestamp in common_timestamps:

        for vehicle in vehicles[timestamp]:

            for vru in vrus[timestamp]:

                # Focus on pedestrians and two-wheelers
                if vru["class"] not in [
                    "person",
                    "motorcycle",
                    "scooter"
                ]:
                    continue

                # Calculate spatial distance
                distance = math.sqrt(
                    (vehicle["x"] - vru["x"]) ** 2 +
                    (vehicle["y"] - vru["y"]) ** 2
                )

                # Identify close interactions
                if distance <= DISTANCE_THRESHOLD:

                    all_conflicts.append({
                        "sequence_id": sequence,
                        "timestamp": timestamp,
                        "vehicle_id": vehicle["id"],
                        "vru_id": vru["id"],
                        "distance_m": distance,
                        "vehicle_speed": vehicle["speed"],
                        "vru_speed": vru["speed"],
                        "vehicle_class": vehicle["class"],
                        "vru_class": vru["class"]
                    })

                    conflicts += 1

    print("Candidate interactions:", conflicts)


# Combine and save results
if all_conflicts:

    df = pd.DataFrame(all_conflicts)

    output_file = OUTPUT / "combined_conflicts.csv"

    df.to_csv(output_file, index=False)

    print("\n========== FINAL RESULTS ==========")

    print("\nTotal candidate observations:", len(df))

    print("\nVRU categories:")
    print(df["vru_class"].value_counts())

    print("\nVehicle categories:")
    print(df["vehicle_class"].value_counts())

    print("\nObservations per sequence:")
    print(df.groupby("sequence_id").size())

    print("\nSaved to:", output_file)

else:
    print("\nNo candidate interactions found.")
