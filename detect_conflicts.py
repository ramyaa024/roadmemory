
import json
import csv
import math
from pathlib import Path
from collections import defaultdict

BASE = Path(r"D:\road safety\imptc_samples\0002_20230523_111106")

# Distance threshold in metres (initial screening threshold)
DISTANCE_THRESHOLD = 5.0


def load_tracks(folder, prefix):
    tracks = {}

    for file in folder.glob("*/track.json"):
        track_id = file.parent.name

        with open(file, "r") as f:
            data = json.load(f)

        observations = data["track_data"]

        for frame in observations.values():
            ts = int(frame["ts"])
            coords = frame["coordinates"]

            tracks[(prefix, track_id, ts)] = {
                "x": float(coords[0]),
                "y": float(coords[1]),
                "z": float(coords[2]),
                "velocity": float(frame.get("velocity", 0))
            }

    return tracks


vehicles = load_tracks(BASE / "vehicles", "vehicle")
vrus = load_tracks(BASE / "vrus", "vru")

# Group observations by timestamp
vehicle_frames = defaultdict(list)
vru_frames = defaultdict(list)

for (kind, track_id, ts), obs in vehicles.items():
    vehicle_frames[ts].append((track_id, obs))

for (kind, track_id, ts), obs in vrus.items():
    vru_frames[ts].append((track_id, obs))

results = []

for ts in vehicle_frames.keys() & vru_frames.keys():
    for vehicle_id, vehicle in vehicle_frames[ts]:
        for vru_id, vru in vru_frames[ts]:

            distance = math.dist(
                (vehicle["x"], vehicle["y"]),
                (vru["x"], vru["y"])
            )

            if distance <= DISTANCE_THRESHOLD:
                results.append({
                    "timestamp": ts,
                    "vehicle_id": vehicle_id,
                    "vru_id": vru_id,
                    "distance_m": round(distance, 3),
                    "vehicle_speed": vehicle["velocity"],
                    "vru_speed": vru["velocity"]
                })

output = BASE / "potential_conflicts.csv"

with open(output, "w", newline="") as f:
    if results:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

print("Vehicle observations:", len(vehicles))
print("VRU observations:", len(vrus))
print("Potential close interactions:", len(results))
print("Saved to:", output)